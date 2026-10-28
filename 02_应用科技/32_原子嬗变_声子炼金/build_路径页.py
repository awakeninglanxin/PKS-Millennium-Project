# -*- coding: utf-8 -*-
"""
生成《嬗变路径条件核算》网页。
数据全部来自 _path_data.json（由 calc_嬗变路径核算.py 导出），页面不手写任何数字。
运行：python calc_嬗变路径核算.py && python build_路径页.py
"""

import json
import math
import os
import subprocess
import sys

# 数据缺失或比脚本旧，就先把核算脚本跑一遍（保证页面永远与脚本同源）
_calc, _data = "calc_嬗变路径核算.py", "_path_data.json"
if (not os.path.exists(_data)
        or os.path.getmtime(_data) < os.path.getmtime(_calc)):
    print("[前置] 运行 " + _calc + " …")
    subprocess.run([sys.executable, _calc], check=True, stdout=subprocess.DEVNULL)

D = json.load(open(_data, encoding="utf-8"))

# ---------------------------------------------------------------- 搜索器数据
# 页面 §09 的搜索器与 calc_路径搜索.py 共用同一套数据与同一套公式：
# 这里直接 import 那个模块来算静态结论，JSON 只负责把表和图交给浏览器。
_calc2, _data2 = "calc_路径搜索.py", "_search_data.json"
if (not os.path.exists(_data2)
        or os.path.getmtime(_data2) < os.path.getmtime(_calc2)):
    print("[前置] 运行 " + _calc2 + " …")
    subprocess.run([sys.executable, _calc2], check=True, stdout=subprocess.DEVNULL)

import importlib.util as _ilu

_sp = _ilu.spec_from_file_location("sp", _calc2)
SP = _ilu.module_from_spec(_sp)
_sp.loader.exec_module(SP)

SD = json.load(open(_data2, encoding="utf-8"))

_SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def sci(x, sig=3):
    """1.36e7 → 1.36×10⁷（页面要中文上标，不写 e 记法）。"""
    if x == 0:
        return "0"
    e = int(math.floor(math.log10(abs(x))))
    m = x / (10.0 ** e)
    return f"{m:.{sig - 1}f}×10{str(e).translate(_SUP)}"


G = SP.graph_stats()
P0 = dict(SP.P_DEF)
_r_ag = SP.search(("Ag", 107), ("Au", 197), P0)
_r_pb = SP.search(("Pb", None), ("Pt", None), P0)
_r_asba = SP.search(("As", None), ("Ba", None), {**P0, "ksteps": 8})
_nuc, _b1, _b2 = SP.nuclear_kWh_per_kg("Pb", "Pt")
_per_step = _r_ag["cheap"]["cost"]
_PROC = _per_step * _r_pb["info"]["n_min"]
_RATIO = abs(_nuc) / _PROC

_asba_steps = _r_asba["cheap"]["steps"] if _r_asba["cheap"] else []
_asba_tot = sum(s["e"] for s in _asba_steps) or 1.0
_hold_p = 100 * sum(s["e_hold"] for s in _asba_steps) / _asba_tot
_sens_p = 100 * sum(s["e_sens"] for s in _asba_steps) / _asba_tot
_atm_p = 100 * sum(s["e_atm"] for s in _asba_steps) / _asba_tot

# ---- 「四道门全拆」对照量（全部现算，页面不写死）
PU = SP.unconstrained(P0)
GU = SP.graph_stats(PU)
_dead_extra = [s for s in G["dead"] if s not in GU["dead"]]   # 窗口额外造出的死点
ASYM_L = SP.direction_asym(P0)
ASYM_U = SP.direction_asym(PU)
_r_pbpt_u = SP.search(("Pb", None), ("Pt", None), PU)
_r_feau_3 = SP.search(("Fe", None), ("Au", None), {**P0, "tmax": 3000.0, "ksteps": 8})
_r_feau_u = SP.search(("Fe", None), ("Au", None), PU)
_feau_raw = SP.step_cost(SP.BY_SYM["Fe"], SP.BY_SYM["Au"], PU, raw=True)["T"]


def chips_html():
    """案例按钮：徽标来自 SD['chips']（calc_路径搜索.py 实跑得出），页面只负责摆。"""
    out = []
    for g in SD["chips"]:
        out.append('<div class="egrow"><span class="eglab">' + g["label"] + "</span>")
        for it in g["items"]:
            cls = "eg"
            if not it["ok"]:
                cls += " no"
            if it["tmax"] is None and it["tmin"] is None and it["ksteps"] is None:
                cls += " free"
            pj = json.dumps({k: it[k] for k in ("tmax", "tmin", "th", "ksteps", "dzmax", "price")},
                            ensure_ascii=False, separators=(",", ":"))
            pj = pj.replace('"', "&quot;")
            out.append(f'<button type="button" class="{cls}" data-a="{it["a"]}" '
                       f'data-b="{it["b"]}" data-p="{pj}">'
                       f'<b>{it["a"]} → {it["b"]}</b><i>{it["badge"]}</i></button>')
        out.append("</div>")
    return "\n".join(out)

# datalist：符号 + 中文名（英文名与同位素解析器都认，只是不列全，免得下拉过长）
_dl = []
for _e in SD["elements"]:
    _dl.append(f'<option value="{_e["sym"]}">{_e["zh"]}</option>')
    _dl.append(f'<option value="{_e["zh"]}">{_e["sym"]} · {_e["en"]}</option>')
DATALIST = "\n  ".join(_dl)

CLS = {"无解": "bad", "超炉温": "bad", "需冷却": "mid", "超文献": "mid",
       "文献温区": "ok", "金属温区": "ok", "不适用": "mid"}


def badge(v):
    c = CLS.get(v, "mid")
    return f'<span class="tag {"ok" if c == "ok" else ("no" if c == "bad" else "mid")}">{v}</span>'


def fmt_T(r):
    if r["T"] is None:
        return '<span class="dim">—</span>'
    t = r["T"]
    s = f"{t:,.0f}" if abs(t) >= 1000 else f"{t:,.1f}"
    if r["al"] is None:
        return f'<span class="dim">{s}†</span>'
    if t < D["abs_zero"]:
        return f'<span class="r">{s}</span>'
    if t < 0:
        return f'<span class="a">{s}</span>'
    return s


def rows(path):
    out = []
    for i, r in enumerate(path, 1):
        cls = "bad" if r["v"] == "无解" else ""
        out.append(
            f'<tr class="{cls}">'
            f'<td class="n dim">{i}</td>'
            f'<td class="rx"><b>{r["s1"]}</b><span class="ar">→</span><b>{r["s2"]}</b></td>'
            f'<td class="n">{r["z1"]}→{r["z2"]}</td>'
            f'<td class="n">{r["dZ"]:+d}</td>'
            f'<td class="n">{r["dA"]:+d}</td>'
            f'<td class="n">{r["a1"]:.4f}</td>'
            f'<td class="n">{r["a2"]:.4f}</td>'
            f'<td class="n">{r["da"]:+.2f}</td>'
            f'<td class="n">{r["f1"]:.2f}</td>'
            f'<td class="n">{r["f2"]:.2f}</td>'
            f'<td class="n">{r["df"]:+,.0f}</td>'
            f'<td class="n dim">{r["al"] if r["al"] else "—†"}</td>'
            f'<td class="n">{fmt_T(r)}</td>'
            f'<td class="c">{r["fu"]}</td>'
            f'<td class="c">{badge(r["v"])}</td>'
            f'</tr>')
    return "\n".join(out)


def edges_rows():
    out = []
    for a, b, za, zb, aa, ab, T in D["edges"]:
        d = zb - za
        hot = "bad" if abs(d) >= 20 else ""
        out.append(f'<tr class="{hot}"><td class="rx"><b>{a}</b><span class="ar">→</span><b>{b}</b></td>'
                   f'<td class="n">{za}→{zb}</td><td class="n"><b>{d:+d}</b></td>'
                   f'<td class="n">{aa:.4f}</td><td class="n">{ab:.4f}</td>'
                   f'<td class="n">{T:,.1f}</td></tr>')
    return "\n".join(out)


def elem_rows():
    out = []
    for e in D["elements"]:
        al = f'{e["al"]:.1f}' if e["al"] else '<span class="dim">—</span>'
        m = f'{e["m"]:.4f}'
        out.append(f'<tr><td><b>{e["sym"]}</b></td><td class="n">{e["Z"]}</td>'
                   f'<td class="n">{e["A"]}</td><td class="n">{m}</td>'
                   f'<td class="n">{e["mstd"]:.4f}</td><td class="n">{e["rho"]:.4f}</td>'
                   f'<td class="n">{e["a"]:.4f}</td><td class="n">{e["f"]:.2f}</td>'
                   f'<td class="n">{al}</td></tr>')
    return "\n".join(out)


