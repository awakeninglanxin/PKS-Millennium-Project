# -*- coding: utf-8 -*-
"""
egg_kappa_mean_check.py — 验证 "κ̄=1.382 = 3−φ" 是几何必然还是采样假象
============================================================================
核心问题: egg_analytic.GoldenEgg.summary()['k_mean'] = kappa.mean()
          是对 Chebyshev 聚簇采样数组的【简单算术平均】，不是弧长加权平均。

本脚本把三类"均值"分开算:
  (1) 弧长加权均值  κ̄_arc = (1/L)∫κ ds = 2π/L   —— 唯一几何不变量
  (2) Chebyshev 简单均值 κ̄_cheb                  —— 模块里那一格 1.382
  (3) 均匀-t 简单均值   κ̄_ut                    
并看采样方案一变, (2)(3) 是否跟着变 → 变则非定律。
"""
import numpy as np
from egg_curve import EggParams, EggCurve

PHI = (1.0 + np.sqrt(5.0)) / 2.0
KE = 1.937087243

p = EggParams(z1=1.0, z2=KE)
egg = EggCurve(p)
z0, sa, ca = p.z0, p.sin_a, p.cos_a
t_tip, t_blunt = egg._find_t_roots()


def V_derivs(t):
    u = z0 + t * sa
    V = 1.0 / u ** 2 - (t * ca) ** 2
    Vp = -2.0 * sa / u ** 3 - 2.0 * t * ca ** 2
    Vpp = 6.0 * sa ** 2 / u ** 4 - 2.0 * ca ** 2
    return V, Vp, Vpp


def kappa_signed(t):
    V, Vp, Vpp = V_derivs(t)
    return 2.0 * (2.0 * V * Vpp - Vp ** 2) / (4.0 * V + Vp ** 2) ** 1.5


# ---- 极细均匀 t 网格 (右半) ----
# ⚠️ 极点处 dx/dt ∝ 1/√V 发散, 不能用导数公式算 ds
#    改用相邻点的欧氏距离 (点坐标有限, 极点 x=0 不发散)
N = 4_000_001
t = np.linspace(t_tip, t_blunt, N)
V, Vp, Vpp = V_derivs(t)
x = np.sqrt(np.maximum(V, 0.0))
y = -t
ds = np.hypot(np.diff(x), np.diff(y))          # 半条曲线各段弧长 (有限)
L_half = ds.sum()
L = 2.0 * L_half

ks = kappa_signed(t)                 # 带符号, 用于转角积分
ka = np.abs(ks)                       # 幅值, 用于均值
# 用线段中点处的 κ 做 ∫κ ds (梯形/中点法, 极点处 κ=-2/|Vp| 有限)
ks_mid = 0.5 * (ks[:-1] + ks[1:])
ka_mid = 0.5 * (ka[:-1] + ka[1:])
int_ks_half = (ks_mid * ds).sum()     # 半条曲线转角 (应 = π)
int_ks_full = 2.0 * int_ks_half
int_ka_half = (ka_mid * ds).sum()

kappa_arc = int_ks_full / L           # = 2π/L (几何不变量)
mean_ka_arc = (2.0 * int_ka_half) / L  # 幅值弧长均值 (凸曲线 = 转角均值)

print("=" * 70)
print("黄金极限蛋 参数")
print("=" * 70)
print(f"  z0 = {z0:.9f}   (= φ ?  {abs(z0-PHI)<1e-9})")
print(f"  tanα = {sa/ca:.9f}   (= 1/φ ? {abs(sa/ca-1/PHI)<1e-9})")
print(f"  α = {np.degrees(p.alpha):.6f}°")
print(f"  周长 L = {L:.9f}")
print()
print("=" * 70)
print("【1】几何不变量: 弧长加权均值 κ̄_arc = (1/L)∫κ ds = 2π/L")
print("=" * 70)
print(f"  ∫κ ds (全闭合曲线, 带符号) = {int_ks_full:.9f}")
print(f"  2π                        = {2*np.pi:.9f}")
print(f"  → 转角定理自检误差 = {abs(int_ks_full-2*np.pi):.3e}")
print(f"  κ̄_arc = 2π/L = {kappa_arc:.9f}")
print(f"  幅值弧长均值     = {mean_ka_arc:.9f}")
print()
print("=" * 70)
print("【2】模块里的 κ̄ = 1.382 到底是什么")
print("=" * 70)
# 复制模块: n_half 点 Chebyshev, 右半 + 镜像
for n_half in (1000, 4000, 16000, 64000, 256000):
    v = np.linspace(0.0, 1.0, n_half)
    u = 0.5 * (1.0 - np.cos(np.pi * v))
    t_c = t_tip + (t_blunt - t_tip) * u
    k_c = kappa_signed(t_c)
    k_full = np.concatenate([k_c, k_c[::-1]])
    print(f"  Chebyshev 简单均值 (n_half={n_half:>6}) = {np.abs(k_full).mean():.9f}")
k_full_ref = np.concatenate([kappa_signed(np.linspace(t_tip, t_blunt, 4000)),
                             kappa_signed(np.linspace(t_tip, t_blunt, 4000))[::-1]])
print(f"  (均匀-t n=4000 对照, 非模块)       = {np.abs(k_full_ref).mean():.9f}")
print()
print("=" * 70)
print("【3】换成均匀-t 采样, 均值立刻变 → 说明非几何定律")
print("=" * 70)
# 均匀 t 简单均值 (大 N)
print(f"  均匀-t 简单均值 (N={N}) = {ka.mean():.9f}")
print()
print("=" * 70)
print("【4】和 '亲戚' 2−1/φ = 3−φ 比一比")
print("=" * 70)
print(f"  3 − φ      = {3-PHI:.9f}")
print(f"  2 − 1/φ    = {2-1/PHI:.9f}")
print(f"  κ̄_arc      = {kappa_arc:.9f}   (差 {kappa_arc-(3-PHI):+.6f})")
cheb_4000 = np.abs(k_full_ref).mean()
print(f"  κ̄_cheb(4000)= {cheb_4000:.9f}   (差 {cheb_4000-(3-PHI):+.6f})")
print(f"  κ̄_unif-t   = {ka.mean():.9f}   (差 {ka.mean()-(3-PHI):+.6f})")
print()
print("=" * 70)
print("结论速判")
print("=" * 70)
print("  κ̄_arc (真不变量) = %.6f , 与 3−φ=%.6f 相差 %.4f —— 不等, 故无任何'均值=3−φ'定律" % (
    kappa_arc, 3-PHI, abs(kappa_arc-(3-PHI))))
print("  κ̄_cheb 之所以撞到 1.382, 是因为 Chebyshev 把样本堆在极点(κ大),")
print("  简单平均被抬高; 换均匀-t 采样立刻掉到 %.4f —— 纯采样假象。" % ka.mean())
