# -*- coding: utf-8 -*-
"""
球形双涡漩吸引子  ::  解析版 v2（C∞ 丝滑化）＋ 调参转台2
===============================================================================
源脚本 : halo_jet_attractor_tuned.py   (TUNED: R x2 | J x3 | Omega0 x2)
本版做两件事，且只做这两件事：
  (1) 【丝滑化 C∞】—— 与 halo_egg_attractor_smooth.py 完全同一套六项改造，
      消除原版里 4 处破坏 C∞ 的原语（sgn / 硬 clip / +1e-12 / 硬拉回）；
  (2) 【调参】在当前 tuned 值上再乘  R x2 | J x3 | Omega0 x2
      ⇒ R = 4.0 ,  J = 19.8 ,  OM0 = 9.6
       （相对最初 baseline R=1.0/J=2.2/OM0=2.4 累计为 x4 / x9 / x4）

原版为什么不是 C∞（四处破绽）
-------------------------------------------------------------------------------
 1. field()  np.where(z>=0, 1, -1)                 —— 即 sgn(z)，z=0 处【不连续】
 2. field()  rho = sqrt(x^2+y^2) + 1e-12           —— 常数加在 sqrt 外面，抹不掉原点锥尖
 3. field()  EPS*rho*sin(3ph+0.9t) 等"rho × 方位角" —— 轴上（rho=0）方向极限不存在
 4. integrate()  r>1.02R 时按比例拉回              —— 【不连续的状态跳变】

本版四项改造（全部换成【实解析】原语）
-------------------------------------------------------------------------------
 A. rho^2 = x^2 + y^2 + EPS_A2   ->  rho = sqrt(rho^2) 处处解析
 B. sgn(z)  ->  tanh(z / TANH_D)
 C. rho*sin(3ph+..) -> (3y - 4y^3/rho^2) 等【多项式/rho^2】（与原式逐点等价）
 D. 硬拉回 -> 【C∞ 软壁】 1/2*(s+sqrt(s^2+SIG^2)) 沿径向推回，无折角、无跳变

渲染沿用 v2 增强档（线条加粗 + 霓虹晕层 + 高饱和配色 + 等轴 + 等角投影）。

用法:
    python halo_jet_attractor_smooth_v2.py all      # 静图 + 80 帧转台
    python halo_jet_attractor_smooth_v2.py still
    python halo_jet_attractor_smooth_v2.py frames
    python halo_jet_attractor_smooth_v2.py test
"""

import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.style.use("dark_background")

# =====================================================================
# 0. 输出目录 (原脚本写死 /data/workspace/... 沙箱路径，Windows 必改)
# =====================================================================
OUTDIR = r"D:\AAA我的文件\螺旋混沌吸引子"
FRAMEDIR = os.path.join(OUTDIR, "_frames_v2s")
os.makedirs(FRAMEDIR, exist_ok=True)

PNG_STILL = os.path.join(OUTDIR, "球形双涡漩_转台2_等角投影.png")
LEGACY_VIEW = os.path.join(FRAMEDIR, "legacy_view_elev20.png")   # 供新旧对比

# =====================================================================
# 1. 参数  R x2 | J x3 | Omega0 x2
# =====================================================================
R    = 4.0      # halo (sphere) radius        [tuned 2.0 -> x2]
A    = 1.0
OM0  = 9.6      # winding / rotation strength [tuned 4.8 -> x2]
RC   = 0.22
J    = 19.8     # bipolar jet thrust          [tuned 6.6 -> x3]
R0J  = 0.17     # launcher mouth radius (kept -> jet is now much thinner/urgent)
EPS  = 0.055

# ---- C∞ 化参数（与蛋壳版同一套）----
EPS_A2 = 1e-6   # 轴正则：rho^2 = x^2+y^2+EPS_A2
TANH_D = 0.04   # sgn 替代：tanh(z/TANH_D)
SIG    = 2e-3   # 软壁宽度
KW     = 400.0  # 软壁刚度
RM     = 0.02 * R   # 软壁留白（距球面）

DT, STEPS = 5.5e-4, 60000        # 总时长 33.0（与原版一致），步长细 4 倍
print("调参 v2: R=%.2f (x2)  J=%.2f (x3)  OM0=%.2f (x2)  RC=%.2f  R0J=%.2f  EPS=%.3f"
      % (R, J, OM0, RC, R0J, EPS))
