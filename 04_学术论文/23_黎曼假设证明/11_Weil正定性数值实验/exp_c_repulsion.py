# -*- coding: utf-8 -*-
"""
exp_c_repulsion.py —— (c) 排斥机制的定量实验

思路
----
03 号脚本已验证（对拍 ~1e-16）：

    B_arith(j,k) := (1/2) * A(h_j * h_k)  =  sum_{gamma>0} hhat_j(gamma) hhat_k(gamma)

其中 A 是**纯算术**泛函（只用素幂 p^m <= e^{2L} + Archimedean 积分），
hhat_j(t) = ∫_{-L}^{L} h_j(u) cos(tu) du。

注意这个框架里 hhat 已经把 e^{u/2} 吸收进去了（所以 main 项是 2∫h cosh(u/2)），
也就是说 hhat_j(gamma) 实际是 **rho = 1/2 + i gamma 处的值**。

于是"零点离开临界线"在这套框架里有一个精确写法：

    rho = 1/2 + delta + i gamma   =>   hhat_j(gamma; delta) = ∫ h_j(u) e^{delta u} cos(gamma u) du

**算术侧 B_arith 完全不知道 delta**（它只由素数决定）。所以：

    若真实零点构型里有 delta != 0，则  B_spec(delta) != B_arith
    失配量  R(delta) = || B_arith - B_spec(delta) ||_F  / || B_arith ||_F

R(0) = 0 是恒等式（03 已验证）。R(delta) 对 delta 的增长形状，就是
"排斥机制"的**定量读数**：

  · R 线性增长  -> 排斥是"一阶硬"的：哪怕无限小的离线都立刻违反显式公式
  · R ~ delta^2 -> 排斥是"二阶软"的：一阶被抵消，微小离线几乎不被察觉
  · R 出现零点 / 平台 -> 逆问题有非唯一性，排斥失效

**这是本实验真正回答的问题。** 它不证明 RH，但它把 (c) 从
"必须证明不存在假零点"变成"可以测量的失配函数"。

诚实边界
--------
1. 有限维基（N 个）× 有限零点（前 K 个）：只是子空间上的失配，不是全空间。
2. 只挪一个零点（其余固定在 1/2）：这是"局部单参数变形"，不是全局重排。
   全局重排 = 逆问题病态性，本实验**不**排除。
3. 算术侧与谱侧在 delta=0 相等，是 03 已数值验证的事实；本实验只是把它参数化。
"""

import math
import os
import json
import importlib.util

import numpy as np
from scipy.integrate import quad

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

_spec = importlib.util.spec_from_file_location("weil01", "01_显式公式与Weil二次型实验.py")
weil = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(weil)

h_basis = weil.h_basis
hhat_closed = weil.hhat_closed
mangoldt_terms = weil.mangoldt_terms
theta_prime = weil.theta_prime


# ---------------------------------------------------------------
# 带 delta 的核： J(delta, omega) = ∫_{-L}^{L} e^{delta u} cos(omega u) du
# ---------------------------------------------------------------
def J(delta, omega, L):
    w2 = delta * delta + omega * omega
    if abs(w2) < 1e-300:
        return 2.0 * L
    cw, sw = math.cos(omega * L), math.sin(omega * L)
    sh, ch = math.sinh(delta * L), math.cosh(delta * L)
    return 2.0 * (delta * cw * sh + omega * sw * ch) / w2


COS4 = (3.0 / 8.0, 1.0 / 2.0, 1.0 / 8.0)


def hhat_delta(k, delta, t, L):
    """∫ h_k(u) e^{delta u} cos(tu) du 的闭式（h_k = cos^4(pi u/2L) cos(pi k u/L)）。"""
    w = math.pi / L
    tot = 0.0
    for a, c in enumerate(COS4):
        for m in (a - k, a + k):
            nu = m * w
            tot += 0.25 * c * (J(delta, nu - t, L) + J(delta, nu + t, L))
    return tot


def selfcheck_hhat():
    """delta=0 时必须退回 weil.hhat_closed。"""
    worst = 0.0
    for L in (1.0, 1.7):
        for k in (0, 1, 3):
            for t in (0.0, 5.0, 14.13, 60.0):
                a = hhat_delta(k, 0.0, t, L)
                b = hhat_closed(k, L, t)
                worst = max(worst, abs(a - b))
    return worst


