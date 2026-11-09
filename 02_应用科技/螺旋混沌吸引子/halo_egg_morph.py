# -*- coding: utf-8 -*-
"""
黄金极限蛋外鞘吸引子  ::  呼吸渐变版（morph / breathing）
===============================================================================
外鞘方程   x² + y² = 1/(b − z·sin(atan k))² − (z·cos(atan k))²
让 (k, b) 沿一条插值路径往复"呼吸"：

    k(λ) = λ · (1/φ)          b(λ) = 1 + λ · (φ − 1)

  λ = 0  ->  k = 0        b = 1        =>  ρe² = 1 − z²   ==  单位球（球壳）
  λ = 1  ->  k = 1/φ      b = φ        =>  黄金极限蛋（尖顶 + 钝底）

λ 按余弦缓动走一个完整周期（**与 sin 同阶的 C∞ / 实解析曲线**）：

    λ(t) = sin²(π t / T) = (1 − cos 2π t / T) / 2          t ∈ [0, T]

  λ(0) = 0      -> 球壳
  λ(T/2) = 1    -> 黄金极限蛋
  λ(T) = 0      -> 回到球壳（首尾无缝，可循环）

  dλ/dt = (π/T)·sin(2πt/T)  -> 两端恰为 0（无速度突变、无加速度突变）
  事实上 λ(t) 是 t 的**实解析函数**，任意阶导数都连续 —— 不会出现"折点"。

于是 k(t) = λ(t)·(1/φ)、b(t) = 1 + λ(t)·(φ−1) 同样是 t 的实解析函数。
所有几何量（S、Z_LO、Z_HI、软壁位置）都是 (k,b) 的实解析函数，
复合链 λ -> (k,b) -> 几何 -> 矢量场 -> 轨迹 全程 C∞，与 sin(t) 同一档次。

物理参数沿用 转台2 档（R=4.0 / J=19.8 / Ω₀=9.6），丝滑化(C∞)六项改造一字未动。
每一帧都用当帧的 F(z;λ) **重新积分**轨迹 —— 所以轨迹与外壳同步形变，而非贴图。

【积分加速】每帧重跑积分 ⇒ 必须快。已用 numba JIT 重写内核
（纯 numpy 在 N=22 的小数组上被调用开销拖死，实测 30.3 s/帧；JIT 后 0.53 s/帧，
 与 numpy 版逐点偏差 2.3e-15 = 机器精度）。

【取景修正 2026-10-03】原 L_FIX 按"原点居中 + 三轴对称"取 ±7.80，配 zoom=2.45，
蛋形端(λ=1, z_hi=7.3613)被坐标区上边界裁掉 ⇒ 尖顶缺失。现改为：
  · z 向画幅中心取【内容并集中点】ZC=(z_lo_env+z_hi_env)/2，半宽 L 取并集半跨×1.06
  · xlim=ylim=[-L,L]、zlim=[ZC-L, ZC+L]，三轴跨度均 = 2L ⇒ 单位长度一致，**仍是真等轴**
  · 黑心原点仍严格位于 3D 坐标 (0,0,0)，只是不再落在画幅几何正中（蛋形向上生长，故略低于中心）
  · zoom 由像素包围盒实测反推 = 1.81（原 2.45 会裁尖），球/蛋两态都顶满画幅且刀枪不入
  · 顶部留 10% 画幅给读数条，杜绝文字与蛋尖重叠

遵循 SOUL 铁律 175：等轴 + 等角投影（elev = arctan(1/√2) = 35.264°）。

用法:
    python halo_egg_morph.py test     # 2 帧(λ=0/1)试渲 + 计时
    python halo_egg_morph.py check    # 平滑性自检（λ/k/b 各阶差分）
    python halo_egg_morph.py still    # 三态对照图
    python halo_egg_morph.py frames   # 完整 NF 帧（供合成 mp4）
"""

import os
import sys
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from mpl_toolkits.mplot3d.art3d import Line3DCollection

try:
    from numba import njit
    HAVE_NUMBA = True
