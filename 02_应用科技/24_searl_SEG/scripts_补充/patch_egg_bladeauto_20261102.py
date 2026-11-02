# -*- coding: utf-8 -*-
"""patch_egg_bladeauto_20261102.py —— v9.23：瓣深自动（n 越大越要加 B）
老师 2026-11-02 下午：「n≥6 时瓣会很浅（同样的 B 摊到更多瓣上），想看得清楚就把 B 拉到 0.35~0.40；
这个你要做成全自动调节的，你可以完善之前调线宽和亮度的那公式」

做法：闭环，与自动曝光 expServo 同构（阻尼 0.5 + 5% 死区 + 限幅），只换观测量：
  观测量 A = bladeSharp(n)（页面已有的「实测瓣形幅度」|Σρe^{inφ}|/Σρ）
  目标   T = KB · B_user（KB 在 n≤3 时现场标定，默认 0.389 —— 离线实测 B=0.40 时 n=2 的 A/B）
  执行   G ← G·(T/A)^0.5，B_eff = clamp(B_user·c(n)·G, 0, 0.45)，c(n) 为离线初值表
"""
import argparse
import sys

P = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"

EDITS = []

# ── 1. HTML：B 滑条下面加「瓣深自动」按钮 + 实况行
EDITS.append((
    '        <input type="range" id="sBL" min="0" max="0.4" step="0.005" value="0.30" disabled>\n',
    '        <input type="range" id="sBL" min="0" max="0.4" step="0.005" value="0.30" disabled>\n'
    '        <div class="presets" id="bladeAutoRow">\n'
    '          <button class="gh on" id="btnBLA" title="瓣深自动：n 越大瓣越浅是几何必然，'
    '这里按闭环把 B 自动补回来，让每个 n 的瓣深与 n≤3 时一致">瓣深自动 · 开</button>\n'
    '          <span class="v dim" id="vBLA">—</span>\n'
    '        </div>\n'
))

# ── 2. JS：瓣深自动（插在「n 刀快选挡位」注释之前）
JS_BLOCK = r'''
/* ==================================================================
 * 11c. 瓣深自动 —— n 越大瓣越浅，按闭环把 B 补回来（v9.23）
 *
 * 老师 2026-11-02：「n≥6 时瓣会很浅（同样的 B 摊到更多瓣上），要拉到 0.35~0.40 才看得清，
 *   这个你要做成全自动调节的，你可以完善之前调线宽和亮度的那公式。」
 *
 * 为什么必然变浅：B 是**吸引面**的 n 阶调制 —— 面半径 re(1+B·cos nφ)。
 *   同一个 B 摊到 n 个瓣上，每瓣的角宽 ∝ 1/n；轨迹要靠 KR=200 的壳面恢复力才被钉住，
 *   瓣越窄，能钉住的面元越少 ⟹ 实际点云的 n 阶分量 A 随 n 衰减。
 *   离线实测（λ=0、np=18、B=0.40，settle 后读 bladeSharp）：
 *     n=2 → 0.1555   n=3 → 0.1517   n=4 → 0.1484   n=5 → 0.1384
 *     n=6 → 0.1210   n=7 → 0.1060   n=8 → 0.1001
 *   ⇒ 以 n=2 为 1 的补偿倍数 c(n) = 1 / 1.025 / 1.048 / 1.124 / 1.285 / 1.467 / 1.553
 *     （n=6 要 ×1.29 ⟹ B 0.30→0.386，正好落在老师说的 0.35~0.40）
 *
 * 但 c(n) 只是**初值**：A 还随 λ、初值档、R、np 变（实测薄盘档整体幅度差 2~3 倍），
 * 写死表会跑偏。所以照自动曝光的写法再加一层**现场闭环**：
 *     T = KB·B_user（KB 在 n≤3 时现场标定；n>3 沿用上次标定）
 *     G ← G·(T/A)^0.5，死区 5%，限幅 [0.5, 2.6]
 *     B_eff = clamp(B_user · c(n) · G, 0, 0.45)
 * ⟹ 换任何 λ/初值/R 都会自己找回「与 n≤3 时一样深」的瓣。
 * ================================================================== */
var BL_COMP = {2:1.000, 3:1.025, 4:1.048, 5:1.124, 6:1.285, 7:1.467, 8:1.553};
function bladeComp(n){
  n = Math.max(2, Math.min(12, n | 0));
  var c = BL_COMP[n];
  if (c === undefined) c = 1.553 + 0.06 * (n - 8);      /* n=9..12 线性外推 */
  return Math.max(1, Math.min(2.2, c));
}
/* KB 默认 0.389 = 离线实测 A(n=2)/B（B=0.40 → 0.1555）。n≤3 时会被现场标定覆盖。 */
var BLA = {on:true, G:1, A:0, T:0, KB:0.389, n:3, _t:0, _ui:0, txt:''};
function bladeEff(){
  if(!R.bladeOn) return 0;
  var b = R.BL || 0;
  if(!BLA.on) return b;
  var n = Math.max(2, Math.min(12, (R.NBL | 0) || 3));
  return Math.max(0, Math.min(0.45, b * bladeComp(n) * BLA.G));
}
function bladeServo(){
  if(!BLA.on || !R.bladeOn) return;
  var now = (typeof performance!=='undefined' && performance.now) ? performance.now() : Date.now();
  if(now - BLA._t < 700) return;
  BLA._t = now;
  var n = Math.max(2, Math.min(12, (R.NBL | 0) || 3));
  var A = bladeSharp(n);
  BLA.n = n;
  if(!(A > 1e-6)) return;                       /* 还没长出瓣：不动，等它长出来 */
  BLA.A = A;
  var b = R.BL || 0;
  if(n <= 3) BLA.KB = Math.max(0.05, Math.min(1.5, A / Math.max(1e-6, b)));  /* 现场标定 */
  BLA.T = BLA.KB * b;
  var r = BLA.T / A;
  if(Math.abs(r - 1) < 0.05) return;            /* 死区：±5% 内不折腾 */
  var G0 = BLA.G;
  BLA.G = Math.max(0.5, Math.min(2.6, BLA.G * Math.pow(r, 0.5)));
  if(Math.abs(BLA.G - G0) < 0.005) return;
  applySim(); markDirty();
}
/* 面板实况（4 Hz 节流）：B 读数直接显示「用户值 → 实际生效值 ×倍数」 */
function syncBladeInfo(){
  var el = document.getElementById('vBL2'), lb = document.getElementById('vBLA');
  if(!el || !R.bladeOn) return;
  var now = (typeof performance!=='undefined' && performance.now) ? performance.now() : Date.now();
  if(now - BLA._ui < 240) return;              /* 每帧写 DOM 会拖布局，统一节流 */
  BLA._ui = now;
  var b = R.BL || 0;
  var main;
  if(!BLA.on){
    main = b.toFixed(2);
    if(lb) lb.textContent = '手动';
  }else{
    var be = bladeEff();
    main = b.toFixed(2) + ' → ' + be.toFixed(3);
    if(lb){
      var t = '×' + (be / Math.max(1e-6, b)).toFixed(2) + ' · A ' + BLA.A.toFixed(3) +
              ' / 目标 ' + BLA.T.toFixed(3);
      if(t !== BLA.txt){ lb.textContent = t; BLA.txt = t; }
    }
  }
  if(main !== el.textContent) el.textContent = main;
}
function setBladeAuto(on){
  BLA.on = !!on;
  var b = document.getElementById('btnBLA');
  if(b){ b.className = 'gh' + (BLA.on ? ' on' : ''); b.textContent = '瓣深自动 · ' + (BLA.on ? '开' : '关'); }
  BLA.G = 1;
  var el = document.getElementById('vBL2'); if(el) el.textContent = (R.BL || 0).toFixed(2);
  var lb = document.getElementById('vBLA'); if(lb) lb.textContent = BLA.on ? '—' : '手动';
  applySim(); markDirty();
}
(function(){
  var b = document.getElementById('btnBLA');
  if(b) b.onclick = function(){ setBladeAuto(!BLA.on); };
})();
'''
EDITS.append(('/* ── n 刀快选挡位（选项卡）────', JS_BLOCK + '/* ── n 刀快选挡位（选项卡）────'))

