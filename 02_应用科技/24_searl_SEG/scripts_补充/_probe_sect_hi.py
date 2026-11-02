# -*- coding: utf-8 -*-
"""_probe_sect_hi.py —— 把「子午剖面」小画布放大到 760×1000 再重绘，按 λ 档各存一张

为什么这么干：原画布 152×200，肉眼根本分不清四个漏斗的口径。
drawProfile 用的是 pcv.width/height，所以先把 canvas 尺寸改大，主循环下一帧就按大尺寸重绘，
点云也就在大画布上累积 —— 比把 152×200 放大 5 倍清楚得多。

用法：py -3.12 _probe_sect_hi.py [--lams 0,0.5,1] [--wait 7] [--out 目录]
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
FILE = '黄金极限蛋外鞘_呼吸渐变动画.html'


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lams', default='0,0.5,1')
    ap.add_argument('--wait', type=float, default=7.0)
    ap.add_argument('--w', type=int, default=760)
    ap.add_argument('--h', type=int, default=1000)
    ap.add_argument('--query', default='symlock=0')
    ap.add_argument('--out', default=os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_secthi'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_sh%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?%s' % (port, urllib.parse.quote(FILE), a.query)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1680,1050', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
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
    ws = websocket.create_connection(ws_url, timeout=600)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    def ev(e, by=True):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': by,
                                      'awaitPromise': False})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': res['exceptionDetails'].get('text')}
        return res.get('result', {}).get('value')

    for _ in range(300):
        if ev("!!(window.__egg&&window.__egg.R)"):
            break
        time.sleep(0.1)

    # 停掉呼吸/播放，锁手动 λ
    print(ev("(function(){var R=__egg.R;R.playing=false;R.breathing=false;return {p:R.playing,b:R.breathing};})()"))
    # 放大画布（只改后备缓冲，不动 CSS 显示尺寸不影响判定）
    print(ev("(function(){var c=document.getElementById('prof');c.width=%d;c.height=%d;"
             "c.style.width='152px';c.style.height='200px';return [c.width,c.height];})()" % (a.w, a.h)))

    for lam in [float(x) for x in a.lams.split(',')]:
        ev("__egg.setLam(%f)" % lam)
        t0 = time.time()
        time.sleep(a.wait)
        info = ev("(function(){var g=__egg.mkGeo(__egg.R.manualLam,__egg.P.R);"
                  "return {lam:__egg.R.manualLam,ZHI:g.ZHI,ZLO:g.ZLO,rhoe0:g.rhoe0,"
                  "ratio:g.ZHI/Math.abs(g.ZLO),kE:g.kE,pts:__egg.state().pts,buf:__egg.R.np};})()")
        url_d = ev("(function(){var c=document.getElementById('prof');"
                   "return c.toDataURL('image/png');})()")
        if isinstance(url_d, str) and url_d.startswith('data:image/png;base64,'):
            raw = base64.b64decode(url_d.split(',', 1)[1])
            fn = os.path.join(a.out, 'sect_%03d.png' % int(round(lam * 100)))
            open(fn, 'wb').write(raw)
            print('λ=%.2f  %.1fs  %s  -> %s (%d B)' % (lam, time.time() - t0,
                                                       json.dumps(info, ensure_ascii=False), fn, len(raw)))
        else:
            print('λ=%.2f 取图失败：' % lam, str(url_d)[:200])

    proc.terminate(); httpd.shutdown()
    return 0


if __name__ == '__main__':
    sys.exit(main())