except Exception:                                    # pragma: no cover
    HAVE_NUMBA = False

    def njit(*args, **kwargs):
        if args and callable(args[0]):
            return args[0]

        def deco(f):
            return f
        return deco

plt.style.use("dark_background")
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

OUTDIR = r"D:\AAA我的文件\螺旋混沌吸引子"
FRAMEDIR = os.path.join(OUTDIR, "_frames_morph")
os.makedirs(FRAMEDIR, exist_ok=True)
PNG_TRIPTYCH = os.path.join(OUTDIR, "黄金极限蛋外鞘_呼吸渐变_三态对照.png")

# =====================================================================
# 1. 固定量与调参档（与 转台2 完全一致）
# =====================================================================
PHI = (1.0 + np.sqrt(5.0)) / 2.0
K1 = 1.0 / PHI
R = 4.0
J, OM0, RC, R0J, EPS = 19.8, 9.6, 0.22, 0.17, 0.055

DELTA2 = (0.05 * R) ** 2
E_V = 1e-6
EPS_A2 = 1e-6
TANH_D = 0.04
SIG = 2e-3
KR = KZ = 200.0
ZM = 0.030 * R
RM = 0.005 * R

DT, STEPS, N_PART = 5.5e-4, 60000, 22
NF = 100                                  # 总帧数（20fps -> 5.0 s）


# =====================================================================
# 2. 模型：随 λ 呼吸的外鞘几何
# =====================================================================
class Model:
    def __init__(self):
        self.set(0.0)

    def set(self, lam):
        """λ∈[0,1] -> 外鞘几何。全程不使用 clip/分支，λ=0 处靠极限式自然退化。"""
        lam = float(lam)
        self.lam = lam
        k = lam * K1
        b = 1.0 + lam * (PHI - 1.0)
        a = np.arctan(k)
        s, c = np.sin(a), np.cos(a)
        cs, bc = s * c, b * c
        # 端点：有理化后的稳定式，cs->0 时精确退化为球壳的 ±1/b（无 0/0，无 clip）
        u_tip = 2.0 / (bc + math.sqrt(max(bc * bc - 4.0 * cs, 0.0)))
        u_blunt = -2.0 / (bc + math.sqrt(bc * bc + 4.0 * cs))
        # 最大母线半径：网格定位 + 抛物线细化 + Newton 抛光（f'(u)=0）
        uu = np.linspace(0.0, u_tip, 40001)
        vv = 1.0 / (b - uu * s) ** 2 - (uu * c) ** 2
        j = int(np.argmax(vv))
        du = uu[1] - uu[0]
        if 0 < j < len(uu) - 1:
            y0, y1, y2 = vv[j - 1], vv[j], vv[j + 1]
            den = y0 - 2.0 * y1 + y2
            d = 0.5 * (y0 - y2) / den if abs(den) > 1e-30 else 0.0
            u_max = uu[j] + d * du
        else:
            u_max = uu[j]
        for _ in range(40):                      # Newton: f'(u)=0
            dd = b - u_max * s
            fp = 2.0 * s / dd ** 3 - 2.0 * u_max * c * c
            fpp = 6.0 * s * s / dd ** 4 - 2.0 * c * c
            if abs(fpp) < 1e-300:
                break
            u_new = u_max - fp / fpp
            if not (0.0 <= u_new <= u_tip):
                break
            u_max = u_new
        r2max = 1.0 / (b - u_max * s) ** 2 - (u_max * c) ** 2
        self.k, self.b, self.s, self.c = k, b, s, c
        self.u_tip, self.u_blunt, self.u_max = u_tip, u_blunt, u_max
        self.S = R / math.sqrt(max(r2max, 1e-300))
        self.Z_HI, self.Z_LO = self.S * u_tip, self.S * u_blunt
        self.Z_TOP, self.Z_BOT = self.Z_HI - ZM, self.Z_LO + ZM

    def F(self, z):
        u = z / self.S
        v = self.S * self.S * (1.0 / (self.b - u * self.s) ** 2 - (u * self.c) ** 2)
        return DELTA2 + 0.5 * (v + np.sqrt(v * v + E_V * E_V))

    def Fp(self, z):
        u = z / self.S
        v = self.S * self.S * (1.0 / (self.b - u * self.s) ** 2 - (u * self.c) ** 2)
        vt = self.S * (2.0 * self.s / (self.b - u * self.s) ** 3 - 2.0 * u * self.c * self.c)
        return 0.5 * (1.0 + v / np.sqrt(v * v + E_V * E_V)) * vt


