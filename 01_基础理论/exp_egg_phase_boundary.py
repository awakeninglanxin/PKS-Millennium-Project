# -*- coding: utf-8 -*-
"""
exp_egg_phase_boundary.py
=========================================================================
问题：AAA_PKS代码族_3D参数台.html 里那条「2D 蛋形母线」能否当作
      Aizawa 吸引子 (z, r) 相图的边界？

两边源码坐标（都从老师的项目里逐字抄来）：
  [蛋] 01_基础理论/AAA_PKS代码族_3D参数台.html
       f2Egg       L2704  —— 极坐标闭合蛋曲线 r(phi)
       f2EggProf   L3090  —— 母线 R(u) = sqrt[1/(b-u*sinA)^2 - (u*cosA)^2]
       f0HexProf2D L13552 —— 剖面浮窗里那条红色实线 = 子午线 (u, t)
  [相图] 04_学术论文/23_黎曼假设证明/_web/90_js.html L1512
       Aizawa 原方程 + RK4 (DT=0.02)，与 26_sec10.html 的公式一致

本脚本做三件事，全部给数，不做定性臆断：
  1. 复现 RK4，取 (z,r) 散点（含 b=0.695/d=4.0 与 b=0.710/d=5.7 两组，对应两张截图）
  2. 造 3 个候选边界，逐个算 Chamfer 残差：
       (a) 蛋形极坐标曲线 f2Egg + 仿射(旋转/平移/双轴缩放)
       (b) 椭圆（蛋形的对称特例，作对照）
       (c) Aizawa 自己那条 z-nullcline：r^2 = (c+a*z-z^3/3)/(1+e*z)
  3. 输出 JSON 供网页叠图使用

⚠ 诚实前提：相图的「边界」不是代数曲线，是动力系统的不变集。
   混沌态（lambda_1>0）根本没有闭合边界；只有准周期/周期窗口才有可拟合的环。
   所以这里拟合的是【外包络】，不是解析边界。
"""

import json
import math
import os
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'egg_phase_fit.json')

# ---------------------------------------------------------------- Aizawa
C_A, A_A, E_A, F_A = 0.6, 0.95, 0.25, 0.1
H = 0.02


def az_deriv(s, b, d):
    x, y, z = s
    r2 = x * x + y * y
    return np.array([
        (z - b) * x - d * y,
        d * x + (z - b) * y,
        C_A + A_A * z - z ** 3 / 3.0 - r2 * (1.0 + E_A * z) + F_A * z * x ** 3
    ])


def rk4(s, b, d):
    k1 = az_deriv(s, b, d)
    k2 = az_deriv(s + H / 2 * k1, b, d)
    k3 = az_deriv(s + H / 2 * k2, b, d)
    k4 = az_deriv(s + H * k3, b, d)
    return s + H / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)


def build(b, d, n_trans=2600, n_tot=24000):
    """与页面 azBuild() 逐字一致：2600 步丢瞬态，之后每 3 步取一点。"""
    s = np.array([0.1, 0.0, 0.0])
    for _ in range(n_trans):
        s = rk4(s, b, d)
        if not np.all(np.isfinite(s)) or np.max(np.abs(s)) > 12:
            s = np.array([0.1, 0.0, 0.0])
    Z, R = [], []
    for i in range(n_tot):
        s = rk4(s, b, d)
        if not np.all(np.isfinite(s)) or np.max(np.abs(s)) > 12:
            s = np.array([0.1, 0.0, 0.0])
            continue
        if i % 3:
            continue
        r = math.hypot(s[0], s[1])
        if r > 6:
            continue
        Z.append(s[2])
        R.append(r)
    return np.array(Z), np.array(R)


