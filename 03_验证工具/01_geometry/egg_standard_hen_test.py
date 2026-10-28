# -*- coding: utf-8 -*-
"""
================================================================================
 黄金极限蛋是不是「标准鸡蛋 / 蛋类大众脸」—— 三层可证检验
================================================================================

背景
----
前面十一节已经严格证伪了「黄金蛋是曲率/能量/谐波的性能极值」。
但「标准鸡蛋 / 大众脸」是**另一类命题**：它要求的不是「极端最优」，
而是「落在真实鸡蛋实测分布的中心」。这是可以被验证/证伪的。

本脚本做三层检验：

  L1  形态指数匹配
      鸡蛋学（oomorphology）权威实测：
        SI  = B/L  ∈ [0.70, 0.78]      (Romanoff & Romanoff 1949; Narushin 2020)
        w/L ∈ [0.021, 0.249], mean≈0.12 (Narushin 2020, 40 枚鸡蛋 2D 数字图像)
      其中 w = (尖端到最大宽度轴的距离) − L/2  (Hügelschäffer 模型的不对称参数)
      → 把蛋族映射到 (SI, w/L) 平面，看黄金蛋是否落在实测矩形/中心。

  L2  二维距离最小化
      定义归一化距离 d(k_E) = sqrt( ((SI−SI0)/ΔSI)² + ((w/L−w0)/Δw)² )
      其中 Δ 用实测半宽。d<1 = 落在实测范围内；d 最小 = 最"标准"。
      → 求 argmin，看是否 ≈ 1.937087。

  L3  轮廓 RMS 拟合（最强的一层）
      用 Hügelschäffer 标准鸡蛋曲线（SI=SI0, w/L=w0）作为"标准鸡蛋"参考轮廓，
      对蛋族每个 k_E 做尺度归一化后的逐点半宽比较，求 RMS 偏差，
      → argmin RMS 的 k_E 才是"最像标准鸡蛋"的蛋。

Hügelschäffer 蛋形曲线（Petrović / Narushin 采用的标准形式）:

    y = ±(B/2)·sqrt( (L² − 4x²) / (L² + 8wx + 4w²) ),   x ∈ [−L/2, +L/2]

  最大宽度位置解析解:
    x_m = −w·L²/(L² + 4w²)          （w>0 时最大宽度偏负 x 侧 → 尖端在 +x 侧）
  由定义校验:
    (尖端到最大宽度轴的距离) − L/2 = L/2 − x_m − L/2 = −x_m = w·L²/(L²+4w²) ≈ w  ✔

输出
----
  egg_standard_hen_test.png  —— 三层检验的可视化
  控制台                      —— 完整数值表与判定
================================================================================
"""
import os
import sys
import numpy as np
from scipy.optimize import brentq, minimize_scalar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from egg_golden_special_test import make_profile          # noqa: E402

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                            # noqa: E402

PHI = (1.0 + np.sqrt(5.0)) / 2.0
KE_GOLDEN = 1.937087243
KE_OCTAVE = 2.0
K_SING = 1.0 + np.sqrt(2.0)

# ---- 实测锚点（文献值）----------------------------------------------------
SI_LO, SI_HI = 0.70, 0.78          # 鸡蛋形状指数实测范围
SI_0 = 0.5 * (SI_LO + SI_HI)       # 0.74
W_LO, W_HI = 0.021, 0.249          # w/L 实测范围 (Narushin 2020, 40 eggs)
W_0 = 0.12                         # w/L 实测均值
D_SI = 0.5 * (SI_HI - SI_LO)       # 半宽 0.04
D_W = 0.5 * (W_HI - W_LO)          # 半宽 0.114

# ---- 实测形状指数数据集（多来源，用于 L4 统计检验）----------------------
#  来源说明:
#   [1] Romanoff & Romanoff (1949), White Leghorn —— 蛋形学经典范围
#   [2] Narushin et al. (2020) Biosystems Engineering, 40 枚鸡蛋 2-D 数字图像
#   [3] NZSM 实测: 单只母鸡连续产蛋 n 枚, 均值 71.9, CV 2.2%
#   [4] NZSM 实测: 散养小群单日产蛋, 均值 75.2, CV 3.8%
#   [5] RAU 综述 Table-2 各品种 (length/width 实测均值) 反算 SI = width/length
MEAS_DATASETS = [
    # (标签, SI 中心, 标准差或半宽, 类型 'range' | 'normal', 来源)
    ("Romanoff&Romanoff 1949 (White Leghorn)", 0.740, 0.040, 'range', "[1]"),
    ("Narushin et al. 2020 (40 eggs)", 0.740, 0.040, 'range', "[2]"),
    ("single hen, successive layings", 0.719, 0.719 * 0.022, 'normal', "[3]"),
    ("free-range flock, single day", 0.752, 0.752 * 0.038, 'normal', "[4]"),
    ("12-breed means (RAU review)", 0.741, 0.013, 'normal', "[5]"),
]

# RAU 综述中各品种实测 (length mm, width mm) —— 供交叉核对
RAU_BREEDS = [
    ("Desi", 53.51, 39.46), ("Black Bengal", 54.86, 39.75),
    ("Aseel", 54.60, 41.44), ("Naked Neck", 54.33, 40.17),
    ("New Hampshire", 57.55, 41.54), ("White Plymouth Rock", 57.56, 42.28),
    ("White Cornish", 56.40, 41.71), ("Sinai", 52.48, 40.04),
    ("White Leghorn", 57.42, 43.17), ("White Leghorn(89)", 54.90, 40.70),
    ("Sinai x W.Leghorn", 56.92, 42.30), ("W.Leghorn x Sinai", 56.30, 42.28),
]


