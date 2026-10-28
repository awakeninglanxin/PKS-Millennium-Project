# -*- coding: utf-8 -*-
"""
probe_04_quant.py -- 对「04_蛋形量化与飞行假说.html」做真机实测
==================================================================
做什么：
  1) 在归档目录起静态 http 服务（相对路径 papers/ 等才能解析）
  2) 起 headless Chrome（自己记 PID）
  3) CDP 连上 → 逐个 tab 切换 → 探针取值 → ★ 用 canvas.toDataURL() 量画布（不信 Page.captureScreenshot 的 clip）
  4) 收尾只杀自己起的进程（★ 绝不 taskkill /IM chrome.exe 一锅烩）

依据 ENGINEERING 126：量画布只能 canvas.toDataURL()；正负两支混进同一条线会渲染色块。
"""
import base64
import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.parse

import requests
import websocket  # websocket-client

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = "04_蛋形量化与飞行假说.html"
ARCH = HERE if os.path.isfile(os.path.join(HERE, PAGE)) else os.path.dirname(HERE)
SHOTS = os.path.join(HERE, "shots")

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
SRV_PORT = 8791
CDP_PORT = 9351
UDD = os.path.join(os.environ.get("TEMP", "/tmp"), "cdp_egg04_profile")


def free_port(p):
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", p))
        return True
    except OSError:
        return False
    finally:
        s.close()


class CDP(object):
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, timeout=40,
                                              suppress_origin=True,
                                              max_size=96 * 1024 * 1024)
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

    def ev(self, expr, await_promise=False):
        r = self.send("Runtime.evaluate", expression=expr, returnByValue=True,
                      awaitPromise=await_promise)
        if r.get("exceptionDetails"):
            raise RuntimeError("JS 异常: " + json.dumps(r["exceptionDetails"], ensure_ascii=False)[:600])
        return r.get("result", {}).get("value")

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


