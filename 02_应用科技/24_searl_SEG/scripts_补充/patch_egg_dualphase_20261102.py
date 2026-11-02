# -*- coding: utf-8 -*-
"""patch_egg_dualphase_20261102.py —— v9.22 双线相位差自动求解

老师 2026-11-02（截图「双线相位差 25°」）：
    「这个双线相位差是否不应该固定为 90°，应该自动适应得到的，只要尽量让两个速度
     合并成一个场 v₊ + v₋ = 2v_C，这个值越大越好，得到一个相位差，并且这个相位差
     可能和 刀瓣场 · n 刀分化 这个选项开启后，也会对齐有变化或影响」

先做的是**测量**（`_diag_dualphase.py`，72 档 Δφ × 144 采样点 × 4 个时刻）：
    D(Δφ) = ⟨|u − v₋(同点)|⟩ / ⟨|v₋|⟩,  u = Rot(−Δφ)·v₋(Rot(Δφ)x)
    D=0 ⟺ 两族完美合并成 2v_C。
    无刀瓣    : D ∈ [0, 0.020]，曲线近乎平 ⟹ Δφ 任取
    刀瓣 n=3  : 极小 0/120/240°（D=0.006）；**90° 处 D=1.164 ⟹ 固定 90° 恰是最差档**
    刀瓣 n=4  : 极小 0/90/180/270°
    刀瓣 n=5  : 极小 0/72/144/…（72° 不在 5° 网格上，所以只测到 0 精确）
⟹ 真正规律是 **C_n 对称**：转 360/n 与不转等价，故 360/n 必是极小。
   规则：候选 {0} ∪ {k·360/n} ∪ {180}，取 D ≤ Dmin+0.03 中**最小的非零**（保住双股可见）。

本补丁：HTML（按钮/滑条 + hint 改口径）+ JS（dualPhiD / solveDualPhi / 自动触发）。
"""
import hashlib
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/"
     r"koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")
MARK = "DUALPHI_AUTO"

# ── ① HTML ─────────────────────────────────────────────────────────
OLD_HTML = """        <div class="lab"><span>双线相位差</span><span class="v" id="vDP">90°</span></div>
        <input type="range" id="sDP" min="0" max="180" step="5" value="90">"""
NEW_HTML = """        <div class="lab"><span>双线相位差</span><span class="v" id="vDP">120°</span></div>
        <input type="range" id="sDP" min="0" max="240" step="1" value="120">
        <button class="gh on" id="btnDPA" title="按 C_n 对称自动求解：让两族尽量合并成 v₊+v₋=2v_C。拖滑条即转手动">相位差 自动 开</button>"""

OLD_HINT = """只对「⇄⇄ 双线并绕」有效：σ=−1 那族绕 z 整体转过的角度。
          <b>90° 时两族的臂插在对方空档里</b>，一出一入最清楚；0° 两族从同一点出发（看着重合）；
          180° 等于对径。<br>"""
NEW_HINT = """只对「⇄⇄ 双线并绕」有效：σ=−1 那族绕 z 整体转过的角度。
          <b>默认由「自动」按 C_n 对称求解</b>（不是写死 90°）：判据是让两族尽量合并成一个场
          <b>v₊+v₋=2v_C</b>，即最小化 <b>D = ⟨|错位后的反流速度 − 同点反流速度|⟩ / ⟨|v₋|⟩</b>。
          实测：刀瓣 <b>n=3 → 120°</b>、<b>n=4 → 90°</b>、<b>n=5 → 72°</b>（转 360/n 与不转等价）；
          <b>固定 90° 在 n=3 时恰好是最差档</b>（D≈1.16，好档 0.006）。关刀瓣时 D 曲线近于平
          （0~0.02），此时自动给 120° 只是为了保住双股可见。<br>"""