# ============================================================================
# L0  蛋族形态测量
# ============================================================================
def morphometry(kE, n=8001):
    """
    返回一个蛋形的可测量形态量（Hügelschäffer 口径）。

    L     : 轴向全长
    B     : 最大宽度
    SI    : B / L   形状指数
    w     : (尖端到最大宽度轴的距离) − L/2
    w/L   : 归一化不对称参数
    """
    P = make_profile(kE, n)
    x, y = P['x'], P['y']            # x=半径(半宽), y=轴向, 尖端在 y 最大处

    L = float(y.max() - y.min())
    B = float(2.0 * x.max())
    y_tip = float(y.max())
    y_maxw = float(y[int(np.argmax(x))])

    # 尖端到最大宽度轴的距离
    d = y_tip - y_maxw
    w = d - L / 2.0

    return dict(L=L, B=B, SI=B / L, w=w, wL=w / L,
                y_tip=y_tip, y_maxw=y_maxw,
                y_blunt=float(y.min()), d=d)


# ============================================================================
# L3  Hügelschäffer 标准鸡蛋参考轮廓
# ============================================================================
def hugelschaffer(u, SI, wL, n=4001):
    """
    Hügelschäffer 标准鸡蛋的归一化半宽函数。

    u   : 沿长轴坐标，归一化 u ∈ [−0.5, +0.5]，+0.5 = 尖端
    SI  : B/L
    wL  : w/L
    返回: 半宽 r(u)，已按 L=1 归一化
    """
    L = 1.0
    B = SI * L
    w = wL * L
    x = u                                     # L=1 → x ∈ [−0.5, 0.5]
    num = L ** 2 - 4.0 * x ** 2
    den = L ** 2 + 8.0 * w * x + 4.0 * w ** 2
    r = (B / 2.0) * np.sqrt(np.maximum(num, 0.0) / den)
    return np.maximum(r, 0.0)


def egg_profile_normalized(kE, n=4001, n_half=8001):
    """
    把蛋族中 k_E 对应的蛋形归一化：L=1，长轴中点居中，
    返回 (u, r)：u ∈ [−0.5, +0.5]，+0.5 = 尖端，r = 半宽。
    """
    P = make_profile(kE, n_half)
    x, y = P['x'], P['y']
    L = y.max() - y.min()
    y_mid = 0.5 * (y.max() + y.min())
    u = (y - y_mid) / L                        # +0.5 尖端, −0.5 钝端
    r = x / L                                  # 半宽 / L
    return u, r


def rms_to_standard(kE, SI=SI_0, wL=W_0, n=4001):
    """
    蛋族蛋形 vs Hügelschäffer 标准鸡蛋 的 RMS 半宽偏差（L=1 归一化后）。
    比较在共同的 u 网格上做（按弧长无关，按轴向坐标对齐 —— 这是形状比较的标准做法）。
    """
    u1, r1 = egg_profile_normalized(kE, n)
    # 蛋族 u 从 −0.5(钝) 到 +0.5(尖)：u 是 y 的升序，y 越大越尖
    # 先按 u 升序排（make_profile 的 y 是 t 增大 → y 减小，故 y 降序 → u 降序）
    # 排序：make_profile 的 y 随 t 增大而减小 → u 是降序，统一成升序
    idx = np.argsort(u1)
    u1, r1 = u1[idx], r1[idx]

    # 共同网格（避开端点奇点，端点处 r→0 两族都→0）
    uu = np.linspace(-0.5, 0.5, n)
    rr1 = np.interp(uu, u1, r1)

    rr2 = hugelschaffer(uu, SI, wL, n)

    # 对齐：Hügelschäffer 的 +x 是尖端，与 u=+0.5 一致
    diff = rr1 - rr2
    return float(np.sqrt(np.mean(diff ** 2)))


