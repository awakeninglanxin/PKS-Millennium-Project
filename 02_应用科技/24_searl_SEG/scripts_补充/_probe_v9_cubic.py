# -*- coding: utf-8 -*-
"""_probe_v9_cubic.py —— koilon 场方程里的「立方项」到底在哪、长什么样

读源码只看到 `EPS*((cos(0.9t)*(3x²y−y³)+sin(0.9t)*(x³−3xy²))/ρ²)`，
本探针用页面自己的 fieldAt 做**数值证据**：
  ① 固定 ρ、z、t，扫 φ∈[0,2π)，看 v_ρ 的方位周期 → 应为 **3**（立方项 ⟹ m=3 三瓣）
  ② 同样扫 v_z 的方位周期 → 应为 **2**（那是二次项 x²−y² / 2xy）
  ③ 3x²y−y³ 与 x³−3xy² 的恒等式 ρ³sin3φ / ρ³cos3φ 逐点核对
  ④ 两个调制频率 0.9t 与 0.6t 之比 = 3:2，⟹ 三瓣图案与二瓣图案**以同一角速度 0.3 刚性共转**
  ⑤ 关掉 EPS 后 v_ρ 的方位依赖应当消失（证明那 3 瓣完全来自 EPS 里的立方项）

用法：py -3.12 scripts_补充/_probe_v9_cubic.py
"""
import functools
import http.server
import json
import math
import os
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
# 默认「上下等密」是开的；探针要拿未被接管的 Ω₀，必须显式关掉（页面读 ?symlock=0）
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

