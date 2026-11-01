# -*- coding: utf-8 -*-
"""_shot_v9_mirror.py —— 蛋外鞘动画「镜像反向」截图：面板控件 + 画面正反

产出：panel.png（按钮区裁切）/ off.png / on.png（整页对照）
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
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_mirror')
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
prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shotmir_%d' % cdp)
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


for _ in range(100):
    if ev('!!window.__egg'):
        break
    time.sleep(0.25)
time.sleep(2.0)
call('Page.enable')

# 面板：打开并把「镜像反向」滚到中间，裁一块
ev('try{window.__egg.setPanelOpen(true);}catch(e){};1')
time.sleep(1.0)
box = ev('JSON.stringify((function(){var b=document.getElementById("btnMirror");'
         'if(!b)return null;b.scrollIntoView({block:"center"});'
         'var r=b.getBoundingClientRect();'
         'return {x:Math.max(0,r.left-20),y:Math.max(0,r.top-120),w:400,h:260};})())')
print('面板框:', box)
time.sleep(0.6)
try:
    bb = json.loads(box)
except Exception:
    bb = None
if bb:
    shot('panel.png', {'x': bb['x'], 'y': bb['y'], 'width': bb['w'], 'height': bb['h']})

# 关掉面板，画面正/反各一张
ev('try{window.__egg.setPanelOpen(false);}catch(e){};'
   'try{R.autoRot=false;}catch(e){};1')
time.sleep(2.5)
shot('off.png')
ev('window.__egg.setMirror(true);1')
time.sleep(3.0)
shot('on.png')
print('状态:', ev('JSON.stringify({mirror:window.__egg.mirrorOn(),P_MIRROR:window.__egg.P.MIRROR})'))

ws.close(); proc.terminate(); httpd.shutdown()
