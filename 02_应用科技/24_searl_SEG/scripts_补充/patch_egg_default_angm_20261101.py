# -*- coding: utf-8 -*-
"""patch_egg_default_angm_20261101.py —— 三件事一起改

① 自由内落档（L 守恒）**默认开**
② 镜像打开后，画面自转方向自动反向（视觉与 ω→−ω 一致）
③ 修「k=3 但黄线只有 1 圈」的两个真 bug：
   A. 等密每帧覆盖 P.OM0 ⟹ 锁相档 k 失效（用户截图就是这一种）
   B. Ω₀* 被解算结果自我刷新 ⟹ Ω₀ 与 k 脱钩（实测 k=3 只解出 2.0000 圈）

写盘一律 r+b，幂等靠锚点 assert count==1。
"""
import io
import sys

P = r'koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html'
DRY = '--dry' in sys.argv

raw = io.open(P, 'rb').read()
t = raw.decode('utf-8')

SUBS = []

# ------------------------------------------------------------------ ① 默认开
SUBS.append((
    """       /* angmom：自由内落档（可选，默认关）。开 ⇒ 环向角速度由角动量守恒给出""",
    """       /* angmom：自由内落档。**2026-11-01 起默认开**（老师要求）—— 环向角速度由角动量守恒给出"""))

SUBS.append((
    """       angmom:false,rhoS:0,""",
    """       angmom:true,rhoS:0,"""))

SUBS.append((
    """        <button class="gh" id="btnAngM">自由内落档（L 守恒） 关</button>""",
    """        <button class="gh on" id="btnAngM">自由内落档（L 守恒） 开</button>"""))

SUBS.append((
    """      <div class="row" id="rowRhoS" style="display:none">""",
    """      <div class="row" id="rowRhoS">"""))

# 自由内落默认开 ⟹ P 也要同步设好（不能只靠 applySim 的调用时机）
SUBS.append((
    """syncRotUI();fillAngmNote();
/* 锁相档：Ω₀ = Ω₀*·k ⇒ 恰好 k 圈（离线实测 4.8/9.6/14.4 → 1/2/3 圈，残差 1e-13） */""",
    """/* 自由内落档现在是默认开 ⟹ 这里直接把状态推进 P，别等 applySim 的调用时机：
   漏了这一行页面会出现「按钮写开、实际仍走差动场」的分家（R 与 P 各说各话）。 */
P.LMOD=R.angmom?1:0;P.RHOS=R.rhoS;
syncRotUI();fillAngmNote();
/* 锁相档：Ω₀ = Ω₀*·k ⇒ 恰好 k 圈（离线实测 4.8/9.6/14.4 → 1/2/3 圈，残差 1e-13） */"""))

# ------------------------------------------------------------------ ② 镜像自转反向
SUBS.append((
    """  /* 自转独立于呼吸：R.autoRot 关掉后画面就停转（原来自转绑在 R.playing 上，没法单独停） */
  if(R.playing&&R.autoRot) az+=dts*R.rs;""",
    """  /* 自转独立于呼吸：R.autoRot 关掉后画面就停转（原来自转绑在 R.playing 上，没法单独停）。
     镜像（ω → −ω）时**自转方向也一起反**：粒子绕轴反了，相机却还朝原方向扫，
     观感上是「东西在往回飘」而不是「整个系统镜像」。老师 2026-11-01 要求同步。 */
  if(R.playing&&R.autoRot) az+=dts*R.rs*(R.mirror?-1:1);"""))

# ------------------------------------------------------------------ ③-A/B applyLockK
OLD_LOCK = """function applyLockK(dorecalc){
  var ik=lockKInfo(LKK);
  ensureOmRange(ik.om);
  if(ik.om!==P.OM0){P.OM0=ik.om;R.OM0=ik.om;setSlider('sOM',ik.om);
    if(R.rigid)P.WR=ik.om/Math.pow(0.5*P.R+P.RC,1.5);markDirty();}
  fillLockK();fillLock();
  if(dorecalc){
    R.breathing=false;R.manual=true;R.manualLam=lamNow;
    document.getElementById('breath').className='';
    solveBothHalvesAsync(function(msg){fillOrb('⏳ '+msg);},function(n){
      if(n){orbShow=true;
        document.getElementById('btnOrbShow').className='gh on';
        document.getElementById('btnOrbShow').textContent='高亮 开';}
      showOrbBox();fillLock();fillLockK();fillView();
    });
  }
}"""

