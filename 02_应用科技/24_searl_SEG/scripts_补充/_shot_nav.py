# -*- coding: utf-8 -*-
"""_shot_links.py —— 关联站点 4 个落地页 + 蛋外鞘左栏 nav 截图（2026-11-02）"""
import base64
import functools
import http.server
import json
import os
import socketserver
import subprocess
import threading
import time
import urllib.parse
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_nav')
os.makedirs(OUT, exist_ok=True)

PAGES = [('main', '黄金极限蛋外鞘_呼吸渐变动画.html'),
         ('milnor', 'AAA_Milnor28主界面.html'),
         ('spacetime', '时空弯曲不同模型表达/index.html'),
         ('anu', 'AAA_Anu七级螺旋主界面.html'),
         ('aizawa', 'aizawa.html')]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    import socket
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    h = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', port), h)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = 'http://127.0.0.1:%d/' % port

    profile = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_links_prof')
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--window-size=1500,950', '--remote-debugging-port=0',
                             '--user-data-dir=' + profile,
                             base + urllib.parse.quote(PAGES[0][1])],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(80):
        fp = os.path.join(profile, 'DevToolsActivePort')
        if os.path.exists(fp):
            try:
                pt = int(open(fp).read().strip().split('\n')[0])
                for t in json.loads(urllib.request.urlopen(
                        'http://127.0.0.1:%d/json' % pt, timeout=2).read()):
                    if t.get('type') == 'page':
                        ws_url = t['webSocketDebuggerUrl']
                if ws_url:
                    break
            except Exception:
                pass
        time.sleep(0.3)
    if not ws_url:
        print('no CDP'); httpd.shutdown(); return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=180)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True,
                                      'awaitPromise': True})
        return r.get('result', {}).get('result', {}).get('value')

    def shot(name, scale=1):
        r = call('Page.captureScreenshot', {'format': 'png',
                                            'captureBeyondViewport': False,
                                            'clip': {'x': 0, 'y': 0, 'width': 1500,
                                                     'height': 950, 'scale': scale}})
        d = r.get('result', {}).get('data')
        if not d:
            print('  shot fail', name, str(r)[:120]); return
        p = os.path.join(OUT, name + '.png')
        open(p, 'wb').write(base64.b64decode(d))
        print('  out:', p, os.path.getsize(p), 'B')

    call('Runtime.enable')
    call('Page.enable')
    for _ in range(160):
        if ev('!!window.__egg'):
            break
        time.sleep(0.25)
    time.sleep(1.2)
    # 收起两个浮窗（默认展开会压住 #nav），再把关联站点展开，截左栏
    ev('(function(){var a=document.getElementById("sresH");if(a)a.click();'
       'var b=document.getElementById("wresH");if(b)b.click();})()')
    time.sleep(0.9)
    ev('(function(){var t=document.getElementById("navTg");'
       'var b=document.getElementById("navB");'
       'if(b&&b.offsetHeight<10&&t)t.click();})()')
    time.sleep(0.8)
    q = ev('''(function(){
      var n=document.getElementById('nav'), r=n.getBoundingClientRect();
      var out=[], a=n.querySelectorAll('a.nl');
      for(var i=0;i<a.length;i++){var x=a[i].getBoundingClientRect();
        out.push({t:a[i].textContent.trim(),h:a[i].getAttribute('href'),
          w:Math.round(x.width),hh:Math.round(x.height),
          clipped:x.bottom>r.bottom+1||x.right>r.right+1});}
      return {box:[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)],
              links:out, sw:document.body.scrollWidth, cw:document.documentElement.clientWidth};
    })()''')
    print('nav box:', (q or {}).get('box'), '| 横向溢出:', (q or {}).get('sw', 0) > (q or {}).get('cw', 1))
    for L in (q or {}).get('links', []):
        print('  %-28s %-42s %dx%d %s' % (L['t'][:26], L['h'], L['w'], L['hh'],
                                          'CLIPPED' if L['clipped'] else 'ok'))
    bx = (q or {}).get('box')
    shot('nav', 1)

    for name, rel in PAGES[1:]:
        ev('location.href=%s' % json.dumps(base + urllib.parse.quote(rel)))
        time.sleep(3.2)
        q = ev('({t:document.title,n:document.body?document.body.innerText.length:0,'
               'css:(function(){var d=document.styleSheets.length;'
               'var ok=0;for(var i=0;i<d;i++){try{if(document.styleSheets[i].cssRules)ok++;}catch(e){}}'
               'return [d,ok];})(),'
               'js:(typeof THREE!=="undefined")?"three":"-",'
               'cv:(function(){var c=document.querySelectorAll("canvas");return c.length;})()})')
        print('%-10s title=%s | 正文 %s 字 | sheets %s | THREE %s | canvas %s' %
              (name, (q or {}).get('t', '?')[:26], (q or {}).get('n'),
               (q or {}).get('css'), (q or {}).get('js'), (q or {}).get('cv')))
        shot(name)

    ws.close()
    proc.terminate()
    httpd.shutdown()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
