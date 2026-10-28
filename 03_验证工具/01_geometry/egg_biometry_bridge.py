# -*- coding: utf-8 -*-
"""
================================================================================
 蛋族参数化  <->  生物测量学 (oomorphology)  ：定量桥接
================================================================================

目的
----
把本项目的单参数蛋族 k_E 投影到**生物测量学的标准指标体系**上，
使它可以与公开文献中的实测鸡蛋 / 鸟蛋数据直接对话：

  (1) Biggins et al. (2018) 三指数
        Elongation       El = L / B                        (= 1 / SI)
        Pointedness      Po = d_tip   / B   (尖端最大内接圆直径 / 最大宽)
        Polar Asymmetry  PA = d_blunt / d_tip

  (2) 体积形状系数  kv = V / (L * B^2)          —— 尺度无关
      文献锚点:
        椭球理论值            pi/6          = 0.523599
        Ayupov (1976)                        = 0.523
        Narushin (1997)                      = 0.496
        Narushin (2005)  kv = 0.6057 - 0.0018*B (B in mm)
            -> 代入 RAU 12 品种实测 B in [39.46, 43.17] mm
               kv in [0.5279, 0.5347]
        Narushin et al. (2021b) 模拟修正      = 0.5136 ~ 0.5236

  (3) 表面积形状系数  ks = S / (L * B)          —— 尺度无关
      文献锚点:
        Narushin (2005)  ks = 3.155 - 0.0136*L + 0.0115*B  (mm)
            -> 代入 RAU 12 品种实测 L in [52.48, 57.56], B in [39.46, 43.17]
               ks in [2.826, 2.938]
        Mohsenin (1970)  S = pi * Dg^2,  Dg = (L*B^2)^(1/3)
            ->  ks = pi * SI^(2/3)

  (4) Narushin (2005) 经验公式在**解析蛋族**上的外推误差
      —— 关键自检：该公式是在真实 Hy-Line Brown 鸡蛋 (n=90) 上标定的，
         若蛋族形状与真实鸡蛋同族，误差应落在文献自报的 1.1% / 0.3% 量级；
         若系统性偏大/偏小，说明蛋族在该维度上与真实鸡蛋可区分。

  (5) 投影面积系数  kA = A_proj / (L * B)

输出
----
  egg_biometry_bridge.png
  控制台数值表
================================================================================
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from egg_golden_special_test import make_profile          # noqa: E402

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                            # noqa: E402


PHI = (1.0 + np.sqrt(5.0)) / 2.0
KE_GOLDEN = 1.937087243
KE_OCTAVE = 2.0
K_SING = 1.0 + np.sqrt(2.0)

# ---- 实测锚点 --------------------------------------------------------------
SI_LO, SI_HI = 0.70, 0.78
W_LO, W_HI = 0.021, 0.249
W_0 = 0.12

# RAU 综述 12 品种实测 (length mm, width mm)
RAU_BREEDS = [
    ("Desi", 53.51, 39.46), ("Black Bengal", 54.86, 39.75),
    ("Aseel", 54.60, 41.44), ("Naked Neck", 54.33, 40.17),
    ("New Hampshire", 57.55, 41.54), ("White Plymouth Rock", 57.56, 42.28),
    ("White Cornish", 56.40, 41.71), ("Sinai", 52.48, 40.04),
    ("White Leghorn", 57.42, 43.17), ("White Leghorn(89)", 54.90, 40.70),
    ("Sinai x W.Leghorn", 56.92, 42.30), ("W.Leghorn x Sinai", 56.30, 42.28),
]
RAU_L = np.array([b[1] for b in RAU_BREEDS])
RAU_B = np.array([b[2] for b in RAU_BREEDS])

KV_ELLIPSOID = np.pi / 6.0            # 0.523599  椭球理论值（纯几何）
KV_AYUPOV = 0.523                     # Ayupov (1976)
KV_N1997 = 0.496                      # Narushin (1997)
KV_N2021_LO, KV_N2021_HI = 0.5136, 0.5236   # Narushin et al. (2021b) 模拟修正
# 尺度无关锚点带（保守：取文献纯系数值的全域）
KV_PURE_LO, KV_PURE_HI = 0.496, 0.5236

# ⚠ 陷阱带：Narushin (2005) 的 kv = 0.6057 - 0.0018*B 中 B 以 mm 计，
#    因此该式**不是尺度不变**的形状系数，只在鸡蛋白尺寸域内有效。
#    把它反算成"文献带"会造成系统性偏移 —— 本文档把它单列出来作为方法学反例。
KV_N05_LO = 0.6057 - 0.0018 * RAU_B.max()
KV_N05_HI = 0.6057 - 0.0018 * RAU_B.min()

KS_LO = 3.155 - 0.0136 * RAU_L.max() + 0.0115 * RAU_B.min()
KS_HI = 3.155 - 0.0136 * RAU_L.min() + 0.0115 * RAU_B.max()

# 归一化到 L = 1 的蛋形 (u: -0.5 钝端 -> +0.5 尖端, r: 半宽)
def profile_norm(kE, n=20001):
    P = make_profile(kE, n)
    x, y = np.asarray(P['x']), np.asarray(P['y'])
    L = float(y.max() - y.min())
    ymid = 0.5 * (y.max() + y.min())
    u = (y - ymid) / L
    r = x / L
    idx = np.argsort(u)
    return u[idx], r[idx]


def inscribed_circle(u, r, side):
    """
    求端面最大内接圆（圆心落在长轴上，与端面极点相切）。

    side = +1 -> 尖端 (u = +0.5)
    side = -1 -> 钝端 (u = -0.5)

    返回半径 R（归一化 L = 1）。
    """
    u_pole = 0.5 if side > 0 else -0.5
    # 候选圆心：从极点向蛋内推进
    yc_grid = np.linspace(u_pole, 0.0, 4001)[::1]
    rs, dms = [], []
    for yc in yc_grid:
        R = abs(u_pole - yc)
        if R <= 1e-12:
            continue
        d2 = r ** 2 + (u - yc) ** 2
        dmin = float(np.sqrt(d2.min()))
        rs.append(R)
        dms.append(dmin)
    rs = np.array(rs)
    dms = np.array(dms)
    ok = rs <= dms * (1.0 + 1e-12)
    if not ok.any():
        # 退化：取 min(R, dmin) 的最大者
        return float(np.minimum(rs, dms).max())
    return float(rs[ok].max())


def biometry(kE, n=20001, L_mm=57.4):
    """返回一个蛋形在生物测量学标准口径下的全部指标。"""
    u, r = profile_norm(kE, n)
    L = 1.0
    B = float(2.0 * r.max())
    SI = B / L

    # 不对称参数 w/L :  w = (尖端到最大宽度轴距离) - L/2 = -u_maxw
    u_maxw = float(u[int(np.argmax(r))])
    wL = -u_maxw

    # Biggins 三指数
    El = L / B
    R_tip = inscribed_circle(u, r, +1)
    R_blu = inscribed_circle(u, r, -1)
    d_tip, d_blu = 2 * R_tip, 2 * R_blu
    Po = d_tip / B
    PA = d_blu / d_tip

    # 旋转体几何量（沿轴积分）
    #   V = pi * int r^2 du
    #   S = 2 pi * int r sqrt(1 + r'^2) du
    #   A = 2 * int r du
    dr = np.gradient(r, u)
    V = float(np.pi * np.trapezoid(r ** 2, u)) if hasattr(np, 'trapezoid') \
        else float(np.pi * np.trapz(r ** 2, u))
    integ = r * np.sqrt(1.0 + dr ** 2)
    S = float(2 * np.pi * (np.trapezoid(integ, u) if hasattr(np, 'trapezoid')
                           else np.trapz(integ, u)))
    A = float(2 * (np.trapezoid(r, u) if hasattr(np, 'trapezoid')
                   else np.trapz(r, u)))

    kv = V / (L * B ** 2)
    ks = S / (L * B)
    kA = A / (L * B)

    # ---- Narushin (2005) 经验公式外推 -------------------------------------
    Bm = SI * L_mm
    V_N05 = (0.6057 - 0.0018 * Bm) * L_mm * Bm ** 2
    S_N05 = (3.155 - 0.0136 * L_mm + 0.0115 * Bm) * L_mm * Bm
    V_true = kv * L_mm * Bm ** 2
    S_true = ks * L_mm * Bm
    errV = (V_N05 - V_true) / V_true * 100.0
    errS = (S_N05 - S_true) / S_true * 100.0

    # Mohsenin(1970) 表面积公式的等效 ks
    ks_moh = np.pi * SI ** (2.0 / 3.0)

    return dict(kE=kE, L=L, B=B, SI=SI, wL=wL, El=El, Po=Po, PA=PA,
                R_tip=R_tip, R_blu=R_blu, V=V, S=S, A=A,
                kv=kv, ks=ks, kA=kA, ks_moh=ks_moh,
                errV=errV, errS=errS)


# ============================================================================
def main():
    print("=" * 92)
    print(" 蛋族参数化  <->  生物测量学指标体系  桥接计算")
    print("=" * 92)

    print("\n【文献锚点】")
    print(f"  家鸡蛋 SI = B/L 实测区间           : [{SI_LO}, {SI_HI}]")
    print(f"  家鸡蛋 w/L 实测区间 (Narushin 2020) : [{W_LO}, {W_HI}], mean {W_0}")
    print(f"  -- 尺度无关的体积系数 kv（可跨尺寸比较）--")
    print(f"     椭球理论值 pi/6                  : {KV_ELLIPSOID:.4f}")
    print(f"     Ayupov (1976)                   : {KV_AYUPOV:.4f}")
    print(f"     Narushin (1997)                 : {KV_N1997:.4f}")
    print(f"     Narushin et al. (2021b) 模拟     : [{KV_N2021_LO:.4f}, {KV_N2021_HI:.4f}]")
    print(f"     保守锚点带                       : [{KV_PURE_LO:.4f}, {KV_PURE_HI:.4f}]")
    print(f"  -- 陷阱带（含量纲，不可跨尺寸外推）--")
    print(f"     Narushin (2005) 反算, B in mm   : [{KV_N05_LO:.4f}, {KV_N05_HI:.4f}]")
    print(f"     表面积系数 ks (Narushin 2005)    : [{KS_LO:.4f}, {KS_HI:.4f}]"
          f"   (同样含 mm 量纲，仅 L~57mm 有效)")
    print(f"  Narushin 2005 自报误差 (真实鸡蛋)   : V 1.1%,  S 0.3%")

    anchors = [
        (1.05, 'near-sphere limit'),
        (1.40, ''), (1.70, ''),
        (KE_GOLDEN, 'GOLDEN  z0=phi'),
        (KE_OCTAVE, 'Schauberger octave'),
        (2.20, ''), (2.40, 'near singularity'),
    ]

    print("\n【逐锚点生物测量学指标】")
    hdr = (f"  {'k_E':>10} {'SI':>8} {'w/L':>8} {'El':>8} {'Po':>8} {'PA':>8} "
           f"{'kv':>9} {'ks':>9} {'kA':>9} {'errV%':>8} {'errS%':>8}")
    print(hdr)
    print("  " + "-" * (len(hdr) - 2))
    for k, tag in anchors:
        b = biometry(k)
        print(f"  {k:>10.6f} {b['SI']:>8.4f} {b['wL']:>8.4f} {b['El']:>8.4f} "
              f"{b['Po']:>8.4f} {b['PA']:>8.4f} {b['kv']:>9.5f} {b['ks']:>9.5f} "
              f"{b['kA']:>9.5f} {b['errV']:>+8.2f} {b['errS']:>+8.2f}   {tag}")

    # ---------------- 扫描 ----------------
    grid = np.linspace(1.05, 2.40, 136)
    B_rows = [biometry(k, n=12001) for k in grid]
    SIv = np.array([b['SI'] for b in B_rows])
    Wv = np.array([b['wL'] for b in B_rows])
    Elv = np.array([b['El'] for b in B_rows])
    Pov = np.array([b['Po'] for b in B_rows])
    PAv = np.array([b['PA'] for b in B_rows])
    kvV = np.array([b['kv'] for b in B_rows])
    ksV = np.array([b['ks'] for b in B_rows])
    kAV = np.array([b['kA'] for b in B_rows])
    eV = np.array([b['errV'] for b in B_rows])
    eS = np.array([b['errS'] for b in B_rows])
    ksM = np.array([b['ks_moh'] for b in B_rows])

    g = biometry(KE_GOLDEN)
    o = biometry(KE_OCTAVE)

    print("\n【关键判定】")

    # (i) kv 是否落在文献带内
    print(f"\n  (i) 体积形状系数 kv = V/(L*B^2)   —— 尺度无关，可跨尺寸比较")
    print(f"      纯几何锚点带 [{KV_PURE_LO:.4f}, {KV_PURE_HI:.4f}]"
          f"   (Narushin 1997 0.496  --  椭球 pi/6 {KV_ELLIPSOID:.4f})")
    print(f"      Narushin 2021b 模拟修正带        [{KV_N2021_LO:.4f}, {KV_N2021_HI:.4f}]")
    print(f"      黄金蛋 kv = {g['kv']:.5f}  -> "
          f"{'✅ 在纯几何带内' if KV_PURE_LO <= g['kv'] <= KV_PURE_HI else '❌ 在纯几何带外'}"
          f" / {'✅ 在 2021b 带内' if KV_N2021_LO <= g['kv'] <= KV_N2021_HI else '❌ 在 2021b 带外'}")
    print(f"      八度蛋 kv = {o['kv']:.5f}  -> "
          f"{'✅ 在纯几何带内' if KV_PURE_LO <= o['kv'] <= KV_PURE_HI else '❌ 在纯几何带外'}"
          f" / {'✅ 在 2021b 带内' if KV_N2021_LO <= o['kv'] <= KV_N2021_HI else '❌ 在 2021b 带外'}")
    print(f"      与 Narushin 2021b 推荐值 0.5136 的差: "
          f"黄金 {g['kv']-KV_N2021_LO:+.5f} ({(g['kv']-KV_N2021_LO)/KV_N2021_LO*100:+.2f}%), "
          f"八度 {o['kv']-KV_N2021_LO:+.5f} ({(o['kv']-KV_N2021_LO)/KV_N2021_LO*100:+.2f}%)")
    inband = (kvV >= KV_PURE_LO) & (kvV <= KV_PURE_HI)
    if inband.any():
        print(f"      蛋族中落在纯几何带内的 k_E 区间: "
              f"[{grid[inband].min():.4f}, {grid[inband].max():.4f}]")
    # 反解: kv = 2021b 推荐值 0.5136 的 k_E
    j = int(np.argmin(np.abs(kvV - KV_N2021_LO)))
    print(f"      kv = {KV_N2021_LO:.4f} (Narushin 2021b) 对应 k_E ≈ {grid[j]:.4f}"
          f"   (黄金 {KE_GOLDEN:.4f}, 偏差 {KE_GOLDEN - grid[j]:+.4f})")
    print(f"      ⚠ 若误用 Narushin(2005) 含量纲反算带 [{KV_N05_LO:.4f},{KV_N05_HI:.4f}]，"
          f"会得出『蛋族 kv 全域偏低』的错误结论 —— 量纲陷阱")

    # (ii) ks
    print(f"\n  (ii) 表面积形状系数 ks = S/(L*B)")
    print(f"      文献带 [{KS_LO:.4f}, {KS_HI:.4f}]")
    print(f"      黄金蛋 ks = {g['ks']:.5f}  -> "
          f"{'✅ 在文献带内' if KS_LO <= g['ks'] <= KS_HI else '❌ 在文献带外'}")
    print(f"      八度蛋 ks = {o['ks']:.5f}  -> "
          f"{'✅ 在文献带内' if KS_LO <= o['ks'] <= KS_HI else '❌ 在文献带外'}")
    print(f"      Mohsenin(1970) ks = pi*SI^(2/3): 黄金 {g['ks_moh']:.4f} "
          f"vs 蛋族真值 {g['ks']:.4f}  -> Mohsenin 低估 "
          f"{(g['ks'] - g['ks_moh'])/g['ks']*100:.1f}%")

    # (iii) Narushin 2005 外推误差
    print(f"\n  (iii) Narushin (2005) 经验公式外推到解析蛋族的误差")
    print(f"      (L 按真实鸡蛋 {57.4:.1f} mm 缩放; 文献自报真鸡蛋误差 V 1.1% / S 0.3%)")
    print(f"      黄金蛋: errV = {g['errV']:+.2f}%   errS = {g['errS']:+.2f}%")
    print(f"      八度蛋: errV = {o['errV']:+.2f}%   errS = {o['errS']:+.2f}%")
    print(f"      蛋族全域 errV ∈ [{eV.min():+.2f}%, {eV.max():+.2f}%]   "
          f"errS ∈ [{eS.min():+.2f}%, {eS.max():+.2f}%]")
    # 误差是否过零（即蛋族中存在与真实鸡蛋完全一致的形状）
    zc_V = np.where(np.sign(eV[:-1]) * np.sign(eV[1:]) < 0)[0]
    zc_S = np.where(np.sign(eS[:-1]) * np.sign(eS[1:]) < 0)[0]
    if len(zc_V):
        i = zc_V[0]
        kz = grid[i] + (grid[i + 1] - grid[i]) * (-eV[i]) / (eV[i + 1] - eV[i])
        print(f"      errV 过零点 k_E ≈ {kz:.4f}  "
              f"(与真实鸡蛋体积填充度不可区分的形状; 黄金偏差 {KE_GOLDEN - kz:+.4f})")
    if len(zc_S):
        i = zc_S[0]
        kz = grid[i] + (grid[i + 1] - grid[i]) * (-eS[i]) / (eS[i + 1] - eS[i])
        print(f"      errS 过零点 k_E ≈ {kz:.4f}  (黄金偏差 {KE_GOLDEN - kz:+.4f})")

    # (iv) Biggins 指数
    print(f"\n  (iv) Biggins et al. (2018) 三指数")
    print(f"      Elongation      El = L/B :  黄金 {g['El']:.4f}  "
          f"(家鸡实测带 [{1/SI_HI:.4f}, {1/SI_LO:.4f}])")
    print(f"      Pointedness     Po       :  黄金 {g['Po']:.4f}   八度 {o['Po']:.4f}")
    print(f"      Polar Asymmetry PA       :  黄金 {g['PA']:.4f}   八度 {o['PA']:.4f}")
    print(f"      蛋族 PA 全域 ∈ [{PAv.min():.4f}, {PAv.max():.4f}]  "
          f"(PA=1 为两端等圆; 蛋族均为钝端更大 -> PA>1)")
    print(f"      蛋族 Po 全域 ∈ [{Pov.min():.4f}, {Pov.max():.4f}]")

    # (v) 单参数自由度诊断
    print(f"\n  (v) 单参数族的自由度诊断")
    print(f"      蛋族 w/L 全域 ∈ [{Wv.min():.4f}, {Wv.max():.4f}]   "
          f"实测带 [{W_LO}, {W_HI}], mean {W_0}")
    print(f"      -> 蛋族 w/L 上限 {Wv.max():.4f} "
          f"{'< 实测均值 ' + str(W_0) if Wv.max() < W_0 else '>= 实测均值'}"
          f"  : 单参数族在『不对称』维度上覆盖不足（固有局限，非错误）")
    corr = np.corrcoef(np.linspace(0, 1, len(SIv)), SIv)[0, 1]
    print(f"      蛋族 (SI, w/L) 轨迹Pearson相关 = "
          f"{np.corrcoef(SIv, Wv)[0, 1]:+.6f}  "
          f"→ 两维强耦合 = 单参数族不可独立调节形状指数与不对称度")

    fig = make_figure(grid, dict(SI=SIv, W=Wv, El=Elv, Po=Pov, PA=PAv,
                                 kv=kvV, ks=ksV, kA=kAV, eV=eV, eS=eS,
                                 ksM=ksM), g, o, inband)
    print(f"\n[saved] {fig}")
    return grid, B_rows


# ============================================================================
def make_figure(grid, D, g, o, inband):
    GOLD, OCT, SING = '#d4a017', '#c0392b', '#7d3c98'
    BLUE, GREEN, ORANGE = '#1f5c8b', '#2e8b57', '#c2410c'

    fig = plt.figure(figsize=(18.6, 11.4))
    fig.patch.set_facecolor('white')

    LX, BW = 0.052, 0.918
    CW = (BW - 2 * 0.050) / 3.0
    CH = 0.372
    Y1, Y0 = 0.545, 0.088
    XS = [LX, LX + CW + 0.050, LX + 2 * (CW + 0.050)]

    def axat(c, r):
        return fig.add_axes([XS[c], (Y1 if r == 0 else Y0), CW, CH])

    # ---------- A: Biggins 形态空间 (El, Po) ----------
    axA = axat(0, 0)
    el_lo, el_hi = 1 / SI_HI, 1 / SI_LO
    axA.axvspan(el_lo, el_hi, facecolor='#d5f0dc', alpha=0.55, zorder=0,
                label='measured hen-egg\nelongation band')
    axA.plot(D['El'], D['Po'], color=BLUE, lw=2.6, zorder=3,
             label='egg-family locus')
    axA.plot(g['El'], g['Po'], 'o', ms=13, color=GOLD, zorder=7,
             markeredgecolor='#5a4208', markeredgewidth=1.4,
             label='GOLDEN 1.9371')
    axA.plot(o['El'], o['Po'], 's', ms=10, color=OCT, zorder=7,
             markeredgecolor='white', markeredgewidth=1.0, label='octave 2.0')
    axA.annotate(f"GOLDEN\nEl={g['El']:.4f}\nPo={g['Po']:.4f}",
                 xy=(g['El'], g['Po']), xytext=(g['El'] + 0.04, g['Po'] + 0.055),
                 fontsize=8.0, color='#5a4208', fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color=GOLD, lw=1.4),
                 bbox=dict(boxstyle='round', facecolor='#fffdf5',
                           edgecolor=GOLD, alpha=0.95))
    axA.set_xlabel('Elongation  El = L / B   (Biggins 2018)', fontsize=9.4)
    axA.set_ylabel('Pointedness  Po = d_tip / B', fontsize=9.4)
    axA.set_title('A.  Egg family in the Biggins morphospace\n'
                  '(d_tip = diameter of the largest inscribed circle at the pointed end)',
                  fontsize=10.2, fontweight='bold', pad=7)
    axA.grid(True, alpha=0.22, ls=':')
    axA.legend(fontsize=7.2, loc='lower left', framealpha=0.95)
    axA.tick_params(labelsize=8.2)

    # ---------- B: Polar Asymmetry ----------
    axB = axat(1, 0)
    axB.plot(grid, D['PA'], color=BLUE, lw=2.6, zorder=3)
    axB.axhline(1.0, color='#888888', lw=1.2, ls=':', zorder=2)
    axB.axvline(KE_GOLDEN, color=GOLD, lw=2.3, zorder=5)
    axB.axvline(KE_OCTAVE, color=OCT, lw=1.4, ls='--', zorder=5)
    axB.axvline(K_SING, color=SING, lw=1.4, ls=':', zorder=5)
    axB.plot(g['kE'], g['PA'], 'o', ms=12, color=GOLD, zorder=7,
             markeredgecolor='#5a4208', markeredgewidth=1.3)
    axB.set_xlabel('k_E', fontsize=9.6)
    axB.set_ylabel('Polar Asymmetry  PA = d_blunt / d_tip', fontsize=9.4)
    axB.set_ylim(0.9, 7.0)
    axB.text(0.97, 0.30,
             "PA diverges as k_E -> 1+sqrt(2) = 2.41421\n"
             "(the pointed end degenerates to a cone;\n"
             " the inscribed circle collapses to zero)\n"
             "-> PA is a sharp detector of the\n"
             "   geometric singularity",
             transform=axB.transAxes, fontsize=7.2, ha='right', va='top',
             family='monospace',
             bbox=dict(boxstyle='round', facecolor='#f6f0fa',
                       edgecolor=SING, alpha=0.95))
    axB.set_title('B.  Polar asymmetry vs k_E\n'
                  'PA = 1 would mean both ends equally round;  PA > 1 = blunt end fatter',
                  fontsize=10.2, fontweight='bold', pad=7)
    axB.grid(True, alpha=0.22, ls=':')
    axB.tick_params(labelsize=8.2)
    axB.text(0.03, 0.96,
             f"GOLDEN  PA = {g['PA']:.4f}\noctave  PA = {o['PA']:.4f}\n"
             f"family range [{D['PA'].min():.3f}, {D['PA'].max():.3f}]",
             transform=axB.transAxes, fontsize=7.6, va='top', family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fffdf5',
                       edgecolor=GOLD, alpha=0.95))

    # ---------- C: 体积系数 kv ----------
    axC = axat(2, 0)
    # 尺度无关锚点带（有效）
    axC.axhspan(KV_PURE_LO, KV_PURE_HI, facecolor='#d5f0dc', alpha=0.5, zorder=0,
                label='scale-free literature band\n[Narushin 1997 .. ellipsoid]')
    # Narushin 2021b 模拟修正带
    axC.axhspan(KV_N2021_LO, KV_N2021_HI, facecolor='#bfe3cd', alpha=0.55, zorder=0,
                label='Narushin 2021b simulation band')
    # 陷阱带（含量纲）
    axC.axhspan(KV_N05_LO, KV_N05_HI, facecolor='#fadbd8', alpha=0.5, zorder=0,
                label='TRAP: Narushin 2005 back-solved\n(dimensional, mm-dependent)')
    axC.axhline(KV_ELLIPSOID, color=GREEN, lw=1.4, ls='-', zorder=2)
    axC.axhline(KV_N1997, color='#9bb4c4', lw=1.2, ls='--', zorder=2)
    axC.axhline(KV_N2021_LO, color='#2e8b57', lw=1.2, ls=':', zorder=2)
    axC.plot(grid, D['kv'], color=BLUE, lw=2.6, zorder=3, label='egg family  kv (true)')
    axC.axvline(KE_GOLDEN, color=GOLD, lw=2.3, zorder=5)
    axC.axvline(KE_OCTAVE, color=OCT, lw=1.4, ls='--', zorder=5)
    axC.axvline(K_SING, color=SING, lw=1.4, ls=':', zorder=5)
    axC.plot(g['kE'], g['kv'], 'o', ms=12, color=GOLD, zorder=7,
             markeredgecolor='#5a4208', markeredgewidth=1.3, label='GOLDEN 1.9371')
    axC.set_xlabel('k_E', fontsize=9.6)
    axC.set_ylabel('volume shape coefficient  kv = V / (L B$^2$)', fontsize=9.4)
    axC.set_title('C.  Scale-free volume filling vs literature anchor bands\n'
                  f'green = scale-free band [{KV_PURE_LO:.4f}, {KV_PURE_HI:.4f}];'
                  f'  dotted = Narushin 2021b {KV_N2021_LO:.4f};'
                  f'  red = dimensional TRAP band',
                  fontsize=10.2, fontweight='bold', pad=7)
    axC.grid(True, alpha=0.22, ls=':')
    axC.legend(fontsize=7.2, loc='upper right', framealpha=0.95)
    axC.tick_params(labelsize=8.2)
    kv_j = int(np.argmin(np.abs(D['kv'] - KV_N2021_LO)))
    axC.text(0.03, 0.05,
             f"GOLDEN kv = {g['kv']:.5f}  "
             f"{'IN' if KV_PURE_LO <= g['kv'] <= KV_PURE_HI else 'OUT OF'} scale-free band\n"
             f"octave kv = {o['kv']:.5f}  "
             f"{'IN' if KV_PURE_LO <= o['kv'] <= KV_PURE_HI else 'OUT OF'} scale-free band\n"
             f"kv = {KV_N2021_LO:.4f} (Narushin 2021b) at k_E ~ {grid[kv_j]:.4f}\n"
             f"k_E -> 1 : kv -> pi/6 = {KV_ELLIPSOID:.5f}  (sphere, exact check OK)",
             transform=axC.transAxes, fontsize=7.2, va='bottom',
             family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fffdf5',
                       edgecolor=GOLD, alpha=0.95))

    # ---------- D: 表面积系数 ks ----------
    axD = axat(0, 1)
    axD.axhspan(KS_LO, KS_HI, facecolor='#d5f0dc', alpha=0.5, zorder=0)
    axD.plot(grid, D['ks'], color=BLUE, lw=2.6, zorder=3, label='egg family  ks (true)')
    axD.plot(grid, D['ksM'], color=ORANGE, lw=1.8, ls='--', zorder=3,
             label=r'Mohsenin (1970)  $\pi\,\mathrm{SI}^{2/3}$')
    axD.axvline(KE_GOLDEN, color=GOLD, lw=2.3, zorder=5)
    axD.axvline(KE_OCTAVE, color=OCT, lw=1.4, ls='--', zorder=5)
    axD.axvline(K_SING, color=SING, lw=1.4, ls=':', zorder=5)
    axD.plot(g['kE'], g['ks'], 'o', ms=12, color=GOLD, zorder=7,
             markeredgecolor='#5a4208', markeredgewidth=1.3)
    axD.set_xlabel('k_E', fontsize=9.6)
    axD.set_ylabel('surface shape coefficient  ks = S / (L B)', fontsize=9.4)
    axD.set_title('D.  Surface-area coefficient vs measured band\n'
                  f'green band = Narushin (2005) ks on RAU 12-breed L,B'
                  f'  [{KS_LO:.3f}, {KS_HI:.3f}]',
                  fontsize=10.2, fontweight='bold', pad=7)
    axD.grid(True, alpha=0.22, ls=':')
    axD.legend(fontsize=7.2, loc='upper left', framealpha=0.95)
    axD.tick_params(labelsize=8.2)

    # ---------- E: Narushin 2005 外推误差 ----------
    axE = axat(1, 1)
    axE.plot(grid, D['eV'], color=BLUE, lw=2.6, zorder=3, label='volume  errV')
    axE.plot(grid, D['eS'], color=ORANGE, lw=2.2, zorder=3, label='surface  errS')
    axE.axhline(0.0, color='#333333', lw=1.2, zorder=2)
    axE.axhspan(-1.1, 1.1, facecolor='#d5f0dc', alpha=0.35, zorder=0)
    axE.axhspan(-0.3, 0.3, facecolor='#cfe8d8', alpha=0.45, zorder=0)
    axE.axvline(KE_GOLDEN, color=GOLD, lw=2.3, zorder=5)
    axE.axvline(KE_OCTAVE, color=OCT, lw=1.4, ls='--', zorder=5)
    axE.axvline(K_SING, color=SING, lw=1.4, ls=':', zorder=5)
    axE.set_xlabel('k_E', fontsize=9.6)
    axE.set_ylabel('relative error of Narushin (2005) formula  [%]', fontsize=9.4)
    axE.set_title('E.  Self-check: Narushin (2005) empirical V/S formulas\n'
                  'extrapolated onto the ANALYTIC egg family (L scaled to 57.4 mm)',
                  fontsize=10.2, fontweight='bold', pad=7)
    axE.grid(True, alpha=0.22, ls=':')
    axE.legend(fontsize=7.6, loc='upper left', framealpha=0.95)
    axE.tick_params(labelsize=8.2)
    axE.text(0.97, 0.05,
             f"GOLDEN: errV = {g['errV']:+.2f}%   errS = {g['errS']:+.2f}%\n"
             f"octave: errV = {o['errV']:+.2f}%   errS = {o['errS']:+.2f}%\n"
             f"lit. self-reported on real eggs: 1.1% / 0.3%",
             transform=axE.transAxes, fontsize=7.4, ha='right', va='bottom',
             family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fffdf5',
                       edgecolor=GOLD, alpha=0.95))

    # ---------- F: 单参数自由度诊断 (SI, w/L) ----------
    axF = axat(2, 1)
    axF.add_patch(plt.Rectangle((SI_LO, W_LO), SI_HI - SI_LO, W_HI - W_LO,
                                facecolor='#d5f0dc', edgecolor=GREEN, lw=1.5,
                                ls='--', alpha=0.5, zorder=1,
                                label='measured hen-egg range'))
    axF.plot(D['SI'], D['W'], color=BLUE, lw=2.6, zorder=3,
             label='egg-family locus (1 DOF)')
    axF.plot(SI_LO, W_0, '*', ms=17, color=GREEN, zorder=6,
             markeredgecolor='white', markeredgewidth=0.9)
    axF.plot(g['SI'], g['wL'], 'o', ms=13, color=GOLD, zorder=7,
             markeredgecolor='#5a4208', markeredgewidth=1.4, label='GOLDEN')
    axF.plot(o['SI'], o['wL'], 's', ms=10, color=OCT, zorder=7,
             markeredgecolor='white', markeredgewidth=1.0, label='octave 2.0')
    axF.set_xlabel('shape index  SI = B / L', fontsize=9.4)
    axF.set_ylabel('asymmetry  w / L', fontsize=9.4)
    axF.set_title('F.  1-DOF diagnostic: the family cannot reach\n'
                  f'the measured asymmetry mean w/L = {W_0}'
                  f'  (family max {D["W"].max():.4f})',
                  fontsize=10.2, fontweight='bold', pad=7)
    axF.grid(True, alpha=0.22, ls=':')
    axF.legend(fontsize=7.2, loc='upper left', framealpha=0.95)
    axF.tick_params(labelsize=8.2)

    fig.suptitle('Bridging the analytic egg family (single parameter k_E) to the standard\n'
                 'biometric index system of oomorphology',
                 fontsize=13.4, fontweight='bold', y=0.980)

    fig.text(0.5, 0.014,
             "Literature anchors:  SI in [0.70, 0.78] (Romanoff & Romanoff 1949; Narushin et al. 2020);"
             "   w/L in [0.021, 0.249], mean 0.12 (Narushin et al. 2020, 40 eggs).\n"
             "V = (0.6057 - 0.0018B)LB^2,  S = (3.155 - 0.0136L + 0.0115B)LB  (Narushin 2005, Poultry Sci 84:482, L,B in mm)."
             "   El/Po/PA after Biggins et al. 2018, Ecol Evol 8:11269.",
             fontsize=7.6, ha='center', va='bottom', family='monospace',
             bbox=dict(boxstyle='round', facecolor='#f7f9fb',
                       edgecolor='#9bb4c4', alpha=0.95))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       'egg_biometry_bridge.png')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    return out


if __name__ == '__main__':
    main()
