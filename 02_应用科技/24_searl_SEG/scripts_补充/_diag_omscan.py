# -*- coding: utf-8 -*-
"""_diag_omscan.py —— 扫 Ω₀，量「实测绕轴圈数」与「能不能解出闭合轨道」

为什么扫：k=3 那档（Ω₀≈21.6）解不出闭合解，而 k=1(7.2)/k=2(14.4) 都正常。
需要区分两件事：
  · 物理上不存在（Ω₀ 大 ⟹ 环向太快、扰动 m=3 打散一切闭合）
  · 只是 searchClosureAt 的种子域（3 半径 × 8 方位）够不到

顺带量 turns 对 Ω₀ 是否严格线性 —— 决定校正用「比例」还是别的。
"""
import functools, http.server, json, os, socket, socketserver, subprocess, threading, time, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"


def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


JS_SET = r"""
(function(om){
  var E=window.__egg;
  E.P.breathing=false;                      /* 锁 λ，排除呼吸漂移 */
  return true;
})(%f)
"""

JS_RUN = r"""
(function(om){
  var E=window.__egg;
  E.P.OM0=om; E.R.OM0=om;
  var t0=performance.now();
  var n=0;
  try{ n=E.solveBothHalves(); }catch(e){ return {err:String(e).slice(0,120), om:om}; }
  var ms=performance.now()-t0;
  var up=E.orbList()||[], dn=E.orbListDn()||[];
  function f(o){ return {N:o.N, k:o.kRing, turns:o.turns&&+o.turns.toFixed(4),
                         rho:o.rho&&+o.rho.toFixed(3), res:o.res&&+o.res.toExponential(1)}; }
  /* 选中的那条（finishBothHalves 会设 ORB） */
  var o=E.ORB();
  return {om:om, ms:Math.round(ms), n:n, up:up.map(f), dn:dn.map(f),
          sel: o?{turns:+o.turns.toFixed(4), k:o.kRing, N:o.N, rho:+o.rho.toFixed(3),
                  T:+o.T.toFixed(3), res:+o.res.toExponential(1)}:null,
          OML:+E.OML().toFixed(4)};
})(%f)
"""


def session():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    hd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    hd.daemon_threads = True
    threading.Thread(target=hd.serve_forever, daemon=True).start()
    time.sleep(.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_omscan_%d' % cdp)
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
    w = websocket.create_connection(ws, timeout=600)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        w.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(w.recv())
            if r.get('id') == mid[0]:
                return r

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'timeout': 600000})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:300]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(200):
        if ev('!!window.__egg'): break
        time.sleep(.25)
    return w, pr, hd, ev


if __name__ == '__main__':
    w, pr, hd, ev = session()
    try:
        ev("window.__egg.P.breathing=false;window.__egg.setLockK(1);true")
        time.sleep(2.0)
        base = ev('window.__egg.OML()')
        print('初始 OML(Ω₀*, 单环) = %r' % base)
        print()
        print('%8s %6s %5s %8s %8s %8s  %s' % ('Ω₀', 'ms', 'n解', '选中turns', 'kRing', 'ρ', '上半解的 turns 列表'))
        for om in (7.2, 10.8, 14.4, 18.0, 21.6, 25.2, 28.8, 36.0):
            r = ev(JS_RUN % om) or {}
            if r.get('__err'):
                print('%8.1f  ERR %s' % (om, r['__err'][:100])); continue
            sel = r.get('sel') or {}
            ups = ' '.join('%s' % (u.get('turns'),) for u in (r.get('up') or []))
            print('%8.1f %6s %5s %8s %8s %8s  %s'
                  % (om, r.get('ms'), r.get('n'), sel.get('turns'), sel.get('k'),
                     sel.get('rho'), ups[:90]))
    finally:
        try: w.close()
        except Exception: pass
        pr.terminate()
        try: hd.shutdown()
        except Exception: pass
