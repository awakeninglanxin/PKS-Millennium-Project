# -*- coding: utf-8 -*-
"""v9.15b：新增「初值分布」切换（赤道薄盘 / 泡内全空间），默认仍是薄盘。

为什么要这个开关（老师 2026-11-02）：
  截图里「⇄ 反流」打开后，画面中央一根竖直管 + 赤道一圈水平线，看着像
  「粒子流到赤道突然 90° 平行」。实测（_diag_flipshape）证明**场本身没有 bug**：
    · 反流 v_flip = −v_T + v_C ⟹ 泡壁内 v_C=0，流线几何与正流**逐点相同**，只是方向反；
    · (ρ,z) 剖面图上，正流/反流画出来是同一个「上下两个漏斗」；
    · 唯一的直线只有两条——极轴 ρ=0 与赤道面 z=0，这两条是**精确不变流形**
      （vz ∝ z ⟹ z=0 上 vz≡0；轴上 vr≡0），粒子在上面只能直线走。
  真正决定「看到漏斗还是看到盘」的是**初值**：老 seedStates 把 N 颗种子全撒在
  |z| ≤ 0.24（只有泡高 6%）的薄盘里 ⟹ 反流下整盘被压在赤道面上径向散开。
  换成泡内按体积均匀，反流就显出上下两个漏斗。

  🔴 默认 false（薄盘）：所有历史探针的存点数 / 密度 / 等密表都是薄盘口径，
     动默认值会让 20 多个探针基线一起漂。开关只加能力，不改默认。

幂等：靠 R.seedFull 标记 + 每个锚点断言恰好 1 次。
"""
import hashlib
import os
import sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 '..', 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

A_OLD = """       np:18,span:20,dt:2.2e-3,stride:6,budget:22,"""
A_NEW = """       np:18,span:20,dt:2.2e-3,stride:6,budget:22,
       /* v9.15b 初值分布：false=赤道薄盘（默认，历史探针基线）；true=泡内按体积均匀。
          true 时反流能看见上下两个漏斗；薄盘档在反流下会被压成「柱+水平盘」。 */
       seedFull:false,"""

B_OLD = """  for(var i=0;i<N;i++){
    /* ⚠️ 只有绝对项 0.06 要 ×sc；ρe₀ 本身已 ∝ R，整条乘 sc 会变成 ∝R²（双缩放）。
       实测踩过：R=2 时归一化初始半径被压到 R=4 的一半 ⇒ ρ̃中位数偏 29.3%。 */
    var rho0=0.06*sc+rnd()*(0.80*g0.rhoe0);
    var ph0=rnd()*2*Math.PI;
    /* ★ 必须 ×sc：az0 是**长度**（z 方向初始偏移）。漏乘时 R≠4 的初始条件不再相似：
       R=0.05 下 az0/ρ ≈ 0.2~1.2（R=4 只有 0.003~0.015）⟹ 轨迹完全换了一条，
       存点数 1268→52、屏幕步长 2.9px→45.8px（实测 2026-11-01）。 */
    var az0=(0.01+rnd()*0.05)*sc;
    CIX.push(rho0*Math.cos(ph0));
    CIY.push(rho0*Math.sin(ph0));
    CIZ.push((i%2===0?1:-1)*az0);
  }"""

