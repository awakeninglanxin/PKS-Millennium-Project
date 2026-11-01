# -*- coding: utf-8 -*-
"""_scratch_homog.py —— 临时诊断②：同一初值（归一化后）在 R=4 与 R=0.05 下的轨迹是否重合

做法：直接调 __egg.integrateP，绕开渐进 λ 与画布，两种 R 各跑 3000 步、按 stride 抽样
      （sTarget=0 ⇒ 时间等距），再比较归一化坐标 (ρ/R, z/R) 的逐点最大偏差。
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


def fp():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


port, cdp = fp(), fp()
h = http.server.SimpleHTTPRequestHandler
httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), lambda *a, **k: h(*a, directory=ROOT, **k))
httpd.daemon_threads = True
threading.Thread(target=httpd.serve_forever, daemon=True).start()
time.sleep(0.3)
prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_scr_h_%d' % cdp)
proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
                         '--user-data-dir=' + prof, '--remote-debugging-port=%d' % cdp,
                         '--window-size=1200,800', 'http://127.0.0.1:%d/%s' % (port, PAGE)],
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

import websocket
ws = websocket.create_connection(ws_url, timeout=300)
mid = [0]


def call(m, p=None):
    mid[0] += 1
    ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
    while True:
        r = json.loads(ws.recv())
        if r.get('id') == mid[0]:
            return r


def ev(e):
    r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'timeout': 600000})
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:500]}
    return res.get('result', {}).get('value')


for _ in range(160):
    if ev('!!window.__egg'):
        break
    time.sleep(0.25)
time.sleep(1.5)

JS = r"""
(function(){
  var e=window.__egg, R0=4;
  function run(Rv, Psrc, seedArr){
    var g=e.mkGeo(1,Rv);
    var st=[seedArr[0],seedArr[1],seedArr[2]];
    e.integrateP(g,Psrc,0,st,3000,Psrc.dt,1,0.005*Rv);  /* sTarget ∝ R ⇒ 相对抽样相同 */
    var b=e.buf(0), out=[], n=b.n;
    for(var j=0;j<n;j++){
      out.push([Math.sqrt(b.x[j]*b.x[j]+b.y[j]*b.y[j])/Rv, b.z[j]/Rv]);
    }
    return {n:n,pts:out,gR:g.R,zhi:g.ZHI,zlo:g.ZLO};
  }
  /* 先在 R=4 下取一份参数快照 */
  var s4=document.getElementById('sR'); s4.value='4';
  s4.dispatchEvent(new Event('input',{bubbles:true}));
  var P4=Object.assign({},e.P), seed4=e.seed(0);
  var r4=run(4,P4,seed4);
  /* 再切到 R=0.05 */
  var s5=document.getElementById('sR'); s5.value='0.05';
  s5.dispatchEvent(new Event('input',{bubbles:true}));
  var P5=Object.assign({},e.P), seed5=e.seed(0);
  var r5=run(0.05,P5,seed5);
  var n=Math.min(r4.n,r5.n), dmax=0, k=0;
  for(var j=0;j<n;j++){
    var d=Math.max(Math.abs(r4.pts[j][0]-r5.pts[j][0]),Math.abs(r4.pts[j][1]-r5.pts[j][1]));
    if(d>dmax){dmax=d;k=j;}
  }
  return {P4:{J:P4.J,OM0:P4.OM0,RC:P4.RC,RJ:P4.RJ,SIG:P4.SIG,EPSA:P4.EPSA,DTANH:P4.DTANH,EPS:P4.EPS},
          P5:{J:P5.J,OM0:P5.OM0,RC:P5.RC,RJ:P5.RJ,SIG:P5.SIG,EPSA:P5.EPSA,DTANH:P5.DTANH,EPS:P5.EPS},
          seed4:seed4, seed5:seed5,
          n4:r4.n, n5:r5.n, geo4:[r4.zhi,r4.zlo], geo5:[r5.zhi,r5.zlo],
          first4:r4.pts[0], first5:r5.pts[0], last4:r4.pts[r4.n-1], last5:r5.pts[r5.n-1],
          dmax:dmax, at:k};
})()
"""
d = ev(JS)
print(json.dumps(d, ensure_ascii=False, indent=1)[:2600])
ws.close(); proc.terminate(); httpd.shutdown()
