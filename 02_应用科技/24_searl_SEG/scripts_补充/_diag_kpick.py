# -*- coding: utf-8 -*-
"""_diag_kpick.py —— 锁相档 k=1..5 逐档实测（每次最多三轮重挑，等久一点）

判据只有两个，都是实测：
  · ORB.turns        —— 页面自称的绕轴圈数
  · 曲线 pts 累计极角 / 2π —— 几何上真的绕了几圈
"""
import functools, http.server, json, os, socket, socketserver, subprocess, threading, time, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"


def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


JS = r"""
(function(){
  var E=window.__egg, o=E.ORB();
  var out={LKK:E.lockK(), OM0:+E.P.OM0.toFixed(4), OML:+E.OML().toFixed(4), empty:!(o&&o.pts)};
  if(out.empty) return out;
  var p=o.pts,n=p.length/3,acc=0,prev=null;
  for(var i=0;i<n;i++){
    var a=Math.atan2(p[3*i+1],p[3*i]);
    if(prev!==null){var d=a-prev;while(d>Math.PI)d-=2*Math.PI;while(d<-Math.PI)d+=2*Math.PI;acc+=d;}
    prev=a;
  }
  out.turns=o.turns; out.geo=acc/(2*Math.PI); out.N=o.N; out.T=+o.T.toFixed(3);
  out.res=o.res; out.npts=n; out.kRing=o.kRing;
  out.nAll=(E.orbAll()||[]).length;
  out.h=(document.getElementById('hLockK')||{}).innerText||'';
  return out;
})()
"""


def session():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    hd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    hd.daemon_threads = True
    threading.Thread(target=hd.serve_forever, daemon=True).start()
    time.sleep(.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_kpick_%d' % cdp)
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
        ev("window.__egg.P.breathing=false;true")
        time.sleep(1.0)
        print('%4s %7s %7s %7s %7s %7s %6s %5s  %s'
              % ('k', 'Ω₀', 'turns', 'geo圈', 'N', 'T', '解数', 'res', '面板判定'))
        for k in (1, 2, 3, 4, 5):
            ev("window.__egg.setLockK(%d);true" % k)
            t0 = time.time()
            # 最多三轮重挑；每轮 solveBothHalves 3~20 s ⟹ 等到「Ω₀ 连续两秒不动」就算稳
            last = None; stable = 0
            while time.time() - t0 < 95:
                time.sleep(2.0)
                cur = ev('+window.__egg.P.OM0.toFixed(4)')
                if cur == last:
                    stable += 1
                    if stable >= 3: break
                else:
                    stable = 0; last = cur
            r = ev(JS) or {}
            h = (r.get('h') or '').replace('\n', ' ')[:52]
            print('%4d %7s %7s %7s %7s %7s %6s %5.1e  %s'
                  % (k, r.get('OM0'), r.get('turns') and round(r['turns'], 4),
                     r.get('geo') and round(r['geo'], 4), r.get('N'), r.get('T'),
                     r.get('nAll'), r.get('res') or 0, h))
    finally:
        try: w.close()
        except Exception: pass
        pr.terminate()
        try: hd.shutdown()
        except Exception: pass