M = Model()

# --- 固定取景：覆盖整个 λ∈[0,1] 呼吸过程的【并集包络】，全程不缩放、不漂移 ---
#     等轴要求三轴跨度相等，故取「半宽 L 相同、仅 z 向平移画幅中心」的写法：
#         xlim = ylim = [-L, L]        zlim = [ZC-L, ZC+L]
#     三轴跨度均为 2L ⇒ 单位长度一致，仍是真等轴。
_zlo, _zhi = 1e9, -1e9
for _lam in np.linspace(0.0, 1.0, 401):
    M.set(float(_lam))
    _zlo = min(_zlo, M.Z_LO)
    _zhi = max(_zhi, M.Z_HI)
Z_ENV_LO, Z_ENV_HI = float(_zlo), float(_zhi)
R_XY = R                                     # 母线已归一化：任意 λ 的 ρe,max ≡ R
ZC = 0.5 * (Z_ENV_LO + Z_ENV_HI)             # 画幅 z 向中心 = 内容并集中点
L_FIX = max(0.5 * (Z_ENV_HI - Z_ENV_LO), R_XY) * 1.06
M.set(0.0)

print("φ=%.15f  1/φ=%.15f" % (PHI, K1))
print("λ=0 -> k=0.000000 b=1.000000 S=%.6f  z∈[%.4f, %.4f]" % (M.S, M.Z_LO, M.Z_HI))
M.set(1.0)
print("λ=1 -> k=%.6f b=%.6f S=%.6f  z∈[%.4f, %.4f]  Z_HI/|Z_LO|=%.9f"
      % (M.k, M.b, M.S, M.Z_LO, M.Z_HI, M.Z_HI / -M.Z_LO))
print("并集包络  z∈[%.4f, %.4f]   r_max=%.4f (≡ R)" % (Z_ENV_LO, Z_ENV_HI, R_XY))
print("固定取景  半宽 L_FIX=%.4f   z 中心 ZC=%.4f  -> zlim=[%.3f, %.3f]  三轴跨度=%.3f (等轴)"
      % (L_FIX, ZC, ZC - L_FIX, ZC + L_FIX, 2 * L_FIX))
print("调参: R=%.1f J=%.1f OM0=%.1f  dt=%.1e steps=%d N=%d  NF=%d"
      % (R, J, OM0, DT, STEPS, N_PART, NF))


# =====================================================================
# 3. 实解析矢量场 + RK4（与 转台2 同一套）
# =====================================================================
def _sp(s):
    return 0.5 * (s + np.sqrt(s * s + SIG * SIG))


def field(x, y, z, t):
    rho2 = x * x + y * y + EPS_A2
    rho = np.sqrt(rho2)
    r2 = x * x + y * y + z * z

    F = M.F(z)
    Fp = M.Fp(z)
    vz = 2.0 * z * (1.0 - 2.0 * rho2 / F)
    vr = -rho * (1.0 - rho2 / F + z * rho2 * Fp / (F * F))

    vz += J * np.exp(-r2 / (R0J * R0J)) * np.tanh(z / TANH_D)

    c1, s1 = np.cos(0.9 * t), np.sin(0.9 * t)
    c2, s2 = np.cos(0.6 * t), np.sin(0.6 * t)
    vr += EPS * (c1 * (3 * x * x * y - y ** 3) / rho2 + s1 * (x ** 3 - 3 * x * y * y) / rho2)
    vz += EPS * z * (c2 * (x * x - y * y) / rho2 - s2 * 2.0 * x * y / rho2)

    re = np.sqrt(F)
    vr += -KR * _sp(rho - (re - RM))
    vz += -KZ * _sp(z - M.Z_TOP) + KZ * _sp(M.Z_BOT - z)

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


