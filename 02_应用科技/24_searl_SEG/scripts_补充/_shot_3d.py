# -*- coding: utf-8 -*-
"""_shot_3d.py —— 单独截 02_双环磁帆 3D 画面，供目视核对（不出交付物）。

用法：py -3.12 scripts_补充/_shot_3d.py [宽] [高] [预跑步数]
预跑步数 >0 时会先同步跑 N 次 step(3)，让涡环/粒子进入稳态 ——
无头 Chrome 的 rAF 帧数不足以自然演化到位。
"""
import io, os, re, subprocess, sys

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
SRC = os.path.join(ROOT, 'koilon磁帆_元宝原件', '02_koilon双环磁帆3D仿真.html')
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = r"C:/tmp/_shot3d"
os.makedirs(OUT, exist_ok=True)

W = int(sys.argv[1]) if len(sys.argv) > 1 else 900
H = int(sys.argv[2]) if len(sys.argv) > 2 else 700
PR = int(sys.argv[3]) if len(sys.argv) > 3 else 260

s = io.open(SRC, encoding='utf-8').read()
if PR:
    s = s.replace('readUI(); readout(); requestAnimationFrame(loop);',
                  'for(var _i=0;_i<%d;_i++) step(3);\nreadUI(); readout();'
                  ' requestAnimationFrame(loop);' % PR)
s = s.replace('<body>', '<body><script>window.__E=[];'
              'window.addEventListener("error",function(e){window.__E.push(e.message+" @"+e.lineno);});</script>', 1)
s = s.replace('</body>', '<script>setTimeout(function(){document.title="ERR:"+'
              '(window.__E.join(" | ")||"none");},1200);</script></body>')
tmp = os.path.join(OUT, 'x.html')
io.open(tmp, 'w', encoding='utf-8', newline='\n').write(s)

png = os.path.join(OUT, 'x_%d.png' % W)
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars',
                '--user-data-dir=' + os.path.join(OUT, 'prof'),
                '--virtual-time-budget=4000', '--window-size=%d,%d' % (W, H),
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
