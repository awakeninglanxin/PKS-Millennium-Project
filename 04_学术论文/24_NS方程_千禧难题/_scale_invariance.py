# -*- coding: utf-8 -*-
"""
判据的尺度分析与规范无关化（完成度推进 · 模块 1/4）
=====================================================

解决的问题（对应主论文 v1.0 §6 的两处 🔶/空缺）：

  P1  R1 尺度不变性未验
      主论文表 §6 里 Z₄ = ⟨Q⟩ 的 R1 一栏写的是「🔶 待定」。
      本模块给出解析尺度律并用数值做双重验证，同时指出
      裸 ⟨Q⟩ 的「→ 0」判据本身是**尺度伪影**（见 scale_report）。

  P2  Q 的符号有 ± 规范自由度  ★ 更严重
      Q = e₂·H_tf·e₁，而 (e₁, e₂) 是 S|_{ξ⊥} 的 2×2 特征向量。
      特征向量只定义到 ± ⇒ e₁ → −e₁ 时 Q → −Q，**严格变号**。
      所以「⟨Q⟩ 的符号 / Q<0 占比」在没有规范固定的情况下
      **不是良定义的统计量**。
      本模块给出两个规范无关（gauge-invariant）的替代量：
          χ̂  = −tr(H_tf|_{ξ⊥} · Ŝ|_{ξ⊥}) / |ω|²      （共轴/反抗指数）
          μ   = |h₁₂| / (|h₁₁| + |h₂₂| + ε)           （跨块/对角比）
      两者在 e₁ → −e₁、e₂ → −e₂ 的任意组合下都不变。

用法
----
  python _run_advance.py scale      # 尺度不变性双重检验
  python _run_advance.py gauge      # 规范自由度检验
  python _run_advance.py stats      # 三个流场的全量统计

⚠️ 本模块是数值工具，不构成任何证明。
"""

import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import _diagnostics as dg  # noqa: E402  复用谱工具与 demo 流场

L = dg.L


# ----------------------------------------------------------------------
# 局部标架与全部判据量
# ----------------------------------------------------------------------
def frame(u):
    """
    从速度场 u 算出主论文需要的全部局部量。

    返回 dict，键：
      om      |ω|                      xi      ξ = ω/|ω|
      S       对称应变率张量           alpha   α = ξ·S·ξ
      H       ∇⊗∇p                     Htf     H 的迹自由部分
      e1,e2   S|_{ξ⊥} 的特征方向（e1 = 大特征值方向）
      lam1,lam2  对应的特征值（lam1 ≥ lam2）
      h11,h22,h12  H_tf 在 (e1,e2) 基下的分量
      gxi2    |∇ξ|²
    """
    assert u.ndim == 4 and u.shape[0] == 3, "u 需为 (3,N,N,N)"
    n = u.shape[1]
    KX, KY, KZ = dg._kgrid(n)
    K = (KX, KY, KZ)

    uhat = [np.fft.fftn(u[i]) for i in range(3)]

    # --- 速度梯度 du[i,j] = ∂_j u_i -------------------------------
    du = np.empty((3, 3, n, n, n))
    for i in range(3):
        gx, gy, gz = dg.spectral_grad(uhat[i], KX, KY, KZ)
        du[i, 0], du[i, 1], du[i, 2] = gx, gy, gz

    # --- 涡量 ------------------------------------------------------
    omega = np.stack([
        du[2, 1] - du[1, 2],
        du[0, 2] - du[2, 0],
        du[1, 0] - du[0, 1],
    ])
    om = np.sqrt((omega ** 2).sum(0))
    xi = omega / np.maximum(om, 1e-300)

    # --- 应变率 ----------------------------------------------------
    S = 0.5 * (du + np.transpose(du, (1, 0, 2, 3, 4)))
    alpha = np.einsum('i...,ij...,j...->...', xi, S, xi)

    # --- 压力 Hessian（谱精确）------------------------------------
    ksq = KX ** 2 + KY ** 2 + KZ ** 2
    ksq_safe = np.where(ksq == 0, 1.0, ksq)
    num = np.zeros((n, n, n), dtype=complex)
    for a in range(3):
        for b in range(3):
            num -= K[a] * K[b] * np.fft.fftn(u[a] * u[b])
    phat = num / ksq_safe
    phat[0, 0, 0] = 0.0
    H = np.empty((3, 3, n, n, n))
    for i in range(3):
        for j in range(3):
            H[i, j] = np.real(np.fft.ifftn(K[i] * K[j] * phat))
    trH = H[0, 0] + H[1, 1] + H[2, 2]
    Htf = H.copy()
    for i in range(3):
        Htf[i, i] -= trH / 3.0

    # --- ξ⊥ 上的 2×2 标架 -----------------------------------------
    ref = np.zeros_like(xi)
    ref[0] = 1.0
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
    theta = 0.5 * np.arctan2(2.0 * a12, a11 - a22)
    ct, st = np.cos(theta), np.sin(theta)
    e1 = ct * p1 + st * p2          # 大特征值方向
    e2 = -st * p1 + ct * p2         # 小特征值方向

    half = 0.5 * (a11 + a22)
    disc = np.sqrt(np.maximum(0.25 * (a11 - a22) ** 2 + a12 ** 2, 0.0))
    lam1 = half + disc              # ≥
    lam2 = half - disc

    # --- H_tf 在 (e1,e2) 基下的分量 --------------------------------
    h11 = quad(e1, e1, Htf)
    h22 = quad(e2, e2, Htf)
    h12 = quad(e1, e2, Htf)         # = 主论文的 Q（符号随规范变）

    # --- |∇ξ|² ------------------------------------------------------
    gxi2 = np.zeros_like(alpha)
    for i in range(3):
        for j in range(3):
            d = np.real(np.fft.ifftn(1j * K[j] * np.fft.fftn(xi[i])))
            gxi2 += d ** 2

    return dict(om=om, xi=xi, S=S, alpha=alpha, H=H, Htf=Htf,
                e1=e1, e2=e2, lam1=lam1, lam2=lam2,
                h11=h11, h22=h22, h12=h12, gxi2=gxi2, u=u)


