# -*- coding: utf-8 -*-
"""列出 V2 场景里的所有对象，确认腰际浅盘不是多余网格"""
import json, os, subprocess, sys, time, urllib.parse, socket
import requests, websocket
HERE = os.path.dirname(os.path.abspath(__file__))
ARCH = os.path.join(HERE, "蛋形对比_六公式vsPreston_双锥斜切")
PAGE = "蛋形双锥斜切_3D交互对照.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
SRV_PORT, CDP_PORT = 8778, 9334
UDD = os.path.join(os.environ.get("TEMP", "/tmp"), "cdp_egg3d_profile2")

def wait(p, url, n=60):
    for _ in range(n):
        try:
            if requests.get(url, timeout=1).status_code == 200: return True
        except Exception: pass
        time.sleep(0.25)
    return False

srv = subprocess.Popen([sys.executable, "-m", "http.server", str(SRV_PORT), "--bind", "127.0.0.1"],
                       cwd=ARCH, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
chrome = None
try:
    url = f"http://127.0.0.1:{SRV_PORT}/" + urllib.parse.quote(PAGE)
    assert wait(0, url), "http 服务没起来"
    import shutil
    shutil.rmtree(UDD, ignore_errors=True)
    chrome = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={CDP_PORT}",
        f"--user-data-dir={UDD}", "--no-first-run", "--no-default-browser-check",
        "--window-size=1500,1400", "about:blank"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ok = False
    for _ in range(60):
        try:
            requests.get(f"http://127.0.0.1:{CDP_PORT}/json/version", timeout=1); ok = True; break
        except Exception: time.sleep(0.25)
    assert ok, "Chrome 没起来"
    tgt = next(t for t in requests.get(f"http://127.0.0.1:{CDP_PORT}/json", timeout=3).json() if t["type"] == "page")
    ws = websocket.create_connection(tgt["webSocketDebuggerUrl"], timeout=30, suppress_origin=True, max_size=64*1024*1024)
    i = [0]
    def send(m, **p):
        i[0] += 1; mid = i[0]
        ws.send(json.dumps({"id": mid, "method": m, "params": p}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get("id") == mid: return msg.get("result", {})
    def ev(e):
        r = send("Runtime.evaluate", expression=e, returnByValue=True, awaitPromise=True)
        if r.get("exceptionDetails"): raise RuntimeError(json.dumps(r["exceptionDetails"])[:300])
        return r.get("result", {}).get("value")
    send("Page.enable"); send("Runtime.enable"); send("Page.navigate", url=url)
    for _ in range(80):
        time.sleep(0.25)
        if ev("document.readyState") == "complete": break
    time.sleep(2.5)
    out = ev("""
    (function(){
      function describe(o){
        var g = o.geometry ? o.geometry.type : '-';
        var p = '';
        if(o.geometry && o.geometry.parameters) {
          var q = o.geometry.parameters;
          p = JSON.stringify({rt:q.radiusTop, rb:q.radiusBottom, h:q.height, w:q.width,
                              oe:q.openEnded, rs:q.radialSegments});
        }
        var m = o.material ? (o.material.type + ' op=' + o.material.opacity + ' dw=' + o.material.depthWrite +
                              ' col=' + (o.material.color? '#'+o.material.color.getHexString():'-')) : '-';
        return {type:o.type, geo:g, params:p, mat:m,
                pos:[+o.position.x.toFixed(3),+o.position.y.toFixed(3),+o.position.z.toFixed(3)]};
      }
      var out = {V1:null, V2:null};
      ['v1','v2'].forEach(function(v){
        document.querySelector('#tabs button[data-v="'+v+'"]').click();
      });
      return {note:'切换到各视图后由外部逐个读取', count: 0};
    })()
    """)
    for vid, stag in (("v1", "stage1"), ("v2", "stage2")):
        ev("document.querySelector('#tabs button[data-v=\"%s\"]').click()" % vid)
        time.sleep(1.2)
        ev("try{window.__redraw&&window.__redraw()}catch(e){}")
        time.sleep(0.8)
        got = ev("""
        (function(){
          function describe(o){
            var g = o.geometry ? o.geometry.type : '-';
            var p = '';
            if(o.geometry && o.geometry.parameters){
              var q = o.geometry.parameters;
              p = JSON.stringify({rt:q.radiusTop, rb:q.radiusBottom, h:q.height,
                                  w:q.width, oe:q.openEnded, rs:q.radialSegments,
                                  pts:(q.pts?q.pts.length:undefined)});
            }
            var m = o.material ? (o.material.type+' op='+o.material.opacity+' dw='+o.material.depthWrite
                                 +' col='+(o.material.color?'#'+o.material.color.getHexString():'-')) : '-';
            return {type:o.type, geo:g, params:p, mat:m};
          }
          var st = document.getElementById('%s');
          var cv = st ? st.querySelector('canvas') : null;
          if(!cv) return {err:'no canvas'};
          var S = (st.id==='stage1') ? window.__S1 : window.__S2;
          if(!S) return {err:'no S'};
          var kids = S.scene.children.map(function(o){
            var r = describe(o);
            if(o.children && o.children.length) r.kids = o.children.length;
            if(o.isGroup) r.sub = o.children.slice(0,8).map(describe);
            return r;
          });
          return {n:kids.length, children:kids};
        })()
        """ % stag)
        print("=== %s ===" % vid)
        print(json.dumps(got, ensure_ascii=False, indent=1))
    ws.close()
finally:
    for nm, pr in (("chrome", chrome), ("http", srv)):
        if pr and pr.poll() is None:
            try: pr.terminate(); pr.wait(timeout=6)
            except Exception:
                try: pr.kill()
                except Exception: pass
