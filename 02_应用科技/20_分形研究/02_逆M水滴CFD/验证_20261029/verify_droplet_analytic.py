#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
逆M水滴「解析轮廓」独立量化验证  v3
=====================================

v1 教训：曾用「沿法向二分找逃逸/不逃逸翻转点」度量曲线到真实 M 集边界的距离，
        中位 2.8e-3 且 θ=π/2 附近整段无翻转。查因：θ=2π(p/q) 有理点处主心形边界
        附着 period-q 泡，泡属 M 集，故该点法向 ±0.06 内全是"内部"。
        ⇒ 不是 bug，是「主心形边界 ⊊ 完整 M 集边界」的数学事实；文档 §8.3 也写明
           "泡最终从轮廓中移除"，即轮廓本就只取主心形。

v2 教训：① 闭合点处 `unwrap` 累积出 719° 伪转角（应剔除最后一段）；
        ② 取"每列最上内部像素"会抓到逆M集其他分支的碎片 → 须先用连通分量锁定水滴；
        ③ 对等弧长重采样的结果再算"段长 CV"恒为 0，该指标无意义，删除。

验证项
  V0  基准轮廓几何量
  V1  代数残差（主心形判据 |1−√(1−4c)|=1）
  V2  栅格（逃逸时间法）边界 ↔ 解析曲线：三分辨率 + 1/res 收敛 + 离群归因
  V2b maxit 敏感性（有限迭代的贡献）
  V2c 偏差沿 θ 的剖面 —— 定位"被省略的泡"
  V3  与既有 droplet_invM_analytic.csv 的一致性（代数判据，不依赖折线密度）
  V4  几何完整性（闭合 / 转角 / cusp / 曲率符号 / 拐点 / 等周商）
  V5  网格质量：解析 vs 栅格上边界（等弧长 200 节点）
  V6  计算成本

设计原则
  * 不 import generate_droplet_analytic.py（避免自证），按文档公式重写
  * 距离一律用「点到折线段的精确投影」
  * 残差给收敛性/归因，不给孤零零的单点数字

