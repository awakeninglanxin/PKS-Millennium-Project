# -*- coding: utf-8 -*-
import functools,http.server,json,os,socket,socketserver,subprocess,threading,time,urllib.parse,urllib.request
ROOT=r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME=r"C:/Program Files/Google/Chrome/Application/chrome.exe"
def fp():
    s=socket.socket();s.bind(('127.0.0.1',0));p=s.getsockname()[1];s.close();return p
port,cdp=fp(),fp()
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
httpd=socketserver.ThreadingTCPServer(('127.0.0.1',port),h);httpd.daemon_threads=True
threading.Thread(target=httpd.serve_forever,daemon=True).start();time.sleep(0.3)
prof=os.path.join(os.environ.get('TEMP','C:/tmp'),'_dt%d'%cdp)
url='http://127.0.0.1:%d/%s?symlock=0'%(port,urllib.parse.quote('黄金极限蛋外鞘_呼吸渐变动画.html'))
proc=subprocess.Popen([CHROME,'--headless=new','--disable-gpu','--no-first-run','--mute-audio',
  '--user-data-dir='+prof,'--remote-debugging-port=%d'%cdp,'--window-size=1400,900',url],
  stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
ws_url=None
for _ in range(200):
    try:
        with urllib.request.urlopen('http://127.0.0.1:%d/json'%cdp,timeout=1) as r:
            for t in json.load(r):
                if t.get('type')=='page': ws_url=t['webSocketDebuggerUrl']
        if ws_url: break
    except Exception: pass
    time.sleep(0.2)
import websocket
ws=websocket.create_connection(ws_url,timeout=300);mid=[0]
def call(m,p=None):
    mid[0]+=1;ws.send(json.dumps({'id':mid[0],'method':m,'params':p or {}}))
    while True:
        msg=json.loads(ws.recv())
        if msg.get('id')==mid[0]: return msg
def ev(e):
    r=call('Runtime.evaluate',{'expression':e,'returnByValue':True})
    res=r.get('result',{})
    if 'exceptionDetails' in res: return {'__err':(res['exceptionDetails'].get('exception') or {}).get('description')}
    return res.get('result',{}).get('value')
for _ in range(300):
    if ev("!!(window.__egg&&window.__egg.R)"): break
    time.sleep(0.1)
ev("(function(){var R=__egg.R;R.playing=false;R.breathing=false;})()")

TEST="""(function(dt){
  var R=__egg.R; __egg.applySim(); __egg.P.DTANH=dt;   /* DTANH 在 applySim 里被硬写成 0.04*s，没有滑条 ⟹ 直接改 P（fieldAt 读的就是 P） */
  var g=__egg.mkGeo(R.manualLam,__egg.P.R), P=__egg.P, o=[0,0,0], out=[];
  var ts=[0,20.943951023931955,3.7,137.0];
  var pts=[[1.1,0.3,0.7],[2.2,0.4,-1.2],[0.5,-0.5,1.6],[3.1,1.4,0.4],[0.2,0.1,0.05]];
  for(var i=0;i<ts.length;i++){var row=[];
    for(var j=0;j<pts.length;j++){ __egg.fieldAt(g,P,pts[j][0],pts[j][1],pts[j][2],ts[i],o);
      row.push(o[0],o[1],o[2]); }
    out.push(row); }
  var mx=0; for(var k=1;k<out.length;k++) for(var q=0;q<out[0].length;q++)
    mx=Math.max(mx,Math.abs(out[0][q]-out[k][q]));
  return {dtanh:dt, steadyMaxDiff:mx, v_ref:out[0].map(function(v){return +v.toFixed(6);})};})"""
a=ev(TEST+"(0.04)")
b=ev(TEST+"(0.4)")
print('δ=0.04 ->', a)
print('δ=0.40 ->', b)
d=max(abs(x-y) for x,y in zip(a['v_ref'],b['v_ref']))
print('同一时刻、δ 变化的场差 max|Δv| = %.3e （证明 δ 是**空间**参数）'%d)
print('δ=0.4 的定常性 max|Δ| = %.3e （应仍为 0，因为 δ 不含 t）'%b['steadyMaxDiff'])
proc.terminate();httpd.shutdown()
