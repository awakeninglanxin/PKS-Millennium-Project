# -*- coding: utf-8 -*-
"""把实测数据生成为页面内联 JS（数字一律来自实测文件，不手写）"""
import json
import numpy as np

SCAN5 = json.load(open("scan5.json", encoding="utf-8"))
LAW = json.load(open("law.json", encoding="utf-8"))
EPS = json.load(open("eps.json", encoding="utf-8"))

NAMES = {
    "tetrahedron": ("四面体", "Tetrahedron"),
    "octahedron": ("八面体", "Octahedron"),
    "cube": ("立方体", "Cube"),
    "merkaba": ("星四面体", "Merkaba"),
    "icosahedron": ("二十面体", "Icosahedron"),
    "dodecahedron": ("十二面体", "Dodecahedron"),
    "rhombic_dodeca": ("菱形十二面体", "Rhombic Dodecahedron"),
    "compound_32": ("十二+二十复合体", "Dodeca+Icosa"),
    "c60_full": ("C60 富勒烯", "C60 Fullerene"),
}
ORDER = ["tetrahedron", "octahedron", "cube", "merkaba", "icosahedron",
         "dodecahedron", "rhombic_dodeca", "compound_32", "c60_full"]

# ---- 曲线：5 柏拉图 ----
curves = {}
eps_axis = [round(x, 3) for x in SCAN5["tetrahedron"]["eps"]]
for g in ["tetrahedron", "octahedron", "cube", "icosahedron", "dodecahedron"]:
    r = SCAN5[g]
    d = {"N": r["N"]}
    for pj in ("lambert", "ortho", "stereo"):
        d[pj] = [None if x is None else round(x, 3) for x in r[pj]]
    curves[g] = d

# ---- 膝点：D_eff 穿越 1.90 的位置（与 law.json 的 ε* 对照）----
def cross(e, v, lev):
    for i in range(len(e) - 1):
        if v[i] is None or v[i + 1] is None or v[i] == v[i + 1]:
            continue
        if (v[i] - lev) * (v[i + 1] - lev) <= 0:
            return round(e[i] + (lev - v[i]) / (v[i + 1] - v[i]) * (e[i + 1] - e[i]), 3)
    return None

knee = {}
for g in curves:
    knee[g] = cross(eps_axis, SCAN5[g]["ortho"], 1.90)

# ---- 波谷检测：平滑后 3σ 显著性 ----
from scipy.signal import argrelextrema
from scipy.ndimage import uniform_filter1d
valley = {}
for g in curves:
    v = np.array([np.nan if x is None else x for x in SCAN5[g]["ortho"]])
    s = uniform_filter1d(v, 3)
    res = v - s
    sig = float(np.sqrt(np.nanmean(res[10:] ** 2)))
    idx = argrelextrema(s, np.less_equal, order=4)[0]
    real = [float(eps_axis[i]) for i in idx
            if (s[max(0, i - 4)] - s[i]) > 3 * sig and (s[min(len(s) - 1, i + 4)] - s[i]) > 3 * sig]
    valley[g] = dict(sigma=round(sig, 4), n=len(real), eps=real)

meta = {g: {"cn": NAMES[g][0], "en": NAMES[g][1], "N": LAW[g]["N"],
            "theta": round(float(np.degrees(LAW[g]["th"])), 3),
            "rho": round(LAW[g]["rho"], 4), "epsLaw": round(LAW[g]["eps"], 4)}
        for g in ORDER}

js = []
js.append("/* ===== 由 _build/eeqt/gen_data.py 生成，请勿手改 ===== */")
js.append("const EEQT_ORDER=%s;" % json.dumps(ORDER))
js.append("const EEQT_META=%s;" % json.dumps(meta, ensure_ascii=False))
js.append("const EEQT_EPSAXIS=%s;" % json.dumps(eps_axis))
js.append("const EEQT_CURVES=%s;" % json.dumps(curves, ensure_ascii=False))
js.append("const EEQT_KNEE=%s;" % json.dumps(knee, ensure_ascii=False))
js.append("const EEQT_VALLEY=%s;" % json.dumps(valley, ensure_ascii=False))
js.append("const EEQT_EPS=%s;" % json.dumps(EPS, ensure_ascii=False))
DQ = json.load(open("dq.json", encoding="utf-8"))
js.append("const EEQT_DQ=%s;" % json.dumps(DQ, ensure_ascii=False))
open("data.js", "w", encoding="utf-8").write("\n".join(js) + "\n")

print("data.js 写出", sum(len(v) for v in eps_axis and [eps_axis] * 1), "轴长", len(eps_axis))
print("膝点:", knee)
print("波谷:", {k: v["n"] for k, v in valley.items()})
