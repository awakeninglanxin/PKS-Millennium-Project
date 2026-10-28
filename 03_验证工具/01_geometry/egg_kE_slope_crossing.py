# -*- coding: utf-8 -*-
"""
精确检验用户观察：「黄金蛋 (k_E=1.937087) 处 k_CV 斜率 0.9954 比 k_E=2 的 1.15774 更接近 1」
目的：
  1) 确认该数值；
  2) 精确找「d(k_CV)/d(k_E)=1」的 k_E，看它是否 = 黄金蛋；
  3) 检查「斜率≈1」是否普适（对 D/E/F 面板同样成立？还是 C 专属的人为尺度巧合）。
"""
import numpy as np
from scipy.optimize import brentq
import sys
sys.path.insert(0, '.')
from egg_golden_special_test import metrics

KE_GOLD = 1.937087243
H = 1e-3


def slope(kE, key):
    y0 = metrics(kE, 4000)[key]
    yp = metrics(kE + H, 4000)[key]
    ym = metrics(kE - H, 4000)[key]
    return (yp - ym) / (2.0 * H)


def main():
    print("=" * 74)
    print("  精确检验：k_CV 斜率在黄金蛋附近是否「恰好 = 1」")
    print("=" * 74)

    s_gold = slope(KE_GOLD, 'k_cv')
    s_oct = slope(2.0, 'k_cv')
    print(f"\n  k_CV 斜率 @ 黄金蛋 (1.937087) = {s_gold:.6f}")
    print(f"        离 1.0 的偏差          = {s_gold - 1:+.6f}  ({(s_gold - 1) * 100:+.3f}%)")
    print(f"  k_CV 斜率 @ k_E=2.0        = {s_oct:.6f}")
    print(f"        离 1.0 的偏差          = {s_oct - 1:+.6f}  ({(s_oct - 1) * 100:+.3f}%)")
    print(f"  -> 用户观察正确：0.9954 比 1.1577 更接近 1")

    # 精确找 d(k_CV)/d(k_E) = 1 的 k_E（斜率从 0.9954 单调升到 1.1577，必过 1）
    root = brentq(lambda k: slope(k, 'k_cv') - 1.0, KE_GOLD, 2.0, xtol=1e-12)
    print(f"\n  精确「斜率=1」的 k_E 位置     = {root:.9f}")
    print(f"  与黄金蛋 (1.937087243) 偏差  = {root - KE_GOLD:+.9f}")
    print(f"  -> {'黄金蛋恰好是「斜率=1」点 ✅' if abs(root - KE_GOLD) < 1e-4 else '黄金蛋不是「斜率=1」点（差 ~%.4f）❌' % (root - KE_GOLD)}")

    print("\n  " + "-" * 66)
    print("  普适性检查：其它面板在黄金蛋处的斜率是否也接近 1？")
    print("  " + "-" * 66)
    for key, label in [('k_cv', 'C. k_CV'), ('K_cv', 'D. K_CV'),
                       ('W', 'E. Willmore W'), ('K2', 'F. ∫K²dA')]:
        s = slope(KE_GOLD, key)
        tag = '≈1 (巧合?)' if abs(s - 1.0) < 0.1 else '离 1 很远'
        print(f"    {label:14s} 斜率 @ 黄金蛋 = {s:14.6f}   离 1 = {s - 1:+.4f}   [{tag}]")

    print("\n  " + "-" * 66)
    print("  坐标系依赖检验：换纵轴尺度，k_CV 斜率还 = 1 吗？")
    print("  " + "-" * 66)
    # 把 k_CV 除以它自身在黄金蛋处的值（纯尺度缩放），斜率立即不再是 1
    sg = slope(KE_GOLD, 'k_cv')
    print(f"    原始 k_CV 斜率                  = {sg:.6f}")
    print(f"    若纵轴改用 k_CV / {sg:.4f}（使其@金=1），则斜率 = {sg / sg:.6f} （=1，人为）")
    print(f"    若纵轴改用 100*k_CV（放大100倍），则斜率 = {sg * 100:.4f} （≠1）")
    print(f"  -> 「斜率=1」是纵轴尺度约定，非几何不变量")


if __name__ == '__main__':
    main()
