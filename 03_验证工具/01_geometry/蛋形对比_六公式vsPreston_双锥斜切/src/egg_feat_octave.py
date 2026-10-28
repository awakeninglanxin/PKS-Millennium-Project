# -*- coding: utf-8 -*-
"""
egg_feat_octave.py -- 为 04 页 Ⅴ-2 对照表补齐【八度蛋】列所需的全部读数
========================================================================
背景
----
04 页原先只把「黄金极限蛋」这一个锥切点拿去对 Preston，漏掉了同族另一个代表点 ——
八度蛋 k_E = 2.0000000（α = 33.6900675°, z0 = 5/3 = 1.6666667）。
「八度」= 音乐里的 octave = 频率比 2 : 1，取「正好翻一倍」之意。

本脚本按【与既有 JSON 完全相同的口径】复算：
  ① 两蛋各自的 Preston 四参数拟合 (c1,c2,c3,B) + 残差
  ② 弧长 EFD 的 2 次谐波与偶次能量占比（直接引用 egg_harmonic_symmetry.json）
  ③ 端点曲率与曲率比
  ④ 八度蛋作为目标时，锥切族最优能贴到多近（T0，对比 T1 黄金蛋）
  ⑤ 黄金 vs 八度 的一句话差异

★ 两个口径纪律（本轮踩过）
  - 「偶次占比」= A_even² / (A_odd² + A_even²)。A_odd / A_even 本身是**能量范数**，
    故占比要平方；用幅度比会得 2.13% 而非 0.0471%，差 45 倍。
  - 谐波一律用【弧长 EFD】口径（平移不变）。极角口径的 x(θ) 谐波随原点漂移
    （见 03_谐波奇偶性与跨行业应用.md §2），不可跨原点引用。

产物：data/egg_feat_octave.json
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))          # .../src
ARCH = os.path.dirname(HERE)                               # 归档根
# ★ src/ 必须排在【最前】（否则 import 会抓到别处的副本）；上级目录用 append
sys.path.insert(0, HERE)
sys.path.append(os.path.dirname(ARCH))

import egg_six_vs_preston as M            # noqa: E402
import egg_harmonic_symmetry as H         # noqa: E402
from egg_scan_preston_match import (      # noqa: E402
    cut_profile, match, scan_grid, refine, B_for_SI, SI_NORM,
    preston_kappa_ratio,
)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

KE_GOLD = H.KE_GOLD
KE_OCT = H.KE_OCT


def z0_of(kE):
    return (1.0 + kE ** 2) / (1.0 + kE)


def cone_fit(kE, n_half=4000):
    """锥切蛋 → 归一化 → 右半 profile → Preston 四参数拟合"""
    e = H.GoldenEgg(kE, n_half=n_half)
    xn, yn = M.norm_curve(e.x, e.y)
    V, U = M.right_half_profile(xn, yn, 3000)
    fit = M.preston_fit(V, U)
    return fit, (V, U)


def main():
    print("=" * 96)
    print("八度蛋（k_E = 2.0000000）读数补算 —— 与既有 JSON 同口径")
    print("=" * 96)

    out = dict(meta=dict(
        ke_gold=KE_GOLD, ke_oct=KE_OCT,
        alpha_gold=H.kE_to_alpha_deg(KE_GOLD), alpha_oct=H.kE_to_alpha_deg(KE_OCT),
        z0_gold=z0_of(KE_GOLD), z0_oct=z0_of(KE_OCT),
        note="口径与 egg_harmonic_symmetry.json / egg_scan_preston_match.json 一致；长轴=1",
    ), fits={}, readout={}, scan={})

    # ---------------- ① 两蛋的 Preston 拟合 ----------------
    print("\n【①】锥切蛋 → Preston 四参数最小二乘")
    for tag, kE in (("golden", KE_GOLD), ("octave", KE_OCT)):
        fit, _ = cone_fit(kE)
        out["fits"][tag] = dict(kE=float(kE), **{k: float(v) for k, v in fit.items()})
        print("  %-7s k_E=%.7f  c1=%+.10f c2=%+.10f c3=%+.10f  B=%.10f"
              % (tag, kE, fit["c1"], fit["c2"], fit["c3"], fit["B"]))
        print("          rmse=%.3e  maxabs=%.3e  rel_max=%.6f%%"
              % (fit["rmse"], fit["maxabs"], 100 * fit["rel_max"]))

    g, o = out["fits"]["golden"], out["fits"]["octave"]
    print("\n  ⇒ 八度蛋的可拟合性：maxabs 相对 = %.6f%% vs 黄金蛋 %.6f%%（比值 %.3f×）"
          % (100 * o["rel_max"], 100 * g["rel_max"], o["rel_max"] / g["rel_max"]))

    # ---------------- ② 谐波（弧长 EFD，直接引用已算好的 json） ----------------
    print("\n【②】弧长 EFD 谐波（引用 egg_harmonic_symmetry.json，不重算）")
    hd = json.load(open(os.path.join(ARCH, "data", "egg_harmonic_symmetry.json"), encoding="utf-8"))
    for tag in ("golden", "octave", "preston"):
        xs = hd["efd"][tag]["x"]
        A2, A3 = xs["amp"][2], xs["amp"][3]
        # ★ 口径 = 03_谐波奇偶性与跨行业应用.md §3.3：偶次【能量】占比 = A_even²/(A_odd²+A_even²)
        #   （A_odd / A_even 本身就是各次幅度的能量范数，故占比要平方；
        #     用幅度比会得 2.13% 而非 0.0471%，差 45 倍）
        even = xs["A_even"] ** 2 / (xs["A_odd"] ** 2 + xs["A_even"] ** 2)
        out["readout"][tag] = dict(
            amp2_x=float(A2), amp3_x=float(A3),
            even_frac_x=float(even), odd_frac_x=float(xs["odd_frac"]),
            SI=hd["readout"][tag]["SI"], wmax=hd["readout"][tag]["wmax"],
            L=hd["readout"][tag]["L"],
        )
        print("  %-8s x 的 2 次谐波 = %.6f   3 次 = %.6f   偶次能量占比 = %.4f%%"
              % (tag, A2, A3, 100 * even))

    print("  ⇒ 八度蛋 / 黄金蛋 的 2 次谐波 = %.4f×（八度蛋偶次更强）"
          % (out["readout"]["octave"]["amp2_x"] / out["readout"]["golden"]["amp2_x"]))

    # ---------------- ③ 端点曲率 ----------------
    print("\n【③】端点曲率（锥切蛋引用 json；Preston 用解析式 k = 2L/(B²P(±1)²)）")
    for tag in ("golden", "octave"):
        c = hd["eggness_curvature"][tag]
        out["readout"][tag].update(k_tip=float(c["k_tip"]), k_blunt=float(c["k_blunt"]),
                                   k_ratio=float(c["ratio"]), R_tip=float(c["R_tip"]),
                                   R_blunt=float(c["R_blunt"]))
        print("  %-8s 尖=%.6f 钝=%.6f 比=%.6f" % (tag, c["k_tip"], c["k_blunt"], c["ratio"]))
    pp = M.preston_profile(g["c1"], g["c2"], g["c3"], g["B"], 1.0)
    k_tip, k_blunt = float(pp["k_top"]), float(pp["k_bot"])
    out["readout"]["preston"].update(k_tip=k_tip, k_blunt=k_blunt, k_ratio=k_tip / k_blunt,
                                     R_tip=1.0 / k_tip, R_blunt=1.0 / k_blunt)
    print("  %-8s 尖=%.6f 钝=%.6f 比=%.6f" % ("preston", k_tip, k_blunt, k_tip / k_blunt))

    # ---------------- ④ 八度蛋作为目标：锥切族最优贴合 ----------------
    print("\n【④】把【八度蛋自己的 Preston 拟合】当目标，锥切族能贴多近")
    print("     （对比 T1：黄金蛋自身的目标，err = 0.0010088 / 0.2799%）")
    tgt = out["fits"]["octave"]
    Bt = B_for_SI(tgt["c1"], tgt["c2"], tgt["c3"], SI_NORM)
    gc = cut_profile(H.kE_to_alpha_deg(KE_GOLD), z0_of(KE_GOLD), nb=2000, n=12000)
    r_gold_on_oct = match(gc, tgt["c1"], tgt["c2"], tgt["c3"], B_fixed=Bt)
    print("  黄金蛋直接当答案（不调参）对八度蛋目标：err_max = %.8f (%.4f%%)"
          % (r_gold_on_oct["err_max"], 100 * r_gold_on_oct["rel_max"]))

    AL, Z, E = scan_grid(tgt["c1"], tgt["c2"], tgt["c3"], Bt)
    if not np.all(np.isnan(E)):
        i, j = np.unravel_index(np.nanargmin(E), E.shape)
        al, z0, r = refine(float(AL[j]), float(Z[i]), tgt["c1"], tgt["c2"], tgt["c3"], Bt)
        out["scan"]["T0_octave"] = dict(
            name="T0 八度蛋的 Preston 四参数拟合",
            c1=tgt["c1"], c2=tgt["c2"], c3=tgt["c3"], B_used=Bt,
            alpha_deg=float(al), z0=float(z0),
            err_max=float(r["err_max"]), rel_max=float(r["rel_max"]),
            err_golden=float(r_gold_on_oct["err_max"]),
            improve=float(r_gold_on_oct["err_max"] / r["err_max"]),
            kappa_ratio_preston=float(preston_kappa_ratio(tgt["c1"], tgt["c2"], tgt["c3"])),
            n_valid_coarse=int(np.sum(np.isfinite(E))),
        )
        print("  族内最优 (α, z0) = (%.6f°, %.6f)  err_max = %.8f (%.4f%%)  提升 %.2f×"
              % (al, z0, r["err_max"], 100 * r["rel_max"],
                 r_gold_on_oct["err_max"] / r["err_max"]))
        print("  ⇒ 与 T1（黄金蛋目标 0.2799%%）对比：八度蛋目标的族内最优贴合 %.4f%%"
              % (100 * r["rel_max"]))

    # ---------------- ⑤ 汇总：两蛋差异 ----------------
    print("\n【⑤】黄金 vs 八度 —— 一句话差异")
    gg, oo = out["readout"]["golden"], out["readout"]["octave"]
    print("  SI   黄金 %.6f  →  八度 %.6f （%+.2f%%）—— 八度更【窄】"
          % (gg["SI"], oo["SI"], 100 * (oo["SI"] / gg["SI"] - 1)))
    print("  曲率比 黄金 %.6f  →  八度 %.6f （%+.2f%%）—— 八度两头差别更【大】"
          % (gg["k_ratio"], oo["k_ratio"], 100 * (oo["k_ratio"] / gg["k_ratio"] - 1)))
    print("  2次谐波 黄金 %.6f  →  八度 %.6f （%+.2f%%）—— 八度偶次更【强】"
          % (gg["amp2_x"], oo["amp2_x"], 100 * (oo["amp2_x"] / gg["amp2_x"] - 1)))
    out["compare"] = dict(
        SI=dict(golden=gg["SI"], octave=oo["SI"]),
        k_ratio=dict(golden=gg["k_ratio"], octave=oo["k_ratio"]),
        amp2_x=dict(golden=gg["amp2_x"], octave=oo["amp2_x"]),
    )

    outp = os.path.join(ARCH, "data", "egg_feat_octave.json")
    with open(outp, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("\n已写出 %s" % outp)
    return out


if __name__ == "__main__":
    main()
