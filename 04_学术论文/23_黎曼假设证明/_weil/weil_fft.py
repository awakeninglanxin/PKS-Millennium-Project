# -*- coding: utf-8 -*-
"""Weil 显式公式的 FFT 求值器。

  Σ_ρ ĝ(γ_ρ) = ĝ(i/2)+ĝ(-i/2) + (1/2π)∫ĝ(t)K(t)dt − 2Σ_{n≤e^L} Λ(n)/√n·g(log n)
  K(t) = Re ψ(1/4+it/2) − log π ,  ĝ_ij(t)=f̂_i(t)·conj(f̂_j(t)) ,  g_ij=f_i*f_j
"""
import numpy as np
from scipy.special import digamma


class FFTWeil:
    def __init__(self, L, A=512.0, N=1 << 19):
        self.L, self.A, self.N = float(L), float(A), int(N)
        self.dx = A / N
        self.x = -A / 2 + np.arange(N) * self.dx
        self.dt = 2 * np.pi / A
        self.t = 2 * np.pi * np.fft.fftfreq(N, d=self.dx)     # 未排序
        self.kern = np.real(digamma(0.25 + 0.5j * self.t)) - np.log(np.pi)
        self.wK = self.dt * self.kern / (2 * np.pi)
        self._primes()

    def _primes(self):
        NMAX = max(int(np.floor(np.exp(self.L))), 2)
        lam = np.zeros(NMAX + 1)
        isp = np.ones(NMAX + 1, bool)
        isp[:2] = False
        for i in range(2, NMAX + 1):
            if isp[i]:
                pk = i
                while pk <= NMAX:
                    lam[pk] = np.log(i)
                    pk *= i
                if i * i <= NMAX:
                    isp[i * i::i] = False
        ns = np.array([n for n in range(2, NMAX + 1) if lam[n] > 0], float)
        self.ns = ns
        self.logs = np.log(ns)
        self.coef = lam[ns.astype(int)] / np.sqrt(ns)

    def raw(self, K):
        return self._raw_at(self.x, K)

    def _raw_at(self, y, K):
        u = 2 * np.asarray(y, float) / self.L
        inside = np.abs(u) < 1
        uc = np.clip(u, -1, 1)
        bump = np.where(inside, (1 - uc ** 2) ** 3, 0.0)
        return np.array([bump * np.cos(2 * k * np.arccos(uc)) for k in range(K + 1)])

    def build(self, K):
        """返回 (M, parts)。M_ij = 显式公式给出的双线性型。"""
        S0 = self.raw(K)
        G = (S0 * self.dx) @ S0.T
        ev, V = np.linalg.eigh(G)
        ev = np.maximum(ev, ev.max() * 1e-13)
        C = (V * (1 / np.sqrt(ev))) @ V.T
        S = C @ S0

        H = np.fft.fft(S, axis=-1) * self.dx        # f̂_i(t)，t 未排序
        # DFT 的相位参考是 j=0 处，即 x=-A/2；乘 e^{i t A/2} 把参考点搬到 x=0
        H = H * np.exp(1j * self.t * self.A / 2)

        mk = np.abs(self.x) <= self.L * (1 + 1e-9)
        # 极点项用 Gauss–Legendre 精确求积（网格矩形法则只有 O(dx²) 精度，会淹没 Q）
        from numpy.polynomial.legendre import leggauss
        sgl, wgl = leggauss(600)
        yq = 0.5 * self.L * sgl
        wq = 0.5 * self.L * wgl
        Rq = self._raw_at(yq, K)
        a_raw = (Rq * wq) @ np.exp(yq / 2)
        b_raw = (Rq * wq) @ np.exp(-yq / 2)
        a = C @ a_raw
        b = C @ b_raw
        pole = np.outer(a, a) + np.outer(b, b)

        arch = (H * self.wK) @ np.conj(H).T
        arch = 0.5 * (arch + np.conj(arch).T)

        P = K + 1
        prime = np.zeros((P, P))
        m = int(self.L / self.dx) + 2
        xg = np.arange(m) * self.dx
        from scipy.interpolate import CubicSpline
        for i in range(P):
            for j in range(i, P):
                gh = H[i] * np.conj(H[j])
                gx = np.fft.ifft(gh).real / self.dx
                vals = CubicSpline(xg, gx[:m], bc_type="natural")(self.logs) \
                    if len(self.logs) > 2 else np.interp(self.logs, xg, gx[:m])
                prime[i, j] = prime[j, i] = float(np.sum(self.coef * vals))

        M = pole + arch.real - 2 * prime
        return 0.5 * (M + M.T), dict(pole=pole, arch=arch.real, prime=prime,
                                     S=S, H=H, C=C)

    def fhat_at(self, H, ts):
        """在任意 t 处求 f̂（用排序后的网格做样条插值）。"""
        from scipy.interpolate import CubicSpline
        o = np.argsort(self.t)
        tt, HH = self.t[o], H[:, o]
        out = np.empty((H.shape[0], len(ts)), complex)
        for i in range(H.shape[0]):
            out[i] = CubicSpline(tt, HH[i].real)(ts) + 1j * CubicSpline(tt, HH[i].imag)(ts)
        return out
