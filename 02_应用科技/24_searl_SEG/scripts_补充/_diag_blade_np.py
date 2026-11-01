# -*- coding: utf-8 -*-
"""诊断：加大 N 与 ε 之后，n=2..8 的谐波峰是否都对准 n。

用页面自己的 integrateP（不是另写一套），保证测的就是交付代码。
"""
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


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    NP = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    EPS = float(sys.argv[2]) if len(sys.argv) > 2 else 0.30
    STEPS = int(sys.argv[3]) if len(sys.argv) > 3 else 6000
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_diag_np_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1400,900', url],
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
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__exc': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:400]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(200):
        if ev('!!window.__egg && !!window.__egg.setBladeB'):
            break
        time.sleep(0.25)

    ev("""(function(){var R=window.__egg.R;R.playing=false;R.breathing=false;R.autoRot=false;
      R.manual=true;R.manualLam=1;return 1;})()""")
    ev("var s=document.getElementById('sNP');s.value=%d;s.dispatchEvent(new Event('input'));1" % NP)
    ev("var t=document.getElementById('sEP');t.value=%f;t.dispatchEvent(new Event('input'));1" % EPS)
    ev("window.__egg.setBlade(true);window.__egg.setBladeB(%f);1" % (float(sys.argv[4]) if len(sys.argv)>4 else 0))

    METRIC = r"""(function(n){
      var E=window.__egg,N=0,sc=0,ss=0,rc=0,rs=0,sumr=0;
      for(var i=0;i<window.__egg.R.np;i++){
        var b=E.buf(i),kk=b.n; if(!kk)continue;
        for(var j=0;j<kk;j++){
          var x=b.x[j],y=b.y[j],r=Math.sqrt(x*x+y*y);
          if(r<1e-9)continue;
          var a=n*Math.atan2(y,x);
          sc+=Math.cos(a); ss+=Math.sin(a);
          rc+=r*Math.cos(a); rs+=r*Math.sin(a); sumr+=r; N++;
        }
      }
      return {N:N,c:N?Math.sqrt(sc*sc+ss*ss)/N:0, a:sumr?Math.sqrt(rc*rc+rs*rs)/sumr:0};
    })(%d)"""

    print('N=%d  ε=%.2f  steps=%d' % (NP, EPS, STEPS))
    ok = 0
    for n in (2, 3, 4, 5, 6, 7, 8, 10, 12):
        ev("window.__egg.setBladeN(%d);window.__egg.setBladeB(%f);1" % (n, float(sys.argv[4]) if len(sys.argv)>4 else 0))
        ev("(function(){var E=window.__egg,g=E.mkGeo(1,E.R.R),dt=E.R.dt;"
           "for(var i=0;i<E.R.np;i++){E.integrateP(g,E.P,i,E.seedRaw(i),%d,dt,6,0);}return 1;})()" % STEPS)
        spec = []
        for k in range(2, 13):
            m = ev(METRIC % k)
            if not isinstance(m, dict) or 'c' not in m:
                print('  异常', str(m)[:200]); break
            spec.append((k, m['c'], m['a']))
        ba = max(spec, key=lambda x: x[2])
        bc = max(spec, key=lambda x: x[1])
        hit = '✓' if ba[0] == n else '✗'
        ok += 1 if ba[0] == n else 0
        print('  n=%-2d 形状峰 k=%-2d(%.3f) %s   数密度峰 k=%-2d(%.3f)   a: %s'
              % (n, ba[0], ba[2], hit, bc[0], bc[1],
                 ' '.join('%d:%.3f' % (k, a) for k, c, a in spec)))
    print('对准 %d/7' % ok)
    ws.close(); proc.terminate(); httpd.shutdown()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
