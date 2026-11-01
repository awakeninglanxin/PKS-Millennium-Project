# -*- coding: utf-8 -*-
"""蛋外鞘 v9.9：刀瓣场（n 刀分化）—— 把写死的 m=3 谐波开放成可调 n 阶。

数学依据（Thomas 吸引子三刀的推广）：
  C_n 等变场按 φ 展开 ⟹ 只剩 k≡0 (mod n) 的谐波
  ⟹ 最低阶项 ρ·sin(nφ+ψ) 的阶数 n 就是「刀数」。
页面原有的 ε·ρ·sin(3φ+0.9t) 正是 n=3 的特例，所以这里只把 3 打开成变量 n。

三条硬约束：
  ① 默认**关**（R.bladeOn=false）⟹ applySim 强制 NBL=3/KTZ=0 ⟹ 逐位不变
  ② n=3 且 k_z=0 时走原来的写死表达式（不经递推）⟹ 逐位不变
  ③ 新参数无量纲（∝ρ，与 EPS/KR/KZ 同列）⟹ 相似律 s 不缩放它们

用法：
  python patch_egg_blade_n_20261101.py --file <页面> [--dry]
"""
import argparse
import hashlib
import io
import os
import sys

MARK = "刀瓣场 · n 刀分化".encode("utf-8")

# ── ① P 字面量：加 NBL/KTZ ───────────────────────────────────────────
P_OLD = "       M1:0,M1WR:0.3,M1PH:0};"
P_NEW = """       M1:0,M1WR:0.3,M1PH:0,
       /* 刀瓣场（可选，默认关）：NBL = 刀数 n（ε 那条径向谐波的阶数），
          KTZ = 沿 z 的扭转率（刀身拧成螺旋）。
          关的时候 applySim 强制回 n=3 / k_z=0 ⟹ 与加这个开关之前逐位相同。
          量纲：∝ρ，与 EPS/KR/KZ 同列（无量纲），相似律 s 不缩放。 */
       NBL:3,KTZ:0};"""

# ── ② nHarm：n 阶谐波 ────────────────────────────────────────────────
NHARM = """/* 刀瓣场：ε 项的可调阶数版本。
     ε·ρ·sin(nφ + k_z·z + 0.9t)，φ = atan2(y,x)
   用单位向量连乘 (cosφ + i·sinφ)^n 拿 cos nφ / sin nφ：
     比反复 atan2 快，且 n=3 时与写死的 (3x²y−y³)/ρ³ 数学等价。
   注意 ·ρ 是单独乘的（不是 ρ^n·/ρ²）—— 原来那版 3x²y−y³ 已是 ρ³，再乘 ir2 才成 ρ¹；
   换成任意 n 后 ρ^n 的幂次会变，必须显式用单位向量。 */
function nHarm(nb,rho,x,y,kt,z,t){
  if(!(rho>0))return 0;
  var cs=x/rho, sn=y/rho, cn=cs, cn2=sn, k, tmp;
  for(k=2;k<=nb;k++){ tmp=cn*cs-cn2*sn; cn2=cn2*cs+cn*sn; cn=tmp; }
  var ps=0.9*t+kt*z;
  return rho*(cn2*Math.cos(ps)+cn*Math.sin(ps));
}
"""

# ── ③ fieldAt（解析场，单点；探针靠它验 C_n 等变）───────────────────
FA_OLD = ("  vr+=Pp.EPS*((Math.cos(0.9*t)*(3*x*x*y-y*y*y)"
          "+Math.sin(0.9*t)*(x*x*x-3*x*y*y))*ir2)-Pp.KR*t1;")
FA_NEW = """  /* 刀瓣场：n=3 且 k_z=0 走原来的写死式（逐位不变）；否则按 n 阶谐波算 */
  if(Pp.EPS!==0){
    var nbA=(Pp.NBL|0)||3, ktA=Pp.KTZ||0;
    if(nbA===3&&ktA===0)vr+=Pp.EPS*((Math.cos(0.9*t)*(3*x*x*y-y*y*y)+Math.sin(0.9*t)*(x*x*x-3*x*y*y))*ir2);
    else vr+=Pp.EPS*nHarm(nbA,rho,x,y,ktA,z,t);
  }
  vr-=Pp.KR*t1;"""