print("C∞ 化: EPS_A2=%.0e  TANH_D=%.2f  SIG=%.1e  KW=%.0f  RM=%.4f  dt=%.1e steps=%d"
      % (EPS_A2, TANH_D, SIG, KW, RM, DT, STEPS))

# =====================================================================
# 2. 精确经向流线：psi 的等值线（闭合胞）
# =====================================================================
def psi(rho, z, R):
    return rho * rho * z * (1.0 - (rho * rho + z * z) / (R * R))


C_RHO_F, C_Z_F = np.sqrt(0.4), 1.0 / np.sqrt(5.0)
PSI_MAX = 0.0715542 * R ** 3


def level_loop(c, R, n=620):
    """闭合经向曲线 psi(rho,z)=c  （上叶, c>0）。"""
    cx, cy = R * C_RHO_F, R * C_Z_F
    cc = cx * cx + cy * cy - R * R
    pts = np.empty((n, 2))
    for i, a in enumerate(np.linspace(0, 2 * np.pi, n, endpoint=False)):
        ca, sa = np.cos(a), np.sin(a)
        smax = 5.0 * R
        if ca < -1e-12:
            smax = min(smax, cx / (-ca))
        b = cx * ca + cy * sa
        if b * b - cc >= 0:
            s2 = -b + np.sqrt(b * b - cc)
            if s2 > 0:
                smax = min(smax, s2)
        lo, hi = 0.0, smax
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if psi(max(cx + mid * ca, 0.0), cy + mid * sa, R) > c:
                lo = mid
            else:
                hi = mid
        s = 0.5 * (lo + hi)
        pts[i] = (max(cx + s * ca, 0.0), cy + s * sa)
    return pts[:, 0], pts[:, 1]


FRACS = np.geomspace(0.0035, 0.96, 13)
LOOPS_UP = [level_loop(PSI_MAX * f, R) for f in FRACS]
print("meridian loops:", len(LOOPS_UP))


# =====================================================================
# 3. 实解析矢量场 + RK4（无任何 clip / 硬拉回）
# =====================================================================
def _sp(s):
    """光滑正部：1/2*(s+sqrt(s^2+SIG^2)) —— C∞，s<0 时按 SIG^2/(4|s|) 衰减。"""
    return 0.5 * (s + np.sqrt(s * s + SIG * SIG))


def field(x, y, z, t):
    rho2 = x * x + y * y + EPS_A2          # 轴正则（原为 sqrt(...)+1e-12）
    rho = np.sqrt(rho2)
    r2 = x * x + y * y + z * z

    # ---- 经向流：严格来自流函数 psi（psi=0 于轴 / 赤道面 / 球面 r=R）----
    vr = -A * rho * (1.0 - (rho2 + 3.0 * z * z) / (R * R))
    vz = 2.0 * A * z * (1.0 - (2.0 * rho2 + z * z) / (R * R))

    # ---- 中心抛射：sgn(z) -> tanh(z/TANH_D)（C∞）----
    vz += J * np.exp(-r2 / (R0J * R0J)) * np.tanh(z / TANH_D)

    # ---- 编织扰动：多项式/rho^2 形式（与 rho*sin(3ph+..) 逐点等价，轴上解析）----
    c1, s1 = np.cos(0.9 * t), np.sin(0.9 * t)
    c2, s2 = np.cos(0.6 * t), np.sin(0.6 * t)
    vr += EPS * (c1 * (3.0 * y - 4.0 * y ** 3 / rho2) + s1 * (4.0 * x ** 3 / rho2 - 3.0 * x))
    vz += EPS * z * (c2 * (x * x - y * y) / rho2 - s2 * 2.0 * x * y / rho2)

    om = OM0 / (rho + RC) ** 1.5
    vx = vr * (x / rho) - om * y
    vy = vr * (y / rho) + om * x

    # ---- C∞ 软壁（替代原版 r>1.02R 硬拉回）----
    rr = np.sqrt(x * x + y * y + z * z + EPS_A2)
    sw = _sp(rr - (R - RM))
    vx += -KW * sw * (x / rr)
    vy += -KW * sw * (y / rr)
    vz += -KW * sw * (z / rr)
    return vx, vy, vz


def rk4(x, y, z, t, dt):
    k1 = field(x, y, z, t)
    k2 = field(x + .5 * dt * k1[0], y + .5 * dt * k1[1], z + .5 * dt * k1[2], t + .5 * dt)
    k3 = field(x + .5 * dt * k2[0], y + .5 * dt * k2[1], z + .5 * dt * k2[2], t + .5 * dt)
    k4 = field(x + dt * k3[0], y + dt * k3[1], z + dt * k3[2], t + dt)
    return (x + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
            y + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]),
            z + dt / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]))


