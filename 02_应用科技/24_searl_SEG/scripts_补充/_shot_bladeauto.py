# -*- coding: utf-8 -*-
"""_shot_dualphase.py —— 放大截「双线相位差」面板那一行 + 展开后的整页

用法：py -3.12 _shot_dualphase.py [--file 名字] [--out 目录]
"""
import argparse
import base64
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
import urllib.parse
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', default='黄金极限蛋外鞘_呼吸渐变动画.html')
    ap.add_argument('--pre', default='')
    ap.add_argument('--out', default=os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shotbl'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_sd%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(a.file))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1600,1000', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(160):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for t in json.load(r):
                    if t.get('type') == 'page':
                        ws_url = t['webSocketDebuggerUrl']
                if ws_url:
                    break
        except Exception:
            pass
        time.sleep(0.2)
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
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True})
        return r.get('result', {}).get('result', {}).get('value')

    for _ in range(200):
        if ev("!!(window.__egg&&window.__egg.R)"):
            break
        time.sleep(0.1)
    ev("(function(){try{window.__egg.setPanelOpen(true);}catch(e){}})()")
    if a.pre:
        print('pre:', ev(locals()['a'].pre))
    time.sleep(6.0)

    # 先把这一行滚进视口居中，再按「视口坐标」截图 + PIL 裁切
    box = ev("""(function(){
      var s=document.getElementById('sBL'); if(!s)return null;
      var row=s.closest('.row')||s.parentElement;
      row.scrollIntoView({block:'center',inline:'nearest'});
      return {ok:1};})()""")
    time.sleep(1.2)
    box = ev("""(function(){
      var s=document.getElementById('sBL'); if(!s)return null;
      var row=s.closest('.row')||s.parentElement;
      var g=row.parentElement, gg=g.parentElement;
      var a=g.getBoundingClientRect(), b=row.getBoundingClientRect();
      return {x:Math.max(0,Math.round(Math.min(a.left,b.left))-8),
              y:Math.max(0,Math.round(Math.min(a.top,b.top))-8),
              w:Math.round(Math.max(a.right,b.right)-Math.min(a.left,b.left))+16,
              h:Math.round(Math.max(a.bottom,b.bottom)-Math.min(a.top,b.top))+16,
              vw:innerWidth, vh:innerHeight,
              phi:(document.getElementById('vBL2')||{}).textContent,
              btn:(document.getElementById('vBLA')||{}).textContent,
              dpr:devicePixelRatio};})()""")
    print('面板行：', box)
    if not box:
        print('找不到 sBL')
        proc.terminate(); httpd.shutdown(); return 1
    sh = call('Page.captureScreenshot', {'format': 'png'})
    raw = os.path.join(a.out, '_vp.png')
    open(raw, 'wb').write(base64.b64decode(sh['result']['data']))
    fn = os.path.join(a.out, 'bl_row.png')
    try:
        from PIL import Image
        im = Image.open(raw)
        k = im.width / float(box['vw'])
        bx = (box['x'], box['y'],
              min(im.width, int((box['x'] + box['w']) * k)),
              min(im.height, int((box['y'] + box['h']) * k)))
        im.crop(bx).resize(((bx[2] - bx[0]) * 2, (bx[3] - bx[1]) * 2), Image.LANCZOS).save(fn)
    except Exception as e:
        print('裁剪失败，直接留视口图：', e)
        fn = raw
    print('  ->', fn, os.path.getsize(fn), 'B')

    full = os.path.join(a.out, 'bl_full.png')
    sh2 = call('Page.captureScreenshot', {'format': 'png'})
    open(full, 'wb').write(base64.b64decode(sh2['result']['data']))
    print('  ->', full, os.path.getsize(full), 'B')

    proc.terminate(); httpd.shutdown()
    return 0


if __name__ == '__main__':
    sys.exit(main())
