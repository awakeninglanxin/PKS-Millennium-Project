#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""逆M水滴验证配套图（3 张）"""
import os
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from verify_droplet_analytic import (
    analytic_contour, analytic_upper, raster_mask, boundary_pixels,
    top_profile, polyline_dist, resample_arclen, open_arc_metrics, BBOX)

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
R = json.load(open(os.path.join(HERE, "results.json"), encoding="utf-8"))

Xa, Ya, nUp = analytic_contour(2401)
Xd, Yd, nU = analytic_contour(6001)


# ══════════ 图 1：栅格边界 vs 解析曲线（两处放大） ══════════
def fig1():
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.2))
    data = {}
    for res in (256, 512, 1024):
        m, step, xs, ys = raster_mask(res)
        bp = boundary_pixels(m)
        ii, jj = np.where(bp)
        data[res] = (np.column_stack([xs[ii], ys[jj]]), step)

    # (a) 全轮廓
    ax = axes[0]
    ax.plot(Xa, Ya, "k-", lw=1.6, label="analytic (2401 pt)", zorder=5)
    for res, c, s in ((256, "#c62828", 6), (512, "#ef6c00", 3), (1024, "#1565c0", 1.2)):
        P, _ = data[res]
        ax.scatter(P[:, 0], P[:, 1], s=s, c=c, alpha=.45, lw=0,
                   label=f"escape-time raster {res}")
    ax.set_aspect("equal"); ax.grid(alpha=.3)
    ax.set_title("(a) 全轮廓：解析 vs 三点分辨率栅格边界", fontsize=11)
    ax.legend(fontsize=7.5, loc="upper left")
    ax.set_xlabel("x"); ax.set_ylabel("y")

    # (b)(c) 局部放大
    for ax, (x0, x1, y0, y1), ttl in [
        (axes[1], (2.6, 4.02, -0.42, 0.62), "(b) 尖端区放大 (x 2.6–4.0)"),
        (axes[2], (0.35, 1.55, 1.28, 1.72), "(c) 顶部最宽处放大"),
    ]:
        ax.plot(Xa, Ya, "k-", lw=1.8, label="analytic", zorder=5)
        for res, c, s in ((256, "#c62828", 22), (512, "#ef6c00", 10), (1024, "#1565c0", 4)):
            P, st = data[res]
            selp = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1)
            ax.scatter(P[selp, 0], P[selp, 1], s=s, c=c, alpha=.75, lw=0,
                       label=f"raster {res} ({st*1000:.1f} mU/px)")
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.grid(alpha=.3)
        ax.set_title(ttl, fontsize=11); ax.legend(fontsize=7, loc="best")
        ax.set_xlabel("x"); ax.set_ylabel("y")

    fig.suptitle("逆M水滴：解析轮廓与逃逸时间法栅格边界（三种分辨率）", fontsize=13, fontweight="bold")
    fig.tight_layout()
    p = os.path.join(HERE, "fig1_边界一致性.png")
    fig.savefig(p, dpi=160); plt.close(fig)
    print("→", p)


