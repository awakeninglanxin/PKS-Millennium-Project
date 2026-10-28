# -*- coding: utf-8 -*-
"""
真 NS 伪谱演化求解器（完成度推进 · 模块 3/4）
==============================================

目的：把主论文 §9.2「优先级 0」那条限制——**单帧、未演化**——去掉。

方程（Clay 备选 A/B 的条件）
----------------------------
    ∂_t u + (u·∇)u = −∇p + νΔu ,   ∇·u = 0 ,   f ≡ 0        （周期盒 T³）

谱形式（Leray 投影已吸收压力）
    ∂_t û = P[ −(u·∇)u ]^  − ν|k|² û ,      P_ij = δ_ij − k_i k_j/|k|²

数值设置
--------
  · 空间：傅里叶谱（周期 [0,2π)³），2/3 去混 + Nyquist 平面清零
  · 时间：显式 RK4
  · 每步后场严格无散（投影 + 去混都在谱上完成）

监控量（每 every 步采样一次）
----------------------------
  E(t)        动能                ‖ω‖_∞(t)      BKM 被积函数
  BKM(t)      ∫₀ᵗ‖ω‖_∞ ds         ⟨Q̂⟩(t)、⟨χ̂⟩(t)、⟨μ⟩(t)
  ⟨|∇ξ|²⟩(t)  方向场扭曲度        ⟨α⟩(t)        沿涡度拉伸率
  max|∇·u|    无散度自检（必须 < 1e-8 才采信）

⚠️ 低分辨率短时间演化**不能**判定爆破与否，只能看判据的时间趋势。
   数值证据 ≠ 证明。
"""

import argparse
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import _diagnostics as dg          # noqa: E402
import _scale_invariance as si     # noqa: E402

# FFT 后端：scipy 比 numpy 快约 2.4×（实测 64³ 批量 12.1 ms vs 29.0 ms）
try:
    from scipy.fft import fftn as _fftn, ifftn as _ifftn
    _FFT_BACKEND = 'scipy.fft'
except ImportError:                                   # pragma: no cover
    _fftn, _ifftn = np.fft.fftn, np.fft.ifftn
    _FFT_BACKEND = 'numpy.fft'


