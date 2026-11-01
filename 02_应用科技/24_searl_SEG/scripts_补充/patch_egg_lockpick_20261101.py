# -*- coding: utf-8 -*-
"""patch_egg_lockpick_20261101.py —— 锁相档真的去挑「k 圈那条」

根因（实测 2026-11-01）：
  finishBothHalves() 只取 orbAll[0]，而 orbAll 是按**映射阶数 N**排序的
  （注释自己写着「N=1 的最简单、最像一个闭合的环」）—— **它从不看绕轴圈数**。
  所以 k=3 改的只是 Ω₀，画出来的仍是「最简单那条」（1 圈）。
  再叠加上等密每帧改 Ω₀，就成了老师截图那一幕。

同时实测到 Ω₀ 与「解集里有哪些圈数」不是单调对应：
  Ω₀=7.2→1 圈、10.8→有 3 圈、14.4→2 圈、18→有 3 圈、21.6→上半 0 条、25.2→有 3 圈、28.8→6 圈
⟹ 解完必须**按 |turns−k| 重挑**，挑不到再调 Ω₀ 重解（最多三次尝试）。
"""
import io
import sys

P = r'koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html'
DRY = '--dry' in sys.argv

raw = io.open(P, 'rb').read()
t = raw.decode('utf-8')

SUBS = []

# ---------------------------------------------------------------- ① 取消进行中的标定
SUBS.append((
    """  LOCK_HOLD=true;
  if(R.symLock){
    symStop();""",
    """  LOCK_HOLD=true;
  /* 除了「已经标定完（symLock）」，还要处理「正在标定（symJob）」——否则标定在
     用户点完 k 之后才收尾，symDone 会把 symLock 重新置真（状态与按钮对不上）。 */
  if(R.symLock||symJob){
    symStop();"""))

# ---------------------------------------------------------------- ② 挑解函数
SUBS.append((
    """/* 锁相到整数 k（快捷按钮 / 松手自动解都走这里）—— 会把滑块同步过去 */""",
    """/* 在解集里按**实测绕轴圈数**挑最接近 k 的一条（上/下半各挑一条）。
   ★ 这是「k=3 却只画 1 圈」的第二层原因：finishBothHalves() 取的是 orbAll[0]，
     而 orbAll 按映射阶数 N 排序（N=1 的「最简单、最像闭合环」），**与绕轴圈数无关**。
     实测同一组参数、同一个 Ω₀ 的解集里同时存在 1 圈与 3 圈的轨道 ⟹ 必须按 turns 挑。 */
function lockPickBest(k){
  var bU=null,dU=1e9,bD=null,dD=1e9,i,p,o,d;
  for(i=0;i<orbAll.length;i++){
    p=orbAll[i]; o=p.orb;
    if(!o||o.turns===undefined||!isFinite(o.turns)) continue;
    d=Math.abs(o.turns-k);
    if(p.zsec>0){ if(d<dU){dU=d;bU=p;} }
    else if(p.zsec<0){ if(d<dD){dD=d;bD=p;} }
  }
  if(bU){ orbN=orbAll.indexOf(bU); ORB=bU.orb; }
  if(bD){ ORB_DN=bD.orb; }
  ZSEC=secUp();
  return {up:bU,dn:bD, dU:bU?dU:null, dD:bD?dD:null,
          turnsU:bU?bU.orb.turns:null, turnsD:bD?bD.orb.turns:null,
          nAll:orbAll.length};
}
/* 锁相到整数 k（快捷按钮 / 松手自动解都走这里）—— 会把滑块同步过去 */"""))