# ── 3. 帧循环里挂伺服（放在 dt 算完之后、绘制之前）
EDITS.append((
    '  var dts=Math.min(dtms,60)/1000;\n',
    '  var dts=Math.min(dtms,60)/1000;\n  bladeServo();\n'
))

# ── 4. applySim 用生效值
EDITS.append((
    '  P.BL  = R.bladeOn ? (R.BL||0) : 0;',
    '  P.BL  = R.bladeOn ? bladeEff() : 0;   /* v9.23：瓣深自动的生效值（关自动时 ≡ R.BL） */'
))

# ── 5. 每帧的实况行（跟 syncAutoInfo 并排）
EDITS.append((
    '  syncAutoInfo();\n',
    '  syncAutoInfo();\n  syncBladeInfo();\n'
))

# ── 6. __egg 探针接口
EDITS.append((
    '    bladeOn:function(){return !!R.bladeOn;},bladeSharp:bladeSharp,',
    '    bladeOn:function(){return !!R.bladeOn;},bladeSharp:bladeSharp,\n'
    '    /* v9.23：瓣深自动 —— 开关 / 生效值 / 现场状态（A 实测、T 目标、G 校正、c(n) 倍数） */\n'
    '    bladeAuto:function(){return !!BLA.on;},setBladeAuto:setBladeAuto,\n'
    '    bladeInfo:function(){return {on:!!BLA.on,B_user:R.BL||0,B_eff:bladeEff(),\n'
    '      c:bladeComp((R.NBL|0)||3),G:BLA.G,A:BLA.A,T:BLA.T,KB:BLA.KB,n:BLA.n};},'
))


def main():
    dry = '--dry' in sys.argv
    d = open(P, 'rb').read()
    print('before %d B  %s' % (len(d), 'CRLF' if b'\r\n' in d else 'LF'))
    for i, (old, new) in enumerate(EDITS, 1):
        ob = old.encode('utf-8'); nb = new.encode('utf-8')
        c = d.count(ob)
        assert c == 1, '锚点 %d 命中 %d 次: %r' % (i, c, old[:70])
        d = d.replace(ob, nb)
        print('  ✓ 锚点 %d  %s' % (i, old.strip().splitlines()[0][:60]))
    print('after  %d B  (+%d)' % (len(d), len(d) - open(P, 'rb').read().__len__()))
    if dry:
        print('[dry] 未写入')
        return 0
    with open(P, 'r+b') as f:
        f.seek(0); f.write(d); f.truncate()
    d2 = open(P, 'rb').read()
    assert len(d2) == len(d), '落盘长度不符'
    assert b'\r\n' not in d2, '行尾被改成 CRLF'
    print('已写入 %d B' % len(d2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
