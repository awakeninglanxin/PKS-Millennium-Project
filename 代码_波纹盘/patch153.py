# -*- coding: utf-8 -*-
"""补丁153：eqvol 档的文案/控件状态补齐（补丁152 的连带修复）
老师铁律 A12 连带：新增档位后，所有 if/else 选文案与控件可见性的地方都要查一遍。
CDP verify_p152.mjs 实测发现：p 滑条未禁用（eqvol 无 p）、绘图文案把 eqvol 显示成「指数」。
"""
import io
GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(MARK) == 1

edits = []
# 1. 绘图 amp 文案：三档 → 四档
edits.append(('p153-label1',
    "  g.fillText('amp ' + (P27_AMP === 'off' ? '不衰减' : (P27_AMP === 'pow' ? '幂律' : '指数')) +\n"
    "             (P27_AMP === 'off' ? '' : '  p=' + P27_P.toFixed(2)) + '  间距 ' + P27_SH.toFixed(2), LX, ly); ly += 15;",
    "  g.fillText('amp ' + (P27_AMP === 'off' ? '不衰减' : (P27_AMP === 'pow' ? '幂律' : (P27_AMP === 'eqvol' ? '等体积' : '指数'))) +\n"
    "             (P27_AMP === 'off' || P27_AMP === 'eqvol' ? '' : '  p=' + P27_P.toFixed(2)) +\n"
    "             (P27_AMP === 'eqvol' ? '  起点 ' + P27_EQ0.toFixed(2) + 'π' : '') +\n"
    "             '  间距 ' + P27_SH.toFixed(2), LX, ly); ly += 15;   /* ★ 补丁153：eqvol 文案 */"))

# 2. 结论文案：amp 关/衰减 → 三态
edits.append(('p153-label2',
    "    ? '不相交 · 缝宽向边缘收窄（' + (P27_AMP === 'off' ? 'amp 关，靠间距撑开' : 'amp 衰减') + '）'",
    "    ? '不相交 · 缝宽向边缘收窄（' + (P27_AMP === 'off' ? 'amp 关，靠间距撑开' : (P27_AMP === 'eqvol' ? '等体积 amp，每环体积相等' : 'amp 衰减')) + '）'   /* ★ 补丁153 */"))

# 3. 交叉警告文案：eqvol 不算「原式不衰减」
edits.append(('p153-label3',
    "    tx.textContent = num + (P27_AMP === 'off'",
    "    tx.textContent = num + (P27_AMP === 'off' || P27_AMP === 'eqvol'   /* ★ 补丁153 */"))

# 4. p 滑条禁用：eqvol 无 p 参数
edits.append(('p153-disable',
    "    if (e){ e.value = P27_P; e.disabled = (P27_AMP === 'off'); e.style.opacity = (P27_AMP === 'off') ? 0.35 : 1; }",
    "    /* ★ 补丁153：off/eqvol 都无 p 参数 ⇒ 禁用 p 滑条 */\n"
    "    if (e){ e.value = P27_P; var _dp = (P27_AMP === 'off' || P27_AMP === 'eqvol');\n"
    "      e.disabled = _dp; e.style.opacity = _dp ? 0.35 : 1; }"))

lines = ["# ===== 补丁153（师示铁律 A12 连带）：eqvol 档文案/控件状态补齐 ====="]
for tag, old, new in edits:
    lines.append("rep(%s,\n    %s, '%s')" % (repr(old), repr(new), tag))
lines.append("print('  + 补丁153：eqvol 档文案/控件状态补齐（p 滑条禁用 + 四点文案）')")
lines.append("")
BLOCK = "\n".join(lines) + "\n"
s = s.replace(MARK, BLOCK + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('[补丁153] 追加', len(edits), '条 rep')