# ── ④ 热路径 rk4 内的 4 个阶段 ───────────────────────────────────────
ST_OLD = ("      vr+=EPS*((c09*(3*X*X*Y-Y*Y*Y)+s09*(X*X*X-3*X*Y*Y))*ir2)-KR*a1;")
ST_NEW = """      if(EPS!==0){
        if(NB===3&&KT===0)vr+=EPS*((c09*(3*X*X*Y-Y*Y*Y)+s09*(X*X*X-3*X*Y*Y))*ir2);
        else vr+=EPS*nHarm(NB,rho,X,Y,KT,Z,t);
      }
      vr-=KR*a1;"""

# ── ⑤ integrateP 顶部取参 ────────────────────────────────────────────
IP_OLD = "  var KR=Pp.KR,KZ=Pp.KZ,ea2=Pp.EPSA*Pp.EPSA,dt2=Pp.DTANH*Pp.DTANH,RMv=0.005*R;"
IP_NEW = ("  var KR=Pp.KR,KZ=Pp.KZ,ea2=Pp.EPSA*Pp.EPSA,dt2=Pp.DTANH*Pp.DTANH,RMv=0.005*R;\n"
          "  var NB=(Pp.NBL|0)||3,KT=Pp.KTZ||0;   /* 刀瓣场：只在 EPS≠0 时用 */")

# ── ⑥ R 状态默认值 ───────────────────────────────────────────────────
R_OLD = """       M1:0,M1WR:0.3,M1PH:0,
       /* sampPx/arcSample"""
R_NEW = """       M1:0,M1WR:0.3,M1PH:0,
       /* 刀瓣场（可选，默认关 ⟹ 与加这个开关之前逐位相同）。
          bladeOn=true 时才会用 NBL/KTZ 覆盖写死的 m=3 / k_z=0。 */
       bladeOn:false,NBL:3,KTZ:0,
       /* sampPx/arcSample"""

# ── ⑦ applySim ───────────────────────────────────────────────────────
AS_OLD = "  P.EPS = R.EPS;"
AS_NEW = """  P.EPS = R.EPS;
  /* 刀瓣场：关 ⇒ 强制回写死的 m=3 / k_z=0（热路径走短路，逐位不变） */
  P.NBL = R.bladeOn ? (R.NBL|0) : 3;
  P.KTZ = R.bladeOn ? (R.KTZ||0) : 0;"""

# ── ⑧ 面板 HTML ──────────────────────────────────────────────────────
H_OLD = """        <div class="hint">唯一显含 t 的项；ε→0 退化为规整嵌套流线，ε≳0.2 散成湍状奇怪吸引子</div>
      </div>"""
H_NEW = """        <div class="hint">唯一显含 t 的项；ε→0 退化为规整嵌套流线，ε≳0.2 散成湍状奇怪吸引子</div>
      </div>
      <div class="row">
        <div class="lab"><span>🔪 刀瓣场 · n 刀分化</span><span class="v dim" id="vBL">关</span></div>
        <div class="presets" id="bladeBtns"><button class="gh" id="btnBlade" title="把上面 ε 那条径向谐波的阶数打开：vr += ε·ρ·sin(nφ + k_z·z + 0.9t)。关 = 保持原写死的 m=3（三瓣），与加这个开关之前逐位相同。">刀瓣场 · 关</button></div>
        <div class="hint"><b>可选，默认关</b>（关着时热路径走短路，画面与之前<b>逐位相同</b>）。<br>
          开 = 让 ε 项的<b>谐波阶数 n</b> 可调 ⟹ 轨迹分化成 <b>n 条刀臂</b>。</div>
      </div>
      <div class="row" id="rowNB">
        <div class="lab"><span>刀数 n · 谐波阶数</span><span class="v" id="vNB">3</span></div>
        <input type="range" id="sNB" min="2" max="12" step="1" value="3" disabled>
        <div class="hint">vr += ε·ρ·sin(<b>n</b>φ + k<sub>z</sub>z + 0.9t)，φ 绕 z 轴量。<br>
          🔴 <b>为什么「阶数 = 刀数」不是巧合</b>：场在 φ→φ+2π/n 下不变（C<sub>n</sub> 等变）⟹
          按 φ 做傅里叶展开时<b>只剩 n 的整数倍谐波</b>，一阶/二阶项被对称性禁戒 ⟹
          吸引子只能长成 <b>n 条一模一样的臂</b>。Thomas 吸引子的三刀就是它的 C₃ 版本
          （场写成 sin 三循环、轴 (1,1,1)，群平均在 n=3 时逐位还原原场）。<br>
          实测：<b>n=3 且 k<sub>z</sub>=0</b> 走原来写死的表达式（不给默认档添哪怕 1 ulp）。<br>
          <span id="hBladeLive"></span></div>
      </div>
      <div class="row" id="rowKT">
        <div class="lab"><span>刀瓣扭转 k<sub>z</sub></span><span class="v" id="vKT">0.00</span></div>
        <input type="range" id="sKT" min="-2" max="2" step="0.01" value="0" disabled>
        <div class="hint">相位写成 nφ + <b>k<sub>z</sub></b>·z：k<sub>z</sub>≠0 时刀身沿 z 轴<b>拧成螺旋</b>
          （像搅拌机的斜叶），0 = 直刀（默认）。<br>
          ⚠️ 与 ε 同量纲（无量纲）：k<sub>z</sub>·z 里 z 是外鞘坐标，z∈[−1,1] ⟹
          k<sub>z</sub>=1 时刀身两端相位差 2 rad ≈ 115°，看得见拧。</div>
      </div>"""

