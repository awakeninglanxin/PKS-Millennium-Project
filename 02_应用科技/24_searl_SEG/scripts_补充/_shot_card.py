# -*- coding: utf-8 -*-
"""_shot_card.py —— 把左栏滚到 m 芒区块，收起挡路的 SEG 窗，截卡片 + 读文案"""
import base64, functools, http.server, json, os, socket, socketserver, subprocess, threading, time
import urllib.parse, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_card')
os.makedirs(OUT, exist_ok=True)

def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

def main():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h); httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start(); time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_sc%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(PAGE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1500,1000',
                             '--force-device-scale-factor=1', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for tab in json.load(r):
                    if tab.get('type') == 'page': ws_url = tab['webSocketDebuggerUrl']
            if ws_url: break
        except Exception: pass
        time.sleep(0.2)
    import websocket
    ws = websocket.create_connection(ws_url, timeout=600); mid = [0]
    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]: return msg
    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': (res['exceptionDetails'].get('exception') or {}).get('description')}
        return res.get('result', {}).get('value')

    for _ in range(400):
        if ev("!!(window.__egg && window.__egg.R)"): break
        time.sleep(0.15)
    for _ in range(400):
        w = ev("(function(){var w=document.getElementById('warm');return w?w.style.display:'';})()")
        if w in ('none', ''): break
        time.sleep(0.3)
    time.sleep(1.0)

    # 收起 SEG 窗（它压在左栏下半区），再滚到 m 芒
    ev("""(function(){
      var s=document.getElementById('sres');
      if(s && !s.classList.contains('off')){ var t=s.querySelector('.hd, .wt, .ttl, .t'); if(t)t.click(); }
      var c=document.getElementById('ckMnFull'); if(c){c.checked=true;
        c.dispatchEvent(new Event('change',{bubbles:true}));}
    })()""")
    time.sleep(1.8)
    ev("""(function(){
      var l=document.getElementById('sMN');
      if(!l) return 'no-slider';
      var box=l.getBoundingClientRect();
      var sc=document.getElementById('panel')||document.scrollingElement;
      sc.scrollTop += (box.top - 160);
      return [Math.round(box.top), sc.scrollTop];
    })()""")
    time.sleep(0.8)

    txt = ev("""(function(){
      function t(id){var e=document.getElementById(id);return e?e.textContent.replace(/\\s+/g,' ').trim():null;}
      var ck=document.getElementById('ckFullWrap'), card=document.getElementById('mnCard');
      function ov(e){return e? (e.scrollWidth - e.clientWidth) : null;}
      var r=null;
      if(ck){var b=ck.getBoundingClientRect(); r=[Math.round(b.x),Math.round(b.y),Math.round(b.width),Math.round(b.height)];}
      return {ckText:t('ckFullWrap'), ckOverflow:ov(ck), ckBox:r,
              cardText:t('mnCard'), cardOverflow:ov(card),
              hFull:t('hFull'), el:__egg.R.el, np:__egg.R.np};
    })()""")
    print(json.dumps(txt, ensure_ascii=False, indent=1))

    box = txt.get('ckBox') if isinstance(txt, dict) else None
    clip = [max(0, box[0]-10), max(0, box[1]-250), 340, 460] if box else [0, 0, 340, 950]
    r = call('Page.captureScreenshot', {'format': 'png',
                                        'clip': {'x': clip[0], 'y': clip[1],
                                                 'width': clip[2], 'height': clip[3], 'scale': 2}})
    open(os.path.join(OUT, 'card.png'), 'wb').write(base64.b64decode(r['result']['data']))
    r = call('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': True,
                                        'clip': {'x': 0, 'y': 0, 'width': 1500, 'height': 1000, 'scale': 1}})
    open(os.path.join(OUT, 'page.png'), 'wb').write(base64.b64decode(r['result']['data']))
    print('out:', OUT)
    proc.terminate()

if __name__ == '__main__':
    main()
