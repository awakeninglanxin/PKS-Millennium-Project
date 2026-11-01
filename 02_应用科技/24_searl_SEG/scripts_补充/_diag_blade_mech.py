# -*- coding: utf-8 -*-
"""诊断：哪种机制真的能在外鞘里切出 n 刀？

对比四种候选（都不写页面文件，只在内存里跑自定义 RK4 + 写回点缓冲渲染）：
  base : 关掉 ε 谐波，看基线（应当接近轴对称）
  rad  : 径向谐波 vr += A·ρ·sin(nφ+k_z·z)      —— 页面原有 ε 项的形状
  az0  : 环向谐波 w  += A·sin(nφ+k_z·z)         —— 静态搅拌刀
  azw  : 环向谐波 w  += A·sin(n(φ−Ω_p t)+k_z z) —— 与流体共转的搅拌刀（Ω_p 取壳面角速度）

判据（两个都要看）：
  c = |Σ e^{ikφ}|/N            角向**数密度**对比度
  a = |Σ ρ e^{ikφ}|/Σρ         平均半径随 φ 的**瓣形**幅度
  再配一张真截图 —— 数字说「不成刀」但眼睛看见成刀，等于没测对。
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
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_diag_blade_mech')

BUILD = r"""
(function(cfg){
  var E=window.__egg;
  if(!window.CX||!window.CX.length) return 'no CX';
  var R=E.R; R.playing=false; R.breathing=false; R.autoRot=false; R.manual=true; R.manualLam=1;
  var g=E.mkGeo(1,R.R), P=E.P, dt=R.dt;
  var NB=cfg.n, A=cfg.A, OP=cfg.Op, KIND=cfg.kind, KT=cfg.kz||0;
  var o=[0,0,0];
  function F(x,y,z,t){
    E.fieldAt(g,P,x,y,z,t,o);
    if(A!==0){
      var rho=Math.sqrt(x*x+y*y);
      if(rho>1e-9){
        var ir=1/rho, ph=Math.atan2(y,x), s;
        if(KIND==='rad'){ s=A*Math.sin(NB*ph+KT*z); o[0]+=s*x*ir; o[1]+=s*y*ir; }
        else { var dw=A*Math.sin(NB*(ph-OP*t)+KT*z); o[0]+=-y*dw; o[1]+=x*dw; }
      }
    }
    return o;
  }
  function RK(x,y,z,t,h){
    var a=F(x,y,z,t),k1x=a[0],k1y=a[1],k1z=a[2];
    a=F(x+h*.5*k1x,y+h*.5*k1y,z+h*.5*k1z,t+h*.5); var k2x=a[0],k2y=a[1],k2z=a[2];
    a=F(x+h*.5*k2x,y+h*.5*k2y,z+h*.5*k2z,t+h*.5); var k3x=a[0],k3y=a[1],k3z=a[2];
    a=F(x+h*k3x,y+h*k3y,z+h*k3z,t+h);             var k4x=a[0],k4y=a[1],k4z=a[2];
    var h6=h/6;
    return [x+h6*(k1x+2*k2x+2*k3x+k4x), y+h6*(k1y+2*k2y+2*k3y+k4y), z+h6*(k1z+2*k2z+2*k3z+k4z)];
  }
  var N=Math.min(R.np,window.CX.length), total=0;
  for(var i=0;i<N;i++){
    var st=E.seedRaw(i), x=st[0],y=st[1],z=st[2],t=0,np=0,arc=0;
    var bx=window.CX[i],by=window.CY[i],bz=window.CZ[i],cap=bx.length;
    for(var k=0;k<cfg.steps;k++){
      var q=RK(x,y,z,t,dt);
      arc+=Math.sqrt((q[0]-x)*(q[0]-x)+(q[1]-y)*(q[1]-y)+(q[2]-z)*(q[2]-z));
      x=q[0];y=q[1];z=q[2];t+=dt;
      if(k%3===0&&np<cap){bx[np]=x;by[np]=y;bz[np]=z;np++;}
    }
    window.CN[i]=np; window.CL[i]=g.lam; if(window.CVM)window.CVM[i]=1; if(window.CLA)window.CLA[i]=arc;
    total+=np;
  }
  return {pts:total, N:N};
})(CFG)
"""

METRIC = r"""(function(n){
  var E=window.__egg,N=0,sc=0,ss=0,rc=0,rs=0,sumr=0;
  for(var i=0;i<window.CX.length;i++){
    var kk=window.CN[i]|0; if(!kk)continue;
    var bx=window.CX[i],by=window.CY[i];
    for(var j=0;j<kk;j++){
      var x=bx[j],y=by[j],r=Math.sqrt(x*x+y*y);
      if(r<1e-9)continue;
      var a=n*Math.atan2(y,x);
      sc+=Math.cos(a); ss+=Math.sin(a);
      rc+=r*Math.cos(a); rs+=r*Math.sin(a); sumr+=r; N++;
    }
  }
  return {N:N,c:N?Math.sqrt(sc*sc+ss*ss)/N:0, a:sumr?Math.sqrt(rc*rc+rs*rs)/sumr:0};
})(%d)"""


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    os.makedirs(OUT, exist_ok=True)
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_diag_mech_%d' % cdp)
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
    ws = websocket.create_connection(ws_url, timeout=240)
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
            return {'__exc': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:500]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(160):
        if ev('!!window.__egg && !!document.getElementById("btnBlade")'):
            break
        time.sleep(0.25)

    import base64
    def shot(name):
        g = ev("(function(){var c=document.querySelector('canvas');var r=c.getBoundingClientRect();"
               "return [r.left,r.top,r.width,r.height];})()")
        r = call('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False,
                                           'clip': {'x': g[0], 'y': g[1], 'width': g[2],
                                                    'height': g[3], 'scale': 1}})
        d = r.get('result', {}).get('data')
        if not d:
            print('   截图失败', json.dumps(r)[:200]); return
        p = os.path.join(OUT, name)
        open(p, 'wb').write(base64.b64decode(d))
        print('   → %s' % p)

    # ε 关掉，只让被测项起作用；等轴测视角便于数刀
    ev("var s=document.getElementById('sEP');s.value=0;s.dispatchEvent(new Event('input'));1")
    if ev("!!document.getElementById('btnIso')"):
        ev("document.getElementById('btnIso').click();1")
    # 壳面角速度参考值：Ω₀/(ρ+rc)^1.5 在 ρ=1.0 处
    W1 = ev("(function(){var P=window.__egg.P;return P.OM0/Math.pow(1.0+P.RC,1.5);})()")
    print('Ω(ρ=1.0) = %.3f' % W1)

    CASES = [
        ('base',  dict(kind='rad', A=0.0, n=3, Op=0, kz=0,   steps=7000)),
        ('rad3',  dict(kind='rad', A=0.10, n=3, Op=0, kz=0,  steps=7000)),
        ('rad5',  dict(kind='rad', A=0.10, n=5, Op=0, kz=0,  steps=7000)),
        ('az0_3', dict(kind='az0', A=2.0, n=3, Op=0, kz=0,   steps=7000)),
        ('azw3',  dict(kind='azw', A=2.0, n=3, Op=W1, kz=0,  steps=7000)),
        ('azw5',  dict(kind='azw', A=2.0, n=5, Op=W1, kz=0,  steps=7000)),
        ('azw3k', dict(kind='azw', A=2.0, n=3, Op=W1, kz=1.2, steps=7000)),
    ]

    for name, cfg in CASES:
        js = BUILD.replace('CFG', json.dumps(cfg))
        t0 = time.time()
        info = ev(js)
        if isinstance(info, dict) and '__exc' in info:
            print('%-7s JS 异常 %s' % (name, info['__exc'])); continue
        print('   BUILD →', info)
        spec = []
        for k in range(2, 11):
            m = ev(METRIC % k)
            if not isinstance(m, dict) or 'c' not in m:
                print('   METRIC(%d) 异常 →' % k, str(m)[:300]); break
            spec.append((k, m['c'], m['a']))
        bc = max(spec, key=lambda x: x[1]); ba = max(spec, key=lambda x: x[2])
        print('%-7s %-28s %.1fs  数密度峰 k=%d(%.3f)  形状峰 k=%d(%.3f)  %s'
              % (name, json.dumps(cfg, ensure_ascii=False)[:28], time.time() - t0,
                 bc[0], bc[1], ba[0], ba[2],
                 ' '.join('%d:%.3f' % (k, a) for k, c, a in spec)))
        ev("1")  # 让渲染一帧
        time.sleep(0.35)
        shot('mech_%s.png' % name)

    ws.close(); proc.terminate(); httpd.shutdown()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
