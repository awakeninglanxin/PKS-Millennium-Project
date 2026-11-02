# -*- coding: utf-8 -*-
"""_shot_mncard.py —— 截 m 芒那一行（滑条 + 红字卡片），m=0 与 m=7 各一张"""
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
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_mncard')
os.makedirs(OUT, exist_ok=True)


def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h); httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start(); time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_mc%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(PAGE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1600,1000',
                             '--force-device-scale-factor=1', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for tab in json.load(r):
                    if tab.get('type') == 'page':
                        ws_url = tab['webSocketDebuggerUrl']
            if ws_url: break
        except Exception: pass
        time.sleep(0.2)
    import websocket
    ws = websocket.create_connection(ws_url, timeout=600); mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]: return msg

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': (res['exceptionDetails'].get('exception') or {}).get('description')}
        return res.get('result', {}).get('value')

    for _ in range(400):
        if ev("!!(window.__egg && window.__egg.mn)"): break
        time.sleep(0.15)
    for _ in range(400):
        w = ev("(function(){var w=document.getElementById('warm');return w?w.style.display:'';})()")
        if w in ('none', ''): break
        time.sleep(0.3)
    time.sleep(1.0)

    def shot_el(sel, name, pad=6):
        r = ev("""(function(){var e=document.querySelector(%s);
            if(!e)return null; var b=e.getBoundingClientRect();
            return [Math.round(b.x)-%d,Math.round(b.y)-%d,Math.round(b.width)+%d,Math.round(b.height)+%d];})()"""
               % (json.dumps(sel), pad, pad, pad * 2, pad * 2))
        if not r:
            print('missing', sel); return
        rr = call('Page.captureScreenshot', {'format': 'png',
                                             'clip': {'x': max(0, r[0]), 'y': max(0, r[1]),
                                                      'width': r[2], 'height': r[3], 'scale': 2}})
        open(os.path.join(OUT, name + '.png'), 'wb').write(base64.b64decode(rr['result']['data']))
        print('  shot', name, r)

    ev("(function(){var p=document.getElementById('panel'); if(p)p.classList.add('open');})()")
    time.sleep(0.6)
    ev("(function(){var e=document.getElementById('rowMN'); if(e) e.scrollIntoView({block:'center'});})()")
    time.sleep(0.6)
    shot_el('#rowMN', 'card_m0')
    ev("__egg.setMn(7)")
    time.sleep(0.6)
    ev("(function(){var e=document.getElementById('rowMN'); if(e) e.scrollIntoView({block:'center'});})()")
    time.sleep(0.4)
    shot_el('#rowMN', 'card_m7')
    print('out:', OUT)
    proc.terminate()


if __name__ == '__main__':
    main()