NEW_LOCK = """function applyLockK(dorecalc,fixPass){
  fixPass=fixPass|0;
  /* ★ 锁相档与「上下等密」互斥：symApply() 每帧把 P.OM0 改成它自己的插值值，
     而锁相要 Ω₀ 固定 = Ω₀*·k —— 两者抢同一个量，谁后写谁生效。
     实测（2026-11-01，老师截图）：等密 ON 时点「三环 k=3」，面板算式照算 22.9071，
     而 HUD 的 Ω₀ 仍是 7.6357、黄线只有 1 圈 —— 就是被 symApply 每帧盖回去了。
     ⟹ 一旦用锁相档就自动挂起等密，并在 #symInfo 里明确告知（不再静默失效）。 */
  LOCK_HOLD=true;
  if(R.symLock){
    symStop();
    var e0=document.getElementById('symInfo');
    if(e0)e0.innerHTML='等密已<b>挂起</b>：锁相档要 Ω₀ 固定 = Ω₀*·k，等密要每帧改 Ω₀，'
      +'两者抢同一个量、只能二选一。<br>要用回等密，点「⇅ 上下等密」重新标定即可（会自动解除锁相）。';
  }
  var ik=lockKInfo(LKK);
  ensureOmRange(ik.om);
  if(ik.om!==P.OM0){P.OM0=ik.om;R.OM0=ik.om;setSlider('sOM',ik.om);
    if(R.rigid)P.WR=ik.om/Math.pow(0.5*P.R+P.RC,1.5);markDirty();}
  fillLockK();fillLock();
  if(dorecalc){
    R.breathing=false;R.manual=true;R.manualLam=lamNow;
    document.getElementById('breath').className='';
    solveBothHalvesAsync(function(msg){fillOrb('⏳ '+msg);},function(n){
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
    });
  }
}"""
SUBS.append((OLD_LOCK, NEW_LOCK))

# ------------------------------------------------------------------ ③ fillLockK 说实话
OLD_FLK = """function fillLockK(){
  var ik=lockKInfo(LKK);
  var v=document.getElementById('vLockK');if(v)v.textContent=LKK.toFixed(2);
  var h=document.getElementById('hLockK');
  if(h)h.innerHTML='Ω₀ = Ω₀*·k = <b>'+OML.toFixed(5)+'</b> × <b>'+LKK.toFixed(2)+'</b> = <b>'+ik.om.toFixed(4)+'</b>'
    +(ik.ok?'　<b class="eq">✓ 整数圈 k='+ik.near+'（真闭合）</b>'
           :'　<b class="bad">✗ 离整数 k='+ik.near+' 还差 '+ik.dk.toFixed(3)+'（非整数圈 ⇒ 不闭合）</b>');
  var n=document.getElementById('lkNote');
  if(n)n.innerHTML='k = 「一个径向回环里绕轴几圈」。只有<b>整数 k</b> 才闭合（M(p)=p ⇒ 方位角必转整数圈）：'
    +[1,2,3,4,5,6].map(function(q){return 'k='+q+'→<b>'+(OML*q).toFixed(3)+'</b>';}).join('　')
    +'<br>Ω₀<sub>当前</sub> = <b>'+P.OM0.toFixed(4)+'</b>　⇒ 期望绕轴圈数 = Ω₀/Ω₀* = <b>'+(P.OM0/OML).toFixed(4)+'</b>';
}"""

NEW_FLK = """function fillLockK(){
  var ik=lockKInfo(LKK);
  var v=document.getElementById('vLockK');if(v)v.textContent=LKK.toFixed(2);
  var omNow=P.OM0, omExp=OML*LKK, ratio=omNow/Math.max(1e-9,OML);
  var h=document.getElementById('hLockK');
  /* ★ 必须显示**真实的 P.OM0**，不能显示「Ω₀*×k」这个算式值 —— 两者会分家：
     ① 等密每帧接管 Ω₀（旧版面板算 22.9071，实际仍是 7.6357 ⟹ 黄线 1 圈）；
     ② EPS≠0 时 Ω₀* 不是常数（校正前 k=3 实际只有 2.0000 圈）。
     旧版把算式值当结论写成「✓ 整数圈 k=3（真闭合）」，等于替页面撒谎，必须换掉。 */
  if(h){
    var txt='Ω₀<sub>当前</sub> = <b>'+omNow.toFixed(4)+'</b>'
      +'　Ω₀*<sub>单环</sub> = <b>'+OML.toFixed(5)+'</b>'
      +'　⇒ Ω₀/Ω₀* = <b>'+ratio.toFixed(4)+'</b>';
    if(Math.abs(omNow-omExp)>1e-4)
      txt+='<br><span class="k">（Ω₀*×k = '+omExp.toFixed(4)+'，与实际差 '
        +((omNow-omExp)/Math.max(1e-9,omExp)*100).toFixed(1)+'% —— 见下面第 ② 条）</span>';
    /* 判定改成「以实测为准」：没有解就算不作结论 */
    var mt=(ORB&&ORB.turns!==undefined)?ORB.turns:null, near=Math.round(LKK);
    if(mt===null){
      txt+=(Math.abs(LKK-near)<0.005)
        ?'　<span class="k">（k 取整；点「按当前解锁相」实测验证）</span>'
        :'　<b class="bad">✗ k 非整数 ⇒ 不闭合</b>';
    }else{
      txt+=(Math.abs(mt-near)<0.02)
        ?'　<b class="eq">✓ 实测 '+mt.toFixed(4)+' 圈 = 整数 k='+near+'（真闭合）</b>'
        :'　<b class="bad">✗ 实测 '+mt.toFixed(4)+' 圈，不是整数 ⇒ 黄线不闭合</b>';
    }
    h.innerHTML=txt;
  }
  var n=document.getElementById('lkNote');
  if(n)n.innerHTML='k = 「一个径向回环里绕轴几圈」。只有<b>整数 k</b> 才闭合（M(p)=p ⇒ 方位角必转整数圈）：'
    +[1,2,3,4,5,6].map(function(q){return 'k='+q+'→<b>'+(OML*q).toFixed(3)+'</b>';}).join('　')
    +'<br>② <b>Ω₀* 不是常数</b>：ε≠0 时 m=3 项把 φ 耦合进 (ρ,z) ⟹ 轨道形状随 Ω₀ 变 ⟹ '
    +'单环所需 Ω₀* 也跟着变（实测 k=3 按旧值只解出 2.0000 圈）。'
    +'所以每次锁相会自动按实测再校正一轮，面板上面那行以 <b>P.OM0 实际值</b> 为准。'
    +'<br>③ <b>与等密互斥</b>：等密要每帧改 Ω₀、锁相要固定 Ω₀，用锁相会<b>自动挂起等密</b>。';
}"""
SUBS.append((OLD_FLK, NEW_FLK))

