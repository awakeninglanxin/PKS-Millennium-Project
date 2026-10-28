# -*- coding: utf-8 -*-
"""归因实验【方法范例】：怀疑某块渲染现象是哪个对象造成的，就把它 visible=false 再导一张。

⚠️ 2026-10-12 更正：本脚本【首次运行时的结论已作废】。
   当时判定「腰际浅盘 = 两个双面半透明锥面自身的透光叠加，不是 bug」——
   该结论基于【画错的锥形】：两个 CylinderGeometry 的 radiusTop/radiusBottom 整对写反，
   画出的是「中间最粗、两端收尖」的纺锤形。真实原因是：两半在 y=0 处各自留下
   半径 rTop 的开口圆边，两个圆环重叠渲染成亮环。锥形改正为「顶点在原点」后亮环自然消失。
   ⇒ 本脚本保留，仅作「逐个 visible=false 做差分」的**方法范例**；
     形状判据一律以 probe_3d.py 回归 D（逐点验 ρ² = Y²·tan²θ）为准。
   注：shots/blend_*.png 三张已删除（拍摄于错误的锥形下，留着会误导）。
"""
import base64, json, os, subprocess, sys, time, urllib.parse
import requests, websocket
HERE = os.path.dirname(os.path.abspath(__file__))
ARCH = os.path.join(HERE, "蛋形对比_六公式vsPreston_双锥斜切")
PAGE = "蛋形双锥斜切_3D交互对照.html"
SHOTS = os.path.join(HERE, "_shots")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
SRV_PORT, CDP_PORT = 8779, 9335
UDD = os.path.join(os.environ.get("TEMP", "/tmp"), "cdp_egg3d_profile3")
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(SRV_PORT), "--bind", "127.0.0.1"],
                       cwd=ARCH, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
chrome = None
try:
    url = f"http://127.0.0.1:{SRV_PORT}/" + urllib.parse.quote(PAGE)
    for _ in range(60):
        try:
            if requests.get(url, timeout=1).status_code == 200: break
        except Exception: pass
        time.sleep(0.25)
    import shutil; shutil.rmtree(UDD, ignore_errors=True)
    chrome = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={CDP_PORT}",
        f"--user-data-dir={UDD}", "--no-first-run", "--no-default-browser-check",
        "--window-size=1500,1400", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        try: requests.get(f"http://127.0.0.1:{CDP_PORT}/json/version", timeout=1); break
        except Exception: time.sleep(0.25)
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
    os.makedirs(SHOTS, exist_ok=True)
    def dump(tag):
        ev("try{window.__redraw&&window.__redraw()}catch(e){}")
        time.sleep(0.8)
        d = ev("(function(){var c=window.__S2.renderer.domElement;return c.toDataURL('image/png');})()")
        p = os.path.join(SHOTS, "blend_%s.png" % tag)
        open(p, "wb").write(base64.b64decode(d.split(",", 1)[1]))
        print("  ->", os.path.basename(p))
        return p
    # 切到 v2 并设成双曲线
    ev("document.querySelector('#tabs button[data-v=\"v2\"]').click()"); time.sleep(1.2)
    ev("document.getElementById('pHyp').click()"); time.sleep(1.0)
    print("A. 原样"); dump("A_原样")
    print("B. 隐藏绿色切平面")
    ev("""(function(){var S=window.__S2;
      S.scene.children.forEach(function(o){
        if(o.geometry && o.geometry.type==='PlaneGeometry'){ o.visible=false; }
      });})()""")
    dump("B_无平面")
    print("C. 恢复平面，改为隐藏上锥面")
    ev("""(function(){var S=window.__S2;
      S.scene.children.forEach(function(o){
        if(o.geometry && o.geometry.type==='PlaneGeometry'){ o.visible=true; }
        if(o.isGroup && o.children.length===2) o.children[0].visible=false;
      });})()""")
    dump("C_无上锥")
    ws.close()
finally:
    for nm, pr in (("chrome", chrome), ("http", srv)):
        if pr and pr.poll() is None:
            try: pr.terminate(); pr.wait(timeout=6)
            except Exception:
                try: pr.kill()
                except Exception: pass