# ══════════ 图 2：偏差的空间分布 + 收敛性 ══════════
def fig2():
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 4.8))

    m, step, xs, ys = raster_mask(1024)
    bp = boundary_pixels(m)
    ii, jj = np.where(bp)
    P = np.column_stack([xs[ii], ys[jj]])
    dist = polyline_dist(P, Xd, Yd)
    near = dist < 3 * step          # 只保留贴合主干的近支，排除逆M集其他分支
    P, dist = P[near], dist[near] / step

    ax = axes[0]
    ax.plot(Xa, Ya, "k-", lw=1.6, label="解析主干", zorder=5)
    small = dist <= 1.0
    ax.scatter(P[small, 0], P[small, 1], s=2, c="#9e9e9e", lw=0,
               label=f"边界像素 ≤1 px（{small.mean()*100:.0f}%）")
    sc = ax.scatter(P[~small, 0], P[~small, 1], s=14, c=dist[~small],
                    cmap="YlOrRd", vmin=1, vmax=3, lw=0,
                    label=f"边界像素 >1 px（{(~small).mean()*100:.0f}%）")
    plt.colorbar(sc, ax=ax, shrink=.85, label="偏差 (px)")
    ax.set_aspect("equal"); ax.grid(alpha=.3)
    ax.set_xlim(-1.5, 4.15); ax.set_ylim(-1.75, 1.75)
    ax.set_title("(a) res=1024：偏差的空间分布\n"
                 "灰=贴合主干；暖色=主干之外的分形细节（泡 / 细丝）", fontsize=10)
    ax.legend(fontsize=7.5, loc="lower left")
    ax.set_xlabel("x"); ax.set_ylabel("y")

    ax = axes[1]
    ms = [256, 512, 1024]
    med = [R["V2"][str(r)]["median_near"] for r in ms]
    p95 = [R["V2"][str(r)]["p95_near"] for r in ms]
    st = [R["V2"][str(r)]["step"] for r in ms]
    ax.loglog(st, med, "o-", label=f"中位（斜率 {R['V2']['convergence']['log2_slope']:.2f}）", lw=2)
    ax.loglog(st, p95, "s--", label=f"P95（斜率 {R['V2']['convergence'].get('p95_log2_slope', float('nan')):.2f}）", lw=2)
    ax.loglog(st, np.array(med[0]) * np.array(st) / st[0], "k:", lw=1.2, label="∝ 像素边长（纯量化）")
    ax.set_xlabel("像素边长（复平面单位）"); ax.set_ylabel("偏差（复平面单位）")
    ax.set_title("(b) 收敛性：中位与 P95 都随 1/res 线性下降\n"
                 "⇒ 主体差异是量化，不是算法错位", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")

    fig.suptitle("逆M水滴：栅格边界相对解析曲线的偏差——空间分布与收敛", fontsize=13, fontweight="bold")
    fig.tight_layout()
    p2 = os.path.join(HERE, "fig2_偏差归因.png")
    fig.savefig(p2, dpi=160); plt.close(fig)
    print("→", p2)


# ══════════ 图 3：上边界与网格质量 ══════════
def fig3():
    m, step, xs, ys = raster_mask(1024)
    xu, yu = analytic_upper(20001)
    prof = top_profile(m, xs, ys, 0.2, 3.6, xu[::-1], yu[::-1])
    sel = (xu >= 0.2) & (xu <= 3.6)
    Xa_u, Ya_u = xu[sel][::-1], yu[sel][::-1]

    Na = 200
    Xa_n, Ya_n, _ = resample_arclen(Xa_u, Ya_u, Na, closed=False)
    Xp_n, Yp_n, _ = resample_arclen(prof[:, 0], prof[:, 1], Na, closed=False)
    dev = polyline_dist(np.column_stack([Xp_n, Yp_n]), Xd, Yd) / step

    fig, axes = plt.subplots(2, 2, figsize=(14, 8))

    ax = axes[0, 0]
    ax.plot(Xa_u, Ya_u, "k-", lw=2, label="解析（精确）")
    ax.plot(prof[:, 0], prof[:, 1], ".", ms=2.5, c="#c62828", label="栅格阶梯（1024，%d 列）" % len(prof))
    ax.set_xlabel("x"); ax.set_ylabel("y")
    ax.set_title("(a) 上边界：解析 vs 栅格（原样）", fontsize=11)
    ax.legend(fontsize=8); ax.grid(alpha=.3)

    ax = axes[0, 1]
    sel2 = (Xa_u > 2.0) & (Xa_u < 2.5)
    ax.plot(Xa_u[sel2], Ya_u[sel2], "k-", lw=2.5, label="解析")
    sp = (prof[:, 0] > 2.0) & (prof[:, 0] < 2.5)
    ax.plot(prof[sp, 0], prof[sp, 1], "s-", ms=3, lw=.8, c="#c62828", label="栅格")
    ax.set_xlabel("x"); ax.set_ylabel("y")
    ax.set_title("(b) 局部放大 x∈[2.0,2.5]：可见像素阶梯", fontsize=11)
    ax.legend(fontsize=8); ax.grid(alpha=.3)

    ax = axes[1, 0]
    s = np.arange(Na) / (Na - 1)
    ax.plot(s, dev, "-o", ms=3, c="#c62828", lw=1)
    ax.axhline(np.median(dev), color="k", ls="--", lw=1,
               label=f"中位 {np.median(dev):.2f} px")
    ax.axhline(1.0, color="#1565c0", ls=":", lw=1, label="1 px")
    ax.set_xlabel("归一化弧长"); ax.set_ylabel("节点到真实曲线距离 (px)")
    ax.set_title("(c) 200 个等弧长节点的位置误差", fontsize=11)
    ax.legend(fontsize=8); ax.grid(alpha=.3)

    ax = axes[1, 1]
    ka = open_arc_metrics(Xa_n, Ya_n)
    kp = open_arc_metrics(Xp_n, Yp_n)
    for X, Y, c, lb in ((Xa_n, Ya_n, "k", f"解析  TV={ka['kappa_tv']:.2f}"),
                        (Xp_n, Yp_n, "#c62828", f"栅格  TV={kp['kappa_tv']:.1f}")):
        dx, dy = np.diff(X), np.diff(Y)
        seg = np.hypot(dx, dy)
        ang = np.unwrap(np.arctan2(dy, dx))
        kap = np.diff(ang) / seg[:-1]
        ax.semilogy(np.abs(kap) + 1e-3, "-", c=c, lw=1.4, label=lb)
    ax.set_xlabel("节点序号"); ax.set_ylabel(r"$|\kappa|$ (log)")
    ax.set_ylim(1e-3, 1e3)
    ax.set_title("(d) 离散曲率：栅格锯齿把 κ 打散", fontsize=11)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")

    fig.suptitle("逆M水滴：上边界贴合度与网格质量（res=1024，x∈[0.2,3.6]）",
                 fontsize=13, fontweight="bold")
    fig.tight_layout()
    p = os.path.join(HERE, "fig3_网格质量.png")
    fig.savefig(p, dpi=160); plt.close(fig)
    print("→", p)


if __name__ == "__main__":
    fig1(); fig2(); fig3()
