# -*- coding: utf-8 -*-
"""_shot_v9_m1.py —— 蛋外鞘 m=1 偶极偏心：五档定格 + 面板

老师要「可看」：加 m=1 之后三瓣图案被拖着一个偏心量绕轴转。
这里把 ω₁ 定在 0（静态偶极），只改 θ₀，四档就是"绕轴转"的四个定格。

产出 OUT/
  m1_off.png      M₁=0（对照：只靠三瓣自身的不对称）
  m1_p000.png     M₁=6  θ₀=0°    偏心方位 ≡ 90°（世界平面）
  m1_p090.png     M₁=6  θ₀=90°   偏心方位 ≡ 0°
  m1_p180.png     M₁=6  θ₀=180°  偏心方位 ≡ −90°
  m1_p270.png     M₁=6  θ₀=270°  偏心方位 ≡ 180°
  m1_panel.png    参数面板（三只滑杆 + 提示）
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
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_m1')
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
os.makedirs(OUT, exist_ok=True)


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
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shotm1_%d' % cdp)
    page = '黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0'
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1400,900',
                             '--hide-scrollbars',
                             'http://127.0.0.1:%d/%s' % (port, page)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(140):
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
    ws = websocket.create_connection(ws_url, timeout=300)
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

    for _ in range(200):
        if ev('!!window.__egg'):
            break
        time.sleep(0.25)
    time.sleep(2.5)

    # 固定 λ=1、关呼吸、关自转（免得两次截图视角不同）
    ev("(function(){var E=window.__egg;E.R.breathing=false;E.R.autoRot=false;"
       "E.R.manual=true;E.R.manualLam=1;"
       "var s=document.getElementById('sLMN');s.value='1';"
       "s.dispatchEvent(new Event('input',{bubbles:true}));return 1;})()")
    time.sleep(6.0)

    def shot(tag):
        s = call('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
        p = os.path.join(OUT, tag + '.png')
        open(p, 'wb').write(base64.b64decode(s['result']['data']))
        print('  %-12s -> %s (%d B)' % (tag, p, os.path.getsize(p)))
        return p

    print('m=1 偶极偏心截图（λ=1 固定、呼吸关、自转关、等轴测）：')
    ev("window.__egg.setM1(0,0,0)")
    time.sleep(5.0)
    print('    M1=0  HUD: %r' % (ev("document.getElementById('hM1').innerText"),))
    shot('m1_off')

    for ph in (0, 90, 180, 270):
        ev("window.__egg.setM1(6,0,%d)" % ph)
        time.sleep(5.5)
        hud = ev("document.getElementById('hM1').innerText")
        r = ev("document.getElementById('hM1R').innerText")
        p = ev("document.getElementById('hM1P').innerText")
        print('    θ₀=%3d°  %r  %r  %r' % (ph, hud, r, p))
        shot('m1_p%03d' % ph)

    # 面板：把 M₁ 调到 2 让读数好看，展开面板滚到 m=1 那一组
    ev("window.__egg.setM1(3,0.3,45)")
    time.sleep(5.0)
    ev("document.getElementById('tog').click();true")
    time.sleep(1.2)
    ev("(function(){var e=document.getElementById('sM1');"
       "if(e)e.scrollIntoView({block:'center'});return true;})()")
    time.sleep(0.8)
    shot('m1_panel')

    ws.close()
    proc.terminate()
    httpd.shutdown()
    print('输出目录：', OUT)


if __name__ == '__main__':
    main()
