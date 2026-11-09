# -*- coding: utf-8 -*-
"""v9.16b：bloom 升级为**双尺度**（1/3 锐光 + 1/10 弥散光雾）。

单尺度（1/3）只让线变亮变柔，仍是一根根细线；
参考图那种「流光」需要一层大半径的低频光雾。1/10 缩小相当于 ~10 px 模糊，
成本仍然只有两次 drawImage（离屏 canvas 缓存，尺寸不变就不重分配）。

亮色主题下线条是深色，lighter 加色对深色几乎是空操作 ⟹ 亮色自动收成 0.45 权重，
不会把白底冲成一片。
"""
import hashlib
import os
import sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 '..', 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

OLD = """var _bcv=null,_bcx=null;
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

NEW = """var _bcv=[null,null],_bcx=[null,null];
/* 两个尺度：1/3 ≈ 3px 锐光（让线本身发亮）；1/10 ≈ 10px 弥散（整团化开成光雾）。
   权重分开给：锐光负责「亮」，弥散负责「体积」；加起来观感最接近参考图的流光。 */
var BLOOM_DIV=[3,10], BLOOM_W=[0.60,0.46];
function bloomPass(amt){
  if(!(amt>0)||!W||!H) return;
  var lightish=document.body.classList.contains('light');
  for(var i=0;i<2;i++){
    var dv=BLOOM_DIV[i], wt=BLOOM_W[i]*(lightish?0.45:1);
    var a=amt*wt; if(a<=0.002) continue;
    if(!_bcv[i]){_bcv[i]=document.createElement('canvas');_bcx[i]=_bcv[i].getContext('2d');}
    var bw=Math.max(6,Math.round(cv.width/dv)), bh=Math.max(6,Math.round(cv.height/dv));
    if(_bcv[i].width!==bw||_bcv[i].height!==bh){_bcv[i].width=bw;_bcv[i].height=bh;}
    var bx=_bcx[i];
    bx.globalCompositeOperation='source-over';
    bx.clearRect(0,0,bw,bh);
    bx.drawImage(cv,0,0,cv.width,cv.height,0,0,bw,bh);
    ctx.save();
    ctx.setTransform(1,0,0,1,0,0);
    ctx.globalCompositeOperation='lighter';
    ctx.globalAlpha=a>1?1:a;
    ctx.drawImage(_bcv[i],0,0,bw,bh,0,0,cv.width,cv.height);
    ctx.restore();
  }
}"""


def main():
    dry = '--dry' in sys.argv
    d = open(P, 'rb').read().decode('utf-8')
    if 'BLOOM_DIV' in d:
        print('ALREADY PATCHED — 幂等，未改动')
        return 0
    c = d.count(OLD)
    assert c == 1, 'anchor count=%d' % c
    b = d.replace(OLD, NEW).encode('utf-8')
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
