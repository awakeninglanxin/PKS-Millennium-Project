# -*- coding: utf-8 -*-
"""v9.44 补丁 2：把 audit() 的 mask 口径改成「以原画布的 alpha 为唯一基准」

为什么必须改（探针 C6/C7 首跑失败暴露的真问题）：
  第一版 mask＝「|该档图 − 同档纯背景| > 8」—— 这个差值在三档里**量纲不同**：
    · 透明档：差的是 alpha（a×255）
    · 白底档：差的是 (1−a)×(255−线条色)
  同一根 alpha=0.02 的辉光，在透明档算出 5（<8 不记），在白底档算出 4（也不记），
  但一根 alpha=0.06 的弱线，透明档 15（记）、白底档 12（记）、暗底档 8（临界）。
  ⇒ 三档 ink 计数天然不等（实测 13480 / 7137 / 9727），IoU 只有 0.53。
  **这不是实现错，是判据错** —— 阈值随底色漂移。

正解：mask 从**原画布 cv 的 alpha** 取（a>24），三档共用同一个 mask，与底色无关。
  然后分别统计：
    hit   = mask=1 处 |该档图 − 该档纯背景| > 8   （该画的地方画了）
    dirty = mask=0 处 |该档图 − 该档纯背景| > 2   （不该画的地方没乱画）
  透明档还能更强：它的 diff 恒等于 cv 像素本身 ⇒ hit 必须**严格等于** srcN。
"""
import io, os, shutil