# ------------------------------------------------------------------ ③-B symApply 闸门
SUBS.append((
    """function symApply(){
  if(!R.symLock||!R.symTab||R.symTab.length<2) return;""",
    """function symApply(){
  /* 锁相档接管 Ω₀ 时，等密不许再改它（applyLockK 会把 LOCK_HOLD 置真并停掉等密；
     这一行是双保险 —— 万一 symTab 还在，也不会把 Ω₀ 每帧盖回去）。 */
  if(LOCK_HOLD) return;
  if(!R.symLock||!R.symTab||R.symTab.length<2) return;"""))

SUBS.append((
    """function symStart(){
  if(symJob) return;""",
    """function symStart(){
  if(symJob) return;
  LOCK_HOLD=false;   /* 用户明确要等密 ⟹ 解除锁相接管，Ω₀ 交回等密 */"""))

# ------------------------------------------------------------------ ③-B OML 不再自我刷新（锁相档下）
SUBS.append((
    """  if (!keepOML && o.omSingle && o.omSingle > 0.5 && o.omSingle < 40) OML = o.omSingle;  /* 用实测值刷新单环 Ω₀ */""",
    """  /* 用实测值刷新单环 Ω₀。**锁相档下不许刷**：那会让 Ω₀* 与「Ω₀=Ω₀*·k」这个前提
     互相追逐（实测 k=3 一次解算就把 OML 从 4.8 顶到 7.2 ⟹ 实际只有 2 圈）。
     锁相时由 applyLockK 用 ORB.omSingle 做一次性校正，那里才是唯一写入点。 */
  if (!keepOML && !LOCK_HOLD && o.omSingle && o.omSingle > 0.5 && o.omSingle < 40) OML = o.omSingle;"""))

# ------------------------------------------------------------------ LOCK_HOLD 变量声明
SUBS.append((
    """var LKK=1;""",
    """var LKK=1;
/* LOCK_HOLD：用户用过锁相档（k 按钮 / 滑杆 / 手输）⟹ Ω₀ 归锁相管，等密不得覆盖。
   在 applyLockK 里置真、symStart 里置假 —— 两个入口就是「谁最后被用户点」。 */
var LOCK_HOLD=false;"""))

# ---------------------------------------------------------------- 逐锚点校验
fail = 0
for i, (old, new) in enumerate(SUBS, 1):
    c = t.count(old)
    tag = 'OK ' if c == 1 else 'BAD'
    print('  %s #%-2d count=%d  %s' % (tag, i, c, old.strip().splitlines()[0][:64]))
    if c != 1:
        fail += 1
    elif not DRY:
        t = t.replace(old, new, 1)

if fail:
    print('\n%d 个锚点不唯一/缺失 ⟹ 未写盘' % fail)
    sys.exit(1)

if DRY:
    print('\n干跑通过：%d 个锚点全唯一' % len(SUBS))
    sys.exit(0)

out = t.encode('utf-8')
with io.open(P, 'r+b') as f:
    f.seek(0)
    f.write(out)
    f.truncate()
print('\n写盘: %d -> %d B  (%+d)' % (len(raw), len(out), len(out) - len(raw)))
