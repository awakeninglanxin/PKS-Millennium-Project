# -*- coding: utf-8 -*-
"""
NS 正则性诊断监控器  (A/B 命题数值判据配套工具)
=================================================

从三维不可压速度场快照 u(x) 出发，计算主论文 §5/§7 需要的全部可观测判据：

  基础量      ω = curl u,  |ω|,  ξ = ω/|ω|,  S = sym ∇u
  涨落量      α = ξ·S·ξ              （沿涡度方向的拉伸率）
              |∇ξ|²                  （方向场弯曲度 = 几何耗散强度）
  压力量      p（解 Poisson）, H = ∇∇p,  H_tf = H − (trH/3)·I
  跨块耦合    Q = e₂ · H_tf · e₁      ★ 核心判据
  尺度量      ℓ_r, ℓ_z                 （涡核径向/轴向尺度）
  雷诺数      Re_r, Re_z, Re_θ
  爆破量      ‖ω‖_∞                   （BKM 积分被积函数）

用法
----
  # 自带 demo（ABC 流 / Taylor–Green 流），不需要外部数据
  python _diagnostics.py --demo abc
  python _diagnostics.py --demo tg

  # 读自己的快照：.npy，形状 (3, Nx, Ny, Nz)，周期性立方域 [0,2π)^3
  python _diagnostics.py --field snap_0007.npy --nu 1e-4

判定阈值（详见 03_数值判据与证伪实验.md）
------------------------------------------
  ⟨Q⟩ 持续为负且幅度增长        → 支持"耗尽"⇒ 支持路线 β（A 成立）
  ⟨Q⟩ → 0 且 ‖ω‖_∞ 开始对数发散  → 支持猜想 Ω（路线 α，爆破）
  Re_θ/Re_r 之比持续放大         → 角向扇区失稳（C/D 型指纹）

注意：本脚本是**诊断工具**，不构成任何证明。数值证据 ≠ 证明。
"""

import argparse
import sys
import numpy as np

# ----------------------------------------------------------------------
# 谱微分工具（周期立方域，边长 L = 2π）
# ----------------------------------------------------------------------
L = 2.0 * np.pi


def _kvec(n, L=L):
    """一维波数：m = 0..n-1 经 fftfreq 折叠为 0,1,...,-2,-1 后乘 2π/L。"""
    m = np.fft.fftfreq(n, d=1.0 / n)
    return 2.0 * np.pi * m / L


def _kgrid(n):
    kx = _kvec(n)
    KX, KY, KZ = np.meshgrid(kx, kx, kx, indexing='ij')
    return KX, KY, KZ


def spectral_grad(fhat, KX, KY, KZ):
    """返回 (∂x f, ∂y f, ∂z f) 的物理空间值，fhat 为 f 的 FFT。"""
    return (np.real(np.fft.ifftn(1j * KX * fhat)),
            np.real(np.fft.ifftn(1j * KY * fhat)),
            np.real(np.fft.ifftn(1j * KZ * fhat)))


