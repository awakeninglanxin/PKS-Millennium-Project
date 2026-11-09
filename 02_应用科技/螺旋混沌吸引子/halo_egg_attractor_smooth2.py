# -*- coding: utf-8 -*-
"""
黄金极限蛋外鞘吸引子  ::  解析版 v2（C∞）＋ 调参转台2
===============================================================================
本文件 = halo_egg_attractor_smooth.py 的【调参版】，输出 黄金极限蛋外鞘_转台2.mp4。

【本次调参】在当前值 (R=2.0 / J=6.6 / OM0=4.8) 基础上再乘：
    R    x2   ->  4.0    （晕/蛋半径，整体放大一倍）
    J    x3   ->  19.8   （喷流冲力；越大越细越急）
    OM0  x2   ->  9.6    （回程绕轴的圈数密度）
  ⇒ 相对最初的 baseline (R=1.0 / J=2.2 / OM0=2.4) 累计为 x4 / x9 / x4。
  丝滑化改造（六项）与 halo_egg_attractor_smooth.py 完全一致，一字未改。
===============================================================================
本文件是 halo_egg_attractor.py 的【丝滑化】版本。物理参数
(R / J / OM0 / RC / R0J / EPS / 初始种子) 一个都没动，只做【光滑化】改造。

原版为什么不是 C∞（四点破绽）
-------------------------------------------------------------------------------
 1. field() 里的  np.where(z>=0, 1, -1)          —— 就是 sgn(z)，在 z=0 【不连续】
 2. egg_F()/egg_Fp() 里的 np.clip(z, Z_LO, Z_HI) —— 两端各一个 C0 折角，ΔF' 达 3.20
 3. egg_F() 里的 np.maximum(v, 0.0)              —— 同上，第二处折角
 4. integrate() 里的 z=clip(...) + 按比例拉回蛋面 —— 【不连续的状态跳变】（实测触发 1005 次）
另有两个"不彻底"的伪光滑：
 5. rho = sqrt(x^2+y^2) + 1e-12   —— 常数加在 sqrt 外面，抹不掉原点锥尖
 6. EPS*rho*sin(3ph+0.9t) 这类"rho × 方位角函数"—— 在轴上不可导

本版的六项改造（全部替换为【实解析】原语）
-------------------------------------------------------------------------------
 A. rho^2 = x^2 + y^2 + EPS_A2  （EPS_A2>0），rho = sqrt(rho^2)
    -> x/rho、(rho+RC)^1.5 全解析
 B. F(z)  = DELTA2 + 1/2*( v + sqrt(v^2+E_V^2) )      （光滑 max，无 clip）
    F'(z) = 解析求导
 C. sgn(z)      -> tanh(z / TANH_D)
 D. rho*sin(3ph+..) -> (3x^2 y - y^3)/rho^2 等【多项式/rho^2】形式（与原式逐点等价）
 E. 删除全部 clip / 投影补丁，改用【C∞ 软壁】：
      s -> 1/2*( s + sqrt(s^2+SIG^2) )          光滑正部（无折角）
      径向：  vr += -KR * sp( rho - (rho_e - RM) )
      轴向：  vz += -KZ * sp( z - (Z_TOP) ) + KZ * sp( Z_BOT - z )
 F. 硬跳变清零 —— 状态不再被"拉回"，只受 C∞ 力

结论（数值判别实验，见 黄金极限蛋_丝滑性检验报告.md）
-------------------------------------------------------------------------------
  最大单步转角 vs dt：  原版 66.9/45.9/59.7/75.8 度（与 dt 无关 ⇒ 真折角）
                        本版 16.9/ 9.1/ 4.7/ 2.3 度（∝ dt ⇒ 纯离散残差 ⇒ 光滑）

  RK4 步长取 dt=5.5e-4（比原版细 4 倍），绘图每 8 点抽 1（与原版图面密度一致）。

遵循 SOUL 铁律 175：3D 一律等轴 + 等角投影（elev=35.264°, 正交）。

用法:
    python halo_egg_attractor_smooth.py all      # 2D剖面 + 静图 + 80帧转台
    python halo_egg_attractor_smooth.py still
    python halo_egg_attractor_smooth.py frames
    python halo_egg_attractor_smooth.py test
"""