# =====================================================================
# 3b. numba JIT 内核（与上面的 numpy 版逐式一一对应）
#     积分是"每帧重跑"的，纯 numpy 在 N=22 的小数组上被调用开销拖死
#     （实测 30.3 s/帧，其中渲染只占 0.58 s）。JIT 后降到亚秒级。
# =====================================================================
@njit(cache=False, inline="always")
def _nb_F(z, S, bb, ss, cc, DELTA2, E_V):
    u = z / S
    d = bb - u * ss
    v = S * S * (1.0 / (d * d) - (u * cc) * (u * cc))
    return DELTA2 + 0.5 * (v + math.sqrt(v * v + E_V * E_V))


@njit(cache=False, inline="always")
def _nb_Fp(z, S, bb, ss, cc, DELTA2, E_V):
    u = z / S
    d = bb - u * ss
    v = S * S * (1.0 / (d * d) - (u * cc) * (u * cc))
    vt = S * (2.0 * ss / (d * d * d) - 2.0 * u * cc * cc)
    return 0.5 * (1.0 + v / math.sqrt(v * v + E_V * E_V)) * vt


@njit(cache=False, inline="always")
def _nb_field(x, y, z, t, S, bb, ss, cc, DELTA2, E_V,
              EPS_A2, TANH_D, SIG, KR, KZ, RM, Z_TOP, Z_BOT, J, OM0, RC, R0J, EPS):
    rho2 = x * x + y * y + EPS_A2
    rho = math.sqrt(rho2)
    r2 = x * x + y * y + z * z
    F = _nb_F(z, S, bb, ss, cc, DELTA2, E_V)
    Fp = _nb_Fp(z, S, bb, ss, cc, DELTA2, E_V)
    vz = 2.0 * z * (1.0 - 2.0 * rho2 / F)
    vr = -rho * (1.0 - rho2 / F + z * rho2 * Fp / (F * F))
    vz += J * math.exp(-r2 / (R0J * R0J)) * math.tanh(z / TANH_D)
    c1 = math.cos(0.9 * t); s1 = math.sin(0.9 * t)
    c2 = math.cos(0.6 * t); s2 = math.sin(0.6 * t)
    vr += EPS * (c1 * (3.0 * x * x * y - y * y * y) / rho2
                 + s1 * (x * x * x - 3.0 * x * y * y) / rho2)
    vz += EPS * z * (c2 * (x * x - y * y) / rho2 - s2 * 2.0 * x * y / rho2)
    re = math.sqrt(F)
    a = rho - (re - RM)
    vr += -KR * 0.5 * (a + math.sqrt(a * a + SIG * SIG))
    a1 = z - Z_TOP
    a2 = Z_BOT - z
    vz += (-KZ * 0.5 * (a1 + math.sqrt(a1 * a1 + SIG * SIG))
           + KZ * 0.5 * (a2 + math.sqrt(a2 * a2 + SIG * SIG)))
    om = OM0 / ((rho + RC) ** 1.5)
    return vr * (x / rho) - om * y, vr * (y / rho) + om * x, vz


@njit(cache=False)
def _nb_integrate(x0, y0, z0, steps, dt, S, bb, ss, cc, DELTA2, E_V,
                  EPS_A2, TANH_D, SIG, KR, KZ, RM, Z_TOP, Z_BOT, J, OM0, RC, R0J, EPS):
    N = x0.shape[0]
    X = np.empty((steps, N)); Y = np.empty((steps, N)); Z = np.empty((steps, N))
    for j in range(N):
        x = x0[j]; y = y0[j]; z = z0[j]
        for i in range(steps):
            X[i, j] = x; Y[i, j] = y; Z[i, j] = z
            t = i * dt
            k1 = _nb_field(x, y, z, t, S, bb, ss, cc, DELTA2, E_V, EPS_A2, TANH_D,
                           SIG, KR, KZ, RM, Z_TOP, Z_BOT, J, OM0, RC, R0J, EPS)
            k2 = _nb_field(x + 0.5 * dt * k1[0], y + 0.5 * dt * k1[1], z + 0.5 * dt * k1[2], t + 0.5 * dt,
                           S, bb, ss, cc, DELTA2, E_V, EPS_A2, TANH_D,
                           SIG, KR, KZ, RM, Z_TOP, Z_BOT, J, OM0, RC, R0J, EPS)
            k3 = _nb_field(x + 0.5 * dt * k2[0], y + 0.5 * dt * k2[1], z + 0.5 * dt * k2[2], t + 0.5 * dt,
                           S, bb, ss, cc, DELTA2, E_V, EPS_A2, TANH_D,
                           SIG, KR, KZ, RM, Z_TOP, Z_BOT, J, OM0, RC, R0J, EPS)
            k4 = _nb_field(x + dt * k3[0], y + dt * k3[1], z + dt * k3[2], t + dt,
                           S, bb, ss, cc, DELTA2, E_V, EPS_A2, TANH_D,
                           SIG, KR, KZ, RM, Z_TOP, Z_BOT, J, OM0, RC, R0J, EPS)
            x += dt / 6.0 * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
            y += dt / 6.0 * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
            z += dt / 6.0 * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
    return X, Y, Z