# ------------------------------------------------------- 蛋形曲线（源码照抄）
def f2egg(z0, ta, amp, n=720):
    """参数台 L2704 f2Egg + L2723 的闭合补点规则。返回 (n+1,2) 的 [x,y]。"""
    al = math.atan(ta)
    sa, ca = math.sin(al), math.cos(al)
    ph = np.linspace(0.0, 2 * np.pi, n + 1)
    sp, cp = np.sin(ph), np.cos(ph)
    di = np.sqrt(sp * sp + cp * cp * ca * ca)
    ins = z0 * z0 - 4.0 * cp * sa / di
    den = 2.0 * cp * sa
    tip = amp / z0
    rr = np.full_like(ph, tip)
    ok = (np.abs(den) >= 1e-6) & (ins >= 0)
    rr[ok] = amp * (z0 - np.sqrt(ins[ok])) / den[ok]
    return np.stack([rr * sp, rr * cp], axis=1)


def egg_profile(b_e, alpha_deg, n=800, umax=1.9):
    """参数台 L3090 f2EggProf 的母线 R(u)，返回 (u, R) 的自然收尖区间。"""
    a = math.radians(alpha_deg)
    sa, ca = math.sin(a), math.cos(a)
    u = np.linspace(-umax, umax, n)
    d = b_e - u * sa
    with np.errstate(divide='ignore', invalid='ignore'):
        v = 1.0 / (d * d) - (u * ca) ** 2
    R = np.sqrt(np.maximum(v, 0.0))
    ok = (v > 0) & (np.abs(d) > 0.12 * b_e) & (R <= 2.2 / b_e)
    # 取含 u=0 的最长连续正段
    idx = np.where(ok)[0]
    if not len(idx):
        return np.array([]), np.array([])
    i0 = np.argmin(np.abs(u[idx]))
    lo = i0
    while lo > 0 and idx[lo] - idx[lo - 1] == 1:
        lo -= 1
    hi = i0
    while hi < len(idx) - 1 and idx[hi + 1] - idx[hi] == 1:
        hi += 1
    sel = idx[lo:hi + 1]
    return u[sel], R[sel]


# ------------------------------------------------------------ 外包络提取
def radial_envelope(Z, R, nb=120, q=0.90):
    """以点云包围盒中心为极点，按极角分箱取分位数，得到星形外包络。"""
    zc = 0.5 * (Z.min() + Z.max())
    rc = 0.5 * (R.min() + R.max())
    th = np.arctan2(R - rc, Z - zc)
    rho = np.hypot(Z - zc, R - rc)
    edges = np.linspace(-np.pi, np.pi, nb + 1)
    ctr, val = [], []
    for i in range(nb):
        m = (th >= edges[i]) & (th < edges[i + 1])
        if m.sum() >= 3:
            ctr.append(0.5 * (edges[i] + edges[i + 1]))
            val.append(np.quantile(rho[m], q))
    return np.array(ctr), np.array(val), (zc, rc)


def affine(pts, p):
    """p = [zc, rc, A, B, theta]  (先旋转，再双轴缩放，再平移)"""
    zc, rc, A, B, th = p
    ct, st = math.cos(th), math.sin(th)
    x, y = pts[:, 0], pts[:, 1]
    xr, yr = ct * x - st * y, st * x + ct * y
    return np.stack([zc + A * xr, rc + B * yr], axis=1)


def chamfer(data_xy, curve_xy):
    """外包络点 -> 拟合曲线的平均最近距离（单向，像素/数据单位）。"""
    t = cKDTree(curve_xy)
    d, _ = t.query(data_xy)
    return float(np.sqrt(np.mean(d ** 2))), float(np.max(d))