PROBE = r"""
(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var P=E.P, g=E.mkGeo(1,P.R);
  var o=[0,0,0];
  /* 在 z=0.9、ρ=1.2 的圆上扫 φ，读 v_ρ 与 v_z */
  function sweep(t,useEPS,rho,z){
    var N=72,i,pr=[],pz=[];
    var eps0=P.EPS;
    if(!useEPS)P.EPS=0;
    for(i=0;i<N;i++){
      var ph=i/N*2*Math.PI, x=rho*Math.cos(ph), y=rho*Math.sin(ph);
      E.fieldAt(g,P,x,y,z,t,o);
      var vx=o[0],vy=o[1];
      pr.push(vx*Math.cos(ph)+vy*Math.sin(ph));   /* v_ρ = v·ê_ρ */
      pz.push(o[2]);
    }
    P.EPS=eps0;
    return {pr:pr,pz:pz,N:N};
  }
  /* 用「m 重对称残差」判周期：R(m)=max|f(φ)−f(φ+2π/m)| / (max f − min f) */
  function symOrder(a){
    var N=a.length,i,mn=1e18,mx=-1e18;
    for(i=0;i<N;i++){ if(a[i]<mn)mn=a[i]; if(a[i]>mx)mx=a[i]; }
    var amp=Math.max(1e-12,mx-mn), best=0,bestR=1e9;
    /* ★ 必须从 m=2 起：m=1 时 j≡i，残差恒为 0，会把一切都判成 1 重对称 */
    for(var m=2;m<=6;m++){
      if(N%m) continue;
      var r=0,k,step=N/m;
      for(i=0;i<N;i++){ var j=(i+step)%N; if(Math.abs(a[i]-a[j])>r)r=Math.abs(a[i]-a[j]); }
      r/=amp;
      if(r<bestR){bestR=r;best=m;}
    }
    return {m:best,res:+bestR.toFixed(5),amp:amp};
  }
  var S=sweep(0.37,true,1.2,0.9);
  var sR=symOrder(S.pr), sZ=symOrder(S.pz);
  var S0=sweep(0.37,false,1.2,0.9);
  var sR0=symOrder(S0.pr), sZ0=symOrder(S0.pz);

  out.info['v_ρ 方位周期（EPS 开）']=sR;
  out.info['v_z 方位周期（EPS 开）']=sZ;
  out.info['v_ρ 方位周期（EPS 关）']=sR0;
  out.info['v_z 方位周期（EPS 关）']=sZ0;

  /* 恒等式核对：3x²y−y³ = ρ³sin3φ， x³−3xy² = ρ³cos3φ */
  var mx=0,i2,ph2,xx,yy,lhs1,rhs1,lhs2,rhs2;
  for(i2=0;i2<24;i2++){
    ph2=i2/24*2*Math.PI; xx=1.7*Math.cos(ph2); yy=1.7*Math.sin(ph2);
    lhs1=3*xx*xx*yy-yy*yy*yy; rhs1=Math.pow(1.7,3)*Math.sin(3*ph2);
    lhs2=xx*xx*xx-3*xx*yy*yy; rhs2=Math.pow(1.7,3)*Math.cos(3*ph2);
    if(Math.abs(lhs1-rhs1)>mx)mx=Math.abs(lhs1-rhs1);
    if(Math.abs(lhs2-rhs2)>mx)mx=Math.abs(lhs2-rhs2);
  }
  out.info['恒等式最大误差']=mx;

  /* 共转：sin(3φ+0.9t) 与 cos(2φ+0.6t) 的图案角速度都是 0.9/3 = 0.6/2 = 0.3 */
  out.info['调制频率比 0.9 : 0.6']='3 : 2';
  out.info['图案角速度 0.9/3 = 0.6/2']=+(0.9/3).toFixed(4);

  A(sR.m===3&&sR.res<0.02,'★ v_ρ 的方位对称阶 = m='+sR.m+'（残差 '+sR.res
    +'）⟹ 径向速度带 **3 瓣** 的方位调制');
  A(sZ.m===2&&sZ.res<0.02,'v_z 的方位对称阶 = m='+sZ.m+'（残差 '+sZ.res
    +'）⟹ 轴向速度只有 **2 瓣**，不是 3 瓣');
  A(sR0.amp<1e-6,'把 EPS 置 0 后 v_ρ 的方位幅度 = '+sR0.amp.toExponential(2)
    +'（原本 '+sR.amp.toFixed(4)+'）⟹ 方位结构**全部**来自 EPS 里的那一组三次项');
  A(mx<1e-9,'恒等式逐点成立：3x²y−y³ ≡ ρ³sin3φ，x³−3xy² ≡ ρ³cos3φ（最大误差 '
    +mx.toExponential(2)+'）');
  return out;
})()
"""


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_cub_%d' % cdp)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1400,900',
                             'http://127.0.0.1:%d/%s' % (port, PAGE)],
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
        proc.terminate(); httpd.shutdown(); print('FAIL: 拿不到 CDP'); return 1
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

    call('Runtime.enable')
    ok = False
    for _ in range(160):
        r = call('Runtime.evaluate', {'expression': '!!window.__egg && !!window.__egg.fieldAt',
                                      'returnByValue': True})
        if r.get('result', {}).get('result', {}).get('value'):
            ok = True; break
        time.sleep(0.25)
    if not ok:
        ws.close(); proc.terminate(); httpd.shutdown()
        print('FAIL: __egg.fieldAt 未就绪'); return 1
    time.sleep(1.0)
    r = call('Runtime.evaluate', {'expression': PROBE, 'returnByValue': True, 'timeout': 300000})
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        print('JS 异常:', json.dumps(res['exceptionDetails'], ensure_ascii=False)[:1200])
        ws.close(); proc.terminate(); httpd.shutdown(); return 1
    val = res.get('result', {}).get('value')
    ws.close(); proc.terminate(); httpd.shutdown()
    if not val or val.get('fatal'):
        print('FAIL:', val); return 1
    print('—— 实测 ——')
    for k, v in val.get('info', {}).items():
        print('  · %-28s %s' % (k, v))
    print()
    for m in val.get('ok', []):
        print('  OK  ', m)
    for m in val.get('bad', []):
        print('  FAIL', m)
    print()
    print('==== %d OK / %d FAIL ====' % (len(val.get('ok', [])), len(val.get('bad', []))))
    return 0 if not val.get('bad') else 1


if __name__ == '__main__':
    sys.exit(main())