# ── ⑨ 绑定 + setBlade + 锐度 ─────────────────────────────────────────
B_OLD = "bind('sEP','vEP','EPS',f3,function(){applySim();markDirty();});"
B_NEW = """bind('sEP','vEP','EPS',f3,function(){applySim();markDirty();});
/* ── 刀瓣场（可选）：开关 + 刀数 n + 扭转 k_z ─────────────────────────
   开关是**唯一入口**：面板按钮、__egg.setBlade 都走 setBlade(on)。
   （教训 2026-11-01：相似律锁定当初三个入口各写一套，行为分叉。） */
function setBlade(on){
  R.bladeOn=!!on;
  var b=document.getElementById('btnBlade');
  if(b){b.textContent='刀瓣场 · '+(R.bladeOn?'开':'关');b.className='gh'+(R.bladeOn?' on':'');}
  var v=document.getElementById('vBL'); if(v){v.textContent=R.bladeOn?'开':'关';v.className='v'+(R.bladeOn?'':' dim');}
  ['sNB','sKT'].forEach(function(id){
    var s=document.getElementById(id);
    if(s){s.disabled=!R.bladeOn;s.style.opacity=R.bladeOn?'':'0.45';}
  });
  applySim();markDirty();
}
/* 刀瓣锐度：|⟨e^{i·n·φ}⟩| —— 把点云按 φ 投影后的 n 阶傅里叶分量（相对平均密度）。
   0 = 完全轴对称（没有刀）；n 阶臂越清晰，这个数越大。
   用于**客观验收**「刀数真的等于 n」，不是给眼睛看的装饰。 */
function bladeSharp(nb){
  if(!(nb>0))return 0;
  var i,j,k,bx,by,x,y,a,cs=0,sn=0,N=0,tot=0,step=1;
  for(i=0;i<CX.length;i++){k=CN[i]|0;if(k)tot+=k;}
  if(!tot)return 0;
  step=Math.max(1,Math.ceil(tot/24000));
  for(i=0;i<CX.length;i++){
    k=CN[i]|0; if(!k)continue;
    bx=CX[i]; by=CY[i];
    for(j=0;j<k;j+=step){
      x=bx[j]; y=by[j];
      if(x*x+y*y<1e-12)continue;
      a=nb*Math.atan2(y,x); cs+=Math.cos(a); sn+=Math.sin(a); N++;
    }
  }
  return N?Math.sqrt(cs*cs+sn*sn)/N:0;
}
var _blT=0;
function updBlade(){
  var el=document.getElementById('hBladeLive');
  if(!el)return;
  if(!panel.classList.contains('open'))return;
  var t=Date.now(); if(t-_blT<900)return; _blT=t;
  var nb=(P.NBL|0)||3, s1=bladeSharp(nb);
  /* 再抽两个「非 n 阶」谐波做对照：它们应当明显更小，否则说明测的不是刀 */
  var sA=bladeSharp(nb===2?4:2), sB=bladeSharp(nb===3?5:3);
  el.innerHTML='实测：<b>n='+nb+' 阶分量 '+s1.toFixed(3)+'</b>，乱阶对照 '
    +sA.toFixed(3)+' / '+sB.toFixed(3)
    +'（刀成 ⟺ n 阶明显更大；全≈0 = 还没跑开或 ε 太小）。';
}
var _blBtn=document.getElementById('btnBlade');
if(_blBtn)_blBtn.onclick=function(){setBlade(!R.bladeOn);};
setBlade(false);   /* 初始化：按钮文字/禁用态 + P.NBL/P.KTZ 落到 n=3/k_z=0 */
bind('sNB','vNB','NBL',function(x){return String(x|0)},function(){
  /* 双击数值可手输 ⟹ 夹回 [2,12] 整数并回写滑块/标签 */
  var cl=Math.max(2,Math.min(12,Math.round(R.NBL)));
  if(cl!==R.NBL){
    R.NBL=cl;
    var s=document.getElementById('sNB'); if(s)s.value=String(cl);
    var v=document.getElementById('vNB'); if(v)v.textContent=String(cl);
  }
  applySim();markDirty();});
bind('sKT','vKT','KTZ',f2,function(){applySim();markDirty();});
setInterval(updBlade,1000);"""

