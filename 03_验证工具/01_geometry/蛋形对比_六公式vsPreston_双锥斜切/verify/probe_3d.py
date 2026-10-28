# -*- coding: utf-8 -*-
"""
_probe_3d.py -- 对「蛋形双锥斜切_3D交互对照.html」做真机实测
================================================================
做什么：
  1) 在归档目录起静态 http 服务（相对路径 figs/ lib/ 才能解析）
  2) 起 headless Chrome（★ 不加 --disable-gpu，否则 swiftshader 软渲染极慢）
  3) CDP 连上 → 读 __probe() → 逐个 tab 切换 → 真截图
  4) 自己记 PID，收尾只杀自己起的进程（★ 绝不 taskkill /IM chrome.exe 一锅端）

产物：_shots/ 下的 png + 屏幕上的 JSON 报告
"""
import base64, json, os, subprocess, sys, time, urllib.parse, socket

import requests
import websocket  # websocket-client

# ---------------------------------------------------------------- 配置
HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = "蛋形双锥斜切_3D交互对照.html"
# ★ 本脚本归档在 <归档目录>/verify/ 下，自己找到归档根（也兼容放在上级目录运行的旧位置）
ARCH = HERE if os.path.isfile(os.path.join(HERE, PAGE)) else os.path.dirname(HERE)
SHOTS = os.path.join(HERE, "shots")

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PY = sys.executable
SRV_PORT = 8777
CDP_PORT = 9333
UDD = os.path.join(os.environ.get("TEMP", "/tmp"), "cdp_egg3d_profile")


def free_port(p):
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", p)); return True
    except OSError:
        return False
    finally:
        s.close()


