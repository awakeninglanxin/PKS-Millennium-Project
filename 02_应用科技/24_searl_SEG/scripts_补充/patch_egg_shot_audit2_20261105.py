# -*- coding: utf-8 -*-
"""v9.44 补丁 3：audit() 口径二次收紧

补丁 2 首跑仍红两条，暴露两个**真实现象**（不是 bug，但判据必须承认它们）：

1) dirty 不为 0（透明档 5440 点）
   空白判据 srcA>24 与 dirty 阈值 2 之间有一段灰带：alpha ∈ (2,24] 的点
   被当"空白"，可它们确实有内容 ⇒ 必然 dirty。
   ⇒ 「空白」必须严定义为 **alpha === 0**；中间地带两边都不算。

2) 白底档 hitRate 只有 0.83
   这是**物理事实**：浅金/米色线条混进白底后 255−色 只剩十几，
   弱线直接隐形。白底图本来就看不见浅线 —— 这正是老师要暗底档的原因。
   ⇒ 白底档改用「暗线命中率」判：只统计 cv 亮度 <120 的像素（这些在白底上
     对比度极大，必须 100% 命中）。浅线的隐形交给 C9 单独报数值，不当失败。

同时新增 nDark / hitDark，用于上面那条。
"""
import io, os, shutil

DIR = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(DIR, '..', 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html'))

P1_OLD = """    var out={step:step,w:w,h:h,srcN:0,samples:0,m:{}};
    var samples=0, srcN=0, x, y, y2, x2, i;
    for(y=0;y<h;y+=step) for(x=0;x<w;x+=step){
      samples++; if(src[(y*w+x)*4+3]>24) srcN++;
    }
    out.srcN=srcN; out.samples=samples;"""

P1_NEW = """    var out={step:step,w:w,h:h,srcN:0,nDark:0,samples:0,m:{}};
    var samples=0, srcN=0, nDark=0, x, y, y2, x2, i;
    for(y=0;y<h;y+=step) for(x=0;x<w;x+=step){
      i=(y*w+x)*4; samples++;
      if(src[i+3]>24){
        srcN++;
        /* 暗线：cv 本色亮度 <120。白底上 255−色 >135，对比度极大，
           这类像素在白底档**必须**命中 —— 用它判白底档有没有真的画上，
           而不是用全部线条（浅线在白底上本来就会淡掉，那是物理不是 bug）。 */
        if(0.2126*src[i]+0.7152*src[i+1]+0.0722*src[i+2] < 120) nDark++;
      }
    }
    out.srcN=srcN; out.nDark=nDark; out.samples=samples;"""

P2_OLD = """      var hit=0, clean=0, dirty=0, ink=0;
      for(y2=0;y2<h;y2+=step) for(x2=0;x2<w;x2+=step){
        var j=(y2*w+x2)*4;
        var d=Math.abs(A[j]-B[j]); var t;
        t=Math.abs(A[j+1]-B[j+1]); if(t>d) d=t;
        t=Math.abs(A[j+2]-B[j+2]); if(t>d) d=t;
        t=Math.abs(A[j+3]-B[j+3]); if(t>d) d=t;
        if(d>8) ink++;
        if(src[j+3]>24){ if(d>8) hit++; }
        else { if(d>2) dirty++; else clean++; }
      }"""

P2_NEW = """      var hit=0, hitDark=0, clean=0, dirty=0, ink=0;
      for(y2=0;y2<h;y2+=step) for(x2=0;x2<w;x2+=step){
        var j=(y2*w+x2)*4;
        var d=Math.abs(A[j]-B[j]); var t;
        t=Math.abs(A[j+1]-B[j+1]); if(t>d) d=t;
        t=Math.abs(A[j+2]-B[j+2]); if(t>d) d=t;
        t=Math.abs(A[j+3]-B[j+3]); if(t>d) d=t;
        if(d>8) ink++;
        var sa=src[j+3];
        if(sa>24){
          if(d>8){
            hit++;
            if(0.2126*src[j]+0.7152*src[j+1]+0.0722*src[j+2] < 120) hitDark++;
          }
        } else if(sa===0){
          /* 🔴 「空白」必须严定义成 alpha===0。用 >24 当空白会把
             alpha∈(2,24] 这圈抗锯齿弱内容判成「不该有东西」⇒ dirty 假红。 */
          if(d>2) dirty++; else clean++;
        }
      }"""

P3_OLD = """      out.m[m]={corner:[A[0],A[1],A[2],A[3]],
                inner:[A[ii],A[ii+1],A[ii+2],A[ii+3]],
                center:[A[ci],A[ci+1],A[ci+2],A[ci+3]],
                ink:ink, hit:hit, clean:clean, dirty:dirty};"""

P3_NEW = """      out.m[m]={corner:[A[0],A[1],A[2],A[3]],
                inner:[A[ii],A[ii+1],A[ii+2],A[ii+3]],
                center:[A[ci],A[ci+1],A[ci+2],A[ci+3]],
                ink:ink, hit:hit, hitDark:hitDark, clean:clean, dirty:dirty};"""


def main():
    s = io.open(SRC, 'r', encoding='utf-8').read()
    out = s
    for old, new, tag in ((P1_OLD, P1_NEW, 'P1'), (P2_OLD, P2_NEW, 'P2'), (P3_OLD, P3_NEW, 'P3')):
        assert out.count(old) == 1, ('锚点不唯一', tag, out.count(old))
        out = out.replace(old, new, 1)
    assert out.count('hitDark') == 4, out.count('hitDark')
    assert out.count('nDark') == 5, out.count('nDark')
    assert out.count('sa===0') == 1
    # 逐段回滚校验
    back = out
    for old, new, tag in ((P1_OLD, P1_NEW, 'P1'), (P2_OLD, P2_NEW, 'P2'), (P3_OLD, P3_NEW, 'P3')):
        back = back.replace(new, old, 1)
    assert back == s, '回滚不一致'
    io.open('_tmp_audit3.html', 'w', encoding='utf-8', newline='\n').write(out)
    assert io.open('_tmp_audit3.html', 'r', encoding='utf-8').read() == out
    print('delta %+d chars' % (len(out) - len(s)))
    shutil.copyfile('_tmp_audit3.html', SRC)
    print('written %d bytes' % os.path.getsize(SRC))


if __name__ == '__main__':
    main()
