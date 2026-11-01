# -*- coding: utf-8 -*-
"""_shot_v9_iso.py —— 蛋外鞘：等轴测视角截图（默认视角 + 剖面面板）

产出 OUT/iso_default.png / iso_lam1.png / iso_onion.png
   iso_default : 打开即等轴测（az=45°, el=35.264°），HUD 显示「轴比 1.000:1.000:1.000 ✓ 等轴测」
   iso_lam1    : λ=1 黄金蛋、锁视角、呼吸关（形状最清楚）
   iso_onion   : 同上但把「等密」关掉（?symlock=0 的对照，看原始密度分布）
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
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_iso')
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
os.makedirs(OUT, exist_ok=True)


def fp():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def session(page, tag, extra_js=None, wait=6.0):
    port, cdp = fp(), fp()
    h = http.server.SimpleHTTPRequestHandler
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port),
                                            lambda *a, **k: h(*a, directory=ROOT, **k))
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shotiso_%d' % cdp)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1400,900',
                             '--hide-scrollbars',
                             'http://127.0.0.1:%d/%s' % (port, page)],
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
    time.sleep(2.5)
    if extra_js:
        ev(extra_js)
    time.sleep(wait)
    print('  %-12s el=%s az=%s 轴比=%s' % (tag, ev("document.getElementById('sEL').value"),
                                          ev("document.getElementById('sAZ').value"),
                                          ev("document.getElementById('hAx').innerText")))
    shot = call('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
    p = os.path.join(OUT, tag + '.png')
    open(p, 'wb').write(base64.b64decode(shot['result']['data']))
    print('  %-12s -> %s (%d B)' % (tag, p, os.path.getsize(p)))
    ws.close()
    proc.terminate()
    httpd.shutdown()
    time.sleep(0.5)
    return p


JS_LAM1 = ("(function(){var E=window.__egg;E.R.breathing=false;E.R.manual=true;E.R.manualLam=1;"
           "E.R.playing=true;var s=document.getElementById('sLMN');s.value='1';"
           "s.dispatchEvent(new Event('input',{bubbles:true}));return 1;})()")

if __name__ == '__main__':
    print('等轴测截图：')
    import sys as _s
    which = _s.argv[1] if len(_s.argv) > 1 else 'all'
    if which in ('all', 'lam1'):
        session("黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0", "iso_lam1", JS_LAM1, 7.0)
    if which in ('all', 'def'):
        # 默认路径（等密自动标定 + 呼吸）——与老师截图同一状态，用来看改前改后
        session("黄金极限蛋外鞘_呼吸渐变动画.html", "iso_def", None, 14.0)
