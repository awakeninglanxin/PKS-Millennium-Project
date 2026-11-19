# -*- coding: utf-8 -*-
"""标定 Weil 显式公式的符号约定。

目标：对 even Schwartz h（h = Fourier transform of g，即 g(x) = (1/2pi)∫h(t)e^{ixt}dt），
验证
    Σ_ρ h(γ_ρ) = h(i/2) + h(-i/2) + (1/2π)∫ h(t) K(t) dt − 2 Σ_n Λ(n)/√n · g(log n)
里 K(t) 到底是 Re ψ(1/4+it/2) 还是 log π − Re ψ(...)，以及符号。
"""
import json, math, sys
import mpmath as mp

mp.mp.dps = 30

HERE = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\04_学术论文\23_黎曼假设证明"
zeros = json.load(open(HERE + r"\_web_zeros.json", encoding="utf-8"))
print("zeros:", len(zeros), zeros[0], zeros[-1])

# --- Lambda(n) sieve ---
NMAX = 20000
lam = [mp.mpf(0)] * (NMAX + 1)
primes = []
is_p = [True] * (NMAX + 1)
is_p[0] = is_p[1] = False
for i in range(2, NMAX + 1):
    if is_p[i]:
        primes.append(i)
        pk = i
        while pk <= NMAX:
            lam[pk] = mp.log(i)
            pk *= i
        if i * i <= NMAX:
            for j in range(i * i, NMAX + 1, i):
                is_p[j] = False
print("primes:", len(primes))

# --- test function: h(t) = exp(-t^2/2), g(x) = exp(-x^2/2)/sqrt(2pi) ---
def h(t):
    return mp.e ** (-(t * t) / 2)

def g(x):
    return mp.e ** (-(x * x) / 2) / mp.sqrt(2 * mp.pi)

# LHS over zeros
lhs = mp.mpf(0)
for z in zeros:
    lhs += h(mp.mpf(z))

print("LHS  Sum_rho h(gamma) =", mp.nstr(lhs, 18))

pole = h(mp.mpc(0, 1) / 2) + h(-mp.mpc(0, 1) / 2)
print("pole h(i/2)+h(-i/2)   =", mp.nstr(pole, 18))

# prime side
prime_sum = mp.mpf(0)
for n in range(2, NMAX + 1):
    if lam[n] != 0:
        prime_sum += lam[n] / mp.sqrt(n) * g(mp.log(n))
print("prime 2*Sum           =", mp.nstr(2 * prime_sum, 18))

# archimedean integrals, two candidates
def kernel_true(t):
    return mp.re(mp.digamma(mp.mpf(1) / 4 + mp.mpc(0, 1) * t / 2))

def kernel_alt(t):
    return mp.log(mp.pi) - mp.re(mp.digamma(mp.mpf(1) / 4 + mp.mpc(0, 1) * t / 2))

for name, K in (("Re psi(1/4+it/2)", kernel_true), ("logpi - Re psi", kernel_alt)):
    I = mp.quad(lambda t: h(t) * K(t), [-mp.inf, 0, mp.inf])
    I = I / (2 * mp.pi)
    for sgn in (+1, -1):
        rhs = pole + I + sgn * 2 * prime_sum
        print("%-18s  +2P sign=%+d  I=%s  RHS-LHS=%s" % (
            name, sgn, mp.nstr(I, 10), mp.nstr(rhs - lhs, 6)))
