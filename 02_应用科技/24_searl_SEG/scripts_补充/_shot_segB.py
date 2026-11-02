# -*- coding: utf-8 -*-
"""_shot_segB.py —— v9.28 SEG 数据窗视觉验证（左栏整列 / 窗口特写 / 窄屏）"""
import base64
import functools
import http.server
import json
import os
import socket
import socketserver
import subprocess
import threading
import time
import urllib.parse
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'
OUT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/_diag_segB"
os.makedirs(OUT, exist_ok=True)


def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def run(size, tag):
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h); httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start(); time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_ss%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(PAGE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=' + size,
                             '--force-device-scale-factor=1', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for tab in json.load(r):
                    if tab.get('type') == 'page':
                        ws_url = tab['webSocketDebuggerUrl']
            if ws_url:
                break
        except Exception:
            pass
        time.sleep(0.2)
    import websocket
    ws = websocket.create_connection(ws_url, timeout=600); mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': (res['exceptionDetails'].get('exception') or {}).get('description')}
        return res.get('result', {}).get('value')

    for _ in range(400):
        if ev("!!(window.__egg && window.__egg.seg && window.__fitSres)"):
            break
        time.sleep(0.15)
    for _ in range(200):
        w = ev("(function(){var w=document.getElementById('warm');return w?w.style.display:'';})()")
        if w in ('none', ''):
            break
        time.sleep(0.3)
    time.sleep(1.2)
    ev("__fitSres()")
    time.sleep(0.4)

    def clip(name, sel):
        rect = ev("(function(){var r=document.querySelector('%s').getBoundingClientRect();"
                  "return [Math.round(r.x)-2,Math.round(r.y)-2,Math.round(r.width)+4,Math.round(r.height)+4];})()" % sel)
        r = call('Page.captureScreenshot', {'format': 'png',
                                            'clip': {'x': rect[0], 'y': rect[1],
                                                     'width': rect[2], 'height': rect[3], 'scale': 2}})
        open(os.path.join(OUT, '%s_%s.png' % (tag, name)), 'wb').write(base64.b64decode(r['result']['data']))

    def full(name):
        r = call('Page.captureScreenshot', {'format': 'png'})
        open(os.path.join(OUT, '%s_%s.png' % (tag, name)), 'wb').write(base64.b64decode(r['result']['data']))

    g = ev("(function(){function r(id){var e=document.getElementById(id);if(!e)return null;"
           "var b=e.getBoundingClientRect();return [Math.round(b.top),Math.round(b.bottom),Math.round(b.height)];}"
           "return {vw:innerWidth,vh:innerHeight,wres:r('wres'),sres:r('sres'),nav:r('nav'),prof:r('prof')};})()")
    print('[%s %s]' % (tag, size), json.dumps(g, ensure_ascii=False))
    full('full')
    clip('card', '#sres')

    # 切一档：m=7 / 方案B，看面板是否跟着变
    ev("(function(){__egg.setSeg('m',7);__egg.setSeg('mech','B');return 1;})()")
    time.sleep(0.5)
    clip('card_m7_B', '#sres')
    ws.close(); proc.terminate(); httpd.shutdown()


if __name__ == '__main__':
    run('1600,1100', 'w1600')
    run('1280,800', 'w1280')
    print('out:', OUT)
