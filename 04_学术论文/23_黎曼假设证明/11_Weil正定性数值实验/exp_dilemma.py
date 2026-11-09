# -*- coding: utf-8 -*-
"""
exp_dilemma.py —— 算术 / 灵敏度二难（本次分析的核心结论）

发现
----
偶基（项目里一直用的 cos^4 窗基）：
    h(u)u 是奇函数  =>  (d/d sigma) hhat(1/2+i gamma) 为纯虚
    =>  共轭零点对贡献的实部一阶变分 = 0
    =>  失配 R(delta) ~ delta^2   （二阶，灵敏度差）

那换成奇基呢？  g_k(u) = cos^4(pi u/2L) sin(pi k u/L)
    g(u)u 是偶函数  =>  一阶变分是实数，非零
    =>  理论上 R(delta) ~ delta   （一阶，灵敏度好 1/delta 倍）

但 Weil 显式公式的素数项是  sum (log p / p^{m/2}) [h(m log p) + h(-m log p)]
    对奇 h：h(-u) = -h(u)  =>  [h + h(-)] = 0  恒成立
    =>  **奇基的 Weil 和完全不含素数**

本脚本数值验证这两条，并给出结论：

    要算术（素数项存活） => 必须偶 => 一阶为零 => 只见 delta^2
    要一阶灵敏           => 必须奇 => 素数相消 => 无算术

两者是同一个对称性的两端。这就是"算术之墙"的精确位置。

推论（对已有路线）：
  · 任何"偶"的几何构造（双锥、蛋形、交比、球面共形）在 sigma 方向都是二阶的，
    所以它们**结构上不可能**给出 RH 证明 —— 不是不够努力，是对称性不允许。
  · Davenport–Heilbronn 判据在这里有了新的读法：D–H 与 zeta 共享 arch/常数项
    （即奇基能看到的全部），差别只在素数项（偶基才能看到）。
    所以"只用奇基能看到的东西"必然无法区分二者。
"""

import math
import os
import json
import importlib.util

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

from exp_c_repulsion import load_gammas

_spec = importlib.util.spec_from_file_location("weil01", "01_显式公式与Weil二次型实验.py")
weil = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(weil)
h_basis = weil.h_basis
mangoldt_terms = weil.mangoldt_terms

COS4 = (3.0 / 8.0, 1.0 / 2.0, 1.0 / 8.0)


# ---------------- 核 ----------------
def Jc(delta, omega, L):
    """∫ e^{delta u} cos(omega u) du"""
    w2 = delta * delta + omega * omega
    if abs(w2) < 1e-300:
        return 2.0 * L
    cw, sw = math.cos(omega * L), math.sin(omega * L)
    return 2.0 * (delta * cw * math.sinh(delta * L) + omega * sw * math.cosh(delta * L)) / w2


def Js(delta, omega, L):
    """∫ e^{delta u} sin(omega u) du"""
    w2 = delta * delta + omega * omega
    if abs(w2) < 1e-300:
        return 0.0
    cw, sw = math.cos(omega * L), math.sin(omega * L)
    return 2.0 * (delta * sw * math.cosh(delta * L) - omega * cw * math.sinh(delta * L)) / w2


def g_basis(k, u, L):
    """奇基：cos^4(pi u / 2L) sin(pi k u / L)"""
    if abs(u) > L:
        return 0.0
    return (math.cos(math.pi * u / (2.0 * L)) ** 4) * math.sin(math.pi * k * u / L)


def hhat_even(k, delta, t, L):
    w = math.pi / L
    tot = 0.0
    for a, c in enumerate(COS4):
        for m in (a - k, a + k):
            nu = m * w
            tot += 0.25 * c * (Jc(delta, nu - t, L) + Jc(delta, nu + t, L))
    return tot


def hhat_odd(k, delta, t, L):
    """∫ g_k(u) e^{delta u} e^{i t u} du 的实部对应的核。

    g_k = cos^4 * sin(k pi u/L)
        = sum_a c_a cos(a pi u/L) * sin(k pi u/L)
        = (1/2) sum_a c_a [ sin((a+k)pi u/L) - sin((a-k)pi u/L) ]
    （用 sinA cosB = 1/2[sin(A+B)+sin(A-B)]）
    乘 e^{delta u} cos(tu)：sin*cos = 1/2[sin((nu+t)u)+sin((nu-t)u)]
    """
    w = math.pi / L
    tot = 0.0
    for a, c in enumerate(COS4):
        for m, sgn in ((a + k, 1.0), (a - k, -1.0)):
            nu = m * w
            tot += 0.25 * c * sgn * (Js(delta, nu + t, L) + Js(delta, nu - t, L))
    return tot


def main():
    print("=" * 88)
    print("算术 / 灵敏度二难　—　数值验证")
    print("=" * 88)
    gammas = load_gammas(80)

    L = 1.0
    k = 2
    print(f"\n[1] 一阶变分 d/d(delta) hhat 在 delta=0 处（L={L}, k={k}）")
    print(f"    {'gamma':>9} {'偶基 hhat':>14} {'偶基一阶':>14} {'奇基 hhat(Re)':>15} {'奇基一阶(Re)':>15}")
    eps = 1e-5
    rows = []
    for g in (gammas[0], gammas[1], gammas[4], gammas[9]):
        e0 = hhat_even(k, 0.0, g, L)
        e1 = (hhat_even(k, eps, g, L) - hhat_even(k, -eps, g, L)) / (2 * eps)
        o0 = hhat_odd(k, 0.0, g, L)
        o1 = (hhat_odd(k, eps, g, L) - hhat_odd(k, -eps, g, L)) / (2 * eps)
        print(f"    {g:>9.3f} {e0:>14.6e} {e1:>14.6e} {o0:>15.6e} {o1:>15.6e}")
        rows.append({'g': g, 'e0': e0, 'e1': e1, 'o0': o0, 'o1': o1})

    print(f"\n    -> 偶基一阶的最大绝对值 = {max(abs(r['e1']) for r in rows):.2e}   (应为 0)")
    print(f"    -> 奇基一阶的最大绝对值 = {max(abs(r['o1']) for r in rows):.2e}   (应非零)")

    print("\n[2] 素数项：偶基 vs 奇基")
    print(f"    {'L':>5} {'素幂数':>7} {'偶基 psum':>16} {'奇基 psum':>16}")
    out2 = []
    for LL in (1.0, 1.5, 2.0, 2.5, 3.0):
        terms = mangoldt_terms(LL)
        pe = 0.0
        po = 0.0
        for n, lp, p, m in terms:
            w = m * lp
            wt = lp / math.sqrt(n)
            pe += wt * (h_basis(k, w, LL) + h_basis(k, -w, LL))   # 偶：2h(w)
            po += wt * (g_basis(k, w, LL) + g_basis(k, -w, LL))   # 奇：h(w)+h(-w)=0
        print(f"    {LL:>5.1f} {len(terms):>7} {pe:>16.6e} {po:>16.6e}")
        out2.append({'L': LL, 'n': len(terms), 'even': pe, 'odd': po})

    print("\n[3] 结论核对：奇基的 Weil 和是否真的与素数无关")
    print("    奇基 psum 应恒为 0（打印值即为证）")

    with open("_dilemma.json", "w", encoding="utf-8") as f:
        json.dump({'L': L, 'k': k, 'rows': rows, 'psum': out2}, f, ensure_ascii=False, indent=1)
    print("\n已写 _dilemma.json")


if __name__ == "__main__":
    main()
