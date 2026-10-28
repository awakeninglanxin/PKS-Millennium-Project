# -*- coding: utf-8 -*-
"""球极列统一改色调：σ=3.4 / floor=0.06 / γ=0.70；ε 从 eps.json 读，出图到 _try5"""
import os, sys, json, time
import numpy as np
from scipy.ndimage import gaussian_filter
import eeqt_core as E
import render2 as R2

PAPER = R2.PAPER
EPS = json.load(open("eps.json", encoding="utf-8"))


def tone3(NB, CB, SB, sig=3.4, qlo=2.0, gam=0.70, floor=0.06):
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


if __name__ == "__main__":
    proj = os.environ.get("PROJ", "stereo")
    sig = float(os.environ.get("SIG", "3.4"))
    out = os.environ.get("OUT", "_try5")
    for name in (sys.argv[1:] or ["cube"]):
        gf = E.GEOMETRIES[name][1]
        eps = EPS[name][proj]
        t0 = time.time()
        NB, CB, SB = R2.accum(np.asarray(gf(), float), eps, proj, 1150, 2, 60_000_000)
        R2.save(tone3(NB, CB, SB, sig=sig), f"{out}/{name}_{proj}.webp", f"{out}/{name}_{proj}_t.webp")
        print(f"{name} {proj} eps={eps} sig={sig} {time.time()-t0:.1f}s")
