# -*- coding: utf-8 -*-
"""把「n 刀选项卡」同步到线上发布产物（v22 → v23）。

线上文件被平台注水：每个标签带 data-page-node-id、属性顺序重排、文本中间插 <!--pnid:…-->。
所以**不做整文件文本替换**，只做三件可控的事：
  ① JS 主块整块替换（用 'function integrateP' 定位，<script 的 '>' 到 </script>）
  ② 在 #sNB 那个 input 的 '>' 之后插入 chips 容器（id 定位，不依赖属性顺序）
  ③ CSS 在 button.gh.on{…} 之后追加 dim + grid 三段（该行未被注水，count==1）

自检（这次**必须查位置**，2026-11-01 就是漏了这一条）：
  JS 逐字节相同 / chips 1 次 / pnid 数不变 / sNB < chips < </body> / div 配平 / CSS 在 style 内

用法：py -3.12 patch_egg_online_npick_20261102.py --online <线上文件> --local <本地文件> [--dry]
"""
import argparse
import hashlib
import sys

CSS_OLD = 'button.gh.on{background:var(--acc2);border-color:var(--acc2);color:#fff;box-shadow:none}'
CSS_ADD = CSS_OLD + '''
button.gh.dim{opacity:.5}
/* n 刀挡位：固定 4 列 × 2 行（flex-wrap 会让 12 刀单独掉一行，很难看） */
#bladeNPick{display:grid;grid-template-columns:repeat(4,1fr);gap:5px}
#bladeNPick button{padding:4px 0;font-size:11px;white-space:nowrap;text-align:center}'''

CHIP = ('\n        <div class="presets" id="bladeNPick" '
        'title="点一下直接切到 n 刀（会自动打开刀瓣场，并让 vr / vz 两处同阶）"></div>')


def js_span(s):
    k = s.index('function integrateP')
    i = s.rindex('<script', 0, k)
    i = s.index('>', i) + 1
    j = s.index('</script>', i)
    return i, j


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--online', required=True)
    ap.add_argument('--local', required=True)
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()

    lo = open(a.local, 'rb').read().decode('utf-8')
    on = open(a.online, 'rb').read().decode('utf-8')
    b0, pn0 = len(on.encode()), on.count('data-page-node-id=')

    # ① JS 整块
    li, lj = js_span(lo)
    oi, oj = js_span(on)
    js = lo[li:lj]
    assert 'bladeNPick' in js, '本地 JS 不含 chips 逻辑'
    on = on[:oi] + js + on[oj:]

    # ② chips 容器：定位 #sNB 那个 input 标签的结束 '>'
    k = on.index('id="sNB"')
    a1 = on.rindex('<input', 0, k)
    z1 = on.index('>', k) + 1
    assert z1 - a1 < 400, 'sNB 标签异常长：%d' % (z1 - a1)
    on = on[:z1] + CHIP + on[z1:]

    # ③ CSS
    assert on.count(CSS_OLD) == 1, 'CSS 锚点 %d 次' % on.count(CSS_OLD)
    on = on.replace(CSS_OLD, CSS_ADD, 1)

    # ── 自检 ──
    i2, j2 = js_span(on)
    assert on[i2:j2].encode() == js.encode(), 'JS 块与本地不一致'
    assert on.count('id="bladeNPick"') == 1, 'chips 容器 %d 次' % on.count('id="bladeNPick"')
    assert on.count('data-page-node-id=') == pn0, 'pnid 数变了 %d → %d' % (pn0, on.count('data-page-node-id='))
    i_snb = on.index('id="sNB"')
    i_chip = on.index('id="bladeNPick"')
    i_end = on.index('</body>')
    assert i_snb < i_chip < i_end, 'chips 位置错：sNB %d / chip %d / body %d' % (i_snb, i_chip, i_end)
    assert on.count('<div') == on.count('</div>'), 'div 不配平 %d / %d' % (on.count('<div'), on.count('</div>'))
    i_st = on.index('<style'); i_se = on.index('</style>', i_st)
    i_css = on.index('#bladeNPick{display:grid')
    assert i_st < i_css < i_se, 'CSS 没落在 style 内'
    assert on.count('button.gh.dim') == 1

    out = on.encode()
    print('线上 %d B → %d B（+%d）· pnid %d · md5 %s'
          % (b0, len(out), len(out) - b0, pn0, hashlib.md5(out).hexdigest()[:10]))
    print('JS 块 %d B 逐字节相同 ✓  chips@sNB✓  style 内 ✓  div 配平 ✓' % len(js.encode()))
    if a.dry:
        print('--dry 未落盘')
        return 0
    f = open(a.online, 'r+b'); f.seek(0); f.write(out); f.truncate(); f.close()
    assert hashlib.md5(open(a.online, 'rb').read()).hexdigest() == hashlib.md5(out).hexdigest()
    print('已落盘', a.online)
    return 0


if __name__ == '__main__':
    sys.exit(main())
