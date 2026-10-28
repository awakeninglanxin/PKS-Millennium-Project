#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把 ⑨-ter（空泡 / 模态盘 / 多桥起电）插入 K8，并挂导航、出处、页脚。幂等。"""
import io, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'K8_热声子通道_渠氏热超导与倍频谐振.html')
FRAG = os.path.join(ROOT, '_build', '_frag_s9c.html')

raw = io.open(PAGE, 'rb').read().decode('utf-8')
frag = io.open(FRAG, 'rb').read().decode('utf-8')
crlf = '\r\n' in raw
if crlf:
    frag = frag.replace('\n', '\r\n')
    print('页面是 CRLF，片段已转换')

before = len(raw)
report = []

# ---------- 1. 导航 ----------
nav_old = '<a class="nv" href="#s9b">⑨-bis 海水淡化</a>'
nav_new = nav_old + '\n  <a class="nv" href="#s9c">⑨-ter 空泡与起电</a>'
if crlf:
    nav_new = nav_old + '\r\n  <a class="nv" href="#s9c">⑨-ter 空泡与起电</a>'
if 'href="#s9c"' in raw:
    report.append('nav 已存在，跳过')
else:
    assert raw.count(nav_old) == 1, ('nav 锚点', raw.count(nav_old))
    raw = raw.replace(nav_old, nav_new)
    report.append('nav +1')

# ---------- 2. 正文 ----------
ins = '<!-- ============ \u2469 ============ -->'
assert raw.count(ins) == 1, ('⑩ 锚点', raw.count(ins))
if 'id="s9c"' in raw:
    report.append('正文已存在，跳过')
else:
    if crlf:
        frag = frag.rstrip('\r\n') + '\r\n\r\n'
    else:
        frag = frag.rstrip('\n') + '\n\n'
    raw = raw.replace(ins, frag + ins)
    report.append('正文 +%d 字符' % len(frag))

# ---------- 3. 出处表 ----------
if '<td>[web_419]</td>' in raw:
    report.append('出处已存在，跳过')
else:
    m = re.search(r'<tr><td>\[web_418\]</td>.*?</tr>', raw, re.S)
    assert m, '找不到 web_418 行'
    add = """
    <tr><td>[web_419]</td><td>Minnaert M. <i>On musical air-bubbles and the sounds of running water</i>. <b>Philosophical Magazine</b> Ser. 7, 16(104), 235–248 (1933)</td>
      <td><span class="tag ok">A</span></td><td>⑨-ter 9c.3：气泡本征频率 f₀ = (1/2πR)·√(3γp/ρ) ⇒ 本页复算常数 3.286 m·s⁻¹</td></tr>
    <tr><td>[web_420]</td><td>Jyoti K.K., Pandit A.B. <i>Water disinfection by acoustic and hydrodynamic cavitation</i>. <b>Biochemical Engineering Journal</b> 7(3), 201–212 (2001)</td>
      <td><span class="tag ok">B</span></td><td>⑨-ter 9c.1 / 9c.4：水力空化与声空化的能量效率差异；空化作为<b>物理消毒</b>（无消毒副产物）</td></tr>
    <tr><td>[web_421]</td><td>Leissa A.W. <i>Vibration of Plates</i>. NASA SP-160 (1969)</td>
      <td><span class="tag ok">A</span></td><td>⑨-ter 9c.4：圆板弯曲模态频率 f<sub>n</sub> = (α²/2π)·√(D/ρ<sub>s</sub>h)/R² 与 n 阶圆周模态</td></tr>"""
    if crlf:
        add = add.replace('\n', '\r\n')
    raw = raw[:m.end()] + add + raw[m.end():]
    report.append('出处 +3 行')

# ---------- 4. 页脚 ----------
FOOT_OLD = '<p>数字以各文献原文为准；标 C 的复算由 <span class="cnt">_build/verify.py</span> 独立核验。</p>'
if '两个脚本都不读页面 JS' in raw:
    report.append('页脚已存在，跳过')
else:
    assert raw.count(FOOT_OLD) == 1, ('页脚锚点', raw.count(FOOT_OLD))
    add = ('\n  <p>⑨-bis 的热力学与成本复算由 <span class="cnt">_build/verify_desal.py</span> 独立重跑；'
           '⑨-ter 的频率、摩擦功率、压力预算与起电功率由 <span class="cnt">_build/verify_cav.py</span> 独立重跑。'
           '两个脚本都不读页面 JS，只重算数字。</p>')
    if crlf:
        add = add.replace('\n', '\r\n')
    raw = raw.replace(FOOT_OLD, FOOT_OLD + add)
    report.append('页脚 +1 行')

io.open(PAGE, 'wb').write(raw.encode('utf-8'))
print(' | '.join(report))
print('长度 %d -> %d  (%+d, CRLF=%s)' % (before, len(raw), len(raw) - before, crlf))

# ---------- 5. 结构自检 ----------
body = re.sub(r'<script[\s\S]*?</script>', '', raw)
body = re.sub(r'<style[\s\S]*?</style>', '', body)
body = re.sub(r'<!--[\s\S]*?-->', '', body)
SVGTAGS = {'svg', 'text', 'tspan', 'path', 'rect', 'circle', 'line', 'polygon', 'polyline',
           'defs', 'marker', 'g', 'ellipse', 'use', 'marker', 'tspan'}
VOID = {'br', 'img', 'meta', 'link', 'hr', 'input'}
stack, errs = [], []
for m in re.finditer(r'<(/?)([a-zA-Z][a-zA-Z0-9-]*)([^>]*?)(/?)>', body):
    close, name, selfc = m.group(1), m.group(2).lower(), m.group(4)
    if name in SVGTAGS or name in VOID or selfc == '/':
        continue
    if close:
        if not stack:
            errs.append('多余 </%s>' % name)
        elif stack[-1][0] != name:
            errs.append('不匹配 <%s> vs </%s>' % (stack[-1][0], name))
            for i in range(len(stack) - 1, -1, -1):
                if stack[i][0] == name:
                    del stack[i:]
                    break
        else:
            stack.pop()
    else:
        stack.append((name, body[:m.start()].count('\n') + 1))
print('未闭合:', [s[0] + '@' + str(s[1]) for s in stack][:6])
print('错配:', errs[:6])
print('div %d/%d  table %d/%d  tr %d/%d  svg %d/%d' % (
    len(re.findall(r'<div\b', body)), len(re.findall(r'</div>', body)),
    len(re.findall(r'<table\b', body)), len(re.findall(r'</table>', body)),
    len(re.findall(r'<tr\b', body)), len(re.findall(r'</tr>', body)),
    len(re.findall(r'<svg\b', body)), len(re.findall(r'</svg>', body))))
print('裸 <:', len(re.findall(r'<(?![/a-zA-Z!])', body)))
