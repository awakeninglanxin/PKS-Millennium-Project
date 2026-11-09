# -*- coding: utf-8 -*-
"""
sigma_weil.py —— 带 sigma 的 Weil 显式公式（自检 + 标定）

⚠️ 已废弃（2026-11-05 23:18 判定），不要在此基础上继续写东西。
   失败模式：自建的这套"绝对归一化"在 L <= 0.5（只剩 Archimedean 项）时
   needC 精确等于 2/pi，说明常数项与 arch 系数都对；但 L >= 0.8 起开始偏
   （L=1.0 -> 0.6378，L=3.0 -> 0.7194），偏差 0.1%~4%。
   已逐项排除：LHS 对 K=200/400/600/800 完全收敛、素幂求和范围 e^L 与 e^{2L}
   结果一致、arch 改用 400 段分段积分数值不变 —— 偏差出在归一化重构本身。
   ✅ 正确的路子：直接用 03 号已验证的那条恒等式
        (1/2)·A(h_j * h_k) = sum_{gamma>0} hhat_j(gamma)·hhat_k(gamma)   （对到 1e-16）
      在右边把 hhat(gamma) 换成带 sigma 偏移的 hhat(gamma; delta)，
      走相对框架量失配，不要另起一套绝对公式。见 exp_c_repulsion.py。

目的（以下为原始设计，保留备查）
----
项目里 01/03 号脚本用的是"只含 gamma"的形式：
    A(h) = 2*sum_{gamma>0} hhat(gamma),   hhat(t) = ∫ h(u) cos(tu) du
它天生把零点写成 1/2+i*gamma，也就是**预设了 RH**，看不见 sigma。

要检验 (c) 排斥机制，必须用能对上任意 rho = sigma + i t 求值的形式：
    H(sigma, t) = ∫_{-L}^{L} h(u) e^{sigma u} cos(tu) du
标准 Weil 显式公式（Bombieri 归一化，h 实偶、支撑 [-L,L]）：

    sum_rho H(sigma_rho, t_rho)
        = H(0,0) + H(1,0)
          - 2 * sum_{p^m <= e^L} (log p / p^{m/2}) * h(m log p)
          + C_arch * ∫_0^inf H(1/2, t) theta'(t) dt

本脚本要做两件事：
1. 数值标定常数 C_arch（理论值 2/pi，但要实测确认）；
2. 用真实 800 零点验证恒等式，给出残差；并对比 01 号脚本的 A(h)。
"""

import math
import json
from mpmath import mp, digamma, zetazero, im

mp.dps = 25

HERE = "."
ZEROS = None


# ---------------------------------------------------------------
# 闭式核： J(sigma, omega) = ∫_{-L}^{L} e^{sigma u} cos(omega u) du
# ---------------------------------------------------------------
def J(sigma, omega, L):
    w2 = sigma * sigma + omega * omega
    if abs(w2) < 1e-300:
        return 2.0 * L
    cw, sw = math.cos(omega * L), math.sin(omega * L)
    sh, ch = math.sinh(sigma * L), math.cosh(sigma * L)
    return 2.0 * (sigma * cw * sh + omega * sw * ch) / w2


def h_basis(k, u, L):
    """cos^4(pi u / 2L) * cos(pi k u / L)，偶，支撑 [-L,L]。"""
    if abs(u) > L:
        return 0.0
    return (math.cos(math.pi * u / (2.0 * L)) ** 4) * math.cos(math.pi * k * u / L)


# cos^4 展开系数
COS4 = (3.0 / 8.0, 1.0 / 2.0, 1.0 / 8.0)   # cos^4(x) = 3/8 + 1/2 cos2x + 1/8 cos4x


def H(k, sigma, t, L):
    """H(sigma,t) = ∫ h_k(u) e^{sigma u} cos(tu) du，闭式。

    h_k = cos^4(pi u/2L) cos(pi k u/L)
        = sum_a c_a cos(a pi u/L) cos(k pi u/L)
        = (1/2) sum_a c_a [cos((a-k)pi u/L) + cos((a+k)pi u/L)]
    再乘 e^{sigma u} cos(tu)，用 cos*cos = (cos(-)+cos(+))/2 拆开。
    """
    w = math.pi / L
    tot = 0.0
    for a, c in enumerate(COS4):
        for m in (a - k, a + k):
            nu = m * w
            tot += 0.5 * c * 0.5 * (J(sigma, nu - t, L) + J(sigma, nu + t, L))
    return tot


# ---------------------------------------------------------------
# 算术侧
# ---------------------------------------------------------------
def primes_upto(x):
    n = int(math.floor(x))
    if n < 2:
        return []
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    return [i for i in range(2, n + 1) if sieve[i]]


def mangoldt_terms(L):
    """返回 (n, log p, p, m)，覆盖 n = p^m <= e^L。"""
    out = []
    for p in primes_upto(math.exp(L) + 1e-9):
        lp = math.log(p)
        m, n = 1, p
        while n <= math.exp(L) + 1e-9:
            out.append((n, lp, p, m))
            n *= p
            m += 1
            if m > 200:
                break
    out.sort(key=lambda z: z[0])
    return out


def theta_prime(t):
    return float(0.5 * digamma(0.25 + 0.5j * t).real) - 0.5 * math.log(math.pi)


# ---------------------------------------------------------------
# 主自检
# ---------------------------------------------------------------
def load_zeros(n=800):
    with open("../_web_zeros.json", encoding="utf-8") as f:
        z = json.load(f)
    return [float(x) for x in z[:n]]


def main():
    gammas = load_zeros(800)
    print(f"零点 {len(gammas)} 个，gamma_1={gammas[0]:.6f}, gamma_max={gammas[-1]:.3f}")

    from scipy.integrate import quad

    for L, K in ((1.0, 800), (2.0, 800), (2.5, 800)):
        k = 0
        # LHS：sum over rho。零点全在 1/2 上且成对 -> 2 * sum_{gamma>0}
        lhs = 2.0 * sum(H(k, 0.5, g, L) for g in gammas[:K])

        # 常数项
        c00 = H(k, 0.0, 0.0, L)
        c10 = H(k, 1.0, 0.0, L)

        # psum
        psum = 0.0
        terms = mangoldt_terms(L)
        for n, lp, p, m in terms:
            psum += 2.0 * (lp / math.sqrt(n)) * h_basis(k, m * lp, L)

        # arch
        arch_int, _ = quad(lambda t: H(k, 0.5, t, L) * theta_prime(t),
                           0.0, 400.0, limit=400, epsabs=1e-15, epsrel=1e-13)

        print(f"\n=== L={L}  e^L={math.exp(L):.3f}  素幂 {len(terms)} 个 ===")
        print(f"  LHS 2*sum H(1/2,g)  = {lhs:+.12e}")
        print(f"  H(0,0)              = {c00:+.12e}")
        print(f"  H(1,0)              = {c10:+.12e}")
        print(f"  psum                = {psum:+.12e}")
        print(f"  arch_int (C=1)      = {arch_int:+.12e}")
        const = c00 + c10
        # 求 C_arch 使 const - psum + C*arch_int = lhs
        need = lhs - (const - psum)
        if abs(arch_int) > 1e-30:
            print(f"  需要的 C_arch       = {need/arch_int:+.9f}   (理论 2/pi = {2/math.pi:.9f})")
        print(f"  残差 (C=2/pi)       = {lhs - (const - psum + (2/math.pi)*arch_int):+.3e}")


if __name__ == "__main__":
    main()
