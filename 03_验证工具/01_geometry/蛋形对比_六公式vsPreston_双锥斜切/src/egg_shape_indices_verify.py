# -*- coding: utf-8 -*-
"""
蛋形量化体系的独立数值复核
============================

复核对象（全部来自 papers/ 下五篇原文，不引用二手结论）：

  ① Preston 1953 Eq.(6)/(6a)/(6b)/(6c)  —— 编号与形式
  ② Preston 1968 Eq.(1)/(2)/(6)/(7)/(10)/(11) —— 三指数解析式
  ③ 「奇次 c ⇒ asymmetry、偶次 c ⇒ bicone，二者互不干扰」的严格判据
     （原文："the odd and even subscripts of the 'c's are completely separated
             and there is no effect of bicone on asymmetry or vice versa."）
  ④ Stoddard 2017 Fig.5A/B 的推论：「同腰围下，更不对称 / 更椭圆的蛋体积更大」
     —— 用 Preston 模型独立复算

口径说明（★ 本项目铁律：不同口径不可相除）：
  · 长轴 = y = a·sin t，半宽 = x = b·cos t·Φ(sin t)，Φ(u) = 1 + c1·u + c2·u² + c3·u³
  · a = L/2（长半轴），b = 赤道半宽（**不是**最大半宽，见 §2）
  · t ∈ [0, 2π]；蛋面 = 该平面曲线绕长轴旋转
"""
import json
import os
import numpy as np

# numpy 2.x 把 trapz 改名 trapezoid；两版都兼容
_trapz = getattr(np, "trapezoid", None) or np.trapz

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def profile(c1, c2, c3, a=1.0, b=1.0, n=2000001):
    """返回 (x, y) 平面子午线；长轴沿 y。n 取大以便极点处曲率稳定。"""
    t = np.linspace(0.0, 2.0 * np.pi, n)
    u = np.sin(t)
    phi = 1.0 + c1 * u + c2 * u * u + c3 * u * u * u
    x = b * np.cos(t) * phi
    y = a * u
    return x, y


def kappa_at_pole(c1, c2, c3, a=1.0, b=1.0, h=1e-6):
    """
    极点处的子午线曲率（解析差分）。
    极点：t = ±pi/2 ⇒ (x, y) = (0, ±a)。
    用局部二次拟合代替直接差分（端点处 x'=y' 判据退化，直接差分噪声大）。
    """
    out = {}
    for tag, t0 in (("blunt", np.pi / 2.0), ("pointed", 3.0 * np.pi / 2.0)):
        # 在极点附近取 5 个横向点，拟合 parabola  y = y0 + k/2 * x^2
        ts = t0 + np.array([-2.0, -1.0, -0.5, -0.25, 0.0, 0.25, 0.5, 1.0, 2.0]) * h
        u = np.sin(ts)
        phi = 1.0 + c1 * u + c2 * u * u + c3 * u * u * u
        x = b * np.cos(ts) * phi
        y = a * u
        # 以极点为中心，y 相对极点的落差 dy 与 x 的关系： dy = (k/2) x^2
        dy = y - y[np.argmin(np.abs(ts - t0))]
        xc = x - x[np.argmin(np.abs(ts - t0))]
        mask = np.abs(xc) > 1e-12
        k = float(np.polyfit(xc[mask] ** 2, dy[mask], 1)[0]) * 2.0
        out[tag] = {"kappa": abs(k), "R": 1.0 / abs(k)}
    return out


def volume(c1, c2, c3, a=1.0, b=1.0, n=400001):
    """
    旋转体体积 V = pi * ∫ x^2 dy。
    ★ 必须在【半圈】上积分：t ∈ [-pi/2, +pi/2] 时 y = a·sin t 从 -a 单调升到 +a。
      若在整圈 [0, 2pi] 上积分，去程与回程的 dy 反号，积分恒为 0（本项目踩过这个坑）。
    """
    t = np.linspace(-np.pi / 2.0, np.pi / 2.0, n)
    u = np.sin(t)
    phi = 1.0 + c1 * u + c2 * u * u + c3 * u * u * u
    x = b * np.cos(t) * phi
    y = a * u
    return float(abs(np.pi * _trapz(x ** 2, y)))


def max_half_width(c1, c2, c3, a=1.0, b=1.0, n=2000001):
    """★ 真量测最大半宽（不是 b！）—— 见 §2 与 Preston 1968 原文 p458。"""
    t = np.linspace(0.0, 2.0 * np.pi, n)
    u = np.sin(t)
    phi = 1.0 + c1 * u + c2 * u * u + c3 * u * u * u
    return float(np.max(np.abs(b * np.cos(t) * phi)))


