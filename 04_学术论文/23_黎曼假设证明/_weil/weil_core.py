# -*- coding: utf-8 -*-
"""Weil 显式公式的求积核心（无 FFT，全部 Gauss–Legendre）。

标定后的恒等式（verify() 用 800 个零点验证）：

  Σ_ρ ĝ(γ_ρ) = ĝ(i/2) + ĝ(-i/2) + (1/2π)∫ ĝ(t) K(t) dt − 2 Σ_{n≥1} Λ(n)/√n · g(log n)

  K(t) = Re ψ(1/4 + it/2) − log π
  g = f_i * f_j ,  ĝ(t) = f̂_i(t)·conj(f̂_j(t))
  f 支撑于 [-L/2, L/2] ⇒ 素数侧只有 n ≤ e^L，**有限和**，不需要任何零点就能算 Q(f)。
"""
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import digamma


class WeilEngine:
    def __init__(self, L, nq=480, nt=1600, T=140.0):
        self.L = float(L)
        self.nq, self.nt, self.T = nq, nt, T
        s, w = leggauss(nq)
        self.xq = 0.5 * self.L * s
        self.wq = 0.5 * self.L * w
        st, wt = leggauss(nt)
        self.tq = 0.5 * self.T * (st + 1.0)
        self.wt = 0.5 * self.T * wt
        self.Kt = np.real(digamma(0.25 + 0.5j * self.tq)) - np.log(np.pi)
        self.wK = 2.0 * self.wt * self.Kt / (2 * np.pi)   # 偶延拓到 ℝ
        self._build_primes()

    def _build_primes(self):
        NMAX = int(np.floor(np.exp(self.L))) + 1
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
        self.ns = np.array([n for n in range(2, NMAX + 1) if lam[n] > 0], dtype=float)
        self.logs = np.log(self.ns)
        self.coef = lam[self.ns.astype(int)] / np.sqrt(self.ns)

    # ---------- 基 ----------
    def raw_basis(self, y, K):
        u = 2.0 * np.asarray(y, float) / self.L
        inside = np.abs(u) < 1.0
        uc = np.clip(u, -1.0, 1.0)
        bump = np.where(inside, (1.0 - uc ** 2) ** 3, 0.0)
        out = np.empty((K + 1, len(y)))
        for k in range(K + 1):
            out[k] = bump * np.cos(2 * k * np.arccos(uc))
        return out

    def ortho(self, K):
        """返回混合矩阵 C（(K+1)×(K+1)），使 F = C @ raw_basis 满足 ∫f_i f_j = δ_ij。"""
        S = self.raw_basis(self.xq, K)
        G = (S * self.wq) @ S.T                       # Gram
        ev, V = np.linalg.eigh(G)
        ev = np.maximum(ev, ev.max() * 1e-14)
        return (V * (1.0 / np.sqrt(ev))) @ V.T

    # ---------- 三项 ----------
    def assemble(self, K):
        L = self.L
        R = self.ortho(K)
        F = R @ self.raw_basis(self.xq, K)
        E = np.exp(-1j * np.outer(self.tq, self.xq))
        A = (F * self.wq) @ E.T                       # f̂_i(t_k)
        arch = (A * self.wK) @ np.conj(A).T           # (K+1,K+1)
        a = F @ (self.wq * np.exp(self.xq / 2))
        b = F @ (self.wq * np.exp(-self.xq / 2))
        pole = np.outer(a, a) + np.outer(b, b)
        prime = np.zeros((K + 1, K + 1))
        for c, cf in zip(self.logs, self.coef):
            lo, hi = max(-L / 2, -L / 2 + c), min(L / 2, L / 2 + c)
            if hi <= lo:
                continue
            sgl, wgl = leggauss(48)
            y = 0.5 * (hi - lo) * sgl + 0.5 * (hi + lo)
            wy = 0.5 * (hi - lo) * wgl
            Fy = R @ self.raw_basis(y, K)
            Fyc = R @ self.raw_basis(y - c, K)
            prime += cf * ((Fy * wy) @ Fyc.T)
        M = pole + arch - 2.0 * prime
        return M, dict(pole=pole, arch=arch, prime=prime,
                       A=A, R=R, f=F)

    def fhat_at(self, R, K, t):
        F = R @ self.raw_basis(self.xq, K)
        return (F * self.wq) @ np.exp(-1j * np.outer(self.xq, np.atleast_1d(t)))
