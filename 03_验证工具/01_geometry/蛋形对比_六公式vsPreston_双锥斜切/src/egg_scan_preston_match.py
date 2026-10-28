# -*- coding: utf-8 -*-
"""
egg_scan_preston_match.py -- 扫「斜切超双曲锥」的二维参数，找最吻合 Preston 特征曲线的锥切蛋
================================================================================
做什么
------
「斜切超双曲锥」产生的截面蛋形，由两个自由参数决定：
    α  = 切割平面与锥轴的夹角（deg）
    z0 = 切割平面在轴上的截距
黄金极限蛋只是 (α, z0) = (31.7174744°, φ) 这【一个点】。
本脚本把二维参数面扫一遍，回答：

    ① 锥切蛋族里，谁最像 Preston 的某条特征曲线？比黄金蛋好多少？
    ② 哪些 Preston 曲线【结构上不可达】？给出证据而不是嘴说。

目标曲线（全部有文献出处，见 TARGETS 的 src 字段）
--------------------------------------------------
    T1  黄金蛋的 Preston 四参数拟合（本项目，Eq.6 通用式）
    T2  纯不对称蛋 c1-only      —— Preston 1953 Eq.(6b)：y=sinθ, x=b·cosθ·(1+c1·sinθ)
    T3  纯双锥蛋   c2-only      —— Preston 1953 Eq.(6c)：y=sinθ, x=b·cosθ·(1+c2·sin²θ)
                                   （Preston 原话：用于「两端 virtually alike」的蛋）
    T4  梨形极端蛋（murre 型）  —— Preston：「murres 通常被认为拥有最极端形式的蛋」

误差定义
--------
沿用 Preston 自己的口径：长轴统一为 1，沿长度方向比较【半宽之差】。
    res(v) = U_cand(v) − U_target(v)
    err    = max|res|          （Preston 1953 表 5 / Biggins 2018 图 3 用的就是这个）

★ B 的处理：目标曲线的 B（赤道半宽）不固定，而是【解析最优】
    U_t(v) = (B/2)·f(v),  f(v) = √(1−v²)·(1+c1v+c2v²+c3v³)
    B* = 2·Σ(f·U_cand)/Σ(f²)      （线性最小二乘，B 只缩放横向）
  这样比的是【形状】，不受横向缩放干扰。

产物：data/egg_scan_preston_match.json + figs/egg_scan_preston_match.png
"""
import json
import os
import sys

import numpy as np

# ---------------------------------------------------------------- 路径
HERE = os.path.dirname(os.path.abspath(__file__))
ARCH = os.path.dirname(HERE)
# ★ src/ 必须排在【最前】（否则 import 会抓到别处的副本）；上级目录用 append
sys.path.insert(0, HERE)
sys.path.append(os.path.dirname(ARCH))

from egg_six_vs_preston import (  # noqa: E402
    polar_branches, norm_curve, right_half_profile,
)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

PHI = (1.0 + np.sqrt(5.0)) / 2.0
AL_GOLD = 31.71747441146101          # 黄金蛋切割角
Z0_GOLD = PHI                        # 黄金蛋切割高度
AREA = os.path.dirname(ARCH)         # 01_geometry
OUT_JSON = os.path.join(ARCH, "data", "egg_scan_preston_match.json")
OUT_PNG = os.path.join(ARCH, "figs", "egg_scan_preston_match.png")

VG = np.linspace(-0.995, 0.995, 2000)      # 公共比较网格（v = 2y，长轴 = 1）


# =====================================================================
# 1. 锥切蛋：自由 (α, z0)
# =====================================================================
class EP(object):
    """直接给 α 与 z0 的最小参数对象——polar_branches 只用到这三个属性。"""

    def __init__(self, alpha_deg, z0):
        self.alpha_deg = float(alpha_deg)
        self.z0 = float(z0)
        self.a = np.deg2rad(self.alpha_deg)
        self.sin_a = float(np.sin(self.a))
        self.cos_a = float(np.cos(self.a))