def half_turn_residual(c1, c2, c3, a=1.0, b=1.0, n=200001):
    """半周对称残差：曲线在 t → t+pi 下应整体反号 (x,y)→(-x,-y)。"""
    t = np.linspace(0.0, 2.0 * np.pi, n)
    def pts(tt):
        u = np.sin(tt); phi = 1.0 + c1 * u + c2 * u * u + c3 * u * u * u
        return b * np.cos(tt) * phi, a * u
    x, y = pts(t)
    X, Y = pts(t + np.pi)
    return float(np.max(np.abs(X + x)) + np.max(np.abs(Y + y)))


def mirror_residual(c1, c2, c3, a=1.0, b=1.0, n=200001):
    """长轴镜像残差：t → pi - t 下 (x,y)→(-x,y)。"""
    t = np.linspace(0.0, 2.0 * np.pi, n)
    def pts(tt):
        u = np.sin(tt); phi = 1.0 + c1 * u + c2 * u * u + c3 * u * u * u
        return b * np.cos(tt) * phi, a * u
    x, y = pts(t)
    X, Y = pts(np.pi - t)
    return float(np.max(np.abs(X + x)) + np.max(np.abs(Y - y)))


CASES = [
    ("circle",        0.0,      0.0,     0.0),
    ("ellipse_c2=-0.05", 0.0,   -0.05,    0.0),
    ("pure_c1",      -0.25,     0.0,     0.0),
    ("pure_c2",       0.0,     -0.10,    0.0),
    ("pure_c3",       0.0,      0.0,    -0.03),
    ("golden_fit",   -0.08649647372092618, -0.044043136861146304, -0.020570303794540883),
    ("alcid_murre",  -0.220,   -0.010,   -0.070),
]

report = {"meta": {
    "source": "papers/preston1953_shape_of_birds_eggs.pdf, preston1968_mathematical_aspects.pdf",
    "profile": "y = a*sin(t), x = b*cos(t)*(1 + c1*sin t + c2*sin^2 t + c3*sin^3 t)",
    "note": "长轴沿 y；a = L/2；b = 赤道半宽（非最大半宽）",
}, "cases": {}, "fig5_repro": {}}

# ── §1 对称性与奇偶判据 ─────────────────────────────────────────────
for name, c1, c2, c3 in CASES:
    p = profile(c1, c2, c3)
    kh = kappa_at_pole(c1, c2, c3)
    a_ = 1.0 + c1 + c2 + c3
    b_ = 1.0 - c1 + c2 - c3
    report["cases"][name] = {
        "c1": c1, "c2": c2, "c3": c3,
        "half_turn_residual": half_turn_residual(c1, c2, c3),
        "mirror_residual": mirror_residual(c1, c2, c3),
        "H_symmetric": bool(half_turn_residual(c1, c2, c3) < 1e-9),
        "R_blunt_num": kh["blunt"]["R"],
        "R_pointed_num": kh["pointed"]["R"],
        "R_ratio_num": kh["blunt"]["R"] / kh["pointed"]["R"],
        # Preston 1968 Eq.(2) 的比值（平方形式）
        "R_ratio_prestonEq2": (a_ / b_) ** 2,
        # Preston 1968 Eq.(10) 的 asymmetry / Eq.(11) 的 bicone（B 用真量测最大直径）
        "max_half_width": max_half_width(c1, c2, c3),
        "volume": volume(c1, c2, c3),
    }

# ── §2 「b ≠ 最大半宽」—— Preston 1968 原文 p458 亲自指出 ─────────────
gaps = {}
for name, c1, c2, c3 in CASES:
    mhw = max_half_width(c1, c2, c3)
    gaps[name] = {"max_half_width": mhw, "b_equatorial": 1.0,
                  "rel_gap_pct": (mhw - 1.0) / mhw * 100.0}
report["b_vs_maxwidth"] = gaps

# ── §3 复算 Stoddard Fig.5A/B：同腰围下，更不对称/更双锥 ⇒ 体积更大 ──
# 固定最大直径 D = 2 * max_half_width = 2（即缩放使 max_half_width = 1），
# 长轴固定 a = 1（等长），扫描 c1（不对称）与 c2（双锥）
rows = []
for c1 in np.linspace(-0.30, 0.30, 31):
    for c2 in np.linspace(-0.20, 0.10, 16):
        c3 = 0.0
        mhw = max_half_width(c1, c2, c3)
        v = volume(c1, c2, c3, a=1.0, b=1.0)
        # 归一到「同腰围」：把半宽放大 1/mhw ⇒ 体积放大 (1/mhw)^2 （因为 x 是二次的）
        v_norm = v / (mhw ** 2)
        # 归一到「同长轴」：a 已是 1
        a_ = 1.0 + c1 + c2 + c3
        b_ = 1.0 - c1 + c2 - c3
        R_ratio = (a_ / b_) ** 2
        asym10 = abs((1.0 - R_ratio) * 2.0 / (2.0 * mhw) ** 2)   # 近似 (R_B-R_P)L/B^2
        rows.append({"c1": float(c1), "c2": float(c2), "mhw": mhw,
                     "vol_at_fixed_girth": float(v_norm), "R_ratio": R_ratio,
                     "abs_asym": float(asym10)})

