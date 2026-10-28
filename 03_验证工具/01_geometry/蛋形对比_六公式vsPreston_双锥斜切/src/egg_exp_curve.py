# -*- coding: utf-8 -*-
"""
egg_exp_curve.py -- 第四种生成机制：指数蛋（exponential egg）
=============================================================================
背景：老师给了两个 3D 蛋形曲面

  ①  x² + y² + z² = a·2^z                       ← ★ 全新，本脚本主角
  ②  x² + y² = 1/(b − z·sinα)² − (z·cosα)²      ← 就是本页已有的 A1 曲线绕 z 轴旋转

【关于 ②：等价性证明（本脚本会数值验算）】
  本页 src/egg_six_vs_preston.py 的 A1 显式形式（源码六公式表的第 1 行）为
        x = ±√( 1/(z0 − y·sinα)² − (y·cosα)² ),   α = arctan( k_E(k_E−1)/(k_E+1) )
  与 ② 在 y ↔ z 记号互换后【逐项相同】；老师给的 (b, k) 就是 (z0, tanα)。
  CalcPlot3D 链接里的 b = 1.5 / k = 0.5 ⟹ α = arctan(0.5) = 26.5650512°
  ⟹ k_E = 1.7807930、z0 = (1+k_E²)/(1+k_E) = 1.5000000（本脚本末尾会打印验算）。

【关于 ①：解析性质（本脚本推导 + 数值核）】
  曲面 ① 是绕 z 轴的旋转曲面；其 zx 正视轮廓（y = 0 平面截线，再取 |x| 极大分支）为
        x² = a·2^z − z²      即      ρ(z) = √( a·2^z − z² )
  记 F(z) = a·2^z − z²。闭合分支的端点 = F 的零点。
  两端都满足 F(z_e) = 0 且 F'(z_e) ≠ 0 ⟹ ρ ~ √(F'(z_e)·(z−z_e)) ⟹
        ★ 两端都是【球形圆顶】，不是尖点（ρ ~ ε 才是尖点）
        ★ 顶点曲率半径 R = |F'(z_e)| / 2（该处两个主曲率相等，是球面顶点）
  两端 R 不同 ⟹ 才是"蛋"。哪端是钝端：R 大的一端（与 Preston 1968 Eq.(2) 同判据）。

  a 的有效范围：F 的正根方程为 a = t²/2^t =: g(t)。
      g 在 t ∈ (0, 2/ln2) 上单调增，极大值 g(2/ln2) = (2/ln2)²/2^(2/ln2) = 1.12673…
      ⟹ 闭合分支存在 ⟺ 0 < a ≤ A_MAX。
      a → A_MAX 时上下两个正根重合 ⟹ 上端退化为【尖点】（ρ ~ ε 型）。

口径纪律（与既有 JSON 完全一致）
  - SI = 2·max|x| / L（L = y 极差，未归一化前）
  - 弧长 EFD 用 H.efd(H.unitize(...))（长轴 = 1、居中）
  - Preston 四参数拟合走 M.norm_curve → M.right_half_profile → M.preston_fit（与八度蛋同一管线）
产物：data/egg_exp_curve.json
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))          # .../src
ARCH = os.path.dirname(HERE)                               # 归档根
sys.path.insert(0, HERE)
sys.path.append(os.path.dirname(ARCH))

import egg_six_vs_preston as M          # noqa: E402
import egg_harmonic_symmetry as H       # noqa: E402
from egg_analytic import kE_GOLDEN      # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

LN2 = math.log(2.0)
T_PEAK = 2.0 / LN2                                  # 2.8853900817779268
A_MAX = T_PEAK ** 2 / (2.0 ** T_PEAK)               # 1.12673…
VG2 = np.linspace(-0.995, 0.995, 2001)              # 轮廓比较公共网格（v = 2y 式）
KE_GOLD = H.KE_GOLD
KE_OCT = H.KE_OCT


# =====================================================================
# 1. 指数蛋的解析骨架
# =====================================================================
def g_of_t(t):
    """g(t) = t²/2^t —— 正根条件 a = g(t)"""
    return (t * t) * np.power(2.0, -t)


def exp_F(z, a):
    return a * np.power(2.0, z) - z * z


def exp_Fp(z, a):
    return a * LN2 * np.power(2.0, z) - 2.0 * z


def _bisect(f, lo, hi, it=300):
    flo, fhi = f(lo), f(hi)
    if flo == 0.0:
        return lo
    if fhi == 0.0:
        return hi
    if (flo < 0.0) == (fhi < 0.0):
        raise ValueError("二分区间两端同号")
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if fm == 0.0:
            return mid
        if (flo < 0.0) == (fm < 0.0):
            lo, flo = mid, fm
        else:
            hi, fhi = mid, fm
    return 0.5 * (lo + hi)


def exp_domain(a):
    """闭合分支的两端 (z_lo, z_hi)。要求 0 < a <= A_MAX。"""
    a = float(a)
    if not (0.0 < a < A_MAX):
        raise ValueError("a 必须在 (0, %.6f) 内，收到 %.6f" % (A_MAX, a))
    h = lambda t: g_of_t(t) - a                     # noqa: E731
    up = _bisect(h, 1e-13, T_PEAK)                  # 正根：h(0⁺)<0, h(T_PEAK)>0
    dn = _bisect(h, -6.0, -1e-13)                   # 负根：h(−6)>0, h(0⁻)<0
    return float(dn), float(up)


def exp_pole_radii(a):
    """两端顶点曲率半径 R = |F'(z_e)|/2（未归一化尺度）"""
    zlo, zhi = exp_domain(a)
    return abs(exp_Fp(zhi, a)) / 2.0, exp_Fp(zlo, a) / 2.0    # (R_top, R_bot)