def cut_curve(alpha_deg, z0, n=8000):
    """斜切超双曲锥的交线（取有界的 r⁻ 分支）"""
    ep = EP(alpha_deg, z0)
    phi = np.linspace(0.0, 2.0 * np.pi, n)
    _r_plus, r_minus, _K = polar_branches(phi, ep)
    return r_minus * np.sin(phi), r_minus * np.cos(phi)


def cut_profile(alpha_deg, z0, nb=2000, n=8000):
    """
    锥切蛋 → 归一化（长轴=1）→ 右半 profile (V, U)。
    ★ 三道闸门，任一不过一律返回 None（防止"退化曲线"混进最优解）：
      ① 锥切方程处处有解：z0² − 4c/K ≥ 0 必须【全部】φ 成立。
         否则 polar_branches 会把 sq 钳位到 0 ⇒ 得到的是【假的】闭合曲线
         （本轮实测：不设此闸门时，最优解会跑到 α≈60°、z0≈2.7 的细长椭圆上）。
      ② 曲线闭合。
      ③ 两端收敛（真·蛋形，不是切断的弧）。
    """
    ep = EP(alpha_deg, z0)
    phi = np.linspace(0.0, 2.0 * np.pi, n)
    _r_plus, r_minus, K = polar_branches(phi, ep)
    c = np.cos(phi) * ep.sin_a
    frac_ok = float(np.mean(ep.z0 ** 2 - 4.0 * c / K >= 0.0))
    if frac_ok < 0.999:
        return None
    x, y = r_minus * np.sin(phi), r_minus * np.cos(phi)
    if not np.all(np.isfinite(x)):
        return None
    span = max(float(np.ptp(x)), float(np.ptp(y)))
    if np.hypot(x[0] - x[-1], y[0] - y[-1]) > 1e-5 * span:
        return None
    X, Y = norm_curve(x, y)
    V, U = right_half_profile(X, Y, nb)
    if len(V) < nb * 0.6:
        return None
    umax = float(np.nanmax(U))
    if not (U[0] < 0.06 * umax and U[-1] < 0.06 * umax):
        return None
    return V, U, umax


# =====================================================================
# 2. Preston 目标形状
# =====================================================================
def preston_f(v, c1, c2, c3):
    """f(v) = √(1−v²)·(1 + c1v + c2v² + c3v³)，与 B 无关的部分"""
    return np.sqrt(np.maximum(0.0, 1.0 - v ** 2)) * (1.0 + c1 * v + c2 * v ** 2 + c3 * v ** 3)


def preston_kappa_ratio(c1, c2, c3):
    """端点曲率比 = κ(v=+1)/κ(v=−1)，解析式（见 preston_profile 的 k_top/k_bot）"""
    a = 1.0 + c1 + c2 + c3
    b = 1.0 - c1 + c2 - c3
    if abs(a) < 1e-12 or abs(b) < 1e-12:
        return np.nan
    return (b / a) ** 2


def match(cand, c1, c2, c3, B_fixed=None):
    """
    cand = (V, U, umax)；返回该候选对目标形状 (c1,c2,c3) 的拟合误差。
    两种朝向（钝端在上/在下）都试，取优——朝向属于约定，不属于形状。

    ★ B_fixed 给定时 = 【主口径】：B 用 Preston 自己的参数，
      两条曲线在「长轴=1」下直接比半宽 ⇒ 这是真正的【曲线重合度】。
    ★ B_fixed 为 None 时 = 辅助口径：B 由线性最小二乘解析给出，
      等于允许横向缩放 ⇒ 只反映【去尺度的形状相似度】。
      ⚠️ 这个口径单独用会误导（优化器可以把目标整体缩小去凑细长椭圆），
         只在主口径基础上作为参考，并同时报告 B*/B_ref。
    """
    V, U, umax = cand
    best = None
    for flip in (False, True):
        Ut = U[::-1] if flip else U
        Uc = np.interp(VG, V, Ut)
        f = preston_f(VG, c1, c2, c3)
        if B_fixed is None:
            den = float(np.dot(f, f))
            if den <= 0:
                continue
            B = 2.0 * float(np.dot(f, Uc)) / den
        else:
            B = float(B_fixed)
        res = Uc - 0.5 * B * f
        emax = float(np.max(np.abs(res)))
        erms = float(np.sqrt(np.mean(res ** 2)))
        rel = emax / umax
        if best is None or emax < best["err_max"]:
            best = dict(flip=bool(flip), B=B, err_max=emax, err_rms=erms, rel_max=rel,
                        SI_target=2.0 * float(np.max(0.5 * B * f)), SI_cand=2.0 * umax)
    return best


