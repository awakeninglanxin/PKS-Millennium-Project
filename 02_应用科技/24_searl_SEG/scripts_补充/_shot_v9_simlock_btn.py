# -*- coding: utf-8 -*-
"""_shot_v9_simlock.py —— 截「外鞘尺度」标题行 + 新按钮

老师要的是「标题右侧一个按钮」，验收看的就是排版对不对：
按钮有没有被 ::after 那条横线挤到中间、有没有把标题挤换行、开/关两态的对照。

产出 OUT/
  simlock_on.png    默认（开）
  simlock_off.png   点一下（关）
  simlock_wide.png  面板整宽（看横线走向）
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
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_simlock')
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

    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_simlock_prof')
    url = 'http://127.0.0.1:%d/%s' % (port, '黄金极限蛋外鞘_呼吸渐变动画.html')
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1500,1000', url],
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
        print('FAIL: 无 CDP'); proc.terminate(); httpd.shutdown(); return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=60)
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
        return r.get('result', {}).get('result', {}).get('value')

    call('Runtime.enable'); call('Page.enable')
    for _ in range(120):
        if ev('!!window.__egg && !!document.getElementById("btnSimLock")'):
            break
        time.sleep(0.25)
    time.sleep(2.0)

    # 面板默认是收起的（#tog 是「⚙ 参数面板」开关）—— 先展开，否则所有 rect 都是 0
    ev("(function(){var p=document.getElementById('panel'),t=document.getElementById('tog');"
       "if(p&&getComputedStyle(p).display==='none'&&t)t.click();})()")
    time.sleep(0.8)

    # 把按钮滚到面板可视区中间，并报告排版几何
    geo = ev(r"""(function(){
      var b=document.getElementById('btnSimLock');
      b.scrollIntoView({block:'center'});
      var gt=b.parentNode, pb=document.getElementById('panelBody');
      var rb=b.getBoundingClientRect(), rg=gt.getBoundingClientRect(), rp=pb.getBoundingClientRect();
      return {btn:[rb.left,rb.top,rb.width,rb.height],
              gt:[rg.left,rg.top,rg.width,rg.height],
              panel:[rp.left,rp.top,rp.width,rp.height],
              gtH:rg.height, btnRight:rb.right, panelRight:rp.right,
              txt:b.textContent, cls:b.className};
    })()""")
    print('几何:', json.dumps(geo, ensure_ascii=False))
    time.sleep(0.6)

    def shot(name, clip, scale=2):
        r = call('Page.captureScreenshot',
                 {'format': 'png', 'clip': dict(x=clip[0], y=clip[1], width=clip[2],
                                                height=clip[3], scale=scale)})
        b64 = r.get('result', {}).get('data')
        if not b64:
            print('FAIL 截图', name, json.dumps(r)[:300])
            return
        p = os.path.join(OUT, name)
        with open(p, 'wb') as f:
            f.write(base64.b64decode(b64))
        print('  写出', p, os.path.getsize(p), 'B')

    g = geo['gt']
    shot('simlock_on.png', [g[0] - 8, g[1] - 34, min(g[2] + 16, 700), 150])
    # 关掉再截一张，对照「关」态
    ev("document.getElementById('btnSimLock').click()")
    time.sleep(0.8)
    shot('simlock_off.png', [g[0] - 8, g[1] - 34, min(g[2] + 16, 700), 150])
    ev("document.getElementById('btnSimLock').click()")
    time.sleep(0.5)
    # 面板整块
    p = geo['panel']
    shot('simlock_wide.png', [p[0], p[1], p[2], p[3]], scale=1.5)

    # 关 + R=8：#hSim 那句结论必须改口（原来会说「形态应与 R=4 相同」，是口径错）
    ev("(function(){var s=document.getElementById('sR');s.value=8;"
       "s.dispatchEvent(new Event('input'));})()")
    time.sleep(0.6)
    ev("document.getElementById('btnSimLock').click()")
    time.sleep(0.9)
    hp = ev(r"""(function(){
      var h=document.getElementById('hSim');
      h.scrollIntoView({block:'center'});
      var r=h.getBoundingClientRect();
      return [r.left,r.top,r.width,r.height,h.textContent.slice(0,120)];
    })()""")
    print('hSim 关态:', json.dumps(hp, ensure_ascii=False))
    if hp and hp[2] > 10:
        time.sleep(0.5)
        shot('simhint_off_R8.png', [hp[0] - 6, hp[1] - 10, min(hp[2] + 12, 700), hp[3] + 20])
    ev("(function(){document.getElementById('btnSimLock').click();"
       "var s=document.getElementById('sR');s.value=4;s.dispatchEvent(new Event('input'));})()")

    ws.close(); proc.terminate(); httpd.shutdown()
    print('OUT =', OUT)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
