# -*- coding: utf-8 -*-
"""_shot_rcrj.py —— v9.26 量程改造的目视核对

出两张：
  rc_rj_rows.png  面板里 r_c / r_J 两行（含新 hint）放大 2×
  full_rc6_rj0.png  RC=6 + r_J=0 的整页（证明画面正常、不出 NaN）
"""
import base64
import functools
import http.server
import json
import os
import socket
import socketserver
import subprocess
import threading
import time
import urllib.parse
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_rcrj')
os.makedirs(OUT, exist_ok=True)


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_rr%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, urllib.parse.quote('黄金极限蛋外鞘_呼吸渐变动画.html'))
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
    time.sleep(4.0)
    ev("(function(){var R=__egg.R;R.playing=false;R.breathing=false;R.autoRot=false;"
       "var e=document.getElementById('sRC');e.scrollIntoView({block:'center'});return 1;})()")
    time.sleep(1.2)

    box = ev("""(function(){
      var a=document.getElementById('sRC').closest('.row'),
          b=document.getElementById('sRJ').closest('.row');
      var r1=a.getBoundingClientRect(), r2=b.getBoundingClientRect();
      return {x:Math.max(0,Math.round(r1.left)-6), y:Math.max(0,Math.round(r1.top)-6),
              w:Math.round(r1.width)+12,
              h:Math.round(r2.bottom-r1.top)+12, vw:innerWidth, vh:innerHeight};})()""")
    print('两行区域：', box)
    sh = call('Page.captureScreenshot', {'format': 'png'})
    raw = os.path.join(OUT, '_vp.png')
    open(raw, 'wb').write(base64.b64decode(sh['result']['data']))
    fn = os.path.join(OUT, 'rc_rj_rows.png')
    from PIL import Image
    im = Image.open(raw)
    k = im.width / float(box['vw'])
    bx = (int(box['x'] * k), int(box['y'] * k), min(im.width, int((box['x'] + box['w']) * k)),
          min(im.height, int((box['y'] + box['h']) * k)))
    im.crop(bx).resize(((bx[2] - bx[0]) * 2, (bx[3] - bx[1]) * 2), Image.LANCZOS).save(fn)
    print('  ->', fn, os.path.getsize(fn), 'B')

    # RC=6, rJ=0：看画面是否活着
    ev("""(function(){var R=__egg.R;
      function setS(id,v){var e=document.getElementById(id);e.value=v;
        e.dispatchEvent(new Event('input',{bubbles:true}));}
      setS('sRC',6); setS('sRJ',0); R.playing=true; return 1;})()""")
    time.sleep(6.0)
    info = ev("""(function(){var E=__egg;return {RC:E.P.RC,RJ:E.P.RJ,J:E.P.J,
      pts:E.pts?E.pts():null, over:E.R.over!==undefined?E.R.over:null};})()""")
    print('运行态：', info)
    sh2 = call('Page.captureScreenshot', {'format': 'png'})
    f2 = os.path.join(OUT, 'full_rc6_rj0.png')
    open(f2, 'wb').write(base64.b64decode(sh2['result']['data']))
    print('  ->', f2, os.path.getsize(f2), 'B')
    ws.close(); proc.terminate(); httpd.shutdown()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
