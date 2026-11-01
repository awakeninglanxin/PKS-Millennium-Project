# -*- coding: utf-8 -*-
"""_shot_v9_seed.py —— 蛋外鞘动画「普通流线 / 闭合轨道种子」对照截图

用法：py -3.12 scripts_补充/_shot_v9_angmom.py [宽] [高]
输出：<TEMP>/_shotangm/ 下 diff.png（差动档）与 angm.png（自由内落档）
"""
import functools
import http.server
import json
import os
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shotseed')


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def main():
    W = int(sys.argv[1]) if len(sys.argv) > 1 else 1400
    H = int(sys.argv[2]) if len(sys.argv) > 2 else 900
    os.makedirs(OUT, exist_ok=True)
    port, cdp = free_port(), free_port()

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)

    profile = os.path.join(OUT, 'prof_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([
        CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
        '--hide-scrollbars', '--user-data-dir=' + profile,
        '--remote-debugging-port=%d' % cdp, '--window-size=%d,%d' % (W, H), url,
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    ws_url = None
    for _ in range(120):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for t in json.load(r):
                    if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                        ws_url = t['webSocketDebuggerUrl']
                        break
            if ws_url:
                break
        except Exception:
            pass
        time.sleep(0.25)
    if not ws_url:
        proc.terminate()
        httpd.shutdown()
        print('FAIL: 无 CDP 目标')
        return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=60)
    mid = [0]

    def call(method, params=None, timeout=60):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
        t0 = time.time()
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg
            if time.time() - t0 > timeout:
                return {}

    call('Runtime.enable')
    call('Page.enable')
    for _ in range(120):
        r = call('Runtime.evaluate', {'expression': '!!window.__egg', 'returnByValue': True})
        if r.get('result', {}).get('result', {}).get('value'):
            break
        time.sleep(0.25)

    def shot(name):
        r = call('Page.captureScreenshot', {'format': 'png'}, timeout=120)
        data = r.get('result', {}).get('data')
        if not data:
            print('截图失败', name)
            return None
        import base64
        p = os.path.join(OUT, name)
        open(p, 'wb').write(base64.b64decode(data))
        print(p, os.path.getsize(p))
        return p

    time.sleep(2.0)
    shot('normal.png')

    # 搜闭合轨道
    call('Runtime.evaluate', {'expression': 'document.getElementById("btnOrb").click();1',
                              'returnByValue': True})
    ready = False
    for _ in range(120):
        v = call('Runtime.evaluate', {'expression': 'window.__egg.orbReady()',
                                      'returnByValue': True})
        if v.get('result', {}).get('result', {}).get('value'):
            ready = True
            break
        time.sleep(0.5)
    print('闭合解就绪:', ready)

    if ready:
        call('Runtime.evaluate', {'expression':
            'try{R.autoRot=false;}catch(e){};window.__egg.setSeedOrb(true);1', 'returnByValue': True})
        time.sleep(5.0)
        shot('closed.png')
        st = call('Runtime.evaluate', {'expression':
            'JSON.stringify({on:window.__egg.seedOrbOn(),note:(document.getElementById("seedNote")||{}).textContent})',
            'returnByValue': True})
        print('状态:', (st.get('result', {}).get('result', {}) or {}).get('value'))
    else:
        print('没出闭合解，第二张跳过')

    ws.close()
    proc.terminate()
    httpd.shutdown()
    return 0


if __name__ == '__main__':
    sys.exit(main())