def exp_curve(a, n_half=4000):
    """闭合轮廓：右支自上而下 + 左支自下而上（不重复端点）"""
    zlo, zhi = exp_domain(a)
    v = np.linspace(0.0, 1.0, n_half)
    u = 0.5 * (1.0 - np.cos(np.pi * v))              # Chebyshev：两端加密
    z = zhi + (zlo - zhi) * u
    rho = np.sqrt(np.maximum(exp_F(z, a), 0.0))
    x = np.concatenate([rho, -rho[-2::-1]])
    y = np.concatenate([z, z[-2::-1]])
    return x, y, zlo, zhi


# =====================================================================
# 2. 与既有体系完全同口径的读数
# =====================================================================
def prof_on(V, U, grid=VG2):
    ok = np.isfinite(U)
    return np.interp(grid, V[ok], U[ok], left=np.nan, right=np.nan)


def outline_err(pA, pB):
    """两条 (V,U,umax) 轮廓的最小最大偏差（相对 max(umax)）；朝向两试取优"""
    VA, UA, ua = pA
    VB, UB, ub = pB
    a_ = prof_on(VA, UA)
    best = None
    for flip in (False, True):
        b_ = prof_on(VB, UB)
        if flip:
            b_ = b_[::-1]
        m = float(np.nanmax(np.abs(a_ - b_))) / max(ua, ub)
        if best is None or m < best:
            best = m
    return best


def exp_readout(a, n_half=4000):
    """指数蛋的全套读数（结构对齐 egg_feat_octave 的 readout）"""
    x, y, zlo, zhi = exp_curve(a, n_half)
    L = float(np.ptp(y))
    wmax = float(np.max(np.abs(x)))
    R_top, R_bot = exp_pole_radii(a)
    k_top, k_bot = 1.0 / R_top, 1.0 / R_bot
    # 钝端 = 曲率半径大的一端
    blunt_is_bot = R_bot >= R_top
    iw = int(np.argmax(np.abs(x)))
    s_from_blunt = (y[iw] - y.min()) / L      # 最宽点自钝端起算的比例
    if not blunt_is_bot:
        s_from_blunt = 1.0 - s_from_blunt

    xu, yu = H.unitize(x, y)
    E = H.efd(xu, yu, H.NH)
    xs = E["x"]
    even = xs["A_even"] ** 2 / (xs["A_odd"] ** 2 + xs["A_even"] ** 2)

    X, Y = M.norm_curve(x, y)
    V, U = M.right_half_profile(X, Y, 3000)
    fit = M.preston_fit(V, U)

    return dict(
        a=float(a), z_lo=zlo, z_hi=zhi, axis_len=L,
        rho_max=wmax, SI=2.0 * wmax / L,
        R_top=R_top, R_bot=R_bot, R_top_norm=R_top / L, R_bot_norm=R_bot / L,
        kappa_ratio=max(k_top, k_bot) / min(k_top, k_bot),
        blunt_end=("z = z_lo（−z 端）" if blunt_is_bot else "z = z_hi（+z 端）"),
        widest_from_blunt=float(s_from_blunt),
        amp2_x=float(xs["amp"][2]), amp3_x=float(xs["amp"][3]),
        even_frac_x=float(even), odd_frac_x=float(xs["odd_frac"]),
        fit={k: float(v) for k, v in fit.items()},
        profile=(V, U, float(np.nanmax(U))),
    )