B_NEW = """  for(var i=0;i<N;i++){
    var rho0,ph0,z0v;
    if(R.seedFull){
      /* 泡内按**体积**均匀：z 均匀抽 × ρ∝√U（面积元 ρdρ ⟹ 半径分布 ∝ρ）。
         z 一下铺满 ZLO→ZHI，反流下才不会全挤在赤道面上。 */
      z0v=g0.ZLO+rnd()*(g0.ZHI-g0.ZLO);
      var re0=Math.min(g0.rhoe0,rhoeAt(g0,z0v));
      var lo0=0.06*sc,hi0=(re0>lo0*1.2?0.92*re0:lo0*1.2);
      rho0=lo0+Math.sqrt(rnd())*(hi0-lo0);
      ph0=rnd()*2*Math.PI;
    }else{
      /* ⚠️ 只有绝对项 0.06 要 ×sc；ρe₀ 本身已 ∝ R，整条乘 sc 会变成 ∝R²（双缩放）。
         实测踩过：R=2 时归一化初始半径被压到 R=4 的一半 ⇒ ρ̃中位数偏 29.3%。
         🔴 这一支的 rnd() 调用顺序（rho0 → ph0 → az0）**不能动**，
            否则薄盘档的种子序列全变、20 多个探针基线一起漂。 */
      rho0=0.06*sc+rnd()*(0.80*g0.rhoe0);
      ph0=rnd()*2*Math.PI;
      /* ★ 必须 ×sc：az0 是**长度**（z 方向初始偏移）。漏乘时 R≠4 的初始条件不再相似：
         R=0.05 下 az0/ρ ≈ 0.2~1.2（R=4 只有 0.003~0.015）⟹ 轨迹完全换了一条，
         存点数 1268→52、屏幕步长 2.9px→45.8px（实测 2026-11-01）。 */
      var az0=(0.01+rnd()*0.05)*sc;
      z0v=(i%2===0?1:-1)*az0;
    }
    CIX.push(rho0*Math.cos(ph0));
    CIY.push(rho0*Math.sin(ph0));
    CIZ.push(z0v);
  }"""

C_OLD = """      <div class="row">
        <div class="lab"><span>粒子数 N</span><span class="v" id="vNP">18</span></div>"""
C_NEW = """      <div class="row">
        <div class="lab"><span>初值分布</span><span class="v dim" id="vSeedF">赤道薄盘</span></div>
        <div class="presets" id="seedSeg">
          <button class="gh on" data-sf="0">赤道薄盘</button>
          <button class="gh" data-sf="1">泡内全空间</button>
        </div>
        <div class="hint">种子撒在哪。<b>赤道薄盘</b>（默认）只占泡高 6%，历史基线都用它；
          <b>泡内全空间</b>按体积均匀铺满整颗蛋 ⟹ 开「⇄ 反流」时能看清<b>上下两个漏斗</b>，
          而不是被压在赤道面上的一圈水平线（薄盘在反流下必然压成「柱+盘」，因为极轴 ρ=0
          与赤道面 z=0 是精确不变流形）。切档会重撒种子、重算全部轨迹。</div>
      </div>
      <div class="row">
        <div class="lab"><span>粒子数 N</span><span class="v" id="vNP">18</span></div>"""

D_OLD = """var bGlow=document.getElementById('sgd');"""
D_NEW = """/* 初值分布（v9.15b）：两个按钮走同一个 setSeedFull，避免「按钮改了但状态没改」 */
(function(){
  var box=document.getElementById('seedSeg'); if(!box) return;
  var bs=box.getElementsByTagName('button');
  window.__setSeedFull=function(on){
    on=!!on; R.seedFull=on;
    for(var i=0;i<bs.length;i++)
      bs[i].className='gh'+((bs[i].getAttribute('data-sf')===(on?'1':'0'))?' on':'');
    var v=document.getElementById('vSeedF'); if(v) v.textContent=on?'全空间':'赤道薄盘';
    seedStates(R.np,GEO?GEO:mkGeo(0,P.R),seed);
    tB=0;overEMA=-0.02;markDirty();
  };
  for(var i=0;i<bs.length;i++)
    bs[i].onclick=function(){window.__setSeedFull(this.getAttribute('data-sf')==='1');};
})();
var bGlow=document.getElementById('sgd');"""


def main():
    dry = '--dry' in sys.argv
    d = open(P, 'rb').read().decode('utf-8')
    if 'R.seedFull' in d:
        print('ALREADY PATCHED — 幂等，未改动')
        return 0
    for name, old in (('A', A_OLD), ('B', B_OLD), ('C', C_OLD), ('D', D_OLD)):
        c = d.count(old)
        assert c == 1, 'anchor %s count=%d' % (name, c)
    d2 = d.replace(A_OLD, A_NEW).replace(B_OLD, B_NEW).replace(C_OLD, C_NEW).replace(D_OLD, D_NEW)
    b = d2.encode('utf-8')
    if dry:
        print('DRY ok: %d -> %d' % (len(d.encode()), len(b)))
        return 0
    with open(P, 'r+b') as f:
        f.seek(0)
        f.write(b)
        f.truncate()
    raw = open(P, 'rb').read()
    print('WROTE %d  md5 %s  CRLF %d' % (len(raw), hashlib.md5(raw).hexdigest()[:10], raw.count(b'\r\n')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