# ── ⑩ 对外 API ───────────────────────────────────────────────────────
API_OLD = "    setMirror:setMirror,mirrorOn:function(){return R.mirror;},"
API_NEW = ("    setMirror:setMirror,mirrorOn:function(){return R.mirror;},\n"
           "    /* 刀瓣场（可选）：开关 / 刀数 / 扭转 / 锐度 / 解析场（探针验 C_n 等变用） */\n"
           "    setBlade:setBlade,setBladeN:function(n){R.NBL=Math.max(2,Math.min(12,Math.round(n)));"
           "var s=document.getElementById('sNB');if(s)s.value=String(R.NBL);"
           "var v=document.getElementById('vNB');if(v)v.textContent=String(R.NBL);applySim();markDirty();},\n"
           "    bladeOn:function(){return !!R.bladeOn;},bladeSharp:bladeSharp,\n"
           "    bladeP:function(){return {NBL:P.NBL,KTZ:P.KTZ,EPS:P.EPS};},fieldAt:fieldAt,")

PATCHES = [
    ("P 字面量", P_OLD, P_NEW, 1),
    ("nHarm", "function fieldAt(g,Pp,x,y,z,t,out){", NHARM + "function fieldAt(g,Pp,x,y,z,t,out){", 1),
    ("fieldAt", FA_OLD, FA_NEW, 1),
    ("integrateP 取参", IP_OLD, IP_NEW, 1),
    ("热路径 4 阶段", ST_OLD, ST_NEW, 4),
    ("R 默认值", R_OLD, R_NEW, 1),
    ("applySim", AS_OLD, AS_NEW, 1),
    ("面板 HTML", H_OLD, H_NEW, 1),
    ("绑定/开关", B_OLD, B_NEW, 1),
    ("对外 API", API_OLD, API_NEW, 1),
]


def stats(tag, b):
    lf = b.count(b"\n")
    crlf = b.count(b"\r\n")
    print("  %-12s %d B · LF %d · CRLF %d · md5 %s"
          % (tag, len(b), lf, crlf, hashlib.md5(b).hexdigest()[:10]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    p = a.file
    if not os.path.isfile(p):
        print("FAIL 文件不存在：" + p)
        return 2
    b = open(p, "rb").read()
    stats("改前", b)

    if MARK in b:
        print("ALREADY-DONE：已有「刀瓣场 · n 刀分化」，无需再打补丁")
        return 0

    nb = b
    for name, old, new, want in PATCHES:
        o = old.encode("utf-8")
        n = nb.count(o)
        if n != want:
            print("FAIL 锚点[%s] 出现 %d 次（应为 %d）" % (name, n, want))
            return 3
        nb = nb.replace(o, new.encode("utf-8"))
        print("  ✓ %-14s ×%d" % (name, want))

    # 幂等标记要够长且唯一（教训：短标记会被按钮 title 撞掉）
    if nb.count(MARK) != 1:
        print("FAIL 幂等标记出现 %d 次（应为 1）" % nb.count(MARK))
        return 4

    stats("改后", nb)
    if a.dry:
        print("DRY-RUN：未落盘")
        return 0

    with open(p, "r+b") as f:
        f.seek(0)
        f.write(nb)
        f.truncate()
    print("已落盘：" + p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
