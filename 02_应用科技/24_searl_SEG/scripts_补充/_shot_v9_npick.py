# -*- coding: utf-8 -*-
"""截图：n 刀选项卡（面板局部 + 整页）。只调 UI，不改文件。"""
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

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_npick')


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    os.makedirs(OUT, exist_ok=True)
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_npick_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1500,980', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(160):
        try:
            import urllib.request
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
    ws = websocket.create_connection(ws_url, timeout=300)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        return r.get('result', {}).get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(200):
        if ev('!!window.__egg && !!window.__egg.pickBladeN'):
            break
        time.sleep(0.25)

    def shot(name, clip=None):
        p = {'format': 'png', 'captureBeyondViewport': False}
        if clip:
            p['clip'] = dict(clip, scale=1.6)
        d = call('Page.captureScreenshot', p)
        data = d['result']['data']
        fp = os.path.join(OUT, name)
        open(fp, 'wb').write(base64.b64decode(data))
        print('%s  %d B' % (fp, os.path.getsize(fp)))

    call('Page.enable')

    # ① 关态（chips 全 dim，只有 3 刀亮）
    ev("window.__egg.setPanelOpen(true)")
    ev('window.__egg.setBlade(false)')
    ev("""(function(){var R=window.__egg.R;R.playing=false;R.breathing=false;R.autoRot=false;
       R.manual=true;R.manualLam=1;return 1;})()""")
    time.sleep(1.6)
    ev("document.getElementById('rowNB').scrollIntoView({block:'center'})")
    time.sleep(0.7)
    CLIP = ("(function(){var pb=document.getElementById('panelBody').getBoundingClientRect();"
            "var t=document.getElementById('rowNB').getBoundingClientRect();"
            "return {x:Math.max(0,pb.left-4),y:Math.max(0,t.top-62),"
            "width:Math.min(pb.width+8,window.innerWidth-pb.left),height:t.height+104};})()")
    r = ev(CLIP)
    shot('a_off.png', r)

    # ② 点 5 刀：自动开 + 同阶
    ev("document.querySelector('#bladeNPick button[data-nb=\"5\"]').click()")
    time.sleep(0.4)
    print('state:', ev("JSON.stringify(window.__egg.bladeP())"))
    for _ in range(60):
        if ev('window.__egg.nRefresh===0'):
            break
        time.sleep(0.25)
    ev("document.getElementById('rowNB').scrollIntoView({block:'center'})")
    time.sleep(0.8)
    r2 = ev(CLIP)
    shot('b_on5_panel.png', r2)
    shot('c_on5_full.png')

    proc.terminate(); httpd.shutdown(); ws.close()
    print('OUT', OUT)


if __name__ == '__main__':
    main()
