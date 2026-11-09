# -*- coding: utf-8 -*-
"""v9.44 补丁 5：白底档必须先把亮线压暗（否则白色外壳在白底上直接消失）

人眼终检 _x_white.png 发现的**真缺陷**：
  蛋壳网格是近白色画的；白底档直接 source-over 上去，
  (1−a)×(255−255)＝0 ⇒ 整个外壳**完全隐形**，只剩金/青几条丝线。
  这不是「淡」，是「丢了一半内容」——白底档等于废档。

正解：白底档先把画布线稿整体压暗 K 再贴白。
  K 不是拍的：白底相对亮度 L=1，要达到 WCAG AA 正文对比度 4.5:1
  ⇒ 前景相对亮度 ≤ (1.05/4.5)−0.05 = 0.18333
  ⇒ 线性转 sRGB（1.055·L^(1/2.4)−0.055）= 0.4616
  ⇒ 8bit 118，118/255 = 0.463 ⇒ 取 K=0.46。
  白线 255→118，在白底上对比度正好 4.5:1，看得见；色相不变（金仍金、青仍青）。

顺带把 audit 加 nLight / hitLight：
  「亮线」（cv 本色亮度>200，就是那些白线）在透明档必须 100% 命中，
  在白底档若不压暗则 0% —— 一红一绿，判据自己会说话。
"""
import io, os, shutil

