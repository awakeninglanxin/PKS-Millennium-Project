# -*- coding: utf-8 -*-
"""根因定位：把积分器拆开记录每次硬修正的幅度；并测试去补丁 + 缩小 delta 后是否仍有界"""
import importlib.util
import numpy as np

SRC = r"D:\AAA我的文件\螺旋混沌吸引子\halo_egg_attractor.py"
spec = importlib.util.spec_from_file_location("egg", SRC)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
S, B, SA, CA = m.S, m.B, m.SA, m.CA
ZLO, ZHI = m.Z_LO, m.Z_HI

rng = np.random.default_rng(11)
N, steps, dt = 22, 15000, 0.0022
rho_eq = float(np.sqrt(m.egg_F(0.0)))
rho0 = 0.06 + 0.80 * rho_eq * rng.random(N)
phi0 = 2 * np.pi * rng.random(N)
sg0 = rng.choice([-1.0, 1.0], size=N)
X0, Y0 = rho0 * np.cos(phi0), rho0 * np.sin(phi0)
Z0 = sg0 * (0.01 + 0.05 * rng.random(N))


# ============ 原版积分器，带事件记录 ============
def run_orig():
    x, y, z = X0.copy(), Y0.copy(), Z0.copy()
    t = 0.0
    dz_log = []
    proj_log = []
    for i in range(steps):
        x, y, z = m.rk4(x, y, z, t, dt)
        t += dt
        zc = np.clip(z, ZLO + 1e-4, ZHI - 1e-4)
        dz_log.append(np.abs(zc - z))
        z = zc
        rb = np.sqrt(m.egg_F(z))
        re = np.sqrt(x * x + y * y)
        over = re > rb
        if over.any():
            f = 0.9995 * rb[over] / re[over]
            proj_log.append((int(over.sum()), float((re[over] - rb[over]).max()), float(f.min())))
            x[over] *= f
            y[over] *= f
    dz = np.array(dz_log)
    print("   [原版] z-clip : 触发 %d 次, 单次最大推回 %.6f, 累计推回 %.4f" %
          ((dz > 1e-9).sum(), dz.max(), dz.sum()))
    if proj_log:
        tot = sum(a for a, b, c in proj_log)
        print("   [原版] 蛋面投影: 触发 %d 批 / %d 个样本, 最大越界深度 %.6f, 最小缩放 %.6f" %
              (len(proj_log), tot, max(b for a, b, c in proj_log), min(c for a, b, c in proj_log)))


# ============ C∞ 场 ============
def F_new(z, D2, e_v=1e-6):
    zt = z / S
    v = S * S * (1.0 / (B - zt * SA) ** 2 - (zt * CA) ** 2)
    return D2 + 0.5 * (v + np.sqrt(v * v + e_v * e_v))


def Fp_new(z, D2, e_v=1e-6):
    zt = z / S
    v = S * S * (1.0 / (B - zt * SA) ** 2 - (zt * CA) ** 2)
    vt = S * (2.0 * SA / (B - zt * SA) ** 3 - 2.0 * zt * CA * CA)
    return 0.5 * (1.0 + v / np.sqrt(v * v + e_v * e_v)) * vt


def mk_field(D2, EPS_A2=1e-6, tanhD=0.04):
    def f(x, y, z, t):
        rho2 = x * x + y * y + EPS_A2
        rho = np.sqrt(rho2)
        r2 = x * x + y * y + z * z
        F = F_new(z, D2)
        Fp = Fp_new(z, D2)
        vz = 2.0 * z * (1.0 - 2.0 * rho2 / F)
        vr = -rho * (1.0 - rho2 / F + z * rho2 * Fp / (F * F))
        vz += m.J * np.exp(-r2 / (m.R0J * m.R0J)) * np.tanh(z / tanhD)
        c1, s1 = np.cos(0.9 * t), np.sin(0.9 * t)
        c2, s2 = np.cos(0.6 * t), np.sin(0.6 * t)
        vr += m.EPS * (c1 * (3 * x * x * y - y ** 3) / rho2 + s1 * (x ** 3 - 3 * x * y * y) / rho2)
        vz += m.EPS * z * (c2 * (x * x - y * y) / rho2 - s2 * 2 * x * y / rho2)
        om = m.OM0 / (rho + m.RC) ** 1.5
        return vr * (x / rho) - om * y, vr * (y / rho) + om * x, vz
    return f


def run_smooth(D2, clip=False, tanhD=0.04, label=""):
    fld = mk_field(D2, tanhD=tanhD)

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
    Xs = np.empty((steps, N)); Ys = np.empty((steps, N)); Zs = np.empty((steps, N))
    nclip = 0
    for i in range(steps):
        Xs[i], Ys[i], Zs[i] = x, y, z
        x, y, z = rk4(x, y, z, t)
        t += dt
        if clip:
            zc = np.clip(z, ZLO + 1e-4, ZHI - 1e-4)
            nclip += int((np.abs(zc - z) > 1e-9).sum())
            z = zc
    rho = np.hypot(Xs, Ys)
    # 越界检查
    inside = rho <= np.sqrt(F_new(Zs, D2)) + 1e-9
    turns = []
    for j in range(N):
        P = np.stack([Xs[:, j], Ys[:, j], Zs[:, j]], 1)
        V = np.diff(P, axis=0)
        nn = np.linalg.norm(V, axis=1) + 1e-300
        U = V / nn[:, None]
        c = np.einsum('ij,ij->i', U[1:], U[:-1])
        turns.append(np.degrees(np.arccos(np.clip(c, -1, 1))))
    T = np.concatenate(turns)
    print("   [%s] delta=%.5f  z∈[%.4f,%.4f]  rho_max=%.4f  越界点=%.4f%%  clip=%d" %
          (label, np.sqrt(D2), Zs.min(), Zs.max(), rho.max(), 100 * (1 - inside.mean()), nclip))
    print("            单步转角: mean=%.4f  p99=%.4f  max=%.4f deg" %
          (T.mean(), np.percentile(T, 99), T.max()))
    return Zs, rho, T


print("\n" + "=" * 78)
print("C. 原版积分器的硬修正事件统计")
print("=" * 78)
run_orig()

print("\n" + "=" * 78)
print("D. 去掉全部补丁后的表现（只改 delta 与场的光滑化，物理参数不动）")
print("=" * 78)
run_smooth(0.01, clip=False, label="保留老delta 去补丁")
run_smooth(0.01, clip=True, label="保留老delta 带补丁")
run_smooth(0.000576, clip=False, label="delta=0.012R 去补丁")
run_smooth(0.0004, clip=False, label="delta=0.010R 去补丁")
run_smooth(0.0001, clip=False, label="delta=0.005R 去补丁")
