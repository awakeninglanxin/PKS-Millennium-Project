# -*- coding: utf-8 -*-
"""蛋外鞘 v9.9b：刀瓣场的**强**机制 —— 把吸引面（壳）做成 n 瓣。

为什么需要第二套机制：
  实测 `vr += ε·ρ·sin(nφ)` 这种**径向推力**几乎切不出刀 ——
  壳面恢复力 −KR·a1（KR=200）把径向位移在毫秒级压回去，ε=0.2 时
  n 阶谐波对比度只有 0.005~0.02，而 m=2 的 vz 项反倒占了主导
  （实测 n=2/3/4/5/6/8 全都「峰在 k=2」）。

这里改成直接改**吸引半径**：
      a1 = ρ − ( re·(1 + B·cos(nφ + k_z·z)) − RMv )
  壳是强吸引子 ⟹ 轨迹被钉在 n 瓣面上 ⟹ 瓣形必现，B=0 时逐位不变。

B 默认 0、且刀瓣场默认关 ⟹ 两种情形都与旧版逐位相同。
"""
import argparse
import hashlib
import os
import sys

MARK = "function nCos".encode("utf-8")

NCOS = """/* 刀瓣场 ②：面瓣化用的 cos(nφ + k_z·z)。φ 由单位向量连乘求，避免 atan2。 */
function nCos(nb,x,y,rho,kt,z){
  if(!(rho>0))return 1;
  var cs=x/rho,sn=y/rho,cn=cs,cn2=sn,k,tmp;
  for(k=2;k<=nb;k++){tmp=cn*cs-cn2*sn;cn2=cn2*cs+cn*sn;cn=tmp;}
  if(kt===0)return cn;
  var ps=kt*z;
  return cn*Math.cos(ps)-cn2*Math.sin(ps);
}
"""

# 四个阶段里 a1 的算法：插入 reB
A1_OLD = """      var re=Math.sqrt(F),invF=1/F,invF2=invF*invF;
      var a1=rho-(re-RMv);a1=0.5*(a1+Math.sqrt(a1*a1+sig2));"""
A1_NEW = """      var re=Math.sqrt(F),invF=1/F,invF2=invF*invF;
      /* 面瓣化：B≠0 时把吸引半径按 n 瓣调制 ⟹ 轨迹被钉到 n 条棱上 */
      if(BL!==0)re*=1+BL*nCos(NB,X,Y,rho,KT,Z);
      var a1=rho-(re-RMv);a1=0.5*(a1+Math.sqrt(a1*a1+sig2));"""

# fieldAt 里的同一处（单点解析场，探针用）
A1F_OLD = """  var t1=rho-(re-0.005*Pp.R); t1=0.5*(t1+Math.sqrt(t1*t1+sig2));"""
A1F_NEW = """  var reB=re;
  if(Pp.BL)reB*=1+Pp.BL*nCos((Pp.NBL|0)||3,x,y,rho,Pp.KTZ||0,z);
  var t1=rho-(reB-0.005*Pp.R); t1=0.5*(t1+Math.sqrt(t1*t1+sig2));"""

IP_OLD = "  var NB=(Pp.NBL|0)||3,KT=Pp.KTZ||0;   /* 刀瓣场：只在 EPS≠0 时用 */"
IP_NEW = "  var NB=(Pp.NBL|0)||3,KT=Pp.KTZ||0,BL=Pp.BL||0;   /* 刀瓣场：EPS 谐波 + 面瓣化 */"

P_OLD = "       NBL:3,KTZ:0};"
P_NEW = "       NBL:3,KTZ:0,BL:0};"

R_OLD = "       bladeOn:false,NBL:3,KTZ:0,"
R_NEW = "       bladeOn:false,NBL:3,KTZ:0,BL:0,"

AS_OLD = "  P.KTZ = R.bladeOn ? (R.KTZ||0) : 0;"
AS_NEW = "  P.KTZ = R.bladeOn ? (R.KTZ||0) : 0;\n  P.BL  = R.bladeOn ? (R.BL||0) : 0;"

