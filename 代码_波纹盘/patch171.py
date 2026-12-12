# -*- coding: utf-8 -*-
"""补丁171：修 22_/27_ 档 3D 振幅口径——profAmpR 在 p22/p27 用剖面表实际缝宽作 gTot。
   根因：旧口径 max(0, H·hN−|PROF_LIFT|) 在 p22/p27 恒 0（剖面缝宽记在 PROF_UP/DN 而非 LIFT），
         ⇒ profAmp≡0 ⇒ 3D 是同心环、arm/slip 相位全被 Ai=0 吃掉 ⇒ 老师看到"上下相位对齐"。
   修法：p22/p27 从剖面表插值实际缝宽（与 q 档 qGapAt 同源、同为 H 尺度）。
   实证：振幅 0.0004~0.0752，最坏净空 0.86mm=安全线（diag_ampfix.mjs），不破坏等体积剖面。
   配合补丁170：振幅恢复后 slip 才在 22_/27_ 3D 上真正逐圈滑移。"""
import io
P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
src = io.open(P, encoding='utf-8', newline='').read()
lines = []

def R(s):
    return repr(s)

def rep(old, new, tag):
    lines.append("rep(%s, %s, '%s')" % (R(old), R(new), tag))

rep("  var gTot = (PROF_SRC === 'q') ? qGapAt(r) : Math.max(0, P.H*hN(r) - Math.abs(PROF_LIFT));",
"""  /* ★ 补丁171：p22/p27 的缝宽记在剖面表 PROF_UP/PROF_DN（不是 PROF_LIFT 口径），
     旧式 H·hN−|LIFT| 恒0 ⇒ 振幅0、3D 成同心环、arm/slip 全失效。改从剖面表插值实际缝宽。 */
  var gTot;
  if (PROF_SRC === 'q') gTot = qGapAt(r);
  else {
    if (!PROF_UP || !PROF_DN || PROF_UP.length !== PROF_N) gTot = Math.max(0, P.H*hN(r) - Math.abs(PROF_LIFT));
    else {
      var _px = Math.max(0, Math.min(1, rho))*(PROF_N - 1), _pi = _px | 0;
      if (_pi > PROF_N - 2) _pi = PROF_N - 2;
      var _pf = _px - _pi;
      gTot = Math.max(0, (PROF_UP[_pi] - PROF_DN[_pi])*(1 - _pf) + (PROF_UP[_pi+1] - PROF_DN[_pi+1])*_pf);
    }
  }""", 'p171-gtot')

marker = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if src.count(marker) != 1:
    raise SystemExit('write marker %d' % src.count(marker))
block = "\n# ===== 补丁171：修 22_/27_ 振幅口径（剖面表实际缝宽），让 arm/slip 在 3D 生效 =====\n" + "\n".join(lines) + \
        "\nprint('  + 补丁171：22_/27_ 3D 振幅改用剖面表缝宽（最坏净空 0.86mm），arm/slip 相位恢复生效')\n"
src = src.replace(marker, block + marker)
io.open(P, 'w', encoding='utf-8', newline='').write(src)
print('PATCH171_OK', len(src))
