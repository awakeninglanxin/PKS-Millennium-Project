# -*- coding: utf-8 -*-
"""_shot_seg_vlaw.py —— 截 seg_orbit_spin.html 顶栏（三层速度律面板）三态

1) ramp 档（原行为）
2) p=2 档（内层快）
3) 点「ρ中 能动吗？」后的实测结论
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

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_vlaw')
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
prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shotvlaw_%d' % cdp)
proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
                         '--user-data-dir=' + prof, '--remote-debugging-port=%d' % cdp,
                         '--window-size=1400,900', '--hide-scrollbars',
                         'http://127.0.0.1:%d/seg_orbit_spin.html' % port],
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
ws = websocket.create_connection(ws_url, timeout=60)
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


def shot(name, clip=None):
    p = {'format': 'png'}
    if clip:
        p['clip'] = dict(clip, scale=2)
    r = call('Page.captureScreenshot', p)
    d = r.get('result', {}).get('data')
    if d:
        fpth = os.path.join(OUT, name)
        open(fpth, 'wb').write(base64.b64decode(d))
        print(fpth, os.path.getsize(fpth))


for _ in range(80):
    if ev('typeof geo!=="undefined" && !!geo && !!document.getElementById("vLawSel")'):
        break
    time.sleep(0.25)
time.sleep(1.5)
call('Page.enable')

# 顶栏区域（含速度律面板）：从页面顶部裁一块
box = {'x': 0, 'y': 0, 'width': 1400, 'height': 430}
shot('01_ramp.png', box)

ev('onVLawChange("p2");1')
time.sleep(1.2)
shot('02_p2.png', box)

ev('probeMidInvariant();1')
time.sleep(1.2)
h2 = 470
shot('03_probe.png', {'x': 0, 'y': 0, 'width': 1400, 'height': h2})

ev('onVLawChange("peq");1')
time.sleep(1.0)
print('peq 读数:', ev('document.getElementById("vLawTab").textContent.replace(/\\s+/g," ").slice(0,260)'))
shot('04_peq.png', box)

print('---- probe 文本 ----')
print(ev('document.getElementById("vLawProbe").textContent'))

ws.close(); proc.terminate(); httpd.shutdown()
