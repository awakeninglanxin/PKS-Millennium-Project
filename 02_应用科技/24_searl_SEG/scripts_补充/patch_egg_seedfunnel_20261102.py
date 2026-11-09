# -*- coding: utf-8 -*-
"""v9.15c：初值分布升成三档，**默认 = 南北极朝中心的双锥漏斗**。

老师 2026-11-02：「默认要南北极像朝中心的漏斗的那种设置。」

三档：
  0 赤道薄盘      —— 旧默认，只占泡高 6%（|z|≤0.24），全部历史探针的基线口径
  1 泡内全空间    —— z 均布 × ρ∝√U（按体积均匀）
  2 双锥漏斗 ★默认 —— |z| 在 0.14~0.95·Z 均布、ρ=κ·ρe(z)（κ∈0.30~0.95）
                      ⟹ 种子排在「从赤道边缘收到南北极」的两张锥面上

为什么默认换成锥面（实测依据 _diag_flipshape）：
  · 反流 v_flip = −v_T + v_C，泡壁内 v_C=0 ⟹ 流线几何与正流**逐点相同**，只是方向反；
  · (ρ,z) 剖面上正流/反流是同一个「上下两个漏斗」；
  · 唯一的直线只有两条不变流形：极轴 ρ=0（轴上 vr≡0）与赤道面 z=0（vz∝z ⟹ vz≡0）；
  · 旧薄盘初值把 18~420 颗种子全塞进 |z|≤0.24 ⟹ 反流下整盘被压在赤道面上径向散开，
    于是画面上只剩「中央竖柱（轴上种子滑到原点）+ 赤道水平盘」。
  种子改到锥面上，反流立刻显出漏斗。

幂等：靠 R.seedMode 标记 + 每处锚点断言恰好 1 次。
"""
import hashlib
import os
import sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 '..', 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

A_OLD = """       /* v9.15b 初值分布：false=赤道薄盘（默认，历史探针基线）；true=泡内按体积均匀。
          true 时反流能看见上下两个漏斗；薄盘档在反流下会被压成「柱+水平盘」。 */
       seedFull:false,"""
A_NEW = """       /* v9.15c 初值分布：0=赤道薄盘（旧默认/历史基线）1=泡内全空间 2=双锥漏斗
          ★ 默认 2：种子排在「从赤道边缘收到南北极」的两张锥面上 ⟹ 反流时看见的是漏斗，
            不是被压在赤道面上的一圈水平线（薄盘档必然压成「柱+盘」，因为极轴 ρ=0
            与赤道面 z=0 是精确不变流形）。 */
       seedMode:2,"""

B_OLD = """    if(R.seedFull){
      /* 泡内按**体积**均匀：z 均匀抽 × ρ∝√U（面积元 ρdρ ⟹ 半径分布 ∝ρ）。
         z 一下铺满 ZLO→ZHI，反流下才不会全挤在赤道面上。 */
      z0v=g0.ZLO+rnd()*(g0.ZHI-g0.ZLO);
      var re0=Math.min(g0.rhoe0,rhoeAt(g0,z0v));
      var lo0=0.06*sc,hi0=(re0>lo0*1.2?0.92*re0:lo0*1.2);
      rho0=lo0+Math.sqrt(rnd())*(hi0-lo0);
      ph0=rnd()*2*Math.PI;
    }else{"""
B_NEW = """    if(R.seedMode===2){
      /* ★ 默认档：双锥漏斗。|z| 在 0.14~0.95 限内均布，ρ=κ·ρe(z)（κ∈0.30~0.95）
         ⟹ 种子正好铺在「从赤道边缘一路收到南北极」的两张锥面上。
         z 侧用各自的极限（λ>0 时 ZHI≠|ZLO|，不能用 ZHI 对称）。
         极区 ρe→0 ⟹ ρ 自动收成窄口，这就是漏斗的嘴。 */
      var tz=0.14+0.81*rnd();
      var zlim=(i%2===0)?g0.ZHI:g0.ZLO;
      z0v=tz*zlim;
      var re2=Math.min(g0.rhoe0,rhoeAt(g0,z0v));
      rho0=(0.30+0.65*rnd())*re2;
      ph0=rnd()*2*Math.PI;
    }else if(R.seedMode===1){
      /* 泡内按**体积**均匀：z 均匀抽 × ρ∝√U（面积元 ρdρ ⟹ 半径分布 ∝ρ）。 */
      z0v=g0.ZLO+rnd()*(g0.ZHI-g0.ZLO);
      var re0=Math.min(g0.rhoe0,rhoeAt(g0,z0v));
      var lo0=0.06*sc,hi0=(re0>lo0*1.2?0.92*re0:lo0*1.2);
      rho0=lo0+Math.sqrt(rnd())*(hi0-lo0);
      ph0=rnd()*2*Math.PI;
    }else{"""

