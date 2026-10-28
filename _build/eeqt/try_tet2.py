# -*- coding: utf-8 -*-
"""四面体 stereo 三方案对照：更多点 / 收窄窗口 / 两者"""
import time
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
cases = [
    ("300M_lim285", dict(npts=300_000_000, lim=2.85)),
    ("150M_lim190", dict(npts=150_000_000, lim=1.90)),
    ("120M_lim150", dict(npts=120_000_000, lim=1.50)),
]
for tag, kw in cases:
    t0 = time.time()
    NB, CB, SB = R2.accum(np.asarray(g(), float), 0.64, "stereo", 1150, 2, kw["npts"], lim=kw["lim"])
    print(f"{tag} {time.time()-t0:.1f}s empty={(NB<=0).mean()*100:.1f}%")
    rgb = tone2(NB, CB, SB, qlo=2.0, gam=0.70, floor=0.14)
    R2.save(rgb, f"_try4/tet_{tag}.webp", f"_try4/t_{tag}.webp")
