# -*- coding: utf-8 -*-
"""_shot_app.py —— 集成台整页截图（指定宽度 / 高度 / 页签）。

用法：py -3.12 scripts_补充/_shot_app.py 1400 2200 v3
"""
import os, subprocess, sys

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
SRC = os.path.join(ROOT, 'AAA_koilon磁帆与SEG飞行原理_集成仿真台.html')
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = r"C:/tmp/_shotapp"
os.makedirs(OUT, exist_ok=True)

W = int(sys.argv[1]) if len(sys.argv) > 1 else 1400
H = int(sys.argv[2]) if len(sys.argv) > 2 else 2200
V = sys.argv[3] if len(sys.argv) > 3 else 'v3'
png = os.path.join(OUT, '%s_%d.png' % (V, W))
url = 'file:///' + SRC.replace('\\', '/') + '#' + V
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars',
                '--user-data-dir=' + os.path.join(OUT, 'prof%d' % (W*1000+H)),
                '--virtual-time-budget=3000', '--window-size=%d,%d' % (W, H),
                '--screenshot=' + png, url], capture_output=True, timeout=150)
print(png, os.path.getsize(png) if os.path.exists(png) else 'MISSING')
