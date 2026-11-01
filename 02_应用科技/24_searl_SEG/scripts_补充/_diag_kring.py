# -*- coding: utf-8 -*-
"""_diag_kring.py —— 诊断「k 已经=3，但黄色闭合线只显示 1 圈」

不猜，只量三件事：
  ① ORB.turns（页面自称的绕轴圈数）、ORB.N（映射阶数）、ORB.T（周期）
  ② 曲线 pts 的**累计极角** / 2π = 几何上真的绕了几圈（带符号）
  ③ 解算前后 P.OM0 / OML（Ω₀*）是否跟着 k 变

用法：py -3.12 scripts_补充/_diag_kring.py
"""
import functools, http.server, json, os, socket, socketserver, subprocess, threading, time, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"


def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


JS_ORB = r"""
(function(){
  var E=window.__egg, o=E.ORB();
  var st={LKK:E.lockK(), OM0:E.P.OM0, OML:E.OML(), angm:E.angmOn(), mirror:E.mirrorOn()};
  if(!o||!o.pts) return {empty:true, st:st};
  var p=o.pts, n=p.length/3, acc=0, prev=null, zmin=1e9, zmax=-1e9;
  for(var i=0;i<n;i++){
    var x=p[3*i], y=p[3*i+1], z=p[3*i+2];
    var a=Math.atan2(y,x);
    if(prev!==null){ var d=a-prev; while(d>Math.PI)d-=2*Math.PI; while(d<-Math.PI)d+=2*Math.PI; acc+=d; }
    prev=a; if(z<zmin)zmin=z; if(z>zmax)zmax=z;
  }
  return {empty:false, N:o.N, turns:o.turns, turnsMap:o.turnsMap, turnsFlow:o.turnsFlow,
          kRing:o.kRing, T:o.T, res:o.res, npts:n, geoPhi:acc/(2*Math.PI),
          rho:o.rho, zsec:o.zsec, zmin:zmin, zmax:zmax,
          lam:o.lam, omSingle:o.omSingle, I:o.I, L:o.L, st:st};
})()
"""

JS_LISTS = r"""
(function(){
  var E=window.__egg;
  function f(o){ return {N:o.N,k:o.kRing,turns:o.turns&&+o.turns.toFixed(4),
                         rho:o.rho&&+o.rho.toFixed(4),res:o.res&&+o.res.toExponential(2)}; }
  var up=E.orbList()||[], dn=E.orbListDn()||[];
  return {up:up.map(function(p){return f(p.orb||p);}),
          dn:dn.map(function(p){return f(p.orb||p);}),
          om0:E.P.OM0, OML:E.OML()};
})()
"""


def session():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    hd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    hd.daemon_threads = True
    threading.Thread(target=hd.serve_forever, daemon=True).start()
    time.sleep(.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_diag_k_%d' % cdp)
    pr = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                           '--mute-audio', '--user-data-dir=' + prof,
                           '--remote-debugging-port=%d' % cdp, '--window-size=1400,900',
                           'http://127.0.0.1:%d/%s' % (port, PAGE)],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws = None
    for _ in range(160):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for t in json.load(r):
                    if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                        ws = t['webSocketDebuggerUrl']
            if ws: break
        except Exception:
            pass
        time.sleep(.25)
    import websocket
    w = websocket.create_connection(ws, timeout=400)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        w.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(w.recv())
            if r.get('id') == mid[0]:
                return r

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'timeout': 180000})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:300]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(200):
        if ev('!!window.__egg'): break
        time.sleep(.25)
    return w, pr, hd, ev


def show(tag, o):
    print('  %-10s LKK=%-4s OM0=%-8s OML=%-8s angm=%s mirror=%s'
          % (tag, o.get('st', {}).get('LKK'), round(o.get('st', {}).get('OM0') or 0, 4),
             round(o.get('st', {}).get('OML') or 0, 4),
             o.get('st', {}).get('angm'), o.get('st', {}).get('mirror')))
    if o.get('empty'):
        print('             ORB 为空'); return
    print('             ORB: N=%s  turns=%s (map=%s, flow=%s)  kRing=%s  T=%.3f  res=%.2e'
          % (o['N'], o['turns'] and round(o['turns'], 4), o['turnsMap'] and round(o['turnsMap'], 4),
             o['turnsFlow'] and round(o['turnsFlow'], 4), o['kRing'], o['T'], o['res']))
    print('             曲线 pts: n=%d  累计极角/2π = %.4f 圈（带符号）  ρ=%.4f  z∈[%.3f,%.3f]'
          % (o['npts'], o['geoPhi'], o['rho'], o['zmin'], o['zmax']))
    print('             omSingle=%s  I=%s  L=%s'
          % (o['omSingle'] and round(o['omSingle'], 4),
             o['I'] and round(o['I'], 4), o['L'] and round(o['L'], 4)))


if __name__ == '__main__':
    w, pr, hd, ev = session()
    try:
        # 关自动曝光伺服与等密，避免读数被改
        ev("window.__egg.P.breathing=false;true")
        time.sleep(1.0)
        print('=== ① 默认档（k=1）===')
        for _ in range(60):
            if ev('window.__egg.orbReady&&window.__egg.orbReady()'): break
            time.sleep(.5)
        time.sleep(2.0)
        show('k=1', ev(JS_ORB) or {})
        print('  列表:', json.dumps(ev(JS_LISTS), ensure_ascii=False)[:400])

        for k in (2, 3, 4):
            print()
            print('=== ② 点「%d 环 k=%d」并等解算 ===' % (k, k))
            ev("document.getElementById('btnL%d').click();true" % k)
            time.sleep(14.0)          # solveBothHalves 约 1~3 s，多等保险
            show('k=%d' % k, ev(JS_ORB) or {})
            print('  列表:', json.dumps(ev(JS_LISTS), ensure_ascii=False)[:400])
    finally:
        try: w.close()
        except Exception: pass
        pr.terminate()
        try: hd.shutdown()
        except Exception: pass
