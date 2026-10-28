# -*- coding: utf-8 -*-
"""把 9 几何的实测数据生成为页面内联 JS（数字一律来自实测文件，不手写）

输入：
    scan9.json  9 几何 × 47 点 ε × 3 投影 的 D_eff 曲线（scan_full9.py）
    law.json    N / θ_min / ρ*=θ/6 / ε*公式
    eps.json    画廊 27 张图实际用的 ε
    dq9.json    9 几何 × 3 投影 的多重分形谱（dq9.py）
输出：
    data9.js    EEQT_ORDER / META / EPSAXIS / CURVES / KNEE / VALLEY / EPS / DQ
"""
import json
import numpy as np
from scipy.signal import argrelextrema
from scipy.ndimage import uniform_filter1d

SCAN = json.load(open("scan9.json", encoding="utf-8"))
LAW = json.load(open("law.json", encoding="utf-8"))
EPS = json.load(open("eps.json", encoding="utf-8"))
DQ = json.load(open("dq9.json", encoding="utf-8"))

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
PLATONIC = ["tetrahedron", "octahedron", "cube", "icosahedron", "dodecahedron"]

eps_axis = [round(float(x), 3) for x in SCAN["tetrahedron"]["eps"]]

curves = {}
for g in ORDER:
    r = SCAN[g]
    d = {"N": r["N"]}
    for pj in ("lambert", "ortho", "stereo"):
        d[pj] = [None if x is None else round(float(x), 3) for x in r[pj]]
    curves[g] = d


def cross(e, v, lev):
    for i in range(len(e) - 1):
        if v[i] is None or v[i + 1] is None or v[i] == v[i + 1]:
            continue
        if (v[i] - lev) * (v[i + 1] - lev) <= 0:
            return round(e[i] + (lev - v[i]) / (v[i + 1] - v[i]) * (e[i + 1] - e[i]), 3)
    return None


knee = {g: cross(eps_axis, SCAN[g]["ortho"], 1.90) for g in ORDER}

valley = {}
for g in ORDER:
    v = np.array([np.nan if x is None else x for x in SCAN[g]["ortho"]])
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

js = ["/* ===== 由 _build/eeqt/gen_data9.py 生成，请勿手改 ===== */"]
js.append("const EEQT_ORDER=%s;" % json.dumps(ORDER))
js.append("const EEQT_PLATONIC=%s;" % json.dumps(PLATONIC))
js.append("const EEQT_META=%s;" % json.dumps(meta, ensure_ascii=False))
js.append("const EEQT_EPSAXIS=%s;" % json.dumps(eps_axis))
js.append("const EEQT_CURVES=%s;" % json.dumps(curves, ensure_ascii=False))
js.append("const EEQT_KNEE=%s;" % json.dumps(knee, ensure_ascii=False))
js.append("const EEQT_VALLEY=%s;" % json.dumps(valley, ensure_ascii=False))
js.append("const EEQT_EPS=%s;" % json.dumps(EPS, ensure_ascii=False))
js.append("const EEQT_DQ=%s;" % json.dumps(DQ, ensure_ascii=False))
open("data9.js", "w", encoding="utf-8").write("\n".join(js) + "\n")

print("轴长", len(eps_axis), "曲线数", len(curves))
print("%-16s %3s %8s %8s %8s %8s" % ("geom", "N", "th", "eps*", "knee", "dev"))
for g in ORDER:
    m = meta[g]; k = knee[g]
    dev = "—" if k is None else round(m["epsLaw"] - k, 3)
    print("%-16s %3d %8.3f %8.4f %8s %8s" % (g, m["N"], m["theta"], m["epsLaw"],
                                             "—" if k is None else k, dev))
print("波谷:", {g: valley[g]["n"] for g in ORDER})
print("σ:", {g: valley[g]["sigma"] for g in ORDER})
print("merkaba-cube 逐点差:", max(abs(a - b) for a, b in
      zip([x for x in curves["merkaba"]["ortho"] if x is not None],
          [x for x in curves["cube"]["ortho"] if x is not None])))
print("Dq 行数", sum(len(v) for v in DQ.values()))
