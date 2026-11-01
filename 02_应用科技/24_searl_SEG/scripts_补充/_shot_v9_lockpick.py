# -*- coding: utf-8 -*-
"""_shot_v9_lockpick.py —— 三件事的视觉证据

产出 OUT/
  lp_def.png    默认档（自由内落 L 守恒 开、等密关、λ=1 锁定）
  lp_k3.png     锁相 k=3 —— 黄线应当真绕 3 圈
  lp_k1.png     锁相 k=1 对照（同一视角，只差 Ω₀）
  lp_panel.png  参数面板：旋转档那一组（按钮写「开」、ρs 行可见）+ 锁相组
"""
import base64, http.server, json, os, socket, socketserver, subprocess, threading, time, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_lp')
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
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shotlp_%d' % cdp)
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
    ws = websocket.create_connection(ws_url, timeout=400)
    mid = [0]

    def call(method, params=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
        while True:
            m = json.loads(ws.recv())
            if m.get('id') == mid[0]:
                return m

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'timeout': 300000})
        return r.get('result', {}).get('result', {}).get('value')

    for _ in range(200):
        if ev('!!window.__egg'):
            break
        time.sleep(0.25)
    time.sleep(2.0)

    # 固定 λ=1、关呼吸、关自转：三张图的唯一差别才只是「锁相 k」
    ev("(function(){var E=window.__egg;E.R.breathing=false;E.R.autoRot=false;"
       "E.R.manual=true;E.R.manualLam=1;"
       "var s=document.getElementById('sLMN');s.value='1';"
       "s.dispatchEvent(new Event('input',{bubbles:true}));return 1;})()")
    time.sleep(7.0)

    def shot(tag):
        s = call('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
        p = os.path.join(OUT, tag + '.png')
        open(p, 'wb').write(base64.b64decode(s['result']['data']))
        print('  %-12s -> %s (%d B)' % (tag, p, os.path.getsize(p)))
        return p

    def wait_om_stable(limit=100):
        t0 = time.time(); last = None; st = 0
        while time.time() - t0 < limit:
            time.sleep(2.0)
            cur = ev('+window.__egg.P.OM0.toFixed(4)')
            if cur == last:
                st += 1
                if st >= 3:
                    return cur
            else:
                st = 0; last = cur
        return last

    print('默认档：')
    print('    angm=%r  LMOD=%r  Ω₀=%r'
          % (ev('window.__egg.angmOn()'), ev('window.__egg.P.LMOD'),
             ev('+window.__egg.P.OM0.toFixed(4)')))
    shot('lp_def')

    for k in (3, 1):
        print('锁相 k=%d：' % k)
        ev("window.__egg.setLockK(%d);true" % k)
        om = wait_om_stable()
        o = ev("(function(){var o=window.__egg.ORB();"
               "return o?{turns:+o.turns.toFixed(4),k:o.kRing,N:o.N,"
               "T:+o.T.toFixed(3),n:o.pts.length/3}:null;})()")
        print('    Ω₀=%r  轨道=%r' % (om, o))
        shot('lp_k%d' % k)

    # 面板：旋转档 + 锁相那两组
    ev("document.getElementById('tog').click();true")
    time.sleep(1.2)
    ev("(function(){var e=document.getElementById('btnAngM');"
       "if(e)e.scrollIntoView({block:'center'});return true;})()")
    time.sleep(1.0)
    shot('lp_panel')

    ws.close()
    proc.terminate()
    httpd.shutdown()
    print('输出目录：', OUT)


if __name__ == '__main__':
    main()
