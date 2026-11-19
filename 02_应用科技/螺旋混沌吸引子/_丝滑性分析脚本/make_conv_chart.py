# -*- coding: utf-8 -*-
"""生成「丝滑性收敛判别图」：最大单步转角 vs dt（原版 vs 解析版）"""
import importlib.util
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.style.use("dark_background")
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

SRC = r"D:\AAA我的文件\螺旋混沌吸引子\halo_egg_attractor.py"
spec = importlib.util.spec_from_file_location("egg", SRC)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
S, B, SA, CA = m.S, m.B, m.SA, m.CA
ZLO, ZHI = m.Z_LO, m.Z_HI
T_TOTAL = 15000 * 0.0022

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


def run_orig(dt, steps):
    x, y, z = X0.copy(), Y0.copy(), Z0.copy(); t = 0.0
    X = np.empty((steps, N)); Y = np.empty((steps, N)); Zs = np.empty((steps, N))
    for i in range(steps):
        X[i], Y[i], Zs[i] = x, y, z
        x, y, z = m.rk4(x, y, z, t, dt); t += dt
        z = np.clip(z, ZLO + 1e-4, ZHI - 1e-4)
        rb = np.sqrt(m.egg_F(z)); re = np.sqrt(x * x + y * y)
        over = re > rb
        if over.any():
            f = 0.9995 * rb[over] / re[over]
            x[over] *= f; y[over] *= f
    return turns_of(X, Y, Zs)


def F_new(z, D2, e_v=1e-6):
    zt = z / S
    v = S * S * (1.0 / (B - zt * SA) ** 2 - (zt * CA) ** 2)
    return D2 + 0.5 * (v + np.sqrt(v * v + e_v * e_v))


def Fp_new(z, D2, e_v=1e-6):
    zt = z / S
    v = S * S * (1.0 / (B - zt * SA) ** 2 - (zt * CA) ** 2)
    vt = S * (2.0 * SA / (B - zt * SA) ** 3 - 2.0 * zt * CA * CA)
    return 0.5 * (1.0 + v / np.sqrt(v * v + e_v * e_v)) * vt


def run_new(dt, steps):
    D2, SIGk, KR, KZ, ZM, RM, TD, EA2 = 0.01, 2e-3, 200.0, 200.0, 0.06, 0.01, 0.04, 1e-6
    ZTOP, ZBOT = ZHI - ZM, ZLO + ZM

    def sp(s):
        return 0.5 * (s + np.sqrt(s * s + SIGk * SIGk))

    def fld(x, y, z, t):
        rho2 = x * x + y * y + EA2; rho = np.sqrt(rho2); r2 = x * x + y * y + z * z
        F = F_new(z, D2); Fp = Fp_new(z, D2)
        vz = 2.0 * z * (1.0 - 2.0 * rho2 / F)
        vr = -rho * (1.0 - rho2 / F + z * rho2 * Fp / (F * F))
        vz += m.J * np.exp(-r2 / (m.R0J * m.R0J)) * np.tanh(z / TD)
        c1, s1 = np.cos(0.9 * t), np.sin(0.9 * t)
        c2, s2 = np.cos(0.6 * t), np.sin(0.6 * t)
        vr += m.EPS * (c1 * (3 * x * x * y - y ** 3) / rho2 + s1 * (x ** 3 - 3 * x * y * y) / rho2)
        vz += m.EPS * z * (c2 * (x * x - y * y) / rho2 - s2 * 2 * x * y / rho2)
        re = np.sqrt(F)
        vr += -KR * sp(rho - (re - RM))
        vz += -KZ * sp(z - ZTOP) + KZ * sp(ZBOT - z)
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

    x, y, z = X0.copy(), Y0.copy(), Z0.copy(); t = 0.0
    X = np.empty((steps, N)); Y = np.empty((steps, N)); Zs = np.empty((steps, N))
    for i in range(steps):
        X[i], Y[i], Zs[i] = x, y, z
        x, y, z = rk4(x, y, z, t); t += dt
    return turns_of(X, Y, Zs)


DTS = [2.2e-3, 1.1e-3, 5.5e-4, 2.75e-4]
od, nd = [], []
for dt in DTS:
    st = int(round(T_TOTAL / dt))
    To = run_orig(dt, st)
    Tn = run_new(dt, st)
    od.append((np.max(To), np.percentile(To, 99.9)))
    nd.append((np.max(Tn), np.percentile(Tn, 99.9)))
    print("dt=%.2e  orig max=%.3f p999=%.3f  |  new max=%.3f p999=%.3f" %
          (dt, od[-1][0], od[-1][1], nd[-1][0], nd[-1][1]), flush=True)

np.save(r"C:\Users\ThinkPad\AppData\Local\Temp\conv_dts.npy", np.array(DTS))
np.save(r"C:\Users\ThinkPad\AppData\Local\Temp\conv_od.npy", np.array(od))
np.save(r"C:\Users\ThinkPad\AppData\Local\Temp\conv_nd.npy", np.array(nd))