def fit_egg(Z, R, nb=120):
    """用 f2Egg 的解析形状 + 仿射，最小二乘贴合外包络。"""
    th, rho, (zc0, rc0) = radial_envelope(Z, R, nb)
    env_xy = np.stack([zc0 + rho * np.cos(th), rc0 + rho * np.sin(th)], axis=1)
    span_z = Z.max() - Z.min()
    span_r = R.max() - R.min()

    # 参数：z0(蛋), ta(k), A, B, zc, rc, theta
    p0 = np.array([1.5, 0.5, span_z / 1.2, span_r / 1.2, zc0, rc0, 0.0])
    lo = np.array([1.03, 0.01, 0.05, 0.05, zc0 - 1.0, rc0 - 1.0, -1.2])
    hi = np.array([2.60, 1.60, 6.0, 6.0, zc0 + 1.0, rc0 + 1.0, 1.2])

    def resid(p):
        z0, ta, A, B, zc, rc, rot = p
        egg = f2egg(z0, ta, 1.0, 720)
        cur = affine(egg, [zc, rc, A, B, rot])
        tree = cKDTree(cur)
        d, _ = tree.query(env_xy)
        return d

    sol = least_squares(resid, p0, bounds=(lo, hi), max_nfev=140,
                        xtol=1e-10, ftol=1e-10)
    z0, ta, A, B, zc, rc, rot = sol.x
    egg = f2egg(z0, ta, 1.0, 1440)
    cur = affine(egg, [zc, rc, A, B, rot])
    rms, mx = chamfer(env_xy, cur)
    # 归一化残差：除以点云的半长轴，方便跨参数比较
    scale = 0.5 * math.hypot(span_z, span_r)
    return {
        'z0': float(z0), 'ta': float(ta), 'alpha_deg': float(math.degrees(math.atan(ta))),
        'A': float(A), 'B': float(B), 'zc': float(zc), 'rc': float(rc),
        'rot_deg': float(math.degrees(rot)),
        'rms': rms, 'max': mx, 'rms_rel': rms / scale,
        'curve': cur[::4].round(5).tolist(),
        'env': env_xy.round(5).tolist(),
    }


def fit_ellipse(Z, R, nb=120):
    """对照组：椭圆（4 参数），看蛋形多出来的自由度值不值。"""
    th, rho, (zc0, rc0) = radial_envelope(Z, R, nb)
    env_xy = np.stack([zc0 + rho * np.cos(th), rc0 + rho * np.sin(th)], axis=1)
    p0 = np.array([0.5 * (Z.max() - Z.min()), 0.5 * (R.max() - R.min()), zc0, rc0, 0.0])
    lo = np.array([0.05, 0.05, zc0 - 1, rc0 - 1, -1.2])
    hi = np.array([5.0, 5.0, zc0 + 1, rc0 + 1, 1.2])

    def resid(p):
        A, B, zc, rc, rot = p
        ph = np.linspace(0, 2 * np.pi, 1441)
        cur = affine(np.stack([np.cos(ph), np.sin(ph)], axis=1), [zc, rc, A, B, rot])
        d, _ = cKDTree(cur).query(env_xy)
        return d

    sol = least_squares(resid, p0, bounds=(lo, hi), max_nfev=140)
    A, B, zc, rc, rot = sol.x
    ph = np.linspace(0, 2 * np.pi, 1441)
    cur = affine(np.stack([np.cos(ph), np.sin(ph)], axis=1), [zc, rc, A, B, rot])
    rms, mx = chamfer(env_xy, cur)
    scale = 0.5 * math.hypot(Z.max() - Z.min(), R.max() - R.min())
    return {'A': float(A), 'B': float(B), 'rot_deg': float(math.degrees(rot)),
            'rms': rms, 'max': mx, 'rms_rel': rms / scale}


def nullcline_curve(zlo, zhi, n=400):
    """Aizawa 自己的 z-nullcline（忽略破坏 SO(2) 的 0.1*z*x^3 项）：
       zdot=0 => r^2 = (c + a*z - z^3/3) / (1 + e*z)"""
    z = np.linspace(zlo, zhi, n)
    num = C_A + A_A * z - z ** 3 / 3.0
    den = 1.0 + E_A * z
    v = np.where(den > 0, num / np.maximum(den, 1e-9), -1)
    ok = v > 0
    return z[ok], np.sqrt(v[ok])


