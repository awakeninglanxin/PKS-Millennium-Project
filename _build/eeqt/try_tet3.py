# -*- coding: utf-8 -*-
"""四面体 stereo：加大高斯核 + 降地板，看能否把散点收成云雾"""
import time
import numpy as np
from scipy.ndimage import gaussian_filter
import eeqt_core as E
import render2 as R2

PAPER = R2.PAPER


def tone3(NB, CB, SB, sig=3.2, qlo=2.0, gam=0.72, floor=0.08):
    N = gaussian_filter(NB, sig); C = gaussian_filter(CB, sig); S = gaussian_filter(SB, sig)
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
t0 = time.time()
NB, CB, SB = R2.accum(np.asarray(g(), float), 0.64, "stereo", 1150, 2, 200_000_000)
print(f"200M {time.time()-t0:.1f}s")
for tag, kw in (("s32", dict(sig=3.2)), ("s45", dict(sig=4.5, gam=0.66, floor=0.05))):
    R2.save(tone3(NB, CB, SB, **kw), f"_try4/tet200_{tag}.webp", f"_try4/t_tet200_{tag}.webp")
    print("saved", tag)