DIR = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(DIR, '..', 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html'))

MK_OLD = """  /* 合成：位图像素 1:1 拷贝（cv.width 已是物理像素，不做二次缩放） */
  function mk(mode,withInk){
    var w=Math.max(1,cvEl.width|0), h=Math.max(1,cvEl.height|0);
    var c=document.createElement('canvas'); c.width=w; c.height=h;
    var g=c.getContext('2d');
    paintBg(g,w,h,mode);
    if(withInk!==false) g.drawImage(cvEl,0,0);
    return c;
  }"""

MK_NEW = """  /* 🔴 白底档压暗系数。不是拍的：
     白底相对亮度 L=1，要 WCAG AA 正文对比度 4.5:1
     ⇒ 前景相对亮度 ≤ (1.05/4.5)−0.05 = 0.18333
     ⇒ 线性转 sRGB：1.055·L^(1/2.4)−0.055 = 0.4616 ⇒ 8bit 118
     ⇒ K = 118/255 = 0.463，取 0.46。
     为什么要压暗：蛋壳网格是近白色画的，白底上 source-over 后
     (1−a)×(255−255)=0 ⇒ 外壳**整个隐形**，白底档就废了。 */
  var WHITE_K=0.46;

  /* 线稿副本：整体乘以 WHITE_K（只动 rgb，alpha 不变） */
  function dimSource(w,h){
    var c=document.createElement('canvas'); c.width=w; c.height=h;
    var g=c.getContext('2d');
    if('filter' in g){
      g.filter='brightness('+WHITE_K+')';
      g.drawImage(cvEl,0,0);
      g.filter='none';
      return c;
    }
    /* 老浏览器没有 canvas filter ⇒ 逐像素乘（同一件事，只是慢） */
    g.drawImage(cvEl,0,0);
    var im=g.getImageData(0,0,w,h), d=im.data;
    for(var i=0;i<d.length;i+=4){ d[i]*=WHITE_K; d[i+1]*=WHITE_K; d[i+2]*=WHITE_K; }
    g.putImageData(im,0,0);
    return c;
  }

  /* 合成：位图像素 1:1 拷贝（cv.width 已是物理像素，不做二次缩放）。
     白底档贴的是**压暗版**；透明/暗底贴原图（与屏上一致）。 */
  function mk(mode,withInk){
    var w=Math.max(1,cvEl.width|0), h=Math.max(1,cvEl.height|0);
    var c=document.createElement('canvas'); c.width=w; c.height=h;
    var g=c.getContext('2d');
    paintBg(g,w,h,mode);
    if(withInk!==false) g.drawImage(mode==='white'?dimSource(w,h):cvEl,0,0);
    return c;
  }"""

SUB_OLD = """<span class="sh-t"><b>白色底图</b><span>纯 #ffffff 实底，贴 Word / 论文最保险</span></span>"""
SUB_NEW = """<span class="sh-t"><b>白色底图</b><span>纯 #ffffff 实底；亮线按 0.46 压暗，否则白壳在白底上会消失</span></span>"""

A_OLD = """        if(0.2126*src[i]+0.7152*src[i+1]+0.0722*src[i+2] < 120) nDark++;
      }
    }
    out.srcN=srcN; out.nDark=nDark; out.samples=samples;"""
A_NEW = """        var lum=0.2126*src[i]+0.7152*src[i+1]+0.0722*src[i+2];
        if(lum < 120) nDark++;
        if(lum > 200) nLight++;      /* 亮线：蛋壳网格那种近白线，白底上最脆的一类 */
      }
    }
    out.srcN=srcN; out.nDark=nDark; out.nLight=nLight; out.samples=samples;"""

A2_OLD = """    var samples=0, srcN=0, nDark=0, x, y, y2, x2, i;"""
A2_NEW = """    var samples=0, srcN=0, nDark=0, nLight=0, x, y, y2, x2, i;"""

A3_OLD = """    var out={step:step,w:w,h:h,srcN:0,nDark:0,samples:0,m:{}};"""
A3_NEW = """    var out={step:step,w:w,h:h,srcN:0,nDark:0,nLight:0,samples:0,m:{}};"""

A4_OLD = """      var hit=0, hitDark=0, clean=0, dirty=0, ink=0;"""
A4_NEW = """      var hit=0, hitDark=0, hitLight=0, clean=0, dirty=0, ink=0;"""

A5_OLD = """          if(d>8){
            hit++;
            if(0.2126*src[j]+0.7152*src[j+1]+0.0722*src[j+2] < 120) hitDark++;
          }"""
A5_NEW = """          if(d>8){
            hit++;
            var sl=0.2126*src[j]+0.7152*src[j+1]+0.0722*src[j+2];
            if(sl < 120) hitDark++;
            if(sl > 200) hitLight++;
          }"""

A6_OLD = """                ink:ink, hit:hit, hitDark:hitDark, clean:clean, dirty:dirty};"""
A6_NEW = """                ink:ink, hit:hit, hitDark:hitDark, hitLight:hitLight,
                clean:clean, dirty:dirty};"""

A7_OLD = """    audit:audit, copy:copy, save:save, cur:curBg"""
A7_NEW = """    audit:audit, copy:copy, save:save, cur:curBg,
    k:function(){ return {white:WHITE_K}; }"""


def main():
    s = io.open(SRC, 'r', encoding='utf-8').read()
    out = s
    pairs = [(MK_OLD, MK_NEW, 'MK'), (SUB_OLD, SUB_NEW, 'SUB'),
             (A2_OLD, A2_NEW, 'A2'), (A3_OLD, A3_NEW, 'A3'),
             (A_OLD, A_NEW, 'A1'), (A4_OLD, A4_NEW, 'A4'),
             (A5_OLD, A5_NEW, 'A5'), (A6_OLD, A6_NEW, 'A6'),
             (A7_OLD, A7_NEW, 'A7')]
    for old, new, tag in pairs:
        assert out.count(old) == 1, ('锚点不唯一', tag, out.count(old))
        out = out.replace(old, new, 1)
    for must in ['WHITE_K=0.46', 'function dimSource', "mode==='white'?dimSource", 'hitLight', 'nLight', 'k:function(){ return {white:WHITE_K}; }']:
        assert must in out, must
    assert out.count('dimSource') == 2, out.count('dimSource')
    back = out
    for old, new, tag in pairs:
        back = back.replace(new, old, 1)
    assert back == s, '回滚不一致'
    io.open('_tmp_whitek.html', 'w', encoding='utf-8', newline='\n').write(out)
    assert io.open('_tmp_whitek.html', 'r', encoding='utf-8').read() == out
    print('delta %+d chars' % (len(out) - len(s)))
    shutil.copyfile('_tmp_whitek.html', SRC)
    print('written %d bytes' % os.path.getsize(SRC))


if __name__ == '__main__':
    main()