def B_for_SI(c1, c2, c3, si_norm):
    """
    求使目标曲线形状指数恰为 si_norm 的 B。
    形状指数 SI = 2·max(半宽)/长轴 = B·max(f)（长轴已 = 1）⇒ B = si_norm / max(f)。
    ★ 为什么统一 SI：Preston 族有 4 个自由度 (c1,c2,c3,B)，锥切蛋只有 2 个 (α,z0)。
      固定 SI 等于先消掉「胖瘦」这 1 个自由度，剩下比的是【纯形状】——
      否则优化器会靠缩小目标去凑一条细长椭圆（本轮实测过的退化解）。
    """
    v = np.linspace(-1.0, 1.0, 200001)
    fmax = float(np.max(preston_f(v, c1, c2, c3)))
    return si_norm / fmax


# =====================================================================
# 3. 扫描
# =====================================================================
def scan_grid(c1, c2, c3, B_fixed, al_lo=8.0, al_hi=62.0, n_al=82,
              z_lo=1.03, z_hi=2.60, n_z=80, nb=420):
    """二维粗扫 → (AL, Z, E)：E[i,j] = 该 (α, z0) 点的 err_max"""
    AL = np.linspace(al_lo, al_hi, n_al)
    Z = np.linspace(z_lo, z_hi, n_z)
    E = np.full((n_z, n_al), np.nan)
    for i, z0 in enumerate(Z):
        for j, al in enumerate(AL):
            cand = cut_profile(al, z0, nb=nb, n=4000)
            if cand is None:
                continue
            r = match(cand, c1, c2, c3, B_fixed=B_fixed)
            if r is not None:
                E[i, j] = r["err_max"]
    return AL, Z, E


def refine(al0, z0_0, c1, c2, c3, B_fixed, nb=2000):
    """在粗扫最优附近做局部细化（坐标下降）"""
    al, z0 = float(al0), float(z0_0)
    step_al, step_z = 1.0, 0.04
    cur = cut_profile(al, z0, nb=nb, n=12000)
    best_r = match(cur, c1, c2, c3, B_fixed=B_fixed) if cur is not None else None
    if best_r is None:
        return al, z0, None
    best_e = best_r["err_max"]
    for _ in range(60):
        improved = False
        for da, dz in ((step_al, 0), (-step_al, 0), (0, step_z), (0, -step_z)):
            a2, z2 = al + da, z0 + dz
            if not (4.0 < a2 < 80.0 and 1.02 < z2 < 4.0):
                continue
            cd = cut_profile(a2, z2, nb=nb, n=12000)
            if cd is None:
                continue
            r = match(cd, c1, c2, c3, B_fixed=B_fixed)
            if r is not None and r["err_max"] < best_e:
                al, z0, best_e, best_r = a2, z2, r["err_max"], r
                improved = True
        if not improved:
            step_al *= 0.5
            step_z *= 0.5
            if step_al < 1e-5 and step_z < 1e-6:
                break
    return al, z0, best_r


# =====================================================================
# 4. 目标清单（文献出处写死在 src 字段）
# =====================================================================
def scan_SI(al_lo=8.0, al_hi=62.0, n_al=45, z_lo=1.03, z_hi=2.60, n_z=44, nb=420):
    """候选族的形状指数地图：S[i,j] = SI(α_j, z0_i)（无效点 = NaN）"""
    AL = np.linspace(al_lo, al_hi, n_al)
    Z = np.linspace(z_lo, z_hi, n_z)
    S = np.full((n_z, n_al), np.nan)
    for i, z0 in enumerate(Z):
        for j, al in enumerate(AL):
            c = cut_profile(al, z0, nb=nb, n=4000)
            if c is not None:
                S[i, j] = 2.0 * c[2]
    return AL, Z, S


SI_NORM = 0.72   # 统一形状指数：先消掉「胖瘦」这 1 个自由度，再比纯形状

