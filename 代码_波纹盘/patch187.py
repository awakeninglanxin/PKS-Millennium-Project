# -*- coding: utf-8 -*-
"""补丁187：把 0.80mm 从「绝对值一票否决」降级为「带说明的相对量」
   师示：页面自己声明"绝对值不可信、排序可信"，却用绝对 0.80 做否决；
        全组归零时整张雷达失去意义。改为：缝<=0(互穿)才否决；0<缝<0.80 只作红线注记。
   范围：只改组合评估 evaNormalize/明细表/说明；不动寻优硬约束（0.86 余量保留）。
"""
import io, os
B = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(B, '_gen_egd_page.py')
gen = io.open(P, encoding='utf-8').read()
assert '_P187_MARK' not in gen, 'p187 已注入'

reps = []
# 1) evaNormalize 一票否决：clr<0.80 -> saf=0 改为 clr<=0 才否决；0<clr<0.80 降到 20 分并注记
reps.append((
"""    if (r.m.clr < 0.80) r.s.saf = 0;                  /* 安全一票否决 */""",
"""    /* ★ 补丁187：0.80mm 从绝对否决降级为相对量——页面声明"绝对值不可信、排序可信"。
       只有真互穿(clr<=0)才一票否决；0<clr<0.80 只把安全分压到 20~40，不再整组归零。 */
    if (r.m.clr <= 0) r.s.saf = 0;                     /* 互穿才否决 */
    else if (r.m.clr < 0.80) r.s.saf = Math.min(r.s.saf, 20 + 25*(r.m.clr/0.80));  /* 红线：降权不否决 */""",
'p187-normalize'))

# 2) 明细表 bad 判定：clr<0.80 -> clr<=0 红底；0<clr<0.80 加 ⚠ 注记
reps.append((
"""      var bad = r.m.clr < 0.80;""",
"""      var bad = r.m.clr <= 0;                       /* ★ 补丁187：仅互穿红底 */
      var warn = r.m.clr > 0 && r.m.clr < 0.80;     /* 0.80 红线：注记不否决 */""",
'p187-bad'))

reps.append((
"""        '<td class="num"' + (bad ? ' style="color:#b03021;font-weight:700"' : '') + '>' + r.m.clr.toFixed(2) + '</td>' +""",
"""        '<td class="num"' + (bad ? ' style="color:#b03021;font-weight:700"' : (warn ? ' style="color:#b8860b"' : '')) + '>' +
          r.m.clr.toFixed(2) + (warn ? ' <span style="font-size:10px">⚠</span>' : '') + '</td>' +""",
'p187-warn-cell'))

# 3) 表头说明
reps.append((
"""<div class="card"><h5>分数明细<span>按综合分降序 · 第一名绿底 · 缝 &lt; 0.80 mm 红底</span></h5>""",
"""<div class="card"><h5>分数明细<span>按综合分降序 · 第一名绿底 · 缝 ≤ 0 红底（互穿否决）· 0~0.80 mm 黄字注记（红线，不否决）</span></h5>""",
'p187-table-head'))

# 4) 说明§⑥ 文案
reps.append((
"""<b>⑥ 通道安全</b>（mm）—— 最小通道缝，低于 0.80&nbsp;mm 直接判不合格（一票否决）；<br>""",
"""<b>⑥ 通道安全</b>（mm）—— 最小通道缝。补丁187：页面声明「绝对值不可信、排序可信」，故 0.80&nbsp;mm 降为<b>红线注记</b>而非绝对否决——只有真互穿（缝 ≤ 0）才一票否决；0~0.80&nbsp;mm 仅降权并标黄，综合分仍参与排序。<br>""",
'p187-explain6'))

for old, new, tag in reps:
    c = gen.count(old)
    if c != 1:
        raise SystemExit('[锚点失败] %s 命中 %d 次' % (tag, c))
    gen = gen.replace(old, new, 1)
    print('OK', tag)

MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert gen.count(MARK) == 1
gen = gen.replace(MARK, "_P187_MARK = True\nprint('  + 补丁187：0.80mm 降级为相对量，互穿才否决')\n\n" + MARK, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(gen)
print('注入完成', len(gen.encode('utf-8')))