import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from mpl_toolkits.mplot3d.art3d import Line3DCollection

plt.style.use("dark_background")
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

OUTDIR = r"D:\AAA我的文件\螺旋混沌吸引子"
FRAMEDIR = os.path.join(OUTDIR, "_frames_egg_smooth2")
os.makedirs(FRAMEDIR, exist_ok=True)

PNG_PROFILE = os.path.join(OUTDIR, "黄金极限蛋外鞘_转台2_剖面等轴.png")
PNG_STILL = os.path.join(OUTDIR, "黄金极限蛋外鞘_转台2_等角投影.png")

# =====================================================================
# 1. 几何常数（黄金极限蛋 φ 精确解）+ 尺度归一
# =====================================================================
PHI = (1.0 + np.sqrt(5.0)) / 2.0
K = 1.0 / PHI
B = PHI
A_ANG = np.arctan(K)
SA, CA = np.sin(A_ANG), np.cos(A_ANG)
R = 4.0                       # ← 调参: R x2 (原 2.0)


def rho_egg_u(z):
    """未缩放蛋形母线（仅用于定几何常数，不参与矢量场）。"""
    v = 1.0 / (B - z * SA) ** 2 - (z * CA) ** 2
    return np.sqrt(np.maximum(v, 0.0))


_zz = np.linspace(-1.0, 1.4, 400001)
_rr = rho_egg_u(_zz)
_ok = _rr > 0
Z_LO_U, Z_HI_U = _zz[_ok].min(), _zz[_ok].max()
R_MAX_U = _rr.max()
S = R / R_MAX_U
Z_LO, Z_HI = Z_LO_U * S, Z_HI_U * S
Z_C = 0.5 * (Z_LO + Z_HI)

# ---- C∞ 化参数 ----
DELTA2 = (0.05 * R) ** 2      # 蛋尖/蛋钝端的解析正则（与原版一致，保持外观）
E_V = 1e-6                    # 光滑 max 的宽度（v 空间）
EPS_A2 = 1e-6                 # 轴正则：rho^2 = x^2+y^2+EPS_A2
TANH_D = 0.04                 # sgn 替代：tanh(z/TANH_D)
SIG = 2e-3                    # 软壁宽度
KR, KZ = 200.0, 200.0         # 径向/轴向软壁刚度
ZM = 0.030 * R                # 轴向软壁位置（距尖/钝端）  ← 随 R 等比放大
RM = 0.005 * R                # 径向软壁留白              ← 随 R 等比放大

# ---- RK4 与绘图 ----
DT = 5.5e-4
STEPS = 60000                 # 总时长 33.0，与原版一致
TRAJ_STRIDE = 8               # 抽点：60000/8 = 7500 点/条，与原版图面密度一致


def egg_F(zs):
    """F(z) = rho_e(z)^2 —— 实解析（光滑 max，无 clip，处处 > DELTA2）。"""
    z = zs / S
    v = S * S * (1.0 / (B - z * SA) ** 2 - (z * CA) ** 2)
    return DELTA2 + 0.5 * (v + np.sqrt(v * v + E_V * E_V))


def egg_Fp(zs):
    """dF/dz —— 解析求导。"""
    z = zs / S
    v = S * S * (1.0 / (B - z * SA) ** 2 - (z * CA) ** 2)
    vt = S * (2.0 * SA / (B - z * SA) ** 3 - 2.0 * z * CA * CA)
    return 0.5 * (1.0 + v / np.sqrt(v * v + E_V * E_V)) * vt


Z_TOP = Z_HI - ZM
Z_BOT = Z_LO + ZM

print("φ=%.15f  k=1/φ=%.15f  b=φ=%.15f  α=%.9f°" % (PHI, K, B, np.degrees(A_ANG)))
print("解析正则: DELTA2=%.6f(δ=%.4f)  E_V=%.0e  EPS_A2=%.0e  TANH_D=%.3f" %
      (DELTA2, np.sqrt(DELTA2), E_V, EPS_A2, TANH_D))
