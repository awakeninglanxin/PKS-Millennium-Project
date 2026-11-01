# -*- coding: utf-8 -*-
"""_shot_v9_np.py —— 蛋外鞘：粒子数 N 滑杆 0 ~ 1680 的三档实拍

产出 OUT/ 下 np0.png / np1.png / np1680.png（参数面板保持展开，能看到滑杆读数）。
操作一律走页面自己的滑杆 sNP（触发 input），与老师手拖一致。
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
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_np')
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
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
prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shotnp_%d' % cdp)
proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
                         '--user-data-dir=' + prof, '--remote-debugging-port=%d' % cdp,
                         '--window-size=1500,950', '--hide-scrollbars',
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
ws = websocket.create_connection(ws_url, timeout=120)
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

# 面板展开、锁 λ=1、停在有丝的状态
ev("window.__egg.setPanelOpen(true)")
time.sleep(0.6)
ev("window.__egg.R.breathing=false;window.__egg.R.manual=true;window.__egg.R.manualLam=1;"
   "window.__egg.R.playing=true;window.__egg.setCmap('aurora');")
time.sleep(1.5)

SET = ("(function(){var s=document.getElementById('sNP');s.value='%d';"
       "s.dispatchEvent(new Event('input',{bubbles:true}));"
       "return +window.__egg.R.np;})()")
TOT = ("(function(){var C=window.__egg.CN(),n=window.__egg.R.np,s=0;"
       "for(var i=0;i<n;i++)s+=C[i]|0;return s;})()")

for n, tag, waitp in ((0, 'np0', 0), (1, 'np1', 900), (1680, 'np1680', 120000)):
    got = ev(SET % n)
    print('设 N=%d → R.np=%r' % (n, got))
    if waitp:
        t0 = time.time()
        while time.time() - t0 < 60:
            t = ev(TOT) or 0
            if t >= waitp:
                break
            time.sleep(1.2)
    time.sleep(2.6)
    tot = ev(TOT)
    shot = call('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
    p = os.path.join(OUT, tag + '.png')
    open(p, 'wb').write(base64.b64decode(shot['result']['data']))
    print('  %-8s totalPts=%-7r MAXP=%r  -> %s (%d B)'
          % (tag, tot, ev('window.__egg.MAXP()'), p, os.path.getsize(p)))

ws.close()
proc.terminate()
httpd.shutdown()
