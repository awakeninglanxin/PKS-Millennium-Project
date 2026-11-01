# -*- coding: utf-8 -*-
"""_shot_v9_angmom.py —— 蛋外鞘动画「差动档 / 自由内落档」对照截图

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
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shotangm')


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

    # 打开参数面板（我们的按钮在「锁相档」组里），裁一块看清楚
    call('Runtime.evaluate', {'expression':
        'try{window.__egg.setPanelOpen(true);}catch(e){};1', 'returnByValue': True})
    time.sleep(0.8)
    rc = call('Runtime.evaluate', {'expression':
        'JSON.stringify((function(){var b=document.getElementById("btnAngM");'
        'if(!b)return null;b.scrollIntoView({block:"center"});'
        'var r=b.getBoundingClientRect();'
        'var p=document.getElementById("rowRhoS");'
        'return {x:r.left-16,y:r.top-70,w:380,h:210,btn:b.textContent,'
        'rowVis:p?getComputedStyle(p).display:"?",note:(document.getElementById("angmNote")||{}).textContent};})())',
        'returnByValue': True})
    rv = rc.get('result', {}).get('result', {}).get('value')
    print('按钮状态:', (rv or '')[:400])
    try:
        box = json.loads(rv)
    except Exception:
        box = None
    if box:
        r = call('Page.captureScreenshot', {'format': 'png', 'clip': {
            'x': max(0, box['x']), 'y': max(0, box['y']),
            'width': box['w'], 'height': box['h'], 'scale': 2}}, timeout=120)
        data = r.get('result', {}).get('data')
        if data:
            import base64 as _b64
            pp = os.path.join(OUT, 'panel_off.png')
            open(pp, 'wb').write(_b64.b64decode(data))
            print(pp, os.path.getsize(pp))

    time.sleep(1.2)
    shot('diff.png')

    # 关掉自转与呼吸，避免两次截图相位不同导致误判
    call('Runtime.evaluate', {'expression':
        'try{R.autoRot=false;R.breathing=false;}catch(e){};1', 'returnByValue': True})
    call('Runtime.evaluate', {'expression': 'window.__egg.setAngM(true);1', 'returnByValue': True})
    time.sleep(4.0)          # 等重积分 + 帧循环
    shot('angm.png')

    rc = call('Runtime.evaluate', {'expression':
        'JSON.stringify((function(){var b=document.getElementById("btnAngM");'
        'b.scrollIntoView({block:"center"});'
        'var r=b.getBoundingClientRect();var p=document.getElementById("rowRhoS");'
        'return {x:r.left-16,y:r.top-70,w:380,h:230,btn:b.textContent,'
        'rowVis:p?getComputedStyle(p).display:"?",'
        'note:(document.getElementById("angmNote")||{}).textContent};})())',
        'returnByValue': True})
    rv = rc.get('result', {}).get('result', {}).get('value')
    print('开档后:', (rv or '')[:600])
    try:
        box2 = json.loads(rv)
    except Exception:
        box2 = None
    if box2:
        r = call('Page.captureScreenshot', {'format': 'png', 'clip': {
            'x': max(0, box2['x']), 'y': max(0, box2['y']),
            'width': box2['w'], 'height': box2['h'], 'scale': 2}}, timeout=120)
        data = r.get('result', {}).get('data')
        if data:
            import base64 as _b64
            pp = os.path.join(OUT, 'panel_on.png')
            open(pp, 'wb').write(_b64.b64decode(data))
            print(pp, os.path.getsize(pp))

    # 纯 1/ρ²（ρs=0）最陡的一档：确认画面不会糊成一片
    call('Runtime.evaluate', {'expression':
        'try{window.__egg.R.rhoS=0;window.__egg.P.RHOS=0;markDirty();}catch(e){try{window.__egg.R.rhoS=0;window.__egg.P.RHOS=0;}catch(e2){}};1',
        'returnByValue': True})
    time.sleep(4.0)
    shot('angm_rho0.png')

    call('Runtime.evaluate', {'expression':
        'JSON.stringify({angm:window.__egg.angmOn(),rhoS:window.__egg.R.rhoS})',
        'returnByValue': True})
    ws.close()
    proc.terminate()
    httpd.shutdown()
    return 0


if __name__ == '__main__':
    sys.exit(main())
