# -*- coding: utf-8 -*-
"""验证 C∞ 化方案：解析场 + 光滑软壁（无 clip / 无投影）"""
import importlib.util
import numpy as np

SRC = r"D:\AAA我的文件\螺旋混沌吸引子\halo_egg_attractor.py"
spec = importlib.util.spec_from_file_location("egg", SRC)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
S, B, SA, CA = m.S, m.B, m.SA, m.CA
ZLO, ZHI = m.Z_LO, m.Z_HI


def F_new(z, D2, e_v=1e-6):
    zt = z / S
    v = S * S * (1.0 / (B - zt * SA) ** 2 - (zt * CA) ** 2)
    return D2 + 0.5 * (v + np.sqrt(v * v + e_v * e_v))


def Fp_new(z, D2, e_v=1e-6):
    zt = z / S
    v = S * S * (1.0 / (B - zt * SA) ** 2 - (zt * CA) ** 2)
    vt = S * (2.0 * SA / (B - zt * SA) ** 3 - 2.0 * zt * CA * CA)
    return 0.5 * (1.0 + v / np.sqrt(v * v + e_v * e_v)) * vt


def make_field(D2=0.01, EPS_A2=1e-6, TANH_D=0.04, SIG=2e-3, KR=200.0, KZ=200.0,
               ZM=0.06, RM=0.01):
    def sp(s):
        return 0.5 * (s + np.sqrt(s * s + SIG * SIG))

    def fld(x, y, z, t):
        rho2 = x * x + y * y + EPS_A2
        rho = np.sqrt(rho2)
        r2 = x * x + y * y + z * z
        F = F_new(z, D2); Fp = Fp_new(z, D2)
        vz = 2.0 * z * (1.0 - 2.0 * rho2 / F)
        vr = -rho * (1.0 - rho2 / F + z * rho2 * Fp / (F * F))
        vz += m.J * np.exp(-r2 / (m.R0J * m.R0J)) * np.tanh(z / TANH_D)
        c1, s1 = np.cos(0.9 * t), np.sin(0.9 * t)
        c2, s2 = np.cos(0.6 * t), np.sin(0.6 * t)
        vr += m.EPS * (c1 * (3 * x * x * y - y ** 3) / rho2 + s1 * (x ** 3 - 3 * x * y * y) / rho2)
        vz += m.EPS * z * (c2 * (x * x - y * y) / rho2 - s2 * 2 * x * y / rho2)
        re = np.sqrt(F)
        vr += -KR * sp(rho - (re - RM))                     # 径向软壁
        vz += -KZ * sp(z - (ZHI - ZM)) + KZ * sp((ZLO + ZM) - z)   # 轴向软壁
        om = m.OM0 / (rho + m.RC) ** 1.5
        return vr * (x / rho) - om * y, vr * (y / rho) + om * x, vz
    return fld


def run(D2=0.01, dt=0.0022, steps=15000, label="", **kw):
    fld = make_field(D2=D2, **kw)

    def rk4(x, y, z, t):
        k1 = fld(x, y, z, t)
        k2 = fld(x + .5 * dt * k1[0], y + .5 * dt * k1[1], z + .5 * dt * k1[2], t + .5 * dt)
        k3 = fld(x + .5 * dt * k2[0], y + .5 * dt * k2[1], z + .5 * dt * k2[2], t + .5 * dt)
        k4 = fld(x + dt * k3[0], y + dt * k3[1], z + dt * k3[2], t + dt)
        return (x + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
                y + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]),
                z + dt / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]))

    rng = np.random.default_rng(11)
    N = 22
    rho_eq = float(np.sqrt(F_new(0.0, D2)))
    rho0 = 0.06 + 0.80 * rho_eq * rng.random(N)
    phi0 = 2 * np.pi * rng.random(N)
    sg0 = rng.choice([-1.0, 1.0], size=N)
    x, y = rho0 * np.cos(phi0), rho0 * np.sin(phi0)
    z = sg0 * (0.01 + 0.05 * rng.random(N))
    X = np.empty((steps, N)); Y = np.empty((steps, N)); Z = np.empty((steps, N))
    t = 0.0
    for i in range(steps):
        X[i], Y[i], Z[i] = x, y, z
        x, y, z = rk4(x, y, z, t)
        t += dt
    rho = np.hypot(X, Y)
    finite = np.isfinite(X).all() and np.isfinite(Y).all() and np.isfinite(Z).all()
    turns = []
    for j in range(N):
        P = np.stack([X[:, j], Y[:, j], Z[:, j]], 1)
        V = np.diff(P, axis=0)
        nn = np.linalg.norm(V, axis=1) + 1e-300
        U = V / nn[:, None]
        c = np.einsum('ij,ij->i', U[1:], U[:-1])
        turns.append(np.degrees(np.arccos(np.clip(c, -1, 1))))
    T = np.concatenate(turns)
    inside = rho <= np.sqrt(F_new(Z, D2))
    print("  [%-26s] 有界=%s  z∈[%+.4f,%+.4f]  rho_max=%.4f  越界=%.4f%%" %
          (label, "是" if finite else "否(NaN)", np.nanmin(Z), np.nanmax(Z),
           np.nanmax(rho), 100 * (1 - inside.mean())))
    print("  %-28s 单步转角 mean=%.4f  p99=%.4f  p999=%.4f  max=%.4f deg" %
          ("", np.nanmean(T), np.nanpercentile(T, 99), np.nanpercentile(T, 99.9), np.nanmax(T)))
    return X, Y, Z, T


