# -*- coding: utf-8 -*-
"""
球形双涡漩吸引子  ::  增强渲染版 v2
===============================================================================
源脚本 : halo_jet_attractor_tuned.py   (元宝沙箱原版, TUNED: R x2 | J x3 | Omega0 x2)
本版 : 只改【渲染】，一个字都没改【物理】—— 参数、流函数、RK4、初始条件全部原样。

老师指出的四个问题 -> 四条对策
-------------------------------------------------------------------------------
 ① 线条太细        -> 双程绘制：先画 wide+low-alpha 的"晕层"再压一层细亮线
                      lw 0.28 -> 0.95 (主线) + 4.2 (晕层)  == 霓虹管效果
 ② 颜色太淡        -> 配色整体加饱和/加亮：
                      #ff4d6d -> #ff2f5e    #4dd8ff -> #00d5ff    #ffe9b0 -> #ffd447
 ③ 对比度低        -> 轨迹 alpha 0.13 -> 0.34 ；球壳 0.045 -> 0.13
                      盘面 0.14 -> 0.34 ；核心加四层径向辉光
 ④ 螺旋线看不清    -> 采样步长 [::4] -> [::2]（螺旋更连续）；高亮闭合回路 2 条 -> 3 条、
                      lw 0.85 -> 1.30；主体 zoom 1.32 充满画面，分辨率 950 -> 1200

【标定过程】曾试过 lw1.25 / alpha0.55 / 高亮 6 条 —— 过曝成"白毛线球"，结构全糊。
已用 6 档参数对照网格（A~F）实测，最终取亮度最优且结构不糊的一档（≈C 档）。

另外遵循 SOUL 铁律 175: 3D 图默认【等轴 + 等角投影】
    elev = arctan(1/sqrt(2)) = 35.264 deg, azim 旋转, set_proj_type('ortho'),
    set_box_aspect([1,1,1]) 且 x/y/z 三轴数据跨度完全相等。

用法:
    python halo_jet_attractor_tuned_v2.py all      # 静图 + 80 帧转台 (默认)
    python halo_jet_attractor_tuned_v2.py still    # 只出静图
    python halo_jet_attractor_tuned_v2.py frames   # 只出转台帧
    python halo_jet_attractor_tuned_v2.py test     # 只出 1 帧测速度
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
FRAMEDIR = os.path.join(OUTDIR, "_frames_v2")
os.makedirs(FRAMEDIR, exist_ok=True)

PNG_STILL = os.path.join(OUTDIR, "球形双涡漩_增强版_等角投影.png")
LEGACY_VIEW = os.path.join(FRAMEDIR, "legacy_view_elev20.png")   # 供新旧对比

# =====================================================================
# 1. 参数  —— 与 tuned 原版完全一致，未改
# =====================================================================
R    = 2.0
A    = 1.0
OM0  = 4.8
RC   = 0.22
J    = 6.6
R0J  = 0.17
EPS  = 0.055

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
# 3. 矢量场 + RK4  —— 与 tuned 原版完全一致
# =====================================================================
def field(x, y, z, t):
    rho = np.sqrt(x * x + y * y) + 1e-12
    r2 = x * x + y * y + z * z
    ph = np.arctan2(y, x)

    vr = -A * rho * (1.0 - (rho * rho + 3.0 * z * z) / (R * R))
    vz = 2.0 * A * z * (1.0 - (2.0 * rho * rho + z * z) / (R * R))

    vz += J * np.exp(-r2 / (R0J * R0J)) * np.where(z >= 0.0, 1.0, -1.0)

    vr += EPS * rho * np.sin(3.0 * ph + 0.9 * t)
    vz += EPS * z * np.cos(2.0 * ph + 0.6 * t)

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


def integrate(N=22, steps=15000, dt=0.0022, seed=11):
    rng = np.random.default_rng(seed)
    rho0 = 0.06 + 0.88 * R * rng.random(N)
    phi0 = 2 * np.pi * rng.random(N)
    sgn = rng.choice([-1.0, 1.0], size=N)
    x, y = rho0 * np.cos(phi0), rho0 * np.sin(phi0)
    z = sgn * (0.01 + 0.05 * rng.random(N))

    X = np.empty((steps, N)); Y = np.empty((steps, N)); Z = np.empty((steps, N))
    t = 0.0
    for i in range(steps):
        X[i], Y[i], Z[i] = x, y, z
        x, y, z = rk4(x, y, z, t, dt)
        t += dt
        r = np.sqrt(x * x + y * y + z * z)
        bad = r > R * 1.02
        if bad.any():
            f = R * 0.999 / r[bad]
            x[bad] *= f; y[bad] *= f; z[bad] *= f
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
             "3D recirculation attractor   ·   tuned:  R x2   J x3   Omega_0 x2\n"
             "bipolar jet  →  spherical halo  →  accretion disc"
             "        [isometric projection, elev 35.264°]",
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
    X, Y, Z = integrate(N=22, steps=15000, dt=0.0022, seed=11)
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
