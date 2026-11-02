# -*- coding: utf-8 -*-
"""_probe_v9_blade.py —— 刀瓣场（n 刀分化）

钉住七件事：
  ① 默认**关**：R.bladeOn=false，P.NBL=3/P.BL=0/P.CN=0，三个滑条 disabled
  ② 开：P.CN=1、P.BL=0.25，滑条解禁；关回去逐项复位
  ③ 整场严格 C_n 等变：F(R_{2π/n}x) == R F(x)（1e-9 内），而 θ=π/n 时明显不等
     —— 这条同时证明「刀数恰好是 n，不是 2n 也不是 n/2」
  ④ 瓣形幅度峰恒在 k=n（n=2,3,4,5,6,8,12 全覆盖）
  ⑤ 刀数越大瓣越浅（单调），这是几何必然，不是 bug
  ⑥ 三档宽度下不越界
  ⑦ 关掉之后场回到写死的 m=3/m=2（与开启前的解析值一致）

用法：py -3.12 scripts_补充/_probe_v9_blade.py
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

HEAD = r"""
(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var btn=document.getElementById('btnBlade');
  A(!!btn,'按钮 #btnBlade 存在');

  /* ① 默认关 */
  A(E.bladeOn()===false,'★ 刀瓣场默认关（可选功能，不打开就不影响画面）');
  A(btn.textContent.indexOf('关')>=0,'按钮文字「刀瓣场 · 关」（实测「'+btn.textContent+'」）');
  A(document.getElementById('sNB').disabled,'刀数滑条默认 disabled');
  A(document.getElementById('sKT').disabled,'扭转滑条默认 disabled');
  A(document.getElementById('sBL').disabled,'瓣化幅度滑条默认 disabled');
  var p0=E.bladeP();
  out.info.off=p0;
  A(p0.NBL===3&&p0.KTZ===0&&p0.BL===0,'关时 P.NBL=3 / k_z=0 / B=0（实测 '+JSON.stringify(p0)+'）');
  A(E.P.CN===0,'关时 P.CN=0 ⟹ vz 走原来的 m=2 写死式');

  /* ⑦ 关态 vs 解析式（写死的 m=3 / m=2）逐位一致 */
  var g=E.mkGeo(1,E.R.R), o=[0,0,0], t=0.37;
  var okOff=true, worst=0;
  for(var s=0;s<6;s++){
    var x=0.3+0.17*s, y=-0.2+0.11*s, z=0.1*s-0.2;
    E.fieldAt(g,E.P,x,y,z,t,o);
    var rho=Math.sqrt(x*x+y*y), ir2=1/(x*x+y*y+E.P.EPSA*E.P.EPSA);
    var rq=rho+E.P.RC;
    var ref=Vlegacy(x,y,z,t,rho,ir2,rq);
    var d=Math.max(Math.abs(o[0]-ref[0]),Math.abs(o[1]-ref[1]),Math.abs(o[2]-ref[2]));
    if(d>worst)worst=d;
  }
  A(worst<1e-9,'★ 关态与「写死 m=3/m=2」的解析式逐位一致（最大差 '+worst.toExponential(2)+'）');
  function Vlegacy(x,y,z,t,rho,ir2,rq){
    var P=E.P, g2=g;
    var fp=E.Fpack(g2,z); var F=fp[0],Fp=fp[1],re=fp[2];
    var invF=1/F,invF2=invF*invF,sig2=P.SIG*P.SIG;
    var t1=rho-(re-0.005*P.R); t1=0.5*(t1+Math.sqrt(t1*t1+sig2));
    var t2=z-g2.ZTOP; t2=0.5*(t2+Math.sqrt(t2*t2+sig2));
    var t3=g2.ZBOT-z; t3=0.5*(t3+Math.sqrt(t3*t3+sig2));
    var vr=-rho*(1-x*x*0+y*0+F*0);  /* 占位，下面重算 */
    var rho2=x*x+y*y+P.EPSA*P.EPSA; var irr2=1/rho2;
    vr=-rho*(1-rho2*invF+z*rho2*Fp*invF2);
    vr+=P.EPS*((Math.cos(0.9*t)*(3*x*x*y-y*y*y)+Math.sin(0.9*t)*(x*x*x-3*x*y*y))*irr2)-P.KR*t1;
    var r2=x*x+y*y+z*z, dt2=P.DTANH*P.DTANH;
    var vz=2*z*(1-2*rho2*invF)+P.J*Math.exp(-r2/(P.RJ*P.RJ))*(z/Math.sqrt(z*z+dt2));
    vz+=P.EPS*z*((Math.cos(0.6*t)*(x*x-y*y)-Math.sin(0.6*t)*(2*x*y))*irr2)-P.KZ*t2+P.KZ*t3;
    var w=P.KDD*(P.OM0/(rq*Math.sqrt(rq)))+P.KRR*P.WR;
    return [vr*x/rho-w*y, vr*y/rho+w*x, vz];
  }

  /* ② 开 */
  E.setBlade(true);
  A(E.bladeOn()===true,'开：bladeOn=true');
  A(!document.getElementById('sNB').disabled,'开：刀数滑条解禁');
  A(E.P.CN===1,'开：P.CN=1 ⟹ vz 也换成 n 阶（整场严格 C_n）');
  A(Math.abs(E.P.BL-0.30)<1e-9,'开：B 默认 0.30（一开就看得见瓣）');

  /* ③ C_n 等变
     🔴 v9.25 起网页默认 EPS=0，而「刀瓣」的 n 阶项**本来就住在 ε 项里**：
        ε=0 时 bulk 内没有任何 φ 依赖（实测 C₃ 残差与半角差同量级、都 < 1e-4）
        ⟹ 这组断言在默认态必然红。本段测的是「ε 谐波族」的数学，故显式把 ε 抬回 0.055；
        ε=0 的真实后果由下面的 ③b 单独断言（留档，不许悄悄放过）。 */
  var _epsKeep=E.P.EPS; E.R.EPS=0.055; E.applySim();
  var eq=[];
  [2,3,4,5,6,8,12].forEach(function(n){
    E.setBladeN(n);                      /* 探针自身 bug：原来漏了这行，P.NBL 恒为 3 */
    var th=2*Math.PI/n, c=Math.cos(th), s2=Math.sin(th);
    var worst1=0, worst2=0;
    for(var q=0;q<5;q++){
      var x=0.35+0.21*q, y=-0.25+0.13*q, z=0.12*q-0.3;
      var a=[0,0,0], b2=[0,0,0];
      E.fieldAt(g,E.P,x,y,z,0.2,a);
      var xr=x*c-y*s2, yr=x*s2+y*c;
      E.fieldAt(g,E.P,xr,yr,z,0.2,b2);
      /* F(Rx) 应等于 R·F(x) */
      var want=[a[0]*c-a[1]*s2, a[0]*s2+a[1]*c, a[2]];
      worst1=Math.max(worst1,Math.abs(b2[0]-want[0]),Math.abs(b2[1]-want[1]),Math.abs(b2[2]-want[2]));
      /* 半角（θ=π/n）应当**不**等 —— 证明对称阶数恰好是 n */
      var th2=Math.PI/n, c2=Math.cos(th2), s3=Math.sin(th2);
      var a2=[0,0,0], b3=[0,0,0];
      E.fieldAt(g,E.P,x,y,z,0.2,a2);
      E.fieldAt(g,E.P,x*c2-y*s3,x*s3+y*c2,z,0.2,b3);
      var want2=[a2[0]*c2-a2[1]*s3, a2[0]*s3+a2[1]*c2, a2[2]];
      worst2=Math.max(worst2,Math.abs(b3[0]-want2[0]),Math.abs(b3[1]-want2[1]),Math.abs(b3[2]-want2[2]));
    }
    eq.push([n,worst1,worst2]);
    A(worst1<1e-9,'★ n='+n+'：F(R₂π/n·x) == R·F(x) 误差 '+worst1.toExponential(1)+'（严格 C_'+n+' 等变）');
    A(worst2>1e-3,'n='+n+'：θ=π/n 时不等（差 '+worst2.toExponential(1)+'）⟹ 阶数恰为 '+n+'，不是 2n');
  });
  out.info.eq=eq;
  E.setBlade(false);
  /* ③b ε 与刀瓣的耦合（v9.25 默认态的**真实后果**，必须留档）：
     ε=0 ⟹ 软壁的面瓣化 BL 只作用于贴壁薄层 ⟹ bulk 采样点上看不到 n 阶结构。 */
  E.R.EPS=0; E.applySim();
  (function(){
    var n=3, c3=Math.cos(2*Math.PI/n), s3=Math.sin(2*Math.PI/n), w1=0;
    var a=[0,0,0], b=[0,0,0], q, xx, zz;
    for(q=0;q<4;q++){
      xx=0.9+0.10*q; zz=0.55-0.08*q;
      E.fieldAt(g,E.P,xx,0.0,zz,0.2,a);
      E.fieldAt(g,E.P,xx*c3-0.0*s3, xx*s3+0.0*c3, zz,0.2,b);
      w1=Math.max(w1,Math.abs(b[0]-(a[0]*c3-a[1]*s3)),
                     Math.abs(b[1]-(a[0]*s3+a[1]*c3)),Math.abs(b[2]-a[2]));
    }
    A(w1<1e-4,'ε=0 时 bulk 的 n 阶结构消失（C₃ 残差 '+w1.toExponential(1)+' < 1e-4）⟹ 刀瓣只剩贴壁 n 棱');
  })();
  E.R.EPS=_epsKeep; E.applySim();
  A(E.P.CN===0&&Math.abs(E.P.BL)<1e-12,'关回去：P.CN=0 / B=0（可逆）');
  return out;
})()
"""

SWEEP = r"""
(function(n){
  var E=window.__egg,g=E.mkGeo(1,E.R.R),dt=E.R.dt;
  E.setBlade(true); E.setBladeN(n); E.setBladeB(E.R.BL);
  for(var i=0;i<E.R.np;i++) E.integrateP(g,E.P,i,E.seedRaw(i),6000,dt,6,0);
  var s=[],best=-1,bi=0;
  for(var k=2;k<=13;k++){var v=E.bladeSharp(k); s.push(+v.toFixed(4)); if(v>best){best=v;bi=k;}}
  return {peak:bi,val:+best.toFixed(4),spec:s, np:E.R.np};
})(%d)
"""


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_blade_%d' % cdp)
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
            return {'__exc': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:500]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(160):
        if ev('!!window.__egg && !!window.__egg.setBladeB'):
            break
        time.sleep(0.25)
    else:
        print('FAIL 页面没就绪'); return 1

    ev("""(function(){var R=window.__egg.R;R.playing=false;R.breathing=false;R.autoRot=false;
       R.manual=true;R.manualLam=1;return 1;})()""")

    st = ev(HEAD)
    ok = list(st.get('ok', [])) if isinstance(st, dict) else []
    bad = list(st.get('bad', [])) if isinstance(st, dict) else []
    if isinstance(st, dict) and 'fatal' in st:
        bad.append(st['fatal'])
    if isinstance(st, dict) and st.get('info', {}).get('off'):
        print('关态 P：', json.dumps(st['info']['off']))

    # 🔴 v9.23 起「瓣越浅」只在**关掉瓣深自动**时成立（自动档会把 B 补回来）
    if ev('!!window.__egg && !!window.__egg.setBladeAuto'):
        ev('window.__egg.setBladeAuto(false)')
    print('… 逐档扫 n（每档 N=18 颗 × 6000 步；已临时关闭瓣深自动）')
    vals = {}
    for n in (2, 3, 4, 5, 6, 8, 12):
        r = ev(SWEEP % n)
        if not isinstance(r, dict) or 'peak' not in r:
            bad.append('n=%d 扫描异常 %s' % (n, str(r)[:180])); continue
        vals[n] = r['val']
        s = ' '.join('%d:%.3f' % (k + 2, v) for k, v in enumerate(r['spec']))
        print('   n=%-2d 峰 k=%-2d (%.3f)   %s' % (n, r['peak'], r['val'], s))
        if r['peak'] == n:
            ok.append('★ n=%d：瓣形幅度峰恰在 k=%d（%.3f）' % (n, r['peak'], r['val']))
        else:
            bad.append('n=%d：峰落在 k=%d（%.3f），不是 n' % (n, r['peak'], r['val']))

    seq = [vals[n] for n in (2, 3, 4, 5, 6) if n in vals]
    if all(seq[i] > seq[i + 1] for i in range(len(seq) - 1)):
        ok.append('刀数越大瓣越浅（n=2→%.3f 递减到 n=6→%.3f）——几何必然' % (seq[0], seq[-1]))
    else:
        bad.append('瓣形幅度未随 n 单调递减：%s' % [round(v, 3) for v in seq])

    if ev('!!window.__egg && !!window.__egg.setBladeAuto'):
        ev('window.__egg.setBladeAuto(true)')

    # ⑥ 布局三档
    ev('window.__egg.setPanelOpen&&window.__egg.setPanelOpen(true)')
    for W in (758, 1000, 1300):
        call('Emulation.setDeviceMetricsOverride', {'width': W, 'height': 900,
                                                   'deviceScaleFactor': 1, 'mobile': False})
        time.sleep(0.5)
        geo = ev("""(function(){
          var pb=document.getElementById('panelBody');
          var r=pb.getBoundingClientRect();
          var bad=0, tot=0, rows=['rowNB','rowBL','rowKT'];
          for(var i=0;i<rows.length;i++){
            var e=document.getElementById(rows[i]); if(!e)continue;
            var b=e.getBoundingClientRect(); tot++;
            if(b.right>r.right+1||b.left<r.left-1) bad++;
          }
          return {bad:bad,tot:tot,sw:document.body.scrollWidth,cw:document.body.clientWidth,
                  rowW:document.getElementById('rowBL')?document.getElementById('rowBL').getBoundingClientRect().width:0};
        })()""")
        if isinstance(geo, dict) and 'bad' in geo:
            if geo['bad'] == 0 and geo['sw'] <= geo['cw'] + 1:
                ok.append('布局 %d px：三个新行都在面板内、页面无横向滚动（行宽 %.0f）' % (W, geo['rowW']))
            else:
                bad.append('布局 %d px：越界行 %d/%d，scrollWidth %d > clientWidth %d'
                           % (W, geo['bad'], geo['tot'], geo['sw'], geo['cw']))
    call('Emulation.clearDeviceMetricsOverride', {})

    print('=' * 72)
    for m in ok:
        print('  OK   ' + m)
    for m in bad:
        print('  FAIL ' + m)
    print('=' * 72)
    print('%d OK / %d FAIL' % (len(ok), len(bad)))
    ws.close(); proc.terminate(); httpd.shutdown()
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
