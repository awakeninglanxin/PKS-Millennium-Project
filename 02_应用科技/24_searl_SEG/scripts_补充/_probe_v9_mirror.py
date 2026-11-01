# -*- coding: utf-8 -*-
"""_probe_v9_mirror.py —— 蛋外鞘动画「镜像反向」探针

本档的定义（页内文案同此）：
    ω → −ω。**反的只是环向驱动**，径向/轴向的力一项不动。
    ⟹ 当页内 EPS 扰动 = 0 时，轨迹是**严格**镜像：ρ、z 逐点相同，φ_on + φ_off = 2φ_start。
    ⟹ EPS ≠ 0 时，EPS 项本身不是镜像对称的（含 3x²y−y³ 这类奇次项），
       会留一个**可量化的残差** —— 这里如实测出来报，不当作通过/失败。

判定：
  ① UI：按钮/文字/说明/可逆
  ② EPS=0：Δφ 反号且 |Δφ| 逐位相等；每点 ρ、z 逐位相同；φ_on+φ_off = 2φ_start
  ③ EPS 默认值：转向确实反了（Δφ 异号），残差量级如实记录
  ④ 关→开→关 逐位回原值

用法：py -3.12 scripts_补充/_probe_v9_mirror.py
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
# 默认「上下等密」是开的；探针要拿未被接管的 Ω₀，必须显式关掉（页面读 ?symlock=0）
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

PROBE = r"""
(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  if(typeof E.setMirror!=='function') return {fatal:'setMirror 未暴露'};
  var R=E.R, P=E.P;

  /* ① UI */
  var btn=document.getElementById('btnMirror');
  var note=document.getElementById('mirNote'), inf=document.getElementById('mirInfo');
  A(!!btn, '面板里有「镜像反向」按钮：'+(btn?btn.textContent.trim():''));
  A(E.mirrorOn()===false, '默认关闭（R.mirror=false）');
  E.setMirror(true);
  A(E.mirrorOn()===true, 'setMirror(true) 后状态为开');
  A(E.P.MIRROR===-1, 'P.MIRROR 同步为 -1（积分器只读这个量，防「变量遮蔽」回归）');
  A(btn && /开/.test(btn.textContent), '按钮文字切成「开」');
  A(note && /镜像/.test(note.textContent), '说明文案点明「镜像」');
  A(inf && /−ω|-ω/.test(inf.textContent), '状态行显示 ω → −ω：'+(inf?inf.textContent.trim():''));

  /* 积分器：同一颗粒子，只翻 mirror */
  var g=E.mkGeo(0,P.R);
  var i=0, st=E.seed(i);
  var x0=st[0], y0=st[1], phi0=Math.atan2(y0,x0);
  var nsteps=Math.max(200,Math.round(R.span/R.dt));
  var se=Math.max(R.stride,Math.ceil(nsteps/12000));
  var sTar=0.02, wasP=R.playing;
  R.playing=false;
  out.info.rho0=Math.sqrt(x0*x0+y0*y0); out.info.phi0=phi0; out.info.nsteps=nsteps;

  function run(mir){
    E.setMirror(!!mir);          /* 必须走 setMirror：integrateP 内 var R=Pp.R 会遮蔽全局 R */
    E.integrateP(g,P,i,st,nsteps,R.dt,se,sTar);
    return E.buf(i);
  }
  function unwrap(b){
    var a=[], tot=0, prev=Math.atan2(b.y[0],b.x[0]), k;
    for(k=0;k<b.n;k++){
      var p=Math.atan2(b.y[k],b.x[k]), d=p-prev;
      while(d>Math.PI)d-=2*Math.PI; while(d<-Math.PI)d+=2*Math.PI;
      tot+=d; prev=p; a.push(tot);
    }
    return a;
  }
  function cmp(Aa,Bb){
    var m=Math.min(Aa.n,Bb.n), dr=0, dz=0, k;
    for(k=0;k<m;k++){
      var ra=Math.sqrt(Aa.x[k]*Aa.x[k]+Aa.y[k]*Aa.y[k]);
      var rb=Math.sqrt(Bb.x[k]*Bb.x[k]+Bb.y[k]*Bb.y[k]);
      dr=Math.max(dr,Math.abs(ra-rb)); dz=Math.max(dz,Math.abs(Aa.z[k]-Bb.z[k]));
    }
    return {m:m, dr:dr, dz:dz};
  }
  function sym(Aa,Bb){
    var pa=unwrap(Aa), pb=unwrap(Bb), m=Math.min(pa.length,pb.length), d=0, k;
    for(k=0;k<m;k++){
      var s=pa[k]+pb[k];      /* pa/pb 已是「相对 φ0 的累计增量」⟹ 镜像应满足 pa = −pb */
      s=s-2*Math.PI*Math.round(s/(2*Math.PI));
      if(Math.abs(s)>d)d=Math.abs(s);
    }
    return d;
  }

  /* ② EPS = 0：必须是严格镜像 */
  var eps0=P.EPS;
  P.EPS=0;
  var A0=run(false), B0=run(true);
  var c0=cmp(A0,B0), s0=sym(A0,B0);
  var pa0=unwrap(A0), pb0=unwrap(B0);
  var t0=pa0[pa0.length-1], t1=pb0[pb0.length-1];
  out.info.eps0={nA:A0.n,nB:B0.n,totPhi:[t0,t1],maxDrho:c0.dr,maxDz:c0.dz,maxPhiSym:s0};

  A(A0.n>100 && B0.n>100, 'EPS=0 两档都存到足够点：'+A0.n+' / '+B0.n);
  A(Math.abs(t0)>1, 'EPS=0 基准档有绕轴运动（Δφ = '+t0.toFixed(4)+' rad）');
  A(t0*t1<0, 'EPS=0 镜像档 Δφ 反号：'+t0.toFixed(4)+' → '+t1.toFixed(4));
  A(Math.abs(Math.abs(t1/t0)-1)<1e-9,
    'EPS=0 |Δφ| 逐位相等（比值 '+Math.abs(t1/t0).toFixed(12)+'）');
  A(c0.dr<1e-6, 'EPS=0 每点 ρ 相同到 RK4 舍入：max|Δρ| = '+c0.dr.toExponential(2));
  A(c0.dz<1e-12, 'EPS=0 每点 z 逐位相同：max|Δz| = '+c0.dz.toExponential(2));
  A(s0<1e-6, 'EPS=0 φ_on + φ_off = 2φ_start（关于起始方位角射线镜像），偏离 '
    + s0.toExponential(2) + ' rad');

  /* ③ 默认 EPS：转向确实反了，残差如实记录 */
  P.EPS=eps0;
  var A1=run(false), B1=run(true);
  var c1=cmp(A1,B1);
  var pa1=unwrap(A1), pb1=unwrap(B1);
  var u0=pa1[pa1.length-1], u1=pb1[pb1.length-1];
  out.info.epsDef={eps:eps0, totPhi:[u0,u1], maxDrho:c1.dr, maxDz:c1.dz,
                   ratio:Math.abs(u1/u0)};
  A(u0*u1<0, '默认 EPS 下转向确实反了：Δφ '+u0.toFixed(3)+' → '+u1.toFixed(3));
  A(Math.abs(Math.abs(u1/u0)-1)<0.05,
    '默认 EPS 下 |Δφ| 相差 '+(Math.abs(Math.abs(u1/u0)-1)*100).toFixed(2)
    +'%（<5%，残差来自 EPS 项非镜像对称）');
  A(c1.dr<0.05 && c1.dz<0.1,
    '默认 EPS 下 ρ、z 残差仍很小：max|Δρ| = '+c1.dr.toExponential(2)
    +'，max|Δz| = '+c1.dz.toExponential(2));

  /* ④ 可逆 */
  E.setMirror(false);
  var A2=run(false);
  var same=0, k2;
  for(k2=0;k2<Math.min(A1.n,A2.n);k2++){
    var dx=A1.x[k2]-A2.x[k2], dy=A1.y[k2]-A2.y[k2], dz2=A1.z[k2]-A2.z[k2];
    same+=Math.sqrt(dx*dx+dy*dy+dz2*dz2);
  }
  out.info.backDiff=same;
  A(same===0, '关→开→关 逐位回到原轨迹（累加距离 '+same+'）');
  A(E.mirrorOn()===false, 'setMirror(false) 可逆');
  A(note && /默认方向|回到默认/.test(note.textContent), '关档后文案切回默认方向');

  R.playing=wasP;
  return out;
})()
"""


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def main():
    port = free_port()
    cdp = free_port()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)

    profile = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_mir_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([
        CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
        '--user-data-dir=' + profile, '--remote-debugging-port=%d' % cdp,
        '--window-size=1400,900', url,
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    ws_url = None
    for _ in range(120):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for t in json.load(r):
                    if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                        ws_url = t['webSocketDebuggerUrl']
                        break
            if ws_url:
                break
        except Exception:
            pass
        time.sleep(0.25)

    if not ws_url:
        proc.terminate(); httpd.shutdown()
        print('FAIL: 拿不到 CDP 页面目标')
        return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=40)
    mid = [0]

    def call(method, params=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    call('Runtime.enable')
    ready = False
    for _ in range(120):
        r = call('Runtime.evaluate', {'expression': '!!window.__egg && !!window.__egg.setMirror',
                                      'returnByValue': True})
        if r.get('result', {}).get('result', {}).get('value'):
            ready = True
            break
        time.sleep(0.25)
    if not ready:
        ws.close(); proc.terminate(); httpd.shutdown()
        print('FAIL: 页面 30s 内没就绪（window.__egg.setMirror）')
        return 1

    time.sleep(1.0)
    r = call('Runtime.evaluate', {'expression': PROBE, 'returnByValue': True})
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        print('JS 异常:', json.dumps(res['exceptionDetails'], ensure_ascii=False)[:1500])
        ws.close(); proc.terminate(); httpd.shutdown()
        return 1
    val = res.get('result', {}).get('value')
    ws.close(); proc.terminate(); httpd.shutdown()

    if not val:
        print('FAIL: 探针无返回值')
        return 1
    if val.get('fatal'):
        print('FAIL:', val['fatal'])
        return 1

    info = val.get('info', {})
    print('—— 实测 ——')
    for k, v in info.items():
        print('   %-9s %s' % (k, v))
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