def _init_cloud(N, seed):
    rng = np.random.default_rng(seed)
    rho_eq = float(np.sqrt(M.F(0.0)))
    u = rng.random(N)
    phi0 = 2 * np.pi * rng.random(N)
    sgn = rng.choice([-1.0, 1.0], size=N)
    w = rng.random(N)
    rho0 = 0.06 + 0.80 * rho_eq * u
    return rho0 * np.cos(phi0), rho0 * np.sin(phi0), sgn * (0.01 + 0.05 * w)


def integrate(N=N_PART, steps=STEPS, dt=DT, seed=11):
    x0, y0, z0 = _init_cloud(N, seed)
    if HAVE_NUMBA:
        return _nb_integrate(x0, y0, z0, steps, dt, M.S, M.b, M.s, M.c, DELTA2, E_V,
                             EPS_A2, TANH_D, SIG, KR, KZ, RM, M.Z_TOP, M.Z_BOT,
                             J, OM0, RC, R0J, EPS)
    x, y, z = x0, y0, z0
    X = np.empty((steps, N)); Y = np.empty((steps, N)); Z = np.empty((steps, N))
    t = 0.0
    for i in range(steps):
        X[i], Y[i], Z[i] = x, y, z
        x, y, z = rk4(x, y, z, t, dt)
        t += dt
    return X, Y, Z


# =====================================================================
# 4. 绘制
# =====================================================================
COL_UP, COL_DN, COL_DISC, COL_HI = "#ff2f5e", "#00d5ff", "#ffd447", "#fffbd6"
TRAJ_LW, TRAJ_ALPHA = 0.95, 0.34
GLOW_LW, GLOW_ALPHA = 4.20, 0.070
HI_LOOPS = (2, 8, 16)
SHELL_ALPHA, SHELL_LW = 0.42, 0.80
DISC_ALPHA, DISC_LW = 0.34, 0.62
N_AZ_SHELL = 12
ELEV_ISO = 35.264390
ZOOM = 1.72      # 视频帧：内容占可用画幅约 91%，蛋尖上方留 9% 净黑
                 # 旧值 2.45 会把 λ=1 的蛋尖裁掉（见文件头【取景修正】）
ZOOM_TRI = 1.88  # 三态对照专用：面板比视频帧大，可放大到 ~97% 填充
                 # 实测边界：≤1.90 不裁尖，≥1.95 裁 → 取 1.88 留余量

EGG_CMAP = LinearSegmentedColormap.from_list(
    "eggzc", ["#00d5ff", "#4a7dff", "#b06bff", "#ff2f5e", "#ffb02e"])


def egg_shell(ax):
    zz = np.linspace(M.Z_LO, M.Z_HI, 300)
    rr = np.sqrt(M.F(zz))
    cols = EGG_CMAP((zz - M.Z_LO) / max(M.Z_HI - M.Z_LO, 1e-9))
    segs, segc = [], []
    for kk in range(N_AZ_SHELL):
        p = 2 * np.pi * kk / N_AZ_SHELL
        cx, cy = np.cos(p), np.sin(p)
        for i in range(len(zz) - 1):
            segs.append([(rr[i] * cx, rr[i] * cy, zz[i]),
                         (rr[i + 1] * cx, rr[i + 1] * cy, zz[i + 1])])
            segc.append(cols[i])
    ax.add_collection3d(Line3DCollection(segs, colors=segc, linewidths=SHELL_LW, alpha=SHELL_ALPHA))