# ------------------------------------------------- 解析桥：为什么"像"
def check_quadratic(z0=1.5, ta=0.5, amp=1.0):
    """f2Egg 的 rr 其实是下面这个二次方程的较小根：
         cos(phi)*sin(alpha)*q^2 - z0*q + 1/di = 0,   q = rr/amp
       把源码那行 rr=amp*(z0-sqrt(ins))/den 反解即得。
       这里数值自检，确认"公式是怎么生成的"没推错。"""
    al = math.atan(ta)
    sa, ca = math.sin(al), math.cos(al)
    ph = np.linspace(0.02, 2 * np.pi - 0.02, 997)
    sp, cp = np.sin(ph), np.cos(ph)
    di = np.sqrt(sp * sp + cp * cp * ca * ca)
    ins = z0 * z0 - 4.0 * cp * sa / di
    den = 2.0 * cp * sa
    ok = (ins >= 0) & (np.abs(den) > 1e-4)
    q = (z0 - np.sqrt(ins[ok])) / den[ok]
    lhs = cp[ok] * sa * q * q - z0 * q + 1.0 / di[ok]
    return float(np.max(np.abs(lhs))), int(ok.sum())


def R2_egg(u, b_e, alpha_deg):
    """f2EggProf 母线平方（参数台 L3093）。"""
    a = math.radians(alpha_deg)
    s, c = math.sin(a), math.cos(a)
    d = b_e - u * s
    with np.errstate(divide='ignore', invalid='ignore'):
        v = 1.0 / (d * d) - (u * c) ** 2
    return np.where((d > 0.05) & np.isfinite(v), v, np.nan)


def fit_nullcline_by_egg():
    """【证伪检验】把 Aizawa 的 z-nullcline r^2=F(z) 用 lambda*R_egg^2(mu*(z-zc)) 贴合。
       若两者真同族，解出的 alpha 应稳定落在相图外包络拟合得到的 ~31deg 附近。
       ⚠ 实测：alpha 撞到下限 5deg、b_e 撞到上限 2.60 —— 参数跑到边界硬凑，
         说明「同族」假设被拒绝。这个负面结果必须保留，不许挑好看的数报。"""
    z, r = nullcline_curve(-0.55, 1.93, 800)
    F = r ** 2

    def model(p):
        b_e, adeg, lam, mu, zc = p
        return lam * R2_egg(mu * (z - zc), b_e, adeg)

    def resid(p):
        m = model(p)
        m = np.nan_to_num(m, nan=-1.0)
        return np.sqrt(np.maximum(m, 0)) - r

    p0 = np.array([1.666, 33.7, 2.0, 1.0, 0.7])
    lo = np.array([1.05, 5.0, 0.01, 0.2, -0.5])
    hi = np.array([2.60, 60.0, 20.0, 3.0, 1.5])
    sol = least_squares(resid, p0, bounds=(lo, hi), max_nfev=400)
    b_e, adeg, lam, mu, zc = sol.x
    rr = np.sqrt(np.mean(resid(sol.x) ** 2))
    hit = bool(adeg <= lo[1] + 0.01 or adeg >= hi[1] - 0.01 or
               b_e <= lo[0] + 0.01 or b_e >= hi[0] - 0.01)
    return {
        'b_e': float(b_e), 'alpha_deg': float(adeg), 'lambda': float(lam),
        'mu': float(mu), 'zc': float(zc), 'rms_r': float(rr),
        'hit_bound': hit,
        'r_peak_data': float(r.max()),
        'z_at_peak': float(z[np.argmax(r)]),
    }