TARGETS = [
    dict(key="T1", name="T1 黄金蛋的 Preston 四参数拟合",
         c1=-0.08649647372092618, c2=-0.044043136861146304,
         c3=-0.020570303794540883, B_ref=0.7142312424652049,
         src="本项目：对黄金极限蛋做线性化最小二乘（Preston 1953 Eq.6 通用式，四参数全用）"),
    dict(key="T2a", name="T2a 纯不对称蛋 c1 = −0.10",
         c1=-0.10, c2=0.0, c3=0.0, B_ref=None,
         src="Preston 1953 Eq.(6b)：y = sinθ, x = b·cosθ·(1 + c1·sinθ)（只用奇次项）"),
    dict(key="T2b", name="T2b 纯不对称蛋 c1 = −0.25",
         c1=-0.25, c2=0.0, c3=0.0, B_ref=None,
         src="Preston 1953 Eq.(6b)，加大不对称度（更接近梨形）"),
    dict(key="T3a", name="T3a 纯双锥蛋 c2 = −0.10（两端偏尖）",
         c1=0.0, c2=-0.10, c3=0.0, B_ref=None,
         src="Preston 1953 Eq.(6c)：y = sinθ, x = b·cosθ·(1 + c2·sin²θ)——用于「两端 virtually alike」的蛋（只用偶次项）"),
    dict(key="T3b", name="T3b 纯双锥蛋 c2 = +0.10（两端偏钝）",
         c1=0.0, c2=+0.10, c3=0.0, B_ref=None,
         src="Preston 1953 Eq.(6c)，蜂鸟型（Preston：两端 may both be conspicuously blunt as in the hummingbirds）"),
    dict(key="T4", name="T4 梨形极端蛋（murre 型）",
         c1=-0.32, c2=-0.06, c3=-0.02, B_ref=None,
         src="Preston：『murres（海雀）commonly regarded as having the most extreme forms of eggs』——本行参数为本项目构造的 pyriform 代表"),
]


