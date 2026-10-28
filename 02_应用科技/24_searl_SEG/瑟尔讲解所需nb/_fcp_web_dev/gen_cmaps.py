# -*- coding: utf-8 -*-
"""生成网页用的 colormap 段（数据 + 函数），并可幂等地打补丁进成品 HTML。

数据源（随本目录保存，许可：matplotlib BSD）：
  mpl_colormaps.py —— matplotlib v3.8.4 的 lib/matplotlib/_cm_listed.py，内含
                      viridis / plasma / magma / inferno / cividis / turbo 六张 256 级浮点表
                      （其中 viridis/plasma/magma/inferno 本身源自 BIDS/colormap，CC0）
  重新获取：curl -sL -o mpl_colormaps.py \
    https://cdn.jsdelivr.net/gh/matplotlib/matplotlib@v3.8.4/lib/matplotlib/_cm_listed.py

用法：
  python gen_cmaps.py            # 只生成 cmaps_gen.js
  python gen_cmaps.py --patch    # 生成并把 <script> 段里的 CMAP 块同步进 HTML
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(HERE, '..', '频率弦投影FrequencyChordProjection.html')
OUT = os.path.join(HERE, 'cmaps_gen.js')

# 需要从 matplotlib 官方 256 级表里取的（顺序 = 下拉框里的展示顺序）
LUT_NAMES = ['viridis', 'plasma', 'magma', 'inferno', 'cividis', 'turbo']

BEGIN = '/*==CMAP-BEGIN==*/'
END = '/*==CMAP-END==*/'


def parse_table(src, name):
    """从 python 源码里抠出 _<name>_data = [[...], ...] 的 256 个 RGB 三元组"""
    m = re.search(r'^_%s_data = \[\[' % name, src, re.M)
    if not m:
        raise SystemExit('未找到 _%s_data' % name)
    i = src.index('[[', m.start())
    depth = 0
    j = i
    while j < len(src):
        c = src[j]
        if c == '[':
            depth += 1
        elif c == ']':
            depth -= 1
            if depth == 0:
                break
        j += 1
    body = src[i:j + 1]
    rows = re.findall(r'\[([0-9eE+\-.,\s]+)\]', body)
    out = []
    for r in rows:
        parts = [p.strip() for p in r.split(',') if p.strip()]
        if len(parts) != 3:
            continue
        rgb = [max(0, min(255, int(round(float(p) * 255)))) for p in parts]
        out.append(rgb)
    return out


def hexify(table):
    return ''.join('%02x%02x%02x' % (r, g, b) for r, g, b in table)


def wrap_hex(h, per=64):
    """把一个长 hex 串折成 JS 相邻字符串拼接，便于阅读与 diff"""
    chunks = [h[i:i + per] for i in range(0, len(h), per)]
    if len(chunks) == 1:
        return "'%s'" % chunks[0]
    return "\n      + ".join("'%s'" % c for c in chunks)


def load_sources():
    src = open(os.path.join(HERE, 'mpl_colormaps.py'), 'rb').read().decode('utf-8', 'replace')
    out = {}
    for n in LUT_NAMES:
        t = parse_table(src, n)
        if len(t) != 256:
            raise SystemExit('%s 表长度 %d ≠ 256' % (n, len(t)))
        out[n] = t
    return out


# ---------------------------------------------------------------- 生成 JS
def build_js(luts):
    lines = []
    A = lines.append
    A('/* =====================================================================')
    A('   配色表（colormap）—— 由 _fcp_web_dev/gen_cmaps.py 自动生成，请勿手改')
    A('')
    A('   输入 u ∈ [0,1]（越界会自动夹到边缘），返回 [r, g, b]，各分量 0~255。')
    A('   6 个 256 级精确表来自 matplotlib 官方数据（CC0 / BSD）：')
    A('     ' + ' / '.join(LUT_NAMES))
    A('   其余按 matplotlib 的公开定义直接计算（hsv / jet / rainbow / cool /')
    A('   spring / summer / autumn / winter / hot / gray / copper / pink）。')
    A('   ===================================================================== */')
    A('')
    A('const CMAP_LUT_HEX = {')
    for n in LUT_NAMES:
        A('  %s:' % n)
        A('      %s,' % wrap_hex(hexify(luts[n])))
    A('};')
    A('')
    A('const hsv2rgb = function (h, s, v) {')
    A('  h = ((h % 1) + 1) % 1;')
    A('  const i = Math.floor(h * 6), f = h * 6 - i;')
    A('  const p = v * (1 - s), q = v * (1 - f * s), t = v * (1 - (1 - f) * s);')
    A('  let r, g, b;')
    A('  switch (i % 6) {')
    A('    case 0: r = v; g = t; b = p; break;')
    A('    case 1: r = q; g = v; b = p; break;')
    A('    case 2: r = p; g = v; b = t; break;')
    A('    case 3: r = p; g = q; b = v; break;')
    A('    case 4: r = t; g = p; b = v; break;')
    A('    default: r = v; g = p; b = q;')
    A('  }')
    A('  return [r * 255, g * 255, b * 255];')
    A('};')
    A('')
    A('function cmCl(x) { return x < 0 ? 0 : (x > 1 ? 1 : x); }')
    A('')
    A('/* 256 级十六进制表 → 查表函数（线性插值） */')
    A('function cmLUT(hex) {')
    A('  const n = hex.length / 6;')
    A('  const R = new Uint8Array(n), G = new Uint8Array(n), B = new Uint8Array(n);')
    A('  for (let i = 0; i < n; i++) {')
    A('    R[i] = parseInt(hex.substr(i * 6, 2), 16);')
    A('    G[i] = parseInt(hex.substr(i * 6 + 2, 2), 16);')
    A('    B[i] = parseInt(hex.substr(i * 6 + 4, 2), 16);')
    A('  }')
    A('  return function (u) {')
    A('    const x = cmCl(u) * (n - 1);')
    A('    const i = Math.floor(x), t = x - i, j = i + 1 < n ? i + 1 : n - 1;')
    A('    return [R[i] + (R[j] - R[i]) * t, G[i] + (G[j] - G[i]) * t, B[i] + (B[j] - B[i]) * t];')
    A('  };')
    A('}')
    A('')
    A('/* 名字 → 求色函数。键顺序 = 下拉框顺序（首项 hsv 为默认） */')
    A('const CMAPS = {')
    A('  hsv:     function (u) { return hsv2rgb(u, 1, 1); },')
    A('  turbo:   cmLUT(CMAP_LUT_HEX.turbo),')
    A('  jet:     function (u) { u = cmCl(u); return [')
    A('             cmCl(Math.min(4 * u - 1.5, -4 * u + 4.5)) * 255,')
    A('             cmCl(Math.min(4 * u - 0.5, -4 * u + 3.5)) * 255,')
    A('             cmCl(Math.min(4 * u + 0.5, -4 * u + 2.5)) * 255]; },')
    A('  rainbow: function (u) { return hsv2rgb(0.75 * (1 - cmCl(u)), 1, 1); },')
    for n in ['viridis', 'plasma', 'magma', 'inferno', 'cividis']:
        A('  %s: cmLUT(CMAP_LUT_HEX.%s),' % (n, n))
    A('  cool:    function (u) { u = cmCl(u); return [u * 255, (1 - u) * 255, 255]; },')
    A('  spring:  function (u) { u = cmCl(u); return [255, u * 255, (1 - u) * 255]; },')
    A('  summer:  function (u) { u = cmCl(u); return [u * 255, (0.5 + 0.5 * u) * 255, 102]; },')
    A('  autumn:  function (u) { u = cmCl(u); return [255, u * 255, 0]; },')
    A('  winter:  function (u) { u = cmCl(u); return [0, u * 255, (1 - 0.5 * u) * 255]; },')
    A('  hot:     function (u) { u = cmCl(u); return [cmCl(3 * u) * 255,')
    A('             cmCl(3 * u - 1) * 255, cmCl(3 * u - 2) * 255]; },')
    A('  gray:    function (u) { u = cmCl(u); return [u * 255, u * 255, u * 255]; },')
    A('  copper:  function (u) { u = cmCl(u); return [Math.min(1, 1.25 * u) * 255,')
    A('             Math.min(1, 0.7812 * u) * 255, Math.min(1, 0.4975 * u) * 255]; },')
    A('  pink:    function (u) { u = cmCl(u); const q = Math.sqrt((2 * u + 1) / 3);')
    A('             return [q * 255, u * 255, q * 255]; }')
    A('};')
    A('')
    A('/* 下拉框里的顺序（与 CMAPS 键一一对应） */')
    A('const CMAP_ORDER = [')
    A("  'hsv', 'turbo', 'jet', 'rainbow', 'viridis', 'plasma', 'magma',")
    A("  'inferno', 'cividis', 'cool', 'spring', 'summer', 'autumn',")
    A("  'winter', 'hot', 'gray', 'copper', 'pink'")
    A('];')
    A('')
    A('/* 中文/括号标注，只用于下拉框显示 */')
    A('const CMAP_NOTE = {')
    A("  hsv: 'hsv', turbo: 'turbo', jet: 'jet', rainbow: 'rainbow',")
    A("  viridis: 'viridis', plasma: 'plasma', magma: 'magma', inferno: 'inferno',")
    A("  cividis: 'cividis', cool: 'cool', spring: 'spring', summer: 'summer',")
    A("  autumn: 'autumn', winter: 'winter', hot: 'hot', gray: 'gray',")
    A("  copper: 'copper', pink: 'pink'")
    A('};')
    A('')
    return '\n'.join(lines)


def main():
    luts = load_sources()
    js = build_js(luts)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(js + '\n')
    print('写出 %s（%d 字节）' % (OUT, len(js.encode('utf-8'))))

    if '--patch' not in sys.argv:
        return
    html = open(HTML, 'rb').read().decode('utf-8')
    block = BEGIN + '\n' + js + '\n' + END
    if BEGIN in html and END in html:
        i = html.index(BEGIN)
        j = html.index(END) + len(END)
        html = html[:i] + block + html[j:]
    else:
        anchor = 'const TAU = 2 * Math.PI;'
        if anchor not in html:
            raise SystemExit('HTML 里找不到锚点 "%s"' % anchor)
        html = html.replace(anchor, block + '\n\n' + anchor, 1)
    with open(HTML, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)
    print('已打补丁进 %s' % HTML)


if __name__ == '__main__':
    main()
