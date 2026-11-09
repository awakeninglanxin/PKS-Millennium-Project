# -*- coding: utf-8 -*-
"""v9.16：泛光 / 流光（bloom）。

老师 2026-11-02：「注意这图的渲染效果你也可以学习一下，很美的流光。」

做法（零依赖、两次 drawImage）：
  1. 把主画布缩到 1/3 尺寸存到离屏 canvas —— 双线性重采样本身就是低通，
     等价于一次大半径模糊，比 ctx.filter='blur()' 快得多，且不依赖浏览器实现；
  2. 再把离屏图放大铺回主画布，globalCompositeOperation='lighter' ⟹ 加色叠加。
  线条在重叠处被反复加亮 ⟹ 细线融合成一团有体积感的辉光，正是参考图那种「流光」。

🔴 必须在 expServo()/lumMean() **之后**调用：自动曝光按「墨长」闭环，
   若把泛光算进亮度，会变成「泛光变亮 → 伺服压暗 → 泛光更弱」自己跟自己打架。

默认 0.55；0 = 完全不调用（逐位保持旧观感）。
"""
import hashlib
import os
import sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 '..', 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

A_OLD = """       seedMode:2,"""
A_NEW = """       seedMode:2,
       /* v9.16 泛光强度：0 = 关（旧观感逐位不变）；0.4~0.7 像参考图的「流光」。 */
       bloom:0.55,"""

B_OLD = """  ctx.fillStyle=light?'#c8892a':'#fff3d0';
  ctx.beginPath();ctx.arc(ox,oy,Math.max(1.6,k*0.00875*(GEO?GEO.R:4)),0,6.2831853);ctx.fill();
}"""
B_NEW = """  ctx.fillStyle=light?'#c8892a':'#fff3d0';
  ctx.beginPath();ctx.arc(ox,oy,Math.max(1.6,k*0.00875*(GEO?GEO.R:4)),0,6.2831853);ctx.fill();
}

/* ===== 泛光 / 流光（v9.16）=====
   缩到 1/3 → 放大叠回（lighter）。缩小的双线性重采样本身就是一次低通，
   等价于大半径模糊，成本只有两次 drawImage，比 ctx.filter='blur()' 稳。
   ⚠️ 必须在 expServo()/lumMean() 之后调用（否则和自动曝光互相打架）。
   amt=0 直接 return ⟹ 旧观感逐位不变。 */
var _bcv=null,_bcx=null;
function bloomPass(amt){
  if(!(amt>0)||!W||!H) return;
  if(!_bcv){_bcv=document.createElement('canvas');_bcx=_bcv.getContext('2d');}
  var bw=Math.max(8,Math.round(cv.width/3)), bh=Math.max(8,Math.round(cv.height/3));
  if(_bcv.width!==bw||_bcv.height!==bh){_bcv.width=bw;_bcv.height=bh;}
  _bcx.globalCompositeOperation='source-over';
  _bcx.clearRect(0,0,bw,bh);
  _bcx.drawImage(cv,0,0,cv.width,cv.height,0,0,bw,bh);
  ctx.save();
  ctx.setTransform(1,0,0,1,0,0);
  ctx.globalCompositeOperation='lighter';
  ctx.globalAlpha=amt>1?1:amt;
  ctx.drawImage(_bcv,0,0,bw,bh,0,0,cv.width,cv.height);
  ctx.restore();
}"""

C_OLD = """  if(AUTO.dbg){AUTO.dbgT=[dbg1,dbg2,lumMean()];}

  drawProfile(cel,sel);"""
C_NEW = """  if(AUTO.dbg){AUTO.dbgT=[dbg1,dbg2,lumMean()];}
  /* 泛光放在测光之后：自动曝光量的是「墨」，泛光不能进闭环（见 bloomPass 注释）。 */
  bloomPass(R.bloom);

  drawProfile(cel,sel);"""

D_OLD = """      <div class="row">
        <div class="lab"><span>亮度</span><span class="v" id="vAL">0.50</span></div>
        <input type="range" id="sAL" min="0.08" max="1" step="0.01" value="0.5">
      </div>"""
D_NEW = """      <div class="row">
        <div class="lab"><span>亮度</span><span class="v" id="vAL">0.50</span></div>
        <input type="range" id="sAL" min="0.08" max="1" step="0.01" value="0.5">
      </div>
      <div class="row">
        <div class="lab"><span>泛光 · 流光</span><span class="v" id="vBLM">0.55</span></div>
        <input type="range" id="sBLM" min="0" max="1.5" step="0.05" value="0.55">
        <div class="hint">把整幅缩到 1/3 再放大叠回（加色混合）⟹ 细线融合成有体积感的辉光。
          <b>0 = 关</b>（回到旧观感）。调大会让交叉处堆成亮斑，像参考图的「流光」。</div>
      </div>"""

E_OLD = """bind('sAL','vAL','al',f2);"""
E_NEW = """bind('sAL','vAL','al',f2);
bind('sBLM','vBLM','bloom',f2);"""


def main():
    dry = '--dry' in sys.argv
    d = open(P, 'rb').read().decode('utf-8')
    if 'function bloomPass(' in d:
        print('ALREADY PATCHED — 幂等，未改动')
        return 0
    for name, old in (('A', A_OLD), ('B', B_OLD), ('C', C_OLD), ('D', D_OLD), ('E', E_OLD)):
        c = d.count(old)
        assert c == 1, 'anchor %s count=%d' % (name, c)
    d2 = d.replace(A_OLD, A_NEW).replace(B_OLD, B_NEW).replace(C_OLD, C_NEW) \
          .replace(D_OLD, D_NEW).replace(E_OLD, E_NEW)
    b = d2.encode('utf-8')
    if dry:
        print('DRY ok: %d -> %d' % (len(d.encode()), len(b)))
        return 0
    with open(P, 'r+b') as f:
        f.seek(0)
        f.write(b)
        f.truncate()
    raw = open(P, 'rb').read()
    print('WROTE %d  md5 %s  CRLF %d' % (len(raw), hashlib.md5(raw).hexdigest()[:10], raw.count(b'\r\n')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
