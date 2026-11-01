# -*- coding: utf-8 -*-
"""_shot_v9_asym.py —— 蛋外鞘：λ=1 / λ=0.885 两张整页截图（看上下疏密与深浅）

产出：OUT/lam100.png / lam0885.png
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
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_asym')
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
prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shotasym_%d' % cdp)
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

# 关呼吸、锁 λ；面板收起，画面更干净
ev("document.getElementById('panel').classList.contains('open') && "
   "document.getElementById('panel').classList.remove('open')")
ev("window.__egg.R.breathing=false;window.__egg.R.manual=true;window.__egg.R.playing=true;")

for lam, name in ((1.0, 'lam100'), (0.885, 'lam0885')):
    for cm, suffix in (('aurora', ''), ('ink', '_ink')):
        ev("window.__egg.setCmap('%s'); window.__egg.R.manualLam=%f; window.__egg.R.playing=true;"
           % (cm, lam))
        time.sleep(2.6)
        got = ev("document.getElementById('hL').textContent")
        shot = call('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
        data = shot.get('result', {}).get('data')
        p = os.path.join(OUT, name + suffix + '.png')
        with open(p, 'wb') as f:
            f.write(base64.b64decode(data))
        print('%-14s λ读数=%s  ->  %s (%d B)' % (name + suffix, got, p, os.path.getsize(p)))

ws.close()
proc.terminate()
httpd.shutdown()