def main():
    if not free_port(SRV_PORT):
        print("!! 端口 %d 被占，请先释放" % SRV_PORT); return 2
    if not free_port(CDP_PORT):
        print("!! 端口 %d 被占，请先释放" % CDP_PORT); return 2
    os.makedirs(SHOTS, exist_ok=True)

    # ---------- 静态服务 ----------
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(SRV_PORT),
                            "--bind", "127.0.0.1"], cwd=ARCH,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        try:
            requests.get("http://127.0.0.1:%d/" % SRV_PORT, timeout=0.5)
            break
        except Exception:
            time.sleep(0.12)

    url = "http://127.0.0.1:%d/%s" % (SRV_PORT, urllib.parse.quote(PAGE))
    print("== 页面:", url)

    # ---------- Chrome ----------
    chrome = subprocess.Popen([
        CHROME, "--headless=new", "--remote-debugging-port=%d" % CDP_PORT,
        "--user-data-dir=" + UDD, "--no-first-run", "--no-default-browser-check",
        "--window-size=1600,1200", "--hide-scrollbars",
        "--force-device-scale-factor=1", url,
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    ws_url = None
    for _ in range(120):
        try:
            tabs = requests.get("http://127.0.0.1:%d/json" % CDP_PORT, timeout=1).json()
            cand = [t for t in tabs if t.get("type") == "page" and t.get("webSocketDebuggerUrl")]
            if cand:
                ws_url = cand[0]["webSocketDebuggerUrl"]
                break
        except Exception:
            pass
        time.sleep(0.25)
    if not ws_url:
        print("!! 无法拿到 CDP 目标")
        chrome.kill(); srv.kill(); return 2

    c = CDP(ws_url)
    report = {}
    try:
        c.send("Runtime.enable")
        c.send("Page.enable")
        time.sleep(2.2)
        try:
            c.send("Page.reload", ignoreCache=True)
        except Exception:
            pass
        time.sleep(2.6)

        # ---------- 0. 致命错误框必须为空 ----------
        fatal = c.ev("document.getElementById('fatal').textContent")
        fatal_vis = c.ev("getComputedStyle(document.getElementById('fatal')).display")
        report["fatal_text"] = fatal
        report["fatal_display"] = fatal_vis
        print("== fatal 提示框:", repr(fatal), "display =", fatal_vis)

        # ---------- 1. 结构 ----------
        report["n_views"] = c.ev("document.querySelectorAll('.view').length")
        report["n_tabs"] = c.ev("document.querySelectorAll('#tabs button').length")
        report["n_pdf_links"] = c.ev("document.querySelectorAll('a.pdflink').length")
        report["n_canvas"] = c.ev("document.querySelectorAll('canvas').length")
        #   ★ 期望 3 个：cvMorph（v2）· cvPreston（v3）· cvSolid（v5）
        exp_canvas = 3
        report["ok_canvas_count"] = (report["n_canvas"] == exp_canvas)
        print("== 视图 %s 个 / 页签 %s 个 / PDF 链接 %s 个 / 画布 %s 个（期望 %d，%s）"
              % (report["n_views"], report["n_tabs"], report["n_pdf_links"], report["n_canvas"],
                 exp_canvas, "OK" if report["ok_canvas_count"] else "★不符"))

        # ---------- 2. ★ 量画布：canvas.toDataURL() ----------
        def measure(cid, label):
            js = """(function(){
              var cv=document.getElementById('%s');
              if(!cv) return {err:'no canvas'};
              var d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;
              var nonwhite=0, total=cv.width*cv.height;
              for(var i=0;i<d.length;i+=4){
                if(!(d[i]>250&&d[i+1]>250&&d[i+2]>250)) nonwhite++;
              }
              return {w:cv.width,h:cv.height,total:total,nonwhite:nonwhite,
                      ratio:nonwhite/total,
                      dataurl_len:cv.toDataURL('image/png').length};
            })()""" % cid
            r = c.ev(js)
            print("   [%s] %sx%s 非白像素 %s / %s = %.2f%%  dataURL %s 字节"
                  % (label, r.get("w"), r.get("h"), r.get("nonwhite"), r.get("total"),
                     (r.get("ratio") or 0) * 100, r.get("dataurl_len")))
            return r

        print("== 画布实测（canvas.toDataURL / getImageData）")
        report["cv_morph"] = measure("cvMorph", "cvMorph")
        report["cv_preston"] = measure("cvPreston", "cvPreston")

        # ---------- 2b. ★ 第三个画布 cvSolid（3D 曲面，在视图 v5）----------
        #   先切到 v5 再量：首屏 drawSolid() 虽然是无条件调的，但切页签会重画一次，
        #   确保量到的是「页面正常使用状态下的」渲染结果，而不是首屏的那一次。
        c.ev("document.querySelector('#tabs button[data-v=\"v5\"]').click()")
        time.sleep(0.5)
        report["cv_solid"] = measure("cvSolid", "cvSolid")

        # ★ 跨语言对账（ENGINEERING 134）：JS 侧独立复算 ↔ Python 侧 src/egg_exp_curve.py
        #   cone —— 由锥切蛋解析半径数值求极大：
        #           z ∈ [−0.6068753531, 1.1755705046]   ρ_max = 0.6387876787
        #           SI = 2ρ_max/Δz = 2×0.6387876787/1.7824458577 = 0.71675409
        #   exp  —— a = 1 的闭合解：
        #           z ∈ [−0.7666646960, 2.0000000000]   ρ_max = 1.0790555200
        #           SI = 0.78004069
        #   ⚠️ 容差不是随手定的：zlo/zhi 走 bisectRoot 90 次二分 ⇒ 机器精度，取 1e-7；
        #      rhoMax 用 3000 点扫描取极大，由 ρ''≈−0.6 估离散误差 ~7e-8 ⇒ 取 1e-5 留余量。
        sp = c.ev("window.__solidProbe()")
        report["solid_probe"] = sp
        EXP_SOLID = {
            "cone": {"zlo": -0.6068753531, "zhi": 1.1755705046,
                     "rhoMax": 0.6387876787, "SI": 0.71675409},
            "exp":  {"zlo": -0.7666646960, "zhi": 2.0000000000,
                     "rhoMax": 1.0790555200, "SI": 0.78004069},
        }
        print("== 3D 曲面读数（JS 独立复算 vs Python egg_exp_curve.py）")
        solid_ok = {}
        for key in ("cone", "exp"):
            got = (sp or {}).get(key) or {}
            exp = EXP_SOLID[key]
            oks, cells = {}, []
            for fk in ("zlo", "zhi", "rhoMax", "SI"):
                gv = got.get(fk)
                tol = 1e-7 if fk in ("zlo", "zhi") else 1e-5
                try:
                    ok = (gv is not None) and (abs(float(gv) - exp[fk]) < tol)
                except (TypeError, ValueError):
                    ok = False
                oks[fk] = ok
                cells.append("%s=%s %s" % (fk, repr(gv), "OK" if ok else "★不符"))
            solid_ok[key] = oks
            print("   %-4s %s" % (key, "  ".join(cells)))
            print("        期望 zlo=%.10f  zhi=%.10f  rhoMax=%.10f  SI=%.8f"
                  % (exp["zlo"], exp["zhi"], exp["rhoMax"], exp["SI"]))
        report["solid_ok"] = solid_ok

        # ---------- 2c. 3D 视图交互联动（★ 点真按钮 → 标签同步 + 画布真重绘）----------
        #   ★ 拖动类交互的铁律：yaw/pitch 只存在两根滑块里；
        #     __setSolidView 是「拖到某角度」的等价入口，按钮则走真实 UI 路径。
        js_nonwhite = """(function(){var cv=document.getElementById('cvSolid');
            var d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;var n=0;
            for(var i=0;i<d.length;i+=4){if(!(d[i]>250&&d[i+1]>250&&d[i+2]>250))n++;}return n;})()"""
        #   (a) 「正视图」按钮：yaw 0° / pitch 0° ⇒ 两条金色经线重合，投影即 zx 平面
        c.ev("document.getElementById('bFront').click()")
        time.sleep(0.35)
        lab_front = (c.ev("document.getElementById('lYaw').textContent"),
                     c.ev("document.getElementById('lPit').textContent"))
        n_front = c.ev(js_nonwhite)
        cv_front = c.ev("document.getElementById('cvSolid').toDataURL('image/png').length")
        #   (b) 「俯视」按钮：pitch 86° ⇒ 从上往下看，轮廓变圆
        c.ev("document.getElementById('bTop').click()")
        time.sleep(0.35)
        lab_top = (c.ev("document.getElementById('lYaw').textContent"),
                   c.ev("document.getElementById('lPit').textContent"))
        n_top = c.ev(js_nonwhite)
        cv_top = c.ev("document.getElementById('cvSolid').toDataURL('image/png').length")
        #   (c) 探针入口 __setSolidView 也要能驱动同一套状态
        c.ev("window.__setSolidView(123, 45)")
        time.sleep(0.3)
        lab_hook = (c.ev("document.getElementById('lYaw').textContent"),
                    c.ev("document.getElementById('lPit').textContent"))
        ok_lab = (lab_front == ("0\u00b0", "0\u00b0")) and (lab_top[1] == "86\u00b0") \
                 and (lab_hook == ("123\u00b0", "45\u00b0"))
        ok_repaint = (n_front is not None) and (n_top is not None) and (n_front != n_top) \
                     and (cv_front != cv_top)
        print("== 3D 视图联动：正视图 %s 非白 %s ｜ 俯视 %s 非白 %s ｜ 探针入口 %s"
              % (lab_front, n_front, lab_top, n_top, lab_hook))
        print("   → 标签 %s   画布重绘 %s（dataURL %s vs %s）"
              % ("OK" if ok_lab else "★不符", "OK" if ok_repaint else "★不符", cv_front, cv_top))
        report["solid_interact"] = {"lab_front": lab_front, "n_front": n_front, "cv_front": cv_front,
                                    "lab_top": lab_top, "n_top": n_top, "cv_top": cv_top,
                                    "lab_hook": lab_hook,
                                    "ok_label": ok_lab, "ok_repaint": ok_repaint}
        # 恢复默认视角，后面的截图才是默认状态
        c.ev("document.getElementById('bReset3d').click()")
        time.sleep(0.3)

        # ★ 期望值口径：R_B/R_P 与「真量测最大半宽」都取自
        #   src/egg_shape_indices_verify.py 的 Python 侧输出，
        #   这里用 JS 侧独立复算一次，做【跨语言对账】（ENGINEERING 134）。
        #   ★★ R_B/R_P 定义已订正为 (max(Φ₊,Φ₋)/min(Φ₊,Φ₋))²【恒 ≥ 1】——
        #      第一版 JS 用 (Φ₁/Φ₂)² 且把「钝端」钉死在 y=+a，真看图才发现图注与数值对不上。
        print("== Preston 实验台：预设 → 读数（JS 侧 vs Python 侧）")
        #   ⚠️ 钝端字符串必须与页面【逐字节一致】：页面用 U+2212 减号「−」，不是 ASCII '-'
        #      （前一版探针写 ASCII '-' ⇒ 5 条里 3 条假报「★不符」）
        presets = [
            ("bCircle", "圆",                0.0, 0.0, 0.0,
             1.000000, 1.000000, "y = +a（θ=π/2）"),
            ("bA1",     "纯不对称 c1=-0.25",  -0.25, 0.0, 0.0,
             1.029166, 2.777778, "y = −a（θ=3π/2）"),
            ("bA2",     "纯双锥 c2=-0.10",     0.0, -0.10, 0.0,
             1.000000, 1.000000, "y = +a（θ=π/2）"),
            ("bGold",   "黄金蛋拟合",
             -0.08649647372092618, -0.044043136861146304, -0.020570303794540883,
             1.003423, 1.568133, "y = −a（θ=3π/2）"),
            #   ⚠️ 海雀型比值手算：Φ₊=1−0.22−0.01−0.07=0.70，Φ₋=1+0.22−0.01+0.07=1.28
            #      ⇒ R_B/R_P = (1.28/0.70)² = 3.343673…（前一版探针误写 3.342857）
            ("bAlc",    "海雀型",             -0.22, -0.01, -0.07,
             1.023084, 3.343673, "y = −a（θ=3π/2）"),
        ]
        report["presets"] = {}
        for bid, name, c1, c2, c3, exp_maxhw, exp_ratio, exp_blunt in presets:
            c.ev("document.getElementById('%s').click()" % bid)
            time.sleep(0.25)
            rows = c.ev("""(function(){
              var out={};
              document.querySelectorAll('#roP .row').forEach(function(r){
                out[r.children[0].textContent.trim()] = r.children[1].textContent.trim();
              });
              return out;
            })()""")
            got_maxhw = rows.get("真量测最大半宽")
            got_ratio = rows.get("R_B / R_P（Eq.2，恒 ≥1）")
            got_ht = rows.get("半周对称？（两端一致）")
            got_blunt = rows.get("★ 钝端在哪一端")
            ok1 = abs(float(got_maxhw) - exp_maxhw) < 5e-6 if got_maxhw else False
            ok2 = abs(float(got_ratio) - exp_ratio) < 5e-6 if got_ratio else False
            # ★ 钝端比对做「减号归一」，避免 U+2212 / ASCII '-' 混用造成假报
            def _neg_norm(s):
                return (s or "").replace("\u2212", "-")
            ok3 = (_neg_norm(got_blunt) == _neg_norm(exp_blunt))
            print("   %-16s maxHW %s(=%s %s)  R_B/R_P %s(=%.6f %s)  钝端 %s %s  半周对称 %s"
                  % (name, got_maxhw, "%.6f" % exp_maxhw, "OK" if ok1 else "★不符",
                     got_ratio, exp_ratio, "OK" if ok2 else "★不符",
                     got_blunt, "OK" if ok3 else "★不符", got_ht))
            report["presets"][name] = {"maxHW": got_maxhw, "exp_maxHW": exp_maxhw, "ok_hw": ok1,
                                       "ratio": got_ratio, "exp_ratio": exp_ratio, "ok_ratio": ok2,
                                       "blunt": got_blunt, "exp_blunt": exp_blunt, "ok_blunt": ok3,
                                       "half_turn": got_ht, "rows": rows}

        # ---------- 4. 逐 tab 切换：每切一次都要重画且不塌陷 ----------
        print("== 逐 tab 切换（检查画布是否塌陷）")
        tabs = c.ev("Array.from(document.querySelectorAll('#tabs button')).map(function(b){return b.dataset.v;})")
        report["tabs_ok"] = []
        for tv in tabs:
            c.ev("document.querySelector('#tabs button[data-v=\"%s\"]').click()" % tv)
            time.sleep(0.4)
            onv = c.ev("Array.from(document.querySelectorAll('.view')).filter(function(s){return s.classList.contains('on');}).map(function(s){return s.id;})")
            r1 = c.ev("""(function(){var cv=document.getElementById('cvMorph');var d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;var n=0;for(var i=0;i<d.length;i+=4){if(!(d[i]>250&&d[i+1]>250&&d[i+2]>250))n++;}return {n:n,t:cv.width*cv.height};})()""")
            r2 = c.ev("""(function(){var cv=document.getElementById('cvPreston');var d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;var n=0;for(var i=0;i<d.length;i+=4){if(!(d[i]>250&&d[i+1]>250&&d[i+2]>250))n++;}return {n:n,t:cv.width*cv.height};})()""")
            r3 = c.ev("""(function(){var cv=document.getElementById('cvSolid');var d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;var n=0;for(var i=0;i<d.length;i+=4){if(!(d[i]>250&&d[i+1]>250&&d[i+2]>250))n++;}return {n:n,t:cv.width*cv.height};})()""")
            ok = (onv == [tv])
            report["tabs_ok"].append({"tab": tv, "on": onv, "ok": ok,
                                      "morph_ratio": r1["n"] / r1["t"],
                                      "pres_ratio": r2["n"] / r2["t"],
                                      "solid_ratio": r3["n"] / r3["t"]})
            print("   %-4s → 显示 %-6s %s   morph %.2f%%   preston %.2f%%   solid %.2f%%"
                  % (tv, ",".join(onv), "OK" if ok else "★不符",
                     r1["n"] / r1["t"] * 100, r2["n"] / r2["t"] * 100,
                     r3["n"] / r3["t"] * 100))

        # ---------- 5. 滑块必须真联动 ----------
        c.ev("document.querySelector('#tabs button[data-v=\"v3\"]').click()")
        time.sleep(0.3)
        c.ev("""(function(){var e=document.getElementById('rC1');e.value='-0.35';
                e.dispatchEvent(new Event('input',{bubbles:true}));})()""")
        time.sleep(0.4)
        lbl = c.ev("document.getElementById('lC1').textContent")
        #   ⚠️ 键名必须与页面逐字一致（前两版分别写了全角空格、错位键名 ⇒ 取到 None 假报）
        #   ★ 期望值不写死：直接从面板读到的 Φ₁/Φ₂ 反算 (max/min)²，避免受上一个预设残留的 c₂/c₃ 干扰
        rows_after = c.ev("""(function(){var o={};document.querySelectorAll('#roP .row').forEach(function(r){o[r.children[0].textContent.trim()]=r.children[1].textContent.trim();});return o;})()""")
        ratio_after = rows_after.get("R_B / R_P（Eq.2，恒 ≥1）")
        try:
            ph1 = float(rows_after.get("Φ₁ = 1+c₁+c₂+c₃　(θ=π/2, y=+a)"))
            ph2 = float(rows_after.get("Φ₂ = 1−c₁+c₂−c₃　(θ=3π/2, y=−a)"))
            exp_after = (max(ph1, ph2) / min(ph1, ph2)) ** 2
        except (TypeError, ValueError):
            ph1 = ph2 = exp_after = None
        print("== 滑块联动：c1 拉到 -0.35 → 标签 %s，R_B/R_P = %s（由面板 Φ₁=%s、Φ₂=%s 反算期望 %.6f）"
              % (lbl, ratio_after, ph1, ph2, exp_after if exp_after else float("nan")))
        report["slider"] = {"label": lbl, "ratio": ratio_after, "phi1": ph1, "phi2": ph2,
                            "exp_ratio": exp_after,
                            "ok": (abs(float(ratio_after) - exp_after) < 5e-6) if (ratio_after and exp_after) else False}

        # ---------- 6. 真截图（整页 + 两个画布） ----------
        def shot(full=True, clip=None, name="s.png"):
            params = {"format": "png", "captureBeyondViewport": True}
            if clip:
                params["clip"] = dict(clip, scale=1)
            r = c.send("Page.captureScreenshot", **params)
            with open(os.path.join(SHOTS, name), "wb") as f:
                f.write(base64.b64decode(r["data"]))
            return os.path.join(SHOTS, name)

        # 回到 Ⅰ 视图截整页
        c.ev("document.querySelector('#tabs button[data-v=\"v1\"]').click()")
        time.sleep(0.4)
        p_full = shot(True, None, "04_full_tab1.png")
        print("   整页截图:", p_full, os.path.getsize(p_full), "字节")

        # v2 视图
        c.ev("document.querySelector('#tabs button[data-v=\"v2\"]').click()")
        time.sleep(0.4)
        p_v2 = shot(True, None, "04_tab2_morphospace.png")
        print("   v2 截图:", p_v2, os.path.getsize(p_v2), "字节")

        # v3 视图
        c.ev("document.querySelector('#tabs button[data-v=\"v3\"]').click()")
        time.sleep(0.4)
        p_v3 = shot(True, None, "04_tab3_preston.png")
        print("   v3 截图:", p_v3, os.path.getsize(p_v3), "字节")

        # 按 getBoundingClientRect 单独裁两个画布
        # ★ 必须在【对应视图处于显示状态】时裁，否则 rect 全 0（隐藏元素）
        for tv, cid, nm in (("v2", "cvMorph", "04_cvMorph.png"),
                            ("v3", "cvPreston", "04_cvPreston.png"),
                            ("v5", "cvSolid", "04_cvSolid.png")):
            c.ev("document.querySelector('#tabs button[data-v=\"%s\"]').click()" % tv)
            time.sleep(0.45)
            rect = c.ev("""(function(){var r=document.getElementById('%s').getBoundingClientRect();
              return {x:r.x,y:r.y,w:r.width,h:r.height};})()""" % cid)
            if rect and rect.get("w", 0) > 10:
                p = shot(True, {"x": rect["x"], "y": rect["y"], "width": rect["w"], "height": rect["h"]}, nm)
                print("   画布截图 %s (%s 视图): %s (%s 字节)  rect=%sx%s"
                      % (cid, tv, p, os.path.getsize(p), round(rect["w"]), round(rect["h"])))
            else:
                print("   !! 画布截图 %s 失败：rect = %s" % (cid, rect))

        # ★ 正视图证据图：yaw 0° / pitch 0° 下两条金色经线重合成 x = ±ρ(z)，
        #   直接把「金色线就是那条 2D 蛋形曲线」拍成图。
        c.ev("document.querySelector('#tabs button[data-v=\"v5\"]').click()")
        time.sleep(0.4)
        c.ev("document.getElementById('bFront').click()")
        time.sleep(0.5)
        rect_f = c.ev("""(function(){var r=document.getElementById('cvSolid').getBoundingClientRect();
          return {x:r.x,y:r.y,w:r.width,h:r.height};})()""")
        if rect_f and rect_f.get("w", 0) > 10:
            p_f = shot(True, {"x": rect_f["x"], "y": rect_f["y"],
                              "width": rect_f["w"], "height": rect_f["h"]},
                       "04_cvSolid_front.png")
            print("   画布截图 cvSolid【正视图】: %s (%s 字节)  rect=%sx%s"
                  % (p_f, os.path.getsize(p_f), round(rect_f["w"]), round(rect_f["h"])))
        else:
            print("   !! 正视图裁图失败：rect = %s" % rect_f)
        c.ev("document.getElementById('bReset3d').click()")
        time.sleep(0.3)

        # v4 / v5 / v6
        for tv, nm in (("v4", "04_tab4_flight.png"), ("v5", "04_tab5_schauberger.png"), ("v6", "04_tab6_data.png")):
            c.ev("document.querySelector('#tabs button[data-v=\"%s\"]').click()" % tv)
            time.sleep(0.35)
            p = shot(True, None, nm)
            print("   %s 截图: %s (%s 字节)" % (tv, p, os.path.getsize(p)))

        # ---------- 7. 章节定点裁图（供「真看图」核对排版）----------
        #   取法：按 h2 文本前缀定位 → 从该 h2 顶部裁到下一个 h2 顶部。
        #   ⚠️ 裁图前必须切到该章节所在视图：.view 未显示时 getBoundingClientRect() 全 0
        #      （ENGINEERING 118 的现场复现）。
        def shot_section(prefix, name):
            r = c.ev("""(function(){
              var hs=Array.prototype.slice.call(document.querySelectorAll('h2.sec'));
              var i=-1;
              for(var k=0;k<hs.length;k++){
                if(hs[k].textContent.trim().indexOf(%s)===0){ i=k; break; }
              }
              if(i<0) return null;
              var y0=hs[i].getBoundingClientRect().top+window.scrollY;
              var y1=(i+1<hs.length)?(hs[i+1].getBoundingClientRect().top+window.scrollY)
                                    :(document.body.scrollHeight);
              var w=document.documentElement.clientWidth;
              if(y1-y0<20) return {err:'height too small', h:y1-y0};
              return {x:0, y:y0, width:w, height:y1-y0};
            })()""" % json.dumps(prefix, ensure_ascii=False))
            if not r or r.get("err") or not r.get("height"):
                print("   !! 章节裁图 %s 失败：%s" % (prefix, r))
                return None
            p = shot(True, r, name)
            print("   章节裁图 %s（h2 → 下一 h2）: %s (%.0fx%.0f, %s 字节)"
                  % (prefix, os.path.basename(p), r["width"], r["height"], os.path.getsize(p)))
            return p

        report["sec_shots"] = {}
        #   ⚠️ 视图必须与章节匹配：Ⅴ-* 在 v5，Ⅵ-* 在 v6
        for tv, pre, nm in (("v5", "Ⅴ-2b", "04_sec_v2b_octave.png"),
                            ("v5", "Ⅴ-2c", "04_sec_v2c_two_solids.png"),
                            ("v5", "Ⅴ-2d", "04_sec_v2d_exp_egg.png"),
                            ("v6", "Ⅵ-1", "04_sec_v6_1_table.png")):
            c.ev("document.querySelector('#tabs button[data-v=\"%s\"]').click()" % tv)
            time.sleep(0.4)
            c.ev("window.scrollTo(0, 0)")
            time.sleep(0.15)
            report["sec_shots"][pre] = shot_section(pre, nm)

        report["shots"] = sorted(os.listdir(SHOTS))

    except Exception as e:
        print("!! 探针异常:", e)
        report["error"] = str(e)
    finally:
        # ---------- 收尾：只关自己起的 ----------
        try:
            c.send("Browser.close")
        except Exception:
            pass
        try:
            c.close()
        except Exception:
            pass
        time.sleep(0.6)
        if chrome.poll() is None:
            chrome.terminate()
        if srv.poll() is None:
            srv.terminate()
        time.sleep(0.4)
        for p_ in (chrome, srv):
            if p_.poll() is None:
                p_.kill()

    # ---------- ★ 总体判定：把「静默失败」变成「可见的失败」----------
    #   SOUL 铁律：错误必须可见。任何一条 ★不符 都会在这里汇总列出。
    fails = []
    if report.get("error"):
        fails.append("探针异常：" + str(report["error"]))
    if not report.get("ok_canvas_count"):
        fails.append("画布数 %s ≠ 3" % report.get("n_canvas"))
    if report.get("fatal_text"):
        fails.append("fatal 框非空：" + repr(report["fatal_text"]))
    for nm, d in (report.get("presets") or {}).items():
        for k, lab in (("ok_hw", "最大半宽"), ("ok_ratio", "R_B/R_P"), ("ok_blunt", "钝端")):
            if not d.get(k):
                fails.append("预设「%s」%s 不符" % (nm, lab))
    for t in (report.get("tabs_ok") or []):
        if not t.get("ok"):
            fails.append("页签 %s 切换异常（显示 %s）" % (t.get("tab"), t.get("on")))
    sl = report.get("slider") or {}
    if not sl.get("ok"):
        fails.append("滑块联动不符（面板 %s vs 反算 %s）" % (sl.get("ratio"), sl.get("exp_ratio")))
    for key, oks in (report.get("solid_ok") or {}).items():
        for fk, ok in oks.items():
            if not ok:
                fails.append("3D 曲面 %s 的 %s 与 Python 侧不符" % (key, fk))
    si = report.get("solid_interact") or {}
    if not si.get("ok_label"):
        fails.append("3D 视角标签不同步：" + repr((si.get("lab_front"), si.get("lab_top"),
                                                   si.get("lab_hook"))))
    if not si.get("ok_repaint"):
        fails.append("3D 换视角后画布未重绘（正视图非白 %s / 俯视非白 %s）"
                     % (si.get("n_front"), si.get("n_top")))
    for key, cid in (("cv_morph", "cvMorph"), ("cv_preston", "cvPreston"), ("cv_solid", "cvSolid")):
        r = report.get(key) or {}
        if not r.get("nonwhite"):
            fails.append("画布 %s 全白（未渲染）" % cid)
    report["fails"] = fails
    print("\n" + "=" * 60)
    if fails:
        print("★ 探针判定：%d 项不符 ——" % len(fails))
        for x in fails:
            print("   · " + x)
    else:
        print("★ 探针判定：全部通过（0 项不符）")
    print("=" * 60)

    outp = os.path.join(HERE, "probe_04_report.json")
    with open(outp, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print("\n报告写入:", outp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
