# -*- coding: utf-8 -*-
"""_shot_mn.py —— m 芒视觉验证：m=3/5/7/9/12 各截一张俯视图"""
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
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_mnfull')
os.makedirs(OUT, exist_ok=True)


def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h); httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start(); time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_sm%d' % cdp)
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
        if ev("!!(window.__egg && window.__egg.R && window.__egg.mn)"): break
        time.sleep(0.15)
    for _ in range(400):
        w = ev("(function(){var w=document.getElementById('warm');return w?w.style.display:'';})()")
        if w in ('none', ''): break
        time.sleep(0.3)
    time.sleep(1.0)

    ev("""(function(){ var R=__egg.R;
        R.showAxes=false; R.bloom=0.35; R.haze=0;
        function setS(id,v){var e=document.getElementById(id);e.value=v;
          e.dispatchEvent(new Event('input',{bubbles:true}));}
        setS('sJ',0); setS('sRC',0); setS('sR',0.04); setS('sNP',1); setS('sEL',89);
        if(R.showShell!==undefined) R.showShell=false;
        return {el:R.el, R:R.R, J:R.J, RC:R.RC, np:R.np};
        })()""")
    time.sleep(1.0)

    def shot(name):
        rect = ev("(function(){var r=document.getElementById('cv').getBoundingClientRect();"
                  "return [Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)];})()")
        r = call('Page.captureScreenshot', {'format': 'png',
                                            'clip': {'x': rect[0], 'y': rect[1],
                                                     'width': rect[2], 'height': rect[3], 'scale': 1}})
        open(os.path.join(OUT, name + '.png'), 'wb').write(base64.b64decode(r['result']['data']))

    def full(on):
        ev("(function(){var c=document.getElementById('ckMnFull');"
           "if(c){c.checked=%s;c.dispatchEvent(new Event('change',{bubbles:true}));}})()"
           % ('true' if on else 'false'))
        time.sleep(1.6)

    for m in [4, 7]:
        ev("__egg.setMn(%d)" % m)
        time.sleep(0.8)
        ev("__egg.R.playing=true")
        time.sleep(6.0)
        ev("__egg.R.playing=false")
        time.sleep(0.5)
        shot('iso_m%02d' % m)          # 等轴测（默认 35.264°）
        full(True)                      # 锁正俯视
        q = ev("__egg.mn()")
        print('m=%-2d τ=%.2f Ω₀=%.4f ext=%s el=%s' %
              (m, q['span'], q['panelOm'], q.get('extAt'), ev('__egg.R.el')))
        ev("__egg.R.playing=true")
        time.sleep(3.0)
        ev("__egg.R.playing=false")
        time.sleep(0.5)
        shot('top_m%02d' % m)          # 正俯视
        full(False)
    print('out:', OUT)
    proc.terminate()


if __name__ == '__main__':
    main()