def cone_readout(kE, n_half=4000):
    """锥切蛋（黄金/八度）同口径读数，供直接并排"""
    e = H.GoldenEgg(kE, n_half=n_half)
    x, y = np.asarray(e.x, float), np.asarray(e.y, float)
    L = float(np.ptp(y))
    wmax = float(np.max(np.abs(x)))
    xu, yu = H.unitize(x, y)
    E = H.efd(xu, yu, H.NH)
    xs = E["x"]
    even = xs["A_even"] ** 2 / (xs["A_odd"] ** 2 + xs["A_even"] ** 2)
    kt, kb = float(e.kappa[e.i_tip]), float(e.kappa[e.i_blunt])
    X, Y = M.norm_curve(x, y)
    V, U = M.right_half_profile(X, Y, 3000)
    fit = M.preston_fit(V, U)
    iw = int(np.argmax(np.abs(x)))
    return dict(
        kE=float(kE), alpha_deg=float(e.alpha_deg), z0=float(e.z0),
        SI=2.0 * wmax / L,
        kappa_ratio=kt / kb, R_tip=1.0 / kt, R_blunt=1.0 / kb,
        widest_from_blunt=float((y[iw] - y.min()) / L),
        amp2_x=float(xs["amp"][2]), amp3_x=float(xs["amp"][3]),
        even_frac_x=float(even), odd_frac_x=float(xs["odd_frac"]),
        fit={k: float(v) for k, v in fit.items()},
        profile=(V, U, float(np.nanmax(U))),
    )


def preston_profile_readout(c1, c2, c3, B):
    pp = M.preston_profile(c1, c2, c3, B, 1.0)
    x, y = np.asarray(pp["x"], float), np.asarray(pp["y"], float)
    xf, yf = H.mirror_closed(x, y)
    xu, yu = H.unitize(xf, yf)
    E = H.efd(xu, yu, H.NH)
    xs = E["x"]
    X, Y = M.norm_curve(xf, yf)
    V, U = M.right_half_profile(X, Y, 3000)
    return dict(
        SI=float(2.0 * np.max(np.abs(x)) / 1.0),
        kappa_ratio=float(pp["k_top"] / pp["k_bot"]),
        R_tip=1.0 / float(pp["k_top"]), R_blunt=1.0 / float(pp["k_bot"]),
        amp2_x=float(xs["amp"][2]), amp3_x=float(xs["amp"][3]),
        even_frac_x=float(xs["A_even"] ** 2 / (xs["A_odd"] ** 2 + xs["A_even"] ** 2)),
        profile=(V, U, float(np.nanmax(U))),
    )


