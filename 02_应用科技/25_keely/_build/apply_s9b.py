#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
把 ⑨-bis（海水淡化：热超导 + 声振动）插入 K8 页面。
三处改动，全部幂等：
  1) 导航加一项  ⑨-bis 海水淡化
  2) 正文在 <!-- ⑩ --> 之前插入 _frag_s9b.html
  3) ⑫ 出处表补 3 条（web_416 / 417 / 418）
行尾自适应（CRLF / LF 并存），不碰其它字节。
"""
import io, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'K8_热声子通道_渠氏热超导与倍频谐振.html')
FRAG = os.path.join(ROOT, '_build', '_frag_s9b.html')

raw = io.open(PAGE, 'rb').read().decode('utf-8')
crlf = '\r\n' in raw
N = '\r\n' if crlf else '\n'
print('行尾:', 'CRLF' if crlf else 'LF', '| 原大小', len(raw))

frag = io.open(FRAG, 'rb').read().decode('utf-8')
frag = frag.replace('\r\n', '\n').replace('\n', N).rstrip() + N + N

changed = []

# ---------- 1) 导航 ----------
nav_old = '<a class="nv" href="#s9">\u2468 三步设计</a>'
nav_new = nav_old + N + '  <a class="nv" href="#s9b">\u2468-bis 海水淡化</a>'
if 'href="#s9b"' in raw:
    print('导航: 已存在，跳过')
else:
    assert raw.count(nav_old) == 1, '导航锚点不唯一/未找到: %d' % raw.count(nav_old)
    raw = raw.replace(nav_old, nav_new)
    changed.append('nav')

# ---------- 2) 正文 ----------
marker = '<!-- ============ \u2469 ============ -->'
if 'id="s9b"' in raw:
    print('正文: 已存在，跳过')
else:
    assert raw.count(marker) == 1, '\u2469 标记不唯一'
    raw = raw.replace(marker, frag + marker)
    changed.append('body')

# ---------- 3) 出处表 ----------
ref_anchor = '''    <tr><td>[web_415]</td><td>Grokipedia\u300cSound amplification by stimulated emission of radiation\u300d\u7efc\u8ff0\u6761\u76ee</td>
      <td><span class="tag no">D</span></td><td>\u2465 SASER \u666e\u904d\u9650\u5236\uff1a\u6548\u7387 1\u201310%\u3001\u4f4e\u6e29\u9700\u6c42\u3001\u5fae\u74e6\u8f93\u51fa</td></tr>'''
ref_new = ref_anchor + '''
    <tr><td>[web_416]</td><td>\u5e7f\u5dde\u4e2d\u56fd\u79d1\u5b66\u9662\u5148\u8fdb\u6280\u672f\u7814\u7a76\u6240 \u00d7 \u5357\u65b9\u6d77\u4e0a\u98ce\u7535\u8054\u5408\u5f00\u53d1\u6709\u9650\u516c\u53f8\uff1a\u73e0\u6d77\u6842\u5c71\u5c9b\u67f4\u6cb9\u673a\u7f38\u5957\u51b7\u5374\u6c34\u4f59\u70ed\u9a71\u52a8\u6d77\u6c34\u6de1\u5316\u793a\u8303\u7cfb\u7edf\uff082016\uff09</td>
      <td><span class="tag mid">C</span></td><td>\u2468-bis\uff1a<b>4 \u6548\u5854\u5f0f LT-MED / 60 t·d\u207b\u00b9 / 1000 kW \u67f4\u6cb9\u673a / \u9664\u76d0\u7387 &gt; 99 % / \u8d1f\u8377 30\u2013100 % / \u5bff\u547d 15 \u5e74</b>\uff1b\u65e0\u540c\u884c\u8bc4\u8bae\u3001<b>\u65e0\u516c\u5f00\u5428\u6c34\u6210\u672c</b></td></tr>
    <tr><td>[web_417]</td><td>Sun Y, Shi D, Li W, Zhuo S, Wang Y, \u2026 Li Z. <i>Enhancing ion rejection rate in freeze desalination through vibrations</i>. <b>Desalination</b> 619, 119583 (2026, online 2025)</td>
      <td><span class="tag ok">B</span></td><td>\u2468-bis \u9ad8\u6e29\u6cd5\u80fd\u8017\u57fa\u51c6\uff081.5\u20133.5 kWh \u7535 + 42.7\u201362.6 kWh \u70ed / m\u00b3\uff09\uff1b\u632f\u52a8\u52a9\u51b7\u51bb\u8131\u76d0\uff1a\u5b9e\u9a8c 0.5\u20132.0 mm / 10\u2013100 Hz\uff0c\u4e24\u6b21\u5faa\u73af\u540e\u79bb\u5b50\u6392\u65a5\u7387 &gt; 98.2 %</td></tr>
    <tr><td>[web_418]</td><td>Wang Y, Shi D, Huang B, Li Z. <i>Effects of Mechanical Vibration on the Ice Growth Rate</i>. <b>J. Phys. Chem. B</b> 130(11), 3187\u20133192 (2026)</td>
      <td><span class="tag ok">B</span></td><td>\u2468-bis\uff1a\u51b0\u751f\u957f\u901f\u7387\u5bf9\u632f\u52a8\u9891\u7387\u975e\u5355\u8c03\uff0c\u5728\u63a5\u8fd1\u6c22\u952e\u672c\u5f81\u9891\u7387\u65f6\u53d6\u6700\u5c0f \u21d2 \u300c\u632f\u52a8\u4e0d\u662f\u8d8a\u5f3a\u8d8a\u597d\u300d</td></tr>'''
if '[web_416]' in raw:
    print('出处表: 已存在，跳过')
else:
    assert raw.count(ref_anchor) == 1, '出处表锚点不唯一: %d' % raw.count(ref_anchor)
    raw = raw.replace(ref_anchor, ref_new)
    changed.append('refs')

# ---------- 4) 页脚补一句 ----------
foot_old = '  <p>\u6570\u5b57\u4ee5\u5404\u6587\u732e\u539f\u6587\u4e3a\u51c6\uff1b\u6807 C \u7684\u590d\u7b97\u7531 <span class="cnt">_build/verify.py</span> \u72ec\u7acb\u6838\u9a8c\u3002</p>'
foot_new = foot_old + N + '  <p>\u2468-bis \u7684\u70ed\u529b\u5b66\u4e0e\u6210\u672c\u590d\u7b97\u7531 <span class="cnt">_build/verify_desal.py</span> \u72ec\u7acb\u91cd\u8dd1\uff1b\u5b83\u4e0d\u8bfb\u9875\u9762\u91cc\u7684 JS\uff0c\u53ea\u91cd\u7b97\u6570\u5b57\u3002</p>'
if 'verify_desal.py' in raw:
    print('页脚: 已存在，跳过')
else:
    assert raw.count(foot_old) == 1, '页脚锚点不唯一: %d' % raw.count(foot_old)
    raw = raw.replace(foot_old, foot_new)
    changed.append('foot')

io.open(PAGE, 'wb').write(raw.encode('utf-8'))
print('已改:', changed or '无')
print('新大小: %d (Δ %+d)' % (len(raw), len(raw) - 0))