def egg_in_box(z0, ta, box, n=720, rot=0.0):
    """把 f2Egg 归一化到 [-1,1]^2 后放进给定包围盒。
       统一口径：大小由数据外包络决定，滑条只改【形状】，残差才只反映形状。"""
    e = f2egg(z0, ta, 1.0, n)
    x, y = e[:, 0], e[:, 1]
    xc, yc = 0.5 * (x.min() + x.max()), 0.5 * (y.min() + y.max())
    sx, sy = 0.5 * (x.max() - x.min()), 0.5 * (y.max() - y.min())
    xn, yn = (x - xc) / sx, (y - yc) / sy
    ct, st = math.cos(rot), math.sin(rot)
    xr, yr = ct * xn - st * yn, st * xn + ct * yn
    zc, rc, hz, hr = box
    return np.stack([zc + hz * xr, rc + hr * yr], axis=1)


def alpha_scan(env_xy, z0, lo=5.0, hi=60.0, n=56):
    """扫描锥倾角，给出 U 形残差曲线 —— 这就是"蛋形度到底该取多少"的可证伪检验。"""
    zc = 0.5 * (env_xy[:, 0].min() + env_xy[:, 0].max())
    rc = 0.5 * (env_xy[:, 1].min() + env_xy[:, 1].max())
    hz = 0.5 * (env_xy[:, 0].max() - env_xy[:, 0].min())
    hr = 0.5 * (env_xy[:, 1].max() - env_xy[:, 1].min())
    box = (zc, rc, hz, hr)
    out = []
    for adeg in np.linspace(lo, hi, n):
        ta = math.tan(math.radians(adeg))
        cur = egg_in_box(z0, ta, box)
        rms, _ = chamfer(env_xy, cur)
        # f2Egg 的定义域：phi=0 处 ins = z0^2 - 4k 必须 >= 0（参数台 f2KB 的同一条闸）
        out.append([float(adeg), float(rms), int(4.0 * ta < z0 * z0)])
    return out, [float(v) for v in box]


def shape_distance():
    """不带任何自由尺度的纯形状比对：两条曲线各自归一化到 [0,1]x[0,1]。
       只优化蛋形的 (b_e, alpha)，给最小形状 RMS。数字小 = 撞脸，
       数字大 = 只是都能画出上凸弧而已。"""
    z, r = nullcline_curve(-0.55, 1.93, 800)
    s = (z - z.min()) / (z.max() - z.min())
    f = r / r.max()
    u = np.linspace(-1.9, 1.9, 4000)

    def err(p):
        b_e, adeg = p
        R2 = R2_egg(u, b_e, adeg)
        ok = np.isfinite(R2) & (R2 > 0)
        if ok.sum() < 20:
            return np.ones_like(s) * 10
        uu, RR = u[ok], np.sqrt(R2[ok])
        su = (uu - uu.min()) / (uu.max() - uu.min())
        sr = RR / RR.max()
        return np.interp(s, su, sr) - f

    sol = least_squares(err, [1.666, 33.7], bounds=([1.05, 5.0], [2.60, 60.0]),
                        max_nfev=300)
    return {'b_e': float(sol.x[0]), 'alpha_deg': float(sol.x[1]),
            'rms_shape': float(np.sqrt(np.mean(err(sol.x) ** 2)))}


