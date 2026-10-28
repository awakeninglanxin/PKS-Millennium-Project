# -*- coding: utf-8 -*-
"""只截 §7.5 这一节，用于目视核对排版。"""
import io, os, re, subprocess

SRC = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUT = r"C:\tmp\_seg_dpu"
os.makedirs(OUT, exist_ok=True)

html = io.open(SRC, encoding='utf-8').read()
css = re.search(r'<style>.*?</style>', html, re.S).group(0)
i = html.index('<!-- ============================================ 7.5 -->')
j = html.index('<!-- ============================================ 8 -->')
block = html[i:j]

page = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        + css + '</head><body><div class="wrap">' + block + '</div></body></html>')
f = os.path.join(OUT, 's75.html')
io.open(f, 'w', encoding='utf-8', newline='\n').write(page)

for W, H in ((1300, 6200), (758, 9000)):
    png = os.path.join(OUT, 's75_%d.png' % W)
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars',
           '--user-data-dir=' + os.path.join(OUT, 'prof%d' % W),
           '--virtual-time-budget=5000', '--window-size=%d,%d' % (W, H),
           '--screenshot=' + png, 'file:///' + f.replace('\\', '/')]
    subprocess.run(cmd, capture_output=True, timeout=180)
    print(png, os.path.getsize(png) if os.path.exists(png) else 'MISSING')