def stats(u, lam=0.5, nu=1e-4):
    """
    强涡度集 Ω_λ = {|ω| ≥ λ‖ω‖_∞} 上的判据统计。

    返回的两类量：
      规范相关（gauge-dependent）
        Q      = e₂·H_tf·e₁          ← e₁→−e₁ 时变号
        Qhat   = Q / |ω|²            ← 归一化后仍变号（归一化救不了规范）
      规范无关（gauge-invariant）
        chi    = −(λ₁h₁₁ + λ₂h₂₂)/‖S|_⊥‖      共轴/反抗指数
        chihat = chi / |ω|²                     ★ 推荐的替代判据
        mu     = |h₁₂| / (|h₁₁|+|h₂₂|+ε)       跨块/对角强度比
    """
    f = frame(u)
    om = f['om']
    om_max = float(om.max())
    mask = om >= lam * om_max

    lam1, lam2 = f['lam1'], f['lam2']
    norm_S = np.sqrt(lam1 ** 2 + lam2 ** 2) + 1e-300

    # 规范无关：迹 tr(H_tf|_⊥ · Ŝ|_⊥) —— 基无关，故规范无关
    chi = -(lam1 * f['h11'] + lam2 * f['h22']) / norm_S

    om2 = np.maximum(om ** 2, 1e-300)
    Q = f['h12']
    Qhat = Q / om2
    chihat = chi / om2
    mu = np.abs(f['h12']) / (np.abs(f['h11']) + np.abs(f['h22']) + 1e-300)

    def m(a):
        return float(a[mask].mean())

    # 均值的"信噪"：⟨χ̂⟩ 若远小于 ⟨|χ̂|⟩，说明是正负抵消而非真为零
    chi_abs = m(np.abs(chihat))
    snr = abs(m(chihat)) / chi_abs if chi_abs > 0 else 0.0

    return dict(
        n=u.shape[1], nu=nu, lam=lam, omega_Linf=om_max,
        mask_frac=float(mask.mean()),
        Q=m(Q), Qhat=m(Qhat),
        chi=m(chi), chihat=m(chihat), chi_abs=chi_abs, chi_snr=snr,
        mu=m(mu),
        Q_neg_frac=float((Q[mask] < 0).mean()),
        chi_pos_frac=float((chi[mask] > 0).mean()),
        alpha=m(f['alpha']), gxi2=m(f['gxi2']),
        h11=m(f['h11']), h22=m(f['h22']),
    )


# ----------------------------------------------------------------------
# NS 尺度变换（用于 R1 数值验证）
# ----------------------------------------------------------------------
def lowpass(u, kc):
    """谱低通：清掉任一方向 |m| > kc 的模式（避免缩放时混叠）。"""
    n = u.shape[1]
    KX, KY, KZ = dg._kgrid(n)
    m = np.stack([np.abs(KX), np.abs(KY), np.abs(KZ)]).max(0)
    keep = m <= kc
    out = np.empty_like(u)
    for i in range(3):
        fh = np.fft.fftn(u[i])
        fh[~keep] = 0.0
        out[i] = np.real(np.fft.ifftn(fh))
    return out


def ns_scale(u, m):
    """
    离散实现 NS 缩放 u_λ(x) = λ·u(λx)，取整数 λ = m。

    网格上：u_m(x_j) = m·u(x_{(m·j) mod n})。
    调用方需先 lowpass 到 n/(2m)，否则 2m 倍频会混叠。
    """
    n = u.shape[1]
    assert n % m == 0, "n 必须被 m 整除"
    idx = (m * np.arange(n)) % n
    return m * u[:, idx][:, :, idx][:, :, :, idx]


def amplitude_scale(u, c):
    """u → c·u（缩放群中"仅变幅度"的方向，用于分离量纲指数）。"""
    return c * u


