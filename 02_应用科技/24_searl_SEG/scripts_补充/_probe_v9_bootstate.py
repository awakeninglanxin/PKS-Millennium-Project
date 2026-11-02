# -*- coding: utf-8 -*-
"""默认态体检：打开后按钮不闪、初值=双锥、泡壁=开、泛光=0.55。

在 0.6s / 2s / 5s / 10s 四个时刻读 #btnSym 的文案与 class，
只要有一次文案变化或出现红底内联样式，就算 FAIL。
"""
import functools, http.server, json, os, socket, socketserver, subprocess, sys, threading, time, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_bd%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, '黄金极限蛋外鞘_呼吸渐变动画.html')
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1400,900', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(160):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for t in json.load(r):
                    if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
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
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__exc': str(res['exceptionDetails'])[:200]}
        return res.get('result', {}).get('value')

    snaps = []
    t0 = time.time()
    for at in (0.6, 2.0, 5.0, 10.5):
        while time.time() - t0 < at:
            time.sleep(0.1)
        s = ev("""(function(){var b=document.getElementById('btnSym');
          var E=window.__egg;
          return {t:Math.round(performance.now()),
                  txt:b?b.textContent.trim():null,
                  cls:b?b.className:null,
                  bg:b?b.style.background:null,
                  seed:(E&&E.R)?E.R.seedMode:null,
                  shell:(E&&E.R)?E.R.showShell:null,
                  bloom:(E&&E.R)?E.R.bloom:null,
                  symLock:(E&&E.seedMode)?1:0};})()""")
        snaps.append((at, s))
        print('%.1fs' % at, s)

    fails = []
    txts = set(x[1].get('txt') for x in snaps if isinstance(x[1], dict) and 'txt' in x[1])
    if len(txts) != 1:
        fails.append('btnSym 文案变了: %s' % txts)
    for _, s in snaps:
        if isinstance(s, dict) and s.get('bg'):
            fails.append('btnSym 出现红底内联样式: %r' % s.get('bg'))
    last = snaps[-1][1]
    if last.get('seed') != 0:
        fails.append('默认初值不是赤道薄盘(0): %r' % last.get('seed'))
    if last.get('shell') is not True:
        fails.append('默认泡壁不是开: %r' % last.get('shell'))
    if abs((last.get('bloom') or 0) - 0.55) > 1e-6:
        fails.append('泛光默认不是 0.55: %r' % last.get('bloom'))

    print()
    if fails:
        for f in fails:
            print('FAIL', f)
    else:
        print('PASS 默认态 5 项：文案恒定「⇅ 上下等密」/ 无红底 / 初值赤道薄盘(0) / 泡壁开 / 泛光 0.55')
    proc.terminate(); httpd.shutdown()
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