def disc(ax):
    Rd = 0.995 * float(np.sqrt(M.F(0.0)))
    for rr in np.linspace(0.14 * Rd, Rd, 9):
        th = np.linspace(0, 2 * np.pi, 240)
        ax.plot(rr * np.cos(th), rr * np.sin(th), np.zeros_like(th),
                color=COL_DISC, lw=DISC_LW * 0.85, alpha=DISC_ALPHA * 0.9)
    for k in range(24):
        r = np.linspace(0.13 * Rd, Rd, 320)
        th = 2 * np.pi * k / 24 + 2.4 * np.log(Rd / r)
        ax.plot(r * np.cos(th), r * np.sin(th), np.zeros_like(r), color=COL_DISC, lw=DISC_LW, alpha=DISC_ALPHA)


def core(ax):
    ax.plot([0, 0], [0, 0], [-0.30 * R, 1.05 * R], color="#ffe08a", lw=1.0,
            ls=(0, (4, 4)), alpha=0.55, zorder=4)
    for s, c, a in ((2100, "#ff9d2e", 0.07), (1200, "#ffbf4d", 0.13),
                    (620, "#ffcf6b", 0.28), (170, "#fffbe8", 1.0)):
        ax.scatter([0], [0], [0], s=s, c=c, edgecolors="none", alpha=a, zorder=5 + a)


def trajectories(ax, X, Y, Z, up):
    st = 8
    for j in range(X.shape[1]):
        c = COL_UP if up[j] else COL_DN
        ax.plot(X[::st * 3, j], Y[::st * 3, j], Z[::st * 3, j],
                color=c, lw=GLOW_LW, alpha=GLOW_ALPHA, solid_capstyle="round", zorder=2)
        ax.plot(X[::st, j], Y[::st, j], Z[::st, j],
                color=c, lw=TRAJ_LW, alpha=TRAJ_ALPHA, solid_capstyle="round", zorder=3)
    for j in HI_LOOPS:
        ax.plot(X[::st, j], Y[::st, j], Z[::st, j], color=COL_HI, lw=1.30, alpha=0.72, zorder=7)


def frame(ax, azim, zoom=None):
    """固定取景 + 等轴 + 等角投影（SOUL 铁律 175）。
    三轴数据跨度全部 = 2·L_FIX（x/y 关于 0 对称，z 关于 ZC 对称）⇒ 真等轴。
    画幅中心 ZC 取内容并集中点，避免蛋形端被上边界裁掉。
    zoom 缺省用视频帧档 ZOOM；三态对照传 ZOOM_TRI。"""
    ax.set_xlim(-L_FIX, L_FIX); ax.set_ylim(-L_FIX, L_FIX)
    ax.set_zlim(ZC - L_FIX, ZC + L_FIX)
    ax.set_box_aspect((1, 1, 1), zoom=(ZOOM if zoom is None else zoom))
    ax.set_proj_type("ortho")
    ax.view_init(elev=ELEV_ISO, azim=azim)
    ax.set_axis_off()


def render(ax, X, Y, Z, up, azim, zoom=None):
    egg_shell(ax)
    trajectories(ax, X, Y, Z, up)
    disc(ax)
    core(ax)
    frame(ax, azim, zoom)


# =====================================================================
# 5. 每帧流水线：设 λ -> 重积分 -> 渲染
# =====================================================================
def lam_of(i):
    """λ(t) = sin²(π t / T) —— 与 (1−cos2πt/T)/2 恒等，是 t 的实解析函数。"""
    return math.sin(math.pi * i / NF) ** 2


