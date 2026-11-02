# -*- coding: utf-8 -*-
"""_rec_boot.py —— 录「打开网页」前 N 秒的整页画面（CDP screencast），抽帧看形状

用途：老师反复反馈「打开时会先演示一遍 λ 0→1 的定格」，但采样探针量 cenY 全程不变。
      不再靠推断 —— 直接把开机画面逐帧录下来，用眼睛看。

用法：py -3.12 _rec_boot.py [--file 名字] [--secs 5] [--out 目录]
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
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', default='黄金极限蛋外鞘_呼吸渐变动画.html')
    ap.add_argument('--secs', type=float, default=5.0)
    ap.add_argument('--out', default=os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_recboot'))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    for f in os.listdir(args.out):
        os.remove(os.path.join(args.out, f))

    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_rb%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, urllib.request.quote(args.file))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1400,900', 'about:blank'],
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

    call('Page.enable')
    call('Page.startScreencast', {'format': 'jpeg', 'quality': 80, 'everyNthFrame': 1})
    t0 = time.time()
    call('Page.navigate', {'url': url})
    ws.settimeout(0.5)
    frames = []
    while time.time() - t0 < args.secs:
        try:
            msg = json.loads(ws.recv())
        except Exception:
            continue
        if msg.get('method') == 'Page.screencastFrame':
            p = msg['params']
            ts = round(time.time() - t0, 3)
            fn = os.path.join(args.out, 'f%03d_%s.jpg' % (len(frames), ('%.2f' % ts).replace('.', '_')))
            open(fn, 'wb').write(base64.b64decode(p['data']))
            frames.append((ts, fn))
            mid[0] += 1
            ws.send(json.dumps({'id': mid[0], 'method': 'Page.screencastFrameAck',
                                'params': {'sessionId': p['sessionId']}}))
    print('帧数 %d' % len(frames))
    for ts, fn in frames[:40]:
        print('  %6.2fs  %s (%d B)' % (ts, os.path.basename(fn), os.path.getsize(fn)))
    print('目录', args.out)
    proc.terminate(); httpd.shutdown()
    return 0


if __name__ == '__main__':
    sys.exit(main())