# ---------------------------------------------------------------- CDP 小客户端
class CDP:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, timeout=30,
                                              suppress_origin=True,
                                              max_size=64 * 1024 * 1024)
        self.i = 0

    def send(self, method, **params):
        self.i += 1
        mid = self.i
        self.ws.send(json.dumps({"id": mid, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(method + " -> " + json.dumps(msg["error"], ensure_ascii=False))
                return msg.get("result", {})
            # 其余事件丢弃

    def evaluate(self, expr):
        r = self.send("Runtime.evaluate", expression=expr,
                      returnByValue=True, awaitPromise=True)
        if r.get("exceptionDetails"):
            raise RuntimeError("JS 异常: " + json.dumps(r["exceptionDetails"], ensure_ascii=False)[:400])
        return r.get("result", {}).get("value")

    def shot(self, path, clip=None, scale=1):
        p = {"format": "png"}
        if clip:
            p["clip"] = {"x": clip["x"], "y": clip["y"],
                         "width": clip["width"], "height": clip["height"], "scale": scale}
        else:
            p["captureBeyondViewport"] = True
        r = self.send("Page.captureScreenshot", **p)
        with open(path, "wb") as f:
            f.write(base64.b64decode(r["data"]))
        return os.path.getsize(path)

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


def main():
    os.makedirs(SHOTS, exist_ok=True)
    if not os.path.isdir(ARCH):
        print("!! 归档目录不存在:", ARCH); return 1
    if not os.path.isfile(os.path.join(ARCH, PAGE)):
        print("!! 页面不存在:", PAGE); return 1

    for p in (SRV_PORT, CDP_PORT):
        if not free_port(p):
            print("!! 端口被占:", p); return 1

    srv = chrome = None
    try:
        # ---------- 1) 静态服务 ----------
        srv = subprocess.Popen([PY, "-m", "http.server", str(SRV_PORT), "--bind", "127.0.0.1"],
                               cwd=ARCH, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        url = f"http://127.0.0.1:{SRV_PORT}/" + urllib.parse.quote(PAGE)
        for _ in range(40):
            try:
                if requests.get(url, timeout=1).status_code == 200:
                    break
            except Exception:
                pass
            time.sleep(0.25)
        else:
            print("!! http 服务没起来"); return 1
        print("[1/5] 静态服务 OK  srv_pid=%d  %s" % (srv.pid, url))

        # ---------- 2) headless Chrome ----------
        if os.path.isdir(UDD):
            import shutil
            shutil.rmtree(UDD, ignore_errors=True)
        chrome = subprocess.Popen([
            CHROME, "--headless=new",
            f"--remote-debugging-port={CDP_PORT}",
            f"--user-data-dir={UDD}",
            "--no-first-run", "--no-default-browser-check",
            "--disable-extensions", "--hide-scrollbars",
            "--window-size=1500,1200",
            "about:blank",
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        ver = None
        for _ in range(60):
            try:
                ver = requests.get(f"http://127.0.0.1:{CDP_PORT}/json/version", timeout=1).json()
                break
            except Exception:
                time.sleep(0.25)
        if not ver:
            print("!! Chrome DevTools 没起来"); return 1
        print("[2/5] Chrome OK  chrome_pid=%d  %s" % (chrome.pid, ver.get("Browser", "?")))

        # ---------- 3) 找 tab 并连 ----------
        tabs = requests.get(f"http://127.0.0.1:{CDP_PORT}/json", timeout=3).json()
        tgt = next((t for t in tabs if t.get("type") == "page"), None)
        if not tgt:
            print("!! 没有 page target"); return 1
        cdp = CDP(tgt["webSocketDebuggerUrl"])
        cdp.send("Page.enable")
        cdp.send("Runtime.enable")
        cdp.send("Page.navigate", url=url)

        # 等 load
        for _ in range(80):
            time.sleep(0.25)
            if cdp.evaluate("document.readyState") == "complete":
                break
        time.sleep(2.0)   # 给 three/OrbitControls 和首帧留时间

        # ---------- 4) 探针 ----------
        pr = cdp.evaluate("(function(){try{return window.__probe();}catch(e){return {err:String(e)}}})()")
        print("[3/5] __probe() =")
        print(json.dumps(pr, ensure_ascii=False, indent=2))

        errs = cdp.evaluate("(function(){return {fatalText:(document.getElementById('fatal')||{}).textContent||''};})()")
        print("[3/5] fatal 框内容 =", repr(errs.get("fatalText", "")))

        # 两画布是否有非空白像素（真画了东西）
        ink = cdp.evaluate("""
        (function(){
          function ink(id){
            var cv=document.querySelector('#'+id+' canvas'); if(!cv) return null;
            try{
              var c=document.createElement('canvas'); c.width=cv.width; c.height=cv.height;
              var g=c.getContext('2d'); g.drawImage(cv,0,0);
              var d=g.getImageData(0,0,cv.width,cv.height).data, n=0;
              for(var i=0;i<d.length;i+=4*97){ if(d[i]<240||d[i+1]<240||d[i+2]<240) n++; }
              return {sampled:Math.floor(d.length/(4*97)), nonwhite:n};
            }catch(e){ return {err:String(e)}; }
          }
          return {stage1:ink('stage1'), stage2:ink('stage2')};
        })()
        """)
        print("[3/5] 画布着色抽样 =", json.dumps(ink, ensure_ascii=False))

        # ---------- 5) 逐 tab 截图 ----------
        os.makedirs(SHOTS, exist_ok=True)
        plan = [("v1", "Ⅰ_超双曲锥斜切蛋形", "stage1"),
                ("v2", "Ⅱ_直圆锥三种曲线", "stage2"),
                ("v3", "Ⅲ_六公式vsPreston", None),
                ("v4", "Ⅳ_结论与数据", None)]

        report = []
        for vid, name, stage in plan:
            cdp.evaluate("document.querySelector('#tabs button[data-v=\"%s\"]').click()" % vid)
            time.sleep(1.2)
            cdp.evaluate("try{window.__redraw&&window.__redraw()}catch(e){}")
            time.sleep(1.2)

            # 画布特写
            if stage:
                rc = cdp.evaluate("""
                (function(){var e=document.getElementById('%s');if(!e)return null;
                 var r=e.getBoundingClientRect();
                 return {x:r.x+window.scrollX,y:r.y+window.scrollY,width:r.width,height:r.height};})()
                """ % stage)
                if rc and rc["width"] > 5:
                    p = os.path.join(SHOTS, f"{vid}_{name}_canvas.png")
                    sz = cdp.shot(p, clip=rc, scale=2)
                    report.append((vid, name, "canvas %.0fx%.0f" % (rc["width"], rc["height"]), sz))

            # 整页
            p2 = os.path.join(SHOTS, f"{vid}_{name}_full.png")
            sz2 = cdp.shot(p2)
            report.append((vid, name, "fullpage", sz2))

        print("[4/5] 截图:")
        for r in report:
            print("   %-4s %-22s %-22s %9d B" % r)

        # 顺便测一下 tab 切换后 canvas 是否被压成 1px
        dims = cdp.evaluate("""
        (function(){
          var out={};
          ['stage1','stage2'].forEach(function(id){
            var e=document.getElementById(id); if(!e){out[id]=null;return;}
            var cv=e.querySelector('canvas'); if(!cv){out[id]=null;return;}
            var r=cv.getBoundingClientRect();
            out[id]={attr:[cv.width,cv.height], css:[Math.round(r.width),Math.round(r.height)]};
          });
          return out;
        })()
        """)
        print("[5/5] 两画布尺寸 =", json.dumps(dims, ensure_ascii=False))

        # ---------- 回归 A：tab 往返不得把画布压塌 ----------
        print("\n[回归A] tab 往返测试（v1→v2→v3→v4→v1）")
        seq = []
        for vid in ("v1", "v2", "v3", "v4", "v1"):
            cdp.evaluate("document.querySelector('#tabs button[data-v=\"%s\"]').click()" % vid)
            time.sleep(1.0)
            d = cdp.evaluate("""
            (function(){var e=document.getElementById('stage1');
             var cv=e?e.querySelector('canvas'):null; if(!cv) return null;
             var r=cv.getBoundingClientRect();
             return [cv.width,cv.height,Math.round(r.width),Math.round(r.height)];})()
            """)
            seq.append((vid, d))
            print("   → %s  stage1 canvas attr/css = %s" % (vid, d))
        collapsed = any(d and d[0] < 2 for _, d in seq)
        print("   结论:", "❌ 有塌陷" if collapsed else "✅ 全程未塌陷（attr 始终 ≥ 2）")

        # ---------- 回归 B：三个预设按钮的值是否正确 ----------
        cdp.evaluate("document.querySelector('#tabs button[data-v=\"v2\"]').click()")
        time.sleep(1.0)
        print("\n[回归B] 预设按钮 → BETA 实测（θ=30°，期望 椭圆45 / 抛物线30 / 双曲线20）")
        for bid, want in (("pEll", 45), ("pPar", 30), ("pHyp", 20)):
            cdp.evaluate("document.getElementById('%s').click()" % bid)
            time.sleep(0.8)
            got = cdp.evaluate("(function(){return {beta:document.getElementById('rngB2').value,"
                               "lbl:(document.getElementById('lblB2')||{}).textContent||'',"
                               "on:[].filter.call(document.querySelectorAll('#pEll,#pPar,#pHyp'),"
                               "function(b){return b.classList.contains('on')}).map(function(b){return b.id})};})()")
            ok = abs(float(got["beta"]) - want) < 0.01
            print("   %-5s 期望 β=%-5s 实得 β=%-7s 高亮=%-6s 行内标签=%s  %s"
                  % (bid, want, got["beta"], ",".join(got["on"]), got["lbl"], "✅" if ok else "❌"))

        # ---------- 回归 C：HUD 判据符号必须与曲线类型自洽 ----------
        print("\n[回归C] HUD 判据符号自洽（θ=30°）")
        expect = {45: ("椭圆", ">"), 30: ("抛物线", "="), 20: ("双曲线", "<")}
        for bid, b in (("pEll", 45), ("pPar", 30), ("pHyp", 20)):
            cdp.evaluate("document.getElementById('%s').click()" % bid)
            time.sleep(0.8)
            hud = cdp.evaluate("(function(){return {hud:document.getElementById('hud2').innerText.replace(/\\n/g,' | '),"
                               "t:(document.getElementById('vdT2')||{}).textContent||''};})()")
            info = cdp.evaluate("""
            (function(){
              var o = window.__d2info || {};
              var cv=document.getElementById('cv2'); if(!cv) return {info:o, ink:null};
              var d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;
              var x0=1e9,y0=1e9,x1=-1,y1=-1,n=0;
              for(var y=0;y<cv.height;y++)for(var x=0;x<cv.width;x++){
                var i=(y*cv.width+x)*4;
                if(d[i]>140&&d[i+1]<110&&d[i+2]<110){n++; if(x<x0)x0=x; if(x>x1)x1=x; if(y<y0)y0=y; if(y>y1)y1=y;}
              }
              return {info:o, ink:{n:n, bbox:[x0,y0,x1,y1], W:cv.width, H:cv.height}};
            })()
            """)
            want_name, want_sym = expect[b]
            seg = hud["hud"]
            ok_sym = ("β %s θ" % want_sym) in seg
            ok_name = want_name in seg and hud["t"].strip() == want_name
            print("   β=%-3s 期望 %s（β %s θ）" % (b, want_name, want_sym))
            print("        HUD  = %s" % seg)
            print("        自洽 = %s" % ("✅" if (ok_sym and ok_name) else "❌ sym=%s name=%s" % (ok_sym, ok_name)))
            _i = info.get("info") or {}
            _k = info.get("ink") or {}
            if _i:
                print("        2D 量程 u∈[%.3f, %.3f]  v∈[%.3f, %.3f]  sc=%.1f" %
                      (_i.get("umin", 0), _i.get("umax", 0), _i.get("vmin", 0), _i.get("vmax", 0), _i.get("sc", 0)))
            if _k:
                bb = _k["bbox"]
                print("        2D 红像素 n=%d  包围盒 x[%d,%d] y[%d,%d]  画布 %dx%d  → 占宽 %d%% 占高 %d%%"
                      % (_k["n"], bb[0], bb[2], bb[1], bb[3], _k["W"], _k["H"],
                         round(100.0 * (bb[2] - bb[0]) / _k["W"]), round(100.0 * (bb[3] - bb[1]) / _k["H"])))

            # 顺手把这一档的 3D 特写拍下来
            cdp.evaluate("try{window.__redraw&&window.__redraw()}catch(e){}")
            time.sleep(0.6)
            rc = cdp.evaluate("""
            (function(){var e=document.getElementById('stage2');if(!e)return null;
             var r=e.getBoundingClientRect();
             if(r.width<5) return null;
             return {x:r.x+window.scrollX,y:r.y+window.scrollY,width:r.width,height:r.height};})()
            """)
            if rc:
                p = os.path.join(SHOTS, "v2_β%02d_%s.png" % (b, want_name))
                cdp.shot(p, clip=rc, scale=2)
                print("        已拍 %s" % os.path.basename(p))

            # ★ 直接把画布自己的像素导出来（绕开截图的裁剪/滚动/缩放干扰）
            for cid in ("cv2", "cv1"):
                du = cdp.evaluate("(function(){var c=document.getElementById('%s');"
                                  "return c?c.toDataURL('image/png'):null;})()" % cid)
                if du and du.startswith("data:image/png;base64,"):
                    p = os.path.join(SHOTS, "%s_β%02d_%s_own.png" % (cid, b, want_name))
                    with open(p, "wb") as f:
                        f.write(base64.b64decode(du.split(",", 1)[1]))
                    print("        已导出 %s" % os.path.basename(p))

            # 自带尺寸的 3D 画布
            du3 = cdp.evaluate("(function(){var e=document.getElementById('stage2');"
                               "var c=e?e.querySelector('canvas'):null;"
                               "return c?c.toDataURL('image/png'):null;})()")
            if du3 and du3.startswith("data:image/png;base64,"):
                p = os.path.join(SHOTS, "stage2_β%02d_%s_own.png" % (b, want_name))
                with open(p, "wb") as f:
                    f.write(base64.b64decode(du3.split(",", 1)[1]))
                print("        已导出 %s" % os.path.basename(p))

        # ---------- 回归 D：锥面网格逐点验 ρ² = Y²·tan²θ，且顶点必须在腰（2026-10-12 新增） ----------
        # 触发这条回归的真 bug：两个 CylinderGeometry 的 radiusTop/radiusBottom【整对写反】
        #   ⇒ 画出「中间最粗、两端收尖」的纺锤形，而交线按 ρ=|Y|·tanθ（腰处 ρ=0）解析算，
        #     于是红曲线整个飘在锥体外面。肉眼只会觉得「有点怪」，抓不住；
        #     必须拿【锥面方程】逐点验网格顶点，才能一枪命中。
        print("\n[回归D] 锥面网格逐点验 ρ² = Y²·tan²θ  且顶点在 y=0（θ=30°）")
        cdp.evaluate("document.querySelector('#tabs button[data-v=\"v2\"]').click()")
        time.sleep(1.0)
        cdp.evaluate("document.getElementById('pEll').click()")
        time.sleep(0.9)
        cdp.evaluate("try{window.__redraw&&window.__redraw()}catch(e){}")
        time.sleep(0.4)
        cone = cdp.evaluate("""
        (function(){
          var S = window.__S2; if(!S) return {err:'no __S2'};
          var t = Math.tan(30*Math.PI/180);
          var meshes = [], lines = [];
          S.scene.traverse(function(o){
            if(o.isMesh && o.geometry && o.geometry.type === 'CylinderGeometry'){
              var p = o.geometry.attributes.position, py = o.position.y;
              var worst = 0, maxAbsY = 0, minAbsY = 1e9, rAtMin = 0, rMax = 0;
              for(var i=0;i<p.count;i++){
                var X=p.getX(i), Y=p.getY(i)+py, Z=p.getZ(i);
                var r2=X*X+Z*Z, want=Y*Y*t*t;
                worst = Math.max(worst, Math.abs(r2-want));
                var aY=Math.abs(Y); rMax = Math.max(rMax, Math.sqrt(r2));
                if(aY>maxAbsY) maxAbsY=aY;
                if(aY<minAbsY){ minAbsY=aY; rAtMin=Math.sqrt(r2); }
              }
              meshes.push({py:+py.toFixed(4), n:p.count,
                           worstRel: worst/Math.max(1e-12, rMax*rMax),
                           maxAbsY:+maxAbsY.toFixed(4),
                           rHome:+rAtMin.toFixed(5), rMax:+rMax.toFixed(4)});
            }
            /* ★ 只认【红色】的 Line —— 坐标轴也是 Line，不筛就会把三根轴当成交线误报 */
            if(o.isLine && o.geometry && o.geometry.attributes.position &&
               o.material && o.material.color && o.material.color.getHex() === 0xc0392b &&
               o.geometry.attributes.position.count > 10){
              var q = o.geometry.attributes.position, w2 = 0, ym = 0;
              for(var k=0;k<q.count;k++){
                var X2=q.getX(k), Y2=q.getY(k), Z2=q.getZ(k);
                w2 = Math.max(w2, Math.abs((X2*X2+Z2*Z2) - Y2*Y2*t*t));
                ym = Math.max(ym, Math.abs(Y2));
              }
              lines.push({n:q.count, worst:w2, maxAbsY:+ym.toFixed(3)});
            }
          });
          return {meshes:meshes, lines:lines};
        })()
        """)
        if cone.get("err"):
            print("        ❌ %s" % cone["err"])
        else:
            for i, m in enumerate(cone.get("meshes") or []):
                ok = (m["worstRel"] < 1e-6) and (m["rHome"] < 0.02 * m["rMax"])
                print("        锥面#%d  顶点数=%-5d  相对偏差=%.2e  锥高|Y|max=%.3f  腰处半径=%.5f  末端半径=%.3f  %s"
                      % (i, m["n"], m["worstRel"], m["maxAbsY"], m["rHome"], m["rMax"],
                         "✅ 顶点在腰" if ok else "❌ 形状不符 ρ=|Y|·tanθ"))
            for i, l in enumerate(cone.get("lines") or []):
                print("        交线#%d  点数=%-5d  |ρ²−Y²tan²θ|max=%.2e  |Y|max=%.3f  %s"
                      % (i, l["n"], l["worst"], l["maxAbsY"],
                         "✅ 贴在锥面上" if l["worst"] < 1e-6 else "❌ 不在锥面上"))

        # ---------- 回归 E：视图 Ⅰ「三蛋同框」——跨语言数值必须与 Python 侧逐位对齐（2026-10-12 新增） ----------
        # 这条回归的价值：JS 里的平面切割 + 端点曲率解析式与 Python（egg_harmonic_symmetry.py）
        # 是两套独立实现，读数对上才说明 3D 页画的确实是那两个蛋，而不是「看着像」。
        print("\n[回归E] 视图 Ⅰ 三蛋同框：曲线条数 / 平面数 / 读数 / cv1 像素")
        cdp.evaluate("document.querySelector('#tabs button[data-v=\"v1\"]').click()")
        time.sleep(1.0)
        cdp.evaluate("try{window.__redraw&&window.__redraw()}catch(e){}")
        time.sleep(0.5)
        rv = cdp.evaluate("""
        (function(){
          var out = {};
          out.triReturn = window.__V1setMode('tri');
          out.triState  = window.__V1state();
          var S = window.__S1, colors = {}, np = 0;
          S.scene.traverse(function(o){
            if(o.isLine && o.material && o.material.color){
              var h = '#' + o.material.color.getHexString();
              colors[h] = (colors[h] || 0) + 1;
            }
            if(o.isMesh && o.geometry && o.geometry.type === 'PlaneGeometry') np++;
          });
          out.lineColors = colors; out.planes = np;
          out.ro1 = document.getElementById('ro1').innerText.replace(/\\n/g, ' | ');
          out.hud1 = document.getElementById('hud1').innerText.replace(/\\n/g, ' | ');
          var cv = document.getElementById('cv1'), g2 = cv.getContext('2d');
          var d = g2.getImageData(0, 0, cv.width, cv.height).data, cnt = {}, bbox = {x0:1e9,y0:1e9,x1:-1,y1:-1};
          for(var i=0;i<d.length;i+=4){
            if(d[i+3] < 200) continue;
            var R=d[i], G=d[i+1], B=d[i+2], hit=null;
            if(R>110 && R<180 && G>70 && G<120 && B<50) hit='gold';
            else if(R>95 && R<155 && G<95 && B>120) hit='purple';
            else if(R>170 && G<80 && B<70) hit='red';
            if(hit){
              cnt[hit] = (cnt[hit]||0)+1;
              var px=(i/4)%cv.width, py=Math.floor((i/4)/cv.width);
              if(px<bbox.x0)bbox.x0=px; if(px>bbox.x1)bbox.x1=px;
              if(py<bbox.y0)bbox.y0=py; if(py>bbox.y1)bbox.y1=py;
            }
          }
          out.px = cnt; out.pxBBox = bbox; out.cvH = cv.height; out.cvW = cv.width;
          out.singleReturn = window.__V1setMode('single');
          out.singleState  = window.__V1state();
          var np2 = 0;
          S.scene.traverse(function(o){ if(o.isMesh && o.geometry && o.geometry.type === 'PlaneGeometry') np2++; });
          out.singlePlanes = np2;
          window.__V1setMode('tri');
          return out;
        })()
        """)
        if rv.get("err"):
            print("        ❌ %s" % rv["err"])
        else:
            # Python 侧基准（egg_harmonic_symmetry.py 实测，A 级）
            # ★ SI_pres 于 2026-10-12 两次更正：
            #   ① 原写 0.714231 = 拟合【参数 B】，属「把参数当量测值」⇒ 改为真量测。
            #   ② 一版曾写 0.716683 —— 那是 Python 读数，但它自身带 1e-5 相对量偏差：
            #      egg_harmonic_symmetry.py 经 unitize 按【采样极差】(0.99999·L，因 preston_profile
            #      的 v 刻意排除端点) 归一，把 SI 抬高 1.00001 倍。已在源头改为除以模型真长度。
            #   现 Python 侧 0.7166757563 与 JS 侧 0.7166757568 差 5.3e-10 ⇒ 容差收紧到 1e-6。
            REF = dict(SI_gold=0.716754, SI_oct=0.688927, SI_pres=0.716676,
                       kr_gold=1.57414, kr_oct=1.75000, kr_pres=1.56813)
            st, ret = rv.get("triState") or {}, rv.get("triReturn") or {}
            print("        __V1state() = %s" % json.dumps(st, ensure_ascii=False))
            print("        3D 曲线颜色计数 = %s　切平面数 = %s"
                  % (json.dumps(rv.get("lineColors"), ensure_ascii=False), rv.get("planes")))
            SI, KR = ret.get("SI") or {}, ret.get("kRatio") or {}
            checks = [
                ("曲线条数 = 3", st.get("lines") == 3),
                ("切平面数 = 2", rv.get("planes") == 2),
                ("三条颜色齐（金/紫/红）",
                 all((rv.get("lineColors") or {}).get(c, 0) >= 1
                     for c in ("#c8912a", "#7d3c98", "#e74c3c"))),
                ("SI 黄金 ≈ %.6f" % REF["SI_gold"],
                 SI.get("golden") is not None and abs(SI["golden"] - REF["SI_gold"]) < 2e-6),
                ("SI 八度 ≈ %.6f" % REF["SI_oct"],
                 SI.get("octave") is not None and abs(SI["octave"] - REF["SI_oct"]) < 2e-6),
                ("SI Preston ≈ %.6f" % REF["SI_pres"],
                 SI.get("preston") is not None and abs(SI["preston"] - REF["SI_pres"]) < 1e-6),
                ("κ比 黄金 ≈ %.5f" % REF["kr_gold"],
                 KR.get("golden") is not None and abs(KR["golden"] - REF["kr_gold"]) < 2e-5),
                ("κ比 八度 ≈ %.5f" % REF["kr_oct"],
                 KR.get("octave") is not None and abs(KR["octave"] - REF["kr_oct"]) < 2e-5),
                ("κ比 Preston ≈ %.5f" % REF["kr_pres"],
                 KR.get("preston") is not None and abs(KR["preston"] - REF["kr_pres"]) < 2e-5),
                ("读数区含三条名",
                 all(n in (rv.get("ro1") or "")
                     for n in ("黄金极限蛋", "八度蛋", "Preston 四参数"))),
                ("cv1 三色像素齐", all((rv.get("px") or {}).get(c, 0) > 200
                                      for c in ("gold", "purple", "red"))),
                # ★ 阈值说明：cv1 的绘图区留了 pad=60px 边距，且纵向按数据包围盒 ×1.12 居中，
                #   所以【占整张画布】的天花板 ≈ (H−120)/H×0.89 ≈ 70%。
                #   这里同时看两个比例，避免把「正常的留白」误判成 bug。
                ("cv1 图占整张画布 ≥ 65%",
                 bool(rv.get("pxBBox")) and
                 (rv["pxBBox"]["y1"] - rv["pxBBox"]["y0"]) / float(rv["cvH"]) >= 0.65),
                ("cv1 图占可用高（扣 2×60px pad）≥ 85%",
                 bool(rv.get("pxBBox")) and
                 (rv["pxBBox"]["y1"] - rv["pxBBox"]["y0"]) / float(rv["cvH"] - 120) >= 0.85),
                ("切回单一模式后 曲线=1 / 平面=1",
                 (rv.get("singleState") or {}).get("lines") == 1 and rv.get("singlePlanes") == 1),
            ]
            for lab, ok in checks:
                print("        %s %s" % ("✅" if ok else "❌", lab))
            print("        SI   实测 = %s" % json.dumps(SI, ensure_ascii=False))
            print("        κ比 实测 = %s" % json.dumps(KR, ensure_ascii=False))
            bb = rv.get("pxBBox") or {}
            if bb:
                print("        cv1 像素 金/紫/红 = %s　包围盒高占比 = %.1f%%（占可用高 %.1f%%）"
                      % (json.dumps(rv.get("px"), ensure_ascii=False),
                         (bb.get("y1", 0) - bb.get("y0", 0)) / float(rv.get("cvH") or 1) * 100,
                         (bb.get("y1", 0) - bb.get("y0", 0)) / float((rv.get("cvH") or 1) - 120) * 100))

            # 三蛋同框的画布真像素（★ 用 canvas.toDataURL，不信截图 clip）
            for lab, expr in (("stage1_tri_own", "window.__S1.renderer.domElement.toDataURL('image/png')"),
                              ("cv1_tri_own", "document.getElementById('cv1').toDataURL('image/png')")):
                try:
                    du = cdp.evaluate("(function(){return %s;})()" % expr)
                    if du and "," in du:
                        pp = os.path.join(SHOTS, lab + ".png")
                        with open(pp, "wb") as f:
                            f.write(base64.b64decode(du.split(",", 1)[1]))
                        print("        已导出 %s" % os.path.basename(pp))
                except Exception as ex:
                    print("        ⚠️ 导出 %s 失败：%s" % (lab, ex))

        cdp.close()
        return 0
    finally:
        # ★ 只杀自己起的（记了 PID），不用 /IM 一锅端
        for name, proc in (("chrome", chrome), ("http.server", srv)):
            if proc and proc.poll() is None:
                try:
                    proc.terminate()
                    proc.wait(timeout=6)
                    print("   已收尾 %s pid=%d" % (name, proc.pid))
                except Exception:
                    try:
                        proc.kill(); print("   强杀 %s pid=%d" % (name, proc.pid))
                    except Exception:
                        pass


if __name__ == "__main__":
    sys.exit(main())
