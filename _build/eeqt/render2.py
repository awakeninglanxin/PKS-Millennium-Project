# -*- coding: utf-8 -*-
"""EEQT 量子分形画廊 —— 预渲染器 v2

累积三张缓冲：N（密度）、Wc/Ws（探测器色相圆周均值）
色调映射：对数分位映射 + 青→紫密度渐变 + 探测器身份微调色相
"""
import os, sys, time
import numpy as np
from PIL import Image
import eeqt_core as E

PAPER = np.array([0.972, 0.958, 0.930], np.float32)   # #f8f4ed
HUE_LO, HUE_HI = 191.0, 272.0      # 稀 -> 密：青 -> 紫
DET_W = 0.42                        # 探测器身份对色相的影响权重


def detector_hues(N):
    f = (np.arange(N) * 0.61803398875) % 1.0
    return 178.0 - 96.0 * f


def hsl_to_rgb(h, s, l):
    h6 = (np.asarray(h) % 360.0) / 60.0
    c = (1 - np.abs(2 * l - 1)) * s
    x = c * (1 - np.abs(h6 % 2 - 1))
    m = l - c / 2
    z = np.zeros_like(c)
    hi = h6.astype(np.int32) % 6
    lut = [(c, x, z), (x, c, z), (z, c, x), (z, x, c), (x, z, c), (c, z, x)]
    r = np.zeros_like(c); g = np.zeros_like(c); b = np.zeros_like(c)
    for k, (rr, gg, bb) in enumerate(lut):
        mk = hi == k
        r[mk] = rr[mk]; g[mk] = gg[mk]; b[mk] = bb[mk]
    return np.stack([r + m, g + m, b + m], -1)


def accum(dirs, eps, proj, res, ss, npts, seed=7, rot=(0, 0, 0), lim=None):
    dirs = E.quat_rot(dirs, *rot).astype(np.float32)
    N = len(dirs)
    Wt = int(res * ss)
    bufN = np.zeros(Wt * Wt, np.float64)
    bufC = np.zeros(Wt * Wt, np.float64)
    bufS = np.zeros(Wt * Wt, np.float64)

    if lim is None:
        lim = 2.85 if proj == "stereo" else 1.055
    sc = (Wt / 2 - 1) / lim
    hw = Wt / 2 - .5
    hue = detector_hues(N)
    hcos = np.cos(np.deg2rad(hue)).astype(np.float32)
    hsin = np.sin(np.deg2rad(hue)).astype(np.float32)

    nchains = 32768
    eps2 = np.float32(eps * eps)
    a1 = np.float32(1 - eps2)
    e2 = np.float32(2 * eps)
    den0 = np.float32(1 + eps2)
    Nf = np.float32(N)
    rng = np.random.default_rng(seed)
    R = rng.normal(size=(nchains, 3)).astype(np.float32)
    R /= np.linalg.norm(R, axis=1, keepdims=True)
    ar = np.arange(nchains)

    def step(R):
        ndr = R @ dirs.T
        p = (den0 + e2 * ndr) / (Nf * den0)
        c = np.cumsum(p, axis=1)
        u = rng.random((len(R), 1), dtype=np.float32) * c[:, -1:]
        idx = np.clip((c < u).sum(axis=1), 0, N - 1)
        nd = ndr[ar, idx]
        out = (a1 * R + (e2 * (1 + eps * nd))[:, None] * dirs[idx]) / (den0 + e2 * nd)[:, None]
        return out, idx

    for _ in range(220):
        R, _ = step(R)

    chunk = 24
    done = 0
    while done < npts:
        PB = np.empty((chunk, nchains, 3), np.float32)
        IB = np.empty((chunk, nchains), np.int32)
        for k in range(chunk):
            R, idx = step(R)
            PB[k] = R; IB[k] = idx
        done += chunk * nchains
        P = PB.reshape(-1, 3); I = IB.reshape(-1)

        x = P[:, 0]; y = P[:, 1]; z = P[:, 2]
        if proj == "ortho":
            X = x; Y = y
        elif proj == "lambert":
            lr = np.sqrt(np.maximum((1 - z) * 0.5, 0))
            rxy = np.sqrt(x * x + y * y)
            s = np.where(rxy < 1e-12, 0.0, lr / np.maximum(rxy, 1e-30))
            X = x * s; Y = y * s
        else:
            d = 1 + z
            ok = d > 1e-3
            dd = np.where(ok, d, 1e-3)
            X = np.where(ok, x / dd, np.inf); Y = np.where(ok, y / dd, np.inf)

        px = np.rint(X * sc + hw); py = np.rint(-Y * sc + hw)
        m = (px >= 0) & (px < Wt) & (py >= 0) & (py < Wt)
        if not m.any():
            continue
        ii = (py[m].astype(np.intp) * Wt + px[m].astype(np.intp))
        jj = I[m]
        bufN += np.bincount(ii, minlength=Wt * Wt)
        bufC += np.bincount(ii, weights=hcos[jj].astype(np.float64), minlength=Wt * Wt)
        bufS += np.bincount(ii, weights=hsin[jj].astype(np.float64), minlength=Wt * Wt)

    NB = bufN.reshape(Wt, Wt); CB = bufC.reshape(Wt, Wt); SB = bufS.reshape(Wt, Wt)
    if ss > 1:
        NB = NB.reshape(res, ss, res, ss).mean((1, 3))
        CB = CB.reshape(res, ss, res, ss).mean((1, 3))
        SB = SB.reshape(res, ss, res, ss).mean((1, 3))
    return NB, CB, SB