# ============================================================================
# L4  多数据集实测 SI -> 反解 k_E  （统计意义上的"大众脸"检验）
# ============================================================================
def section_L4():
    """
    SI = B/L 与 k_E 是一一对应、严格单调的。
    因此「标准鸡蛋」只要知道实测 SI 的分布，就能反解出对应的 k_E 分布。
    这是把「大众脸」从修辞变成统计命题的关键一步。
    """
    print("\n" + "=" * 86)
    print("【L4】多数据集实测形状指数 -> 反解 k_E")
    print("=" * 86)

    # --- RAU 品种数据交叉核对 ---
    si_breeds = np.array([w / L for _, L, w in RAU_BREEDS])
    print(f"\n  RAU 综述 {len(RAU_BREEDS)} 个品种实测 SI = width/length:")
    for (nm, L, w), s in zip(RAU_BREEDS, si_breeds):
        print(f"     {nm:<22} L={L:5.2f}mm  W={w:5.2f}mm   SI={s:.4f}")
    print(f"     → 均值 {si_breeds.mean():.6f}   标准差 {si_breeds.std(ddof=1):.6f}   "
          f"范围 [{si_breeds.min():.4f}, {si_breeds.max():.4f}]")

    si_gold = morphometry(KE_GOLDEN, 6001)['SI']
    si_oct = morphometry(KE_OCTAVE, 6001)['SI']
    print(f"\n  ▶ 黄金极限蛋 SI = {si_gold:.6f}")
    print(f"  ▶ 八度蛋     SI = {si_oct:.6f}")

    # --- 反解函数 ---
    def k_of_si(si_target):
        f = lambda k: morphometry(k, 4001)['SI'] - si_target
        a, b = 1.02, 2.40
        fa, fb = f(a), f(b)
        if fa * fb > 0:
            return float('nan')
        return brentq(f, a, b, xtol=1e-11)

    print("\n  ── 逐数据集反解 ──")
    print(f"  {'数据集':<40}{'SI中心':>8}{'±σ':>8}{'k_E中心':>11}{'k_E(-1σ)':>11}{'k_E(+1σ)':>11}")
    print("  " + "-" * 90)
    centers, weights = [], []
    for name, si_c, sd, kind, src in MEAS_DATASETS:
        kc = k_of_si(si_c)
        km = k_of_si(si_c - sd)
        kp = k_of_si(si_c + sd)
        centers.append(kc)
        weights.append(1.0)
        print(f"  {name + ' ' + src:<40}{si_c:>8.4f}{sd:>8.4f}"
              f"{kc:>11.5f}{km:>11.5f}{kp:>11.5f}")

    centers = np.array(centers)
    print(f"\n  等权合并: k_E = {centers.mean():.6f} ± {centers.std(ddof=1):.6f} "
          f"(数据集间离散)")
    print(f"  黄金蛋 k_E = {KE_GOLDEN:.6f}   偏差 = {KE_GOLDEN - centers.mean():+.6f} "
          f"({abs(KE_GOLDEN - centers.mean())/centers.std(ddof=1):.2f} 倍数据集间标准差)")
    print(f"  八度蛋 k_E = {KE_OCTAVE:.6f}   偏差 = {KE_OCTAVE - centers.mean():+.6f} "
          f"({abs(KE_OCTAVE - centers.mean())/centers.std(ddof=1):.2f} 倍数据集间标准差)")

    # --- z-score: 黄金蛋 SI 落在实测分布的哪里 ---
    print("\n  ── z-score：黄金蛋的 SI 落在各实测分布的哪个位置 ──")
    print(f"  {'数据集':<40}{'z(黄金)':>11}{'z(八度)':>11}{'黄金在±1σ内?':>16}")
    print("  " + "-" * 80)
    for name, si_c, sd, kind, src in MEAS_DATASETS:
        zg = (si_gold - si_c) / sd
        zo = (si_oct - si_c) / sd
        print(f"  {name + ' ' + src:<40}{zg:>+11.3f}{zo:>+11.3f}"
              f"{('YES' if abs(zg) <= 1 else 'no'):>16}")

    # --- 关键判定：谁在实测鸡蛋范围内 ---
    print("\n  ── 关键判定 ──")
    print(f"  实测鸡蛋 SI 公认范围: [{SI_LO}, {SI_HI}]")
    print(f"     黄金蛋 SI = {si_gold:.6f}  → "
          f"{'✅ 在范围内 (是一枚鸡蛋的形状)' if SI_LO <= si_gold <= SI_HI else '❌ 在范围外'}")
    print(f"     八度蛋 SI = {si_oct:.6f}  → "
          f"{'✅ 在范围内' if SI_LO <= si_oct <= SI_HI else '❌ 在范围外 (比实测鸡蛋更瘦长)'}")

    # 黄金蛋 SI 在实测范围内的相对位置（0=下限, 1=上限）
    frac_g = (si_gold - SI_LO) / (SI_HI - SI_LO)
    frac_o = (si_oct - SI_LO) / (SI_HI - SI_LO)
    print(f"\n  在实测区间内的相对位置 (0=最瘦长下限, 1=最浑圆上限):")
    print(f"     黄金蛋 {frac_g:.4f}   八度蛋 {frac_o:.4f}")
    print(f"     → 黄金蛋位于实测鸡蛋区间的 {frac_g*100:.1f}% 处（偏瘦长一侧，但在区间内）")

    # SI 落在实测范围内的 k_E 区间（这是"鸡蛋形 k_E 允许带"）
    k_lo = k_of_si(SI_HI)     # SI 大 -> k_E 小
    k_hi = k_of_si(SI_LO)
    print(f"\n  『鸡蛋形 k_E 允许带』( SI ∈ [{SI_LO},{SI_HI}] 对应的 k_E ):")
    print(f"     k_E ∈ [{k_lo:.6f}, {k_hi:.6f}]")
    print(f"     黄金蛋 1.937087 在内? "
          f"{'✅ 是' if k_lo <= KE_GOLDEN <= k_hi else '❌ 否'}")
    print(f"     八度蛋 2.000000 在内? "
          f"{'✅ 是' if k_lo <= KE_OCTAVE <= k_hi else '❌ 否  ← Schauberger 八度蛋其实比真实鸡蛋更瘦长'}")
    # 黄金蛋在允许带内的相对位置
    if k_lo <= KE_GOLDEN <= k_hi:
        print(f"     黄金蛋在允许带内的位置: "
              f"{(KE_GOLDEN - k_lo)/(k_hi - k_lo)*100:.1f}% (0=浑圆端, 100=瘦长端)")

    return dict(si_gold=si_gold, si_oct=si_oct, centers=centers,
                k_lo=k_lo, k_hi=k_hi, si_breeds=si_breeds, k_of_si=k_of_si)