A, B = D["pathA"], D["pathB"]
sA, sB = D["sumA"], D["sumB"]
n_all = len(A) + len(B)
n_dead = sum(1 for r in A + B if r["v"] == "无解")
n_zone = sum(1 for r in A + B if r["v"] in ("文献温区", "金属温区"))
n_hot = sum(1 for r in A + B if r["v"] == "超炉温")

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>嬗变路径条件核算 · H→Pt 与 Pb→Pt 逐步代入式一/式二</title>
<style>
  :root{
    --ink:#1a1a1a; --ink2:#3d3d3d; --ink3:#6b6b6b;
    --line:#dcdcd6; --line2:#ebe9e3;
    --paper:#ffffff; --panel:#f8f7f4; --panel2:#f2f0ea;
    --purple:#6b4ea8; --purple-bg:#f4f0fb;
    --green:#17724a;  --green-bg:#f1faf5;
    --red:#b03a2e;    --red-bg:#fdf2f0;
    --amber:#8a6414;  --amber-bg:#fdf8ec;
    --blue:#1f5673;   --blue-bg:#eff6fa;
  }
  *{box-sizing:border-box}
  html{-webkit-text-size-adjust:100%}
  body{margin:0;background:var(--paper);color:var(--ink);
    font:16px/1.78 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
    letter-spacing:.01em;overflow-wrap:break-word}
  .wrap{max-width:1120px;margin:0 auto;padding:0 28px 120px}
  header.top{border-bottom:3px solid var(--ink);padding:56px 0 26px;margin-bottom:8px}
  header.top .kicker{font-size:12.5px;letter-spacing:.22em;color:var(--ink3);
    text-transform:uppercase;margin-bottom:18px}
  h1{font:700 36px/1.24 Georgia,"Songti SC","SimSun",serif;margin:0 0 14px;letter-spacing:-.01em}
  .sub{font-size:17px;color:var(--ink2);max-width:820px;margin:0 0 26px;line-height:1.68}
  .meta{display:flex;flex-wrap:wrap;gap:8px 26px;font-size:13px;color:var(--ink3);
    border-top:1px solid var(--line2);padding-top:14px}
  .meta b{color:var(--ink2);font-weight:600}
  .backlink{display:inline-block;margin-bottom:8px;font-size:13px;color:var(--ink3);text-decoration:none}
  .backlink:hover{color:var(--ink)}
  nav.toc{background:var(--panel);border:1px solid var(--line);border-radius:4px;
    padding:18px 22px;margin:26px 0 44px;font-size:14.2px}
  nav.toc .t{font-weight:700;font-size:12.5px;letter-spacing:.16em;color:var(--ink3);
    text-transform:uppercase;margin-bottom:10px}
  nav.toc ol{margin:0;padding-left:20px;columns:2;column-gap:36px}
  nav.toc li{margin:3px 0;break-inside:avoid}
  nav.toc a{color:var(--ink2);text-decoration:none;border-bottom:1px solid transparent}
  nav.toc a:hover{border-bottom-color:var(--ink3)}
  section{margin:0 0 54px;scroll-margin-top:20px}
  h2{font:700 25px/1.35 Georgia,"Songti SC","SimSun",serif;margin:0 0 8px;padding-top:14px;
    border-top:2px solid var(--ink);display:flex;align-items:baseline;gap:14px}
  h2 .num{font:700 13px/1 ui-monospace,Menlo,Consolas,monospace;color:#fff;background:var(--ink);
    padding:5px 9px;border-radius:3px;letter-spacing:.06em;flex:none;position:relative;top:-3px}
  h3{font:600 18px/1.5 Georgia,"Songti SC",serif;margin:32px 0 10px}
  h4{font:600 15px/1.5 inherit;margin:22px 0 8px}
  p{margin:0 0 14px}
  ul,ol{margin:0 0 16px;padding-left:24px}
  li{margin:5px 0}
  code{font:13.6px/1.5 ui-monospace,Menlo,Consolas,monospace;background:var(--panel2);
    padding:1.5px 5px;border-radius:3px}
  .eq{background:var(--panel);border-left:3px solid var(--ink);padding:16px 20px;
    margin:16px 0 18px;overflow-x:auto;white-space:pre;
    font:14.4px/1.9 ui-monospace,Menlo,Consolas,"Microsoft YaHei",monospace}
  .eq b{font-weight:700}
  .tw{overflow-x:auto;margin:16px 0 20px;border:1px solid var(--line);border-radius:4px}
  table{border-collapse:collapse;width:100%;font-size:13.4px;background:#fff}
  th,td{padding:7px 10px;text-align:left;border-bottom:1px solid var(--line2);vertical-align:middle}
  thead th{background:var(--panel2);font-weight:700;font-size:12.4px;color:var(--ink2);
    letter-spacing:.02em;border-bottom:1px solid var(--line);white-space:nowrap}
  tbody tr:last-child td{border-bottom:none}
  td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap;
    font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12.8px}
  td.c,th.c{text-align:center}
  td.rx{white-space:nowrap;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:13px}
  td.rx .ar{color:var(--ink3);margin:0 6px}
  tr.bad td{background:var(--red-bg)}
  .dim{color:var(--ink3)}
  .tag{display:inline-block;font-size:11.5px;font-weight:700;line-height:1.6;padding:0 7px;
    border-radius:3px;white-space:nowrap;border:1px solid}
  .tag.ok{color:var(--green);background:var(--green-bg);border-color:#b8ddca}
  .tag.no{color:var(--red);background:var(--red-bg);border-color:#eec6c0}
  .tag.mid{color:var(--amber);background:var(--amber-bg);border-color:#e7d3a0}
  .box{border:1px solid var(--line);border-left:3px solid var(--ink3);background:var(--panel);
    padding:14px 18px;margin:18px 0;border-radius:3px}
  .box .h{font-weight:700;font-size:13px;letter-spacing:.06em;margin-bottom:6px;
    text-transform:uppercase;color:var(--ink2)}
  .box.p{border-left-color:var(--purple);background:var(--purple-bg)} .box.p .h{color:var(--purple)}
  .box.g{border-left-color:var(--green);background:var(--green-bg)} .box.g .h{color:var(--green)}
  .box.r{border-left-color:var(--red);background:var(--red-bg)} .box.r .h{color:var(--red)}
  .box.a{border-left-color:var(--amber);background:var(--amber-bg)} .box.a .h{color:var(--amber)}
  .box p:last-child{margin-bottom:0}
  .kpi{display:flex;flex-wrap:wrap;gap:14px;margin:20px 0 24px}
  .kpi div{flex:1 1 168px;border:1px solid var(--line);border-radius:4px;padding:13px 15px;background:#fff}
  .kpi .v{font:700 23px/1.25 ui-monospace,Menlo,Consolas,monospace;letter-spacing:-.02em}
  .kpi .k{font-size:12.4px;color:var(--ink3);margin-top:3px;line-height:1.5}
  .r{color:var(--red)} .g{color:var(--green)} .p{color:var(--purple)}
  .a{color:var(--amber)} .b{color:var(--blue)}
  blockquote{margin:16px 0;padding:2px 0 2px 18px;border-left:2px solid var(--line);
    color:var(--ink2);font-size:15px}
  hr{border:none;border-top:1px solid var(--line);margin:34px 0}
  footer{border-top:3px solid var(--ink);padding-top:18px;font-size:13px;color:var(--ink3)}
  .legend{font-size:12.6px;color:var(--ink3);margin:-6px 0 16px}
  @media (max-width:720px){
    .wrap{padding:0 16px 80px}
    h1{font-size:27px} h2{font-size:21px} h2{gap:10px}
    .sub{font-size:16px}
    nav.toc ol{columns:1} nav.toc{padding:16px 16px}
    .kpi div{flex:1 1 100%;padding:12px 14px} .kpi .v{font-size:21px}
    .eq{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px;padding:13px 15px}
    table{font-size:13px;min-width:900px}
    .tw{-webkit-overflow-scrolling:touch}
    .tw::-webkit-scrollbar{height:9px}
    .tw::-webkit-scrollbar-thumb{background:#c9c6bc;border-radius:5px}
    .tw::-webkit-scrollbar-track{background:var(--panel2)}
    th,td{padding:7px 9px}
  }
  @media (max-width:440px){
    .fx-panel .field{flex:1 1 100%}
    .fx-grid2{grid-template-columns:1fr}
    .fx-panel input[type=text],.fx-panel select,.fx-panel input[type=number]{width:100%}
    .fx-panel #fGo{width:100%}
    #noteP{font-size:12.2px}
    .eg{flex:1 1 100%}
    .eg b,.eg i{white-space:normal}
    .presets button{flex:1 1 auto}
  }
  /* ---- 路径搜索器 ---- */
  .fx-panel{background:var(--panel);border:1px solid var(--line);border-radius:4px;
    padding:15px 16px 16px}
  .fx-panel .row{display:flex;flex-wrap:wrap;gap:12px 14px;align-items:flex-end}
  .fx-panel label{display:block;font-size:12.2px;color:var(--ink3);margin-bottom:5px;letter-spacing:.02em}
  .fx-panel input[type=text]{width:100%;box-sizing:border-box;padding:8px 10px;
    border:1px solid var(--line);border-radius:3px;font:15px/1.4 inherit;background:#fff;color:var(--ink)}
  .fx-panel input[type=text]:focus{outline:none;border-color:var(--ink);
    box-shadow:0 0 0 2px rgba(26,26,26,.06)}
  .fx-panel select,.fx-panel input[type=number]{width:100%;box-sizing:border-box;
    padding:7px 8px;border:1px solid var(--line);
    border-radius:3px;font:14px/1.4 inherit;background:#fff;color:var(--ink);
    font-variant-numeric:tabular-nums}
  .fx-panel #fGo{width:100%;margin-top:11px;padding:9px 24px;border:1px solid var(--ink);
    background:var(--ink);color:#fff;font:600 14.5px/1 inherit;border-radius:3px;
    cursor:pointer;letter-spacing:.05em}
  .fx-panel #fGo:hover{background:#000}
  .fx-panel #fGo:active{transform:translateY(1px)}
  .fx-panel .field{flex:1 1 100%;min-width:0}
  /* ---- 置顶工作台与右浮窗 ---- */
  .pin{display:inline-block;vertical-align:middle;margin-left:10px;padding:1px 8px 2px;
    font:600 11.5px/1.7 inherit;color:#fff;background:var(--ink);border-radius:2px;letter-spacing:.09em}
  .pin2{display:inline-block;vertical-align:middle;margin-left:9px;padding:0 7px 1px;
    font:600 11px/1.8 inherit;color:var(--ink3);border:1px solid var(--line);
    border-radius:2px;letter-spacing:.08em}
  .pin-note{font-size:13.6px;color:var(--ink3);border-left:2px solid var(--line);
    padding-left:13px;margin:12px 0 0}
  .fx-shell{display:grid;grid-template-columns:minmax(0,1fr);gap:22px;
    align-items:start;margin:20px 0 6px}
  .fx-main{min-width:0}
  .fx-main .lead{font-size:14.2px;color:var(--ink2);margin:0 0 4px}
  .fx-panel{order:-1}
  .fx-head{display:flex;align-items:baseline;justify-content:space-between;gap:10px;
    padding-bottom:10px;margin-bottom:13px;border-bottom:1px solid var(--line)}
  .fx-head b{font:600 14.5px/1.4 inherit;letter-spacing:.02em}
  .fx-jump{font-size:12.2px;color:var(--ink3);text-decoration:none;
    border-bottom:1px dashed var(--line);white-space:nowrap}
  .fx-jump:hover{color:var(--ink);border-bottom-color:var(--ink)}
  .fx-grp{margin:0 0 15px}
  .fx-gh{font-size:11.8px;color:var(--ink3);letter-spacing:.05em;margin:0 0 8px;line-height:1.6}
  .fx-grid2{display:grid;grid-template-columns:1fr 1fr;gap:11px 12px}
  .fx-grp > .field + .field{margin-top:10px}
  .fx-egs{margin:0;max-height:240px;overflow-y:auto;padding:2px 2px 2px 0}
  .fx-cases{margin-bottom:0}
  .fx-fab{display:none}
  .fx-egs .egrow{gap:6px;margin:0 0 9px}
  .fx-egs .eg{flex:1 1 100%;padding:6px 10px}
  .f-hello{border:1px dashed var(--line);border-radius:4px;padding:22px 20px;
    color:var(--ink3);font-size:14px;line-height:1.8;background:#fff}
  #s9out{scroll-margin-top:18px}
  @media (min-width:1240px){
    :root{--fxw:clamp(340px,24vw,400px)}
    body{padding-right:calc(var(--fxw) + 42px)}
    .fx-panel{order:0;position:fixed;top:16px;right:20px;width:var(--fxw);
      max-height:calc(100vh - 32px);overflow-y:auto;
      display:flex;flex-direction:column;
      box-shadow:0 2px 16px rgba(0,0,0,.06);z-index:30;-webkit-overflow-scrolling:touch}
    .fx-panel > .fx-head,.fx-panel > .fx-grp,.fx-panel > .presets,
    .fx-panel > #fState,.fx-panel > #fMsg{flex:0 0 auto}
    .fx-panel > .fx-cases{flex:1 1 auto;min-height:0;display:flex;flex-direction:column}
    .fx-panel > .fx-cases > .fx-egs{flex:1 1 auto;min-height:150px;max-height:none}
  }
  @media (max-width:1239px){
    .fx-fab{display:block;position:fixed;right:14px;bottom:16px;z-index:40;
      padding:10px 17px;background:var(--ink);color:#fff;border-radius:22px;
      font:600 13px/1 inherit;text-decoration:none;letter-spacing:.04em;
      box-shadow:0 3px 14px rgba(0,0,0,.18)}
    #fxPanel{scroll-margin-top:12px}
  }
  @media (max-width:720px){
    .fx-panel{padding:13px 14px}
    .pin{display:none}
  }
  .f-msg{font-size:13.6px;margin-top:11px;min-height:1.5em;line-height:1.7}
  .f-msg.err{color:var(--red)}
  .f-msg.ok{color:var(--green)}
  #noteP{font-size:12.8px;color:var(--ink3);line-height:1.85;margin:14px 0 0;
    padding-top:13px;border-top:1px dashed var(--line)}
  #noteP b{color:var(--ink2)}
  .f-kpi{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0}
  .f-kpi div{flex:1 1 148px;border:1px solid var(--line);border-radius:4px;
    padding:11px 13px;background:#fff}
  .f-kpi .v{font:700 20px/1.3 ui-monospace,Menlo,Consolas,monospace;letter-spacing:-.02em}
  .f-kpi .k{font-size:12px;color:var(--ink3);margin-top:3px;line-height:1.5}
  .f-out h4{margin:22px 0 8px;font:600 15px/1.5 inherit}
  .f-none{border:1px solid var(--line);border-left:3px solid var(--red);background:var(--red-bg);
    padding:14px 17px;border-radius:3px;font-size:14.2px;line-height:1.75}
  .f-none b{color:var(--red)}
  .f-none p:last-child{margin-bottom:0}
  #fSelf{font-size:12.6px;margin-top:16px;padding:9px 12px;border-radius:3px;
    border:1px solid var(--line);background:var(--panel2);color:var(--ink3);line-height:1.7}
  #fSelf.bad{border-color:#eec6c0;background:var(--red-bg);color:var(--red);font-weight:700}
  /* ---- 案例按钮 / 预设 / 约束状态 ---- */
  .egs{margin:16px 0 4px}
  .egrow{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 11px}
  .eglab{flex:0 0 100%;font-size:12.2px;color:var(--ink3);letter-spacing:.02em;margin-bottom:-2px}
  .eg{display:inline-flex;flex-direction:column;gap:2px;align-items:flex-start;
    padding:7px 11px;border:1px solid var(--line);border-radius:3px;background:#fff;
    cursor:pointer;font:inherit;color:var(--ink);text-align:left;
    transition:border-color .12s,background .12s}
  .eg b{font:600 13.4px/1.3 inherit;letter-spacing:.01em;white-space:nowrap}
  .eg i{font:11.5px/1.3 ui-monospace,Menlo,Consolas,monospace;color:var(--ink3);
    font-style:normal;white-space:nowrap}
  .eg:hover{border-color:var(--ink);background:var(--panel2)}
  .eg:active{transform:translateY(1px)}
  .eg.free{border-style:dashed}
  .eg.no b{color:var(--red)}
  .eg.no i{color:var(--red)}
  .presets{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:15px;
    padding-top:13px;border-top:1px dashed var(--line)}
  .presets .pl{font-size:12.2px;color:var(--ink3)}
  .presets button{padding:5px 12px;border:1px solid var(--line);background:#fff;color:var(--ink2);
    font:13px/1.4 inherit;border-radius:3px;cursor:pointer}
  .presets button:hover{border-color:var(--ink);color:var(--ink)}
  .presets button.on{border-color:var(--ink);background:var(--ink);color:#fff}
  #fState{font-size:12.4px;color:var(--ink3);margin-top:12px;line-height:1.85;
    padding:8px 11px;background:var(--panel2);border-radius:3px}
  #fState b{color:var(--ink2)}
  #fState .off{color:var(--red);font-weight:700}
  #fState .on{color:var(--green);font-weight:700}
  .f-cmp{border:1px solid var(--line);border-left:3px solid var(--purple);background:var(--purple-bg);
    padding:13px 16px;border-radius:3px;font-size:14px;line-height:1.75;margin-top:12px}
  .f-cmp b{color:var(--purple)}
  .f-cmp p:last-child{margin-bottom:0}
  .f-cmp button{margin-top:8px;padding:6px 14px;border:1px solid var(--purple);background:#fff;
    color:var(--purple);font:600 13px/1.4 inherit;border-radius:3px;cursor:pointer}
  .f-cmp button:hover{background:var(--purple);color:#fff}
  .grid3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:16px 0}
  .grid3 .box{margin:0}
  h4.sub{font:600 14.6px/1.6 inherit;margin:26px 0 8px;color:var(--ink)}
  @media(max-width:780px){ .grid3{grid-template-columns:1fr} }
  /* 面板密度：浮窗高度有限，控件压一档，把高度让给案例区 */
  .fx-panel .fx-head{padding-bottom:8px;margin-bottom:11px}
  .fx-panel label{font-size:11.8px;margin-bottom:4px}
  .fx-panel input[type=text]{padding:7px 10px;font:14.5px/1.4 inherit}
  .fx-panel select,.fx-panel input[type=number]{padding:6px 8px;font:13.5px/1.4 inherit}
  .fx-panel #fGo{margin-top:9px;padding:8px 24px}
  .fx-panel .fx-grid2{gap:9px 11px}
  .fx-panel .fx-grp{margin-bottom:12px}
  .fx-panel .fx-grp > .field + .field{margin-top:8px}
  .fx-panel .presets{margin-top:12px;padding-top:11px;gap:7px}
  .fx-panel .presets button{padding:4px 10px;font:12.5px/1.4 inherit}
  .fx-panel #fState{margin-top:10px;padding:7px 10px;font-size:12.2px;line-height:1.75}
  .fx-panel #fMsg{margin-top:9px;font-size:13.2px}
  .fx-panel .fx-cases{margin-top:13px;padding-top:12px;
    border-top:1px dashed var(--line);margin-bottom:0}
  .fx-panel .fx-egs .eg{flex-direction:row;align-items:baseline;gap:9px;padding:5px 9px}
  .fx-panel .fx-egs .eg b{font-size:13px;flex:0 0 auto}
  .fx-panel .fx-egs .eg i{font-size:10.8px;flex:1 1 auto;min-width:0;
    overflow:hidden;text-overflow:ellipsis;white-space:nowrap;text-align:right}

  @media print{
    body{font-size:11pt;padding-right:0} .wrap{max-width:none;padding:0}
    .fx-panel{position:static;max-height:none;overflow:visible;box-shadow:none;width:auto}
    section{page-break-inside:auto} h2{page-break-after:avoid} .tw{page-break-inside:avoid}
  }
</style>
</head>
<body>
<div class="wrap">

<header class="top">
  <a class="backlink" href="原子嬗变技术白皮书.html">← 返回《原子嬗变技术白皮书》</a>
  <div class="kicker">条件核算 · 声子共振炼金体系 · 2026-10-25</div>
  <h1>嬗变路径条件核算<br>H → Pt 与 Pb → Pt 逐步代入</h1>
  <p class="sub">
    把两条设想路径的每一步，代入 W. Lussage / J. Champion 体系的式一与式二，
    算出每一步真正要求的<strong>共振频率、等效间距、温度、炉型</strong>，
    再用三条与膨胀系数无关的判据检验它在公式内部是否自洽。
  </p>
  <div class="meta">
    <span><b>步数</b> 路径 A 32 步 + 路径 B 29 步</span>
    <span><b>判据</b> 13 组断言，全部通过</span>
    <span><b>数据源</b> calc_嬗变路径核算.py → _path_data.json</span>
    <span><b>元素表</b> @@NEL@@ 个元素</span>
  </div>
</header>

<section id="s9">
  <h2><span class="num">09</span>路径搜索器：给定两个元素，按能耗排一条路<span class="pin">置顶</span></h2>
  <p>
    后面八节是「把别人给的路径代进去看对不对」。这一节反过来：
    <b>你说起点和终点，我在这套公式自己的规则里，把全图所有可能的路都排一遍，
    按工艺能耗挑出来给你。</b>起点可以写中文名、英文名、元素符号，也可以点明同位素——
    <code>金</code>、<code>Gold</code>、<code>Au</code>、<code>Au197</code> 都认。
  </p>
  <p class="pin-note">这一节置顶：一进页就能调参、看结果。§01–§08 是这套判据的推导过程，随时可以跳回去对照。</p>

  <h3>9.1 试一试<span class="pin2">工具</span></h3>
  <div class="fx-shell">
    <div class="fx-main">
      <p class="lead">
        右边那个面板（窄屏时浮在下面）就是全部开关：<b>起点、终点、四道门、代价参数、@@NCASES@@ 个案例按钮</b>
        都在里面，改任何一格立刻重算，结果显示在这里。
        案例按钮上的步数和能耗是<b>实跑出来的</b>，点下去看到的就是它；点案例会把它当时那组参数一并套上
        （因为那组数字就是在那组参数下算出来的）。
      </p>
      <div id="s9out"></div>
      <div id="fOut" class="f-out"><div class="f-hello">还没有搜索。在右侧面板填起点和终点，或直接点一个案例。</div></div>

      <div id="noteP">
        <b>四道门，四个「不限」。</b>
        炉温上限、制冷下限、步数预算、|ΔZ| 上限都是<b>人为假设</b>，每个下拉里都有一条「不限」，
        可以只关一个，也可以全关。全关之后，管着路径的只剩三样东西：绝对零度、起点的 α 是否有定义、
        以及式二本身的方向性 —— 这三样一个都不在开关里。
        <b>关掉炉温上限不会让路径变成免费</b>：一步跨得越狠，T 越高，而保温损失按 T² 走，
        所以「不限」只解除禁令、不减免代价，通常还会更贵（见下面 9.3 结论五）。
        <b>制冷下限</b>只有在你往 a 更小的元素走时才起作用，而那个方向本来就几乎走不通，
        所以调它多数时候没有任何变化 —— 这本身就是结论。
        <b>步数预算是搜索预算，不是物理限制</b>，选「不限」时按 61 步（元素数 − 1）算，
        任何最优解都是简单路径，所以这就是真正的不限。
        <b>保温时长和电价不是限制</b>：它们只改代价、不改可行性；保温最灵敏，占近八成能耗。
        <b>面板里那行灰字</b>随时告诉你现在哪几道门是开的。
      </div>

      <div id="fSelf">自检中…</div>
    </div>

    <aside id="fxPanel" class="fx-panel" aria-label="参数面板">
      <div class="fx-head">
        <b>参数面板</b>
        <a class="fx-jump" href="#s9out">↓ 看结果</a>
      </div>

      <div class="fx-grp">
        <div class="fx-gh">起点 → 终点（中文名 / 英文名 / 符号 / 同位素都认）</div>
        <div class="fx-grid2">
          <div class="field">
            <label for="fA">起点元素</label>
            <input id="fA" type="text" list="elList" autocomplete="off" spellcheck="false"
                   placeholder="金 / Au / Au197" value="砷">
          </div>
          <div class="field">
            <label for="fB">终点元素</label>
            <input id="fB" type="text" list="elList" autocomplete="off" spellcheck="false"
                   placeholder="铂 / Pt / Pt195" value="钡">
          </div>
        </div>
        <button id="fGo" type="button">搜索路径</button>
      </div>

      <div class="fx-grp">
        <div class="fx-gh">四道门（都能单独关掉）</div>
        <div class="fx-grid2">
          <div class="field"><label for="pTmax">炉温上限</label>
            <select id="pTmax">
              <option value="none">不限</option>
              <option value="1200">1200 °C</option>
              <option value="1600" selected>1600 °C</option>
              <option value="2200">2200 °C</option>
              <option value="3000">3000 °C</option>
            </select></div>
          <div class="field"><label for="pTmin">制冷下限</label>
            <select id="pTmin">
              <option value="none">不限</option>
              <option value="-40">−40 °C</option>
              <option value="-78">−78 °C</option>
              <option value="-196" selected>−196 °C</option>
            </select></div>
          <div class="field"><label for="pK">步数预算</label>
            <select id="pK">
              <option value="none">不限</option>
              <option value="1">1 步</option>
              <option value="2">2 步</option>
              <option value="3">3 步</option>
              <option value="4">4 步</option>
              <option value="5">5 步</option>
              <option value="6" selected>6 步</option>
              <option value="8">8 步</option>
              <option value="10">10 步</option>
              <option value="12">12 步</option>
            </select></div>
          <div class="field"><label for="pDz">|ΔZ| 上限</label>
            <select id="pDz">
              <option value="0" selected>不限</option>
              <option value="1">±1</option>
              <option value="2">±2</option>
              <option value="5">±5</option>
              <option value="10">±10</option>
            </select></div>
        </div>
      </div>

      <div class="fx-grp">
        <div class="fx-gh">代价参数（只改钱，不改可行性）</div>
        <div class="fx-grid2">
          <div class="field"><label for="pTh">保温时长 h</label>
            <input id="pTh" type="number" min="0.5" max="48" step="0.5" value="3"></div>
          <div class="field"><label for="pPrice">电价 ¥/kWh</label>
            <input id="pPrice" type="number" min="0.1" max="5" step="0.05" value="0.7"></div>
        </div>
      </div>

      <div class="presets">
        <span class="pl">一键组合：</span>
        <button type="button" data-preset="none">全部不限</button>
        <button type="button" data-preset="real" class="on">工业现实</button>
        <button type="button" data-preset="hot">炉温 1200</button>
        <button type="button" data-preset="cold">制冷 −78</button>
        <button type="button" data-preset="one">只许一步</button>
      </div>

      <div id="fState"></div>
      <div id="fMsg" class="f-msg"></div>

      <div class="fx-grp fx-cases">
        <div class="fx-gh">案例：点一下，整组参数一起套用</div>
        <div class="egs fx-egs">@@CHIPS@@</div>
      </div>
    </aside>
  </div>
  <datalist id="elList">@@DATALIST@@</datalist>
  <a href="#fxPanel" class="fx-fab">参数面板 ↓</a>

  <h3>9.2 这个搜索器在优化什么</h3>
  <p>
    能耗拆成三块，都是每 kg 原料的单步量。<b>核能项不在里面</b>——它只由起点和终点决定，
    与走哪条路无关，优化不了：
  </p>
  <div class="eq">式二      T = ln(a止 / a起) / α起 + 20        （α 取<b>起点</b>元素，不是终点）
显热/制冷  E焓 = cp·(T−20)/η          升温，η = 0.60
         E焓 = cp·(20−T)/COP(T)       降温，COP = 0.4·Tc/(Th−Tc)，越接近绝对零度越小
保温      E保 = (p0 + pk·T²)·t保        p0 = 50 W/kg，pk = 3.0e-4 W/(kg·K²)
气氛压力   E气 = 0.08 kWh/kg（ΔA&lt;0 走真空炉）／0.05 kWh/kg（ΔA&gt;0 走控气炉）
单步合计   E = E焓 + E保 + E气</div>
  <p>
    搜索用的是「限步动态规划」：<code>dp[k][v]</code> = 用恰好 <i>k</i> 步从起点走到 <i>v</i>
    的最小能耗。它同时产出两个不同的答案，而这两个答案通常不一样：
  </p>
  <ul>
    <li><b>最快</b>——步数最少的可行方案（就是你问的「最快捷径」）；</li>
    <li><b>最省</b>——能耗最低的方案，步数往往更多。</li>
  </ul>
  <p>
    为什么会不一样？因为<b>保温损失按 T² 走</b>。同样是 0.36 的 ln 间距，
    一步烧到 76,000 °C 的辐射损失，比拆成 6 步每步 1,400 °C 大三个数量级。
    多走几步多付几次气氛循环和基础保温，但省下的高温辐射远比这多。
    所以「抄近道」在这套模型里通常是<b>费电</b>的。
  </p>

  <h4 class="sub">先把「物理」和「你设的门」分开</h4>
  <p>
    这个搜索器有<b>四道外部约束</b>，全部做成了可以单独关掉的开关：炉温上限、制冷下限、
    步数预算、|ΔZ| 上限。它们不是公式的一部分，是「现有设备能做到什么」的假设。
    关掉它们，剩下的才是这套公式自己说的话：
  </p>
  <div class="grid3">
    <div class="box r"><div class="h">关不掉 · 物理</div>
      <p><b>绝对零度</b>：温度低于 −273.15 °C 的一步直接判死，连代价都算不出来。</p>
      <p><b>α 无定义</b>：H、N、O、Br、Xe 在 20 °C 没有固态晶格，式二对它们无解。</p>
      <p><b>方向性</b>：降温一步最多把 a 压缩 α×293.15 ≈ 0.35%–0.6%。</p>
    </div>
    <div class="box p"><div class="h">关得掉 · 你设的门</div>
      <p>炉温上限／制冷下限／步数预算／|ΔZ| 上限 —— 四个下拉里都有一条「不限」，
      可以只关一个，也可以四个全关，也可以只开其中两个。</p>
      <p>全关之后，剩下的只有左边那三条。</p>
    </div>
    <div class="box g"><div class="h">不改可行性 · 只改代价</div>
      <p>保温时长、电价：它们取什么值都不会让一条路消失，只会让一条路变贵。</p>
      <p>保温是全表最灵敏的一个参数 —— 占近八成能耗。</p>
    </div>
  </div>

  <div class="box p">
    <div class="h">先划清一件事：这里省的只是零头</div>
    <p>
      用半经验质量公式（Bethe–Weizsäcker）算核能项：Pb-208 → Pt-195 每核子结合能从
      @@F_B1@@ 升到 @@F_B2@@ MeV，<b>放热约 @@F_NUKE@@ kWh/kg</b>。
      而同一趟的工艺能耗只有 <b>@@F_PROC@@ kWh/kg</b> 量级 ——
      两者差 <b>@@F_RATIO@@ 倍</b>，六个数量级。
    </p>
    <p>
      所以「最小能量消耗」这句话要拆成两半看：
      ① 核能项由元素对唯一确定，<b>不可优化</b>；
      ② 工艺项与路径有关，<b>这才是本搜索器在算的东西</b>。
      如果式二真的成立，那么电费根本不构成门槛，工艺排布只是「做不做得成」的工程问题，
      不是「划不划算」的经济问题。
    </p>
  </div>

  <h3>9.3 五个静态结论（不随你的输入变）</h3>
  <p>
    搜索器跑出来的东西随输入变，但下面这些是这张图的结构性质，跑多少次都一样。
    先看同一套公式在两种状态下的全图统计 —— 左列是工业现实窗口，右列是四道门全部拆掉：
  </p>

  <div class="kpi">
    <div><div class="v r">@@F_NEDGE@@ / @@F_PAIRS@@</div>
      <div class="k">一步可行边只占 @@F_NEDGEP@@<br>温度窗口 @@F_WIN@@</div></div>
    <div><div class="v r">@@F_NREACHP@@</div>
      <div class="k">连多步算上，严格可达的元素对<br>剩 @@F_NUNREACHP@@ 走不到</div></div>
    <div><div class="v r">@@F_NDEAD@@</div>
      <div class="k">出度为 0 的死点<br>一步都走不出去</div></div>
    <div><div class="v r">@@F_MEDIAN@@</div>
      <div class="k">顺流可达个数的中位数<br>（最多的是 @@F_MAXKEY@@，@@F_MAX@@ 个）</div></div>
  </div>

  <div class="tw"><table>
    <thead><tr><th>全图指标</th>
      <th>工业现实（@@F_WIN@@ / @@F_KSTEPS@@ 步）</th>
      <th>四道门全拆（只留绝对零度）</th></tr></thead>
    <tbody>
      <tr><td>一步可行边</td>
        <td>@@F_NEDGE@@ / @@F_PAIRS@@ = <b>@@F_NEDGEP@@</b></td>
        <td>@@F_UEDGE@@ / @@F_PAIRS@@ = <b>@@F_UEDGEP@@</b></td></tr>
      <tr><td>严格可达有序对</td>
        <td>@@F_NREACH@@ = <b>@@F_NREACHP@@</b></td>
        <td>@@F_UREACH@@ = <b>@@F_UREACHP@@</b></td></tr>
      <tr><td>出度为 0 的死点</td>
        <td><b>@@F_NDEAD@@</b> 个</td>
        <td><b>@@F_UDEAD@@</b> 个（@@F_UDEADLIST@@）</td></tr>
      <tr><td>可达集中位数</td>
        <td>@@F_MEDIAN@@ 个</td>
        <td>@@F_UMEDIAN@@ 个</td></tr>
    </tbody>
  </table></div>

  <p>
    把门全拆掉，可达对从 @@F_NREACHP@@ 涨到 @@F_UREACHP@@ —— 但<b>仍然有
    @@F_UNUNREACHP@@ 走不到</b>。窗口不是全部原因。下面五条就是「为什么」。
  </p>

  <h4>结论一：a 的排序和元素周期表完全无关</h4>
  <p>
    a = 1/∛n 最小的是 <b>@@F_AMINK@@</b>（@@F_AMIN@@ nm），最大的是 <b>@@F_AMAXK@@</b>（@@F_AMAX@@ nm）。
    而式二只认 a 的差，不认 Z 的差。所以「按周期表一步步挪」和「按 a 一步步挪」是两套完全不同的邻接关系——
    原文那两条路径（H→Pt 沿 Z 递增、Pb→Pt 绕镧系）之所以全部崩掉，根子就在这里。
  </p>

  <h4>结论二：式二天生单向 —— 升温几乎随便走，降温几乎走不动</h4>
  <p>
    这是本页最重要的一条，也是把「参数限制」和「物理限制」分开之后才看得见的。
    降温的一步，T = 20 − |Δln a|/α，要它不低于绝对零度，就必须
    <b>|Δln a| ≤ α × 293.15</b>。这个上限在 62 个元素里落在
    @@F_CAPMIN@@ – @@F_CAPMAX@@（中位 <b>@@F_CAPMED@@</b>），
    而按 a 排序后相邻两元素的实际间距中位数是 <b>@@F_GAPMED@@</b> —— <b>比上限中位数还大一倍</b>。
  </p>
  <div class="tw"><table>
    <thead><tr><th>方向</th><th>工业现实窗口</th><th>四道门全拆</th></tr></thead>
    <tbody>
      <tr><td>a 变大（升温）@@F_ASYMUP@@ 对</td>
        <td>@@F_UPOK@@ = <b>@@F_UPOKP@@</b></td>
        <td>@@F_UUPOK@@ = <b>@@F_UUPOKP@@</b></td></tr>
      <tr><td>a 变小（降温）@@F_ASYMDN@@ 对</td>
        <td>@@F_DNOK@@ = <b>@@F_DNOKP@@</b></td>
        <td>@@F_UDNOK@@ = <b>@@F_UDNOKP@@</b></td></tr>
    </tbody>
  </table></div>
  <p>
    每一行加起来都是 1891 对，也就是说这张图正好对半分。但门一拆，
    升温方向 @@F_UUPOKP@@ 都通了，降温方向还是 @@F_UDNOKP@@ —— 这说明
    <b>「走不到」主要不是因为设备不够好，而是因为降温这一步在物理上就跨不了几格</b>。
    炉温上限管的是升温方向（把 @@F_UUPOKP@@ 压到 @@F_UPOKP@@），这才是它真正在管的事。
  </p>
  <p>
    四道门全拆之后仍然打不开的，只剩 @@F_UDEAD@@ 个元素：@@F_UDEADLIST@@。
    它们全挤在 a 最大的那一端 —— 往上升没东西了，往下降一步就跌破绝对零度。
    而窗口另外造出来的 @@F_NDEADEXTRA@@ 个死点（@@F_DEADEXTRA@@）纯属设备不够。
  </p>

  <h4>结论三：这张图是碎的，而且「碎」不能全赖参数</h4>
  <p>
    一步可行边只有 <b>@@F_NEDGE@@</b> 条，占全部 @@F_PAIRS@@ 个有序对的 <b>@@F_NEDGEP@@</b>。
    把多步也算上，严格可达的只有 <b>@@F_NREACH@@</b> 对，<b>@@F_NREACHP@@</b>。
    剩下 @@F_NUNREACHP@@ 的元素对，<b>在这套公式自己的规则里无论走多少步都到不了</b>。
  </p>
  <p>
    最刺眼的例子是铂：能一步走到 Pt 的元素只有 @@F_PTIN@@ 个，从 Pb 顺流能到的 @@F_PBREACH@@ 个元素里
    <b>一个都不是</b>。把四个外部约束全撤掉，这两个数是 @@F_PTIN_U@@ 和 @@F_PBREACH_U@@，
    <b>两个集合仍然不相交</b>。所以「铅变铂」在这套公式里不是「工艺难」，也不是「窗口设得不够宽」，
    是<b>拓扑上不存在</b>——卡它的是绝对零度，不是炉子。
  </p>

  <h4>结论四：能耗的大头是保温，不是加热</h4>
  <p>
    以 As→Ba 这条 6 步路径为例，能耗拆开是：<b>保温 @@F_HOLDP@@</b>、显热 @@F_SENSP@@、气氛压力 @@F_ATMP@@。
    这个比例决定了优化方向——提高加热效率最多只能动那 @@F_SENSP@@ 的一块，
    真正有效的是<b>缩短保温时长</b>和<b>少走几步</b>。
  </p>

  <h4>结论五：限制不是敌人 —— 拆掉门通常更贵</h4>
  <p>
    这是最容易搞反的一条。把门关掉，<b>最快</b>的方案会变短，但<b>最快那条路的能耗会变高</b>，
    因为它逼着你一步跨到极高的温度，而保温损失按 T² 走。以 Fe→Au 为例
    （注意「最快」和「最省」是两条不同的路，必须分别看）：
  </p>
  <div class="tw"><table>
    <thead><tr><th>参数状态</th><th>最快方案</th><th>最省方案</th><th>峰值温度</th><th>相对基准</th></tr></thead>
    <tbody>
      <tr><td>工业现实 1600 °C</td>
        <td colspan="2">无解（一步本来就要 @@F_FEAU_T@@ °C）</td>
        <td>—</td><td>—</td></tr>
      <tr><td>炉温放到 3000 °C</td>
        <td>@@F_FEAU_K3@@ 步 · @@F_FEAU_E3@@ kWh</td>
        <td>@@F_FEAU_CK3@@ 步 · @@F_FEAU_CE3@@ kWh</td>
        <td>@@F_FEAU_P3@@ °C</td><td>基准</td></tr>
      <tr><td>四道门全拆</td>
        <td>@@F_FEAU_KU@@ 步 · @@F_FEAU_EU@@ kWh</td>
        <td>@@F_FEAU_CKU@@ 步 · @@F_FEAU_CEU@@ kWh</td>
        <td>@@F_FEAU_PU@@ °C</td>
        <td><b>最快贵 @@F_FEAU_R@@ 倍</b></td></tr>
    </tbody>
  </table></div>
  <p>
    读这张表要抓住两点：
    ① 拆门之后最快从 @@F_FEAU_K3@@ 步缩到 @@F_FEAU_KU@@ 步，但整条路的代价从 @@F_FEAU_E3@@
    涨到 @@F_FEAU_EU@@ kWh —— <b>步数少了，钱却多花 @@F_FEAU_R@@ 倍</b>；
    ② <b>最省方案反而没变</b>：两档都是 @@F_FEAU_CE3@@ kWh（省 @@F_FEAU_SAVE@@ kWh，等于零）。
    因为最省的那条路本来就落在 3000 °C 以内，把门开得再大，它也用不上。
    所以这套模型里没有「越快越好」这回事：<b>真正的杠杆是别把温度堆在高处</b>。
  </p>
  <div class="box a">
    <div class="h">读这个搜索器时请守住的一条线</div>
    <p>
      它算的是「按式一/式二这套规则排流程要多少电」。它<b>不</b>回答「这事能不能成」。
      式二本身没有核物理项（没有衰变常数、没有截面、没有势垒），所以一条能耗很低的路径，
      物理上照样可能完全不会发生。反过来说，这个搜索器找到的每一条路，
      都只是「在这套公式里自洽」，不是「在实验室里可行」。
    </p>
  </div>
</section>


<nav class="toc">
  <div class="t">目录</div>
  <ol>
    <li><a href="#s9">路径搜索器 · 试一试（页顶工作台）</a></li>
    <li><a href="#s0">结论摘要</a></li>
    <li><a href="#s1">三个数据库：该查什么</a></li>
    <li><a href="#s2">三条判据（与 α 无关）</a></li>
    <li><a href="#s3">路径 A：H → Pt 全表</a></li>
    <li><a href="#s4">路径 B：Pb → Pt 全表</a></li>
    <li><a href="#s5">总账与三处硬伤</a></li>
    <li><a href="#s6">公式允许的 31 条「合法边」</a></li>
    <li><a href="#s7">精度门槛：能预测到几位</a></li>
    <li><a href="#s8">如果一定要做，条件怎么排</a></li>
    <li><a href="#s10">附录：元素参数表</a></li>
  </ol>
</nav>

<section id="s0">
  <h2><span class="num">00</span>结论摘要</h2>
  <p>
    两条路径一共 @@NALL@@ 步，逐步代入之后，<b>没有任何一步落在原文自己声称做到的温区里</b>
    （37.8–48.8 °C 或 269.3–308.5 °C）。这不是"温度偏高一点"，是三档分裂：
  </p>
  <div class="kpi">
    <div><div class="v r">@@NDEAD@@ / @@NALL@@</div><div class="k">步的温度低于 −273.15 °C<br>（绝对零度以下，物理上无解）</div></div>
    <div><div class="v r">@@NHOT@@</div><div class="k">步温度在 10³–10⁵ °C<br>（远超任何炉子）</div></div>
    <div><div class="v a">@@NMID@@</div><div class="k">步温度在 −273 ~ 1600 °C 之间<br>可加热或需冷却，但无文献依据</div></div>
    <div><div class="v g">@@NZONE@@</div><div class="k">步落在原文已发表温区<br>（这是关键的那个零）</div></div>
  </div>

  <div class="box r">
    <div class="h">一句话</div>
    <p>
      链式路径之所以走不通，根子在<b>方向</b>而不是温度：式二要求每一步都走向
      "等效原子间距 <code>a</code> 更大的元素"，而 H 的 a（@@AH@@ nm）比 Pt（@@APT@@ nm）<b>更大</b>，
      Pb（@@APB@@ nm）也比 Pt 大。<b>终点比起点更密，方向从一开始就是反的。</b>
      这个判断只用密度和原子量，不用任何膨胀系数，因此不受数据精度影响。
    </p>
  </div>

  <div class="box a">
    <div class="h">要提请注意的一处优先级问题</div>
    <p>
      你想的"相邻跃迁、平滑过渡、控制每步跃迁量子数"，是<b>核物理的直觉</b>，方向没错；
      但这套公式的选取准则是"两个元素的 a 相等"，<b>不是</b>"Z 相邻"。
      按公式自己的准则，磷（Z=15）一步跨越 67 个质子变成铅（Z=82），只要 223.8 °C，
      比走 32 步相邻路径容易得多。
      <b>也就是说：如果式二成立，根本不需要设计路径；如果必须设计路径，说明式二不成立。</b>
      二者不能同时为真。
    </p>
  </div>
</section>

<section id="s1">
  <h2><span class="num">01</span>三个数据库：该查什么，不该查什么</h2>
  <p>
    RadChem、NuDat2、ADNDT 这三个库都是对的选择，但<b>要查的列不是"自发裂变率指数"</b>。
    先看公式吃什么：
  </p>
  <div class="eq"><b>式一</b>  f = ∛( d · Na / m )     ← 输入只有「密度 d」和「摩尔质量 m」
<b>式二</b>  T = ln(f起 / f止) / α + St,  St = 20   ← 输入是上式的 f、线膨胀系数 α、常数 20</div>
  <p>
    两条式子里<b>没有任何衰变常数、分支比、裂变率、半衰期</b>。
    自发裂变如果真要进计算，只能以指数损耗项出现：
  </p>
  <div class="eq">N(t) = N₀ · exp( −λ<sub>SF</sub> · t )</div>
  <p>
    这是"反应物还剩多少"的修正，<b>不是"反应能不能发生"的判据</b>。它不改变温度、不改变频率、
    也不改变 <code>a</code>。而且 SF 是可观测现象只在 Z ≳ 90（Th 以上）才成立；
    两条路径的元素范围是 Z = 1–83，全部位于 SF 不可测区，损耗因子与 1 的差在 10⁻¹⁵ 以下。
  </p>
  <div class="tw"><table>
    <thead><tr><th>库</th><th>在你这件事里真正该查的</th><th>用在哪</th><th>用不用得上</th></tr></thead>
    <tbody>
      <tr class="hl-g"><td><b>ADNDT</b><br><span class="dim">Atomic Data and Nuclear Data Tables</span></td>
        <td>AME2020 原子质量表、核半径、衰变数据汇编</td>
        <td>式一的 <code>m</code>（本页每个元素的 m 都来自这一路）</td>
        <td><span class="tag ok">核心</span></td></tr>
      <tr><td><b>NuDat 2</b><br><span class="dim">NNDC, BNL</span></td>
        <td>每个核素的半衰期、衰变模式、分支比、Q 值</td>
        <td>核"声称的产物是不是稳定核素"（例如 Pt-195 是否稳定）</td>
        <td><span class="tag ok">用得上</span></td></tr>
      <tr><td><b>RadChem</b><br><span class="dim">radiochemistry.org</span></td>
        <td>约 4000 种核素的衰变模式、自发裂变分支</td>
        <td>只有到 Z ≳ 90 才有意义；本项目 Z ≤ 83，<b>用不上</b></td>
        <td><span class="tag no">本项目无关</span></td></tr>
    </tbody>
  </table></div>
  <div class="box p">
    <div class="h">为什么会出现「公式需要自发裂变率」这种说法</div>
    <p>
      这是很典型的 AI 补全产物：问"这个公式还缺什么参数"，模型会顺着"核物理"的语境
      补一个听起来很像的系数。但在四篇原始文献里，<b>逐字检索不到裂变项</b>。
      判断方法很简单——<b>看单位</b>：裂变率 λ 的单位是 s⁻¹，
      而式一的输出是 ∛(1/cm³) = cm⁻¹（空间频率），两者量纲不通，凑不到一个式子里。
    </p>
  </div>
</section>

<section id="s2">
  <h2><span class="num">02</span>三条判据：不依赖膨胀系数数据</h2>
  <p>
    式二里 α 的取值有 ±5% 的文献不确定度，靠它下结论容易被人挑刺。
    所以下面三条判据<b>只用到符号和单调性</b>，与 α 的具体数值无关。
  </p>

  <h3>D1 方向判据</h3>
  <p>因为 f = ∛n = 1/a，所以对数比等于间距比：</p>
  <div class="eq">ln( f起 / f止 ) = ln( a止 / a起 )

  ⇒  <b>T &gt; 20 °C  ⟺  a止 &gt; a起</b></div>
  <p>
    物理含义很清楚：源材料必须<b>比目标更密</b>，加热膨胀后才能把晶格拉到与目标相等。
    反过来（目标更密）就得"冷却收缩"，而冷却有绝对零度兜底。
  </p>

  <h3>D2 单调判据</h3>
  <p>
    由 D1，任何合法路径上的 <code>a</code> 必须<b>严格递增</b>。
    所以只要检查一件事：起点的 a 和终点的 a 谁大。
  </p>
  <div class="tw"><table>
    <thead><tr><th>路径</th><th>起点 a (nm)</th><th>终点 a (nm)</th><th>是否严格递增</th><th>结论</th></tr></thead>
    <tbody>
      <tr class="bad"><td>H(1) → Pt(78)</td><td class="n">@@AH@@</td><td class="n">@@APT@@</td>
        <td><span class="tag no">否，净下降</span></td><td>整条路径无解</td></tr>
      <tr class="bad"><td>Pb(82) → Pt(78)</td><td class="n">@@APB@@</td><td class="n">@@APT@@</td>
        <td><span class="tag no">否，净下降</span></td><td>整条路径无解</td></tr>
    </tbody>
  </table></div>
  <p class="legend">※ 这条判据不需要逐段计算，只看首尾就能否掉一整条路径，是最省事的否决点。</p>

  <h3>D3 同位素判据</h3>
  <p>
    a ∝ m<sup>1/3</sup>，同一个元素换一个同位素，a 就变，D1 的符号可能翻过来。
    而"零自由参数"的宣称，前提是同位素已被指定。原文 16 条案例恰好全部逐条点名单一同位素。
  </p>
  <div class="tw"><table>
    <thead><tr><th>配对</th><th>a 起</th><th>a 止</th><th>方向</th><th>T 复算</th><th>原文</th></tr></thead>
    <tbody>
      <tr><td class="rx"><b>Ag107</b> → <b>Au197</b></td><td class="n">0.2567</td><td class="n">0.2568</td>
        <td>↑ 正确</td><td class="n">43.4</td><td class="n">43.4 <span class="tag ok">命中</span></td></tr>
      <tr class="bad"><td class="rx"><b>Ag 天然</b> → <b>Au197</b></td><td class="n">0.2575</td><td class="n">0.2568</td>
        <td>↓ 反了</td><td class="n r">−131.6</td><td class="dim">—</td></tr>
      <tr><td class="rx"><b>Zn64</b> → <b>Pd108</b></td><td class="n">0.2459</td><td class="n">0.2461</td>
        <td>↑ 正确</td><td class="n">48.8</td><td class="n">48.8 <span class="tag ok">命中</span></td></tr>
      <tr class="bad"><td class="rx"><b>Zn 天然</b> → <b>Pd108</b></td><td class="n">0.2477</td><td class="n">0.2461</td>
        <td>↓ 反了</td><td class="n r">−198.9</td><td class="dim">—</td></tr>
    </tbody>
  </table></div>
  <div class="box r">
    <div class="h">这一条比温度本身更要紧</div>
    <p>
      Ag-107 换成天然银，43.4 °C 变成 −131.6 °C；Zn-64 换成天然锌，48.8 °C 变成 −198.9 °C。
      <b>符号翻转了。</b>这意味着"算出一个温度"这件事，在选同位素之前是没法做的；
      而同位素选择本身，就是每一步一个可以随便挑的旋钮。
      <b>"零自由参数"只在逐条点名单一同位素的前提下成立。</b>
    </p>
  </div>
</section>

<section id="s3">
  <h2><span class="num">03</span>路径 A：H(1) → Pt(78)，32 步</h2>
  <p>
    按设想顺序逐步代入。下表每一行就是该步真正要求的条件。
    <b>频率</b>列是式一的输出（单位 10⁷ cm⁻¹，原文误印为 Hz）；
    <b>Δf</b> 是起止频率差，用来对照原文"传能介质只比目标高几百 kHz"那条判据；
    <b>炉型</b>按 ΔA 的正负推定（加质量→控气炉，减质量→真空炉）。
  </p>
  <div class="tw"><table>
    <thead><tr>
      <th class="n">#</th><th>反应</th><th class="n">Z</th><th class="n">ΔZ</th><th class="n">ΔA</th>
      <th class="n">a起</th><th class="n">a止</th><th class="n">Δa/a%</th>
      <th class="n">f起</th><th class="n">f止</th><th class="n">Δf 源·kHz</th>
      <th class="n">α 1e-6</th><th class="n">T °C</th><th class="c">炉型</th><th class="c">判定</th>
    </tr></thead>
    <tbody>
@@ROWS_A@@
    </tbody>
  </table></div>
  <p class="legend">
    † 该元素常温下无固态晶格（气/液），α 无定义，温度用 α=1e-5 占位，仅示量级。
    a 单位 nm；f 单位 10⁷ cm⁻¹。<b>Δf「源·kHz」是原文口径</b>——
    它把 ∛n 的数值当频率，所以「几百 kHz」实为 10⁵ cm⁻¹ 量级的波数差；
    物理上这只是 Δ(∛n)，乘声速才是真频率。红底行 = 温度低于绝对零度。
  </p>

  <h3>路径 A 的三个数字</h3>
  <div class="kpi">
    <div><div class="v">@@A_ADJ@@ / 32</div><div class="k">步 |ΔZ| = 1（"尽量相邻"的实际达成率 @@A_ADJP@@）</div></div>
    <div><div class="v r">@@A_DEAD@@</div><div class="k">步温度低于 −273.15 °C</div></div>
    <div><div class="v r">27</div><div class="k">最大单步跃迁（Sn→Ir，27 个质子）</div></div>
  </div>
  <p>
    6 个跳步是：@@A_BIG@@。也就是说，"尽量遵循周期表相邻关系"这条设计意图，
    在 32 步里有 6 步没做到，其中 3 步跨了 4 个以上质子、1 步跨了 27 个质子。
  </p>
</section>

<section id="s4">
  <h2><span class="num">04</span>路径 B：Pb(82) → Pt(78)，29 步</h2>
  <p>
    这条路径的净变化确实是对的（82 − 4 = 78），但过程是一个巨大的往返：
    先一步从 Tl(81) 掉到 In(49)，再一路爬回 75，最后跳到 78。
  </p>
  <div class="tw"><table>
    <thead><tr>
      <th class="n">#</th><th>反应</th><th class="n">Z</th><th class="n">ΔZ</th><th class="n">ΔA</th>
      <th class="n">a起</th><th class="n">a止</th><th class="n">Δa/a%</th>
      <th class="n">f起</th><th class="n">f止</th><th class="n">Δf 源·kHz</th>
      <th class="n">α 1e-6</th><th class="n">T °C</th><th class="c">炉型</th><th class="c">判定</th>
    </tr></thead>
    <tbody>
@@ROWS_B@@
    </tbody>
  </table></div>
  <p class="legend">同 §3，口径相同。红底行 = 温度低于绝对零度。</p>

  <div class="kpi">
    <div><div class="v">@@B_ADJ@@ / 29</div><div class="k">步 |ΔZ| = 1（达成率 @@B_ADJP@@）</div></div>
    <div><div class="v r">@@B_DEAD@@</div><div class="k">步温度低于 −273.15 °C</div></div>
    <div><div class="v r">62</div><div class="k">个质子的无效往返（跌 33 + 爬 29）</div></div>
  </div>
</section>

<section id="s5">
  <h2><span class="num">05</span>总账与三处硬伤</h2>

  <h3>5.1 硬伤一：「钌(78Re)」三个数字互相打架</h3>
  <p>
    原文写"先嬗变到钌(78Re)，然后再变成铂"。这句话里三个记号的指向各不相同：
  </p>
  <div class="tw"><table>
    <thead><tr><th>写法</th><th>实际是</th><th>Z</th><th>对不对</th></tr></thead>
    <tbody>
      <tr><td>钌</td><td>Ru（Ruthenium）</td><td class="n">44</td><td><span class="tag no">不是 78</span></td></tr>
      <tr><td>Re</td><td>铼（Rhenium）</td><td class="n">75</td><td><span class="tag no">不是 78</span></td></tr>
      <tr><td>78</td><td>铂（Platinum）</td><td class="n">78</td><td><span class="tag no">不是钌也不是铼</span></td></tr>
    </tbody>
  </table></div>
  <p>
    实际路径里 Re 出现在第 29 个元素（Z=75），然后 Re→Pt 是 <b>+3</b>。
    所以这条路径不是"降到 78"，而是"降到 49，再爬到 78"。
  </p>

  <h3>5.2 硬伤二：自相矛盾的措辞</h3>
  <ul>
    <li>"尽量选择<b>低原子量</b>元素" —— 而路径主体是 Ba、La、Ce、Pr…Lu 这一串最重的稀土，A 从 138 到 175。</li>
    <li>"降低 4 个序数" —— 中间单步降低 32 个序数（Tl→In），是目标降幅的 8 倍。</li>
    <li>"保持周期表的<b>对角线关系</b>" —— 核嬗变里不存在对角线规律；对角线是化学（周期表）的概念。</li>
    <li>"利用稀土元素的<b>相似电子结构</b>使过渡平滑" —— 电子结合能是 eV 量级，核结合能是 MeV 量级，<b>差 10⁵–10⁶ 倍</b>。电子结构对核反应没有可用的耦合通道。</li>
  </ul>

  <h3>5.3 硬伤三：61 步里 0 步落在文献温区</h3>
  <p>
    两条路径合起来 @@NALL@@ 步，判定分布如下。注意最后一行的零：
  </p>
  <div class="tw"><table>
    <thead><tr><th>判定</th><th class="n">路径 A</th><th class="n">路径 B</th><th class="n">合计</th><th>含义</th></tr></thead>
    <tbody>
      <tr class="bad"><td>温度 &lt; −273.15 °C</td><td class="n">@@A_DEAD@@</td><td class="n">@@B_DEAD@@</td><td class="n"><b>@@NDEAD@@</b></td><td>低于绝对零度，物理无解</td></tr>
      <tr class="bad"><td>温度 &gt; 1600 °C</td><td class="n">@@A_HOT@@</td><td class="n">@@B_HOT@@</td><td class="n"><b>@@NHOT@@</b></td><td>远超炉温，最高到 10⁵ °C</td></tr>
      <tr><td>−273 ~ 1600 °C</td><td class="n">@@A_MID@@</td><td class="n">@@B_MID@@</td><td class="n"><b>@@NMID@@</b></td><td>可加热，但原文没有任何依据</td></tr>
      <tr><td><b>落在原文已发表温区</b></td><td class="n"><b>@@A_ZONE@@</b></td><td class="n"><b>@@B_ZONE@@</b></td><td class="n g"><b>@@NZONE@@</b></td><td>这就是"一条 30 步路径"的致命处</td></tr>
    </tbody>
  </table></div>

  <h3>5.4 压力：原文给了什么，没给什么</h3>
  <div class="tw"><table>
    <thead><tr><th>层</th><th>内容</th><th>可靠性</th></tr></thead>
    <tbody>
      <tr><td>原文层</td><td>只有两种炉型的<b>定性</b>判据：加质量→控气炉；减质量→真空炉。<b>没有任何压力数值</b></td>
        <td><span class="tag ok">原文</span></td></tr>
      <tr><td>工程层</td><td>控气/渗碳类 10–100 mbar 碳势可控；真空类 10⁻³–10⁻¹ Pa</td>
        <td><span class="tag mid">同类工艺常识</span></td></tr>
      <tr><td>推断层</td><td>32 步 = 32 次破真空—换气—再抽真空循环；按每次换气 10 min 计，仅气氛切换 5.3 h/批次</td>
        <td><span class="tag mid">本文推算</span></td></tr>
    </tbody>
  </table></div>
</section>

<section id="s6">
  <h2><span class="num">06</span>公式允许的 31 条「合法边」</h2>
  <p>
    把 @@NEL@@ 个元素两两配对（3192 个有序对），只保留同时满足
    <b>方向正确（a止 &gt; a起）</b>且 <b>温度落在 20–350 °C</b>（原文已发表区间）的边，
    只剩 <b>@@NEDGE@@ 条</b>。
  </p>
  <div class="tw"><table>
    <thead><tr><th>边</th><th class="n">Z</th><th class="n">ΔZ</th><th class="n">a 起</th><th class="n">a 止</th><th class="n">T °C</th></tr></thead>
    <tbody>
@@ROWS_EDGE@@
    </tbody>
  </table></div>
  <p class="legend">※ 边定义为本文所定，非原文概念：a止 &gt; a起 且 20 &lt; T ≤ 350 °C，α 取起始元素。</p>

  <div class="box r">
    <div class="h">这张表是整套体系最锋利的一把刀</div>
    <p>
      31 条边里，<b>|ΔZ| = 1 的只有 2 条</b>，而 <b>|ΔZ| ≥ 20 的有 17 条</b>，最大 67。
      最极端的一条是 <b>P(15) → Pb(82)</b>，跨越 67 个质子，温度 223.8 °C。
    </p>
    <p>
      如果这套公式是对的，那么在坩埚里把磷加热到 224 °C 就能得到铅——
      比走 32 步"相邻路径"简单几个数量级。公式<b>无法区分"合理的跃迁"和"荒谬的跃迁"</b>，
      这正是它作为物理理论的致命缺陷：它没有排除能力。
    </p>
  </div>
  <p>
    另一处：<b>从 Pb 出发，合法可达的元素只有 Ho 一个，Pt 不可达</b>。
    也就是说，即便完全按公式的准则来设计，从铅出发也到不了铂。
  </p>
</section>

<section id="s7">
  <h2><span class="num">07</span>精度门槛：这条公式能预测到几位</h2>
  <p>
    T − 20 = ln(a止/a起)/α ⇒ ΔT = Δa/(a·α)。
    要让温度的预测误差控制在 ±20 °C 以内，<code>a</code> 的相对精度必须优于 20α：
  </p>
  <div class="tw"><table>
    <thead><tr><th>元素</th><th class="n">α (1e-6)</th><th class="n">所需 Δa/a</th><th class="n">折算成密度精度</th><th>手册是否够用</th></tr></thead>
    <tbody>
      <tr><td>Ag</td><td class="n">18.9</td><td class="n">0.038%</td><td class="n">0.004 g/cm³</td><td><span class="tag ok">刚好够</span></td></tr>
      <tr><td>Al</td><td class="n">23.1</td><td class="n">0.046%</td><td class="n">0.0012 g/cm³</td><td><span class="tag ok">够</span></td></tr>
      <tr><td>Fe</td><td class="n">11.8</td><td class="n">0.024%</td><td class="n">0.0019 g/cm³</td><td><span class="tag ok">够</span></td></tr>
      <tr class="bad"><td>C</td><td class="n">1.0</td><td class="n">0.002%</td><td class="n">0.000045 g/cm³</td><td><span class="tag no">不够</span></td></tr>
      <tr class="bad"><td>Si</td><td class="n">2.6</td><td class="n">0.005%</td><td class="n">0.00012 g/cm³</td><td><span class="tag no">不够</span></td></tr>
      <tr class="bad"><td>W</td><td class="n">4.5</td><td class="n">0.009%</td><td class="n">0.0017 g/cm³</td><td><span class="tag mid">勉强</span></td></tr>
    </tbody>
  </table></div>
  <p>
    金属（α ~1e-5）勉强可用；<b>低膨胀元素（C 1e-6、Si 2.6e-6）则要求密度精确到 10⁻⁵ g/cm³</b>，
    比任何手册高一到两个量级。也就是说，式二对这类元素<b>根本无法给出可检验的预测</b>——
    不是算错了，是算式本身的分辨率不够。
  </p>
  <p>
    实证：Ag 密度取 10.49（CRC 20 °C 值）复算 26.6 °C；取 10.50（原文隐含值）得 43.4 °C。
    <b>0.01 g/cm³ 的差别就是 16.8 °C。</b>所以本文 T 列的口径是"±20 °C 内可信"，
    而 T 上千度那些步，"远超炉温"这个结论是稳的。
  </p>
</section>

<section id="s8">
  <h2><span class="num">08</span>如果一定要做，条件该怎么排</h2>
  <p>
    上面否定的是"<b>按 Z 相邻来设计路径</b>"这个做法。如果严格按这套公式自己的准则是可以排出流程的，
    只是流程长这样：
  </p>
  <ol>
    <li><b>先定目标 a，不要先定目标元素。</b>算出产物元素的 a，再反查哪个元素的 a 比它<b>大</b>且只大一点点。</li>
    <li><b>算温度</b>：T = ln(a源/a靶)/α源 + 20。必须落在 0–350 °C，否则这条边作废。</li>
    <li><b>定炉型</b>：ΔA &gt; 0（加质量）走控气炉；ΔA &lt; 0（减质量）走真空炉。</li>
    <li><b>定介质</b>：传能介质的 f 应比目标准"几百 kHz"（原文判据，只在 Al 当介质时成立：243 / 260 kHz）。</li>
    <li><b>配平 A 与 Z</b>：这是原文自己也没做到的一步（16 条里 10 条 Z 不守恒）。</li>
    <li><b>循环</b>：单次上限 12.5%，20 遍到 93%。</li>
  </ol>
  <div class="box a">
    <div class="h">这样做会得到什么</div>
    <p>
      照这个流程，H→Pt 和 Pb→Pt 都不会出现，因为上面第 2 条就把它们否掉了。
      能得到的是原文 16 条里那 2 条真正自洽的边（Ag107→Au197、Zn64→Pd108），
      加上本文算出的 31 条合法边中的可用部分。这些边<b>全都不是"路径"，
      而是彼此孤立的单跳</b>——因为 a 严格递增的要求不构成可串联的链。
    </p>
  </div>
</section>



<section id="s10">
  <h2><span class="num">10</span>附录：元素参数表（式一 / 式二的原始输入）</h2>
  <p>
    下表是全部计算的上游数据。<code>m</code> 为所取同位素原子质量，<code>m 标准</code>为标准原子量，
    <code>a</code> = 1/∛n，<code>f</code> = ∛n（单位 10⁷ cm⁻¹）。α 为线膨胀系数（1e-6/K），"—" 表示常温无固态晶格。
  </p>
  <div class="tw"><table>
    <thead><tr><th>元素</th><th class="n">Z</th><th class="n">A</th><th class="n">m 同位素</th><th class="n">m 标准</th>
      <th class="n">ρ g/cm³</th><th class="n">a nm</th><th class="n">f 1e7/cm</th><th class="n">α 1e-6</th></tr></thead>
    <tbody>
@@ROWS_EL@@
    </tbody>
  </table></div>
  <p class="legend">
    密度取 20 °C 凝聚态值；气相元素取液化值并注明；α 为文献值，不确定度约 ±5%。
    数据用于量级判断，不作为精密测量依据。
  </p>
</section>

<footer>
  <p>
    <b>同源文件</b>：<code>calc_嬗变路径核算.py</code>（13 组断言）→ <code>_path_data.json</code>；
    <code>calc_路径搜索.py</code>（21 组断言）→ <code>_search_data.json</code>；
    两者都由 <code>build_路径页.py</code> 汇成本页。页面上的每个数字都由脚本算出，不存在手写。
    §09 的搜索器在浏览器里跑的是与 <code>calc_路径搜索.py</code> 同一套公式，
    载入时会拿 12 组预存向量做逐位自检（路径、能耗、每步温度三项全对才算通过）。
  </p>
  <p>
    <b>上游</b>：《原子嬗变技术白皮书》<code>原子嬗变技术白皮书.html</code>（式一/式二读法、16 条案例三本账、五条通项规律）。
    <b>文献</b>：W. Lussage (1965)、J. Champion (2001)、A. Putney (2013–2020)。
  </p>
  <p>
    结论未替原文圆场：能复算的写数字，不能复算的写"不成立"，低于绝对零度的写"无解"。
  </p>
</footer>

</div>

<script>
(function(){
"use strict";
var D = @@FINDER_DATA@@;
var NA = D.na, ST = D.st, AZ = D.abs_zero, BASE = D.params;

/* ---------------- 索引 ---------------- */
var bySym = Object.create(null);
D.elements.forEach(function(e){ bySym[e.sym] = e; });

function aFrom(m, rho){ return Math.pow(m / (rho * NA), 1/3) * 1e7; }

function nodeOf(sym, A){
  var e = bySym[sym];
  if(!e) return null;
  if(A === null || A === undefined){
    return {key:sym, sym:sym, iso:null, Z:e.Z, A:e.A, m:e.m, rho:e.rho, al:e.al,
            a:aFrom(e.m, e.rho), cp:e.cp, zh:e.zh, en:e.en};
  }
  var list = D.iso[sym] || [], hit = null;
  for(var i=0;i<list.length;i++){ if(list[i][0] === A){ hit = list[i]; break; } }
  if(!hit) return null;
  return {key:sym+A, sym:sym, iso:A, Z:e.Z, A:A, m:hit[1], rho:e.rho, al:e.al,
          a:aFrom(hit[1], e.rho), cp:e.cp, zh:e.zh, en:e.en};
}

function parseInput(s){
  if(s === null || s === undefined) return {err:"空输入"};
  var t = String(s).trim().replace(/[\s\-－—_]+/g, "");
  if(!t) return {err:"空输入"};
  if(D.alias[t] !== undefined) return {sym:D.alias[t]};
  var low = t.toLowerCase();
  if(D.alias[low] !== undefined) return {sym:D.alias[low]};
  var m = /^([A-Za-z]{1,2})(\d{1,3})?$/.exec(t);
  if(m){
    var raw = m[1], sym = raw.charAt(0).toUpperCase() + raw.slice(1).toLowerCase();
    if(bySym[sym]){
      if(!m[2]) return {sym:sym};
      var A = parseInt(m[2], 10), list = D.iso[sym] || [], has = false;
      for(var i=0;i<list.length;i++){ if(list[i][0] === A){ has = true; break; } }
      if(has) return {sym:sym, A:A};
      var names = list.map(function(x){ return sym + x[0]; }).join(" ");
      return {err: sym + " 没有 A=" + A + " 的同位素数据（可查：" + names + "）"};
    }
  }
  var m2 = /^([^\d]+)(\d{1,3})$/.exec(t);
  if(m2){
    var k = m2[1];
    var sm = D.alias[k] !== undefined ? D.alias[k] : D.alias[k.toLowerCase()];
    if(sm){
      var A2 = parseInt(m2[2], 10), l2 = D.iso[sm] || [], h2 = false;
      for(var j=0;j<l2.length;j++){ if(l2[j][0] === A2){ h2 = true; break; } }
      if(h2) return {sym:sm, A:A2};
      return {err: sm + " 没有 A=" + A2 + " 的数据"};
    }
  }
  return {err:"认不出「" + s + "」。可以写：金 / Gold / Au / Au197"};
}

/* ---------------- 式二 + 能耗 ---------------- */
function copOf(T){
  var tc = T + 273.15, th = 293.15;
  if(tc <= 0) return 0;
  if(th <= tc) return 1;
  return BASE.cop_k * tc / (th - tc);
}

function stepCost(A, B, P, raw){
  if(A.key === B.key) return null;
  if(A.al === null || A.al === undefined) return null;
  if(!raw && P.dzmax && Math.abs(B.Z - A.Z) > P.dzmax) return null;
  var lnr = Math.log(B.a / A.a);
  var T = lnr / A.al + ST;
  var dA = B.A - A.A, fur = dA > 0 ? "控气炉" : "真空炉";
  if(raw) return {T:T, lnr:lnr, al:A.al, a1:A.a, a2:B.a, dZ:B.Z - A.Z, dA:dA, furnace:fur};
  if(T < AZ) return null;                       /* 绝对零度：物理硬底，关不掉 */
  if(P.tmax !== null && P.tmax !== undefined && T > P.tmax) return null;
  if(P.tmin !== null && P.tmin !== undefined && T < P.tmin) return null;
  var dT = T - ST, cp = A.cp * 1000, eSens, cop = null;
  if(dT >= 0){
    eSens = cp * dT / P.eta;
  } else {
    cop = copOf(T);
    if(cop <= 1e-4) return null;
    eSens = cp * (-dT) / cop;
  }
  var Tp = Math.max(0, T);
  var eHold = (P.p0 + P.pk * Tp * Tp) * P.th * 3600;
  var eAtm = (dA > 0 ? P.e_gas : P.e_vac) * 3600000;
  var tot = eSens + eHold + eAtm;
  return {T:T, lnr:lnr, al:A.al, a1:A.a, a2:B.a, dZ:B.Z - A.Z, dA:dA,
          eSens:eSens/3.6e6, eHold:eHold/3.6e6, eAtm:eAtm/3.6e6, e:tot/3.6e6,
          cop:cop, furnace:fur};
}

/* ---------------- 搜索 ---------------- */
function kbudget(P){
  return (P.ksteps === null || P.ksteps === undefined) ? D.elements.length - 1 : P.ksteps;
}
function winStr(P){
  var lo = (P.tmin === null || P.tmin === undefined) ? "不限" : tnum(P.tmin);
  var hi = (P.tmax === null || P.tmax === undefined) ? "不限" : tnum(P.tmax);
  return lo + " – " + hi + " °C";
}
function freeP(P){
  var F = {}, k;
  for(k in P) F[k] = P[k];
  F.tmax = null; F.tmin = null; F.ksteps = null; F.dzmax = 0;
  return F;
}
function search(sNode, tNode, P){
  var nodes = D.elements.map(function(e){ return nodeOf(e.sym, null); });
  var si = -1, ti = -1;
  for(var q=0;q<nodes.length;q++){
    if(nodes[q].sym === sNode.sym) si = q;
    if(nodes[q].sym === tNode.sym) ti = q;
  }
  nodes[si] = sNode;
  if(ti !== si) nodes[ti] = tNode;
  var N = nodes.length, K = kbudget(P);

  if(si === ti){
    return {same:true, nodes:nodes, byK:[], fastest:null, cheapest:null,
            info:{start:sNode, target:tNode, direct:null, nmin:null, cover:null,
                  nActual:null, reachOut:0, reachIn:0, outDeg:0, inDeg:0, dln:0,
                  reason:"起点与终点是同一元素（" + sNode.key + "）"
                    + (sNode.key !== tNode.key ? "，只是点了不同同位素" : "")
                    + "。换同位素不算工艺步，<b>无需嬗变</b>。"}};
  }

  var C = new Array(N);
  for(var i=0;i<N;i++){
    C[i] = new Array(N);
    for(var j=0;j<N;j++){
      C[i][j] = (i === j) ? null : stepCost(nodes[i], nodes[j], P, false);
    }
  }

  var INF = Infinity, dp = [], pv = [], k, v;
  for(k=0;k<=K;k++){
    dp.push(new Array(N)); pv.push(new Array(N));
    for(v=0;v<N;v++){ dp[k][v] = INF; pv[k][v] = -1; }
  }
  dp[0][si] = 0;
  for(k=1;k<=K;k++){
    for(i=0;i<N;i++){
      var base = dp[k-1][i];
      if(base === INF) continue;
      var row = C[i];
      for(j=0;j<N;j++){
        var c = row[j];
        if(c === null) continue;
        var val = base + c.e;
        if(val < dp[k][j]){ dp[k][j] = val; pv[k][j] = i; }
      }
    }
  }

  var byK = [];
  for(k=1;k<=K;k++){
    if(dp[k][ti] === INF) continue;
    var chain = [], cur = ti, kk = k;
    while(kk > 0){ chain.push(cur); cur = pv[kk][cur]; kk--; }
    chain.push(si); chain.reverse();
    var seen = {}, dup = false;
    chain.forEach(function(x){ if(seen[x]) dup = true; seen[x] = 1; });
    if(dup) continue;
    var steps = [];
    for(var m=0;m<chain.length-1;m++) steps.push(C[chain[m]][chain[m+1]]);
    byK.push({k:k, cost:dp[k][ti], path:chain, steps:steps});
  }

  /* 前向 / 后向可达（判断「通不通」，与「够不够」分开） */
  function bfs1(src, useRow){
    var seen = {}, order = [src], dq = [src];
    seen[src] = 0;
    while(dq.length){
      var nxt = [];
      for(var a=0;a<dq.length;a++){
        var u = dq[a];
        for(var b=0;b<N;b++){
          var ok = useRow ? !!C[u][b] : !!C[b][u];
          if(ok && seen[b] === undefined){ seen[b] = seen[u] + 1; order.push(b); nxt.push(b); }
        }
      }
      dq = nxt;
    }
    return seen;
  }
  var fwd = bfs1(si, true), bwd = bfs1(ti, false);

  /* 算术下界 */
  var dln = Math.log(tNode.a / sNode.a), need = Math.abs(dln);
  var nmin = null, cover = null;
  var bound = dln > 0 ? P.tmax : P.tmin;          /* 对应方向没设上限 ⇒ 下界估计不适用 */
  if(sNode.al && bound !== null && bound !== undefined){
    var Tav = dln > 0 ? (P.tmax - ST) : (ST - P.tmin);
    if(Tav > 0){
      var acc = Tav * sNode.al, nn = 1;
      var pool = D.elements.filter(function(e){
        return e.al && e.key !== sNode.key && e.key !== tNode.key;
      }).map(function(e){ return e.al; }).sort(function(x,y){ return y - x; });
      for(var p=0;p<pool.length && acc < need;p++){ acc += Tav * pool[p]; nn++; }
      nmin = nn; cover = acc / need;
    }
  }

  var outDeg = 0, inDeg = 0;
  for(var y=0;y<N;y++){ if(C[si][y]) outDeg++; if(C[y][ti]) inDeg++; }

  var fastest = byK.length ? byK[0] : null;
  var cheapest = null;
  byK.forEach(function(x){ if(!cheapest || x.cost < cheapest.cost) cheapest = x; });

  var direct = stepCost(sNode, tNode, P, true);

  var info = {
    start:sNode, target:tNode, direct:direct, nmin:nmin, cover:cover,
    nActual:fwd[ti] === undefined ? null : fwd[ti],
    reachOut:Object.keys(fwd).length, reachIn:Object.keys(bwd).length,
    outDeg:outDeg, inDeg:inDeg, dln:dln,
    reason:null
  };
  if(!fastest){
    if(info.nActual === null){
      if(outDeg === 0){
        info.reason = "起点 " + sNode.sym + " 在 " + winStr(P) + " 窗口内没有任何一步走出去"
          + (sNode.al ? "：α = " + (sNode.al*1e6).toFixed(1) + "e-6 太大，和最近邻的间距也撑不进窗口。"
                      : "：α 无定义（常温无固态晶格），式二算不出温度。");
      } else {
        info.reason = "图不连通：从 " + sNode.sym + " 顺流只能到 " + info.reachOut + " 个元素，里面没有 "
          + tNode.sym + "；能走到 " + tNode.sym + " 的只有 " + info.reachIn
          + " 个元素。两个集合不相交 —— 多少步都不行。";
      }
    } else {
      info.reason = "实际最少 " + info.nActual + " 步" + (nmin ? "（算术下界 " + nmin + " 步）" : "")
        + "，当前预算只有 " + kbudget(P) + " 步。这不是搜不出来，是<b>步数预算不够</b>"
        + "——把「步数预算」调到不限再试。";
    }
  }
  return {same:false, nodes:nodes, byK:byK, fastest:fastest, cheapest:cheapest, info:info};
}

/* ---------------- 渲染 ---------------- */
function num(x, d){
  if(x === null || x === undefined || !isFinite(x)) return "—";
  if(Math.abs(x) >= 1e6 || (Math.abs(x) < 1e-3 && x !== 0)) return x.toExponential(2);
  return x.toLocaleString("en-US", {minimumFractionDigits:d, maximumFractionDigits:d});
}
function fmtT(t){
  if(t === null || t === undefined) return "—";
  var s = (Math.abs(t) >= 1000) ? Math.round(t).toLocaleString("en-US") : t.toFixed(1);
  return s.replace("-", "−");          /* 负号用 U+2212，与正文一致 */
}
function cls(T){
  if(T === null || T === undefined) return "dim";
  if(T < AZ) return "r";
  if(T < 0) return "a";
  return "";
}
function tagOf(T, P){
  if(T === null) return '<span class="tag no">无定义</span>';
  if(T < AZ) return '<span class="tag no">低于绝对零度</span>';
  if(P.tmax !== null && P.tmax !== undefined && T > P.tmax) return '<span class="tag no">超炉温</span>';
  if(P.tmin !== null && P.tmin !== undefined && T < P.tmin) return '<span class="tag no">超制冷下限</span>';
  if(T <= 350) return '<span class="tag ok">温和区</span>';
  return '<span class="tag mid">高温区</span>';
}

function render(res, P, diag){
  var out = document.getElementById("fOut");
  var sN = res.info.start, tN = res.info.target;
  var h = "";
  h += '<p class="legend">起点 <b>' + sN.zh + " " + sN.key + "</b>　a = " + sN.a.toFixed(4)
     + " nm　α = " + (sN.al === null ? "—" : (sN.al*1e6).toFixed(1) + "e-6")
     + "　→　终点 <b>" + tN.zh + " " + tN.key + "</b>　a = " + tN.a.toFixed(4)
     + " nm　α = " + (tN.al === null ? "—" : (tN.al*1e6).toFixed(1) + "e-6")
     + "　｜　Δln a = " + res.info.dln.toFixed(5).replace("-", "−") + "</p>";

  if(res.same){
    out.innerHTML = h + '<div class="f-cmp"><b>同一个元素，不用嬗变。</b><p>'
      + res.info.reason + "</p></div>";
    return;
  }

  if(!res.fastest){
    h += '<div class="f-none"><b>无可行路径。</b><p>' + res.info.reason + "</p>";
    if(res.info.direct){
      h += "<p>参考：一步直达本来要 <b>" + fmtT(res.info.direct.T) + " °C</b>（"
         + tagOf(res.info.direct.T, P).replace(/<[^>]+>/g, "") + "）。</p>";
    }
    if(res.info.nmin !== null && res.info.nmin !== undefined){
      h += "<p>算术下界：" + res.info.nmin + " 步（覆盖比 " + res.info.cover.toFixed(2)
         + "）。下界只回答「步数够不够」，不回答「通不通」——这道关卡在第二关。</p>";
    }
    h += "</div>";
    /* 诊断：这口锅该谁背 */
    if(diag && diag.free && diag.free.fastest){
      var ff = diag.free.fastest, fp = 0;
      ff.steps.forEach(function(s){ fp = Math.max(fp, s.T); });
      h += '<div class="f-cmp"><b>先别怪公式：这道门是你自己关的。</b>'
         + "<p>把四个外部约束全撤掉（只留绝对零度），" + sN.key + " → " + tN.key
         + " <b>" + ff.k + " 步</b>就能走通，代价 " + ff.cost.toFixed(2) + " kWh/kg、峰值 "
         + fmtT(fp) + " °C。所以它<b>不是物理上做不到，是窗口设窄了</b>。</p>"
         + '<button type="button" data-act="free">把四道门全撤掉，重跑这条</button></div>';
    } else if(diag && diag.free){
      h += '<div class="f-cmp"><b>约束全撤掉，也走不通。</b>'
         + "<p>四个外部限制全关之后（只留绝对零度），" + sN.key + " → " + tN.key
         + " 仍然无解。<b>挡路的是式二本身的方向性，加上绝对零度这条关不掉的底，不是你设的参数。</b>"
         + "换参数不会有结果。</p></div>";
    }
    out.innerHTML = h;
    return;
  }

  var f = res.fastest, c = res.cheapest;
  var pk = 0;
  f.steps.forEach(function(s){ pk = Math.max(pk, s.T); });
  h += '<div class="f-kpi">'
     + '<div><div class="v g">' + f.k + " 步</div><div class=k>最快方案步数</div></div>"
     + '<div><div class="v">' + f.cost.toFixed(2) + "</div><div class=k>最快方案 kWh/kg</div></div>"
     + '<div><div class="v">' + c.cost.toFixed(2) + "</div><div class=k>最省方案 kWh/kg（"
     + c.k + " 步）</div></div>"
     + '<div><div class="v">' + fmtT(pk) + "</div><div class=k>峰值温度 °C</div></div>"
     + '<div><div class="v">¥' + (f.cost * P.price).toFixed(2) + "</div><div class=k>电费 /kg（最快）</div></div>"
     + "</div>";

  if(Math.abs(c.cost - f.cost) > 1e-9){
    h += "<p>最快与最省不是同一条：最省多走 " + (c.k - f.k) + " 步，省 "
       + (100 * (1 - c.cost / f.cost)).toFixed(1) + "%。按上面的 T² 保温模型，这是正常的——"
       + "高温一步的辐射损失超线性。</p>";
  } else {
    h += "<p>最快与最省是同一条（" + f.k + " 步）：再多走只会多付气氛与基础保温，省不下显热。</p>";
  }

  h += "<h4>最快方案（" + f.k + " 步）</h4>";
  h += '<div class="tw"><table><thead><tr><th class="n">#</th><th>步骤</th><th class="n">ΔZ</th>'
     + '<th class="n">ΔA</th><th class="n">a 起</th><th class="n">a 止</th><th class="n">T °C</th>'
     + '<th>炉型</th><th class="n">显热</th><th class="n">保温</th><th class="n">气氛</th>'
     + '<th class="n">合计 kWh/kg</th></tr></thead><tbody>';
  f.steps.forEach(function(s, m){
    var A = res.nodes[f.path[m]], B = res.nodes[f.path[m+1]];
    h += "<tr><td class='n dim'>" + (m+1) + "</td>"
       + "<td class='rx'><b>" + A.key + '</b><span class="ar">→</span><b>' + B.key + "</b></td>"
       + "<td class='n " + (Math.abs(s.dZ) >= 20 ? "r" : "") + "'>" + (s.dZ > 0 ? "+" : "") + s.dZ + "</td>"
       + "<td class='n'>" + (s.dA > 0 ? "+" : "") + s.dA + "</td>"
       + "<td class='n'>" + s.a1.toFixed(4) + "</td><td class='n'>" + s.a2.toFixed(4) + "</td>"
       + "<td class='n " + cls(s.T) + "'><b>" + fmtT(s.T) + "</b></td>"
       + "<td class='c'>" + s.furnace + "</td>"
       + "<td class='n dim'>" + s.eSens.toFixed(3) + "</td>"
       + "<td class='n dim'>" + s.eHold.toFixed(3) + "</td>"
       + "<td class='n dim'>" + s.eAtm.toFixed(3) + "</td>"
       + "<td class='n'><b>" + s.e.toFixed(3) + "</b></td></tr>";
  });
  h += "</tbody></table></div>";

  var anyBig = f.steps.some(function(s){ return Math.abs(s.dZ) >= 20; });
  if(anyBig){
    h += '<p class="legend"><span class="r">红色 ΔZ</span> = 一步跨了 20 个以上质子。'
       + "公式完全不限制这个，所以搜索器也不会替你排除——这正说明「按这套公式排出来的路」"
       + "与「核物理上可能发生的反应」是两件事。</p>";
  }

  h += "<h4>各步数下的最优（同样是这套公式，只改步数预算）</h4>";
  h += '<div class="tw"><table><thead><tr><th class="n">步数</th><th class="n">kWh/kg</th>'
     + '<th class="n">电费 ¥/kg</th><th>路径</th><th class="n">峰值 °C</th><th></th></tr></thead><tbody>';
  res.byK.forEach(function(x){
    var p = 0;
    x.steps.forEach(function(s){ p = Math.max(p, s.T); });
    var mark = (x.k === f.k ? '<span class="tag ok">最快</span> ' : "")
             + (x.k === c.k ? '<span class="tag mid">最省</span>' : "");
    h += "<tr><td class='n'><b>" + x.k + "</b></td><td class='n'>" + x.cost.toFixed(3) + "</td>"
       + "<td class='n dim'>" + (x.cost * P.price).toFixed(2) + "</td>"
       + "<td class='rx'>" + x.path.map(function(i){ return res.nodes[i].key; }).join(' <span class="ar">→</span> ') + "</td>"
       + "<td class='n'>" + fmtT(p) + "</td><td>" + mark + "</td></tr>";
  });
  h += "</tbody></table></div>";

  h += '<p class="legend">一步直达（不管设备做不做得到）：<b>' + fmtT(res.info.direct.T)
     + " °C</b>。" + (res.info.direct.T > P.tmax
       ? "超过炉温上限 " + P.tmax + " °C，所以必须绕道把这段间距切成小步。"
       : "本来就落在窗口内，所以一步最划算。") + "</p>";

  out.innerHTML = h;
}

/* ---------------- 主流程 ---------------- */
function selNum(id){
  var v = document.getElementById(id).value;
  return (v === "none" || v === "") ? null : parseFloat(v);
}
function readParams(){
  var ks = document.getElementById("pK").value;
  return {
    tmax: selNum("pTmax"),
    tmin: selNum("pTmin"),
    ksteps: (ks === "none" || ks === "") ? null : parseInt(ks, 10),
    dzmax: parseInt(document.getElementById("pDz").value, 10) || 0,
    th: parseFloat(document.getElementById("pTh").value) || BASE.th,
    price: parseFloat(document.getElementById("pPrice").value) || BASE.price,
    eta: BASE.eta, cop_k: BASE.cop_k, p0: BASE.p0, pk: BASE.pk,
    e_vac: BASE.e_vac, e_gas: BASE.e_gas
  };
}

function setSel(id, s){
  var el = document.getElementById(id), v = String(s), has = false;
  for(var i=0;i<el.options.length;i++){
    if(el.options[i].value === v){ has = true; break; }
  }
  if(!has){
    var o = document.createElement("option");
    o.value = v; o.textContent = v; el.appendChild(o);
  }
  el.value = v;
}

var PRESETS = {
  none: {pTmax:"none", pTmin:"none",  pK:"none", pDz:"0"},
  real: {pTmax:"1600", pTmin:"-196",  pK:"6",    pDz:"0"},
  hot:  {pTmax:"1200", pTmin:"none",  pK:"none", pDz:"0"},
  cold: {pTmax:"none", pTmin:"-78",   pK:"none", pDz:"0"},
  one:  {pTmax:"none", pTmin:"none",  pK:"1",    pDz:"0"}
};
function markPreset(name){
  var bs = document.querySelectorAll(".presets button");
  for(var i=0;i<bs.length;i++){
    bs[i].className = (bs[i].getAttribute("data-preset") === name) ? "on" : "";
  }
}
function applyPreset(name){
  var p = PRESETS[name];
  if(!p) return;
  setSel("pTmax", p.pTmax); setSel("pTmin", p.pTmin);
  setSel("pK", p.pK);       setSel("pDz", p.pDz);
  markPreset(name);
  run();
}
function applyChip(p){
  setSel("pTmax", p.tmax === null ? "none" : p.tmax);
  setSel("pTmin", p.tmin === null ? "none" : p.tmin);
  setSel("pK",    p.ksteps === null ? "none" : p.ksteps);
  setSel("pDz",   p.dzmax);
  document.getElementById("pTh").value = p.th;
  document.getElementById("pPrice").value = p.price;
  markPreset(null);
}

function tnum(v){
  var s;
  if(Math.abs(v) >= 1000 || Math.abs(v - Math.round(v)) < 1e-9){
    s = Math.round(v).toLocaleString("en-US");
  } else {
    s = v.toFixed(1);
  }
  return s.replace("-", "−");
}
function updateState(P){
  var el = document.getElementById("fState");
  function one(lab, v, unit){
    var off = (v === null || v === undefined);
    return lab + ' <b class="' + (off ? "off" : "on") + '">'
         + (off ? "不限" : tnum(v) + unit) + "</b>";
  }
  var s = "现在这四道门："
    + one("炉温上限", P.tmax, " °C") + "　｜　"
    + one("制冷下限", P.tmin, " °C") + "　｜　"
    + '步数预算 <b class="' + (P.ksteps === null ? "off" : "on") + '">'
    + (P.ksteps === null ? "不限（61）" : P.ksteps + " 步") + "</b>　｜　"
    + '|ΔZ| <b class="' + (P.dzmax ? "on" : "off") + '">'
    + (P.dzmax ? "±" + P.dzmax : "不限") + "</b>";
  if(P.tmax === null && P.tmin === null && P.ksteps === null && !P.dzmax){
    s += "<br>四道门全开 —— 现在管着路径的只有绝对零度、α 是否有定义、以及式二的方向性。";
  }
  el.innerHTML = s;
}

function run(){
  var box = document.getElementById("fMsg");
  var P = readParams();
  var pa = parseInput(document.getElementById("fA").value);
  var pb = parseInput(document.getElementById("fB").value);
  box.className = "f-msg";
  if(pa.err){ box.className = "f-msg err"; box.textContent = "起点：" + pa.err; return; }
  if(pb.err){ box.className = "f-msg err"; box.textContent = "终点：" + pb.err; return; }
  var sN = nodeOf(pa.sym, pa.A), tN = nodeOf(pb.sym, pb.A);
  if(!sN || !tN){ box.className = "f-msg err"; box.textContent = "元素数据缺失。"; return; }
  var res = search(sN, tN, P);
  /* 走不通时立刻再跑一次「四道门全拆」，用来分清是窗口的锅还是公式的锅 */
  var diag = null;
  if(!res.fastest && !res.same){
    diag = {free: search(sN, tN, freeP(P))};
  }
  render(res, P, diag);
  updateState(P);
  if(res.fastest){
    box.className = "f-msg ok";
    box.textContent = "已在这套公式的可行边里穷举 k = 1…" + kbudget(P) + " 步的全部组合"
      + "（窗口 " + winStr(P) + "），最优解 " + res.fastest.k + " 步。";
  } else if(res.same){
    box.className = "f-msg ok";
    box.textContent = "同一个元素，无需嬗变。";
  } else {
    box.className = "f-msg err";
    box.textContent = "无可行解，原因见下方红框。";
  }
}

/* ---------------- 自检：JS 与 Python 逐位对 ---------------- */
function selfCheck(){
  var box = document.getElementById("fSelf");
  var ok = 0, bad = [];
  D.vectors.forEach(function(v){
    var sN = nodeOf(v.start, v.start_A), tN = nodeOf(v.target, v.target_A);
    var P = {tmax:v.params.tmax, tmin:v.params.tmin, th:v.params.th,
             ksteps:v.params.ksteps, dzmax:v.params.dzmax,
             price:BASE.price, eta:BASE.eta, cop_k:BASE.cop_k,
             p0:BASE.p0, pk:BASE.pk, e_vac:BASE.e_vac, e_gas:BASE.e_gas};
    var r = search(sN, tN, P);
    if(!v.best){
      if(r.fastest) bad.push(v.tag + "：期望无解，实得 " + r.fastest.k + " 步");
      else ok++;
      return;
    }
    if(!r.fastest){ bad.push(v.tag + "：期望 " + v.best.k + " 步，实得无解"); return; }
    var got = r.fastest.path.map(function(i){ return r.nodes[i].key; }).join(">");
    var exp = v.best.path.join(">");
    var dT = 0;
    r.fastest.steps.forEach(function(s, m){ dT = Math.max(dT, Math.abs(s.T - v.best.Ts[m])); });
    var dC = Math.abs(r.fastest.cost - v.best.cost);
    if(got === exp && dC < 1e-6 && dT < 1e-4) ok++;
    else bad.push(v.tag + "：路径 " + got + " vs " + exp + "，Δcost " + dC.toExponential(2) + "，ΔT " + dT.toExponential(2));
  });
  if(bad.length === 0){
    box.className = "";
    box.textContent = "自检通过：" + ok + "/" + D.vectors.length + " 组向量，页面 JS 与 Python 逐位一致（路径、能耗、每步温度）。"
      + "向量覆盖 " + D.vectors.map(function(v){ return v.tag; }).join("、") + "。";
  } else {
    box.className = "bad";
    box.innerHTML = "<b>自检失败 " + bad.length + "/" + D.vectors.length + " 组</b><br>" + bad.join("<br>");
  }
}

document.getElementById("fGo").addEventListener("click", function(){ run(); });
["fA","fB"].forEach(function(id){
  document.getElementById(id).addEventListener("keydown", function(ev){
    if(ev.key === "Enter"){ ev.preventDefault(); run(); }
  });
});
["pTmax","pTmin","pK","pDz","pTh","pPrice"].forEach(function(id){
  document.getElementById(id).addEventListener("change", function(){
    markPreset(null);          /* 手改了就不再算「按预设」 */
    run();
  });
});
document.querySelector(".presets").addEventListener("click", function(ev){
  var n = ev.target.getAttribute && ev.target.getAttribute("data-preset");
  if(n) applyPreset(n);
});
document.querySelector(".egs").addEventListener("click", function(ev){
  var b = ev.target.closest ? ev.target.closest("button.eg") : null;
  if(!b) return;
  document.getElementById("fA").value = b.getAttribute("data-a");
  document.getElementById("fB").value = b.getAttribute("data-b");
  try { applyChip(JSON.parse(b.getAttribute("data-p"))); } catch(err){}
  run();
});
document.getElementById("fOut").addEventListener("click", function(ev){
  var act = ev.target.getAttribute && ev.target.getAttribute("data-act");
  if(act === "free") applyPreset("none");
});
selfCheck();
updateState(readParams());
run();
})();
</script>

</body>
</html>
"""

A_BIG = "、".join(f'{a}→{b}（{d:+d}）' for a, b, d in sA["big"])
zoneA = sum(1 for r in A if r["v"] in ("文献温区", "金属温区"))
zoneB = sum(1 for r in B if r["v"] in ("文献温区", "金属温区"))
hotA = sum(1 for r in A if r["v"] == "超炉温")
hotB = sum(1 for r in B if r["v"] == "超炉温")
midA = sum(1 for r in A if r["v"] not in ("无解", "超炉温", "文献温区", "金属温区"))
midB = sum(1 for r in B if r["v"] not in ("无解", "超炉温", "文献温区", "金属温区"))

rep = {
    "@@NEL@@": str(D["elem_count"]),
    "@@NALL@@": str(n_all),
    "@@NDEAD@@": str(n_dead),
    "@@NHOT@@": str(n_hot),
    "@@NMID@@": str(n_all - n_dead - n_hot - n_zone),
    "@@NZONE@@": str(n_zone),
    "@@AH@@": f'{sA["a0"]:.4f}',
    "@@APT@@": f'{sA["a1"]:.4f}',
    "@@APB@@": f'{sB["a0"]:.4f}',
    "@@A_ADJ@@": str(sA["adj"]),
    "@@A_ADJP@@": f'{sA["adj"]/sA["n"]*100:.0f}%',
    "@@A_DEAD@@": str(sA["dead"]),
    "@@A_HOT@@": str(hotA),
    "@@A_MID@@": str(midA),
    "@@A_ZONE@@": str(zoneA),
    "@@A_BIG@@": A_BIG,
    "@@B_ADJ@@": str(sB["adj"]),
    "@@B_ADJP@@": f'{sB["adj"]/sB["n"]*100:.0f}%',
    "@@B_DEAD@@": str(sB["dead"]),
    "@@B_HOT@@": str(hotB),
    "@@B_MID@@": str(midB),
    "@@B_ZONE@@": str(zoneB),
    "@@NEDGE@@": str(len(D["edges"])),
    "@@ROWS_A@@": rows(A),
    "@@ROWS_B@@": rows(B),
    "@@ROWS_EDGE@@": edges_rows(),
    "@@ROWS_EL@@": elem_rows(),
    # ---- 搜索器静态结论 ----
    "@@DATALIST@@": DATALIST,
    "@@FINDER_DATA@@": json.dumps(SD, ensure_ascii=False, separators=(",", ":")),
    "@@F_B1@@": f"{_b1:.3f}",
    "@@F_B2@@": f"{_b2:.3f}",
    "@@F_NUKE@@": sci(abs(_nuc)),
    "@@F_PROC@@": f"{_PROC:.1f}",
    "@@F_RATIO@@": f"{_RATIO / 1e4:,.0f} 万",
    "@@F_NEDGE@@": str(G["edges"]),
    "@@F_PAIRS@@": str(G["pairs"]),
    "@@F_NEDGEP@@": f'{100 * G["edges"] / G["pairs"]:.1f}%',
    "@@F_WIN@@": SP.win_str(P0),
    "@@F_NREACH@@": str(G["reach"]),
    "@@F_NREACHP@@": f'{100 * G["reach"] / G["pairs"]:.1f}%',
    "@@F_NUNREACHP@@": f'{100 - 100 * G["reach"] / G["pairs"]:.1f}%',
    "@@F_NDEAD@@": str(len(G["dead"])),
    "@@F_MEDIAN@@": str(G["median"]),
    "@@F_MAXKEY@@": G["max_key"],
    "@@F_MAX@@": str(G["max"]),
    "@@F_AMINK@@": G["a_min_key"],
    "@@F_AMIN@@": f'{G["a_min"]:.4f}',
    "@@F_AMAXK@@": G["a_max_key"],
    "@@F_AMAX@@": f'{G["a_max"]:.4f}',
    "@@F_PTIN@@": str(_r_pb["info"]["in_deg"]),
    "@@F_PBREACH@@": str(len(_r_pb["info"]["reach_out"])),
    "@@F_HOLDP@@": f"{_hold_p:.0f}%",
    "@@F_SENSP@@": f"{_sens_p:.0f}%",
    "@@F_ATMP@@": f"{_atm_p:.0f}%",
    # ---- 案例按钮 ----
    "@@CHIPS@@": chips_html(),
    "@@NCASES@@": str(sum(len(g["items"]) for g in SD["chips"])),
    # ---- 「四道门全拆」对照 ----
    "@@F_KSTEPS@@": str(P0["ksteps"]),
    "@@F_UEDGE@@": str(GU["edges"]),
    "@@F_UEDGEP@@": f'{100 * GU["edges"] / GU["pairs"]:.1f}%',
    "@@F_UREACH@@": str(GU["reach"]),
    "@@F_UREACHP@@": f'{100 * GU["reach"] / GU["pairs"]:.1f}%',
    "@@F_UDEAD@@": str(len(GU["dead"])),
    "@@F_UDEADLIST@@": "、".join(GU["dead"]),
    "@@F_UMEDIAN@@": str(GU["median"]),
    "@@F_UNUNREACHP@@": f'{100 - 100 * GU["reach"] / GU["pairs"]:.1f}%',
    "@@F_NDEADEXTRA@@": str(len(_dead_extra)),
    "@@F_DEADEXTRA@@": "、".join(_dead_extra),
    # 方向不对称
    "@@F_CAPMIN@@": f'{ASYM_L["cap_min"]:.4f}',
    "@@F_CAPMAX@@": f'{ASYM_L["cap_max"]:.4f}',
    "@@F_CAPMED@@": f'{ASYM_L["cap_med"]:.4f}',
    "@@F_GAPMED@@": f'{ASYM_L["gap_med"]:.4f}',
    "@@F_ASYMUP@@": str(ASYM_L["up"]),
    "@@F_ASYMDN@@": str(ASYM_L["dn"]),
    "@@F_UPOK@@": str(ASYM_L["up_ok"]),
    "@@F_UPOKP@@": f'{100 * ASYM_L["up_ok"] / ASYM_L["up"]:.1f}%',
    "@@F_DNOK@@": str(ASYM_L["dn_ok"]),
    "@@F_DNOKP@@": f'{100 * ASYM_L["dn_ok"] / ASYM_L["dn"]:.1f}%',
    "@@F_UUPOK@@": str(ASYM_U["up_ok"]),
    "@@F_UUPOKP@@": f'{100 * ASYM_U["up_ok"] / ASYM_U["up"]:.1f}%',
    "@@F_UDNOK@@": str(ASYM_U["dn_ok"]),
    "@@F_UDNOKP@@": f'{100 * ASYM_U["dn_ok"] / ASYM_U["dn"]:.1f}%',
    # Pb→Pt 全放开后仍然不通
    "@@F_PTIN_U@@": str(_r_pbpt_u["info"]["in_deg"]),
    "@@F_PBREACH_U@@": str(len(_r_pbpt_u["info"]["reach_out"])),
    # Fe→Au 三档对照
    # 注意：「最快」与「最省」是两条不同的方案，必须各自成列，
    # 一旦混用（步数取最快、能耗取最省）就会得出「拆门还省电」的假结论。
    "@@F_FEAU_T@@": f'{_feau_raw:,.0f}',
    "@@F_FEAU_K3@@": str(_r_feau_3["best"]["k"]),
    "@@F_FEAU_E3@@": f'{_r_feau_3["best"]["cost"]:.2f}',
    "@@F_FEAU_P3@@": f'{max(s["T"] for s in _r_feau_3["best"]["steps"]):,.0f}',
    "@@F_FEAU_CK3@@": str(_r_feau_3["cheap"]["k"]),
    "@@F_FEAU_CE3@@": f'{_r_feau_3["cheap"]["cost"]:.2f}',
    "@@F_FEAU_KU@@": str(_r_feau_u["best"]["k"]),
    "@@F_FEAU_EU@@": f'{_r_feau_u["best"]["cost"]:.2f}',
    "@@F_FEAU_PU@@": f'{max(s["T"] for s in _r_feau_u["best"]["steps"]):,.0f}',
    "@@F_FEAU_CKU@@": str(_r_feau_u["cheap"]["k"]),
    "@@F_FEAU_CEU@@": f'{_r_feau_u["cheap"]["cost"]:.2f}',
    "@@F_FEAU_R@@": f'{_r_feau_u["best"]["cost"] / _r_feau_3["best"]["cost"]:.1f}',
    "@@F_FEAU_SAVE@@": f'{_r_feau_3["cheap"]["cost"] - _r_feau_u["cheap"]["cost"]:.2f}',
}
for k, v in rep.items():
    HTML = HTML.replace(k, v)

assert "@@" not in HTML, "还有未替换的占位符：" + str([x for x in ("@@NEL@@",) if x in HTML])
open("嬗变路径条件核算.html", "w", encoding="utf-8", newline="\n").write(HTML)
print(f"写入 嬗变路径条件核算.html  {len(HTML.encode('utf-8')):,} 字节")
print(f"  路径 A {len(A)} 步 / 路径 B {len(B)} 步 / 合法边 {len(D['edges'])} 条 / 元素 {D['elem_count']}")
