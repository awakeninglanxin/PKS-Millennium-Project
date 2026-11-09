# -*- coding: utf-8 -*-
"""patch_egg_ovclip3_20261105.py —— 交点残差可判定 + 剖面同步裁剪。

① 二分交点必须能自证落在壳壁上：把 max|ρ−ρe(z)| 记进 OVSTAT.res（探针直接读）。
② 子午剖面的点云也要跳过壳外点，否则三维裁了、剖面还在外面撒点。

🔴 没有 ①，「裁到壳壁」就只能靠肉眼；有 ①，探针能判「交点残差 < 1e-3·R」。
"""
import io, hashlib, os

SRC = '黄金极限蛋外鞘_呼吸渐变动画.html'
out = io.open(SRC, encoding='utf-8', newline='').read()
n0 = len(out)

PAIRS = []

# ① 残差记账：每趟重置，二分结束后记 max|f|
PAIRS.append((
"  var np2=0, pStart=[], pLen=[], pOvf=[], pBx=[], pBy=[], pBz=[], nSkip=0, nOut=0, Lsum=0, qx=0, qy=0;",
"""  var np2=0, pStart=[], pLen=[], pOvf=[], pBx=[], pBy=[], pBz=[], nSkip=0, nOut=0, Lsum=0, qx=0, qy=0;
  OVSTAT.res=0;   /* 本趟截交点的最大残差（世界单位），探针据此判「真的落在壳壁上」 */"""))

PAIRS.append((
"""        var ts=(tOut+tIn)*0.5;
        var cxp=xa+(xb-xa)*ts, cyp=ya+(yb-ya)*ts, czp=za+(zb-za)*ts;""",
"""        var ts=(tOut+tIn)*0.5;
        var cxp=xa+(xb-xa)*ts, cyp=ya+(yb-ya)*ts, czp=za+(zb-za)*ts;
        var fres=Math.sqrt(cxp*cxp+cyp*cyp)-rhoeAt(g,czp);
        if(fres<0)fres=-fres;
        if(fres>OVSTAT.res)OVSTAT.res=fres;"""))

# ② 剖面点云跳过壳外点
PAIRS.append((
"""      for(var j2=0;j2<n;j2+=step){
        var rr=Math.sqrt(bx[j2]*bx[j2]+by[j2]*by[j2]);
        pcx.fillRect(PX(rr)-0.6,PY(bz[j2])-0.6,1.2,1.2);""",
"""      var ovi=OVF[i];
      for(var j2=0;j2<n;j2+=step){
        if(R.ovClip&&ovi&&ovi[j2])continue;   /* ★ 剖面的点云也裁（三维已裁，剖面不许还撒在外面） */
        var rr=Math.sqrt(bx[j2]*bx[j2]+by[j2]*by[j2]);
        pcx.fillRect(PX(rr)-0.6,PY(bz[j2])-0.6,1.2,1.2);"""))

for a, b in PAIRS:
    c = out.count(a)
    assert c == 1, '锚点出现 %d 次（应 1）: %r' % (c, a[:60])

new = out
for a, b in PAIRS:
    new = new.replace(a, b)
assert new != out
assert '\r' not in new
assert new.count('OVSTAT.res') == 3

tmp = SRC + '.tmp'
io.open(tmp, 'w', encoding='utf-8', newline='').write(new)
assert io.open(tmp, encoding='utf-8', newline='').read() == new
with io.open(SRC, 'w', encoding='utf-8', newline='') as f:
    f.write(new)
print('chars %d -> %d' % (n0, len(new)))
print('md5', hashlib.md5(new.encode('utf-8')).hexdigest()[:12])
os.remove(tmp)
