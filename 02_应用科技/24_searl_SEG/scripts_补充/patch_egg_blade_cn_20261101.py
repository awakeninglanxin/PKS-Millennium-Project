# -*- coding: utf-8 -*-
"""蛋外鞘 v9.9c：刀瓣场开启时把**整场**做成严格 C_n 等变。

根因（实测）：页面里两条非轴对称谐波不同阶 ——
    vr 用 m=3（0.9t），vz 用 m=2（0.6t）⟹ 合成场的对称群是 C_gcd(3,2)=C_1，
    根本不是 C₃。所以量出来的「第 k 阶谐波」里 k=2 恒为最大，
    n 阶信号被压到 0.005~0.02（n=2/3/4/5/6/8 全部「峰在 k=2」）。

修法：刀瓣场开着时，vz 那条也换成 n 阶（ω=0.3n，保持「同族行波」的 ω/m≡0.3 规则），
      两条谐波同阶 ⟹ 场严格 C_n 不变 ⟹ 按 φ 展开只剩 n 的整数倍谐波。

关（P.CN=0）时走原来的 m=2 写死式 ⟹ 默认档逐位不变。
"""
import argparse
import hashlib
import os
import sys

MARK = "function nCS".encode("utf-8")

NCS = """/* 刀瓣场 ③：同时给 cos(nφ+k_z z) 与 sin(nφ+k_z z)，供 vr/vz 两条谐波共用。 */
var _cs=[0,0];
function nCS(nb,x,y,rho,kt,z,out){
  if(!(rho>0)){out[0]=1;out[1]=0;return out;}
  var cs=x/rho,sn=y/rho,cn=cs,sn2=sn,k,tmp;
  for(k=2;k<=nb;k++){tmp=cn*cs-sn2*sn;sn2=sn2*cs+cn*sn;cn=tmp;}
  if(kt!==0){var ps=kt*z,cp=Math.cos(ps),sp=Math.sin(ps);
    tmp=cn*cp-sn2*sp;sn2=cn*sp+sn2*cp;cn=tmp;}
  out[0]=cn;out[1]=sn2;return out;
}
"""

VZ_OLD = "      vz+=EPS*Z*((c06*(X*X-Y*Y)-s06*(2*X*Y))*ir2)-KZ*a2+KZ*a3;"
VZ_NEW = """      if(CNF&&EPS!==0){
        /* 刀瓣场：vz 也换成 n 阶 ⟹ 与 vr 同阶，整场严格 C_n 等变 */
        var qz=nCS(NB,X,Y,rho,KT,Z,_cs),wn=0.3*NB*t;
        vz+=EPS*Z*(qz[0]*Math.cos(wn)-qz[1]*Math.sin(wn));
      }else vz+=EPS*Z*((c06*(X*X-Y*Y)-s06*(2*X*Y))*ir2);
      vz-=KZ*a2;vz+=KZ*a3;"""

VZF_OLD = "  vz+=Pp.EPS*z*((Math.cos(0.6*t)*(x*x-y*y)-Math.sin(0.6*t)*(2*x*y))*ir2)-Pp.KZ*t2+Pp.KZ*t3;"
VZF_NEW = """  if(Pp.CN&&Pp.EPS!==0){
    var nbV=(Pp.NBL|0)||3,qzv=nCS(nbV,x,y,rho,Pp.KTZ||0,z,_cs),wv=0.3*nbV*t;
    vz+=Pp.EPS*z*(qzv[0]*Math.cos(wv)-qzv[1]*Math.sin(wv));
  }else vz+=Pp.EPS*z*((Math.cos(0.6*t)*(x*x-y*y)-Math.sin(0.6*t)*(2*x*y))*ir2);
  vz-=Pp.KZ*t2;vz+=Pp.KZ*t3;"""

IP_OLD = "  var NB=(Pp.NBL|0)||3,KT=Pp.KTZ||0,BL=Pp.BL||0;   /* 刀瓣场：EPS 谐波 + 面瓣化 */"
IP_NEW = ("  var NB=(Pp.NBL|0)||3,KT=Pp.KTZ||0,BL=Pp.BL||0,CNF=Pp.CN?1:0;"
          "   /* 刀瓣场：EPS 谐波 + 面瓣化 + 整场 C_n 化 */")

P_OLD = "       NBL:3,KTZ:0,BL:0};"
P_NEW = "       NBL:3,KTZ:0,BL:0,CN:0};"

AS_OLD = "  P.BL  = R.bladeOn ? (R.BL||0) : 0;"
AS_NEW = "  P.BL  = R.bladeOn ? (R.BL||0) : 0;\n  P.CN  = R.bladeOn ? 1 : 0;   /* 1 ⇒ 整场严格 C_n（vz 也换成 n 阶） */"

PATCHES = [
    ("nCS", "var _csx=0;", NCS, 0),      # 占位，见下方特殊处理
]

# 锚点：把 nCS 插在 nCos 之前（nCos 一定存在，因为这是 v9.9b 之后）
NCS_ANCHOR = "/* 刀瓣场 ②：面瓣化用的 cos(nφ + k_z·z)"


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
        print("ALREADY-DONE：已有 nCS"); return 0
    if NCS_ANCHOR.encode("utf-8") not in b:
        print("FAIL 找不到 nCos 锚点（先跑 v9.9b 面瓣化补丁）"); return 3

    nb = b
    steps = [
        ("nCS", NCS_ANCHOR, NCS + NCS_ANCHOR, 1),
        ("vz 4 阶段", VZ_OLD, VZ_NEW, 4),
        ("fieldAt vz", VZF_OLD, VZF_NEW, 1),
        ("integrateP 取参", IP_OLD, IP_NEW, 1),
        ("P 字面量", P_OLD, P_NEW, 1),
        ("applySim", AS_OLD, AS_NEW, 1),
    ]
    for name, old, new, want in steps:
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