def integrate(N=22, steps=STEPS, dt=DT, seed=11):
    rng = np.random.default_rng(seed)
    rho0 = 0.06 + 0.88 * R * rng.random(N)
    phi0 = 2 * np.pi * rng.random(N)
    sgn = rng.choice([-1.0, 1.0], size=N)
    x, y = rho0 * np.cos(phi0), rho0 * np.sin(phi0)
    z = sgn * (0.01 + 0.05 * rng.random(N))

    X = np.empty((steps, N)); Y = np.empty((steps, N)); Z = np.empty((steps, N))
    t = 0.0
    max_over = 0.0
    for i in range(steps):
        X[i], Y[i], Z[i] = x, y, z
        x, y, z = rk4(x, y, z, t, dt)
        t += dt
        r = np.sqrt(x * x + y * y + z * z)
        max_over = max(max_over, float((r - R).max()))
    print("软壁诊断: 球面最大越界 %+.6f  (留白 RM=%.4f)" % (max_over, RM))
    print("补丁诊断: 硬拉回事件 0 次  (原版为 >0 次的 r>1.02R 按比例缩放)")
    return X, Y, Z


# =====================================================================
# 4. 配色与绘制参数  —— 本版唯一实质改动处
# =====================================================================
COL_UP   = "#ff2f5e"      # 上喷流  原 #ff4d6d -> 更饱和的红
COL_DN   = "#00d5ff"      # 下喷流  原 #4dd8ff -> 更饱和的青
COL_DISC = "#ffd447"      # 吸积盘  原 #ffe9b0 -> 更饱和的金
COL_HI   = "#fffbd6"      # 高亮闭合回路

TRAJ_LW      = 0.95       # 原 0.28
TRAJ_ALPHA   = 0.34       # 原 0.13
GLOW_LW      = 4.20       # 霓虹晕层
GLOW_ALPHA   = 0.070
TRAJ_STRIDE  = 2          # 原 4  (越小螺旋越连续)

SHELL_ALPHA  = 0.13       # 原 0.045
SHELL_LW     = 0.45       # 原 0.26
DISC_ALPHA   = 0.34       # 原 0.14
DISC_LW      = 0.62       # 原 0.28

N_AZ_SHELL   = 14         # 经向圈数(每圈绕 14 个方位角)

ELEV_ISO     = 35.264390  # arctan(1/sqrt(2)) : 真等角投影仰角  (SOUL 铁律175)
ZOOM         = 1.32       # 主体放大，去掉大片黑边

HI_LOOPS = (2, 8, 16)   # 高亮 3 条闭合回路(原 2 条) —— 实测 >4 条会糊成白笼


# =====================================================================
# 5. 绘制函数
# =====================================================================
def shell(ax, n_az, alpha=SHELL_ALPHA, lw=SHELL_LW, loops=None):
    for (rp, zp) in (LOOPS_UP if loops is None else loops):
        for k in range(n_az):
            p = 2 * np.pi * k / n_az
            ax.plot(rp * np.cos(p), rp * np.sin(p), zp, color=COL_UP, lw=lw, alpha=alpha)
            ax.plot(rp * np.cos(p), rp * np.sin(p), -zp, color=COL_DN, lw=lw, alpha=alpha)


def disc(ax, alpha=DISC_ALPHA, lw=DISC_LW):
    Rd = 0.995 * R
    for rr in np.linspace(0.14 * R, Rd, 9):
        th = np.linspace(0, 2 * np.pi, 240)
        ax.plot(rr * np.cos(th), rr * np.sin(th), np.zeros_like(th),
                color=COL_DISC, lw=lw * 0.85, alpha=alpha * 0.9)
    for k in range(24):
        r = np.linspace(0.13 * R, Rd, 320)
        th = 2 * np.pi * k / 24 + 2.4 * np.log(Rd / r)
        ax.plot(r * np.cos(th), r * np.sin(th), np.zeros_like(r),
                color=COL_DISC, lw=lw, alpha=alpha)


def core(ax):
    ax.plot([0, 0], [0, 0], [-1.05 * R, 1.05 * R], color="#ffe08a", lw=1.0,
            ls=(0, (4, 4)), alpha=0.55, zorder=4)
    for s, c, a in ((2100, "#ff9d2e", 0.07), (1200, "#ffbf4d", 0.13),
                    (620, "#ffcf6b", 0.28), (170, "#fffbe8", 1.0)):
        ax.scatter([0], [0], [0], s=s, c=c, edgecolors="none", alpha=a, zorder=5 + a)