# ── ② JS：求解器（插在 applySim 之后） ─────────────────────────────
ANCHOR = """  P.LMOD=R.angmom?1:0; P.RHOS=R.rhoS;
}
/* ==================================================================
 * 11d. 双击数值 ⇒ 就地手输（所有带滑条的参数统一支持）"""

JS = """  P.LMOD=R.angmom?1:0; P.RHOS=R.rhoS;
}
/* ==================================================================
 * 10x.【DUALPHI_AUTO】双线相位差自动求解（v9.22，老师 2026-11-02 要求）
 *
 * 老师的口径：相位差不该写死 90°，要「自动适应」—— 只要尽量让两族合并成一个场
 *   v₊ + v₋ = 2v_C；并且开「刀瓣场 · n 刀」后这个差会变。
 *
 * 🔴 目标函数别写反：**同一点**上 v₊+v₋ ≡ 2v_C 是恒等式（v_σ = σ(v−v_C)+v_C），
 *    Δφ 影响的不是同点的和，而是「A 族在 φ 的速度」与「B 族在 φ+Δφ 处、再转回 φ」之差：
 *        D(Δφ) = ⟨|u − v₋(同点)|⟩ / ⟨|v₋|⟩ ,   u = Rot(−Δφ)·v₋(Rot(Δφ)x)
 *    D=0 ⟺ 错位后仍严丝合缝地合并成 2v_C。**D 越小越好**（越接近 2v_C 这个下限）。
 *
 * 实测（scripts_补充/_diag_dualphase.py，72 档 × 144 点 × 4 时刻）：
 *    无刀瓣   D ∈ [0.000, 0.020]，曲线近乎平 ⟹ Δφ 任取（90° 无依据，也谈不上错）
 *    刀瓣 n=3 D 极小在 0/120/240°（0.006）；**90° 处 D=1.164 ⟹ 固定 90° 是最差档**
 *    刀瓣 n=4 D 极小在 0/90/180/270°；n=5 在 0/72/144…（72° 不在 5° 网格上）
 * ⟹ 规律是 **C_n 对称**：转 360/n 与不转等价 ⟹ 360/n 必是极小。
 *
 * 规则：候选 = {0} ∪ {k·360/n, k=1..n−1} ∪ {180}，
 *       在 D ≤ Dmin + 0.03 的候选里取**最小的非零**（非零 = 保住「双股可见」；
 *       0.03 是相对 ⟨|v₋|⟩ 的无量纲容差，实测无刀瓣组 D 全程 ≤0.02 ⟹ 一定落在容差内）。
 * 成本：≤13 个候选 × 108 个采样点 × 2 个时刻 × 2 次 fieldAt ≈ 5~15 ms，参数变了才重算。
 * ⚠️ 只读 fieldAt、不写任何缓冲（`integrateP` 那类会写全局 CX/CY/CZ/CL，不能在这里碰）。
 * ================================================================== */
function dualPhiD(deg,divH){
  var g=GEO||mkGeo(lamNow,P.R), Pp=P;
  var out1=[0,0,0],out2=[0,0,0];
  var Zs=[0.55,1.25,2.05], ETs=[0.30,0.60,0.85], NP=6, TS=[0.0,1.1];
  var a=deg*Math.PI/180, ca=Math.cos(a), sa=Math.sin(a);
  var num=0, den=0, i,j,k,m;
  var keepP=Pp.FLIP;
  for(m=0;m<TS.length;m++){
    var t=TS[m];
    for(i=0;i<Zs.length;i++){
      var z=Zs[i], re=rhoeAt(g,z); if(!(re>0))continue;
      for(j=0;j<ETs.length;j++){
        var rho=ETs[j]*re;
        for(k=0;k<NP;k++){
          var phi=k/NP*Math.PI*2, x=rho*Math.cos(phi), y=rho*Math.sin(phi);
          /* v₋ 在同点（参考） */
          Pp.FLIP=1; fieldAt(g,Pp,x,y,z,t,out2);
          var vn0x=out2[0], vn0y=out2[1], vn0z=out2[2];
          /* v₋ 在 φ+Δφ 处，再转回 φ */
          var x2=x*ca-y*sa, y2=x*sa+y*ca;
          Pp.FLIP=1; fieldAt(g,Pp,x2,y2,z,t,out1);
          var ux= out1[0]*ca+out1[1]*sa,
              uy=-out1[0]*sa+out1[1]*ca,
              uz= out1[2];
          var ex=ux-vn0x, ey=uy-vn0y, ez=uz-vn0z;
          num+=Math.sqrt(ex*ex+ey*ey+ez*ez);
          den+=Math.sqrt(vn0x*vn0x+vn0y*vn0y+vn0z*vn0z)+1e-12;
        }
      }
    }
  }
  Pp.FLIP=keepP;
  return den>0?num/den:0;
}
function solveDualPhi(){
  var n=Math.max(2,Math.min(12,(R.bladeOn?R.NBL:3)|0));
  var cand=[0], k;
  for(k=1;k<n;k++) cand.push(+(360*k/n).toFixed(2));
  cand.push(180);
  /* 去重（n=4 时 180 已在 k=n/2 里） */
  var uniq=[], i;
  for(i=0;i<cand.length;i++) if(uniq.indexOf(cand[i])<0) uniq.push(cand[i]);
  var best=1e9, tab=[];
  for(i=0;i<uniq.length;i++){
    var d=dualPhiD(uniq[i]);
    tab.push([uniq[i],+d.toFixed(5)]);
    if(d<best) best=d;
  }
  /* 合格集：D 不超过最优 + 0.03 ⟹ 取最小的非零（保住双股可见） */
  var pick=0, pickD=best;
  for(i=0;i<tab.length;i++){
    if(tab[i][0]>1e-9 && tab[i][1]<=best+0.03 && (pick===0 || tab[i][0]<pick)){
      pick=tab[i][0]; pickD=tab[i][1];
    }
  }
  if(pick===0){ for(i=0;i<tab.length;i++) if(tab[i][1]===best){pick=tab[i][0];pickD=tab[i][1];break;} }
  return {phi:pick, D:pickD, best:best, n:n, tab:tab};
}
var _dpaTimer=0;
function scheduleDualPhi(){
  if(!R.dualAuto) return;
  if(_dpaTimer) clearTimeout(_dpaTimer);
  _dpaTimer=setTimeout(function(){ _dpaTimer=0; applyDualPhi(); },260);
}
function applyDualPhi(){
  var r=solveDualPhi();
  R.dualPhi=r.phi; R.dualPhiD=r.D; R.dualPhiN=r.n;
  var s=document.getElementById('sDP'); if(s)s.value=String(r.phi);
  var v=document.getElementById('vDP'); if(v)v.textContent=r.phi.toFixed(0)+'\\u00b0';
  var b=document.getElementById('btnDPA');
  if(b){b.textContent='相位差 自动 · '+r.phi.toFixed(0)+'\\u00b0';b.className='gh'+(R.dualAuto?' on':'');}
  markDirty();
  return r;
}
function setDualAuto(on){
  R.dualAuto=!!on;
  var s=document.getElementById('sDP');
  if(s){s.disabled=false;s.style.opacity=R.dualAuto?'1':'1';}
  var b=document.getElementById('btnDPA');
  if(b){b.className='gh'+(R.dualAuto?' on':'');
        b.textContent=R.dualAuto?'相位差 自动 · '+(R.dualPhi|0)+'\\u00b0':'相位差 手动';}
  if(R.dualAuto) applyDualPhi(); else markDirty();
}
/* ==================================================================
 * 11d. 双击数值 ⇒ 就地手输（所有带滑条的参数统一支持）"""