class NSSolver:
    """三维不可压 NS 的傅里叶伪谱求解器（f = 0）。"""

    def __init__(self, n, nu, dealias=True):
        self.n = n
        self.nu = nu
        KX, KY, KZ = dg._kgrid(n)
        self.K = np.stack([KX, KY, KZ])
        self.ksq = (self.K ** 2).sum(0)
        self.ksq_safe = np.where(self.ksq == 0, 1.0, self.ksq)

        m = np.stack([np.abs(KX), np.abs(KY), np.abs(KZ)]).max(0)
        keep = np.ones((n, n, n), dtype=bool)
        if dealias:
            keep &= (m < n / 3.0)          # 2/3 去混
        keep &= ~((np.abs(KX) == n // 2) | (np.abs(KY) == n // 2)
                  | (np.abs(KZ) == n // 2))  # 保厄米
        self.mask = keep
        self.kmax = float(np.abs(self.K)[:, keep].max()) if keep.any() else 1.0

    # ---------- 基本变换 ----------
    def to_phys(self, uhat):
        """(3,n,n,n) → 物理空间；也接受标量场 (n,n,n)。"""
        if uhat.ndim == 3:
            return np.real(_ifftn(uhat))
        return np.real(_ifftn(uhat, axes=(1, 2, 3)))

    def to_spec(self, u):
        if u.ndim == 3:
            return _fftn(u)
        return _fftn(u, axes=(1, 2, 3))

    def project(self, v_hat):
        kdot = (self.K * v_hat).sum(0)
        return v_hat - self.K * kdot / self.ksq_safe

    # ---------- 右端项 ----------
    def rhs(self, uhat):
        u = self.to_phys(uhat)
        # 一次批量反变换算出全部 9 个 ∂_j u_i（比 3 次调用少 Python 开销）
        g = np.empty((9,) + uhat.shape[1:], dtype=complex)
        for i in range(3):
            for j in range(3):
                g[3 * i + j] = 1j * self.K[j] * uhat[i]
        du = np.real(_ifftn(g, axes=(1, 2, 3))).reshape((3, 3) + uhat.shape[1:])
        nl = -np.einsum('j...,ij...->i...', u, du)      # −(u·∇)u
        P = self.project(self.to_spec(nl))
        P *= self.mask
        P[0, 0, 0] = 0.0
        return P - self.nu * self.ksq * uhat

    # ---------- 解析度自检 ----------
    def resolution(self, uhat, eps):
        """
        返回 (η, k_max·η, 判定)。
        η = (ν³/ε)^{1/4} 为 Kolmogorov 尺度；k_max·η ≥ 1 才算**解析**，
        ≥ 1.5 才算良解析。低于 1 ⇒ 小尺度被数值截断，任何"近爆破"结论无效。
        """
        if not np.isfinite(eps) or eps <= 0:
            return float('nan'), float('nan'), '—'
        eta = (self.nu ** 3 / eps) ** 0.25
        r = self.kmax * eta
        verdict = '✅ 良解析' if r >= 1.5 else ('✅ 勉强解析' if r >= 1.0
                                                else '❌ 欠解析')
        return float(eta), float(r), verdict

    # ---------- 时间推进 ----------
    def dt_safe(self, uhat, cfl=0.35):
        u = self.to_phys(uhat)
        umax = float(np.abs(u).max()) + 1e-12
        return cfl * min(2.8 / (self.kmax * umax),
                         2.8 / max(self.nu * self.kmax ** 2, 1e-30))

    def step(self, uhat, dt):
        k1 = self.rhs(uhat)
        k2 = self.rhs(uhat + 0.5 * dt * k1)
        k3 = self.rhs(uhat + 0.5 * dt * k2)
        k4 = self.rhs(uhat + dt * k3)
        out = uhat + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        return self.project(out) * self.mask

    # ---------- 诊断 ----------
    def energy(self, uhat):
        u = self.to_phys(uhat)
        return float(0.5 * (u ** 2).sum() / u[0].size)

    def omega_linf(self, uhat):
        curl = np.empty_like(uhat)
        kx, ky, kz = self.K
        curl[0] = 1j * (ky * uhat[2] - kz * uhat[1])
        curl[1] = 1j * (kz * uhat[0] - kx * uhat[2])
        curl[2] = 1j * (kx * uhat[1] - ky * uhat[0])
        w = self.to_phys(curl)
        return float(np.sqrt((w ** 2).sum(0)).max())

    def max_div(self, uhat):
        d = 1j * (self.K * uhat).sum(0)
        return float(np.abs(self.to_phys(d)).max())


def initial_condition(name, n, u_rms=1.0):
    from _run_advance import FIELDS
    fn, tag = FIELDS[name]
    u = dg.leray_project(fn(n))
    cur = np.sqrt((u ** 2).sum() / u[0].size / 3.0)
    if cur > 0:
        u = u * (u_rms / cur)
    return u, tag


def run(a):
    u, tag = initial_condition(a.ic, a.n)
    s = NSSolver(a.n, a.nu)
    uhat = s.to_spec(u)
    uhat = s.project(uhat) * s.mask

    div0 = s.max_div(uhat)
    print('=' * 92)
    print('真 NS 伪谱演化（f ≡ 0）')
    print(f'  初值：{tag}    分辨率 {a.n}³    ν = {a.nu:.2e}   λ = {a.lam}')
    print(f'  去混后 k_max = {s.kmax:.2f}    初值无散自检 max|∇·u| = {div0:.2e}')
    print(f'  目标 T = {a.T}    dt = {a.dt}    采样间隔 {a.every} 步')
    print('=' * 92)

    hdr = (f'{"t":>7}{"E":>12}{"‖ω‖_∞":>12}{"BKM":>12}'
           f'{"⟨Q̂⟩":>13}{"⟨χ̂⟩":>13}{"⟨μ⟩":>10}'
           f'{"⟨|∇ξ|²⟩":>12}{"⟨α⟩":>12}{"div":>9}')
    print(hdr)
    print('-' * 92)

    t = 0.0
    bkm = 0.0
    om_prev = s.omega_linf(uhat)
    rows = []
    t0 = time.time()
    next_sample = 0
    istep = 0

    prev = [None]          # (t, E) 用于估计耗散率 ε

    def sample(t, om, bkm):
        uu = s.to_phys(uhat)
        st = si.stats(uu, lam=a.lam, nu=a.nu)
        dv = s.max_div(uhat)
        E = s.energy(uhat)
        if prev[0] is not None and t > prev[0][0]:
            eps = -(E - prev[0][1]) / (t - prev[0][0])
        else:
            eps = float('nan')
        eta, keta, verdict = s.resolution(uhat, eps)
        prev[0] = (t, E)
        rows.append(dict(t=t, E=E, omega_Linf=om, BKM=bkm,
                         Qhat=st['Qhat'], chihat=st['chihat'], mu=st['mu'],
                         gxi2=st['gxi2'], alpha=st['alpha'], div=dv,
                         eps=eps, eta=eta, kmax_eta=keta))
        print(f'{t:>7.3f}{E:>12.5e}{om:>12.5e}{bkm:>12.5e}'
              f'{st["Qhat"]:>13.4e}{st["chihat"]:>13.4e}{st["mu"]:>10.4f}'
              f'{st["gxi2"]:>12.4e}{st["alpha"]:>12.4e}{dv:>9.1e}')

    while t < a.T - 1e-12:
        dt = min(a.dt, s.dt_safe(uhat))
        uhat = s.step(uhat, dt)
        t += dt
        istep += 1
        om = s.omega_linf(uhat)
        bkm += 0.5 * (om + om_prev) * dt
        om_prev = om
        if istep >= next_sample:
            sample(t, om, bkm)
            next_sample = istep + a.every

    sample(t, s.omega_linf(uhat), bkm)
    el = time.time() - t0

    print('-' * 92)
    print(f'完成：{istep} 步，耗时 {el:.1f} s（{el/max(istep,1)*1000:.1f} ms/步）')
    if rows:
        om0 = rows[0]['omega_Linf']
        om1 = rows[-1]['omega_Linf']
        print(f'‖ω‖_∞ : {om0:.4e} → {om1:.4e}   '
              f'（比 {om1/om0:.3f}）')
        print(f'BKM 积分（梯形）终点 = {rows[-1]["BKM"]:.4e}')
        qs = [r['Qhat'] for r in rows]
        print(f'⟨Q̂⟩   : 起 {qs[0]:.4e} → 终 {qs[-1]:.4e}   '
              f'（min {min(qs):.4e} / max {max(qs):.4e}）⚠️ 规范相关量')
        cs = [r['chihat'] for r in rows]
        print(f'⟨χ̂⟩   : 起 {cs[0]:.4e} → 终 {cs[-1]:.4e}   '
              f'（min {min(cs):.4e} / max {max(cs):.4e}）')
        ms = [r['mu'] for r in rows]
        print(f'⟨μ⟩   : 起 {ms[0]:.4f} → 终 {ms[-1]:.4f}   '
              f'（min {min(ms):.4f} / max {max(ms):.4f}）')
        dv = max(r['div'] for r in rows)
        print(f'无散度自检 max|∇·u| = {dv:.2e}'
              + ('   ✅' if dv < 1e-8 else '   ⚠️'))
        ke = [r['kmax_eta'] for r in rows if np.isfinite(r['kmax_eta'])]
        if ke:
            print(f'解析度 k_max·η : 最小 {min(ke):.3f} / 最大 {max(ke):.3f}'
                  f'   （≥1.5 良解析，<1 欠解析）   '
                  + ('✅ 全程可解析' if min(ke) >= 1.0
                     else '❌ 存在欠解析时段，该组不能用作判据'))
    print('=' * 92)
    print('⚠️ 低分辨率短时演化不能判定爆破与否，只能看判据趋势。数值证据 ≠ 证明。')
    print('=' * 92)

    if a.out:
        import csv
        with open(a.out, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f'CSV 已写入：{a.out}')