def main():
    cases = [
        ('shot1', 0.695, 4.0),   # 截图 1：sigma_r=1.388，分支 A 0.13 / B 1.52
        ('shot3', 0.710, 5.7),   # 截图 3：sigma_r=1.191，分支 A 0.27 / B 1.46
        ('default', 0.700, 3.5), # 页面默认（混沌，lambda_1>0）
    ]
    sd = shape_distance()
    res = {'_quadratic_check': check_quadratic(),
           '_nullcline_bridge': fit_nullcline_by_egg(),
           '_shape_distance': sd}
    qmax, qn = res['_quadratic_check']
    nb = res['_nullcline_bridge']
    print(f'[自检] f2Egg 二次方程残差 max|LHS| = {qmax:.3e}  (有效点 {qn}/997)')
    print(f'[证伪] nullcline 用蛋形母线拟合：alpha={nb["alpha_deg"]:.2f}deg  '
          f'b_e={nb["b_e"]:.3f}  参数撞界={nb["hit_bound"]}  '
          f'rms(r)={nb["rms_r"]:.5f}  ⇒ 同族假设被拒绝')
    print(f'[纯形状] 归一化后最小形状差 RMS={sd["rms_shape"]:.5f} '
          f'@ alpha={sd["alpha_deg"]:.2f}deg, b_e={sd["b_e"]:.3f}')
    print()
    for name, b, d in cases:
        Z, R = build(b, d)
        egg = fit_egg(Z, R)
        ell = fit_ellipse(Z, R)
        zn, rn = nullcline_curve(Z.min() - 0.2, Z.max() + 0.2)
        # z=b 切片上的两个分支（与页面 azBuild 的 25%/93% 分位一致）
        w = 0.028
        sl = R[np.abs(Z - b) < w]
        brA = float(np.quantile(sl, 0.25)) if len(sl) else None
        brB = float(np.quantile(sl, 0.93)) if len(sl) else None
        res[name] = {
            'b': b, 'd': d,
            'npts': int(len(Z)),
            'z_range': [float(Z.min()), float(Z.max())],
            'r_range': [float(R.min()), float(R.max())],
            'slice': {'brA': brA, 'brB': brB, 'sigma': (brB - brA) if brA else None},
            'egg_fit': egg,
            'ellipse_fit': ell,
            'nullcline': [zn.round(5).tolist(), rn.round(5).tolist()],
            'scatter': np.stack([Z, R], axis=1)[::7].round(5).tolist(),
        }
        _th, _rho, (_ezc, _erc) = radial_envelope(Z, R, 120)
        _env = np.stack([_ezc + _rho * np.cos(_th),
                         _erc + _rho * np.sin(_th)], axis=1)
        scan, box = alpha_scan(_env, egg['z0'])
        res[name]['alpha_scan'] = scan
        res[name]['env_box'] = box
        res[name]['scan_best'] = min(scan, key=lambda q: q[1])
        kc = egg['z0'] ** 2 / 4.0
        res[name]['k_crit'] = float(kc)
        res[name]['alpha_crit_deg'] = float(math.degrees(math.atan(kc)))
        print(f'   α扫描（包围盒对齐口径）最优 = {res[name]["scan_best"][0]:.2f}deg '
              f'rms={res[name]["scan_best"][1]:.5f}；'
              f'定义域临界 b²=4k → α_crit={res[name]["alpha_crit_deg"]:.2f}deg；'
              f'标准蛋 33.7deg 处 rms='
              f'{min(scan, key=lambda q: abs(q[0]-33.7))[1]:.5f}')
        print(f'[{name}] b={b} d={d}  n={len(Z)}  z=[{Z.min():.3f},{Z.max():.3f}] '
              f'r=[{R.min():.3f},{R.max():.3f}]')
        print(f'   分支 A={brA:.4f}  B={brB:.4f}  sigma={brB-brA:.4f}')
        print(f'   蛋形拟合  z0={egg["z0"]:.4f} k={egg["ta"]:.4f} '
              f'alpha={egg["alpha_deg"]:.2f}deg  rot={egg["rot_deg"]:.2f}deg  '
              f'rms={egg["rms"]:.5f} ({egg["rms_rel"]*100:.2f}%)  max={egg["max"]:.5f}')
        print(f'   椭圆对照  rms={ell["rms"]:.5f} ({ell["rms_rel"]*100:.2f}%)  '
              f'max={ell["max"]:.5f}')
        print(f'   nullcline r(z) 有效段 z=[{zn.min():.3f},{zn.max():.3f}] '
              f'r_max={rn.max():.3f}')
        print()
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, separators=(',', ':'))
    print('->', OUT, os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    main()