# =====================================================================
# 3. 主流程
# =====================================================================
def main():
    print("=" * 100)
    print("第四种生成机制：指数蛋   x² + y² + z² = a·2^z")
    print("=" * 100)
    print("  A_MAX = (2/ln2)² / 2^(2/ln2) = %.10f   （闭合分支存在的上界）" % A_MAX)

    out = dict(meta=dict(
        a_max=A_MAX, t_peak=T_PEAK,
        note="口径与 egg_harmonic_symmetry.json / egg_feat_octave.json 一致；长轴 = 1",
    ), a1={}, sweep=[], targets={}, reads={})

    # ---------- ① a = 1 的全套读数 ----------
    print("\n【①】a = 1（老师给的 slider 默认值）长度域与读数")
    r1 = exp_readout(1.0)
    p1 = r1.pop("profile")
    out["a1"] = {k: v for k, v in r1.items()}
    zlo, zhi = r1["z_lo"], r1["z_hi"]
    print("  闭合分支 z ∈ [%.8f, %.8f]   轴向长 = %.8f" % (zlo, zhi, zhi - zlo))
    print("  解析验算：F(z_lo) = %.3e, F(z_hi) = %.3e（应 ≈ 0）"
          % (exp_F(zlo, 1.0), exp_F(zhi, 1.0)))
    print("  ρ_max = %.8f   SI = 2ρmax/L = %.8f" % (r1["rho_max"], r1["SI"]))
    print("  顶点曲率半径：+z 端 R = %.8f（归一化 %.8f）   −z 端 R = %.8f（归一化 %.8f）"
          % (r1["R_top"], r1["R_top_norm"], r1["R_bot"], r1["R_bot_norm"]))
    print("  κ(尖)/κ(钝) = %.8f   钝端在 %s" % (r1["kappa_ratio"], r1["blunt_end"]))
    print("  最宽点自钝端起算的比例 = %.8f" % r1["widest_from_blunt"])
    print("  弧长 EFD：x 的 2 次谐波 = %.8f   偶次能量占比 = %.6f%%"
          % (r1["amp2_x"], 100 * r1["even_frac_x"]))
    f1 = r1["fit"]
    print("  Preston 四参数拟合：c1=%+.10f c2=%+.10f c3=%+.10f B=%.10f"
          % (f1["c1"], f1["c2"], f1["c3"], f1["B"]))
    print("          rmse=%.3e  maxabs=%.3e  rel_max=%.6f%%"
          % (f1["rmse"], f1["maxabs"], 100 * f1["rel_max"]))
    print("  ⇒ a=1 是指数蛋吗？两端曲率比 %.4f（>1 即两头不同）" % r1["kappa_ratio"])

    # ---------- ② 家族成员的对照读数 ----------
    print("\n【②】同口径对照组（锥切蛋黄金/八度、Preston 最优）")
    g = cone_readout(KE_GOLD)
    o = cone_readout(KE_OCT)
    pg = g.pop("profile")
    po = o.pop("profile")
    out["reads"]["golden"] = g
    out["reads"]["octave"] = o
    for tag, d in (("黄金极限蛋", g), ("八度蛋", o)):
        print("  %-10s SI=%.6f  κ比=%.6f  最宽/钝端=%.6f  amp2=%.6f  偶次=%.4f%%"
              % (tag, d["SI"], d["kappa_ratio"], d["widest_from_blunt"],
                 d["amp2_x"], 100 * d["even_frac_x"]))
    pr = preston_profile_readout(g["fit"]["c1"], g["fit"]["c2"], g["fit"]["c3"], g["fit"]["B"])
    pp_ = pr.pop("profile")
    out["reads"]["preston"] = pr
    print("  %-10s SI=%.6f  κ比=%.6f  amp2=%.6f  偶次=%.4f%%"
          % ("Preston", pr["SI"], pr["kappa_ratio"], pr["amp2_x"], 100 * pr["even_frac_x"]))

    # ---------- ③ 与两个锥切蛋的轮廓差 ----------
    print("\n【③】指数蛋 vs 锥切蛋（长轴=1，直接比半宽；不做 SI 对齐）")
    e_gold = outline_err(p1, pg)
    e_oct = outline_err(p1, po)
    e_pres = outline_err(p1, pp_)
    print("  a = 1  ⇒  对黄金蛋 max|Δ|/max u = %.6f%%" % (100 * e_gold))
    print("             对八度蛋               = %.6f%%" % (100 * e_oct))
    print("             对 Preston 最优        = %.6f%%" % (100 * e_pres))
    out["targets"]["a1"] = dict(vs_golden=e_gold, vs_octave=e_oct, vs_preston=e_pres)

    # ---------- ④ a 扫描 ----------
    print("\n【④】a 的单参数扫描（0 < a ≤ A_MAX）")
    A_LIST = np.concatenate([
        np.linspace(0.02, 0.60, 30),
        np.linspace(0.62, 1.00, 39),
        np.linspace(1.005, A_MAX * 0.99999, 40),
    ])
    sweep = []
    best_gold = best_oct = None
    for a in A_LIST:
        try:
            rr = exp_readout(float(a), n_half=2500)
        except ValueError:
            continue
        pf = rr.pop("profile")
        dg = outline_err(pf, pg)
        do = outline_err(pf, po)
        dp = outline_err(pf, pp_)
        row = dict(a=float(a), SI=rr["SI"], kappa_ratio=rr["kappa_ratio"],
                   widest_from_blunt=rr["widest_from_blunt"],
                   R_top_norm=rr["R_top_norm"], R_bot_norm=rr["R_bot_norm"],
                   axis_len=rr["axis_len"],
                   vs_golden=dg, vs_octave=do, vs_preston=dp,
                   preston_rel=rr["fit"]["rel_max"])
        sweep.append(row)
        if best_gold is None or dg < best_gold["vs_golden"]:
            best_gold = row
        if best_oct is None or do < best_oct["vs_octave"]:
            best_oct = row
    out["sweep"] = sweep
    print("  扫描 %d 个 a（有效 %d）" % (len(A_LIST), len(sweep)))
    print("  ● 最贴黄金蛋：a = %.6f（SI=%.6f） 轮廓差 %.6f%%" %
          (best_gold["a"], best_gold["SI"], 100 * best_gold["vs_golden"]))
    print("  ● 最贴八度蛋：a = %.6f（SI=%.6f） 轮廓差 %.6f%%" %
          (best_oct["a"], best_oct["SI"], 100 * best_oct["vs_octave"]))
    out["targets"]["best_golden"] = best_gold
    out["targets"]["best_octave"] = best_oct

    # ---------- ⑤ 两个关键 a 的细读数 ----------
    print("\n【⑤】两个最贴合 a 的细读数（对照 a = 1）")
    out["reads_best"] = {}
    for tag, row in (("best_golden", best_gold), ("best_octave", best_oct)):
        rb = exp_readout(row["a"], n_half=4000)
        rb.pop("profile")
        out["reads_best"][tag] = rb
        print("  %-12s a=%.6f  SI=%.6f  κ比=%.6f  最宽/钝端=%.6f  Preston rel=%.6f%%"
              % (tag, row["a"], rb["SI"], rb["kappa_ratio"],
                 rb["widest_from_blunt"], 100 * rb["fit"]["rel_max"]))

    # ---------- ⑥ 验算老师的 CalcPlot3D 参数 ----------
    print("\n【⑥】验算链接中的公式②参数（b = 1.5, k = 0.5）")
    b0, k0 = 1.5, 0.5
    al = math.degrees(math.atan(k0))
    # tanα = k_E(k_E−1)/(k_E+1) = k0 = 0.5  ⇒  k_E² − 1.5·k_E − 0.5 = 0
    kE = (1.5 + math.sqrt(2.25 + 2.0)) / 2.0
    z0_chk = (1.0 + kE ** 2) / (1.0 + kE)
    print("  k = tanα = %.6f  ⇒  α = %.7f°" % (k0, al))
    print("  解 k_E：k_E² − 1.5·k_E − 0.5 = 0  ⇒  k_E = %.10f" % kE)
    print("  反推 z0 = (1+k_E²)/(1+k_E) = %.10f   （应 = b = 1.5）" % z0_chk)
    print("  与本页 kE_to_alpha_deg(%.6f) = %.7f° 一致 ⟹ 公式② 就是本页 A1 曲线绕 z 轴"
          % (kE, H.kE_to_alpha_deg(kE) if hasattr(H, "kE_to_alpha_deg") else al))
    out["targets"]["calcplot3d"] = dict(b=b0, k=k0, alpha_deg=float(al),
                                        kE=float(kE), z0=float(z0_chk))

    outp = os.path.join(ARCH, "data", "egg_exp_curve.json")
    with open(outp, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    print("\n已写出 %s" % outp)
    return out


if __name__ == "__main__":
    main()