# ----------------------------------------------------------------------
# 报告
# ----------------------------------------------------------------------
def scale_report(u, lam=0.5, nu=1e-4, kc_frac=16):
    """
    双重尺度检验：

      A 组  u → c·u（c = 3）  —— 只变幅度，不改网格
            裸 ⟨Q⟩ 应 × c² = 9    （Q ~ u²/L²）
            ⟨q̂⟩ = ⟨Q/|ω|²⟩ 应 ×1
            ⟨χ̂⟩ 应 ×1
            ★ A 组不受混叠影响，是**干净的量纲检验**。

      B 组  λ = 2 的 NS 缩放在离散网格上的实现
            裸 ⟨Q⟩ 应 × λ⁴ = 16，⟨q̂⟩、⟨χ̂⟩ 应 ×1
            ⚠️ B 组有系统误差：
               (a) 压力 Hessian 需要 uᵢuⱼ，频率再翻倍 ⇒ 必须强低通
                   （kc_frac=16 保证 4·kc < n/2，乘积不混叠）；
               (b) 缩放后强涡度集 Ω_λ 的采样点集改变 ⇒ 有限分辨率
                   离散误差（n 越大越收敛）。
            所以 B 组只判「量级正确」，不要求精确相等。

    判读：A 组精确成立 + B 组量级成立 ⇒
          主论文 §6 的 Z₄ 必须改写为 Z₄' = ⟨Q/|ω|²⟩（或规范无关版 χ̂）。
    """
    rows = []

    def add(tag, uu):
        s = stats(uu, lam=lam, nu=nu)
        rows.append((tag, s['Q'], s['Qhat'], s['chihat'], s['omega_Linf']))
        return s

    n = u.shape[1]
    s0 = add('基准 u', u)
    s1 = add('A: u → 3u（幅度×3）', amplitude_scale(u, 3.0))
    kc = max(1, n // kc_frac)
    u_lp = lowpass(u, kc)
    s2 = add(f'B 基准（低通 |m|≤{kc}）', u_lp)
    s3 = add('B: λ=2 NS 缩放', ns_scale(u_lp, 2))

    def r(a, b):
        return a / b if abs(b) > 1e-300 else float('nan')

    return dict(
        rows=rows, kc=kc,
        ratio=dict(A_Q=r(s1['Q'], s0['Q']),
                   A_qhat=r(s1['Qhat'], s0['Qhat']),
                   A_chihat=r(s1['chihat'], s0['chihat']),
                   B_Q=r(s3['Q'], s2['Q']),
                   B_qhat=r(s3['Qhat'], s2['Qhat']),
                   B_chihat=r(s3['chihat'], s2['chihat'])),
        expect=dict(A_Q=9.0, A_qhat=1.0, A_chihat=1.0,
                    B_Q=16.0, B_qhat=1.0, B_chihat=1.0),
        # A 组严判（1%），B 组宽判（量级：-25%~+45%）
        tol=dict(A_Q=0.01, A_qhat=0.01, A_chihat=0.01,
                 B_Q=0.45, B_qhat=0.45, B_chihat=0.45))


def gauge_report(u, lam=0.5, nu=1e-4):
    """
    规范自由度检验：把 e₁ → −e₁（等价地把特征向量取相反号）。

    因为 h12 = e₁·H_tf·e₂ 对两个因子各自都是线性的，
    数学上必然有 Q → −Q；而 χ̂、μ 不变。
    本函数把这个"必然"数值化地摆出来，供文档引用。
    """
    f = frame(u)
    om = f['om']
    mask = om >= lam * float(om.max())
    om2 = np.maximum(om ** 2, 1e-300)
    norm_S = np.sqrt(f['lam1'] ** 2 + f['lam2'] ** 2) + 1e-300

    res = {}
    for tag, s1, s2 in [('原规范', 1.0, 1.0),
                        ('e₁ → −e₁', -1.0, 1.0),
                        ('e₂ → −e₂', 1.0, -1.0),
                        ('e₁,e₂ 同时反号', -1.0, -1.0)]:
        e1 = s1 * f['e1']
        e2 = s2 * f['e2']
        h12 = np.einsum('i...,ij...,j...->...', e2, f['Htf'], e1)
        h11 = np.einsum('i...,ij...,j...->...', e1, f['Htf'], e1)
        h22 = np.einsum('i...,ij...,j...->...', e2, f['Htf'], e2)
        chi = -(f['lam1'] * h11 + f['lam2'] * h22) / norm_S
        mu = np.abs(h12) / (np.abs(h11) + np.abs(h22) + 1e-300)
        res[tag] = dict(
            Q=float(h12[mask].mean()),
            Qhat=float((h12 / om2)[mask].mean()),
            Q_neg_frac=float((h12[mask] < 0).mean()),
            chihat=float((chi / om2)[mask].mean()),
            mu=float(mu[mask].mean()),
        )
    return res