# ---------------------------------------------------------------- ③ 回调：挑 → 挑不到再调 Ω₀
OLD_CB = """    solveBothHalvesAsync(function(msg){fillOrb('⏳ '+msg);},function(n){
      /* ★ 自洽校正：Ω₀* 只在 EPS=0 时才是常数。EPS=0.055 的 m=3 项把 φ 耦合进 (ρ,z)，
         轨道形状随 Ω₀ 变 ⟹ I=∫dt/(ρ+rc)^1.5 变 ⟹ 「一个回环=1 圈」的 Ω₀*=2π/I 也跟着变。
         实测（k=3）：按旧 Ω₀*=4.8 设到 14.4，解出来只有 **2.0000 圈**（少一整圈）。
         解法：拿解出轨道自带的 omSingle（=2π/I，就是这条轨道的实测单环 Ω₀）重设
         Ω₀ = omSingle·k，再解一次；最多两轮，避免死循环。 */
      if(n&&ORB&&ORB.omSingle&&ORB.omSingle>0.5&&fixPass<2&&
         ORB.turns!==undefined&&Math.abs(ORB.turns-LKK)>0.02){
        OML=ORB.omSingle;
        P.OM0=OML*LKK; R.OM0=P.OM0;
        ensureOmRange(P.OM0); setSlider('sOM',P.OM0);
        applyLockK(true,fixPass+1);
        return;
      }
      if(n){orbShow=true;
        document.getElementById('btnOrbShow').className='gh on';
        document.getElementById('btnOrbShow').textContent='高亮 开';}
      showOrbBox();fillLock();fillLockK();fillView();
    });"""

NEW_CB = """    solveBothHalvesAsync(function(msg){fillOrb('⏳ '+msg+(fixPass?'　（第 '+(fixPass+1)+' 次校正）':''));},
                    function(n){
      /* ★ 解完先**按实测圈数重挑**（见 lockPickBest 顶部注释：默认只取「最简单那条」）。 */
      var pk=lockPickBest(LKK);
      var dU=(pk&&pk.dU!==null)?pk.dU:1e9;
      if(dU>0.02 && fixPass<2){
        /* 挑不到就调 Ω₀ 再解。实测（默认参数）三条路：
           pass0 比例校正 Ω₀×LKK/turns —— Ω₀ 与圈数并非严格线性（实测 10.8 就出 3 圈、
                 14.4 只出 2 圈），比例校正常一步到位，但也会过冲；
           pass1 降一档 Ω₀×0.78 —— Ω₀ 高时上半经常整片无解（实测 21.6：上半 0 条）；
           pass2 抬回 Ω₀×1.15 —— 降档后又掉到低圈数区间时的补偿。
           三次都挑不到就如实显示「最接近的那条」，不再假装。 */
        var om=P.OM0;
        if(fixPass===0 && pk&&pk.up && pk.turnsU>1e-6) om=om*LKK/pk.turnsU;
        else if(fixPass===0) om=om*0.78;
        else if(fixPass===1) om=om*1.15;
        P.OM0=Math.max(0.5,om); R.OM0=P.OM0;
        ensureOmRange(P.OM0); setSlider('sOM',P.OM0);
        if(R.rigid)P.WR=P.OM0/Math.pow(0.5*P.R+P.RC,1.5);
        applyLockK(true,fixPass+1);
        return;
      }
      if(n){orbShow=true;
        document.getElementById('btnOrbShow').className='gh on';
        document.getElementById('btnOrbShow').textContent='高亮 开';}
      showOrbBox();fillLock();fillLockK();fillView();
    });"""
SUBS.append((OLD_CB, NEW_CB))

fail = 0
for i, (old, new) in enumerate(SUBS, 1):
    c = t.count(old)
    print('  %s #%d count=%d  %s' % ('OK ' if c == 1 else 'BAD', i, c,
                                     old.strip().splitlines()[0][:60]))
    if c != 1:
        fail += 1
    elif not DRY:
        t = t.replace(old, new, 1)

if fail:
    print('\n%d 个锚点不唯一 ⟹ 未写盘' % fail)
    sys.exit(1)
if DRY:
    print('\n干跑通过')
    sys.exit(0)

out = t.encode('utf-8')
with io.open(P, 'r+b') as f:
    f.seek(0); f.write(out); f.truncate()
print('\n写盘: %d -> %d B (%+d)' % (len(raw), len(out), len(out) - len(raw)))
