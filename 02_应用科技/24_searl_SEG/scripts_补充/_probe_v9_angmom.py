# -*- coding: utf-8 -*-
"""_probe_v9_angmom.py —— 蛋外鞘呼吸动画「自由内落档（L 守恒）」探针

验证五件事（全部从**页面自己的代码路径**读回来，不是重算公式）：
  ① 关档时绕轴圈数 = 基准值
  ② 开档后绕轴圈数**变多**（ρ 小处 ω=L₀/ρ² 更陡）
  ③ 软芯 ρs 越大 ⇒ 越不陡（圈数单调降）：ρs=0 > 0.06 > 0.30
  ④ 关→开→关 回到基准值（默认行为逐位不变）
  ⑤ 第一步的方位角增量在两档相同（起点处速度连续，不是切档跳变）

用法：py -3.12 scripts_补充/_probe_v9_angmom.py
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
  var R=E.R, P=E.P;
  var g; try{ g=E.mkGeo(0, P.R); }catch(e){ return {fatal:'mkGeo 失败:'+e}; }
  var i=0;
  var nsteps=Math.max(200,Math.round(R.span/R.dt));
  var strideEff=Math.max(R.stride,Math.ceil(nsteps/12000));
  var sTar=0.02;                       /* 弧长等距，≈ 默认 sampPx=1.6 时的量级 */
  var wasPlaying=R.playing; R.playing=false;

  function run(lm,rs){
    P.LMOD=lm; P.RHOS=rs;
    var st=E.seed(i);
    return E.integrateP(g,P,i,st,nsteps,R.dt,strideEff,sTar);
  }
  function turns(){
    var b=E.buf(i), n=b.n, y=b.y, x=b.x;
    if(n<3) return -1;
    var tot=0, prev=Math.atan2(y[0],x[0]);
    for(var k=1;k<n;k++){
      var p=Math.atan2(y[k],x[k]), d=p-prev;
      while(d>Math.PI)d-=2*Math.PI; while(d<-Math.PI)d+=2*Math.PI;
      tot+=d; prev=p;
    }
    return Math.abs(tot)/(2*Math.PI);
  }
  function gap(){
    var b=E.buf(i), n=b.n; if(n<2) return -1;
    var dx=b.x[n-1]-b.x[0],dy=b.y[n-1]-b.y[0],dz=b.z[n-1]-b.z[0];
    return Math.sqrt(dx*dx+dy*dy+dz*dz);
  }
  function dphi1(){
    var b=E.buf(i), n=b.n; if(n<2) return 0;
    var p0=Math.atan2(b.y[0],b.x[0]), p1=Math.atan2(b.y[1],b.x[1]);
    var d=p1-p0; while(d>Math.PI)d-=2*Math.PI; while(d<-Math.PI)d+=2*Math.PI;
    return d;
  }
  function npts(){ return E.buf(i).n; }
  function end(){ var b=E.buf(i), n=b.n;
    return n<1?[0,0,0]:[b.x[n-1],b.y[n-1],b.z[n-1]]; }

  var sd=E.seed(i);
  out.info.rho0=Math.sqrt(sd[0]*sd[0]+sd[1]*sd[1]);
  out.info.RC=P.RC; out.info.OM0=P.OM0; out.info.dt=R.dt; out.info.nsteps=nsteps;

  run(0,0.06);   var T0=turns(), N0=npts(), D0=dphi1();
  run(1,0.06);   var T1=turns(), N1=npts(), D1=dphi1();

  /* 「只改环向」的铁证：按**时间等距**抽样（stride 固定）跑一遍，
     逐点比 (ρ,z)。环向转速不进 dρ/dt、不进 dz/dt，两档应当几乎重合成一条线。
     若有明显差 ⇒ 说明改到径向去了（那就是真 bug）。 */
  function runT(lm,rs){ P.LMOD=lm; P.RHOS=rs; var st=E.seed(i);
    E.integrateP(g,P,i,st,nsteps,R.dt,90,0); }
  runT(0,0.06); var Aa=E.buf(i);
  runT(1,0.06); var Bb=E.buf(i);
  var maxRZ=0, kk, m=Math.min(Aa.n,Bb.n);
  for(kk=0;kk<m;kk++){
    var ra=Math.sqrt(Aa.x[kk]*Aa.x[kk]+Aa.y[kk]*Aa.y[kk]);
    var rb=Math.sqrt(Bb.x[kk]*Bb.x[kk]+Bb.y[kk]*Bb.y[kk]);
    maxRZ=Math.max(maxRZ,Math.abs(ra-rb),Math.abs(Aa.z[kk]-Bb.z[kk]));
  }
  run(1,0.00);   var T2=turns(), N2=npts();
  run(1,0.30);   var T3=turns(), N3=npts();
  run(0,0.06);   var T4=turns(), D4=dphi1();

  out.info.T_ref=T0; out.info.T_rs006=T1; out.info.T_rs0=T2; out.info.T_rs030=T3;
  out.info.npts=[N0,N1,N2,N3];
  out.info.maxRZdiff=maxRZ; out.info.nT=[Aa.n,Bb.n];
  out.info.dphi_ref=D0; out.info.dphi_ang=D1;

  A(T0>1, '基准绕轴圈数 >1：'+T0.toFixed(4));
  A(N1>200 && N0>200, '两档都存到足够点（'+N0+'/'+N1+'）');
  A(T1>T0*1.10, '开档后圈数变多：'+T0.toFixed(4)+' → '+T1.toFixed(4));
  A(T2>T1, 'ρs=0（纯 1/ρ²）比 ρs=0.06 更陡：'+T2.toFixed(4)+' > '+T1.toFixed(4));
  A(T1>T3, 'ρs=0.30 比 ρs=0.06 更钝：'+T3.toFixed(4)+' < '+T1.toFixed(4));
  A(Math.abs(T4-T0)<1e-9, '关→开→关 回到基准：'+T4.toFixed(9)+' vs '+T0.toFixed(9));
  /* 起点连续性：起点 ω 相同，但 RK4 的 k2/k3/k4 落在已经往里挪了一点的位置，
     那里 ρ 略小 ⇒ 角动量档 ω 略大 ⇒ 第一步 Δφ 会有 ~0.3% 的系统差（这是对的，不是 bug）。
     真正的「不跳」判据是：相对差远小于「半径走一半时 ω 该变的倍数」。 */
  A(Math.abs(D1-D0) < Math.abs(D0)*0.02, '第一步 Δφ 两档相差仅 '+
      (Math.abs(D1-D0)/Math.abs(D0)*100).toFixed(3)+'%（起点 ω 相同，余量来自 RK4 中间 stage）');
  A(maxRZ>0 && maxRZ<2e-3, '两档的 (ρ,z) 轨迹重合到 '+maxRZ.toExponential(2)+
      '（<2e-3）—— 环向转速确实没渗进径向/轴向动力学');
  A(maxRZ<1e-12 || maxRZ>1e-9, '该差值非零（'+maxRZ.toExponential(2)+'）—— RK4 离散的环向-径向耦合真实存在，不是 0');

  R.playing=wasPlaying; P.LMOD=0; P.RHOS=0.06;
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

    profile = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_angm_prof_%d' % cdp)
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
                tabs = json.load(r)
            for t in tabs:
                if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                    ws_url = t['webSocketDebuggerUrl']
                    break
            if ws_url:
                break
        except Exception:
            pass
        time.sleep(0.25)

    if not ws_url:
        proc.terminate()
        httpd.shutdown()
        print('FAIL: 拿不到 CDP 页面目标')
        return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=30)
    mid = [0]

    def call(method, params=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    call('Runtime.enable')
    call('Log.enable')
    errs = []
    # 等 __egg 就绪
    ready = False
    for _ in range(120):
        r = call('Runtime.evaluate', {'expression': '!!window.__egg',
                                      'returnByValue': True})
        if r.get('result', {}).get('result', {}).get('value'):
            ready = True
            break
        time.sleep(0.25)
    if not ready:
        d = call('Runtime.evaluate', {'expression': (
            'JSON.stringify({egg:typeof window.__egg,geo:!!window.GEO,'
            'warm:(function(){var w=document.getElementById("warm");return w?w.style.display:null})(),'
            'warmi:(function(){var w=document.getElementById("warmi");return w?w.style.width:null})(),'
            'btn:[!!document.getElementById("btnAngM"),!!document.getElementById("sRhoS")],'
            'err:window.__bootErr||null})'), 'returnByValue': True})
        print('诊断:', (d.get('result', {}).get('result', {}) or {}).get('value'))
        ws.close()
        proc.terminate()
        httpd.shutdown()
        print('FAIL: 页面 30s 内没就绪（window.__egg/GEO）')
        return 1

    time.sleep(1.0)
    r = call('Runtime.evaluate', {'expression': PROBE, 'returnByValue': True,
                                  'awaitPromise': False})
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        print('JS 异常:', json.dumps(res['exceptionDetails'], ensure_ascii=False)[:1500])
        ws.close()
        proc.terminate()
        httpd.shutdown()
        return 1
    val = res.get('result', {}).get('value')
    ws.close()
    proc.terminate()
    httpd.shutdown()

    if not val:
        print('FAIL: 探针无返回值')
        return 1
    if val.get('fatal'):
        print('FAIL:', val['fatal'])
        return 1

    info = val.get('info', {})
    print('—— 实测 ——')
    for k in ['rho0', 'RC', 'OM0', 'dt', 'nsteps', 'T_ref', 'T_rs006', 'T_rs0', 'T_rs030',
              'dphi_ref', 'dphi_ang', 'maxRZdiff', 'nT']:
        v = info.get(k)
        print('   %-10s %s' % (k, ('%.6g' % v) if isinstance(v, float) else v))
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
