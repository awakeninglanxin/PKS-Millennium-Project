# -*- coding: utf-8 -*-
"""对 halo_egg_attractor.py 的矢量场 + 轨迹做非光滑性审计"""
import importlib.util
import numpy as np

SRC = r"D:\AAA我的文件\螺旋混沌吸引子\halo_egg_attractor.py"
spec = importlib.util.spec_from_file_location("egg", SRC)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def hdr(s):
    print("\n" + "=" * 78)
    print(s)
    print("=" * 78)


hdr("A. 矢量场中的非光滑原语 —— 逐项扫描")

# ---------- A1  sgn(z) ----------
print("\n[A1] field() L140:  np.where(z >= 0.0, 1.0, -1.0)   ==  sgn(z)")
print("     --> 在 z=0 处【函数本身不连续】，跳变量 = 2*J*exp(-r^2/r0^2)")
print("     J = %.3f   r0 = %.3f   =>  轴上最大跳变 = %.4f" % (m.J, m.R0J, 2 * m.J))
print("     %-28s %12s %12s %12s" % ("取样点", "vz(z=+0)", "vz(z=-0)", "跳变"))
for (x, y) in [(0.05, 0.0), (0.30, 0.10), (0.60, 0.0), (1.20, 0.0), (1.90, 0.0)]:
    zp = m.field(x, y, 1e-9, 0.0)[2]
    zm = m.field(x, y, -1e-9, 0.0)[2]
    print("     rho=%5.2f%-19s %12.5f %12.5f %12.5f" % (np.hypot(x, y), "", zp, zm, zp - zm))

# ---------- A2  clip 折角 ----------
print("\n[A2] egg_F() L107 / egg_Fp() L114:  np.clip(z, Z_LO, Z_HI)")
print("     --> 两端各一个【C0 折角】：F 在界外被压成常数，一阶导跳到 0")
h = 1e-6
for zc, nm in ((m.Z_LO, "钝端"), (m.Z_HI, "尖端")):
    fP = (m.egg_F(zc + h) - m.egg_F(zc)) / h
    fM = (m.egg_F(zc) - m.egg_F(zc - h)) / h
    print("     %s  z=%+.6f :  F'(内)=%+10.5f   F'(外)=%+10.5f   ΔF'=%10.5f" % (nm, zc, fP, fM, fP - fM))
    # F' 本身也不连续 -> 若再求导会出现 δ 型尖峰
    fpP = (m.egg_Fp(zc + h) - m.egg_Fp(zc)) / h
    fpM = (m.egg_Fp(zc) - m.egg_Fp(zc - h)) / h
    print("             F''(内)=%+11.3f  F''(外)=%+11.3f   ΔF''=%11.3f  (F' 都不连续 => F 只是 C0)" % (fpP, fpM, fpP - fpM))

print("\n[A3] egg_F() L109:  np.maximum(v, 0.0)  —— 在 v=0 处 C0 不 C1（与 A2 同源，构成 F 的第二个折角）")

# ---------- A4  轴上的锥尖 ----------
print("\n[A4] field() L130:  rho = sqrt(x^2+y^2) + 1e-12")
print("     --> 加常数【不】抹掉原点处的锥尖；rho 在轴上仍不可导")
print("     实测：固定 z=0.30，比较正负两侧径向速度的奇部（应随 x->0 线性消失才光滑）")
for dx in (1e-2, 1e-3, 1e-4, 1e-5, 1e-6):
    vp = m.field(dx, 0.0, 0.30, 0.0)
    vm = m.field(-dx, 0.0, 0.30, 0.0)
    print("     dx=%+.0e : vx(+)=%+11.6f  vx(-)=%+11.6f   奇部/|dx| = %+8.3f" %
          (dx, vp[0], vm[0], (vp[0] + vm[0]) / dx))

# ---------- A5  绕轴扰动在轴上不可导 ----------
print("\n[A5] field() L141-142:  EPS*rho*sin(3ph+0.9t)  与  EPS*z*cos(2ph+0.6t)")
print("     实测 g = rho*sin(3phi) 在 t=0：沿 45 方向逼近 vs 沿 x 轴逼近，g/rho 不收敛")
for e in (1e-2, 1e-3, 1e-4):
    g45 = e * np.sqrt(2) * np.sin(3 * np.pi / 4)      # (e,e)
    g0 = e * np.sin(0.0)                              # (e,0)
    print("     eps=%.0e :  g(e,e)/rho = %+8.5f   g(e,0)/rho = %+8.5f   => 极限不存在" %
          (e, g45 / (e * np.sqrt(2)), g0 / e))

# ---------- A6  投影补丁 ----------
print("\n[A6] integrate() L176-183:  z=clip(...)  +  越界则按比例拉回蛋面")
print("     --> 这是【不连续的状态跳变】，一旦触发轨迹必出现硬折角")

hdr("B. 实跑轨迹的实测（22 条 x 15000 步，dt=0.0022）")
X, Y, Z = m.integrate(N=22, steps=15000, dt=0.0022, seed=11)
rho = np.hypot(X, Y)
print("z in [%.4f, %.4f]   rho in [%.5f, %.4f]" % (Z.min(), Z.max(), rho.min(), rho.max()))

# 单步转角（离散曲率）
turns = []
hot = []
for j in range(X.shape[1]):
    P = np.stack([X[:, j], Y[:, j], Z[:, j]], 1)
    V = np.diff(P, axis=0)
    n = np.linalg.norm(V, axis=1) + 1e-300
    U = V / n[:, None]
    c = np.einsum('ij,ij->i', U[1:], U[:-1])
    ang = np.degrees(np.arccos(np.clip(c, -1, 1)))
    turns.append(ang)
    k = int(np.argmax(ang))
    hot.append((j, ang.max(), Z[k, j], rho[k, j]))
T = np.concatenate(turns)
print("\n单步转角统计:  mean=%.4f deg   p99=%.4f deg   max=%.4f deg" %
      (T.mean(), np.percentile(T, 99), T.max()))
print("最大转角 Top-6（j, 转角, 该点 z, 该点 rho）:")
for row in sorted(hot, key=lambda r: -r[1])[:6]:
    print("   j=%2d  %8.4f deg   z=%+9.5f   rho=%9.5f" % row)

# z=0 附近的活跃度
near = np.abs(Z) < 2e-3
print("\n|z|<2e-3 的采样点占 %.3f%%  (sgn(z) 跳变在此处持续作用)" % (100 * near.mean()))
small = (rho < 0.35) & (np.abs(Z) < 2e-2)
print("rho<0.35 且 |z|<2e-2 的采样点占 %.4f%%  (喷流激活带)" % (100 * small.mean()))

# 加速度尖峰：二阶差分
acc = []
for j in range(X.shape[1]):
    P = np.stack([X[:, j], Y[:, j], Z[:, j]], 1)
    D2 = P[2:] - 2 * P[1:-1] + P[:-2]
    acc.append(np.linalg.norm(D2, axis=1))
A = np.concatenate(acc)
print("\n二阶差分 |d2P|:  median=%.3e   p99=%.3e   max=%.3e   max/median=%.1f" %
      (np.median(A), np.percentile(A, 99), A.max(), A.max() / np.median(A)))
