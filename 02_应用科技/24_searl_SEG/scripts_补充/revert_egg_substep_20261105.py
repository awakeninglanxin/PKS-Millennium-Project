# -*- coding: utf-8 -*-
"""revert_egg_substep_20261105.py —— 撤回 v9.49 超步自适应。

实测：加细分后严格逆时档 18 颗粒子 1 s 内全部 |r|>1000 被清空（画面全空），
而旧行为 6 s 后还留 8108 点。这说明「粗步长」在发散区里其实压慢了逃逸，
细分后是**更准但也更没用**。老师要的是「别把线画到壳外」，不是「让粒子快点消失」
⇒ 撤回积分改动，改为纯绘制层裁剪（不动任何数值基线）。
"""
import io, hashlib, os

SRC = '黄金极限蛋外鞘_呼吸渐变动画.html'
out = io.open(SRC, encoding='utf-8', newline='').read()
n0 = len(out)

B1 = out[out.index("  /* ★ v9.49 超步自适应"):out.index("  var x=st[0],y=st[1],z=st[2],t=0,np=0,h=dt,h2=dt*0.5,h6=dt/6;")]
A1 = "  var x=st[0],y=st[1],z=st[2],t=0,np=0,h=dt,h2=dt*0.5,h6=dt/6;"

B2 = """  for(var n=0;n<nsteps*8&&t<tEnd-1e-12;n++){
    h2=h*0.5;h6=h/6;              /* ★ h 会变，必须每步重算（原先是循环外算一次） */
    var t2=t+h2,t3=t+h;"""
A2 = """  for(var n=0;n<nsteps;n++){
    var t2=t+h2,t3=t+h;"""

B3 = """    t+=h;
    /* ★ 超步检测：算完才发现跨太远，就整步回退（x/y/z/t 全在步末才更新，故可逆） */
    var dl0=Math.sqrt(dvx*dvx+dvy*dvy+dvz*dvz);
    if(dl0>subCap && h>hMin*1.0000001){
      x-=dvx;y-=dvy;z-=dvz;t-=h;h*=0.5;n--;continue;
    }
    /* 回到常速区就把步长慢慢放回去（1.6× 避免抖着加不上去） */
    if(h<dt && dl0<subCap*0.45) h=Math.min(dt,h*1.6);"""
A3 = "    t+=h;"

B4 = "    var dl=dl0, vv=dl/h;      /* ★ 复用上面算过的 dl0，别再算一遍（两处不一致会漂） */"
A4 = "    var dl=Math.sqrt(dvx*dvx+dvy*dvy+dvz*dvz), vv=dl/h;"

for b in (B1, B2, B3, B4):
    assert out.count(b) == 1, '待撤片段出现 %d 次: %r' % (out.count(b), b[:50])

new = out.replace(B1, '').replace(B2, A2).replace(B3, A3).replace(B4, A4)
assert new != out
assert 'subCap' not in new and 'dl0' not in new  # tEnd 在 mnRun 里另有同名局部变量，不能当删除判据
assert '\r' not in new

with io.open(SRC, 'w', encoding='utf-8', newline='') as f:
    f.write(new)
print('chars', n0, '->', len(new))
print('md5', hashlib.md5(new.encode('utf-8')).hexdigest()[:12])