# ── ③ bind：拖滑条即转手动 ─────────────────────────────────────────
OLD_BIND = """bind('sDP','vDP','dualPhi',function(v){return v.toFixed(0)+'\\u00b0';},function(){markDirty();});"""
NEW_BIND = """/* v9.22：手动拖相位差 ⟹ 切到手动（不再自动覆盖）。想回自动点面板上的按钮。 */
bind('sDP','vDP','dualPhi',function(v){return v.toFixed(0)+'\\u00b0';},function(){
  if(R.dualAuto){R.dualAuto=false;var b=document.getElementById('btnDPA');
    if(b){b.className='gh';b.textContent='相位差 手动';}}
  markDirty();});"""

# ── ④ R 默认：dualAuto ─────────────────────────────────────────────
OLD_R = """       dualFlow:true,dualPhi:90,"""
NEW_R = """       dualFlow:true,dualPhi:120,
       /* v9.22【DUALPHI_AUTO】相位差自动求解：按 C_n 对称（360/n）+ 合并判据 D 选值。
          默认开；拖滑条即转手动（R.dualAuto=false），点面板按钮回自动。
          dualPhiD/dualPhiN = 上一次求解的合并误差与所用 n（面板/探针可读）。 */
       dualAuto:true,dualPhiD:-1,dualPhiN:3,"""