# ----------------------------------------------------------------------
# Leray 投影（谱，周期域，去掉散度）
# ----------------------------------------------------------------------
def leray_project(u):
    """
    把任意场投影到散度自由子空间：û ← û − (k·û)k/|k|²。

    ⚠️ Nyquist 陷阱（本函数已处理，勿删）：
    用 np.fft 的整数波数做投影时，m_i = n/2 的分量在网格上自配对
    （e^{iπx} 与 e^{−iπx} 在 x_j=2πj/n 上完全相同），于是投影后
    的谱不再严格厄米对称，np.real(ifftn(...)) 会丢掉真实信息
    （实测相对误差可达 1e-3，远大于机器精度）。
    解决办法：把 Nyquist 平面（任一方向 |k| = n/2）清零。
    被清掉的只是最高频的一层，且清掉后仍满足 ∇·u = 0。
    """
    n = u.shape[1]
    KX, KY, KZ = _kgrid(n)
    k = np.stack([KX, KY, KZ])
    ksq = (k ** 2).sum(0)
    ksq_safe = np.where(ksq == 0, 1.0, ksq)
    uhat = np.stack([np.fft.fftn(u[i]) for i in range(3)])
    kdotu = (k * uhat).sum(0)
    out = uhat - k * kdotu / ksq_safe
    nyq = ((np.abs(KX) == n // 2) | (np.abs(KY) == n // 2)
           | (np.abs(KZ) == n // 2))
    out[:, nyq] = 0.0
    return np.stack([np.real(np.fft.ifftn(out[i])) for i in range(3)])


def max_div(u):
    """返回 max |∇·u|，用于无散度自检。"""
    n = u.shape[1]
    KX, KY, KZ = _kgrid(n)
    d = 0.0
    for i, K in enumerate((KX, KY, KZ)):
        d = d + np.real(np.fft.ifftn(1j * K * np.fft.fftn(u[i])))
    return float(np.abs(d).max())


# ----------------------------------------------------------------------
# 主诊断
# ----------------------------------------------------------------------
def diagnose(u, nu=1e-4, lam=0.5, k_scalar=None):
    """
    u : ndarray, shape (3, N, N, N)  — 周期性立方域上的速度场
    nu: 运动粘性
    lam: 强涡度集阈值 ‖ω‖ ≥ lam·max‖ω‖
    返回 dict，含全部判据
    """
    assert u.ndim == 4 and u.shape[0] == 3, "u 需为 (3,N,N,N)"
    n = u.shape[1]
    KX, KY, KZ = _kgrid(n)

    uhat = [np.fft.fftn(u[i]) for i in range(3)]

    # --- 速度梯度 ∂_j u_i -------------------------------------------
    du = np.empty((3, 3, n, n, n))
    for i in range(3):
        gx, gy, gz = spectral_grad(uhat[i], KX, KY, KZ)
        du[i, 0], du[i, 1], du[i, 2] = gx, gy, gz     # du[i,j] = ∂_j u_i

    # --- 涡量 ω = ∇ × u ---------------------------------------------
    omega = np.stack([
        du[2, 1] - du[1, 2],      # ∂_y u_z − ∂_z u_y
        du[0, 2] - du[2, 0],      # ∂_z u_x − ∂_x u_z
        du[1, 0] - du[0, 1],      # ∂_x u_y − ∂_y u_x
    ])
    om_abs = np.sqrt((omega ** 2).sum(0))
    om_max = float(om_abs.max())
    safe = np.maximum(om_abs, 1e-300)
    xi = omega / safe                                  # 方向场 ξ

    # --- 对称应变率 S = sym ∇u --------------------------------------
    S = 0.5 * (du + np.transpose(du, (1, 0, 2, 3, 4)))

    # --- α = ξ·S·ξ ---------------------------------------------------
    alpha = np.einsum('i...,ij...,j...->...', xi, S, xi)

    # --- |∇ξ|² --------------------------------------------------------
    grad_xi_sq = np.zeros_like(alpha)
    for i in range(3):
        for j in range(3):
            d = np.real(np.fft.ifftn(1j * (KX if j == 0 else KY if j == 1
                                           else KZ) * np.fft.fftn(xi[i])))
            grad_xi_sq += d ** 2

    # --- 压力 p 与 Hessian H（谱精确）-------------------------------
    # Δp = −∂ᵢ∂ⱼ(uᵢ uⱼ)  ⇒  p̂ = −kᵢkⱼ F[uᵢuⱼ] / k²
    uu_hat = np.empty((3, 3, n, n, n), dtype=complex)
    for a in range(3):
        for b in range(3):
            uu_hat[a, b] = np.fft.fftn(u[a] * u[b])
    ksq = KX ** 2 + KY ** 2 + KZ ** 2
    ksq_safe = np.where(ksq == 0, 1.0, ksq)
    num = np.zeros((n, n, n), dtype=complex)
    for a in range(3):
        for b in range(3):
            ka = (KX, KY, KZ)[a]
            kb = (KX, KY, KZ)[b]
            num -= ka * kb * uu_hat[a, b]
    phat = num / ksq_safe
    phat[0, 0, 0] = 0.0

    # Ĥij = −ki kj p̂ = ki kj ka kb F[ua ub] / k²
    H = np.empty((3, 3, n, n, n))
    for i in range(3):
        for j in range(3):
            ki = (KX, KY, KZ)[i]
            kj = (KX, KY, KZ)[j]
            H[i, j] = np.real(np.fft.ifftn(ki * kj * phat))
    trH = H[0, 0] + H[1, 1] + H[2, 2]
    H_tf = H.copy()
    for i in range(3):
        H_tf[i, i] -= trH / 3.0                        # 迹自由部分

    # --- 横截面内标架 (e₁, e₂)：对角化 S 在 ξ⊥ 上的投影 -------------
    ref = np.zeros_like(xi)
    ref[0] = 1.0
    # 若 ξ 几乎平行于 x 轴则换参考轴
    par = np.abs(xi[0]) > 0.9
    ref[0][par] = 0.0
    ref[1][par] = 1.0
    p1 = ref - xi * np.einsum('i...,i...->...', ref, xi)
    p1 /= np.maximum(np.linalg.norm(p1, axis=0), 1e-300)
    p2 = np.cross(xi, p1, axisa=0, axisb=0, axisc=0)

    def quad(a, b, T):
        return np.einsum('i...,ij...,j...->...', a, T, b)

    a11 = quad(p1, p1, S)
    a12 = quad(p1, p2, S)
    a22 = quad(p2, p2, S)
    # 2×2 对称阵 [[a11,a12],[a12,a22]] 的闭式特征分解
    theta = 0.5 * np.arctan2(2.0 * a12, a11 - a22)
    ct, st = np.cos(theta), np.sin(theta)
    e1 = ct * p1 + st * p2                             # 主应变方向（大）
    e2 = -st * p1 + ct * p2                            # 次方向（小）

    # --- ★ Q = e₂ · H_tf · e₁ ----------------------------------------
    Q = np.einsum('i...,ij...,j...->...', e2, H_tf, e1)

    # --- 尺度估计（Taylor 微尺度型）---------------------------------
    om2 = float((om_abs ** 2).sum())
    gx, gy, gz = (np.real(np.fft.ifftn(1j * K * np.fft.fftn(om_abs)))
                  for K in (KX, KY, KZ))
    g_om2 = float((gx ** 2 + gy ** 2 + gz ** 2).sum())
    l_r = np.sqrt(om2 / max(g_om2, 1e-300))            # 各向同性微尺度
    g_omz2 = float((gz ** 2).sum())
    l_z = np.sqrt(om2 / max(g_omz2, 1e-300))
    l_r_eff = float(l_r) / max(float(l_z), 1e-300) ** 0 * 1.0
    # 速度与角向速度的量级
    u_max = float(np.abs(u).max())
    xg, yg = np.meshgrid(np.arange(n), np.arange(n), indexing='ij')
    xg = xg[:, :, None] * L / n
    yg = yg[:, :, None] * L / n
    u_th = (-u[0] * np.sin(np.arctan2(yg - np.pi, xg - np.pi))
            + u[1] * np.cos(np.arctan2(yg - np.pi, xg - np.pi)))
    u_th_max = float(np.abs(u_th).max())

    # --- 强涡度集上的统计 -------------------------------------------
    mask = om_abs >= lam * om_max
    Q_mean = float(Q[mask].mean())
    Q_absmean = float(np.abs(Q[mask]).mean())
    alpha_mean = float(alpha[mask].mean())
    gxi_mean = float(grad_xi_sq[mask].mean())
    Q_neg_frac = float((Q[mask] < 0).mean())

    return dict(
        xi_max_om=om_max,
        Q_mean=Q_mean,
        Q_abs_mean=Q_absmean,
        Q_neg_frac=Q_neg_frac,
        alpha_mean=alpha_mean,
        grad_xi_sq_mean=gxi_mean,
        l_r=float(l_r),
        l_z=float(l_z),
        l_z_over_l_r=float(l_z) / float(l_r),
        Re_r=l_r * u_max / nu,
        Re_z=l_z * u_max / nu,
        Re_theta=l_r * u_th_max / nu,
        u_max=u_max,
        u_theta_max=u_th_max,
        omega_Linf=om_max,
        n=n,
        lam=lam,
        nu=nu,
    )


# ----------------------------------------------------------------------
# demo 流场
# ----------------------------------------------------------------------
def abc_flow(n, A=(1.0, 1.0, 1.0)):
    """Arnold–Beltrami–Childress 流：ω ∥ u（Beltrami），螺旋度最大。"""
    x = np.arange(n) * L / n
    X, Y, Z = np.meshgrid(x, x, x, indexing='ij')
    a, b, c = A
    u = np.stack([
        a * np.sin(Z) + c * np.cos(Y),
        b * np.sin(X) + a * np.cos(Z),
        c * np.sin(Y) + b * np.cos(X),
    ])
    return u


def taylor_green(n, A=1.0):
    """Taylor–Green 涡：经典三维爆破候选测试流（u_z 含二倍频）。"""
    x = np.arange(n) * L / n
    X, Y, Z = np.meshgrid(x, x, x, indexing='ij')
    u = np.stack([
        A * np.sin(X) * np.cos(Y) * np.cos(Z),
        -A * np.cos(X) * np.sin(Y) * np.cos(Z),
        np.zeros_like(X),
    ])
    return u


def double_helix(n, A=1.0, k=1, pitch=1.4, sep=0.7):
    """
    双螺旋涡管对（手性交替）—— 猜想 Ω 的候选初值族。
    两条沿 z 走的涡管，手性相反，vortex 核心用高斯包络。
    """
    x = np.arange(n) * L / n
    X, Y, Z = np.meshgrid(x, x, x, indexing='ij')
    cx = np.pi
    cy = np.pi
    # 两条螺旋中心线（z 为参数）
    x1 = cx + sep * np.cos(k * Z / pitch)
    y1 = cy + sep * np.sin(k * Z / pitch)
    x2 = cx + sep * np.cos(-k * Z / pitch + np.pi)
    y2 = cy + sep * np.sin(-k * Z / pitch + np.pi)
    r1 = np.sqrt((X - x1) ** 2 + (Y - y1) ** 2)
    r2 = np.sqrt((X - x2) ** 2 + (Y - y2) ** 2)
    s1 = A * np.exp(-(r1 / 0.45) ** 2)
    s2 = -A * np.exp(-(r2 / 0.45) ** 2)
    swirl = s1 + s2
    ux = -swirl * (Y - cy)
    uy = swirl * (X - cx)
    uz = A * 0.35 * (s1 - s2)
    return leray_project(np.stack([ux, uy, uz]))       # 投影到无散子空间


# ----------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="NS 正则性诊断监控器")
    ap.add_argument('--demo', choices=['abc', 'tg', 'helix'], default=None)
    ap.add_argument('--field', type=str, default=None, help='.npy 快照 (3,N,N,N)')
    ap.add_argument('--n', type=int, default=32, help='demo 分辨率')
    ap.add_argument('--nu', type=float, default=1e-4)
    ap.add_argument('--lam', type=float, default=0.5)
    ap.add_argument('--no-project', action='store_true',
                    help='读外部快照时不做 Leray 投影')
    args = ap.parse_args()

    if args.field:
        u = np.load(args.field)
        tag = args.field
        if not args.no_project:
            u = leray_project(u)
    elif args.demo == 'abc':
        u, tag = abc_flow(args.n), 'ABC 流（Beltrami，ω ∥ u）'
    elif args.demo == 'tg':
        u, tag = taylor_green(args.n), 'Taylor–Green 涡'
    elif args.demo == 'helix':
        u, tag = double_helix(args.n), '双螺旋涡管对（手性交替）'
    else:
        ap.error('请给出 --demo 或 --field')
        return

    d = diagnose(u, nu=args.nu, lam=args.lam)
    dv = max_div(u)

    print('=' * 66)
    print(f'NS 正则性诊断   |   流场：{tag}')
    print(f'分辨率 {d["n"]}^3   ν = {d["nu"]:.2e}   强涡度阈值 λ = {d["lam"]}')
    print(f'无散度自检 max|∇·u| = {dv:.3e}'
          + ('   ✅' if dv < 1e-8 else '   ⚠️ 偏大，结果存疑'))
    print('=' * 66)
    print(f'{"‖ω‖_∞（BKM 被积函数）":<26}: {d["omega_Linf"]:>12.6f}')
    print(f'{"u_max":<26}: {d["u_max"]:>12.6f}')
    print('-' * 66)
    print(f'{"★ ⟨Q⟩  (跨块耦合，核心判据)":<26}: {d["Q_mean"]:>12.6e}')
    print(f'{"|Q| 均值":<26}: {d["Q_abs_mean"]:>12.6e}')
    print(f'{"强涡度区 Q<0 占比":<26}: {d["Q_neg_frac"]:>12.4f}')
    print('-' * 66)
    print(f'{"⟨α⟩ = ⟨ξ·S·ξ⟩  拉伸率":<26}: {d["alpha_mean"]:>12.6e}')
    print(f'{"⟨|∇ξ|²⟩   几何耗散强度":<26}: {d["grad_xi_sq_mean"]:>12.6e}')
    print('-' * 66)
    print(f'{"ℓ_r（径向微尺度）":<26}: {d["l_r"]:>12.6e}')
    print(f'{"ℓ_z（轴向微尺度）":<26}: {d["l_z"]:>12.6e}')
    print(f'{"ℓ_z / ℓ_r（各向异性比）":<26}: {d["l_z_over_l_r"]:>12.6f}')
    print(f'{"Re_r  = ℓ_r·u_max/ν":<26}: {d["Re_r"]:>12.4e}')
    print(f'{"Re_z  = ℓ_z·u_max/ν":<26}: {d["Re_z"]:>12.4e}')
    print(f'{"Re_θ  = ℓ_r·u_θmax/ν":<26}: {d["Re_theta"]:>12.4e}')
    print('-' * 66)
    if d['Re_r'] > 0:
        print(f'{"Re_θ / Re_r（角向失稳指纹）":<26}: '
              f'{d["Re_theta"] / d["Re_r"]:>12.4f}')
    print('=' * 66)
    print('判读提示：')
    print('  ⟨Q⟩ 持续为负且幅度增长        → 支持「耗尽」⇒ 支持路线 β（A 成立）')
    print('  ⟨Q⟩ → 0 且 ‖ω‖_∞ 对数发散     → 支持猜想 Ω（路线 α，爆破）')
    print('  Re_θ/Re_r 持续放大            → 角向扇区失稳（C/D 型指纹）')
    print('  ⚠️ 单帧快照只能给瞬时判据；"持续/发散"需多帧时间序列。')
    print('  ⚠️ 数值证据 ≠ 证明。')
    print('=' * 66)
    return 0


if __name__ == '__main__':
    sys.exit(main())
