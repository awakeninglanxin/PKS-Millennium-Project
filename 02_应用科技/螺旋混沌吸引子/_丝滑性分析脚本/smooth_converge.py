# -*- coding: utf-8 -*-
"""判别实验：真折角 vs 离散化残差
   光滑曲线的单步转角 ~ kappa*|v|*dt  =>  max 转角 ∝ dt（随 dt->0 归零）
   真折角（不连续/硬跳变）        =>  max 转角与 dt 基本无关（卡在 O(1)）"""
import importlib.util
import numpy as np

SRC = r"D:\AAA我的文件\螺旋混沌吸引子\halo_egg_attractor.py"
spec = importlib.util.spec_from_file_location("egg", SRC)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
S, B, SA, CA = m.S, m.B, m.SA, m.CA
ZLO, ZHI = m.Z_LO, m.Z_HI
T_TOTAL = 15000 * 0.0022      # 保持模拟总时长不变

rng = np.random.default_rng(11)
N = 22
rho_eq = float(np.sqrt(m.egg_F(0.0)))
rho0 = 0.06 + 0.80 * rho_eq * rng.random(N)
phi0 = 2 * np.pi * rng.random(N)
sg0 = rng.choice([-1.0, 1.0], size=N)
X0, Y0 = rho0 * np.cos(phi0), rho0 * np.sin(phi0)
Z0 = sg0 * (0.01 + 0.05 * rng.random(N))


def turns_of(X, Y, Z):
    T = []
    for j in range(X.shape[1]):
        P = np.stack([X[:, j], Y[:, j], Z[:, j]], 1)
        V = np.diff(P, axis=0)
        nn = np.linalg.norm(V, axis=1) + 1e-300
        U = V / nn[:, None]
        c = np.einsum('ij,ij->i', U[1:], U[:-1])
        T.append(np.degrees(np.arccos(np.clip(c, -1, 1))))
    return np.concatenate(T)


# ---------------- 原版 ----------------
def run_orig(dt, steps):
    x, y, z = X0.copy(), Y0.copy(), Z0.copy()
    t = 0.0
    X = np.empty((steps, N)); Y = np.empty((steps, N)); Z = np.empty((steps, N))
    for i in range(steps):
        X[i], Y[i], Z[i] = x, y, z
        x, y, z = m.rk4(x, y, z, t, dt)
        t += dt
        z = np.clip(z, ZLO + 1e-4, ZHI - 1e-4)
        rb = np.sqrt(m.egg_F(z)); re = np.sqrt(x * x + y * y)
        over = re > rb
        if over.any():
            f = 0.9995 * rb[over] / re[over]
            x[over] *= f; y[over] *= f
    return turns_of(X, Y, Z), Z


# ---------------- C∞ 方案 ----------------
def F_new(z, D2, e_v=1e-6):
    zt = z / S
    v = S * S * (1.0 / (B - zt * SA) ** 2 - (zt * CA) ** 2)
    return D2 + 0.5 * (v + np.sqrt(v * v + e_v * e_v))


def Fp_new(z, D2, e_v=1e-6):
    zt = z / S
    v = S * S * (1.0 / (B - zt * SA) ** 2 - (zt * CA) ** 2)
    vt = S * (2.0 * SA / (B - zt * SA) ** 3 - 2.0 * zt * CA * CA)
    return 0.5 * (1.0 + v / np.sqrt(v * v + e_v * e_v)) * vt


def run_new(dt, steps, D2=0.01, SIG=2e-3, KR=200.0, KZ=200.0, ZM=0.06, RM=0.01,
            TANH_D=0.04, EPS_A2=1e-6):
    def sp(s):
        return 0.5 * (s + np.sqrt(s * s + SIG * SIG))

    def fld(x, y, z, t):
        rho2 = x * x + y * y + EPS_A2; rho = np.sqrt(rho2); r2 = x * x + y * y + z * z
        F = F_new(z, D2); Fp = Fp_new(z, D2)
        vz = 2.0 * z * (1.0 - 2.0 * rho2 / F)
        vr = -rho * (1.0 - rho2 / F + z * rho2 * Fp / (F * F))
        vz += m.J * np.exp(-r2 / (m.R0J * m.R0J)) * np.tanh(z / TANH_D)
        c1, s1 = np.cos(0.9 * t), np.sin(0.9 * t)
        c2, s2 = np.cos(0.6 * t), np.sin(0.6 * t)
        vr += m.EPS * (c1 * (3 * x * x * y - y ** 3) / rho2 + s1 * (x ** 3 - 3 * x * y * y) / rho2)
        vz += m.EPS * z * (c2 * (x * x - y * y) / rho2 - s2 * 2 * x * y / rho2)
        re = np.sqrt(F)
        vr += -KR * sp(rho - (re - RM))
        vz += -KZ * sp(z - (ZHI - ZM)) + KZ * sp((ZLO + ZM) - z)
        om = m.OM0 / (rho + m.RC) ** 1.5
        return vr * (x / rho) - om * y, vr * (y / rho) + om * x, vz

    def rk4(x, y, z, t):
        k1 = fld(x, y, z, t)
        k2 = fld(x + .5 * dt * k1[0], y + .5 * dt * k1[1], z + .5 * dt * k1[2], t + .5 * dt)
        k3 = fld(x + .5 * dt * k2[0], y + .5 * dt * k2[1], z + .5 * dt * k2[2], t + .5 * dt)
        k4 = fld(x + dt * k3[0], y + dt * k3[1], z + dt * k3[2], t + dt)
        return (x + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
                y + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]),
                z + dt / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]))

    x, y, z = X0.copy(), Y0.copy(), Z0.copy()
    t = 0.0
    X = np.empty((steps, N)); Y = np.empty((steps, N)); Zs = np.empty((steps, N))
    for i in range(steps):
        X[i], Y[i], Zs[i] = x, y, z
        x, y, z = rk4(x, y, z, t)
        t += dt
    return turns_of(X, Y, Zs), Zs


print("=" * 82)
print("判别实验：最大单步转角 随 dt 的收敛性（总模拟时长固定 = %.1f）" % T_TOTAL)
print("=" * 82)
print("  dt        步数     原版 max转角     C∞方案 max转角    C∞方案 p999")
print("  " + "-" * 74)
res_o, res_n = [], []
for dt in (2.2e-3, 1.1e-3, 5.5e-4, 2.75e-4):
    steps = int(round(T_TOTAL / dt))
    To, _ = run_orig(dt, steps)
    Tn, Zn = run_new(dt, steps)
    res_o.append(To.max()); res_n.append(Tn.max())
    print("  %.4e  %6d  %11.4f    %13.4f    %11.4f" %
          (dt, steps, To.max(), Tn.max(), np.percentile(Tn, 99.9)))

print("\n  收敛比（相邻 dt 减半后的 max 转角比值，≈2 表示 ∝dt ⇒ 光滑；≈1 表示卡住 ⇒ 真折角）:")
for i in range(1, len(res_o)):
    print("     原版    : %.3f" % (res_o[i - 1] / res_o[i]))
    print("     C∞方案  : %.3f" % (res_n[i - 1] / res_n[i]))

print("\n" + "=" * 82)
print("残差定位（C∞ 方案 dt=2.2e-3）：最大转角出现在哪儿？")
print("=" * 82)
Tn, Zn = run_new(2.2e-3, int(round(T_TOTAL / 2.2e-3)))
# 重新算逐点并定位
Xn, Yn = None, None