# ---------------------------------------------------------------
# 算术侧（复用 03 的逻辑）
# ---------------------------------------------------------------
def moment_C(k, L):
    v, _ = quad(lambda u: h_basis(k, u, L) * math.cosh(u / 2.0), -L, L, limit=200)
    return v


def conv_hh(j, k, L, w):
    lo, hi = max(-L, w - L), min(L, w + L)
    if hi <= lo:
        return 0.0
    v, _ = quad(lambda u: h_basis(j, u, L) * h_basis(k, w - u, L), lo, hi, limit=200)
    return v


def arch_pair(j, k, L, T=300.0):
    v, _ = quad(lambda t: theta_prime(t) * hhat_closed(j, L, t) * hhat_closed(k, L, t),
                0.0, T, limit=600, epsabs=1e-15, epsrel=1e-13)
    return v / math.pi


def arith_B(N, L):
    mom = [moment_C(k, L) for k in range(N)]
    terms = mangoldt_terms(2.0 * L)
    G = np.zeros((N, N))
    for j in range(N):
        for k in range(j, N):
            B = mom[j] * mom[k]
            for n, lp, p, m in terms:
                B -= (lp / math.sqrt(n)) * conv_hh(j, k, L, math.log(n))
            B += arch_pair(j, k, L)
            G[j, k] = G[k, j] = B
    return G


# ---------------------------------------------------------------
# 谱侧：注入 delta
# ---------------------------------------------------------------
def spec_B(N, L, gammas, K, shift_index=None, delta=0.0):
    K = min(K, len(gammas))
    F = np.zeros((K, N))
    for n in range(K):
        g = gammas[n]
        dd = delta if (shift_index is not None and n == shift_index) else 0.0
        for j in range(N):
            F[n, j] = hhat_delta(j, dd, g, L) if dd else hhat_closed(j, L, g)
    return F.T @ F


def load_gammas(K=300):
    from mpmath import zetazero, im, mp
    mp.dps = 18
    return [float(im(zetazero(n))) for n in range(1, K + 1)]


# ---------------------------------------------------------------
def main():
    print("=" * 84)
    print("(c) 排斥机制：把「零点离开临界线」写成单参数 delta，量失配 R(delta)")
    print("=" * 84)

    sc = selfcheck_hhat()
    print(f"[自检] delta=0 时 hhat_delta vs hhat_closed 最大偏差 = {sc:.2e}")
    if sc > 1e-9:
        print("  !! 闭式核与 01 号不一致，停止")
        return

    gammas = load_gammas(300)
    print(f"[零点] 前 300 个，gamma_1 = {gammas[0]:.6f}, gamma_300 = {gammas[-1]:.3f}\n")

    N = 5
    results = {}

    for L in (1.0, 1.5, 2.0):
        Bar = arith_B(N, L)
        nrm = np.linalg.norm(Bar, 'fro')

        # delta=0 基线
        B0 = spec_B(N, L, gammas, 300)
        base = np.linalg.norm(Bar - B0, 'fro') / nrm
        print(f"--- L={L}  N={N}  ||B_arith||_F={nrm:.4e} ---")
        print(f"    delta=0 基线失配 = {base:.3e}   (03 号对拍量级)")

        rows = []
        for idx, gname in ((0, "gamma_1"), (4, "gamma_5")):
            print(f"    挪动 {gname} = {gammas[idx]:.4f}")
            print(f"    {'delta':>7} {'R(delta)':>13} {'R/R0-1':>12} {'lambda_min':>14}")
            prev = None
            for delta in (0.0, 0.005, 0.01, 0.02, 0.05, 0.10, 0.20, 0.30, 0.40):
                B = spec_B(N, L, gammas, 300, shift_index=idx, delta=delta)
                R = np.linalg.norm(Bar - B, 'fro') / nrm
                lm = float(np.linalg.eigvalsh(B)[0])
                ratio = (R / base) if base > 0 else float('nan')
                print(f"    {delta:>7.3f} {R:>13.4e} {ratio:>12.1f} {lm:>14.3e}")
                rows.append({'delta': delta, 'R': R, 'lmin': lm})
            print()

        results[f"L{L}"] = {'N': N, 'base': base, 'nrm': nrm,
                            'gammas': [gammas[0], gammas[4]],
                            'rows': rows}

    with open("_c_repulsion.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print("已写 _c_repulsion.json")


if __name__ == "__main__":
    main()