dts = np.array(DTS)
od = np.array(od); nd = np.array(nd)

fig, axes = plt.subplots(1, 2, figsize=(15.5, 6.0), dpi=140)
fig.patch.set_facecolor("black")

ax = axes[0]
ax.set_facecolor("#07070c")
ax.loglog(dts, od[:, 0], "o-", color="#ff2f5e", lw=2.4, ms=8, label="原版（硬 clip+投影）  max")
ax.loglog(dts, od[:, 1], "s--", color="#ff8fa8", lw=1.6, ms=6, label="原版  p99.9")
ax.loglog(dts, nd[:, 0], "o-", color="#00d5ff", lw=2.4, ms=8, label="解析版（C∞）  max")
ax.loglog(dts, nd[:, 1], "s--", color="#7fe6ff", lw=1.6, ms=6, label="解析版  p99.9")

# 参考斜率 = 1（光滑曲线：转角 ~ kappa*|v|*dt）
ref = nd[0, 0] * (dts / dts[0])
ax.loglog(dts, ref, ":", color="#ffd447", lw=1.6, label="斜率 1 参考线（转角 ∝ dt）")

ax.axhline(od[:, 0].mean(), color="#ff2f5e", lw=1.0, ls=":", alpha=0.5)
ax.annotate("原版：与 dt 无关\n（46～76° 之间乱跳）\n⇒ 真折角，dt→0 也不消失",
            xy=(dts[1], od[1, 0]), xytext=(dts[0] * 1.15, 6.0), fontsize=9.5, color="#ff2f5e",
            arrowprops=dict(arrowstyle="->", color="#ff2f5e"))
ax.annotate("解析版：严格 ∝ dt\n（收敛比 1.85 / 1.96 / 1.99）\n⇒ 纯离散残差，dt→0 时归零",
            xy=(dts[2], nd[2, 0]), xytext=(dts[0] * 0.42, 1.05), fontsize=9.5, color="#00d5ff",
            arrowprops=dict(arrowstyle="->", color="#00d5ff"))

ax.set_xlabel("RK4 步长  dt", fontsize=11)
ax.set_ylabel("单步转角（度，log）", fontsize=11)
ax.set_title("① 最大单步转角 随 dt 的收敛性\n（判定：∝dt ⇒ 光滑；与 dt 无关 ⇒ 真折角）",
             fontsize=12, fontweight="bold")
ax.grid(alpha=0.25, which="both")
ax.legend(fontsize=9, loc="lower right", framealpha=0.3)
ax.set_ylim(0.3, 130)

# ---------- 面板 ②：破绽清单 ----------
ax = axes[1]
ax.set_facecolor("#07070c")
items = [
    "sgn(z) 不连续\n(ρ=0.05 处 vz 跳变)",
    "F 两端 clip 折角\n(ΔF′ 钝端)",
    "F 两端 clip 折角\n(ΔF′ 尖端)",
    "硬跳变次数\n(clip+投影/15000步·22条)",
]
before = [12.106, 3.20, 2.03, 1011.0]
after = [3.07e-7, 2.15e-3, 7.87e-2, 0.0]
y = np.arange(len(items))[::-1]
ax.barh(y + 0.19, before, height=0.36, color="#ff2f5e", label="原版")
ax.barh(y - 0.19, np.maximum(after, 1e-8), height=0.36, color="#00d5ff", label="解析版（C∞）")
ax.set_yticks(y); ax.set_yticklabels(items, fontsize=9.5)
ax.set_xscale("log"); ax.set_xlim(1e-8, 5e3)
ax.set_xlabel("跳变 / 残差幅度（log）", fontsize=11)
ax.set_title("② 四处破绽的幅度：原版 vs 解析版\n（解析版的 1e-7 / 1e-3 量级均为有限差分误差，非真跳变）",
             fontsize=12, fontweight="bold")
ax.grid(alpha=0.25, axis="x", which="both")
ax.legend(fontsize=9.5, loc="lower right", framealpha=0.3)
for yy, b, a in zip(y, before, after):
    ax.text(b * 1.25, yy + 0.19, "%.3g" % b, va="center", fontsize=8.5, color="#ff8fa8")
    ax.text(max(a, 1e-8) * 1.25, yy - 0.19, "%.3g" % a, va="center", fontsize=8.5, color="#7fe6ff")

plt.suptitle("黄金极限蛋外鞘吸引子  ·  丝滑性（C∞）判别报告", fontsize=14, fontweight="bold", y=1.01)
plt.tight_layout()
out = r"D:\AAA我的文件\螺旋混沌吸引子\黄金极限蛋外鞘_丝滑性判别.png"
plt.savefig(out, dpi=140, bbox_inches="tight", facecolor="black")
print("saved", out)
