# -*- coding: utf-8 -*-
"""_diag_mn04.py —— 复现老师截图那组参数（R=0.04, J=0, rc=0, σ=1），看 m 芒到底画了几个瓣"""
import functools, http.server, json, os, socket, socketserver, subprocess, threading, time
import urllib.parse, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'

JS = r"""
(async function(){
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var R=E.R; R.breathing=false; R.autoRot=false;
  var wait=function(ms){return new Promise(function(r){setTimeout(r,ms);});};
  function setS(id,v){var e=document.getElementById(id);if(!e)return false;
    e.value=v; e.dispatchEvent(new Event('input',{bubbles:true})); return true;}
  /* 老师截图那组：外鞘半径 0.04、J=0、rc=0、单粒子 */
  setS('sR',0.04); setS('sJ',0); setS('sRC',0); setS('sNP',1);
  await wait(900);
  var base={R:R.R,J:R.J,RC:R.RC,np:R.np,span:R.span,om:R.OM0};
  function stat(tag){
    var q=E.mn(), tr=E.trajOf(0), n=tr.length;
    if(n<3) return {tag:tag,err:'点太少 n='+n,mn:m};
    var p0=tr[0],p1=tr[n-1];
    var d=Math.hypot(p1[0]-p0[0],p1[1]-p0[1],p1[2]-p0[2]);
    var phi=0,prev=Math.atan2(p0[1],p0[0]),mx=-1e9,mn=1e9,peaks=0,pr=null,prd=null,arc=0;
    for(var i=1;i<n;i++){
      var a=Math.atan2(tr[i][1],tr[i][0]),da=a-prev;
      while(da>Math.PI)da-=2*Math.PI; while(da<-Math.PI)da+=2*Math.PI;
      phi+=da; prev=a;
      var rr=Math.hypot(tr[i][0],tr[i][1]);
      if(rr>mx)mx=rr; if(rr<mn)mn=rr;
      if(prd!==null&&prd>0&&rr-pr<0)peaks++;
      prd=rr-pr; pr=rr;
      arc+=Math.hypot(tr[i][0]-tr[i-1][0],tr[i][1]-tr[i-1][1],tr[i][2]-tr[i-1][2]);
    }
    return {tag:tag,m:q.m,on:q.on,pts:n,turns:phi/(2*Math.PI),seam:d,arc:arc,
            rhoMin:mn,rhoMax:mx,peaks:peaks,extAt:q.extAt,span:q.span,om:q.panelOm};
  }
  var out=[{base:base}];
  for(var m=1;m<=12;m++){
    E.setMn(m);
    await wait(1200);                  /* 充分等重算 */
    out.push(stat('m'+m));
  }
  E.setMn(0);
  return {rows:out};
})()
"""

def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

def main():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h); httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start(); time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_d04%d' % cdp)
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
                    if tab.get('type') == 'page': ws_url = tab['webSocketDebuggerUrl']
            if ws_url: break
        except Exception: pass
        time.sleep(0.2)
    import websocket
    ws = websocket.create_connection(ws_url, timeout=900); mid = [0]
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
    for _ in range(400):
        w = ev("(function(){var w=document.getElementById('warm');return w?w.style.display:'';})()")
        if w in ('none', ''): break
        time.sleep(0.3)
    time.sleep(1.2)
    r = ev(JS)
    if isinstance(r, dict) and r.get('fatal'):
        print('FATAL:', r['fatal']); proc.terminate(); return
    print('基准:', json.dumps(r['rows'][0]['base'], ensure_ascii=False))
    print('%-4s %4s %5s %8s %9s %7s %6s %6s %8s' %
          ('档', 'pts', 'on', '绕圈', '首尾缺口', '瓣尖', 'extAt', 'τ', 'ρ范围'))
    for q in r['rows'][1:]:
        if q.get('err'):
            print('%-4s %s' % (q.get('tag'), q['err'])); continue
        print('%-4s %4d %5s %8.4f %9.3e %7d %6d %6.2f %8s' %
              (q['tag'], q['pts'], q['on'], q['turns'], q['seam'], q['peaks'], q['extAt'],
               q['span'], '%.4f~%.4f' % (q['rhoMin'], q['rhoMax'])))
    proc.terminate()

if __name__ == '__main__':
    main()
