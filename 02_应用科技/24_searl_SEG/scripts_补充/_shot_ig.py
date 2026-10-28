# -*- coding: utf-8 -*-
"""把 §2.5 那一段单独抽出来截图（不动原页面），用于逐字目视核对"""
import io, os, subprocess, sys

P = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUT = r"C:\tmp\_seg_ig"
os.makedirs(OUT, exist_ok=True)

s = io.open(P, encoding='utf-8').read()
st = s.index('<style>'); en = s.index('</style>') + 8
css = s[st:en]
a = s.index('<h3 id="s25">')
b = s.index('<!-- ============================================ 3 -->')
block = s[a:b]

html = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        + css + '</head><body><div class="wrap">' + block + '</div></body></html>')
f = os.path.join(OUT, 's25.html')
io.open(f, 'w', encoding='utf-8', newline='\n').write(html)

# 第二份：把初始热源改成 300 K（净负工况），看红条是否画出来
f2 = os.path.join(OUT, 's25_300.html')
io.open(f2, 'w', encoding='utf-8', newline='\n').write(html.replace('id="igTn" value="1.0e8"', 'id="igTn" value="300"'))

for tag, src, W, H in (('s25', f, 1300, 1250), ('s25', f, 758, 1900),
                       ('s25_300', f2, 1300, 1250)):
    png = os.path.join(OUT, '%s_%d%s.png' % (tag, W, '_neg' if src == f2 else ''))
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars',
           '--user-data-dir=' + os.path.join(OUT, 'prof%d%s' % (W, '_n' if src == f2 else '')),
           '--virtual-time-budget=4000', '--window-size=%d,%d' % (W, H),
           '--screenshot=' + png, 'file:///' + src.replace('\\', '/')]
    subprocess.run(cmd, capture_output=True, timeout=180)
    print(png, os.path.getsize(png) if os.path.exists(png) else 'MISSING')