C_OLD = """        <div class="lab"><span>初值分布</span><span class="v dim" id="vSeedF">赤道薄盘</span></div>
        <div class="presets" id="seedSeg">
          <button class="gh on" data-sf="0">赤道薄盘</button>
          <button class="gh" data-sf="1">泡内全空间</button>
        </div>
        <div class="hint">种子撒在哪。<b>赤道薄盘</b>（默认）只占泡高 6%，历史基线都用它；
          <b>泡内全空间</b>按体积均匀铺满整颗蛋 ⟹ 开「⇄ 反流」时能看清<b>上下两个漏斗</b>，
          而不是被压在赤道面上的一圈水平线（薄盘在反流下必然压成「柱+盘」，因为极轴 ρ=0
          与赤道面 z=0 是精确不变流形）。切档会重撒种子、重算全部轨迹。</div>"""
C_NEW = """        <div class="lab"><span>初值分布</span><span class="v dim" id="vSeedF">双锥漏斗</span></div>
        <div class="presets" id="seedSeg">
          <button class="gh on" data-sm="2">双锥漏斗</button>
          <button class="gh" data-sm="0">赤道薄盘</button>
          <button class="gh" data-sm="1">泡内全空间</button>
        </div>
        <div class="hint"><b>双锥漏斗</b>（默认）把种子排在「从赤道边缘收到南北极」的两张锥面上，
          开「⇄ 反流」时看见的就是上下两个朝中心的漏斗。<br>
          <b>赤道薄盘</b>是旧默认（只占泡高 6%，历史探针都用它），反流下会被压成
          「中央竖柱 + 赤道水平盘」—— 因为极轴 ρ=0 与赤道面 z=0 是<b>精确不变流形</b>，
          落在上面的粒子只能走直线，不是渲染问题。<br>
          <b>泡内全空间</b>按体积均匀铺满整颗蛋。切档会重撒种子、重算全部轨迹。</div>"""

D_OLD = """/* 初值分布（v9.15b）：两个按钮走同一个 setSeedFull，避免「按钮改了但状态没改」 */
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
})();"""

D_NEW = """/* 初值分布（v9.15c 三档）：所有入口走同一个 setSeedMode，避免「按钮改了但状态没改」 */
(function(){
  var box=document.getElementById('seedSeg'); if(!box) return;
  var bs=box.getElementsByTagName('button');
  var NAME={0:'赤道薄盘',1:'全空间',2:'双锥漏斗'};
  window.__setSeedMode=function(m){
    m=(m|0); if(!(m in NAME)) m=2;
    R.seedMode=m;
    for(var i=0;i<bs.length;i++)
      bs[i].className='gh'+(parseInt(bs[i].getAttribute('data-sm'),10)===m?' on':'');
    var v=document.getElementById('vSeedF'); if(v) v.textContent=NAME[m];
    seedStates(R.np,GEO?GEO:mkGeo(0,P.R),seed);
    tB=0;overEMA=-0.02;markDirty();
  };
  for(var i=0;i<bs.length;i++)
    bs[i].onclick=function(){window.__setSeedMode(parseInt(this.getAttribute('data-sm'),10));};
})();"""

E_OLD = """    setFlowRev:setFlowRev,flowRevOn:function(){return !!R.flowRev;},"""
E_NEW = """    setFlowRev:setFlowRev,flowRevOn:function(){return !!R.flowRev;},
    /* 初值分布 0=薄盘 1=全泡 2=双锥漏斗（默认） */
    setSeedMode:function(m){window.__setSeedMode(m);return R.seedMode;},
    seedMode:function(){return R.seedMode;},"""


def main():
    dry = '--dry' in sys.argv
    d = open(P, 'rb').read().decode('utf-8')
    if 'R.seedMode' in d:
        print('ALREADY PATCHED — 幂等，未改动')
        return 0
    for name, old in (('A', A_OLD), ('B', B_OLD), ('C', C_OLD), ('D', D_OLD), ('E', E_OLD)):
        c = d.count(old)
        assert c == 1, 'anchor %s count=%d' % (name, c)
    d2 = d.replace(A_OLD, A_NEW).replace(B_OLD, B_NEW).replace(C_OLD, C_NEW) \
          .replace(D_OLD, D_NEW).replace(E_OLD, E_NEW)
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
