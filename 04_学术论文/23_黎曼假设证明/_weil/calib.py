# -*- coding: utf-8 -*-
"""标定：对同一个 f，比较显式公式两侧，找出正确的符号约定。"""
import json
import numpy as np
from weil_core import make_grid, fhat, arch_kernel

HERE = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\04_学术论文\23_黎曼假设证明"
zeros = np.array(json.load(open(HERE + r"\_web_zeros.json", encoding="utf-8")))

L = 4.0
x, dx, A = make_grid(L, pad_factor=64.0, N=1 << 17)
u = 2 * x / L
m = np.abs(u) < 1
f = np.where(m, (1 - np.clip(u, -1, 1) ** 2) ** 3, 0.0)

freq, H = fhat(f[None, :], dx)
H = H[0]
ghat = np.abs(H) ** 2
print("dt =", 2 * np.pi / A, " tmax =", freq.max())

# ---- 自相关 g(x)，用 fftshift 对齐到 x = -A/2 + j*dx ----
G = np.fft.fftshift(np.fft.ifft(np.abs(H) ** 2).real) / dx
xs = (np.arange(len(G)) - len(G) // 2) * dx
print("g(0) =", G[len(G) // 2], " ∫f² 应等于 =", np.sum(f ** 2) * dx)

# ---- 零点侧 ----
order = np.argsort(freq)
lhs = np.interp(zeros, freq[order], ghat[order]).sum()
print("\nLHS (zeros, 800) =", lhs)

# ---- 极点项 ĝ(i/2)+ĝ(-i/2) = ∫g(e^{x/2}+e^{-x/2})dx ----
msk = np.abs(xs) <= L * 1.0001
pole = np.sum(G[msk] * (np.exp(xs[msk] / 2) + np.exp(-xs[msk] / 2))) * dx
print("pole =", pole)

# ---- 素数侧 ----
NMAX = int(np.exp(L)) + 2
lam = np.zeros(NMAX + 1)
isp = np.ones(NMAX + 1, bool); isp[:2] = False
for i in range(2, NMAX + 1):
    if isp[i]:
        pk = i
        while pk <= NMAX:
            lam[pk] = np.log(i)
            pk *= i
        if i * i <= NMAX:
            isp[i * i::i] = False
ns = np.array([n for n in range(2, NMAX + 1) if lam[n] > 0])
gv = np.interp(np.log(ns), xs, G)
P = np.sum(lam[ns] / np.sqrt(ns) * gv)
print("prime sum P =", P, " (n<=", NMAX, ",", len(ns), "terms)")

# ---- archimedean ----
for variant in ("psi", "logpi-psi", "psi-logpi"):
    Kt = arch_kernel(freq, variant)
    integ = np.sum(ghat * Kt) * (2 * np.pi / A)
    for sgn in (+1, -1):
        rhs = pole + integ / (2 * np.pi) + sgn * 2 * P
        print("%-10s sign=%+d  I=%+.6f  RHS=%+.9f  RHS-LHS=%+.3e" % (
            variant, sgn, integ / (2 * np.pi), rhs, rhs - lhs))

