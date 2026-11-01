# -*- coding: utf-8 -*-
"""诊断：n 刀到底用哪个指标测得出来（密度对比度 vs 形状瓣幅）。

不改页面、不落盘，只回答一个问题：
  给定 n，点云按 φ 投影后，第 k 阶谐波在 k=n 处是否最大？
两个候选指标：
  c = |Σ e^{i k φ}| / N              （角向**数密度**的对比度）
  a = |Σ ρ e^{i k φ}| / Σ ρ          （平均半径随 φ 的**瓣形**幅度）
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
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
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
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_diag_blade_%d' % cdp)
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
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__exc': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:400]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(160):
        if ev('!!window.__egg && !!window.__egg.setBlade'):
            break
        time.sleep(0.25)
    else:
        print('FAIL 页面没就绪（setBlade 不存在？）'); return 1

    # 冻结：不让 rAF 的呼吸/自转搅进统计
    print(ev("""(function(){var R=window.__egg.R;R.playing=false;R.breathing=false;
      R.autoRot=false;R.manual=true;R.manualLam=1;return 'frozen';})()"""))

    METRIC = """(function(n){
      var E=window.__egg,N=0,sc=0,ss=0,rc=0,rs=0,sumr=0;
      for(var i=0;i<40;i++){
        var b; try{b=E.buf(i);}catch(e){continue;}
        var kk=b.n; if(!kk)continue;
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

    for eps in (0.055, 0.20):
        print('\n' + '=' * 72)
        print('ε = %.3f' % eps)
        print('=' * 72)
        ev("var s=document.getElementById('sEP');s.value=%f;s.dispatchEvent(new Event('input'));1" % eps)
        for n in (2, 3, 4, 5, 6, 8):
            ev("window.__egg.setBlade(true); window.__egg.setBladeN(%d); 1" % n)
            t0 = time.time()
            r = ev("""(function(){
              var E=window.__egg,g=E.mkGeo(1,E.R.R),dt=E.R.dt;
              for(var i=0;i<28;i++){E.integrateP(g,E.P,i,E.seedRaw(i),4000,dt,6,0);}
              var tot=0;for(var i=0;i<28;i++)tot+=(E.buf(i).n||0);
              return tot;})()""")
            spec = []
            for k in range(2, 13):
                m = ev(METRIC % k)
                spec.append((k, m['c'], m['a']))
            bestc = max(spec, key=lambda x: x[1])
            besta = max(spec, key=lambda x: x[2])
            print('  n=%d  点数 %-6s  %.1fs  ── 数密度峰 k=%d (%.4f)   形状峰 k=%d (%.4f)'
                  % (n, r, time.time() - t0, bestc[0], bestc[1], besta[0], besta[2]))
            print('       c: ' + ' '.join('%d:%.3f' % (k, c) for k, c, a in spec))
            print('       a: ' + ' '.join('%d:%.3f' % (k, a) for k, c, a in spec))

    ws.close(); proc.terminate(); httpd.shutdown()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