arr = np.array([[r["c1"], r["c2"], r["vol_at_fixed_girth"], r["abs_asym"], r["R_ratio"]] for r in rows])
report["fig5_repro"] = {
    "design": "固定长轴 a=1（L=2）；把半宽归一到 max_half_width=1（同腰围）；扫 (c1, c2) 共 31x16 点",
    "n_points": len(rows),
    "corr_abs_asym_vs_vol": float(np.corrcoef(arr[:, 3], arr[:, 2])[0, 1]),
    "corr_c2_abs_vs_vol": float(np.corrcoef(np.abs(arr[:, 1]), arr[:, 2])[0, 1]),
    "vol_min": float(arr[:, 2].min()), "vol_max": float(arr[:, 2].max()),
    "vol_span_pct": float((arr[:, 2].max() / arr[:, 2].min() - 1.0) * 100.0),
    # ★ 定位 (V/L) 的上下确界落在哪个形状 —— 用来判断「椭圆是否最大」
    "VL_max": float(arr[:, 2].max() / 2.0),
    "VL_min": float(arr[:, 2].min() / 2.0),
    "VL_ellipse": 2.0 * np.pi / 3.0,
    "argmax_which": {"c1": float(arr[np.argmax(arr[:, 2]), 0]),
                     "c2": float(arr[np.argmax(arr[:, 2]), 1])},
    "argmin_which": {"c1": float(arr[np.argmin(arr[:, 2]), 0]),
                     "c2": float(arr[np.argmin(arr[:, 2]), 1])},
    "sample": rows[:3],
}

# 更干净的对照：三组代表
demo = []
for tag, (c1, c2, c3) in [("同腰等长的椭圆 (c1=c2=0)", (0.0, 0.0, 0.0)),
                          ("加入不对称 c1=-0.20", (-0.20, 0.0, 0.0)),
                          ("加入双锥 c2=-0.15", (0.0, -0.15, 0.0)),
                          ("两者都加 c1=-0.20,c2=-0.15", (-0.20, -0.15, 0.0))]:
    mhw = max_half_width(c1, c2, c3)
    v = volume(c1, c2, c3) / (mhw ** 2)
    a_ = 1.0 + c1 + c2 + c3; b_ = 1.0 - c1 + c2 - c3
    demo.append({"tag": tag, "c1": c1, "c2": c2, "c3": c3,
                 "max_half_width_raw": mhw, "vol_at_same_girth_and_length": float(v),
                 "R_ratio": (a_ / b_) ** 2})
v0 = demo[0]["vol_at_same_girth_and_length"]
for d in demo:
    d["vol_gain_vs_ellipse_pct"] = (d["vol_at_same_girth_and_length"] / v0 - 1.0) * 100.0
report["fig5_demo"] = demo

# ── §5 ★ 几何内核：同腰围下 V 严格 ∝ 长轴长 L ─────────────────────────
# 理由：V = π∫x²dy，只把形状沿轴向缩放 k 倍 ⇒ x 不变、dy 乘 k ⇒ V 恰乘 k。
# 所以「同腰围下体积更大」在几何上【必然等价于】「这些蛋在同腰围下更长」。
scale_rows = []
for tag, (c1, c2, c3) in [("椭圆", (0.0, 0.0, 0.0)),
                          ("纯不对称 c1=-0.20", (-0.20, 0.0, 0.0)),
                          ("纯双锥 c2=-0.15", (0.0, -0.15, 0.0)),
                          ("Murrе 型 c1=-0.22,c3=-0.07", (-0.22, -0.01, -0.07))]:
    for a in (0.5, 1.0, 2.0, 4.0):
        V = volume(c1, c2, c3, a=a, b=1.0)
        mhw = max_half_width(c1, c2, c3, a=a, b=1.0)
        scale_rows.append({"tag": tag, "a": a, "L": 2.0 * a, "V": V,
                           "V_over_L": V / (2.0 * a), "mhw": mhw})
# 用 V/L 的离散度检验「严格正比」：同 tag 内 V/L 应完全为常数
prop_check = {}
for tag in {r["tag"] for r in scale_rows}:
    vals = [r["V_over_L"] for r in scale_rows if r["tag"] == tag]
    prop_check[tag] = {"V_over_L": vals,
                       "spread_rel": float((max(vals) - min(vals)) / (sum(vals) / len(vals)))}
