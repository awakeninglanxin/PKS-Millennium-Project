# -*- coding: utf-8 -*-
"""_shot_mod.py —— 单独截某个原件页（用于 Ⅳ / Ⅴ 的 2D 画面核对）。"""
import io, os, re, subprocess, sys

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = r"C:/tmp/_shotmod"
os.makedirs(OUT, exist_ok=True)

fn = sys.argv[1]
W = int(sys.argv[2]) if len(sys.argv) > 2 else 900
H = int(sys.argv[3]) if len(sys.argv) > 3 else 620
PR = int(sys.argv[4]) if len(sys.argv) > 4 else 200

SRC = os.path.join(ROOT, 'koilon磁帆_元宝原件', fn)
s = io.open(SRC, encoding='utf-8').read()
if PR:
    # 只在最后一行启动处插预跑，绝不碰 loop() 内部那次 rAF（否则递归自调用会卡死）
    anchor = 'readUI(); readout();'
    k = s.rindex(anchor)
    s = s[:k + len(anchor)] + ('\nfor(var _i=0;_i<%d;_i++) step(1);' % PR) + s[k + len(anchor):]
s = s.replace('<body>', '<body><script>window.__E=[];'
              'window.addEventListener("error",function(e){window.__E.push(e.message+"@"+e.lineno);});</script>', 1)
s = s.replace('</body>', '<script>setTimeout(function(){document.title="ERR:"+'
              '(window.__E.join(" | ")||"none");},1200);</script></body>')
tmp = os.path.join(OUT, 'x.html')
io.open(tmp, 'w', encoding='utf-8', newline='\n').write(s)

png = os.path.join(OUT, fn.split('_')[0] + '.png')
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars',
                '--user-data-dir=' + os.path.join(OUT, 'prof'),
                '--virtual-time-budget=5000', '--window-size=%d,%d' % (W, H),
                '--screenshot=' + png, 'file:///' + tmp.replace('\\', '/')],
               capture_output=True, timeout=240)
r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                    '--user-data-dir=' + os.path.join(OUT, 'prof'),
                    '--virtual-time-budget=2500', '--window-size=%d,%d' % (W, H),
                    '--dump-dom', 'file:///' + tmp.replace('\\', '/')],
                   capture_output=True, text=True, timeout=240)
m = re.search(r'<title>(.*?)</title>', r.stdout, re.S)
print(png, os.path.getsize(png) if os.path.exists(png) else 'MISSING')
print('JS错误:', m.group(1) if m else '?')
