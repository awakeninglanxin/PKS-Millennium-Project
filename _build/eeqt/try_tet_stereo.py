# -*- coding: utf-8 -*-
"""调试：四面体 stereo 稀疏空洞 / 发灰问题 —— 试三种点数与 lo 分位"""
import time, sys
import numpy as np
from scipy.ndimage import gaussian_filter
import eeqt_core as E
import render2 as R2

PAPER = R2.PAPER


def tone2(NB, CB, SB, qlo=4.0, gam=0.78, floor=0.30):
    N = gaussian_filter(NB, 2.0); C = gaussian_filter(CB, 2.0); S = gaussian_filter(SB, 2.0)
    nz = N[N > 0]
    lo = np.percentile(nz, qlo); hi = np.percentile(nz, 99.9)
    t = np.clip((np.log(np.maximum(N, lo)) - np.log(lo)) / max(np.log(hi) - np.log(lo), 1e-9), 0, 1) ** gam
    hue_det = np.degrees(np.arctan2(S, C))
    hue = (R2.HUE_LO + (R2.HUE_HI - R2.HUE_LO) * t) * (1 - R2.DET_W) + hue_det * R2.DET_W
    L = 0.968 - 0.925 * t
    Sa = 0.26 + 0.42 * np.sin(np.pi * t) ** 0.7
    rgb = R2.hsl_to_rgb(hue, np.clip(Sa, 0, 1), L)
    w = np.clip((N - floor * lo) / ((1 - floor) * lo), 0, 1)[..., None]
    return np.clip(PAPER * (1 - w) + rgb * w, 0, 1)


g = E.GEOMETRIES["tetrahedron"][1]
for npts in (60_000_000, 150_000_000):
    t0 = time.time()
    NB, CB, SB = R2.accum(np.asarray(g(), float), 0.64, "stereo", 1150, 2, npts)
    dt = time.time() - t0
    frac = (NB <= 0).mean()
    print(f"npts={npts/1e6:.0f}M  {dt:.1f}s  空像素={frac*100:.2f}%  中位密度={np.median(NB[NB>0]):.1f}")
    for tag, kw in (("a", {}), ("b", dict(qlo=1.5, floor=0.10)), ("c", dict(qlo=2.5, gam=0.62, floor=0.16))):
        rgb = tone2(NB, CB, SB, **kw)
        R2.save(rgb, f"_try4/tet_ste_{npts//1_000_000}M_{tag}.webp", f"_try4/t_{npts//1_000_000}M_{tag}.webp")
        print("   saved", tag)