# ── ⑤ 触发：applySim 末尾 & __egg 暴露 ────────────────────────────
OLD_APPLY = """  P.LMOD=R.angmom?1:0; P.RHOS=R.rhoS;
}"""
NEW_APPLY = """  P.LMOD=R.angmom?1:0; P.RHOS=R.rhoS;
  /* v9.22：参数一变，相位差要跟着重解（刀瓣 n / BL / EPS / R 都会改最优 Δφ）。
     260 ms 防抖 —— 拖滑条时不会每次都算；只读 fieldAt、不碰渲染缓冲。 */
  scheduleDualPhi();
}"""

OLD_EXPOSE = """    setDualPhi:function(v){setSlider('sDP',v);return R.dualPhi;},
    dualPhi:function(){return R.dualPhi;},"""
NEW_EXPOSE = """    setDualPhi:function(v){setSlider('sDP',v);return R.dualPhi;},
    dualPhi:function(){return R.dualPhi;},
    /* v9.22：相位差自动求解 —— 探针要能「不改状态地」看一次求解结果 */
    dualSolve:solveDualPhi, dualAuto:function(){return !!R.dualAuto;},
    setDualAuto:setDualAuto, dualD:function(){return {D:R.dualPhiD,n:R.dualPhiN};},"""

EDITS = [
    ("HTML 滑条+按钮", OLD_HTML, NEW_HTML),
    ("HTML hint", OLD_HINT, NEW_HINT),
    ("JS 求解器", ANCHOR, JS),
    ("JS bind", OLD_BIND, NEW_BIND),
    ("R 默认", OLD_R, NEW_R),
    ("applySim 触发", OLD_APPLY, NEW_APPLY),
    ("__egg 暴露", OLD_EXPOSE, NEW_EXPOSE),
]


def main():
    b = open(P, "rb").read()
    s = b.decode("utf-8")
    print("BEFORE %d B md5 %s LF %d" % (len(b), hashlib.md5(b).hexdigest()[:10], b.count(b"\n")))
    if MARK in s:
        print("已打过补丁（%s），退出" % MARK)
        return 0
    bad = 0
    for name, old, new in EDITS:
        n = s.count(old)
        print("  %-14s count=%d" % (name, n))
        if n != 1:
            bad += 1
    if bad:
        print("锚点异常 %d 处，未写入" % bad)
        return 1
    for name, old, new in EDITS:
        s = s.replace(old, new, 1)
    assert "function solveDualPhi" in s and "DUALPHI_AUTO" in s
    nb = s.encode("utf-8")
    print("AFTER  %d B md5 %s LF %d" % (len(nb), hashlib.md5(nb).hexdigest()[:10], nb.count(b"\n")))
    with open(P, "r+b") as f:
        f.seek(0)
        f.write(nb)
        f.truncate()
    print("已写入")
    return 0


if __name__ == "__main__":
    sys.exit(main())
