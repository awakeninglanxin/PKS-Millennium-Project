# -*- coding: utf-8 -*-
"""补丁167：修补丁166引入的无限递归。
   p22xyE 里调 p22Gap0 → 调 p22y → (eqana) 调 p22xyE → 循环。
   改：新增内联 raw 缝宽函数（不走 amp 分派），secE/xyE 用它取起点基准。"""
import io
P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
src = io.open(P, 'r', encoding='utf-8', newline='').read()
lines=[]
def rep(old,new,tag): lines.append("rep(%s, %s, '%s')"%(repr(old),repr(new),tag))

# 27_: 新增 p27Gap0Raw（用原式 b/k，不经 amp），secE 起点基准改用它
rep("var P27_EK = 0.72;\nfunction p27secE(t){",
    "var P27_EK = 0.72;\n/* ★ 补丁167：起点缝宽基准——原式 b/k 直算，不经 amp 分派（避免递归） */\nfunction p27Gap0Raw(t){\n  if (!(t>1e-9)) return NaN;\n  var bb=2*t/(2*Math.PI*Math.sqrt(t)), kk=1/(2*Math.PI);\n  var d0=bb*bb-4*kk; if(!(d0>=0))return NaN;\n  var s=bb*bb-4*kk*Math.cos(t); if(!(s>0))return NaN;\n  var r1=Math.sqrt(d0),r3=Math.sqrt(s),r2=Math.sqrt(bb*bb+4*kk),sq=Math.sqrt(1+kk*kk);\n  var t1=-(sq*(r2-r1))/(2*kk);\n  var t2=(1/(2*sq))*(((kk*kk-1)/kk)*bb+((kk*kk+1)/kk)*r3)-(bb*(-1+kk*kk)+r1*(1+kk*kk))/(2*kk*sq);\n  return 2*Math.PI*(P27_M*t1+t2+Math.PI/(P27_N+1)) - 2*Math.PI*(2*Math.sin(t)/(bb+r3)-Math.PI/(P27_N+1));\n}\nfunction p27secE(t){", 'p167-27raw')
rep("  var g0 = p27Gap0(t0); if (!(isFinite(g0) && g0>0)) g0 = 10;",
    "  var g0 = p27Gap0Raw(t0); if (!(isFinite(g0) && g0>0)) g0 = 10;   /* ★ 补丁167：用 raw 避免递归 */", 'p167-27use')

# 22_: 新增 p22Gap0Raw（原式 b/k 直算，不经 p22y 的 eqana 分支）
rep("var P22_EK = 0.72;\nfunction p22xyE(t){",
    "var P22_EK = 0.72;\n/* ★ 补丁167：起点缝宽基准——原式 b/k 直算，不经 p22y（避免 eqana 递归） */\nfunction p22Gap0Raw(t){\n  var b=P22_B,k=p22Keff(),a=2*Math.PI,m=P22_M,tm=2*Math.PI/(P22_N+1);\n  if(!(b*b-4*k>=0))return NaN;\n  var s2=b*b-4*k*Math.cos(t); if(!(s2>0))return NaN;\n  var s1=Math.sqrt(b*b-4*k),sq=Math.sqrt(1+k*k);\n  var T1=-(sq*(-s1+Math.sqrt(s2)))/(2*k);\n  var T2=(1/(2*sq))*(((k*k-1)/k)*b+((k*k+1)/k)*Math.sqrt(s2))-(b*(-1+k*k)+s1*(1+k*k))/(2*k*sq);\n  return a*(m*T1+T2+tm) - a*(2*Math.sin(t)/(b+Math.sqrt(s2))-tm);\n}\nfunction p22xyE(t){", 'p167-22raw')
rep("  var g0 = p22Gap0(t0); if (!(isFinite(g0) && g0>0)) g0 = 10;",
    "  var g0 = p22Gap0Raw(t0); if (!(isFinite(g0) && g0>0)) g0 = 10;   /* ★ 补丁167：用 raw 避免递归 */", 'p167-22use')

marker="io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if src.count(marker)!=1: raise SystemExit('write marker %d'%src.count(marker))
block="\n# ===== 补丁167：解析式起点基准改 raw 缝宽，消除 p22 eqana 无限递归 =====\n"+"\n".join(lines)+"\nprint('  + 补丁167：修解析式 p22 eqana 无限递归——起点基准用 p22Gap0Raw/p27Gap0Raw 直算')\n"
src=src.replace(marker,block+marker)
io.open(P,'w',encoding='utf-8',newline='').write(src)
print('PATCH167_OK',len(src))
