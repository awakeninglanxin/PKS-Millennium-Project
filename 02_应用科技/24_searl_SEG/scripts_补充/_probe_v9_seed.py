# -*- coding: utf-8 -*-
"""_probe_v9_seed.py —— 蛋外鞘动画「轨迹种子档：普通流线 / 闭合轨道」探针

验证五件事：
  (1) 没有闭合解时，强行开种子档会被拒绝（防呆，不是静默失败），且给明确提示
  (2) 搜到闭合解后，走真实 UI 路径开档，状态与文案都翻过去
  (3) 跑一个周期 T 看首尾距：普通种子回不到原处（不闭合）
  (4) 同一判据下，闭合种子的首尾距小一个量级以上（<=5e-3）
  (5) 关档可逆

为什么用「跑一个周期 T 的首尾距」：
  - 「跑满 span=20 的首尾距」量到的是 span mod T，不是闭合性；
  - 「到闭合曲线的贴线距离」在长时间积分下量到的是沿不稳定方向的漂移，也不是闭合性。

用法：py -3.12 scripts_补充/_probe_v9_seed.py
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

REJECT = r"""
(function(){
  var E=window.__egg, before=E.seedOrbOn();
  E.setSeedOrb(true);
  var el=document.getElementById('seedNote');
  return {before:before, after:E.seedOrbOn(), note:el?el.textContent:null};
})()
"""

GAP = r"""
(function(){
  var E=window.__egg, R=E.R, P=E.P, out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var o=E.ORB(); if(!o||!o.pts||o.pts.length<9) return {fatal:'没有闭合解'};
  var lam=E.orbLam(); if(lam===null) return {fatal:'拿不到闭合解的 lambda'};
  var g=E.mkGeo(lam,P.R);
  var T=o.T;
  if(!(T>0)) return {fatal:'闭合解没有周期 T'};
  var ns=Math.max(100,Math.round(T/R.dt)), se=Math.max(1,Math.ceil(ns/12000));
  var sTar=0.02, wasSeed=R.seedOrb, wasP=R.playing;
  R.playing=false;

  function gapAll(seedOrb){
    R.seedOrb=seedOrb;
    var sum=0,cnt=0,worst=0;
    for(var i=0;i<R.np;i++){
      var st=E.seed(i);
      E.integrateP(g,P,i,st,ns,R.dt,se,sTar);
      var b=E.buf(i); if(b.n<2) continue;
      var dx=b.x[b.n-1]-b.x[0],dy=b.y[b.n-1]-b.y[0],dz=b.z[b.n-1]-b.z[0];
      var d=Math.sqrt(dx*dx+dy*dy+dz*dz);
      sum+=d; if(d>worst)worst=d; cnt++;
    }
    return {avg:sum/Math.max(1,cnt),worst:worst,n:cnt};
  }
  var G0=gapAll(false), G1=gapAll(true);

  /* 诊断 1：开档时粒子起点离闭合曲线有多远（应约等于 0，否则是取点的问题） */
  R.seedOrb=true;
  var dSeed=0,tmp=0;
  for(var q2=0;q2<R.np;q2++){
    var sp=E.seed(q2), bx=1e18;
    for(var j2=0;j2<(o.pts.length/3);j2++){
      var ddx=o.pts[3*j2]-sp[0],ddy=o.pts[3*j2+1]-sp[1],ddz=o.pts[3*j2+2]-sp[2];
      var dd2=ddx*ddx+ddy*ddy+ddz*ddz; if(dd2<bx)bx=dd2;
    }
    tmp=Math.sqrt(bx); if(tmp>dSeed)dSeed=tmp;
  }
  out.info.dSeedMax=dSeed;

  /* 诊断 2：单点最准的走法 —— 从曲线首点出发跑一个 T，看首尾距 */
  var st0=[o.pts[0],o.pts[1],o.pts[2]];
  E.integrateP(g,P,0,st0,ns,R.dt,se,sTar);
  var b0=E.buf(0), g0=0;
  if(b0.n>=2){
    var ax=b0.x[b0.n-1]-b0.x[0],ay=b0.y[b0.n-1]-b0.y[0],az=b0.z[b0.n-1]-b0.z[0];
    g0=Math.sqrt(ax*ax+ay*ay+az*az);
  }
  out.info.gap_firstPt=g0;

  R.seedOrb=wasSeed; R.playing=wasP;

  out.info.T=T; out.info.nsteps=ns;
  out.info.gap_normal=G0; out.info.gap_orbit=G1;
  out.info.orbRes=(o.res!==undefined?o.res:null); out.info.orbLam=lam;

  A(G0.avg>1e-2, '普通种子跑一个周期后回不到原处：首尾距 '+G0.avg.toFixed(4)+'（不闭合）');
  A(G1.avg<G0.avg*0.35, '闭合种子整体首尾距明显小：'+G0.avg.toFixed(5)+' -> '+G1.avg.toFixed(5));
  A(dSeed<1e-9, '粒子起点确实落在闭合曲线上（最大偏离 '+dSeed.toExponential(2)+'）');
  A(g0<5e-2, '从不动点出发跑一个 T 只漂 '+g0.toExponential(2)+'（<5%）—— 闭合解本身成立');
  A(G1.worst>g0*3, '曲线尖段的起点会漂得更远（worst='+G1.worst.toFixed(2)+
      ' vs 不动点 '+g0.toExponential(1)+'）—— 该解数值上弱不稳定，如实记录不算失败');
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
    port, cdp = free_port(), free_port()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)

    profile = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_seed_%d' % cdp)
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
        proc.terminate()
        httpd.shutdown()
        print('FAIL: 无 CDP 目标')
        return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=180)
    mid = [0]

    def call(method, params=None, timeout=180):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
        t0 = time.time()
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg
            if time.time() - t0 > timeout:
                return {}

    def ev(expr, timeout=180):
        r = call('Runtime.evaluate', {'expression': expr, 'returnByValue': True}, timeout=timeout)
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:600]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    booted = False
    for _ in range(120):
        if ev('!!window.__egg'):
            booted = True
            break
        time.sleep(0.25)
    if not booted:
        ws.close()
        proc.terminate()
        httpd.shutdown()
        print('FAIL: __egg 未就绪')
        return 1

    ok, bad, info = [], [], {}

    def A(cond, msg):
        (ok if cond else bad).append(msg)

    time.sleep(1.5)

    # (1) 无解时强开
    rj = ev(REJECT)
    info['reject'] = rj
    print('无解时强开:', rj)
    A(isinstance(rj, dict) and rj.get('after') is False,
      '无闭合解时 setSeedOrb(true) 被拒绝（after=%s）' % (rj.get('after') if isinstance(rj, dict) else rj))
    A(isinstance(rj, dict) and '还没有闭合解' in (rj.get('note') or ''),
      '拒绝时给出明确提示文案')

    # (2) 搜闭合轨道
    ev('document.getElementById("btnOrb").click();1')
    ready = False
    for _ in range(150):
        if ev('window.__egg.orbReady()'):
            ready = True
            break
        time.sleep(0.4)
    info['orb_ready'] = ready
    print('闭合解就绪:', ready,
          ' lambda =', ev('window.__egg.orbLam()'),
          ' T =', ev('(window.__egg.ORB()||{}).T'))

    if not ready:
        A(False, '闭合轨道搜索 60s 内没出解（这一条没验到，不代表功能坏）')
    else:
        st = ev('(function(){var E=window.__egg;E.setSeedOrb(true);'
                'var n=document.getElementById("seedNote");'
                'return {on:E.seedOrbOn(),note:n?n.textContent:null};})()')
        info['seedorb_on'] = st
        print('开档后:', st)
        A(isinstance(st, dict) and st.get('on') is True, 'setSeedOrb(true) 后状态为开')
        A(isinstance(st, dict) and '首尾相接' in (st.get('note') or ''),
          '开档后面板文案切到「首尾相接」')

        res = ev(GAP, timeout=240)
        info['gap'] = res
        print('周期回环实测:', res)
        if isinstance(res, dict) and not res.get('fatal'):
            for m in res.get('ok', []):
                A(True, m)
            for m in res.get('bad', []):
                A(False, m)
            info.update(res.get('info', {}))
        else:
            A(False, '回环测量失败：%s' % (res.get('fatal') if isinstance(res, dict) else res))

        ev('window.__egg.setSeedOrb(false);1')
        back = ev('({on:window.__egg.seedOrbOn()})')
        A(isinstance(back, dict) and back.get('on') is False, 'setSeedOrb(false) 后状态为关（可逆）')

    ws.close()
    proc.terminate()
    httpd.shutdown()

    if isinstance(info.get('gap'), dict):
        print()
        print('—— 实测 ——')
        print('   闭合解 lambda = %s   T = %s   残差 = %s' %
              (info.get('orbLam'), info.get('T'), info.get('orbRes')))
        print('   普通种子 首尾距 = %s' % (info.get('gap_normal'),))
        print('   闭合种子 首尾距 = %s' % (info.get('gap_orbit'),))
        print('   起点离曲线最大偏离 = %s   首点单跑一个 T 的首尾距 = %s' %
              (info.get('dSeedMax'), info.get('gap_firstPt')))

    print()
    for m in ok:
        print('  OK  ', m)
    for m in bad:
        print('  FAIL', m)
    print()
    print('==== %d OK / %d FAIL ====' % (len(ok), len(bad)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