print("\n" + "=" * 78)
print("E. C∞ 化方案测试（只改光滑化与软壁，物理参数 R/J/OM0/RC/R0J/EPS 全部不动）")
print("=" * 78)
print("  基线（原版，带硬 clip + 硬投影）:")
run_orig_turn = None
print("  以上见上一节：mean=0.7001 p99=2.7775 max=66.8603 deg，clip 触发 6+1005 次\n")

print("  方案 A：解析场 + 光滑软壁（无任何 clip/投影）:")
run(label="A  软壁 KR=200 KZ=200")
run(label="A2 软壁 KR=400 KZ=400", KR=400.0, KZ=400.0)
run(label="A3 软壁 KR=120 KZ=120", KR=120.0, KZ=120.0)

print("\n  dt 敏感性（A 档）:")
for d in (0.0022, 0.0011, 0.00055):
    run(dt=d, label="A  dt=%.4f" % d)

# ---------- 光滑性证书 ----------
print("\n" + "=" * 78)
print("F. 光滑性证书：改造后各原语是否已连续可导")
print("=" * 78)
fld = make_field()
print("  [sgn(z) 跳变] 改造后 vz(z=+0)-vz(z=-0):")
for (x, y) in [(0.05, 0.0), (0.30, 0.10), (1.20, 0.0)]:
    print("     rho=%5.2f :  %+.3e   (原版为 %+.5f)" %
          (np.hypot(x, y), fld(x, y, 1e-9, 0)[2] - fld(x, y, -1e-9, 0)[2],
           2 * m.J * np.exp(-(x * x + y * y) / m.R0J ** 2)))
print("  [F' 连续性] 改造后在两端 H=1e-6 双侧导数差:")
for zc, nm in ((ZLO, "钝端"), (ZHI, "尖端")):
    fp = (F_new(zc + 1e-6, 0.01) - F_new(zc, 0.01)) / 1e-6
    fm = (F_new(zc, 0.01) - F_new(zc - 1e-6, 0.01)) / 1e-6
    print("     %s : F'+=%+9.5f  F'-=%+9.5f  ΔF'=%.3e  (原版 3.20 / 2.03)" % (nm, fp, fm, fp - fm))
print("  [轴上可导性] 改造后 rho*sin(3phi) 的方向依赖（应随 eps->0 趋于一致）:")
for e in (1e-2, 1e-3, 1e-4):
    g45 = (3 * e * e * e - e ** 3) / (2 * e * e + 1e-6)
    g0 = 0.0
    print("     eps=%.0e :  g(e,e)/rho=%+9.6f   g(e,0)/rho=%+9.6f   差=%.2e" %
          (e, g45 / (e * np.sqrt(2)), g0 / e, abs(g45 / (e * np.sqrt(2)) - g0 / e)))
print("  [硬跳变] 投影补丁: 已删除（软壁为 C∞ 力，无状态跳变）")
