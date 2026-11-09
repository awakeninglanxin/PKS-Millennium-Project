# -*- coding: utf-8 -*-
"""
exp_c_stiffness.py —— 量化"排斥刚度"

上一支脚本发现 R(delta) ~ delta^2（一阶消失）。本脚本做三件事：

1. 严格验证一阶项为零（理论）：对实偶 h，
       hhat'(delta=0, gamma) = ∫ h(u) u e^{u/2} cos(gamma u) du = 0
   因为 u 奇 × h 偶 × cos 偶 = 奇，在 [-L,L] 上积分为零。
   => 任何"一阶"论证看不见 sigma 偏移。这条是**定理**，不是观察。

2. 测刚度 C = R(delta)/delta^2（取 delta->0 极限），
   给出每个 (L, gamma) 的灵敏度下限 delta_min = sqrt(base / C)，
   即"这个有限维窗口还能分辨多小的偏移"。

3. 检验 C 对 L 的标度。理论上 hhat'' ~ ∫ h u^2 e^{u/2} cos，量级 L^2 e^{L/2}，
   所以 C 应随 L 快涨 —— 这直接给出 (d) 的定量困难：
   要在大 gamma 处保持灵敏度，L 必须跟着涨。

输出 _c_stiffness.json 供网页使用。
"""

import math
import os
import json
import importlib.util

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

from exp_c_repulsion import (
    arith_B, spec_B, hhat_delta, hhat_closed, load_gammas,
)


def main():
    print("=" * 90)
    print("排斥刚度 C = lim R(delta)/delta^2，以及灵敏度下限 delta_min")
    print("=" * 90)

    print("\n[1] 一阶项为零 —— 数值验证（应精确到浮点零）")
    gammas = load_gammas(300)
    worst = 0.0
    for L in (1.0, 2.0, 3.0):
        for k in (0, 2):
            for g in (gammas[0], gammas[4], gammas[20]):
                # hhat'(0) 用中心差分近似，应远小于 hhat 本身
                eps = 1e-4
                d1 = (hhat_delta(k, eps, g, L) - hhat_delta(k, -eps, g, L)) / (2 * eps)
                h0 = hhat_closed(k, L, g)
                scale = max(abs(h0), 1e-30)
                worst = max(worst, abs(d1) / scale)
                print(f"   L={L} k={k} gamma={g:7.3f}  hhat={h0:+.6e}  hhat'={d1:+.3e}  |hhat'|/|hhat|={abs(d1)/scale:.2e}")
    print(f"   -> 最大相对一阶项 = {worst:.2e}")

    print("\n[2] 刚度 C 与灵敏度下限")
    N = 5
    out = {'levels': []}
    for L in (1.0, 1.5, 2.0, 2.5, 3.0):
        Bar = arith_B(N, L)
        nrm = np.linalg.norm(Bar, 'fro')
        base = np.linalg.norm(Bar - spec_B(N, L, gammas, 300), 'fro') / nrm
        print(f"\n--- L={L}  ||B_arith||={nrm:.4e}  基线={base:.3e} ---")
        print(f"    {'idx':>4} {'gamma':>9} {'R/d^2':>13} {'C':>13} {'delta_min':>11}")
        lv = {'L': L, 'nrm': nrm, 'base': base, 'pts': []}
        for idx in (0, 4, 9, 19):
            C = None
            for d in (0.004, 0.008, 0.016):
                B = spec_B(N, L, gammas, 300, shift_index=idx, delta=d)
                R = np.linalg.norm(Bar - B, 'fro') / nrm
                c = R / (d * d)
                C = c if C is None else C
            # 用最小 delta 估 C（最接近极限）
            d0 = 0.004
            B = spec_B(N, L, gammas, 300, shift_index=idx, delta=d0)
            R = np.linalg.norm(Bar - B, 'fro') / nrm
            C = R / (d0 * d0)
            dmin = math.sqrt(base / C) if C > 0 else float('inf')
            print(f"    {idx:>4} {gammas[idx]:>9.3f} {C:>13.4e} {C:>13.4e} {dmin:>11.2e}")
            lv['pts'].append({'idx': idx, 'gamma': gammas[idx], 'C': C, 'dmin': dmin})
        out['levels'].append(lv)

    print("\n[3] C 对 L 的标度（固定挪 gamma_1）")
    print(f"    {'L':>5} {'C':>14} {'C/L^2':>14} {'C/e^(L/2)':>14} {'C/(L^2 e^(L/2))':>16}")
    for lv in out['levels']:
        p = lv['pts'][0]
        L = lv['L']
        print(f"    {L:>5.1f} {p['C']:>14.4e} {p['C']/(L*L):>14.4e} "
              f"{p['C']/math.exp(L/2):>14.4e} {p['C']/(L*L*math.exp(L/2)):>16.4e}")

    with open("_c_stiffness.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("\n已写 _c_stiffness.json")


if __name__ == "__main__":
    main()
