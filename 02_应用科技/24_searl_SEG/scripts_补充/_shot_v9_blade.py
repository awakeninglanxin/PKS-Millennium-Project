# -*- coding: utf-8 -*-
"""截图：刀瓣场（面瓣化）n = 2/3/4/5/6/8，两种扭转。

不改文件，只调滑条 + 等轴测，冻结后等轨迹追平再截。
"""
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
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_blade')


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
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_blade_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1200,860', url],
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
    if not ws_url:
        proc.terminate(); httpd.shutdown(); print('FAIL CDP'); return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=240)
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
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__exc': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:400]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(160):
        if ev('!!window.__egg && !!document.getElementById("sBL")'):
            break
        time.sleep(0.25)
    else:
        print('FAIL 页面没就绪（#sBL 不存在）'); return 1

    # 冻结 + 等轴测 + 关 ε（只看面瓣化的效果）
    print(ev("""(function(){var R=window.__egg.R;R.playing=false;R.breathing=false;
       R.autoRot=false;R.manual=true;R.manualLam=1;
       document.getElementById('iso').click();return 'ready';})()"""))
    ev("window.__egg.setBlade(true);1")

    geo = ev("(function(){var c=document.querySelector('canvas');var r=c.getBoundingClientRect();"
             "return [r.left,r.top,r.width,r.height];})()")
    side = min(geo[2], geo[3])
    cx = geo[0] + (geo[2] - side) / 2
    cy = geo[1] + (geo[3] - side) / 2

    def shot(name):
        r = call('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False,
                                           'clip': {'x': cx, 'y': cy, 'width': side,
                                                    'height': side, 'scale': 1}})
        d = r.get('result', {}).get('data')
        if not d:
            print('  截图失败'); return None
        p = os.path.join(OUT, name)
        open(p, 'wb').write(base64.b64decode(d))
        return p

    files = []
    for kz, tag in ((0.0, 'k0'), (1.2, 'k12')):
        for n in (2, 3, 4, 6, 8, 12):
            ev("window.__egg.setBladeN(%d);window.__egg.setBladeB(0.30);"
               "var s=document.getElementById('sKT');s.value=%f;s.dispatchEvent(new Event('input'));"
               "window.__egg.setBladeB(0.30);1" % (n, kz))
            # 等轨迹用新场重撒重积分
            ev("window.__egg.R.np=window.__egg.R.np;1")
            time.sleep(2.2)
            ev("window.__egg.setBladeB(0.30);1")
            time.sleep(2.2)
            p = shot('b_%s_n%02d.png' % (tag, n))
            print('  n=%-2d kz=%.1f → %s' % (n, kz, p))
            if p:
                files.append((tag, n, p))

    ws.close(); proc.terminate(); httpd.shutdown()

    # 拼 2×6
    try:
        from PIL import Image, ImageDraw
        for tag in ('k0', 'k12'):
            row = [p for t, n, p in files if t == tag]
            if not row:
                continue
            ims = [Image.open(p).convert('RGB').resize((300, 300)) for p in row]
            g = Image.new('RGB', (300 * len(ims), 300), (255, 255, 255))
            d = ImageDraw.Draw(g)
            for i, im in enumerate(ims):
                g.paste(im, (300 * i, 0))
                d.text((300 * i + 8, 6), 'n=%d' % (2, 3, 4, 5, 6, 8)[i], fill=(20, 20, 20))
            out = os.path.join(OUT, 'grid_%s.png' % tag)
            g.save(out)
            print('拼图 →', out)
    except Exception as e:
        print('拼图失败', e)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