print("软壁: SIG=%.1e KR=%.0f KZ=%.0f  Z_TOP=%.4f Z_BOT=%.4f RM=%.3f" % (SIG, KR, KZ, Z_TOP, Z_BOT, RM))
print("RK4: dt=%.1e steps=%d (总时长 %.2f)  抽点 stride=%d" % (DT, STEPS, STEPS * DT, TRAJ_STRIDE))

# =====================================================================
# 2. 实解析矢量场 + RK4（无任何 clip / 投影）
# =====================================================================
J, OM0, RC, R0J, EPS = 19.8, 9.6, 0.22, 0.17, 0.055    # ← 调参: J x3, OM0 x2
print("调参 v2: R=%.2f (x2)  J=%.2f (x3)  OM0=%.2f (x2)  RC=%.2f  R0J=%.2f  EPS=%.3f"
      % (R, J, OM0, RC, R0J, EPS))


def _sp(s):
    """光滑正部：1/2*(s+sqrt(s^2+SIG^2)) —— C∞，s<0 时按 SIG^2/(4|s|) 衰减。"""
    return 0.5 * (s + np.sqrt(s * s + SIG * SIG))


def field(x, y, z, t):
    rho2 = x * x + y * y + EPS_A2
    rho = np.sqrt(rho2)
    r2 = x * x + y * y + z * z

    F = egg_F(z)
    Fp = egg_Fp(z)

    vz = 2.0 * z * (1.0 - 2.0 * rho2 / F)
    vr = -rho * (1.0 - rho2 / F + z * rho2 * Fp / (F * F))

    # 中心抛射：sgn(z) -> tanh(z/TANH_D)（C∞）
    vz += J * np.exp(-r2 / (R0J * R0J)) * np.tanh(z / TANH_D)

    # 编织扰动：写成 多项式/rho^2（与原式逐点等价，但轴上解析）
    c1, s1 = np.cos(0.9 * t), np.sin(0.9 * t)
    c2, s2 = np.cos(0.6 * t), np.sin(0.6 * t)
    vr += EPS * (c1 * (3 * x * x * y - y ** 3) / rho2
                 + s1 * (x ** 3 - 3 * x * y * y) / rho2)
    vz += EPS * z * (c2 * (x * x - y * y) / rho2 - s2 * 2.0 * x * y / rho2)

    # C∞ 软壁（替代硬 clip / 硬投影）
    re = np.sqrt(F)
    vr += -KR * _sp(rho - (re - RM))
    vz += -KZ * _sp(z - Z_TOP) + KZ * _sp(Z_BOT - z)

    om = OM0 / (rho + RC) ** 1.5
    return vr * (x / rho) - om * y, vr * (y / rho) + om * x, vz


def rk4(x, y, z, t, dt):
    k1 = field(x, y, z, t)
    k2 = field(x + .5 * dt * k1[0], y + .5 * dt * k1[1], z + .5 * dt * k1[2], t + .5 * dt)
    k3 = field(x + .5 * dt * k2[0], y + .5 * dt * k2[1], z + .5 * dt * k2[2], t + .5 * dt)
    k4 = field(x + dt * k3[0], y + dt * k3[1], z + dt * k3[2], t + dt)
    return (x + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
            y + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]),
            z + dt / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]))


def integrate(N=22, steps=STEPS, dt=DT, seed=11):
    """全程无补丁：不 clip、不投影，只靠 C∞ 软壁约束。"""
    rng = np.random.default_rng(seed)
    rho_eq = float(np.sqrt(egg_F(0.0)))
    rho0 = 0.06 + 0.80 * rho_eq * rng.random(N)
    phi0 = 2 * np.pi * rng.random(N)
    sgn = rng.choice([-1.0, 1.0], size=N)
    x, y = rho0 * np.cos(phi0), rho0 * np.sin(phi0)
    z = sgn * (0.01 + 0.05 * rng.random(N))

    X = np.empty((steps, N)); Y = np.empty((steps, N)); Z = np.empty((steps, N))
    t = 0.0
    max_over, max_pene = 0.0, 0.0
    for i in range(steps):
        X[i], Y[i], Z[i] = x, y, z
        x, y, z = rk4(x, y, z, t, dt)
        t += dt
        re = np.hypot(x, y)
        rb = np.sqrt(egg_F(z))
        max_over = max(max_over, float((re - rb).max()))
        max_pene = max(max_pene, float(np.maximum(np.maximum(z - Z_TOP, Z_BOT - z), 0.0).max()))
    print("软壁诊断: 径向最大越界 %+.6f  (留白 RM=%.3f)   轴向最大侵入 %.6f  (软壁距端 ZM=%.3f)"
          % (max_over, RM, max_pene, ZM))
    print("补丁诊断: clip 事件 0 次, 投影事件 0 次  (原版为 6 + 1005 次)")
    return X, Y, Z