def tone(NB, CB, SB, light=True):
    from scipy.ndimage import gaussian_filter
    nz0 = NB[NB > 0]
    if len(nz0) < 1000:
        return np.tile(PAPER, (NB.shape[0], NB.shape[1], 1))
    # 密度平滑：把有限点的「沙砾/气泡」压成连续墨色，结构尺度 >> 2px 不受损
    N = gaussian_filter(NB, 2.0)
    C = gaussian_filter(CB, 2.0)
    S = gaussian_filter(SB, 2.0)
    nz = N[N > 0]
    lo = np.percentile(nz, 4.0)
    hi = np.percentile(nz, 99.9)
    t = (np.log(np.maximum(N, lo)) - np.log(lo)) / max(np.log(hi) - np.log(lo), 1e-9)
    t = np.clip(t, 0, 1) ** 0.78

    hue_det = np.degrees(np.arctan2(S, C))
    hue = HUE_LO + (HUE_HI - HUE_LO) * t
    hue = hue * (1 - DET_W) + hue_det * DET_W
    L = 0.968 - 0.925 * t
    Sa = 0.26 + 0.42 * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.7
    rgb = hsl_to_rgb(hue, np.clip(Sa, 0, 1), L)
    # 平滑过渡到纸色（硬截断会在暗区砍出 1-2px 白麻点）
    w = np.clip((N - 0.30 * lo) / (0.70 * lo), 0, 1)[..., None]
    rgb = PAPER * (1 - w) + rgb * w
    return np.clip(rgb, 0, 1)


def save(rgb, path_full, path_thumb, full_px=None):
    im = Image.fromarray((rgb * 255 + .5).astype(np.uint8))
    os.makedirs(os.path.dirname(path_full), exist_ok=True)
    im.save(path_full, "WEBP", quality=90, method=6)
    im.resize((460, 460), Image.LANCZOS).save(path_thumb, "WEBP", quality=86, method=6)


def one(geom_fn, eps, proj, res=1100, ss=2, npts=30_000_000, tag="x"):
    t0 = time.time()
    NB, CB, SB = accum(np.asarray(geom_fn(), float), eps, proj, res, ss, npts)
    rgb = tone(NB, CB, SB)
    print(f"  {tag} res={res} npts={npts/1e6:.0f}M  {time.time()-t0:.1f}s")
    return rgb


if __name__ == "__main__":
    g = E.GEOMETRIES["cube"][1]
    for eps in (0.70, 0.76, 0.82):
        rgb = one(g, eps, "ortho", res=1000, npts=30_000_000, tag=f"cube{eps}")
        save(rgb, f"_try3/cube_{eps}.webp", f"_try3/cube_{eps}_t.webp")