DIR = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(DIR, '..', 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html'))

OLD = """  /* ---------------- 审计：三档只许背景不同 ---------------- */
  /* 返回每档的角落/内圈像素、线条像素计数，以及两两 IoU。
     线条 mask 的取法：|该档图 − 同档纯背景图| > 8 ⇒ 这个采样点是「画上去的」。 */
  function audit(step){
    step=(typeof step==='number'&&step>0)?Math.floor(step):3;
    var w=Math.max(1,cvEl.width|0), h=Math.max(1,cvEl.height|0);
    var mw=Math.ceil(w/step), mh=Math.ceil(h/step);
    var out={step:step,w:w,h:h,m:{},iou:{}};
    var masks={};
    for(var mi=0;mi<MODES.length;mi++){
      var m=MODES[mi];
      var A=mk(m,true).getContext('2d').getImageData(0,0,w,h).data;
      var B=mk(m,false).getContext('2d').getImageData(0,0,w,h).data;
      var mask=new Uint8Array(mw*mh), n=0;
      for(var y=0;y<h;y+=step){
        var row=((y/step)|0)*mw;
        for(var x=0;x<w;x+=step){
          var i=(y*w+x)*4;
          var d=Math.abs(A[i]-B[i]);
          var t=Math.abs(A[i+1]-B[i+1]); if(t>d) d=t;
          t=Math.abs(A[i+2]-B[i+2]); if(t>d) d=t;
          t=Math.abs(A[i+3]-B[i+3]); if(t>d) d=t;
          if(d>8){ mask[row+((x/step)|0)]=1; n++; }
        }
      }
      var ci=((Math.floor(h*0.5)*w)+Math.floor(w*0.5))*4;
      var ii=((Math.floor(h*0.45)*w)+Math.floor(w*0.45))*4;
      out.m[m]={corner:[A[0],A[1],A[2],A[3]],
                inner:[A[ii],A[ii+1],A[ii+2],A[ii+3]],
                center:[A[ci],A[ci+1],A[ci+2],A[ci+3]],
                ink:n, samples:mask.length};
      masks[m]=mask;
    }
    for(var a=0;a<MODES.length;a++) for(var b=a+1;b<MODES.length;b++){
      var X=masks[MODES[a]], Y=masks[MODES[b]], u=0, it=0;
      for(var k=0;k<X.length;k++){ if(X[k]||Y[k])u++; if(X[k]&&Y[k])it++; }
      out.iou[MODES[a]+'_'+MODES[b]]= u? it/u : 0;
    }
    return out;
  }"""

NEW = """  /* ---------------- 审计：三档只许背景不同 ---------------- */
  /* 🔴 mask 必须取「原画布 cv 的 alpha」，三档共用。
     不能用「该档图 − 该档背景」自己判：那个差值的量纲随底色变
     （透明档差的是 a×255，白底档差的是 (1−a)×(255−色)），
     同一根弱线在三档会算出三个不同的数，判据自己就会漂 —— 首跑实测
     ink 13480 / 7137 / 9727、IoU 0.53，看着像实现坏了，其实是口径错。
     共用 mask 之后：
       hit   = mask=1 处 |图 − 纯背景| > 8   （该画的画了）
       dirty = mask=0 处 |图 − 纯背景| > 2   （不该画的没乱画）
     透明档还能更强：diff 恒等于 cv 像素本身 ⇒ hit 必须**严格等于** srcN。 */
  function audit(step){
    step=(typeof step==='number'&&step>0)?Math.floor(step):3;
    var w=Math.max(1,cvEl.width|0), h=Math.max(1,cvEl.height|0);
    var src=cvEl.getContext('2d').getImageData(0,0,w,h).data;
    var out={step:step,w:w,h:h,srcN:0,samples:0,m:{}};
    var samples=0, srcN=0, x, y, y2, x2, i;
    for(y=0;y<h;y+=step) for(x=0;x<w;x+=step){
      samples++; if(src[(y*w+x)*4+3]>24) srcN++;
    }
    out.srcN=srcN; out.samples=samples;

    for(var mi=0;mi<MODES.length;mi++){
      var m=MODES[mi];
      var A=mk(m,true).getContext('2d').getImageData(0,0,w,h).data;
      var B=mk(m,false).getContext('2d').getImageData(0,0,w,h).data;
      var hit=0, clean=0, dirty=0, ink=0;
      for(y2=0;y2<h;y2+=step) for(x2=0;x2<w;x2+=step){
        var j=(y2*w+x2)*4;
        var d=Math.abs(A[j]-B[j]); var t;
        t=Math.abs(A[j+1]-B[j+1]); if(t>d) d=t;
        t=Math.abs(A[j+2]-B[j+2]); if(t>d) d=t;
        t=Math.abs(A[j+3]-B[j+3]); if(t>d) d=t;
        if(d>8) ink++;
        if(src[j+3]>24){ if(d>8) hit++; }
        else { if(d>2) dirty++; else clean++; }
      }
      var ci=((Math.floor(h*0.5)*w)+Math.floor(w*0.5))*4;
      var ii=((Math.floor(h*0.45)*w)+Math.floor(w*0.45))*4;
      out.m[m]={corner:[A[0],A[1],A[2],A[3]],
                inner:[A[ii],A[ii+1],A[ii+2],A[ii+3]],
                center:[A[ci],A[ci+1],A[ci+2],A[ci+3]],
                ink:ink, hit:hit, clean:clean, dirty:dirty};
    }
    return out;
  }"""


def main():
    s = io.open(SRC, 'r', encoding='utf-8').read()
    assert s.count(OLD) == 1, ('旧 audit 不唯一', s.count(OLD))
    out = s.replace(OLD, NEW, 1)
    assert out.count('mask 必须取') == 1
    assert out.count('function audit(step)') == 1
    assert out.count('out.iou') == 0, '旧的 IoU 段没删干净'
    # 反向：把新版换回旧版必须逐字还原
    assert out.replace(NEW, OLD, 1) == s
    io.open('_tmp_audit.html', 'w', encoding='utf-8', newline='\n').write(out)
    chk = io.open('_tmp_audit.html', 'r', encoding='utf-8').read()
    assert chk == out
    print('delta %+d chars' % (len(out) - len(s)))
    shutil.copyfile('_tmp_audit.html', SRC)
    print('written %d bytes' % os.path.getsize(SRC))


if __name__ == '__main__':
    main()