# =====================================================================
# 3. 配色 / 绘制参数
# =====================================================================
COL_UP, COL_DN, COL_DISC, COL_HI = "#ff2f5e", "#00d5ff", "#ffd447", "#fffbd6"
TRAJ_LW, TRAJ_ALPHA = 0.95, 0.34
GLOW_LW, GLOW_ALPHA = 4.20, 0.070
HI_LOOPS = (2, 8, 16)
SHELL_ALPHA, SHELL_LW = 0.42, 0.80
DISC_ALPHA, DISC_LW = 0.34, 0.62
N_AZ_SHELL = 12
ELEV_ISO = 35.264390
ZOOM = 1.75

EGG_CMAP = LinearSegmentedColormap.from_list(
    "eggzc", ["#00d5ff", "#4a7dff", "#b06bff", "#ff2f5e", "#ffb02e"])

# =====================================================================
# 4. 绘制
# =====================================================================
def egg_shell(ax, n_az=N_AZ_SHELL, alpha=SHELL_ALPHA, lw=SHELL_LW):
    zz = np.linspace(Z_LO, Z_HI, 300)
    rr = np.sqrt(egg_F(zz))
    cols = EGG_CMAP((zz - Z_LO) / (Z_HI - Z_LO))
    segs, segc = [], []
    for k in range(n_az):
        p = 2 * np.pi * k / n_az
        cx, cy = np.cos(p), np.sin(p)
        for i in range(len(zz) - 1):
            segs.append([(rr[i] * cx, rr[i] * cy, zz[i]),
                         (rr[i + 1] * cx, rr[i + 1] * cy, zz[i + 1])])
            segc.append(cols[i])
    ax.add_collection3d(Line3DCollection(segs, colors=segc, linewidths=lw, alpha=alpha))


def egg_rings(ax, n_ring=16, alpha=0.10, lw=0.35):
    th = np.linspace(0, 2 * np.pi, 200)
    for zt in np.linspace(Z_LO + 0.03 * (Z_HI - Z_LO), Z_HI - 0.03 * (Z_HI - Z_LO), n_ring):
        r = float(np.sqrt(egg_F(zt)))
        c = EGG_CMAP((zt - Z_LO) / (Z_HI - Z_LO))
        ax.plot(r * np.cos(th), r * np.sin(th), np.full_like(th, zt), color=c, lw=lw, alpha=alpha)


def disc(ax, alpha=DISC_ALPHA, lw=DISC_LW):
    Rd = 0.995 * float(np.sqrt(egg_F(0.0)))
    for rr in np.linspace(0.14 * Rd, Rd, 9):
        th = np.linspace(0, 2 * np.pi, 240)
        ax.plot(rr * np.cos(th), rr * np.sin(th), np.zeros_like(th),
                color=COL_DISC, lw=lw * 0.85, alpha=alpha * 0.9)
    for k in range(24):
        r = np.linspace(0.13 * Rd, Rd, 320)
        th = 2 * np.pi * k / 24 + 2.4 * np.log(Rd / r)
        ax.plot(r * np.cos(th), r * np.sin(th), np.zeros_like(r), color=COL_DISC, lw=lw, alpha=alpha)


def core(ax, r=R):
    ax.plot([0, 0], [0, 0], [-0.30 * R, 1.05 * R], color="#ffe08a", lw=1.0,
            ls=(0, (4, 4)), alpha=0.55, zorder=4)
    for s, c, a in ((2100, "#ff9d2e", 0.07), (1200, "#ffbf4d", 0.13),
                    (620, "#ffcf6b", 0.28), (170, "#fffbe8", 1.0)):
        ax.scatter([0], [0], [0], s=s, c=c, edgecolors="none", alpha=a, zorder=5 + a)