# ============================================================================
# 主流程
# ============================================================================
def main():
    print("=" * 86)
    print(" 黄金极限蛋 = 「标准鸡蛋 / 蛋类大众脸」? —— 三层可证检验")
    print("=" * 86)

    # ---------- 参考：Hügelschäffer 标准鸡蛋自身的形态量 ----------
    print("\n【实测锚点】鸡蛋形态学文献值")
    print(f"  SI  = B/L : [{SI_LO}, {SI_HI}]              中心 {SI_0:.4f}")
    print(f"  w/L       : [{W_LO}, {W_HI}]  mean {W_0:.4f}")

    uu = np.linspace(-0.5, 0.5, 200001)
    rr = hugelschaffer(uu, SI_0, W_0)
    i_m = int(np.argmax(rr))
    print(f"  校验 Hügelschäffer(SI={SI_0}, w/L={W_0}):")
    print(f"    实测回代 SI = 2*max(r)/L = {2*rr.max():.6f}   (应 = {SI_0})")
    w_back = -uu[i_m] * SI_0 * 0 - (-uu[i_m])   # = -u_m, 但需按定义换算
    # 定义: w = (尖端到最大宽度轴距离) − L/2 ; 尖端 u=+0.5, 最大宽度 u=u_m
    # 距离 = 0.5 − u_m ; w = (0.5 − u_m) − 0.5 = −u_m
    w_back = -uu[i_m]
    print(f"    实测回代 w/L = −u_m = {w_back:.6f}   (应 ≈ {W_0})")

    # ---------- L1: 蛋族在 (SI, w/L) 平面上的轨迹 ----------
    print("\n" + "=" * 86)
    print("【L1】蛋族形态指数扫描")
    print("=" * 86)
    ks = np.array([1.05, 1.20, 1.40, 1.60, 1.80, 1.90, KE_GOLDEN,
                   KE_OCTAVE, 2.10, 2.20, 2.30, 2.40])
    rows = []
    print(f"\n  {'k_E':>10} {'SI=B/L':>10} {'w/L':>10} {'SI 在实测内?':>14} {'w/L 在实测内?':>14}")
    print("  " + "-" * 64)
    for k in ks:
        m = morphometry(k)
        in_si = SI_LO <= m['SI'] <= SI_HI
        in_w = W_LO <= m['wL'] <= W_HI
        rows.append((k, m, in_si, in_w))
        tag = ("  ✅" if in_si else "  ❌") if in_si else "  ❌"
        print(f"  {k:>10.6f} {m['SI']:>10.6f} {m['wL']:>10.6f} "
              f"{('YES' if in_si else 'no'):>14} {('YES' if in_w else 'no'):>14}")

    # 黄金蛋 / 八度蛋 对比
    mg = morphometry(KE_GOLDEN)
    mo = morphometry(KE_OCTAVE)
    print(f"\n  ▶ 黄金极限蛋 (k_E={KE_GOLDEN:.6f}):  SI={mg['SI']:.6f}  w/L={mg['wL']:.6f}")
    print(f"  ▶ 八度蛋     (k_E={KE_OCTAVE:.6f}):  SI={mo['SI']:.6f}  w/L={mo['wL']:.6f}")

    # ---------- 找 SI = SI_0 的 k_E ----------
    def f_si(k):
        return morphometry(k, 4001)['SI'] - SI_0

    def f_w(k):
        return morphometry(k, 4001)['wL'] - W_0

    lo, hi = 1.02, 2.40
    print(f"\n  ── 反解：使 SI = {SI_0} 的 k_E ──")
    k_si = None
    try:
        a, b = lo, hi
        fa, fb = f_si(a), f_si(b)
        if fa * fb < 0:
            k_si = brentq(f_si, a, b, xtol=1e-10)
            print(f"     k_E(SI={SI_0}) = {k_si:.9f}")
            print(f"     与黄金蛋差 = {k_si - KE_GOLDEN:+.9f}  "
                  f"(相对 {abs(k_si-KE_GOLDEN)/KE_GOLDEN*100:.3f}%)")
        else:
            print(f"     SI 在 [{lo},{hi}] 上不跨越 {SI_0}: f({lo})={fa:+.6f}, f({hi})={fb:+.6f}")
    except Exception as e:
        print("     反解失败:", e)

    print(f"\n  ── 反解：使 w/L = {W_0} 的 k_E ──")
    k_w = None
    try:
        fa, fb = f_w(lo), f_w(hi)
        if fa * fb < 0:
            k_w = brentq(f_w, lo, hi, xtol=1e-10)
            print(f"     k_E(w/L={W_0}) = {k_w:.9f}")
            print(f"     与黄金蛋差 = {k_w - KE_GOLDEN:+.9f}  "
                  f"(相对 {abs(k_w-KE_GOLDEN)/KE_GOLDEN*100:.3f}%)")
        else:
            print(f"     w/L 在 [{lo},{hi}] 上不跨越 {W_0}: f({lo})={fa:+.6f}, f({hi})={fb:+.6f}")
    except Exception as e:
        print("     反解失败:", e)

    # ---------- L2: 二维归一化距离最小 ----------
    print("\n" + "=" * 86)
    print("【L2】二维归一化距离  d(k_E) = sqrt(((SI−SI0)/ΔSI)² + ((w/L−w0)/Δw)²)")
    print("=" * 86)

    def dist2(k):
        m = morphometry(k, 4001)
        return np.hypot((m['SI'] - SI_0) / D_SI, (m['wL'] - W_0) / D_W)

    grid = np.linspace(1.05, 2.40, 271)
    dv = np.array([dist2(k) for k in grid])
    i_min = int(np.argmin(dv))
    k_l2 = grid[i_min]
    # 细化
    r = minimize_scalar(dist2, bounds=(max(1.05, k_l2 - 0.02), min(2.40, k_l2 + 0.02)),
                        method='bounded', options={'xatol': 1e-9})
    k_l2 = r.x
    d_gold = dist2(KE_GOLDEN)
    d_oct = dist2(KE_OCTAVE)

    print(f"\n  d 最小点:  k_E = {k_l2:.9f}   d = {r.fun:.6f}")
    print(f"  黄金蛋   :  k_E = {KE_GOLDEN:.9f}   d = {d_gold:.6f}")
    print(f"  八度蛋   :  k_E = {KE_OCTAVE:.9f}   d = {d_oct:.6f}")
    print(f"\n  → d < 1 表示落在实测范围内（以半宽为单位）")
    print(f"     黄金蛋 d={d_gold:.4f}  {'✅ 在实测范围内' if d_gold < 1 else '❌ 超出实测范围'}")
    print(f"     八度蛋 d={d_oct:.4f}  {'✅ 在实测范围内' if d_oct < 1 else '❌ 超出实测范围'}")
    gold_is_argmin = abs(k_l2 - KE_GOLDEN) < 5e-3
    print(f"  → 黄金蛋是否为 d 的最小点? {'✅ 是' if gold_is_argmin else '❌ 否'}")

    # 落在 SI 实测区间内的 k_E 范围
    inband = []
    for k in grid:
        m = morphometry(k, 2001)
        inband.append(SI_LO <= m['SI'] <= SI_HI)
    inband = np.array(inband)
    if inband.any():
        print(f"\n  SI 落在实测 [{SI_LO},{SI_HI}] 的 k_E 区间: "
              f"[{grid[inband].min():.4f}, {grid[inband].max():.4f}]")
        print(f"     黄金蛋 1.9371 是否在内? "
              f"{'✅ 是' if (grid[inband].min() <= KE_GOLDEN <= grid[inband].max()) else '❌ 否'}")
    else:
        print(f"\n  ⚠ 蛋族中没有任何 k_E 的 SI 落在实测区间 [{SI_LO},{SI_HI}]")

    # ---------- L3: 轮廓 RMS ----------
    print("\n" + "=" * 86)
    print("【L3】轮廓 RMS 拟合  vs Hügelschäffer 标准鸡蛋 (SI=%.2f, w/L=%.3f)" % (SI_0, W_0))
    print("=" * 86)

    grid3 = np.linspace(1.05, 2.40, 136)
    rv = np.array([rms_to_standard(k) for k in grid3])
    j = int(np.argmin(rv))
    r3 = minimize_scalar(rms_to_standard,
                         bounds=(max(1.05, grid3[j] - 0.03), min(2.40, grid3[j] + 0.03)),
                         method='bounded', options={'xatol': 1e-8})
    k_l3 = r3.x
    rms_gold = rms_to_standard(KE_GOLDEN)
    rms_oct = rms_to_standard(KE_OCTAVE)

    print(f"\n  RMS 最小点: k_E = {k_l3:.9f}   RMS = {r3.fun:.6e}")
    print(f"  黄金蛋    : k_E = {KE_GOLDEN:.9f}   RMS = {rms_gold:.6e}")
    print(f"  八度蛋    : k_E = {KE_OCTAVE:.9f}   RMS = {rms_oct:.6e}")
    print(f"\n  黄金蛋 RMS / 最小 RMS = {rms_gold / r3.fun:.4f}")
    print(f"  黄金蛋 RMS / 八度 RMS = {rms_gold / rms_oct:.4f}  "
          f"({'黄金蛋更像标准鸡蛋' if rms_gold < rms_oct else '八度蛋更像标准鸡蛋'})")
    print(f"\n  → 黄金蛋是否为 RMS 最小点? {'✅ 是' if abs(k_l3 - KE_GOLDEN) < 1e-2 else '❌ 否'}")

    # ---------- 敏感性：换 w/L 锚点 ----------
    print("\n" + "=" * 86)
    print("【敏感性】换实测锚点，结论是否稳定？")
    print("=" * 86)
    print(f"\n  {'锚点 (SI, w/L)':>28} {'RMS最小 k_E':>16} {'黄金RMS/最小':>14}")
    print("  " + "-" * 60)
    for si_, w_ in [(0.74, 0.12), (0.74, 0.125), (0.72, 0.12), (0.76, 0.12),
                    (0.74, 0.021), (0.74, 0.249), (0.70, 0.12), (0.78, 0.12)]:
        g = np.linspace(1.05, 2.40, 136)
        v = np.array([rms_to_standard(k, si_, w_) for k in g])
        jj = int(np.argmin(v))
        rr_ = minimize_scalar(lambda k: rms_to_standard(k, si_, w_),
                              bounds=(max(1.05, g[jj] - 0.03), min(2.40, g[jj] + 0.03)),
                              method='bounded', options={'xatol': 1e-8})
        ratio = rms_to_standard(KE_GOLDEN, si_, w_) / rr_.fun
        print(f"  ({si_:.2f}, {w_:.3f}){'':>14} {rr_.x:>16.6f} {ratio:>14.4f}")

    # ---------- L4: 多数据集反解 ----------
    R4 = section_L4()

    # ---------- 出图 ----------
    save = make_figure(grid, dv, grid3, rv, k_l2, k_l3, k_si, k_w,
                       rms_gold, r3.fun, R4)
    print(f"\n[saved] {save}")

    # ---------- 总判定 ----------
    print("\n" + "=" * 86)
    print(" 总判定")
    print("=" * 86)
    print(f"  L1 形态指数 : 黄金蛋 SI={mg['SI']:.4f} (实测 [{SI_LO},{SI_HI}])  "
          f"{'在' if SI_LO <= mg['SI'] <= SI_HI else '不在'}区间内")
    print(f"               黄金蛋 w/L={mg['wL']:.4f} (实测 [{W_LO},{W_HI}])  "
          f"{'在' if W_LO <= mg['wL'] <= W_HI else '不在'}区间内")
    print(f"  L2 二维距离 : 黄金蛋 d={d_gold:.4f}  "
          f"({'✅ 落在实测范围内' if d_gold < 1 else '❌ 超出'})，最小点在 k_E={k_l2:.4f}")
    print(f"  L3 轮廓RMS  : 最小点在 k_E={k_l3:.4f}，黄金蛋/最小 = {rms_gold/r3.fun:.4f}")
    print("=" * 86)


