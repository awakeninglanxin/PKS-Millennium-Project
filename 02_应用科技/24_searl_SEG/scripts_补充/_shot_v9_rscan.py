# -*- coding: utf-8 -*-
"""_shot_v9_rscan.py —— R 扫描的视觉取证：R 各档截「中心 1:1 正方形」

探针只能证明「帧不同」，证明不了「形态对」。这里按 R=0.02 / 0.5 / 1.5 / 3 / 5
逐档截中心正方形，再拼成一张 2×3 网格，用眼睛核一遍形态是不是单调演化。

判据（人工）：
  R 小 ⟹ 画面被涡旋芯（RJ 绝对长度）吞掉，接近一个亮球
  R 大 ⟹ 外鞘张开、丝团铺满、闭合环显现
  任何一档出现「残缺半张」「空白」「折线」⟹ 积分没追平，FPS 等待时间不够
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
import sys

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_rscan')
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
os.makedirs(OUT, exist_ok=True)
RS = [0, 0.5, 1.5, 3.0, 5.0, 8.0]


def fp():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = fp(), fp()
    h = http.server.SimpleHTTPRequestHandler
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port),
                                            lambda *a, **k: h(*a, directory=ROOT, **k))
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)

    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_rscan_prof')
    url = 'http://127.0.0.1:%d/%s' % (port, '黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0')
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1200,900', url],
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
        print('FAIL 无 CDP'); proc.terminate(); httpd.shutdown(); return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=90)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(ws.recv())
            if r.get('id') == mid[0]:
                return r

    def ev(expr):
        r = call('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
        if 'exceptionDetails' in r.get('result', {}):
            print('JS 异常:', json.dumps(r['result']['exceptionDetails'], ensure_ascii=False)[:300])
        return r.get('result', {}).get('result', {}).get('value')

    call('Runtime.enable'); call('Page.enable')
    for _ in range(120):
        if ev('!!window.__egg'):
            break
        time.sleep(0.25)
    time.sleep(2.0)

    # 冻结：不冻结的话每张截到的呼吸相位不同，比不出 R 的作用
    OFF = '--off' in sys.argv
    if OFF:
        ev("window.__egg.setSimLock(false); 1")
    ev("(function(){var R=window.__egg.R;R.playing=false;R.breathing=false;R.autoRot=false;"
       "R.manual=true;R.manualLam=1;return R.manualLam;})()")
    time.sleep(2.5)

    # 画布几何（CSS px）—— 中心 1:1 正方形
    g = ev("(function(){var r=document.getElementById('cv').getBoundingClientRect();"
           "var S=Math.min(r.width,r.height);"
           "return {l:r.left,t:r.top,w:r.width,h:r.height,S:S,"
           "x:r.left+(r.width-S)/2,y:r.top+(r.height-S)/2};})()")
    print('画布', json.dumps(g))
    S = g['S']

    def shot(name, clip):
        r = call('Page.captureScreenshot',
                 {'format': 'png', 'clip': dict(x=clip[0], y=clip[1],
                                                width=clip[2], height=clip[3], scale=1)})
        b64 = r.get('result', {}).get('data')
        if not b64:
            print('FAIL', name); return
        with open(os.path.join(OUT, name), 'wb') as f:
            f.write(base64.b64decode(b64))

    rows = []
    for v in RS:
        info = ev("(function(){var s=document.getElementById('sR');s.value=%f;"
                  "s.dispatchEvent(new Event('input'));var E=window.__egg;"
                  "return {R:E.R.R,s:E.simS(),RJ:E.P.RJ,RC:E.P.RC,J:E.P.J,OM:E.P.OM0};})()" % v)
        time.sleep(3.2)                      # 等轨迹重积分追平（headless 慢）
        name = ('o%05.2f.png' if OFF else 'r%05.2f.png') % v
        shot(name, [g['x'], g['y'], S, S])
        rows.append((v, info))
        print('  R=%-5s → 实际 %-6s s=%-6.4f RJ=%-7.4f J=%-7.3f OM=%-7.4f  %s'
              % (v, info['R'], info['s'], info['RJ'], info['J'], info['OM'], name))

    ws.close(); proc.terminate(); httpd.shutdown()

    # 拼 2×3 网格，每格左上角标 R
    from PIL import Image, ImageDraw
    cell = 460
    pad = 6
    lab = 22
    W = 3 * (cell + pad) + pad
    H = 2 * (cell + lab + pad) + pad
    canvas = Image.new('RGB', (W, H), (18, 18, 22))
    dr = ImageDraw.Draw(canvas)
    for i, (v, info) in enumerate(rows):
        cx = pad + (i % 3) * (cell + pad)
        cy = pad + (i // 3) * (cell + lab + pad)
        p = os.path.join(OUT, ('o%05.2f.png' if OFF else 'r%05.2f.png') % v)
        im = Image.open(p).convert('RGB').resize((cell, cell), Image.LANCZOS)
        canvas.paste(im, (cx, cy + lab))
        dr.text((cx + 4, cy + 4),
                'R=%.2f (s=%.4f)  RJ=%.3f' % (v, info['s'], info['RJ']),
                fill=(235, 235, 235))
        dr.rectangle([cx - 1, cy + lab - 1, cx + cell, cy + lab + cell],
                     outline=(90, 90, 100))
    out = os.path.join(OUT, 'grid_off.png' if OFF else 'grid.png')
    canvas.save(out)
    print('拼图', out, os.path.getsize(out), 'B')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
