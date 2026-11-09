# -*- coding: utf-8 -*-
"""patch_egg_substep_20261105.py —— v9.49 超步自适应（局部步长减半重算）

问题：严格逆时档下软壁恢复力反号 ⇒ 粒子被指数推出壳外。这本身是真的，
      但 `integrateP` 一步跨 0.68R，被画成一条**僵直长线**，看着像画错。
做法：不在绘制端修补，而是在积分里做**局部步长自适应** ——
      一步位移 > subCap 就退回原地、步长减半重算（总时长 nsteps*dt 不变）。

🔴 三处必须同时改，少一处就静默失效：
   ① 循环条件从「步数」改成「时间到 tEnd」，否则减半后步数不够、轨迹被截断；
   ② h2/h6 原本在循环外算一次（h2=dt*0.5、h6=dt/6），h 变了必须每步重算；
   ③ 后半段 `var dl=Math.sqrt(dvx...)` 复用 dl0，别算两遍（两处不一致会漂）。
"""
import io, os, shutil, hashlib

SRC = '黄金极限蛋外鞘_呼吸渐变动画.html'
out = io.open(SRC, encoding='utf-8', newline='').read()
orig_len = len(out)

A1 = "  var x=st[0],y=st[1],z=st[2],t=0,np=0,h=dt,h2=dt*0.5,h6=dt/6;"
B1 = """  /* ★ v9.49 超步自适应（局部步长减半）：严格逆时档下软壁恢复力反号，
     粒子被指数推出壳外 —— 那是真的（实测 16 段端点确在壳外），但 RK4 一步
     跨 0.68R 会被画成一条僵直长线，看着像把线画到外面去了。
     ⇒ 一步位移超过 subCap 就**退回原地、步长减半重算**，总时长 tEnd 不变。
     只改积分精度、不改物理：该出去的还是出去，只是画成弧线而不是直线。
     subCap=0.05·R ≈ 正常步长的 3 倍，实测只碰到十几步，开销可忽略。 */
  var tEnd=nsteps*dt, hMin=dt/64, subCap=0.05*R;
  var x=st[0],y=st[1],z=st[2],t=0,np=0,h=dt,h2=dt*0.5,h6=dt/6;"""

A2 = """  for(var n=0;n<nsteps;n++){
    var t2=t+h2,t3=t+h;"""
B2 = """  for(var n=0;n<nsteps*8&&t<tEnd-1e-12;n++){
    h2=h*0.5;h6=h/6;              /* ★ h 会变，必须每步重算（原先是循环外算一次） */
    var t2=t+h2,t3=t+h;"""

A3 = """    x+=dvx;y+=dvy;z+=dvz;
    t+=h;"""
B3 = """    x+=dvx;y+=dvy;z+=dvz;
    t+=h;
    /* ★ 超步检测：算完才发现跨太远，就整步回退（x/y/z/t 全在步末才更新，故可逆） */
    var dl0=Math.sqrt(dvx*dvx+dvy*dvy+dvz*dvz);
    if(dl0>subCap && h>hMin*1.0000001){
      x-=dvx;y-=dvy;z-=dvz;t-=h;h*=0.5;n--;continue;
    }
    /* 回到常速区就把步长慢慢放回去（1.6× 避免抖着加不上去） */
    if(h<dt && dl0<subCap*0.45) h=Math.min(dt,h*1.6);"""

A4 = "    var dl=Math.sqrt(dvx*dvx+dvy*dvy+dvz*dvz), vv=dl/h;"
B4 = "    var dl=dl0, vv=dl/h;      /* ★ 复用上面算过的 dl0，别再算一遍（两处不一致会漂） */"

for a in (A1, A2, A3, A4):
    n = out.count(a)
    assert n == 1, '片段出现 %d 次: %r' % (n, a[:48])

new = out.replace(A1, B1).replace(A2, B2).replace(A3, B3).replace(A4, B4)
assert new != out
assert new.count('tEnd-1e-12') == 1
assert new.count('h2=h*0.5;h6=h/6;') == 1
assert new.count('dl0') == 5, new.count('dl0')

tmp = SRC + '.tmp'
io.open(tmp, 'w', encoding='utf-8', newline='').write(new)
back = io.open(tmp, encoding='utf-8', newline='').read()
assert back == new, '读回不一致'
assert '\r' not in back, 'CRLF 混入'

# 原地截断写，保 inode 与镜像硬链
with io.open(SRC, 'w', encoding='utf-8', newline='') as f:
    f.write(new)
print('bytes', orig_len, '->', len(new))
print('md5', hashlib.md5(new.encode('utf-8')).hexdigest()[:12])
os.remove(tmp)
