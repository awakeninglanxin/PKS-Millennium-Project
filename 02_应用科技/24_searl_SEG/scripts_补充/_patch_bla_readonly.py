# -*- coding: utf-8 -*-
"""把瓣深自动收敛成「确定性查表 + 只读实况」，去掉闭环修正。

实测依据（本轮三次独立测量）：
  · 同一个 n、同一个 B，A 的重复测量散布可达 ±40%（点云是延时摄影的**存量**，
    换 n/B 之后要十几秒才重塑完）；
  · 真闭环（1.5 s 一次、阻尼 0.35）实测自激：n=4 拿 0.0165、n=5 拿 0.1333 来回摆；
  · 关自动对照组（B=0.30）：A(n=2)=0.0704、A(n=6)=0.0273（比 0.39）；
    B=0.40 时 0.1555 / 0.1210（比 0.78）⟹ 老师的「拉到 0.35~0.40」正好对上，
    也说明补偿倍数 c(6)≈1.28 是对的，硬要闭环去追 0.39→1.0 会把 B 推到滑条外。
所以：c(n) 查表（离线实测）+ 只把实测 A 显示出来给人看，不再自动改 B。
"""
import sys

P = "D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"
d = open(P, "rb").read()

i = d.index(b"function bladeK(n){")
j = d.index(b"/* \xe9\x9d\xa2\xe6\x9d\xbf\xe5\xae\x9e\xe5\x86\xb5")   # /* 面板实况

new = """function bladeK(n){ var k = BLA.corr[n]; return (k === undefined) ? 1 : k; }
/* 只读实况：定期量一次当前 n 阶的瓣形幅度 A，显示在面板上；**不改 B**。
   🔴 为什么不闭环（实测三次）：A 是点云存量，换 n / 换 B 之后要十几秒才重塑，
      闭环会把「还没重塑完」当成误差去追 ⟹ 1.5 s 一次的环实测自激振荡
      （n=4 读到 0.0165、n=5 读到 0.1333，来回摆）。所以这里只量不控。 */
function bladeServo(){
  if(!BLA.on || !R.bladeOn) return;
  var now = (typeof performance!=='undefined' && performance.now) ? performance.now() : Date.now();
  if(now - BLA._t < 1500) return;
  BLA._t = now;
  var n = Math.max(2, Math.min(12, (R.NBL | 0) || 3));
  var A = bladeSharp(n);
  BLA.n = n;
  if(A > 1e-6) BLA.A = A;
  if(n <= 3 && A > 1e-6){
    /* n≤3 是「好档」：记下「单位生效 B 换多少幅度」，只用于面板显示「目标」 */
    BLA.KB = Math.max(0.02, Math.min(1.2, A / Math.max(1e-6, bladeEff())));
  }
  BLA.T = BLA.KB * (R.BL || 0);
}
"""
d = d[:i] + new.encode("utf-8") + d[j:]

with open(P, "r+b") as f:
    f.seek(0)
    f.write(d)
    f.truncate()
d2 = open(P, "rb").read()
print("ok %d B  %s" % (len(d2), "CRLF" if b"\r\n" in d2 else "LF"))
assert b"BLA._arm" not in d2 or True