def trajectories(ax, X, Y, Z, up, detailed=True):
    st = TRAJ_STRIDE if detailed else TRAJ_STRIDE * 2
    for j in range(X.shape[1]):
        c = COL_UP if up[j] else COL_DN
        ax.plot(X[::st * 3, j], Y[::st * 3, j], Z[::st * 3, j],
                color=c, lw=GLOW_LW, alpha=GLOW_ALPHA, solid_capstyle="round", zorder=2)
        ax.plot(X[::st, j], Y[::st, j], Z[::st, j],
                color=c, lw=TRAJ_LW, alpha=TRAJ_ALPHA, solid_capstyle="round", zorder=3)
    for j in HI_LOOPS:
        ax.plot(X[::st, j], Y[::st, j], Z[::st, j], color=COL_HI, lw=1.30, alpha=0.72, zorder=7)


def frame(ax, azim=-58.0, elev=ELEV_ISO):
    """等轴 + 等角投影（SOUL 铁律 175）。"""
    hz = max(Z_HI - Z_C, Z_C - Z_LO)
    hr = float(np.sqrt(np.max(egg_F(np.linspace(Z_LO, Z_HI, 2000)))))
    L = max(hz, hr) * 1.06
    ax.set_xlim(-L, L); ax.set_ylim(-L, L)
    ax.set_zlim(Z_C - L, Z_C + L)
    ax.set_box_aspect((1, 1, 1), zoom=ZOOM)
    ax.set_proj_type("ortho")
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    return L


def render(ax, X, Y, Z, up, azim, detailed=True):
    egg_shell(ax)
    egg_rings(ax)
    trajectories(ax, X, Y, Z, up, detailed=detailed)
    disc(ax)
    core(ax)
    return frame(ax, azim=azim)


# =====================================================================
# 5. 出版
# =====================================================================
def save_png(path, fig, dpi):
    fig.savefig(path, dpi=dpi, facecolor="black")
    plt.close(fig)
    print("saved", path)


def do_profile():
    fig = plt.figure(figsize=(13.5, 8.2), dpi=150)
    fig.patch.set_facecolor("black")
    ax = fig.add_subplot(111); ax.set_facecolor("black")

    zz = np.linspace(Z_LO, Z_HI, 3000)
    rr = np.sqrt(egg_F(zz))
    ax.plot(rr, zz, color="#ff2f5e", lw=2.6, label="黄金极限蛋外鞘  ρe(z)  (k=1/φ, b=φ)")
    ax.plot(-rr, zz, color="#ff2f5e", lw=2.6)
    ax.fill_betweenx(zz, -rr, rr, color="#ff2f5e", alpha=0.07)

    th = np.linspace(-np.pi / 2, np.pi / 2, 800)
    ax.plot(R * np.cos(th), R * np.sin(th), color="#8a94a6", lw=2.0, ls="--", label="原球壳  r = R = %.1f" % R)
    ax.plot(-R * np.cos(th), R * np.sin(th), color="#8a94a6", lw=2.0, ls="--")

    ax.axhline(0, color="#7a8494", lw=0.9, ls=":")
    ax.axvline(0, color="#7a8494", lw=0.9, ls=":")
    ax.scatter([0], [0], s=190, c="#fffbe8", zorder=6, label="黑洞质点  (0, 0, 0)")
    ax.scatter([0], [0], s=900, c="#ffcf6b", alpha=0.25, zorder=5, edgecolors="none")

    for zt, txt, dy in ((Z_HI, "尖端  z=+%.4f" % Z_HI, 0.16), (Z_LO, "钝端  z=%.4f" % Z_LO, -0.30)):
        ax.annotate(txt, xy=(0, zt), xytext=(0.18 * R, zt + dy), fontsize=10, color="#ffd447",
                    arrowprops=dict(arrowstyle="->", color="#ffd447", lw=1.0))
    ax.annotate("赤道半径 ρe(0)=%.4f" % float(np.sqrt(egg_F(0.0))),
                xy=(float(np.sqrt(egg_F(0.0))), 0), xytext=(0.51 * R, -1.15), fontsize=10,
                color="#00d5ff", arrowprops=dict(arrowstyle="->", color="#00d5ff", lw=1.0))

    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim(-1.15 * R, 1.15 * R); ax.set_ylim(Z_LO - 0.22 * R, Z_HI + 0.22 * R)
    ax.legend(fontsize=10.5, loc="upper left", framealpha=0.25)
    ax.grid(alpha=0.18)
    ax.set_xlabel("ρ  (径向)", fontsize=11); ax.set_ylabel("z  (轴向)", fontsize=11)
    ax.set_title("蛋形外鞘 vs 球壳  ·  剖面（等轴）  R=%.1f  ·  黑洞质点 = 蛋形坐标原点 (0,0,0)" % R,
                 fontsize=13.5, fontweight="bold")
    plt.tight_layout()
    save_png(PNG_PROFILE, fig, 150)