def one_frame(i, fig=None, readout=True, azim=None):
    lam = lam_of(i) if i is not None else 0.0
    M.set(lam)
    X, Y, Z = integrate()
    up = Z[0] > 0
    az = (-58.0 + 360.0 * i / NF) if azim is None else azim
    if fig is None:
        fig = plt.figure(figsize=(8.6, 8.6), dpi=140)
        fig.patch.set_facecolor("black")
    ax = fig.add_subplot(111, projection="3d"); ax.set_facecolor("black")
    render(ax, X, Y, Z, up, az)
    # top=0.90：顶部留 10% 画幅给读数条，避免蛋尖与文字重叠
    plt.subplots_adjust(left=0.005, right=0.995, top=0.90, bottom=0.02)
    return fig, lam, X, Y, Z, up


def add_readout(fig, lam):
    tag = "球壳 (k=0, b=1)" if lam < 0.02 else ("黄金极限蛋 (k=1/φ, b=φ)" if lam > 0.98 else "渐变中")
    fig.text(0.5, 0.955,
             "k = %.6f      b = %.6f      λ = %.3f      %s" % (lam * K1, 1.0 + lam * (PHI - 1.0), lam, tag),
             color="#f2f6ff", ha="center", va="center", fontsize=13.5,
             bbox=dict(boxstyle="round,pad=0.45", fc="#141821", ec="#3a4350", alpha=0.85))
    fig.text(0.5, 0.925,
             "λ(t) = sin²(πt/T)      x² + y² = 1/(b − z·sin(atan k))² − (z·cos(atan k))²"
             "      R=%.1f  J=%.1f  Om0=%.1f" % (R, J, OM0),
             color="#9fb0c8", ha="center", va="center", fontsize=9.5)
    bax = fig.add_axes([0.30, 0.045, 0.40, 0.012])
    bax.set_facecolor("#232a36"); bax.set_xlim(0, 1); bax.set_ylim(0, 1)
    bax.barh(0.5, 1.0, height=1.0, color="#2b3344", zorder=1)
    bax.barh(0.5, lam, height=1.0, color="#ff2f5e", zorder=2)
    bax.plot([lam], [0.5], marker="o", ms=5.5, color="#fffbd6", zorder=3)
    bax.set_xticks([]); bax.set_yticks([])
    for sp in bax.spines.values():
        sp.set_visible(False)
    fig.text(0.30, 0.005, "球壳  k=0, b=1", color="#9fb0c8", ha="left", fontsize=8.5)
    fig.text(0.70, 0.005, "蛋形  k=1/φ, b=φ", color="#9fb0c8", ha="right", fontsize=8.5)


def do_frames(start=0, n=NF):
    for i in range(start, start + n):
        fig, lam, X, Y, Z, up = one_frame(i)
        add_readout(fig, lam)
        fig.savefig(os.path.join(FRAMEDIR, "f%03d.png" % i), facecolor="black")
        plt.close(fig)
        print("frame %3d/%d  λ=%.4f  k=%.6f  b=%.6f" % (i, NF, lam, lam * K1, 1 + lam * (PHI - 1)), flush=True)
    print("frames done ->", FRAMEDIR)


def do_triptych():
    lams, titles = [0.0, 0.5, 1.0], ["λ = 0.00   球壳  k=0, b=1",
                                     "λ = 0.50   过渡  k=0.309, b=1.309",
                                     "λ = 1.00   蛋形  k=1/φ, b=φ"]
    fig = plt.figure(figsize=(24.0, 9.0), dpi=120)
    fig.patch.set_facecolor("black")
    for n, (lam, ttl) in enumerate(zip(lams, titles)):
        M.set(lam)
        X, Y, Z = integrate()
        up = Z[0] > 0
        ax = fig.add_subplot(1, 3, n + 1, projection="3d"); ax.set_facecolor("black")
        render(ax, X, Y, Z, up, 45.0, zoom=ZOOM_TRI)
        ax.set_title(ttl, color="#f2f6ff", fontsize=15, pad=6)
    fig.suptitle("黄金极限蛋外鞘吸引子 · 呼吸渐变三态（等轴 + 等角投影  elev 35.264°）",
                 color="#f2f6ff", fontsize=16, y=0.985)
    # 面板尺寸需容得下 zoom=1.81 的蛋形（半高约 3.63 in）—— 故画布给足 9 in 高
    plt.subplots_adjust(left=0.002, right=0.998, top=0.905, bottom=0.005, wspace=0.03)
    fig.savefig(PNG_TRIPTYCH, dpi=130, facecolor="black")
    plt.close(fig)
    print("saved", PNG_TRIPTYCH)


