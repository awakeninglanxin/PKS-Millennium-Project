# -*- coding: utf-8 -*-
"""_diag_mnseam.py —— 首尾闭合检查：轨迹首点与末点差多少、方位覆盖多少度、瓣尖几个"""
import functools, http.server, json, os, socket, socketserver, subprocess, threading, time
import urllib.parse, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'

JS = r"""
(async function(){
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var R=E.R; R.playing=false; R.breathing=false; R.autoRot=false;
  var wait=function(ms){return new Promise(function(r){setTimeout(r,ms);});};
  function stat(m){
    var q=E.mn();
    var tr=E.trajOf(0);
    var n=tr.length; if(n<3) return {m:m,err:'点太少 n='+n};
    var p0=tr[0], p1=tr[n-1];
    var d=Math.sqrt(Math.pow(p1[0]-p0[0],2)+Math.pow(p1[1]-p0[1],2)+Math.pow(p1[2]-p0[2],2));
    var phi=0, prev=Math.atan2(p0[1],p0[0]), maxR=-1e9,minR=1e9,peaks=0,pr=null,prd=null,arc=0;
    for(var i=1;i<n;i++){
      var a=Math.atan2(tr[i][1],tr[i][0]), da=a-prev;
      while(da> Math.PI)da-=2*Math.PI; while(da<-Math.PI)da+=2*Math.PI;
      phi+=da; prev=a;
      var rr=Math.hypot(tr[i][0],tr[i][1]);
      if(rr>maxR)maxR=rr; if(rr<minR)minR=rr;
      if(prd!==null && prd>0 && rr-pr<0) peaks++;
      prd=rr-pr; pr=rr;
      arc+=Math.sqrt(Math.pow(tr[i][0]-tr[i-1][0],2)+Math.pow(tr[i][1]-tr[i-1][1],2)
                    +Math.pow(tr[i][2]-tr[i-1][2],2));
    }
    return {m:m,ok:q.on,n:n,turns:phi/(2*Math.PI),seam:d,seamRel:d/arc,
            rhoMax:maxR,rhoMin:minR,peaks:peaks,extAt:q.extAt,span:q.span,
            p0:p0,p1:p1,phi0:Math.atan2(p0[1],p0[0]),phi1:Math.atan2(p1[1],p1[0])};
  }
  var out=[];
  for(var m=1;m<=12;m++){
    E.setMn(m);
    await wait(260);            /* 等一帧重算轨迹（applySim 之后才写 CN） */
    E.R.playing=false;
    await wait(120);
    out.push(stat(m));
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
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_ds%d' % cdp)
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
    for _ in range(400):
        w = ev("(function(){var w=document.getElementById('warm');return w?w.style.display:'';})()")
        if w in ('none', ''): break
        time.sleep(0.3)
    time.sleep(1.0)
    r = ev(JS)
    if isinstance(r, dict) and r.get('fatal'):
        print('FATAL:', r['fatal']); proc.terminate(); return
    print('%-3s %5s %8s %10s %9s %6s %6s %7s' %
          ('m', 'pts', '绕圈', '首尾缺口', '缺口/弧长', '瓣尖', 'extAt', 'ρ范围'))
    for q in r['rows']:
        if q.get('err'):
            print('%-3d %s' % (q['m'], q['err'])); continue
        print('%-3d %5d %8.4f %10.3e %9.3e %6d %6d %7s' %
              (q['m'], q['n'], q['turns'], q['seam'], q['seamRel'],
               q['peaks'], q['extAt'],
               ('%.4f~%.4f' % (q['rhoMin'], q['rhoMax']))))
        if q['m'] in (1, 4):
            print('      p0=(%.4f %.4f %.4f) p1=(%.4f %.4f %.4f) phi0=%.1f° phi1=%.1f°'
                  % (q['p0'][0],q['p0'][1],q['p0'][2],q['p1'][0],q['p1'][1],q['p1'][2],
                     q['phi0']*57.2958,q['phi1']*57.2958))
    proc.terminate()

if __name__ == '__main__':
    main()