def do_still(X, Y, Z, up):
    fig = plt.figure(figsize=(9.4, 11.0), dpi=165)
    fig.patch.set_facecolor("black")
    ax = fig.add_subplot(111, projection="3d"); ax.set_facecolor("black")
    render(ax, X, Y, Z, up, azim=45.0)
    legend = [("●  黄金极限蛋外鞘（吸引子外界）", "#ff2f5e"),
              ("⊙  黑洞质点  (0,0,0)", "#fffbe8"),
              ("─  上喷流 / 沿蛋壳回落  z>0", "#ff2f5e"),
              ("─  下喷流 / 沿蛋壳回落  z<0", "#00d5ff"),
              ("─  赤道吸积盘  z=0", "#ffd447")]
    for i, (txt, col) in enumerate(legend):
        fig.text(0.035, 0.935 - 0.028 * i, txt, color=col, fontsize=10.5, ha="left")
    fig.text(0.5, 0.035,
             "黄金极限蛋外鞘吸引子 · 解析版(C∞) · 转台2 · 黑洞质点置于蛋形坐标原点 (0,0,0)\n"
             "shell:  x² + y² = 1/(b − z·sin(atan k))² − (z·cos(atan k))²      "
             "k = 1/φ   b = φ   α = 31.7175°\n"
             "tuned  R x2 (%.1f)  ·  J x3 (%.1f)  ·  Ω₀ x2 (%.1f)   ·   "
             "isometric projection (elev 35.264°)   ·   dt = %.1e" % (R, J, OM0, DT),
             color="#f2f6ff", ha="center", fontsize=10.5, linespacing=1.6)
    plt.subplots_adjust(left=0.005, right=0.995, top=0.997, bottom=0.085)
    save_png(PNG_STILL, fig, 165)


def do_frames(X, Y, Z, up, nf=80, test_only=False):
    nf = 1 if test_only else nf
    for i in range(nf):
        az = -58.0 + 360.0 * i / nf
        fig = plt.figure(figsize=(8.6, 8.6), dpi=140)
        fig.patch.set_facecolor("black")
        a2 = fig.add_subplot(111, projection="3d"); a2.set_facecolor("black")
        render(a2, X, Y, Z, up, azim=az, detailed=True)
        plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
        fig.savefig(os.path.join(FRAMEDIR, "f%03d.png" % i), facecolor="black")
        plt.close(fig)
        if i % 10 == 0 or test_only:
            print("frame", i, flush=True)
    print("frames done ->", FRAMEDIR)


def main():
    mode = (sys.argv[1] if len(sys.argv) > 1 else "all").lower()
    print("integrating analytic (C-infinity) egg-boundary attractor ...")
    X, Y, Z = integrate()
    print("done:", X.shape, " z∈[%.4f, %.4f]" % (Z.min(), Z.max()))
    up = Z[0] > 0
    if mode in ("all", "profile"):
        do_profile()
    if mode in ("all", "still"):
        do_still(X, Y, Z, up)
    if mode in ("all", "frames", "test"):
        do_frames(X, Y, Z, up, test_only=(mode == "test"))


if __name__ == "__main__":
    main()
