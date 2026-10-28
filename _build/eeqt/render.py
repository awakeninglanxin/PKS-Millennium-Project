# -*- coding: utf-8 -*-
"""EEQT 量子分形画廊 —— 预渲染器（密度+色相分离的「墨/纸」双色调）

渲染原理
--------
1. 采样：批量多链随机迭代（等价长链遍历），流式投放，不存点云
2. 累积：双线性 splat 到 SS 倍超采样缓冲
   N  = 密度；C,S = 每探测器色相的单位向量圆周均值（避免 RGB 平均去饱和）
3. 色调映射：密度压缩动态范围 -> t；色相由 detector 圆周均值决定
   亮色（宣纸+墨）：L = 0.965 - 0.82 t^0.85, S = 0.55 + 0.25 t
"""
import os, sys, json, time
import numpy as np
from PIL import Image
import eeqt_core as E

PAPER = (0.973, 0.960, 0.933)   # #f8f5ee
HUE_BASE, HUE_SPAN = 208.0, 104.0   # 色相带：104°(绿) ~ 208°(蓝)


def detector_hues(N):
    """黄金角错开，避免相邻顶点色相撞车"""
    f = (np.arange(N) * 0.61803398875) % 1.0
    return HUE_BASE - HUE_SPAN * f


def hsl_to_rgb(h, s, l):
    h = (h % 360) / 60.0
    c = (1 - np.abs(2 * l - 1)) * s
    x = c * (1 - np.abs(h % 2 - 1))
    m = l - c / 2
    hh = h.astype(np.int32) % 6 if isinstance(h, np.ndarray) else int(h) % 6
    r = np.zeros_like(l); g = np.zeros_like(l); b = np.zeros_like(l)
    z = np.zeros_like(c)
    lut = [(c, x, z), (x, c, z), (z, c, x), (z, x, c), (x, z, c), (c, z, x)]
    for k, (rr, gg, bb) in enumerate(lut):
        msk = hh == k
        r[msk] = rr[msk]; g[msk] = gg[msk]; b[msk] = bb[msk]
    return np.stack([r + m, g + m, b + m], -1)


def render(dirs, eps, proj, res=1280, ss=2, npts=6_000_000, seed=7, rot=(0, 0, 0)):
    dirs = E.quat_rot(dirs, *rot)
    N = len(dirs)
    Wt = int(res * ss)
    Ht = Wt
    bufN = np.zeros(Wt * Ht, np.float32)
    bufC = np.zeros(Wt * Ht, np.float32)
    bufS = np.zeros(Wt * Ht, np.float32)

    # 视窗：投影平面坐标 -> 屏幕
    lim = 2.85 if proj == "stereo" else 1.06
    sc = (Wt / 2 - 1) / lim

    hue = detector_hues(N)
    hcos = np.cos(np.deg2rad(hue)).astype(np.float32)
    hsin = np.sin(np.deg2rad(hue)).astype(np.float32)

    nchains = 4096
    eps2 = eps * eps
    rng = np.random.default_rng(seed)
    R = rng.normal(size=(nchains, 3))
    R /= np.linalg.norm(R, axis=1, keepdims=True)

    def step(R):
        ndr = R @ dirs.T
        p = (1 + eps2 + 2 * eps * ndr) / (N * (1 + eps2))
        c = np.cumsum(p, axis=1)
        u = rng.random((len(R), 1)) * c[:, -1:]
        idx = np.clip((c < u).sum(axis=1), 0, N - 1)
        nd = ndr[np.arange(len(R)), idx]
        num = (1 - eps2) * R + (2 * eps * (1 + eps * nd))[:, None] * dirs[idx]
        den = (1 + eps2 + 2 * eps * nd)[:, None]
        out = num / den
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        return out, idx

    for _ in range(220):
        R, _ = step(R)

    done = 0
    chunk = 60
    while done < npts:
        Ps, Is = [], []
        for _ in range(chunk):
            R, idx = step(R)
            Ps.append(R.astype(np.float32)); Is.append(idx)
        P = np.concatenate(Ps); I = np.concatenate(Is)
        done += len(P)
        Q = E.project(P.astype(np.float64), proj)
        ok = np.isfinite(Q).all(1)
        Q = Q[ok]; I = I[ok]
        if len(Q) == 0:
            continue
        X = (Q[:, 0] * sc + Wt / 2 - .5)
        Y = (-Q[:, 1] * sc + Ht / 2 - .5)
        m = (X >= 0) & (X < Wt - 1) & (Y >= 0) & (Y < Ht - 1)
        X = X[m]; Y = Y[m]; I = I[m]
        x0 = X.astype(np.int32); y0 = Y.astype(np.int32)
        fx = (X - x0).astype(np.float32); fy = (Y - y0).astype(np.float32)
        i00 = y0 * Wt + x0; i10 = i00 + 1; i01 = i00 + Wt; i11 = i01 + 1
        w00 = (1 - fx) * (1 - fy); w10 = fx * (1 - fy)
        w01 = (1 - fx) * fy; w11 = fx * fy
        cc = hcos[I]; ss_ = hsin[I]
        for ii, ww in ((i00, w00), (i10, w10), (i01, w01), (i11, w11)):
            bufN += np.bincount(ii, weights=ww, minlength=Wt * Ht).astype(np.float32)
            bufC += np.bincount(ii, weights=ww * cc, minlength=Wt * Ht).astype(np.float32)
            bufS += np.bincount(ii, weights=ww * ss_, minlength=Wt * Ht).astype(np.float32)

    NB = bufN.reshape(Ht, Wt); CB = bufC.reshape(Ht, Wt); SB = bufS.reshape(Ht, Wt)
    # 降采样到目标分辨率（块平均 = 抗锯齿）
    if ss > 1:
        f = ss
        NB = NB.reshape(res, f, res, f).mean((1, 3))
        CB = CB.reshape(res, f, res, f).mean((1, 3))
        SB = SB.reshape(res, f, res, f).mean((1, 3))

    nz = NB[NB > 0]
    nref = np.percentile(nz, 99.5) if len(nz) else 1.0
    t = np.clip((NB / max(nref, 1e-9)) ** 0.20, 0, 1)
    hue = np.degrees(np.arctan2(SB, CB))
    L = 0.965 - 0.815 * t ** 0.85
    Ss = np.clip(0.52 + 0.30 * t, 0, 1) * (t > 0.004)
    rgb = hsl_to_rgb(hue, Ss, L)
    rgb[t <= 0.004] = PAPER
    return np.clip(rgb, 0, 1), NB


def save(rgb, path_full, path_thumb):
    im = Image.fromarray((rgb * 255 + .5).astype(np.uint8))
    os.makedirs(os.path.dirname(path_full), exist_ok=True)
    im.save(path_full, "WEBP", quality=88, method=6)
    im.resize((440, 440), Image.LANCZOS).save(path_thumb, "WEBP", quality=84, method=6)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        dirs = np.asarray(E.get_cube(), float)
        for pj in ("ortho", "stereo"):
            for eps in (0.55, 0.70, 0.82):
                t0 = time.time()
                rgb, NB = render(dirs, eps, pj, res=900, ss=2, npts=3_000_000)
                save(rgb, f"_try/cube_{pj}_{eps}.webp", f"_try/cube_{pj}_{eps}_t.webp")
                print(pj, eps, f"{time.time()-t0:.1f}s")
