# -*- coding: utf-8 -*-
"""_shot_v9_symdef.py —— 蛋外鞘：默认打开页面（等密自动开启）的样子

产出 OUT/def_ink.png / om42_ink.png / def_aurora.png / om42_aurora.png
操作走页面自己的滑杆 sOM（触发 input 事件），不走内部字段，确保与老师手拉一致。
"""
import base64
import http.server
import json
import os
import socket
import socketserver
import subprocess
import threading
import time
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_symdef')
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
os.makedirs(OUT, exist_ok=True)


def fp():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


port, cdp = fp(), fp()
h = http.server.SimpleHTTPRequestHandler
httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), lambda *a, **k: h(*a, directory=ROOT, **k))
httpd.daemon_threads = True
threading.Thread(target=httpd.serve_forever, daemon=True).start()
time.sleep(0.3)
prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shotsym_%d' % cdp)
proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
                         '--user-data-dir=' + prof, '--remote-debugging-port=%d' % cdp,
                         '--window-size=1400,900', '--hide-scrollbars',
                         'http://127.0.0.1:%d/%s' % (port, PAGE)],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ws_url = None
for _ in range(120):
    try:
        with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
            for t in json.load(r):
                if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                    ws_url = t['webSocketDebuggerUrl']
        if ws_url:
            break
    except Exception:
        pass
    time.sleep(0.25)

import websocket
ws = websocket.create_connection(ws_url, timeout=90)
mid = [0]


def call(method, params=None):
    mid[0] += 1
    ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
    while True:
        m = json.loads(ws.recv())
        if m.get('id') == mid[0]:
            return m


def ev(e):
    r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True})
    return r.get('result', {}).get('result', {}).get('value')


for _ in range(160):
    if ev('!!window.__egg'):
        break
    time.sleep(0.25)
time.sleep(2.0)

# 收起面板、关呼吸、锁 λ=1
ev("document.getElementById('panel').classList.contains('open') && "
   "document.getElementById('panel').classList.remove('open')")
ev("window.__egg.R.breathing=false;window.__egg.R.manual=true;window.__egg.R.manualLam=1;"
   "window.__egg.R.playing=true;")

CLICK = "(document.getElementById('btnSym').click(),'ok')"
STATE = "JSON.stringify(window.__eggSym.state())"

t0 = time.time()
while time.time() - t0 < 180:
    s = ev("JSON.stringify(window.__eggSym.state())") or ''
    if '"job":false' in s and '"lock":true' in s:
        break
    time.sleep(1.5)
print('自动标定状态:', ev("JSON.stringify(window.__eggSym.state())"))
print('按钮文字:', ev("document.getElementById('btnSym').textContent"))
print('用时 %.1f s' % (time.time() - t0))
for cm, tag in (('aurora', 'auto_aurora'), ('ink', 'auto_ink')):
    ev("window.__egg.setCmap('%s');window.__egg.R.manualLam=1;window.__egg.R.breathing=true;"
       "window.__egg.R.manual=false;" % cm)
    time.sleep(3.0)
    shot = call('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
    p = os.path.join(OUT, tag + '.png')
    open(p, 'wb').write(base64.b64decode(shot['result']['data']))
    print('%-12s -> %s (%d B)' % (tag, p, os.path.getsize(p)))
print('当前 Ω₀ =', ev("+window.__egg.P.OM0.toFixed(3)"), ' λ =', ev("+window.__egg.R.manualLam"))
ws.close()
proc.terminate()
httpd.shutdown()