def main():
    print("=" * 102)
    print("斜切超双曲锥 × Preston 特征曲线 —— 二维参数扫描（α、z0 均自由）")
    print("=" * 102)
    print("黄金蛋基准：(α, z0) = (%.10f, %.10f)" % (AL_GOLD, Z0_GOLD))

    gc = cut_profile(AL_GOLD, Z0_GOLD, nb=2000, n=12000)
    if gc is None:
        print("!! 黄金蛋自身未通过有效性检查 —— 先查判据")
        return None
    print("黄金蛋 profile：%d 点，SI = %.10f" % (len(gc[0]), 2.0 * gc[2]))

    out = dict(
        meta=dict(
            version=2,
            note="误差 = 长轴=1 且目标 SI 归一到 %.2f 后，max|半宽差|（沿用 Preston 自己的口径）" % SI_NORM,
            why_si_norm="Preston 族 4 自由度 (c1,c2,c3,B) vs 锥切蛋 2 自由度 (α,z0)；固定 SI 先消掉胖瘦，再比纯形状",
            alpha_gold=AL_GOLD, z0_gold=Z0_GOLD, phi=PHI, si_norm=SI_NORM,
            VG=[float(VG[0]), float(VG[-1]), int(len(VG))],
            scan=dict(al=[8.0, 62.0], z=[1.03, 2.60]),
        ),
        si_map=None, golden_baseline=None, targets={},
    )

    # ---------------- 候选族 SI 可达范围 ----------------
    SAL, SZ, S = scan_SI()
    okm = np.isfinite(S)
    if np.any(okm):
        i, j = np.unravel_index(np.nanargmin(S), S.shape)
        i2, j2 = np.unravel_index(np.nanargmax(S), S.shape)
        out["si_map"] = dict(
            n_valid=int(okm.sum()), n_total=int(S.size),
            si_min=float(S[i, j]), si_min_pt=[float(SAL[j]), float(SZ[i])],
            si_max=float(S[i2, j2]), si_max_pt=[float(SAL[j2]), float(SZ[i2])],
            si_golden=float(2.0 * gc[2]),
        )
        print("\n候选族（有效蛋形）SI 可达范围：%.6f ~ %.6f    [有效点 %d/%d]"
              % (S[i, j], S[i2, j2], okm.sum(), S.size))
        print("    SI 最小在 (α, z0) = (%.4f°, %.4f)（黄金蛋 SI = %.6f）"
              % (SAL[j], SZ[i], 2.0 * gc[2]))
        print("    SI 最大在 (α, z0) = (%.4f°, %.4f)" % (SAL[j2], SZ[i2]))
        print("    ⇒ 目标 SI = %.2f %s 候选可达范围"
              % (SI_NORM, "落在" if S[i, j] <= SI_NORM <= S[i2, j2] else "【超出】"))

    # ---------------- 黄金蛋对照 ----------------
    gb = {}
    print("\n%-6s %-30s %-13s %-12s %-10s" % ("目标", "名称", "黄金蛋误差", "SI目标", "B(归一)"))
    print("-" * 102)
    for t in TARGETS:
        Bt = B_for_SI(t["c1"], t["c2"], t["c3"], SI_NORM)
        r = match(gc, t["c1"], t["c2"], t["c3"], B_fixed=Bt)
        gb[t["key"]] = r
        print("%-6s %-30s %-13.6f %-12.6f %-10.6f"
              % (t["key"], t["name"][:28], r["err_max"], r["SI_target"], Bt))
    out["golden_baseline"] = {k: _plain(v) for k, v in gb.items()}

    # ---------------- 扫描 ----------------
    print("\n开始扫描 ……")
    for t in TARGETS:
        Bt = B_for_SI(t["c1"], t["c2"], t["c3"], SI_NORM)
        AL, Z, E = scan_grid(t["c1"], t["c2"], t["c3"], Bt)
        if np.all(np.isnan(E)):
            print("%-6s 无有效候选" % t["key"])
            continue
        i, j = np.unravel_index(np.nanargmin(E), E.shape)
        al0, z0_0, e0 = float(AL[j]), float(Z[i]), float(E[i, j])
        al, z0, r = refine(al0, z0_0, t["c1"], t["c2"], t["c3"], Bt)
        if r is None:
            print("%-6s 细化失败" % t["key"])
            continue
        g = gb[t["key"]]
        out["targets"][t["key"]] = dict(
            name=t["name"], src=t["src"], c1=t["c1"], c2=t["c2"], c3=t["c3"],
            B_used=Bt, B_ref_preston=t["B_ref"],
            alpha_deg=al, z0=z0,
            err_max=r["err_max"], err_rms=r["err_rms"], rel_max=r["rel_max"],
            SI_target=r["SI_target"], SI_cand=r["SI_cand"],
            err_golden=g["err_max"],
            improve=float(g["err_max"] / r["err_max"]),
            kappa_ratio_preston=float(preston_kappa_ratio(t["c1"], t["c2"], t["c3"])),
            n_valid_coarse=int(np.sum(np.isfinite(E))),
            coarse_min=dict(alpha_deg=al0, z0=z0_0, err_max=e0),
        )
        print("\n%s  %s" % (t["key"], t["name"]))
        print("    最优 (α, z0) = (%.8f°, %.8f)" % (al, z0))
        print("    err_max = %.8f   rel = %.4f%%   RMS = %.8f"
              % (r["err_max"], 100 * r["rel_max"], r["err_rms"]))
        print("    黄金蛋同目标 err = %.8f  ⇒ 提升 %.2f×" % (g["err_max"], g["err_max"] / r["err_max"]))
        print("    目标 SI = %.6f（已归一到 %.2f） 候选 SI = %.6f"
              % (r["SI_target"], SI_NORM, r["SI_cand"]))
        print("    Preston 端点曲率比 = %.6f" % preston_kappa_ratio(t["c1"], t["c2"], t["c3"]))

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("\n已写出 %s" % OUT_JSON)
    return out


def _plain(o):
    if isinstance(o, dict):
        return {k: _plain(v) for k, v in o.items()}
    if isinstance(o, (np.floating, float)):
        return float(o)
    if isinstance(o, (np.integer, int)):
        return int(o)
    if isinstance(o, (np.bool_, bool)):
        return bool(o)
    return o


if __name__ == "__main__":
    main()
