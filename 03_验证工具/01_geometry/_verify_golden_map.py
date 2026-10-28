# -*- coding: utf-8 -*-
"""
_verify_golden_map.py — 临时验证脚本
验证假设: Rhino参数 (k, b) 与 超双曲锥参数 (z0, alpha) 的映射关系
    假设: b = z0,  k = tan(alpha)
用八度蛋(z1=1,z2=2, 已知 k=2/3, b=5/3) 校验映射是否成立,
再外推到黄金极限蛋 k_E=1.937087。
"""
import sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from egg_curve import EggParams, EggCurve

PHI = (1.0 + np.sqrt(5.0)) / 2.0
KE_GOLDEN = (PHI**2 + np.sqrt(PHI**4 + 4*PHI)) / (2*PHI)  # phi*k^2 - phi^2*k - 1 = 0 正根


def rhino_xy(t, b, k, a=1.0, m=None):
    """Rhino Schauberger 参数方程 (与 egg_variations.x_func/y_func 一致形式)"""
    if m is None:
        m = k
    x = a * (2.0*np.sin(t) / (b + np.sqrt(b**2 - 4.0*k*np.cos(t))))
    term1 = -((np.sqrt(1+k**2) * (-np.sqrt(b**2-4*k) +
               np.sqrt(b**2-4*k*np.cos(np.pi)))) / (2*k))
    term2 = ((1.0/(2.0*np.sqrt(1+k**2))) *
             (((k**2-1)/k)*b + ((k**2+1)/k)*np.sqrt(b**2-4*k*np.cos(t)))) - \
            ((b*(-1+k**2) + np.sqrt(b**2-4*k)*(1+k**2)) / (2*k*np.sqrt(1+k**2)))
    y = a * (m*term1 + term2)
    return x, y


def report(tag, z1, z2, k_rhino=None, b_rhino=None):
    ep = EggParams(z1, z2)
    print(f"\n{'='*72}")
    print(f"{tag}")
    print(f"{'='*72}")
    print(f"  z1={z1}, z2={z2}")
    print(f"  k_E      = {ep.k_E:.6f}")
    print(f"  z0       = {ep.z0:.6f}")
    print(f"  alpha    = {np.degrees(ep.alpha):.6f} deg")
    print(f"  tan(alpha)= {np.tan(ep.alpha):.6f}")
    print(f"  R={ep.R:.6f}  r={ep.r:.6f}  R/r={ep.R/ep.r:.6f}")
    print(f"  l_H={ep.l_H:.6f}  l_N={ep.l_N:.6f}  k_S={ep.k_S:.6f}")

    if k_rhino is None:
        k_rhino = np.tan(ep.alpha)
    if b_rhino is None:
        b_rhino = ep.z0
    print(f"  --> 推测 Rhino: k=tan(alpha)={k_rhino:.6f}, b=z0={b_rhino:.6f}")
    print(f"  --> b^2-4k = {b_rhino**2 - 4*k_rhino:.6f}  (必须 >0, 否则根号内为负)")

    # 数值比较: 锥切 t-参数化 vs Rhino
    try:
        egg = EggCurve(ep)
        xc, yc = egg.get_curve_points_t(400)
    except Exception as e:
        print(f"  [锥切 t-参数化失败] {e}")
        return ep, k_rhino, b_rhino

    t = np.linspace(0, 2*np.pi, 2000)
    xr, yr = rhino_xy(t, b_rhino, k_rhino)

    # Rhino 坐标交换 + 翻转, 使蛋尖朝上 (与 algo_rhino_formula 一致)
    X_r, Y_r = yr, -xr

    def bbox(X, Y):
        return (np.min(X), np.max(X), np.min(Y), np.max(Y))

    print(f"  锥切  bbox x[{bbox(xc,yc)[0]:.4f},{bbox(xc,yc)[1]:.4f}] "
          f"y[{bbox(xc,yc)[2]:.4f},{bbox(xc,yc)[3]:.4f}]")
    print(f"  Rhino bbox x[{bbox(X_r,Y_r)[0]:.4f},{bbox(X_r,Y_r)[1]:.4f}] "
          f"y[{bbox(X_r,Y_r)[2]:.4f},{bbox(X_r,Y_r)[3]:.4f}]")

    # 归一化后逐点最近距离
    def norm(X, Y):
        X = np.asarray(X); Y = np.asarray(Y)
        sx = (X - X.min())/(X.max()-X.min())
        sy = (Y - Y.min())/(Y.max()-Y.min())
        return sx, sy
    sx1, sy1 = norm(xc, yc)
    sx2, sy2 = norm(X_r, Y_r)
    errs = []
    for a1, b1 in zip(sx1[::4], sy1[::4]):
        d = np.sqrt((sx2-a1)**2 + (sy2-b1)**2)
        errs.append(np.min(d))
    errs = np.array(errs)
    print(f"  归一化形状偏差: 平均={np.mean(errs):.5f}  最大={np.max(errs):.5f}")
    return ep, k_rhino, b_rhino


if __name__ == '__main__':
    print(f"PHI = {PHI:.9f}")
    print(f"KE_GOLDEN (phi*k^2 - phi^2*k - 1 = 0 的正根) = {KE_GOLDEN:.9f}")

    # --- 校验1: 八度蛋, 已知正确答案是 k=2/3, b=5/3 ---
    report("校验1: 八度蛋 Octave (z1=1, z2=2)  [已知 Rhino: k=2/3, b=5/3]",
           1.0, 2.0, k_rhino=2/3, b_rhino=5/3)

    # --- 校验2: 八度蛋, 用推测映射 b=z0, k=tan(alpha) ---
    report("校验2: 八度蛋 — 用推测映射 k=tan(alpha), b=z0 (看是否与 2/3,5/3 一致)",
           1.0, 2.0)

    # --- 主目标: 黄金极限蛋 ---
    report("主目标: 黄金极限蛋 Golden Limit (z1=1, z2=k_E*=1.937087)",
           1.0, KE_GOLDEN)
