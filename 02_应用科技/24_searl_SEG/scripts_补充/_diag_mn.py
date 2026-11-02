# -*- coding: utf-8 -*-
"""_diag_mn.py —— 诊断 mnCalib 的 T_ρ 估计（极值间隔分布）+ J 是否真的进了场"""
import functools, http.server, json, os, socket, socketserver, subprocess, threading, time
import urllib.parse, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'

JS = r"""
(function(){
  var E=window.__egg, R=E.R, P=E.P;
  R.playing=false; R.breathing=false; R.autoRot=false;
  function setS(id,v){var e=document.getElementById(id);e.value=v;
    e.dispatchEvent(new Event('input',{bubbles:true}));}
  var out={};
  function run(tmax, tag){
    var g=E.mkGeo(R.manualLam||0,P.R);
    var st=E.seedFor(0).slice();
    var dt=Math.min(R.dt,2.2e-3), n=Math.round(tmax/dt);
    var pr=Math.sqrt(st[0]*st[0]+st[1]*st[1]), pd=null, last=-99, ext=[], t=0;
    for(var i=0;i<n;i++){
      E.rk4(g,P,st,t,dt); t+=dt;
      var rho=Math.sqrt(st[0]*st[0]+st[1]*st[1]), dr=rho-pr;
      if(pd!==null && i-last>10 && ((pd>0&&dr<=0)||(pd<0&&dr>=0))){ ext.push([+t.toFixed(4),+rho.toFixed(6)]); last=i; }
      pd=dr; pr=rho;
    }
    var gaps=[]; for(var k=2;k<ext.length;k++) gaps.push(+((ext[k][0]-ext[k-1][0])).toFixed(4));
    var gs=gaps.slice().sort(function(a,b){return a-b;});
    out[tag]={n:ext.length, J:P.J, RJ:P.RJ, OM0:P.OM0, LMOD:P.LMOD, RHOS:P.RHOS,
              rho0:+Math.sqrt(st[0]*st[0]+st[1]*st[1]).toFixed(5),
              gaps_first:gaps.slice(0,24),
              gap_med:gs.length?gs[Math.floor(gs.length/2)]:0,
              gap_min:gs.length?gs[0]:0, gap_max:gs.length?gs[gs.length-1]:0,
              ext_rho:ext.slice(0,14).map(function(q){return q[1];})};
    return out[tag];
  }
  run(24,'J1980');
  setS('sJ',0);
  out.PJ_after= P.J;
  run(24,'J0');
  setS('sJ',19.8);
  out.PJ_back= P.J;
  /* 也测 rc / sigma / 刀瓣、以及 dualFlow 关掉之前的样子 */
  setS('sRC',2.0); out.PJ= P.J; run(24,'RC2');
  setS('sRC',0);
  out.mncalib_7 = (function(){ var q=E.mnCalib(7,0); return {ok:q.ok,T:q.T,span:q.span,ext:q.ext}; })();
  return out;
})()
"""


def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h); httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start(); time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_dm%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(PAGE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1400,900',
                             '--force-device-scale-factor=1', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for tab in json.load(r):
                    if tab.get('type') == 'page':
                        ws_url = tab['webSocketDebuggerUrl']
            if ws_url: break
        except Exception: pass
        time.sleep(0.2)
    import websocket
    ws = websocket.create_connection(ws_url, timeout=600); mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]: return msg

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': (res['exceptionDetails'].get('exception') or {}).get('description')}
        return res.get('result', {}).get('value')

    for _ in range(400):
        if ev("!!(window.__egg && window.__egg.R && window.__egg.mn)"): break
        time.sleep(0.15)
    for _ in range(300):
        w = ev("(function(){var w=document.getElementById('warm');return w?w.style.display:'';})()")
        if w in ('none', ''): break
        time.sleep(0.3)
    time.sleep(0.8)
    r = ev(JS)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    proc.terminate()


if __name__ == '__main__':
    main()