# 面板：在「刀数 n」行之后插入「瓣化幅度 B」行
H_OLD = """      <div class="row" id="rowKT">"""
H_NEW = """      <div class="row" id="rowBL">
        <div class="lab"><span>瓣化幅度 B</span><span class="v" id="vBL2">0.00</span></div>
        <input type="range" id="sBL" min="0" max="0.4" step="0.005" value="0" disabled>
        <div class="hint"><b>这才是能真正切出刀的机制</b>：把<b>吸引面</b>本身做成 n 瓣 ——
          <code>a1 = ρ − re·(1 + B·cos(nφ + k<sub>z</sub>z))</code>。
          壳是强吸引子（K<sub>R</sub>=200）⟹ 轨迹被<b>钉在 n 条棱上</b>，瓣形必然出现。<br>
          🔴 为什么单靠 ε 那项切不出刀（实测）：径向推力被壳面恢复力在毫秒级压回去，
          ε=0.2 时 n 阶对比度只有 0.005~0.02，反倒被 m=2 的 vz 项盖住
          （n=2/3/4/5/6/8 全部「峰在 k=2」）。改吸引面才拉得动。<br>
          B=0 = 关闭（默认，逐位不变）。B≈0.15 起肉眼成瓣，0.3 已经很深。</div>
      </div>
      <div class="row" id="rowKT">"""

B_OLD = "bind('sKT','vKT','KTZ',f2,function(){applySim();markDirty();});"
B_NEW = """bind('sKT','vKT','KTZ',f2,function(){applySim();markDirty();});
bind('sBL','vBL2','BL',f2,function(){applySim();markDirty();});"""

API_OLD = "    bladeOn:function(){return !!R.bladeOn;},bladeSharp:bladeSharp,"
API_NEW = ("    bladeOn:function(){return !!R.bladeOn;},bladeSharp:bladeSharp,\n"
           "    setBladeB:function(v){R.BL=v;var s=document.getElementById('sBL');if(s)s.value=String(v);"
           "var t=document.getElementById('vBL2');if(t)t.textContent=v.toFixed(2);applySim();markDirty();},")

# 开关里要一起禁用 sBL
S_OLD = "  ['sNB','sKT'].forEach(function(id){"
S_NEW = "  ['sNB','sKT','sBL'].forEach(function(id){"

PATCHES = [
    ("nCos", "/* 刀瓣场：ε 项的可调阶数版本。", NCOS + "/* 刀瓣场：ε 项的可调阶数版本。", 1),
    ("a1 面瓣化", A1_OLD, A1_NEW, 4),
    ("fieldAt 面瓣化", A1F_OLD, A1F_NEW, 1),
    ("integrateP 取参", IP_OLD, IP_NEW, 1),
    ("P 字面量", P_OLD, P_NEW, 1),
    ("R 默认值", R_OLD, R_NEW, 1),
    ("applySim", AS_OLD, AS_NEW, 1),
    ("面板 HTML", H_OLD, H_NEW, 1),
    ("绑定", B_OLD, B_NEW, 1),
    ("开关禁用列表", S_OLD, S_NEW, 1),
    ("对外 API", API_OLD, API_NEW, 1),
]


def stats(tag, b):
    print("  %-10s %d B · LF %d · md5 %s"
          % (tag, len(b), b.count(b"\n"), hashlib.md5(b).hexdigest()[:10]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    p = a.file
    if not os.path.isfile(p):
        print("FAIL 文件不存在"); return 2
    b = open(p, "rb").read()
    stats("改前", b)
    if MARK in b:
        print("ALREADY-DONE：已有 nCos，无需再打"); return 0
    nb = b
    for name, old, new, want in PATCHES:
        o = old.encode("utf-8"); n = nb.count(o)
        if n != want:
            print("FAIL 锚点[%s] 出现 %d 次（应为 %d）" % (name, n, want)); return 3
        nb = nb.replace(o, new.encode("utf-8"))
        print("  ✓ %-14s ×%d" % (name, want))
    stats("改后", nb)
    if a.dry:
        print("DRY-RUN：未落盘"); return 0
    with open(p, "r+b") as f:
        f.seek(0); f.write(nb); f.truncate()
    print("已落盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