def trajectories(ax, X, Y, Z, up, detailed=True):
    """双程绘制：先晕层再细亮线 -> 线条粗且亮，但不糊。"""
    st = TRAJ_STRIDE if detailed else TRAJ_STRIDE * 2
    for j in range(X.shape[1]):
        c = COL_UP if up[j] else COL_DN
        ax.plot(X[::st * 3, j], Y[::st * 3, j], Z[::st * 3, j],
                color=c, lw=GLOW_LW, alpha=GLOW_ALPHA,
                solid_capstyle="round", zorder=2)          # 晕层
        ax.plot(X[::st, j], Y[::st, j], Z[::st, j],
                color=c, lw=TRAJ_LW, alpha=TRAJ_ALPHA,
                solid_capstyle="round", zorder=3)          # 主线
    for j in HI_LOOPS:
        ax.plot(X[::2, j], Y[::2, j], Z[::2, j], color=COL_HI,
                lw=1.30, alpha=0.72, zorder=7)             # 高亮闭合回路


def frame(ax, azim=-58.0, elev=ELEV_ISO, iso=True):
    """等轴 + 等角投影（SOUL 铁律175）：三轴同跨度、同 box aspect、正交投影。"""
    L = 1.08 * R
    ax.set_xlim(-L, L); ax.set_ylim(-L, L); ax.set_zlim(-L, L)
    ax.set_box_aspect((1, 1, 1), zoom=ZOOM)
    if iso:
        ax.set_proj_type("ortho")          # 等角投影必须正交
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()


def render(ax, X, Y, Z, up, azim, elev=ELEV_ISO, iso=True, detailed=True):
    shell(ax, N_AZ_SHELL)
    trajectories(ax, X, Y, Z, up, detailed=detailed)
    disc(ax)
    core(ax)
    frame(ax, azim=azim, elev=elev, iso=iso)


# =====================================================================
# 6. 出版
# =====================================================================
def save_png(path, fig, dpi):
    fig.savefig(path, dpi=dpi, facecolor="black")
    plt.close(fig)
    print("saved", path)


def do_still(X, Y, Z, up):
    """静图：真等角投影 (elev=35.264, azim=45)"""
    fig = plt.figure(figsize=(9.2, 9.2), dpi=170)
    fig.patch.set_facecolor("black")
    ax = fig.add_subplot(111, projection="3d"); ax.set_facecolor("black")
    render(ax, X, Y, Z, up, azim=45.0)
    fig.text(0.5, 0.052,
             "3D recirculation attractor   ·   analytic (C∞)   ·   tuned2:  R x2=%.1f   J x3=%.1f   Omega_0 x2=%.1f\n"
             "bipolar jet  →  spherical halo  →  accretion disc"
             "        [isometric projection, elev 35.264°,  no clip / no hard reset]" % (R, J, OM0),
             color="#f2f6ff", ha="center", fontsize=12.5)
    plt.subplots_adjust(left=0.005, right=0.995, top=0.995, bottom=0.075)
    save_png(PNG_STILL, fig, 170)


def do_legacy_view(X, Y, Z, up):
    """旧视角(elev=20, azim=-58, 透视) 渲一帧，仅用于新旧对比图。"""
    fig = plt.figure(figsize=(9.5, 8.5), dpi=100)
    fig.patch.set_facecolor("black")
    ax = fig.add_subplot(111, projection="3d"); ax.set_facecolor("black")
    render(ax, X, Y, Z, up, azim=-58.0, elev=20.0, iso=False)
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    save_png(LEGACY_VIEW, fig, 100)


def do_frames(X, Y, Z, up, nf=80, test_only=False):
    """360° 转台：仰角锁在等角 35.264°，只转方位角。"""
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
    print("integrating (R=%.1f  J=%.1f  Omega0=%.1f) ..." % (R, J, OM0))
    X, Y, Z = integrate(N=22, steps=STEPS, dt=DT, seed=11)
    print("done:", X.shape)
    up = Z[0] > 0

    if mode in ("all", "still"):
        do_still(X, Y, Z, up)
    if mode in ("all", "frames", "test"):
        do_frames(X, Y, Z, up, test_only=(mode == "test"))
    if mode in ("all", "still"):
        do_legacy_view(X, Y, Z, up)


if __name__ == "__main__":
    main()
