# -*- coding: utf-8 -*-
"""
球形双涡漩吸引子  ::  第三版  ——  用【黄金极限蛋曲面】做吸引子的外界
===============================================================================
老师要求：把黄金极限蛋的蛋形曲面替换原来的球形曲面作为吸引子的外界；
         黑洞质点放在蛋形曲面坐标的原点 (0,0,0)。

物理与几何
-------------------------------------------------------------------------------
原版外边界是球 r = R，靠流函数 psi = rho^2 z (1 - (rho^2+z^2)/R^2) 的零集
= 轴 ∪ 赤道面 ∪ 球面 来"数学锁死"。本版把球面换成蛋面 rho = rho_e(z)：

    psi(rho,z) = rho^2 * z * ( 1 - rho^2 / rho_e(z)^2 )

    rho_e(z) = sqrt( 1/(b - z sin a)^2 - (z cos a)^2 )      <-- 黄金极限蛋母线
    a = atan(k),  k = 1/phi,  b = phi

psi = 0 的零集 = 轴(rho=0) ∪ 赤道面(z=0) ∪ 蛋面(rho=rho_e) —— 三条边界仍是同一
常数的水平集，轨迹依旧出不去，闭合环流仍是【数学恒等式】而不是数值补丁。

求导（记 F(z) = rho_e(z)^2）：

    v_z   =  (1/rho) d psi/d rho = 2 z ( 1 - 2 rho^2 / F )
    v_rho = -(1/rho) d psi/d z   = -rho ( 1 - rho^2/F + z rho^2 F' / F^2 )

    * rho < rho_e/sqrt2 : v_z 与 z 同号        -> 双极喷流（沿轴射出）
    * rho > rho_e/sqrt2 : v_z 与 z 反号        -> 塌回薄盘
    * z = 0             : v_rho = -rho(1-rho^2/F) < 0  -> 盘内吸积
    * rho = rho_e       : 径向速度恒为 0        -> 蛋形外鞘
    （球壳版是 F = R^2 - z^2 的特例，本式在 z=0 处与之逐项相同，是忠实推广。）

角向场、中心抛射、编织扰动沿用原版：
    dphi/dt = Omega0/(rho+rc)^1.5
    v_z    += J exp(-r^2/r0^2) sgn(z)
    v_rho  += eps rho sin(3 phi + 0.9 t) ;  v_z += eps z cos(2 phi + 0.6 t)

尺度约定：令蛋的最大半径 = R（沿用原版 R=2.0），其余参数（J/Omega0/RC/R0J/eps）
         与原版完全一致，便于与球形版逐项对照。原点 (0,0,0) = 蛋形坐标原点
         = 黑洞质点所在 = 蛋的"腰"(z=0) 圆心。

遵循 SOUL 铁律 175：3D 一律等轴 + 等角投影（elev=35.264°, 正交）。

用法:
    python halo_egg_attractor.py all      # 2D剖面 + 静图 + 80帧转台
    python halo_egg_attractor.py still
    python halo_egg_attractor.py frames
    python halo_egg_attractor.py test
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

# =====================================================================
# 0. 输出目录
# =====================================================================
OUTDIR = r"D:\AAA我的文件\螺旋混沌吸引子"
FRAMEDIR = os.path.join(OUTDIR, "_frames_egg")
os.makedirs(FRAMEDIR, exist_ok=True)

PNG_PROFILE = os.path.join(OUTDIR, "黄金极限蛋外鞘_vs_球壳_剖面等轴.png")
PNG_STILL   = os.path.join(OUTDIR, "黄金极限蛋外鞘_黑洞在原点_等角投影.png")

# =====================================================================
# 1. 黄金极限蛋（φ 精确解）  +  尺度归一
# =====================================================================
PHI = (1.0 + np.sqrt(5.0)) / 2.0
K   = 1.0 / PHI                      # k  = 1/φ = tan α
B   = PHI                            # b  = φ  = z0
A_ANG = np.arctan(K)                 # α
SA, CA = np.sin(A_ANG), np.cos(A_ANG)

R = 2.0                              # 沿用原版尺度：蛋的最大半径 = R


def rho_egg_u(z):
    """未缩放的蛋形母线 rho_e(z)（z 为蛋形自身坐标）。"""
    v = 1.0 / (B - z * SA) ** 2 - (z * CA) ** 2
    return np.sqrt(np.maximum(v, 0.0))


_zz = np.linspace(-1.0, 1.4, 400001)
_rr = rho_egg_u(_zz)
_ok = _rr > 0
Z_LO_U = _zz[_ok].min()              # 钝端
Z_HI_U = _zz[_ok].max()              # 尖端
R_MAX_U = _rr.max()
Z_AT_MAX_U = _zz[int(np.argmax(_rr))]

S = R / R_MAX_U                      # 缩放：max radius -> R
Z_LO, Z_HI = Z_LO_U * S, Z_HI_U * S
Z_C = 0.5 * (Z_LO + Z_HI)
DELTA2 = (0.05 * R) ** 2             # 光滑正则：F += δ²  (只在尖/钝端起一薄层作用)


def egg_F(zs):
    """F(z) = rho_e(z)^2 （缩放坐标系，含光滑正则，向量化）。"""
    z = np.clip(zs, Z_LO, Z_HI) / S
    v = 1.0 / (B - z * SA) ** 2 - (z * CA) ** 2
    return S * S * np.maximum(v, 0.0) + DELTA2


def egg_Fp(zs):
    """dF/dz（缩放坐标系）。  d/dz[1/(b-z sinA)^2 - (z cosA)^2] = 2sinA/(b-z sinA)^3 - 2z cos^2A"""
    z = np.clip(zs, Z_LO, Z_HI) / S
    return S * (2.0 * SA / (B - z * SA) ** 3 - 2.0 * z * CA * CA)


print("φ=%.15f  k=1/φ=%.15f  b=φ=%.15f  α=%.9f°" % (PHI, K, B, np.degrees(A_ANG)))
print("蛋(未缩放): r_max=%.12f @z=%.12f  z∈[%.12f, %.12f]" % (R_MAX_U, Z_AT_MAX_U, Z_LO_U, Z_HI_U))
print("缩放 S=%.9f  ->  r_max=%.6f  z∈[%.6f, %.6f]  赤道半径 rho_e(0)=%.6f" % (S, R_MAX_U * S, Z_LO, Z_HI, np.sqrt(egg_F(0.0))))


# =====================================================================
# 2. 矢量场（新流函数 + 原版角向/抛射/扰动）  +  RK4
# =====================================================================
J, OM0, RC, R0J, EPS = 6.6, 4.8, 0.22, 0.17, 0.055


def field(x, y, z, t):
    rho = np.sqrt(x * x + y * y) + 1e-12
    r2 = x * x + y * y + z * z
    ph = np.arctan2(y, x)

    F = egg_F(z)
    Fp = egg_Fp(z)

    vz = 2.0 * z * (1.0 - 2.0 * rho * rho / F)
    vr = -rho * (1.0 - rho * rho / F + z * rho * rho * Fp / (F * F))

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
    """原版是"超出球面就按半径比例拉回"，本版改成"超出蛋面就投影回蛋面"，同性质的第 3 类补丁。"""
    rng = np.random.default_rng(seed)
    rho_eq = float(np.sqrt(egg_F(0.0)))
    rho0 = 0.06 + 0.80 * rho_eq * rng.random(N)
    phi0 = 2 * np.pi * rng.random(N)
    sgn = rng.choice([-1.0, 1.0], size=N)
    x, y = rho0 * np.cos(phi0), rho0 * np.sin(phi0)
    z = sgn * (0.01 + 0.05 * rng.random(N))

    X = np.empty((steps, N)); Y = np.empty((steps, N)); Z = np.empty((steps, N))
    t = 0.0
    n_clip = 0
    for i in range(steps):
        X[i], Y[i], Z[i] = x, y, z
        x, y, z = rk4(x, y, z, t, dt)
        t += dt
        # 投影回蛋面（蛋壳 = 流线，正常时几乎不触发）
        z = np.clip(z, Z_LO + 1e-4, Z_HI - 1e-4)
        rb = np.sqrt(egg_F(z))
        re = np.sqrt(x * x + y * y)
        over = re > rb
        if over.any():
            n_clip += int(over.sum())
            f = 0.9995 * rb[over] / re[over]
            x[over] *= f; y[over] *= f
    print("clip events: %d (%.4f%% of samples)" % (n_clip, 100.0 * n_clip / (steps * 22)))
    return X, Y, Z


# =====================================================================
# 3. 配色 / 绘制参数（沿用 v2 增强档：亮而不糊）
# =====================================================================
COL_UP   = "#ff2f5e"
COL_DN   = "#00d5ff"
COL_DISC = "#ffd447"
COL_HI   = "#fffbd6"

TRAJ_LW, TRAJ_ALPHA = 0.95, 0.34
GLOW_LW, GLOW_ALPHA = 4.20, 0.070
TRAJ_STRIDE = 2
HI_LOOPS = (2, 8, 16)

SHELL_ALPHA, SHELL_LW = 0.42, 0.80
DISC_ALPHA, DISC_LW = 0.34, 0.62
N_AZ_SHELL = 12

ELEV_ISO = 35.264390                 # arctan(1/√2) 真等角
ZOOM = 1.75                          # 蛋形是"瘦高"体，立方体画布里占比小 -> 需更大 zoom

EGG_CMAP = LinearSegmentedColormap.from_list(
    "eggzc", ["#00d5ff", "#4a7dff", "#b06bff", "#ff2f5e", "#ffb02e"])


# =====================================================================
# 4. 绘制
# =====================================================================
def egg_shell(ax, n_az=N_AZ_SHELL, alpha=SHELL_ALPHA, lw=SHELL_LW):
    """蛋形外鞘：把母线绕轴复制 n_az 份，按高度渐变上色（下端青 → 上端红/金）。"""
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
    """横向纬度圈：给蛋壳一点体积感。"""
    th = np.linspace(0, 2 * np.pi, 200)
    for zt in np.linspace(Z_LO + 0.03 * (Z_HI - Z_LO), Z_HI - 0.03 * (Z_HI - Z_LO), n_ring):
        r = float(np.sqrt(egg_F(zt)))
        c = EGG_CMAP((zt - Z_LO) / (Z_HI - Z_LO))
        ax.plot(r * np.cos(th), r * np.sin(th), np.full_like(th, zt),
                color=c, lw=lw, alpha=alpha)


def disc(ax, alpha=DISC_ALPHA, lw=DISC_LW):
    Rd = 0.995 * float(np.sqrt(egg_F(0.0)))
    for rr in np.linspace(0.14 * Rd, Rd, 9):
        th = np.linspace(0, 2 * np.pi, 240)
        ax.plot(rr * np.cos(th), rr * np.sin(th), np.zeros_like(th),
                color=COL_DISC, lw=lw * 0.85, alpha=alpha * 0.9)
    for k in range(24):
        r = np.linspace(0.13 * Rd, Rd, 320)
        th = 2 * np.pi * k / 24 + 2.4 * np.log(Rd / r)
        ax.plot(r * np.cos(th), r * np.sin(th), np.zeros_like(r),
                color=COL_DISC, lw=lw, alpha=alpha)


def core(ax, r=R):
    """黑洞质点：正落在蛋形坐标原点 (0,0,0)。"""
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
        ax.plot(X[::2, j], Y[::2, j], Z[::2, j], color=COL_HI, lw=1.30, alpha=0.72, zorder=7)


def frame(ax, azim=-58.0, elev=ELEV_ISO):
    """等轴 + 等角投影（铁律 175）：x/y/z 三轴跨度相等 + box_aspect 1:1:1 + 正交。"""
    hz = max(Z_HI - Z_C, Z_C - Z_LO)
    hr = float(np.sqrt(np.max(egg_F(np.linspace(Z_LO, Z_HI, 2000)))))
    L = max(hz, hr) * 1.06
    ax.set_xlim(-L, L); ax.set_ylim(-L, L)
    ax.set_zlim(Z_C - L, Z_C + L)                 # 跨度同为 2L -> 真等轴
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
    """2D 剖面（等轴）：蛋形外鞘 vs 原球壳，标出原点/黑洞质点。"""
    fig = plt.figure(figsize=(13.5, 8.2), dpi=150)
    fig.patch.set_facecolor("black")
    ax = fig.add_subplot(111)
    ax.set_facecolor("black")

    zz = np.linspace(Z_LO, Z_HI, 3000)
    rr = np.sqrt(egg_F(zz))
    ax.plot(rr, zz, color="#ff2f5e", lw=2.6, label="黄金极限蛋外鞘  ρe(z)  (k=1/φ, b=φ)")
    ax.plot(-rr, zz, color="#ff2f5e", lw=2.6)
    ax.fill_betweenx(zz, -rr, rr, color="#ff2f5e", alpha=0.07)

    th = np.linspace(-np.pi / 2, np.pi / 2, 800)
    ax.plot(R * np.cos(th), R * np.sin(th), color="#8a94a6", lw=2.0, ls="--",
            label="原球壳  r = R = 2.0")
    ax.plot(-R * np.cos(th), R * np.sin(th), color="#8a94a6", lw=2.0, ls="--")

    ax.axhline(0, color="#7a8494", lw=0.9, ls=":")
    ax.axvline(0, color="#7a8494", lw=0.9, ls=":")
    ax.scatter([0], [0], s=190, c="#fffbe8", zorder=6, label="黑洞质点  (0, 0, 0)")
    ax.scatter([0], [0], s=900, c="#ffcf6b", alpha=0.25, zorder=5, edgecolors="none")

    for zt, txt, dy in ((Z_HI, "尖端  z=+%.4f" % Z_HI, 0.16),
                        (Z_LO, "钝端  z=%.4f" % Z_LO, -0.30)):
        ax.annotate(txt, xy=(0, zt), xytext=(0.85, zt + dy), fontsize=10, color="#ffd447",
                    arrowprops=dict(arrowstyle="->", color="#ffd447", lw=1.0))
    ax.annotate("赤道半径 ρe(0)=%.4f" % float(np.sqrt(egg_F(0.0))),
                xy=(float(np.sqrt(egg_F(0.0))), 0), xytext=(2.05, -1.15), fontsize=10,
                color="#00d5ff", arrowprops=dict(arrowstyle="->", color="#00d5ff", lw=1.0))

    ax.set_aspect("equal", adjustable="box")      # 铁律 175：2D 必须等轴
    ax.set_xlim(-4.6, 4.6); ax.set_ylim(-3.0, 4.6)
    ax.legend(fontsize=10.5, loc="upper left", framealpha=0.25)
    ax.grid(alpha=0.18)
    ax.set_xlabel("ρ  (径向)", fontsize=11)
    ax.set_ylabel("z  (轴向)", fontsize=11)
    ax.set_title("蛋形外鞘 vs 球壳  ·  剖面（等轴）    黑洞质点 = 蛋形坐标原点 (0,0,0)",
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
             "黄金极限蛋外鞘吸引子   ·   黑洞质点置于蛋形坐标原点 (0,0,0)\n"
             "shell:  x² + y² = 1/(b − z·sin(atan k))² − (z·cos(atan k))²      "
             "k = 1/φ = 0.618034   b = φ = 1.618034   α = 31.7175°\n"
             "isometric projection (elev 35.264°)   ·   bipolar jet → egg shell → accretion disc",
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
    print("integrating egg-boundary attractor ...")
    X, Y, Z = integrate(N=22, steps=15000, dt=0.0022, seed=11)
    print("done:", X.shape, " z∈[%.3f, %.3f]" % (Z.min(), Z.max()))
    up = Z[0] > 0

    if mode in ("all", "profile"):
        do_profile()
    if mode in ("all", "still"):
        do_still(X, Y, Z, up)
    if mode in ("all", "frames", "test"):
        do_frames(X, Y, Z, up, test_only=(mode == "test"))


if __name__ == "__main__":
    main()