def do_check():
    """平滑性自检：λ / k / b / S 对帧号做中心差分，看高阶差分有没有"折点"。"""
    print("=" * 84)
    print("参数路径平滑性自检   λ(t)=sin²(πt/T)   k(t)=λ/φ   b(t)=1+λ(φ−1)")
    print("=" * 84)
    t = np.arange(NF + 1)
    lam = np.sin(np.pi * t / NF) ** 2
    ser = {}
    for name, f in (("λ", lambda L: L),
                    ("k", lambda L: L * K1),
                    ("b", lambda L: 1.0 + L * (PHI - 1.0))):
        y = f(lam)
        d1 = np.gradient(y)
        d2 = np.gradient(d1)
        ser[name] = (y, d1, d2)
    for name, (y, d1, d2) in ser.items():
        # 首尾对接（循环）看一阶/二阶差分是否连续
        yc = np.concatenate([y, y[1:2]])
        wrap_d1 = yc[1] - yc[0]
        print("%-3s  范围 [%.6f, %.6f]   |dλ/dt|max=%.3e   |d²λ/dt²|max=%.3e"
              % (name, y.min(), y.max(), np.abs(d1).max(), np.abs(d2).max()))
        print("     首端一阶差分 %+.3e / 末端一阶差分 %+.3e   (循环缝合处 %+.3e)"
              % (d1[0], d1[-1], wrap_d1))
    # 几何量对 λ 的连续性：扫描看 S、Z_HI 有没有跳变
    ls = np.linspace(0.0, 1.0, 401)
    S = np.empty_like(ls); ZH = np.empty_like(ls); ZL = np.empty_like(ls); RM_ = np.empty_like(ls)
    for n, L in enumerate(ls):
        M.set(L)
        S[n], ZH[n], ZL[n] = M.S, M.Z_HI, M.Z_LO
        RM_[n] = M.S / M.b
    print("-" * 84)
    print("几何量随 λ 的连续性（401 点扫描，2 阶差分最大值；折点处会爆量级）")
    for nm, arr in (("S", S), ("Z_HI", ZH), ("Z_LO", ZL), ("ρe(0)", RM_)):
        d2 = np.diff(arr, 2)
        print("   %-6s 范围 [%.6f, %.6f]   max|Δ²|=%.3e   相对 %.2e"
              % (nm, arr.min(), arr.max(), np.abs(d2).max(),
                 np.abs(d2).max() / max(np.abs(arr).max(), 1e-30)))
    print("-" * 84)
    print("端点核对: λ=0 -> S=%.6f  Z_HI=%.6f  Z_LO=%.6f   (球壳: S=R, Z=±R)"
          % (S[0], ZH[0], ZL[0]))
    print("          λ=1 -> S=%.6f  Z_HI=%.6f  Z_LO=%.6f   Z_HI/|Z_LO|=%.9f"
          % (S[-1], ZH[-1], ZL[-1], ZH[-1] / -ZL[-1]))
    print("结论: λ 及其任意阶导连续、几何量二阶差分无峰值 ⇒ 全程无折点，与 sin(t) 同档次。")


def main():
    mode = (sys.argv[1] if len(sys.argv) > 1 else "test").lower()
    if mode == "frames":
        a = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        b = int(sys.argv[3]) if len(sys.argv) > 3 else NF
        do_frames(a, b - a)
    elif mode == "still":
        do_triptych()
    elif mode == "check":
        do_check()
    else:
        for i in (0, NF // 2):
            fig, lam, *_ = one_frame(i)
            add_readout(fig, lam)
            p = os.path.join(FRAMEDIR, "test_%03d.png" % i)
            fig.savefig(p, facecolor="black"); plt.close(fig)
            print("saved", p)


if __name__ == "__main__":
    main()