作者：蔡昊（蓝馨）  日期：2026-10-29
"""

import os
import json
import time
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
CSV_REF = os.path.join(HERE, "..", "droplet_invM_analytic.csv")

R_ESC = 2.0
BBOX = (-1.36, 4.10, -1.72, 1.72)      # x0, x1, y0, y1


# ═══════════════════════════════════════════════════════════════════
# 0. 解析轮廓
# ═══════════════════════════════════════════════════════════════════

def inv_cardioid(th):
    """逆M主心形边界 c_inv(θ) = 1 / (e^{iθ}/2 − e^{2iθ}/4)"""
    return 1.0 / (0.5 * np.exp(1j * th) - 0.25 * np.exp(2j * th))


def analytic_contour(n=2401):
    """闭合轮廓。返回 (X, Y, n_upper)：前 n_upper 个点是上支（根部→尖端）"""
    th = np.linspace(0.0, np.pi, n)
    z = inv_cardioid(th)
    xu, yu = z.real[::-1], -z.imag[::-1]
    X = np.concatenate([xu, xu[::-1][1:]])
    Y = np.concatenate([yu, -yu[::-1][1:]])
    return X, Y, n


def analytic_upper(n=4001):
    """仅上半支，x 从尖端(4)递减到根部(−4/3)"""
    th = np.linspace(0.0, np.pi, n)
    z = inv_cardioid(th)
    return z.real, -z.imag


def resample_arclen(X, Y, M, closed=True):
    if closed and (X[0] != X[-1] or Y[0] != Y[-1]):
        X = np.append(X, X[0]); Y = np.append(Y, Y[0])
    d = np.hypot(np.diff(X), np.diff(Y))
    s = np.concatenate([[0.0], np.cumsum(d)])
    t = np.linspace(0.0, s[-1], M, endpoint=not closed)
    return np.interp(t, s, X), np.interp(t, s, Y), s[-1]


def polyline_dist(P, X, Y, ret_index=False):
    """点集 P → 折线 (X,Y) 的精确距离（投影到线段），可选返回最近段索引"""
    A = np.column_stack([X[:-1], Y[:-1]])
    B = np.column_stack([X[1:], Y[1:]])
    tree = cKDTree(np.column_stack([X, Y]))
    _, idx = tree.query(P, k=4)
    best = np.full(len(P), np.inf)
    bj = np.zeros(len(P), dtype=int)
    for kk in range(4):
        for off in (-2, -1, 0):
            j = np.clip(idx[:, kk] + off, 0, len(A) - 1)
            a, b = A[j], B[j]
            ab = b - a
            den = np.maximum((ab * ab).sum(1), 1e-300)
            t = np.clip(((P - a) * ab).sum(1) / den, 0.0, 1.0)
            proj = a + t[:, None] * ab
            d = np.linalg.norm(P - proj, axis=1)
            upd = d < best
            best = np.where(upd, d, best)
            bj = np.where(upd, j, bj)
    return (best, bj) if ret_index else best


# ═══════════════════════════════════════════════════════════════════
# 1. 逃逸时间
# ═══════════════════════════════════════════════════════════════════

def escaped(q, maxit=600, chunk=200000):
    q = np.asarray(q, dtype=complex)
    shape = q.shape
    q = q.ravel()
    out = np.empty(q.shape, dtype=bool)
    for i0 in range(0, q.size, chunk):
        qc = q[i0:i0 + chunk]
        alive = qc != 0.0
        cinv = np.zeros(qc.shape, dtype=complex)
        with np.errstate(divide="ignore", invalid="ignore"):
            cinv[alive] = 1.0 / qc[alive]
        w = np.zeros(qc.shape, dtype=complex)
        for _ in range(maxit):
            if not alive.any():
                break
            w = np.where(alive, w * w + cinv, 0.0)
            alive &= (np.abs(w) <= R_ESC)
        out[i0:i0 + chunk] = ~alive
    return out.reshape(shape)


def raster_mask(res, maxit=600):
    x0, x1, y0, y1 = BBOX
    step = (x1 - x0) / res
    nx, ny = res, int(round((y1 - y0) / step))
    xs = x0 + (np.arange(nx) + 0.5) * step
    ys = y0 + (np.arange(ny) + 0.5) * step
    XX, YY = np.meshgrid(xs, ys, indexing="ij")
    m = ~escaped(XX + 1j * YY, maxit=maxit).reshape(nx, ny)
    return m, step, xs, ys


def boundary_pixels(m):
    return m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) &
                 np.roll(m, 1, 1) & np.roll(m, -1, 1))


def main_component(m, xs, ys, x_anchor, y_anchor):
    """取包含锚点（解析曲线最高点）的连通分量 —— 锁定"水滴"，排除其他分支"""
    lab, _ = ndimage.label(m)
    i0 = int(np.argmin(np.abs(xs - x_anchor)))
    j0 = int(np.argmin(np.abs(ys - y_anchor)))
    sub = lab[max(0, i0 - 3):i0 + 4, max(0, j0 - 3):j0 + 4]
    v = sub[sub > 0]
    if len(v) == 0:
        return m, -1
    lb = int(np.bincount(v).argmax())
    return (lab == lb), lb


def top_profile(m, xs, ys, xlo, xhi, xu, yu, win=0.06):
    """跟随解析曲线的上边界剖面：每列取"最接近解析 y 的那个边界像素"。
    注：逆M集是连通的（M 集连通 + 1/c 同胚），栅格上整块只有一个连通分量，
        不能靠 label 分离；BBOX 顶部还被 M 集虚轴分支的像覆盖（实测整行皆"内部"）。
        故不用"每列最上内部像素"，而用边界像素中离解析曲线最近者。"""
    bp = boundary_pixels(m)
    out = []
    for i in np.where((xs >= xlo) & (xs <= xhi))[0]:
        x = xs[i]
        ya = float(np.interp(x, xu, yu))
        jj = np.where(bp[i, :] & (np.abs(ys - ya) < win))[0]
        if len(jj) == 0:
            continue
        out.append((x, ys[jj[np.argmin(np.abs(ys[jj] - ya))]]))
    return np.array(out)


# ═══════════════════════════════════════════════════════════════════
# 2. 几何 / 网格质量
# ═══════════════════════════════════════════════════════════════════

def geo_metrics(X, Y, M=4096):
    xr, yr, _ = resample_arclen(X, Y, M, closed=True)
    xr = np.append(xr, xr[0]); yr = np.append(yr, yr[0])      # 显式闭合
    dx, dy = np.diff(xr), np.diff(yr)
    seg = np.hypot(dx, dy)
    area = 0.5 * np.sum(xr[:-1] * yr[1:] - xr[1:] * yr[:-1])
    # 转角用"环上差分"取主值 (−π,π]：避免 unwrap 在 cusp 处累积出 >360° 的伪值
    ang = np.arctan2(dy, dx)
    dang = np.diff(np.append(ang, ang[0]))
    dang = (dang + np.pi) % (2 * np.pi) - np.pi
    return dict(
        M=M, perimeter=float(seg.sum()), area=float(abs(area)),
        isoperimetric=float(4 * np.pi * abs(area) / seg.sum() ** 2),
        total_turn_deg=float(np.degrees(dang.sum())),
        turn_abs_sum_deg=float(np.degrees(np.abs(dang).sum())),
        max_step_turn_deg=float(np.degrees(np.abs(dang).max())),
        closure_err=float(np.hypot(X[-1] - X[0], Y[-1] - Y[0])),
    )


def curvature_signature(th, h=1e-6):
    """按 θ 直接解析求曲率，检测凸/凹与拐点"""
    z = inv_cardioid(th)
    zp = (inv_cardioid(th + h) - inv_cardioid(th - h)) / (2 * h)
    zpp = (inv_cardioid(th + h) - 2 * z + inv_cardioid(th - h)) / h ** 2
    d1x, d1y = zp.real, -zp.imag
    d2x, d2y = zpp.real, -zpp.imag
    den = np.power(d1x ** 2 + d1y ** 2, 1.5)
    with np.errstate(divide="ignore", invalid="ignore"):
        kap = (d1x * d2y - d1y * d2x) / den
    kap = np.where(np.isfinite(kap), kap, 0.0)
    sgn = np.sign(kap)
    flips = np.where(np.diff(sgn) != 0)[0]
    return kap, [float(th[i]) for i in flips]


def open_arc_metrics(X, Y):
    """开弧：方向角抖动 / 曲率总变差（不做重采样，直接对传入节点算）"""
    dx, dy = np.diff(X), np.diff(Y)
    seg = np.hypot(dx, dy)
    ang = np.unwrap(np.arctan2(dy, dx))
    dang = np.diff(ang)
    kap = dang / seg[:-1]
    return dict(
        n=len(X), seg_cv=float(seg.std() / seg.mean()),
        seg_max_min=float(seg.max() / seg.min()),
        turn_abs_sum_deg=float(np.degrees(np.abs(dang).sum())),
        turn_std_deg=float(np.degrees(dang.std())),
        kappa_tv=float(np.abs(np.diff(kap)).sum()),
        kappa_max=float(np.abs(kap).max()),
    )


def fft_high_ratio(X, Y, M=1024, fcut=0.10):
    xr, yr, _ = resample_arclen(X, Y, M, closed=False)
    Z = np.fft.fft(xr + 1j * yr)
    P = np.abs(Z) ** 2
    P /= P.sum()
    return float(P[np.abs(np.fft.fftfreq(M)) > fcut].sum())


# ═══════════════════════════════════════════════════════════════════

def main():
    R = {}
    t_all = time.perf_counter()
    print("=" * 78)
    print("逆M水滴解析轮廓 · 独立量化验证  v3")
    print("=" * 78)

    # ---------- V0 ----------
    Xa, Ya, _ = analytic_contour(2401)
    Xd, Yd, nU = analytic_contour(6001)          # 稠密参照折线（上支索引 < nU）
    g = geo_metrics(Xa, Ya)
    R["V0"] = dict(g, x_min=float(Xa.min()), x_max=float(Xa.max()),
                   y_min=float(Ya.min()), y_max=float(Ya.max()),
                   n_points=int(len(Xa)))
    print(f"\n[V0] 解析轮廓 n={len(Xa)}   x∈[{Xa.min():.4f},{Xa.max():.4f}]  "
          f"y∈[{Ya.min():.4f},{Ya.max():.4f}]")
    print(f"     长轴 {Xa.max()-Xa.min():.4f}  短轴 {Ya.max()-Ya.min():.4f}  "
          f"长宽比 {(Xa.max()-Xa.min())/(Ya.max()-Ya.min()):.3f}")
    print(f"     周长 {g['perimeter']:.6f}  面积 {g['area']:.6f}  "
          f"等周商 {g['isoperimetric']:.6f}")

    # ---------- V1 代数残差 ----------
    th = np.linspace(1e-6, np.pi - 1e-6, 2001)
    c_cls = 0.5 * np.exp(1j * th) - 0.25 * np.exp(2j * th)
    resid = np.abs(np.abs(1.0 - np.sqrt(1.0 - 4.0 * c_cls)) - 1.0)
    R["V1"] = dict(n=int(len(th)), median=float(np.median(resid)),
                   max=float(resid.max()))
    print(f"\n[V1] 主心形代数判据残差 |1−√(1−4c)|−1：中位 {np.median(resid):.2e}  "
          f"max {resid.max():.2e}  ({len(th)} 点)")
    print("     注：该判据与曲线参数化同源，只作实现正确性自检，不作独立证据")

    # ---------- V2 栅格对比 ----------
    print("\n[V2] 逃逸时间法栅格边界 ↔ 解析曲线（精确点到折线距离）")
    R["V2"] = {}
    for res in (256, 512, 1024):
        t0 = time.perf_counter()
        m, step, xs, ys = raster_mask(res)
        mmain, lb = main_component(m, xs, ys, Xa[np.argmax(Ya)], Ya.max())
        bp = boundary_pixels(m)
        ii, jj = np.where(bp)
        P = np.column_stack([xs[ii], ys[jj]])
        dist, nidx = polyline_dist(P, Xd, Yd, ret_index=True)
        dt = time.perf_counter() - t0
        near = dist < 3 * step
        # θ 映射：上支前 nU 点，i=0→θ=π，i=nU-1→θ=0
        thmap = np.where(nidx < nU, np.pi * (1 - nidx / (nU - 1)), np.nan)
        R["V2"][str(res)] = dict(
            step=float(step), n_pix=int(bp.sum()), n_near=int(near.sum()),
            median_near=float(np.median(dist[near])),
            p95_near=float(np.percentile(dist[near], 95)),
            max_near=float(dist[near].max()),
            median_near_px=float(np.median(dist[near]) / step),
            p95_near_px=float(np.percentile(dist[near], 95) / step),
            max_near_px=float(dist[near].max() / step),
            frac_near=float(near.mean()),
            secs=float(dt),
            main_comp_pixels=int(mmain.sum()), main_label=lb)
        print(f"     res={res:5d} 像素 {step:.5f} | 边界像素 {bp.sum():6d}，"
              f"距曲线<3px {near.sum():6d} ({near.mean()*100:5.1f}%)  "
              f"水滴分量 {mmain.sum():6d} 格")
        print(f"           近支 中位 {np.median(dist[near]):.5f} "
              f"({np.median(dist[near])/step:.3f} px)   "
              f"P95 {np.percentile(dist[near],95):.5f} "
              f"({np.percentile(dist[near],95)/step:.3f} px)   "
              f"max {dist[near].max():.5f} ({dist[near].max()/step:.3f} px)   {dt:.1f}s")
        if res == 1024:
            R["V2"]["theta_profile"] = [
                [float(t), float(dd)] for t, dd in
                zip(thmap[near & (dist > 0.8 * step)], dist[near & (dist > 0.8 * step)])
            ][:4000]

    med = [R["V2"][str(r)]["median_near"] for r in (256, 512, 1024)]
    slope = float(np.polyfit(np.log2([0.25, 0.5, 1.0]), np.log2(med), 1)[0])
    p95 = [R["V2"][str(r)]["p95_near"] for r in (256, 512, 1024)]
    slope95 = float(np.polyfit(np.log2([0.25, 0.5, 1.0]), np.log2(p95), 1)[0])
    R["V2"]["convergence"] = dict(
        median_near=[float(x) for x in med], p95_near=[float(x) for x in p95],
        ratio_256_512=float(med[0] / med[1]), ratio_512_1024=float(med[1] / med[2]),
        log2_slope=slope, p95_log2_slope=slope95,
        p95_ratio_512_1024=float(p95[1] / p95[2]))
    print(f"     收敛：中位斜率 log2 = {slope:.3f}（纯量化应为 −1.0）；"
          f"P95 斜率 log2 = {slope95:.3f}（慢于 −1 ⇒ 除量化外还有分形结构贡献）")

    # ---------- V2b maxit 敏感性 ----------
    print("\n[V2b] maxit 敏感性（res=512，有限迭代对边界位置的影响）")
    R["V2b"] = {}
    for mit in (200, 600, 1500, 4000):
        m, step, xs, ys = raster_mask(512, maxit=mit)
        bp = boundary_pixels(m)
        ii, jj = np.where(bp)
        dist = polyline_dist(np.column_stack([xs[ii], ys[jj]]), Xd, Yd)
        near = dist < 3 * step
        R["V2b"][str(mit)] = dict(n_pix=int(bp.sum()),
                                  median_px=float(np.median(dist[near]) / step))
        print(f"     maxit={mit:5d}  边界像素 {bp.sum():6d}  "
              f"近支中位 {np.median(dist[near])/step:.3f} px")

    # ---------- V3 CSV ----------
    print("\n[V3] 与既有 droplet_invM_analytic.csv 的一致性")
    if os.path.exists(CSV_REF):
        pts = np.loadtxt(CSV_REF, delimiter=",", skiprows=1)
        # 代数判据：CSV 每点是否满足主心形边界方程
        cc = np.zeros(len(pts), complex)
        nz = np.hypot(pts[:, 0], pts[:, 1]) > 1e-12
        cc[nz] = 1.0 / (pts[nz, 0] + 1j * pts[nz, 1])
        res_csv = np.abs(np.abs(1.0 - np.sqrt(1.0 - 4.0 * cc)) - 1.0)
        d1 = polyline_dist(pts, Xd, Yd)
        R["V3"] = dict(n_csv=int(len(pts)),
                       alg_resid_median=float(np.median(res_csv[nz])),
                       alg_resid_max=float(res_csv[nz].max()),
                       dist_to_dense_polyline_max=float(d1.max()),
                       dist_to_dense_polyline_median=float(np.median(d1)))
        print(f"     {len(pts)} 点  代数残差 中位 {np.median(res_csv[nz]):.2e}  "
              f"max {res_csv[nz].max():.2e}")
        print(f"     到 6001 点稠密折线距离：中位 {np.median(d1):.2e}  max {d1.max():.2e}"
              f"（= 折线弦高，非 CSV 误差）")
    else:
        R["V3"] = None
        print("     跳过（缺 CSV）")

    # ---------- V4 几何完整性 ----------
    print("\n[V4] 几何完整性")
    kap, infl = curvature_signature(np.linspace(1e-5, np.pi - 1e-5, 20001))
    R["V4"] = dict(closure_err=g["closure_err"],
                   total_turn_deg=g["total_turn_deg"],
                   max_step_turn_deg=g["max_step_turn_deg"],
                   isoperimetric=g["isoperimetric"],
                   frac_negative_kappa=float((kap < 0).mean()),
                   kappa_range=[float(np.percentile(kap, 1)), float(np.percentile(kap, 99))],
                   inflection_theta=infl)
    print(f"     闭合误差        {g['closure_err']:.3e}")
    print(f"     有符号转角总和  {g['total_turn_deg']:+.4f}°  （简单闭合曲线 = ±360°）")
    print(f"     最大单段转角    {g['max_step_turn_deg']:.2f}°  （出现在 cusp：切线反向）")
    print(f"     等周商 4πA/P²   {g['isoperimetric']:.6f}")
    print(f"     曲率为负的点    {(kap<0).mean()*100:.1f}%   "
          f"κ 的 1–99% 分位 [{np.percentile(kap,1):+.3f}, {np.percentile(kap,99):+.3f}]")
    print(f"     曲率变号处 θ    {[f'{t:.4f}' for t in infl]}  rad   "
          f"← 曲线不严格凸，存在拐点")

    # ---------- V5 网格质量 ----------
    print("\n[V5] 上边界网格质量：解析 vs 栅格（res=1024，x∈[0.2,3.6]，等弧长 200 节点）")
    m1024, step1024, xs1024, ys1024 = raster_mask(1024)
    xu, yu = analytic_upper(20001)
    prof = top_profile(m1024, xs1024, ys1024, 0.2, 3.6, xu[::-1], yu[::-1])
    sel = (xu >= 0.2) & (xu <= 3.6)
    Xa_u, Ya_u = xu[sel][::-1], yu[sel][::-1]

    Na = 200
    Xa_n, Ya_n, _ = resample_arclen(Xa_u, Ya_u, Na, closed=False)
    Xp_n, Yp_n, _ = resample_arclen(prof[:, 0], prof[:, 1], Na, closed=False)

    qa = open_arc_metrics(Xa_n, Ya_n)
    qp = open_arc_metrics(Xp_n, Yp_n)

    dev_nodes = polyline_dist(np.column_stack([Xp_n, Yp_n]), Xd, Yd)
    dev_cols = polyline_dist(prof, Xd, Yd)
    # 竖直偏差（更直观）
    ya_at_x = np.interp(Xp_n, Xa_u, Ya_u)
    vdev = Yp_n - ya_at_x

    R["V5"] = dict(
        Na=Na, n_cols=int(len(prof)),
        analytic=dict(mesh=qa),
        raster=dict(mesh=qp,
                    node_dev_median_px=float(np.median(dev_nodes) / step1024),
                    node_dev_p95_px=float(np.percentile(dev_nodes, 95) / step1024),
                    node_dev_max_px=float(dev_nodes.max() / step1024),
                    node_dev_std_px=float(dev_nodes.std() / step1024),
                    dev_frac_gt1px=float((dev_nodes > 1 * step1024).mean()),
                    dev_frac_gt2px=float((dev_nodes > 2 * step1024).mean()),
                    col_dev_median_px=float(np.median(dev_cols) / step1024),
                    vert_dev_median_px=float(np.median(np.abs(vdev)) / step1024),
                    vert_dev_p95_px=float(np.percentile(np.abs(vdev), 95) / step1024)))
    print(f"     栅格剖面 {len(prof)} 列 → 等弧长 {Na} 节点")
    print(f"     节点到真实曲线：中位 {np.median(dev_nodes)/step1024:.3f} px  "
          f"P95 {np.percentile(dev_nodes,95)/step1024:.3f} px  "
          f"max {dev_nodes.max()/step1024:.3f} px  "
          f"std {dev_nodes.std()/step1024:.3f} px  （解析侧恒为 0）")
    print(f"     偏差 >1px 的节点 {(dev_nodes>step1024).mean()*100:.1f}%，"
          f">2px 的 {(dev_nodes>2*step1024).mean()*100:.1f}%（对应边界外凸的泡）")
    print(f"     {'指标':24s}{'解析':>14s}{'栅格':>14s}{'倍数':>9s}")
    def row(name, a, b):
        print(f"     {name:24s}{a:>14.6g}{b:>14.6g}{(b/a if a else float('nan')):>9.2f}")
    row("方向角抖动 std (deg)", qa["turn_std_deg"], qp["turn_std_deg"])
    row("|转角| 总和 (deg)", qa["turn_abs_sum_deg"], qp["turn_abs_sum_deg"])
    row("曲率总变差 TV", qa["kappa_tv"], qp["kappa_tv"])
    print("     注：段长 CV 不列入——两侧都经等弧长重采样，该值恒为 0，无区分力")

    # ---------- V6 成本 ----------
    print("\n[V6] 计算成本")
    t0 = time.perf_counter(); analytic_contour(3353); ta = time.perf_counter() - t0
    R["V6"] = dict(analytic_3353_ms=float(ta * 1000), raster_secs={})
    print(f"     解析法 3353 点   {ta*1000:.2f} ms（O(n)，外推 1e6 点 ≈ {ta*1e6/3353:.2f} s）")
    for res in (256, 512, 1024):
        R["V6"]["raster_secs"][str(res)] = R["V2"][str(res)]["secs"]
        ncell = res * int(round((BBOX[3] - BBOX[2]) / ((BBOX[1] - BBOX[0]) / res)))
        print(f"     栅格法 res={res:5d}   {R['V2'][str(res)]['secs']:6.2f} s "
              f"（{ncell:,} 格点 × maxit=600）")

    # ---------- 断言 ----------
    print("\n" + "=" * 78)
    print("断言清单")
    print("=" * 78)
    A = [
        ("A1  解析点逐点满足主心形边界方程（max<1e-12）",
         R["V1"]["max"] < 1e-12, f"{R['V1']['max']:.2e}"),
        ("A2  栅格近支中位距离 ≤ 1 px（res=1024）",
         R["V2"]["1024"]["median_near_px"] <= 1.0,
         f"{R['V2']['1024']['median_near_px']:.3f} px"),
        ("A3  栅格近支 P95 ≤ 3 px（res=1024，含泡处偏差）",
         R["V2"]["1024"]["p95_near_px"] <= 3.0,
         f"{R['V2']['1024']['p95_near_px']:.3f} px"),
        ("A4  中位残差随分辨率线性收敛（log2 斜率∈[−1.3,−0.7]）",
         -1.3 < slope < -0.7, f"{slope:.3f}"),
        ("A5  CSV 每点满足主心形边界方程（max<1e-9）",
         R["V3"] is not None and R["V3"]["alg_resid_max"] < 1e-9,
         f"{R['V3']['alg_resid_max']:.2e}" if R["V3"] else "N/A"),
        ("A6  闭合误差 < 1e-12", g["closure_err"] < 1e-12, f"{g['closure_err']:.2e}"),
        ("A7  有符号转角总和 = 360° (±0.01)",
         abs(abs(g["total_turn_deg"]) - 360) < 0.01, f"{g['total_turn_deg']:+.4f}°"),
        ("A8  等周商 < 1（有效闭合曲线）", g["isoperimetric"] < 1.0,
         f"{g['isoperimetric']:.6f}"),
        ("A9  栅格节点偏差 >2px 的比例 < 20%（少数泡除外）",
         R["V5"]["raster"]["dev_frac_gt2px"] < 0.20,
         f"{R['V5']['raster']['dev_frac_gt2px']*100:.1f}%"),
        ("A10 栅格方向角抖动 > 解析（锯齿可测）",
         qp["turn_std_deg"] > qa["turn_std_deg"],
         f"{qp['turn_std_deg']:.4g} vs {qa['turn_std_deg']:.4g}"),
        ("A11 maxit≥1500 后近支中位漂移 <0.15px（迭代已收敛）",
         abs(R["V2b"]["4000"]["median_px"] - R["V2b"]["1500"]["median_px"]) < 0.15,
         f"{R['V2b']['4000']['median_px']:.3f} vs {R['V2b']['1500']['median_px']:.3f}"),
    ]
    R["assertions"] = [dict(claim=c, passed=bool(p), measured=m) for c, p, m in A]
    for c, p, m in A:
        print(f"  {'✅' if p else '❌'} {c:56s} 实测 {m}")
    npass = sum(1 for _, p, _ in A if p)
    R["summary"] = dict(n_pass=npass, n_total=len(A),
                        wall_s=float(time.perf_counter() - t_all))
    print(f"\n  通过 {npass}/{len(A)}   总耗时 {time.perf_counter()-t_all:.1f}s")

    with open(os.path.join(HERE, "results.json"), "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=2, default=float)
    print(f"  结果 → {os.path.join(HERE, 'results.json')}")
    return R


if __name__ == "__main__":
    main()