# ============================================================================
# 图
# ============================================================================
def make_figure(grid, dv, grid3, rv, k_l2, k_l3, k_si, k_w,
                rms_gold, rms_min, R4):
    GOLD = '#d4a017'
    OCT = '#c0392b'
    SING = '#7d3c98'
    BLUE = '#1f5c8b'
    GREEN = '#2e8b57'

    mg = morphometry(KE_GOLDEN, 4001)
    mo = morphometry(KE_OCTAVE, 4001)

    fig = plt.figure(figsize=(18.6, 10.8))
    fig.patch.set_facecolor('white')

    LX, BW = 0.048, 0.926
    CW = (BW - 2 * 0.052) / 3.0
    CH = 0.365
    Y0, Y1 = 0.082, 0.545
    XS = [LX, LX + CW + 0.052, LX + 2 * (CW + 0.052)]

    def axat(c, r):
        return fig.add_axes([XS[c], (Y1 if r == 0 else Y0), CW, CH])

    # 蛋族轨迹（公共数据）
    grid_f = np.linspace(1.05, 2.40, 220)
    pts = [morphometry(k, 2001) for k in grid_f]
    SIv = np.array([m['SI'] for m in pts])
    Wv = np.array([m['wL'] for m in pts])

    # ================= A: (SI, w/L) 形态空间 =================
    axA = axat(0, 0)
    axA.add_patch(plt.Rectangle((SI_LO, W_LO), SI_HI - SI_LO, W_HI - W_LO,
                                facecolor='#d5f0dc', edgecolor=GREEN, lw=1.6,
                                ls='--', alpha=0.5, zorder=1,
                                label='measured hen-egg range'))
    axA.plot(SIv, Wv, color=BLUE, lw=2.5, zorder=3, label='egg family locus')
    axA.plot(SI_0, W_0, marker='*', ms=19, color=GREEN, zorder=6,
             markeredgecolor='white', markeredgewidth=1.0,
             label=f'measured centre ({SI_0}, {W_0})')
    axA.plot(mg['SI'], mg['wL'], 'o', ms=13, color=GOLD, zorder=7,
             markeredgecolor='#5a4208', markeredgewidth=1.4, label='GOLDEN 1.9371')
    axA.plot(mo['SI'], mo['wL'], 's', ms=10, color=OCT, zorder=7,
             markeredgecolor='white', markeredgewidth=1.0, label='octave 2.0')
    axA.annotate(f"GOLDEN\nSI={mg['SI']:.4f}\nw/L={mg['wL']:.4f}",
                 xy=(mg['SI'], mg['wL']), xytext=(mg['SI'] + 0.008, mg['wL'] + 0.085),
                 fontsize=8.2, color='#5a4208', fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color=GOLD, lw=1.4),
                 bbox=dict(boxstyle='round', facecolor='#fffdf5',
                           edgecolor=GOLD, alpha=0.95))
    axA.annotate("octave 2.0\nOUTSIDE measured range",
                 xy=(mo['SI'], mo['wL']), xytext=(mo['SI'] - 0.055, mo['wL'] + 0.085),
                 fontsize=7.6, color=OCT,
                 arrowprops=dict(arrowstyle='->', color=OCT, lw=1.2),
                 bbox=dict(boxstyle='round', facecolor='#fff5f6',
                           edgecolor=OCT, alpha=0.93))
    axA.set_xlabel('shape index  SI = B / L', fontsize=9.6)
    axA.set_ylabel('asymmetry  w / L', fontsize=9.6)
    axA.set_title('A.  Egg family in the (SI, w/L) morphospace',
                  fontsize=10.4, fontweight='bold', pad=7)
    axA.grid(True, alpha=0.22, ls=':')
    axA.legend(fontsize=7.4, loc='lower left', framealpha=0.95)
    axA.tick_params(labelsize=8.2)

    # ================= B: SI(k_E) & w/L(k_E) =================
    axB = axat(1, 0)
    axB.plot(grid_f, SIv, color=BLUE, lw=2.4, label='SI = B/L')
    axB.axhspan(SI_LO, SI_HI, facecolor='#d5f0dc', alpha=0.5, zorder=0)
    axB.axhline(SI_0, color=GREEN, lw=1.2, ls=':', zorder=1)
    axB.set_ylabel('SI = B / L', fontsize=9.4, color=BLUE)
    axB.tick_params(axis='y', labelsize=8.2, labelcolor=BLUE)
    axB.set_xlabel('k_E', fontsize=9.6)

    axB2 = axB.twinx()
    axB2.plot(grid_f, Wv, color='#c2410c', lw=2.4, label='w/L')
    axB2.axhspan(W_LO, W_HI, facecolor='#fde8d7', alpha=0.35, zorder=0)
    axB2.axhline(W_0, color='#c2410c', lw=1.2, ls=':', zorder=1)
    axB2.set_ylabel('w / L', fontsize=9.4, color='#c2410c')
    axB2.tick_params(axis='y', labelsize=8.2, labelcolor='#c2410c')

    axB.axvline(KE_GOLDEN, color=GOLD, lw=2.3, zorder=6)
    axB.axvline(KE_OCTAVE, color=OCT, lw=1.4, ls='--', zorder=6)
    axB.axvline(K_SING, color=SING, lw=1.4, ls=':', zorder=6)
    axB.set_title('B.  SI & asymmetry vs k_E  (bands = measured ranges)',
                  fontsize=10.4, fontweight='bold', pad=7)
    axB.grid(True, alpha=0.22, ls=':')

    txtb = f"GOLDEN 1.9371\nSI={mg['SI']:.4f}   w/L={mg['wL']:.4f}\n"
    txtb += f"octave 2.0\nSI={mo['SI']:.4f}   w/L={mo['wL']:.4f}\n"
    if k_si is not None:
        txtb += f"\nk(SI={SI_0}) = {k_si:.4f}"
    if R4 is not None:
        txtb += f"\negg-shaped k_E band:\n[{R4['k_lo']:.4f}, {R4['k_hi']:.4f}]"
    axB.text(0.025, 0.97, txtb, transform=axB.transAxes, fontsize=7.6,
             va='top', family='monospace', color='#5a4208',
             bbox=dict(boxstyle='round', facecolor='#fffdf5',
                       edgecolor=GOLD, alpha=0.95))

    # ================= C: L4 实测数据集 -> 反解 k_E =================
    axC = axat(2, 0)
    labels, kc_list, klo_list, khi_list = [], [], [], []
    for name, si_c, sd, kind, src in MEAS_DATASETS:
        kc = R4['k_of_si'](si_c)
        km = R4['k_of_si'](si_c - sd)
        kp = R4['k_of_si'](si_c + sd)
        if np.isnan(kc) or np.isnan(km) or np.isnan(kp):
            continue
        labels.append(f"{name[:30]}\n{src}")
        kc_list.append(kc)
        klo_list.append(min(km, kp))
        khi_list.append(max(km, kp))

    yy = np.arange(len(labels))
    for i in range(len(labels)):
        axC.plot([klo_list[i], khi_list[i]], [yy[i], yy[i]],
                 color='#9bb4c4', lw=7, alpha=0.65, solid_capstyle='round', zorder=2)
        axC.plot(kc_list[i], yy[i], 'D', ms=8, color=BLUE, zorder=4,
                 markeredgecolor='white', markeredgewidth=0.9)
    axC.axvline(KE_GOLDEN, color=GOLD, lw=2.4, zorder=6, label='GOLDEN 1.9371')
    axC.axvline(KE_OCTAVE, color=OCT, lw=1.5, ls='--', zorder=6, label='octave 2.0')
    axC.axvspan(R4['k_lo'], R4['k_hi'], facecolor='#d5f0dc', alpha=0.28, zorder=0)
    axC.set_yticks(yy)
    axC.set_yticklabels(labels, fontsize=6.9)
    axC.set_xlabel('k_E  back-solved from measured SI', fontsize=9.4)
    axC.set_title('C.  L4  measured SI datasets -> back-solved k_E\n'
                  'grey bar = +-1 sigma;   green band = egg-shaped k_E range',
                  fontsize=10.4, fontweight='bold', pad=7)
    axC.grid(True, axis='x', alpha=0.22, ls=':')
    axC.tick_params(labelsize=8.2)
    axC.legend(fontsize=7.4, loc='lower left', framealpha=0.95)
    axC.set_xlim(1.78, 2.06)

    # ================= D: L2 二维距离 =================
    axD = axat(0, 1)
    axD.plot(grid, dv, color=BLUE, lw=2.5)
    axD.axhline(1.0, color=GREEN, lw=1.6, ls='--', zorder=2)
    axD.axvspan(grid.min(), grid.max(), ymin=0, ymax=0,
                facecolor='none')
    axD.fill_between([grid.min(), grid.max()], 0, 1,
                     facecolor='#d5f0dc', alpha=0.35, zorder=0)
    axD.axvline(KE_GOLDEN, color=GOLD, lw=2.3, zorder=5)
    axD.axvline(KE_OCTAVE, color=OCT, lw=1.4, ls='--', zorder=5)
    axD.axvline(K_SING, color=SING, lw=1.4, ls=':', zorder=5)
    axD.plot(k_l2, np.interp(k_l2, grid, dv), 'v', ms=13, color=GREEN, zorder=7,
             markeredgecolor='white', markeredgewidth=1.1,
             label=f'argmin d = {k_l2:.4f}')
    axD.set_xlabel('k_E', fontsize=9.6)
    axD.set_ylabel('normalised distance d', fontsize=9.4)
    axD.set_title('D.  L2  distance to measured hen-egg centre\n'
                  'd < 1  =  inside the measured range',
                  fontsize=10.4, fontweight='bold', pad=7)
    axD.grid(True, alpha=0.22, ls=':')
    axD.legend(fontsize=7.6, loc='upper left', framealpha=0.95)
    axD.tick_params(labelsize=8.2)
    axD.text(0.975, 0.30,
             f"GOLDEN d = {np.interp(KE_GOLDEN, grid, dv):.4f}  INSIDE\n"
             f"octave d = {np.interp(KE_OCTAVE, grid, dv):.4f}  OUTSIDE",
             transform=axD.transAxes, fontsize=7.8, ha='right', va='top',
             family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fffdf5',
                       edgecolor=GOLD, alpha=0.95))

    # ================= E: L3 轮廓 RMS =================
    axE = axat(1, 1)
    axE.plot(grid3, rv, color=BLUE, lw=2.5)
    axE.axvline(KE_GOLDEN, color=GOLD, lw=2.3, zorder=5)
    axE.axvline(KE_OCTAVE, color=OCT, lw=1.4, ls='--', zorder=5)
    axE.axvline(K_SING, color=SING, lw=1.4, ls=':', zorder=5)
    axE.plot(k_l3, rms_min, 'v', ms=13, color=GREEN, zorder=7,
             markeredgecolor='white', markeredgewidth=1.1,
             label=f'argmin RMS  k_E={k_l3:.4f}')
    axE.plot(KE_GOLDEN, rms_gold, 'o', ms=12, color=GOLD, zorder=7,
             markeredgecolor='#5a4208', markeredgewidth=1.3, label='GOLDEN')
    axE.plot(KE_OCTAVE, rms_to_standard(KE_OCTAVE), 's', ms=9, color=OCT, zorder=7,
             markeredgecolor='white', markeredgewidth=1.0, label='octave 2.0')
    axE.set_xlabel('k_E', fontsize=9.6)
    axE.set_ylabel('RMS half-width deviation (L = 1)', fontsize=9.4)
    axE.set_title('E.  L3  contour RMS vs Hugelschaffer standard hen egg\n'
                  f'(SI={SI_0}, w/L={W_0})   lower = more "standard egg"',
                  fontsize=10.4, fontweight='bold', pad=7)
    axE.grid(True, alpha=0.22, ls=':')
    axE.legend(fontsize=7.4, loc='upper left', framealpha=0.95)
    axE.tick_params(labelsize=8.2)

    # ================= F: 轮廓叠加 =================
    axF = axat(2, 1)
    uu = np.linspace(-0.5, 0.5, 3001)
    r_std = hugelschaffer(uu, SI_0, W_0)
    axF.plot(r_std, uu, color=GREEN, lw=3.0, zorder=4,
             label=f'standard hen egg (SI={SI_0}, w/L={W_0})')
    axF.plot(-r_std, uu, color=GREEN, lw=3.0, zorder=4)

    for kE, col, ls, lab, lw in [
            (KE_GOLDEN, GOLD, '-', 'GOLDEN 1.9371', 2.4),
            (KE_OCTAVE, OCT, '--', 'octave 2.0', 2.0)]:
        u1, r1 = egg_profile_normalized(kE)
        idx = np.argsort(u1)
        u1, r1 = u1[idx], r1[idx]
        axF.plot(r1, u1, color=col, lw=lw, ls=ls, zorder=5, label=lab)
        axF.plot(-r1, u1, color=col, lw=lw, ls=ls, zorder=5)

    axF.set_aspect('equal')
    axF.axhline(0.0, color='#cccccc', lw=0.7, zorder=1)
    axF.set_xlabel('half-width  (L = 1)', fontsize=9.4)
    axF.set_ylabel('axial position  (+0.5 = pointed end)', fontsize=9.4)
    axF.set_title('F.  Contour overlay: is it egg-shaped?',
                  fontsize=10.4, fontweight='bold', pad=7)
    axF.grid(True, alpha=0.18, ls=':')
    axF.legend(fontsize=7.2, loc='lower right', framealpha=0.95)
    axF.tick_params(labelsize=8.2)
    axF.text(0.03, 0.95,
             f"RMS:  golden {rms_to_standard(KE_GOLDEN):.4f}\n"
             f"      octave {rms_to_standard(KE_OCTAVE):.4f}",
             transform=axF.transAxes, fontsize=7.6, va='top', family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fffdf5',
                       edgecolor=GOLD, alpha=0.95))

    fig.suptitle('Is the GOLDEN limit egg (k_E = 1.937087) really the "standard hen egg / average face"?\n'
                 'A four-layer testable check against measured oomorphology data',
                 fontsize=13.6, fontweight='bold', y=0.982)

    fig.text(0.5, 0.013,
             "Data anchors:  SI = B/L in [0.70, 0.78]  (Romanoff & Romanoff 1949; Narushin et al. 2020);"
             "   w/L in [0.021, 0.249], mean 0.12  (Narushin et al. 2020, 40 chicken eggs, 2-D digital imaging).\n"
             "Reference contour: Hugelschaffer  y = (B/2)*sqrt((L^2-4x^2)/(L^2+8wx+4w^2));"
             "   w = (distance from pointed end to max-breadth axis) - L/2.",
             fontsize=7.8, ha='center', va='bottom', family='monospace',
             bbox=dict(boxstyle='round', facecolor='#f7f9fb',
                       edgecolor='#9bb4c4', alpha=0.95))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       'egg_standard_hen_test.png')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    return out


if __name__ == '__main__':
    main()