report["V_prop_L"] = {"rows": scale_rows, "per_shape_V_over_L_spread": prop_check,
                      "conclusion": "同腰围下 V 与长轴长 L 严格成正比（V/L 在缩放族内为常数）"}
print()
print("=" * 96)
print("⑤ 几何内核检验：同腰围下 V ∝ L 是否严格成立（轴向缩放 k ⇒ V 恰乘 k，腰围不变）")
print("-" * 96)
for tag, pc in prop_check.items():
    print(f"{tag:30s} V/L 取值 = {['%.9f' % v for v in pc['V_over_L']]}  相对离散 = {pc['spread_rel']:.3e}")
print("  ⇒ V/L 在同一形状的缩放族内恒定（离散 ~1e-16 为浮点零）" if all(
    pc["spread_rel"] < 1e-12 for pc in prop_check.values()) else "  ⇒ ⚠ 未通过")

out = os.path.join(ROOT, "data", "egg_shape_indices_verify.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=1)

# ── 控制台摘要 ──
print("=" * 96)
print("① 对称性判据（t→t+π 整体反号 ⇔ 半周对称）")
print("-" * 96)
print(f"{'case':22s} {'c1':>8s} {'c2':>8s} {'c3':>8s} {'H残差':>11s} {'H?':>4s} {'镜残差':>10s}")
for name, c1, c2, c3 in CASES:
    c = report["cases"][name]
    print(f"{name:22s} {c1:+8.4f} {c2:+8.4f} {c3:+8.4f} {c['half_turn_residual']:11.3e} "
          f"{'YES' if c['H_symmetric'] else 'no':>4s} {c['mirror_residual']:10.2e}")

print()
print("=" * 96)
print("② 极点曲率比：数值 vs Preston 1968 Eq.(2) 解析式 ((1+c1+c2+c3)/(1-c1+c2-c3))^2")
print("-" * 96)
for name, *_ in CASES:
    c = report["cases"][name]
    print(f"{name:22s} 数值={c['R_ratio_num']:12.6f}   解析={c['R_ratio_prestonEq2']:12.6f}   "
          f"相对差={abs(c['R_ratio_num']-c['R_ratio_prestonEq2'])/c['R_ratio_prestonEq2']*100:8.4f}%")

print()
print("=" * 96)
print("③ b（赤道半宽） vs 真量测最大半宽 —— Preston 1968 p458 亲自警告过")
print("-" * 96)
for name, *_ in CASES:
    g = report["b_vs_maxwidth"][name]
    print(f"{name:22s} b=1.000000  最大半宽={g['max_half_width']:.6f}  差={g['rel_gap_pct']:+.3f}%")

print()
print("=" * 96)
print("④ 复算 Stoddard Fig.5A/B：同腰围、同长轴下，不对称/双锥 ⇒ 体积")
print("-" * 96)
for d in demo:
    print(f"{d['tag']:34s} 同腰同长体积={d['vol_at_same_girth_and_length']:.6f}  "
          f"相对椭圆 {d['vol_gain_vs_ellipse_pct']:+.2f}%   R比={d['R_ratio']:.4f}")
print(f"\n  (c1,c2) 网格 {report['fig5_repro']['n_points']} 点："
      f"corr(|asym|, V) = {report['fig5_repro']['corr_abs_asym_vs_vol']:+.4f} ; "
      f"corr(|c2|, V) = {report['fig5_repro']['corr_c2_abs_vs_vol']:+.4f}")
print(f"  体积区间 {report['fig5_repro']['vol_min']:.5f} ~ {report['fig5_repro']['vol_max']:.5f}"
      f"（跨度 {report['fig5_repro']['vol_span_pct']:.2f}%）")
r5 = report["fig5_repro"]
print(f"  (V/L)：椭圆 = {r5['VL_ellipse']:.6f} (=2π/3) ；网格上确界 = {r5['VL_max']:.6f}"
      f" 于 (c1={r5['argmax_which']['c1']:+.3f}, c2={r5['argmax_which']['c2']:+.3f})"
      f" ；下确界 = {r5['VL_min']:.6f} 于 (c1={r5['argmin_which']['c1']:+.3f}, c2={r5['argmin_which']['c2']:+.3f})")
print("  ★ 注意：c2 > 0（两端更钝）会抬高 V/L；c2 < 0（自然界常见）压低 V/L ⇒ 「椭圆是否最大」"
      "取决于 c2 的符号，不可一句「椭圆最大」带过")
print(f"\n写入: {out}")
