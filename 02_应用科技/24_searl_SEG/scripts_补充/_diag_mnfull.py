# -*- coding: utf-8 -*-
"""_diag_mnfull.py —— 查「俯视看不到完整 m 芒一个周期」到底卡在哪

逐档 m=1..12 打印：解出的 τ / Ω₀ 与**写进 R 的实际值**（有没有被 clamp）、
窗口内瓣尖数 extAt 与 m 的差、以及用页面自己的 mkGeo+rk4 复算的
**窗口总方位角 Δφ/2π（真实绕圈数）**。
"""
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
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'

JS = r"""
(function(){
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var R=E.R,P=E.P,rows=[];
  R.playing=false; R.breathing=false; R.autoRot=false;
  function num(x){return (typeof x==='number'&&isFinite(x))?x:null;}
  for(var m=1;m<=12;m++){
    E.setMn(m);
    var q=E.mn();
    var om=null, spanW=R.span, omW=R.OM0;
    /* P.OM0 与 R.OM0 的比值 = simS()^1.5（相似律） */
    var sc15=(R.OM0>1e-12)?(P.OM0/R.OM0):null;
    var omP=(sc15!==null)?omW*sc15:null;
    /* 真实绕圈数 = C(标尺无关) × 真实 Ω₀(P 单位) / 2π */
    var turns=(q.C>0&&omP!==null)?(q.C*omP/(2*Math.PI)):null;
    rows.push({m:m,ok:q.on,T:num(q.T),spanSolve:num(q.span),spanWrite:spanW,
      omSolve:num(q.panelOm),omWrite:omW,extAt:q.extAt,Clamp:num(q.C),
      omP:num(omP),turns:num(turns),trunc:!!q.trunc,
      clampSpan:Math.abs(spanW-q.span)>1e-9,clampOm:Math.abs(omW-q.panelOm)>1e-9});
  }
  E.setMn(0);
  return {rows:rows,sSP:[document.getElementById('sSP').min,document.getElementById('sSP').max],
          sOM:[document.getElementById('sOM').min,document.getElementById('sOM').max]};
})()
"""


def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h); httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start(); time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_dm%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(PAGE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1400,900',
                             '--force-device-scale-factor=1', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for tab in json.load(r):
                    if tab.get('type') == 'page':
                        ws_url = tab['webSocketDebuggerUrl']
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
        if ev("!!(window.__egg && window.__egg.R && window.__egg.mn)"): break
        time.sleep(0.15)
    for _ in range(400):
        w = ev("(function(){var w=document.getElementById('warm');return w?w.style.display:'';})()")
        if w in ('none', ''): break
        time.sleep(0.3)
    time.sleep(1.0)

    r = ev(JS)
    if isinstance(r, dict) and r.get('fatal'):
        print('FATAL:', r['fatal']); proc.terminate(); return
    print('sSP 量程', r['sSP'], ' sOM 量程', r['sOM'])
    print('%-3s %-4s %8s %8s %8s %8s %5s %6s %8s %7s %6s' %
          ('m', 'ok', 'τ解', 'τ写', 'Ω₀解', 'Ω₀写', 'ext', 'C', 'turns', '夹τ', '夹Ω'))
    for q in r['rows']:
        def f(x, d=4):
            return ('%.*f' % (d, x)) if isinstance(x, (int, float)) else 'None'
        print('%-3d %-4s %8s %8s %8s %8s %5d %6.1f %8s %7s %6s' %
              (q['m'], q['ok'], f(q['spanSolve'], 2), f(q['spanWrite'], 2),
               f(q['omSolve'], 5), f(q['omWrite'], 5), q['extAt'],
               q['Clamp'] or 0, f(q['turns'], 4),
               'YES' if q['clampSpan'] else '-', 'YES' if q['clampOm'] else '-'))
    proc.terminate()


if __name__ == '__main__':
    main()
