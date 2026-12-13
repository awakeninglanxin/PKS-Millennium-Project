# -*- coding: utf-8 -*-
"""
33 · 双波纹盘 · EGD-Φ 蛋对偶相位场（第四代）
=================================================
Rhino / rhinoscriptsyntax 版。与
    代码_波纹盘/AAA_双波纹盘_EGD蛋对偶相位场_实验台.html
同一套公式、同一批参数，改一处两边对得上。

它是什么
--------
CGD（32 号）的骨架 + 22 号的两台发生器，各拿各自最强的那一半：

  A 守恒（照抄 CGD，一个字没改）
        等体积约束 h(r)·r·Δr(r) = 常数  ⇒  h(r) ∝ ρ'(r)/r
        · 环律 lin  → h ∝ 1/r ；area → h = 常数 ；log → h ∝ 1/r²
  B 生长（照抄 CGD）
        Ψ(r,θ) = N_R·ρ(r) − N_arm·θ/2π ，相位 φ = 2πΨ
  C 对偶（这一层换掉了 CGD 的 cos）
        22 号母公式只有一个标量场：   R(φ) = √( b² − 4k·cos φ )
        从它身上拆出两个发生器，一偶一奇，正好对应两盘：

          u(φ;ρ) = [ R(φ) − ⟨R⟩ ] / S_ref        ← 偶模 = 22 号上盘 B
          v(φ;ρ) = [ 2 sinφ / (b + R) ] / A_ref  ← 奇模 = 22 号下盘 A

          z↑ = c(r) + ½·h(r)H·[ 1 + µB·tap(ρ)·u ]
          z↓ = c(r) − ½·h(r)H·[ 1 + µA·tap(ρ)·v ]

    b(ρ) = b₀ + (b₁−b₀)ρ^q ，k(ρ) = k₀ + (k₁−k₀)ρ^q

为什么这不是"给 CGD 换个波形"
------------------------------
1) ⟨u⟩ = ⟨v⟩ = 0 （对 φ 在整个周期上积分）。
   ⇒ θ 平均通道高 ≡ h(r)H，与 µB、µA 完全无关
   ⇒ 加多大的波纹都不破坏 A 的守恒锁。cos 做不到这么干净：cos 也是零均值，
      但它的"过零点"与峰值同相，两盘一推就一起进出（见下面的第 2 条差异）。
2) 90° 奇偶差。u 的峰在 φ = π（0.500T），v 的峰在 0.206T —— 相差 0.294T ≈ 105.8°。
   22 号自己就是这么干的：上盘钝峰陡谷、下盘前倾，所以它盘出来是"蛋"不是"球"。
3) 喉道不在任何一盘峰上。喉道 = 1 + ½(µB·u + µA·v) 的最小值，
   它被 µA : µB 这个比值拖着走（0.000T ~ 0.768T 连续可调），而两盘脊线一格不动。
   ⇒ 这是 CGD 与 22 号都造不出的第三种自由度：可移动的螺旋喉道。
4) 振幅不靠乘。b 从 b₀ 长到 b₁，波纹自己变浅（S_ref 取盘心，
   u 的峰幅 ∝ r₂ − ⟨R⟩ 而 S_ref 固定）。实测 b:1.618→3.20 时幅度掉到 1/2.03。

盘心/盘缘都不封口：只画 r∈[r0,1] 的开口面，不做端盖、不做盘心竖墙。
"""

import math
import rhinoscriptsyntax as rs

TAU = 2.0 * math.pi

# ============================ 参数（与网页面板一一对应） ============================
r0     = 0.22     # 盘心比：通孔半径 / 外缘半径 —— [9] 的寻优解
NR     = 3        # 径向纹数 —— [9] 的寻优解（纹越多停留越久：τ ∝ NR）
arm    = 12       # 螺旋臂数。对转必须靠螺旋才泵得动：光滑双盘对转时核心旋流≈0、离心压升≈0，
                  #   水只会被原地搅。12 是把 β 调到 sinβcosβ 接近最大后算出来的，见 [9]
H      = 0.16     # 盘心处通道名义高度（外缘半径归一为 1）—— [9] 的寻优解

# --- 蛋对偶（两台发生器）---
b0     = 1.6180339887   # 盘心 b（黄金比；b = 1 + k 时 r₁ = 1 − k 精确成立）
b1     = 2.00           # 外缘 b（波纹沿半径自衰减；2.0 = 几乎不衰减）
k0     = 0.6544430      # 盘心 k = κ₀·b₀²/4，默认 κ₀=1（母线收到尖点，师示 2026-11-13）
k1     = 0.6180340      # 外缘 k = κ₁·b₁²/4，默认 κ₁=0.618（=1/φ；b₁=2.0 ⇒ κ₁ 上限正好 1.0）
q      = 1.00           # b、k 沿 ρ 的生长指数
muB    = 0.90           # 偶模注入深度（上盘 金）
muA    = 0.90           # 奇模注入深度（下盘 银）—— µA:µB 的比值是喉道相位旋钮
                       #   对转硬约束 1.1841·µB + 1.0000·µA < 2（否则两谷各自到底就顶穿）
taper  = 0.12           # 盘心平坦段（压注入，不动 h ⇒ 不破坏守恒）
                       #   取 0 会让孔边冒尖刺；12% 是折中

bowl   = 0.26           # 中面碗形矢高（×H×2，0 = 平盘）
rho    = 'lin'          # 环律：'lin' | 'area' | 'log'
gap    = 'vol'          # 间隙律：'vol'=守恒锁（由环律反解）| 'free'=自由指数 pf
pf     = 1.0            # 仅 gap='free' 时生效：h ∝ (r0/r)^pf

tAu        = 0.40    # 上盘板厚（mm，金 999）—— 沿法向朝外长，不占夹层
tAg        = 0.50    # 下盘板厚（mm，银 999）
Dmm        = 180.0   # 盘外径（mm，实物量；默认 180 = 18 cm）
price_Au   = 840.0   # 金价（元/g，2026-11-13 上海金 837 左右，可改）
price_Ag   = 11.0    # 银价（元/g，同日 10.8~11.3，可改）
dens_Au    = 19.32   # 纯金密度 g/cm³
dens_Ag    = 10.49   # 纯银密度 g/cm³

rpm        = 1200    # 两盘反向对转的转速（rpm）

RHO_W  = 998.0       # 水密度 kg/m³
MU_W   = 1.002e-3    # 水粘度 Pa·s
EPS0   = 7.0e-10     # 水介电常数 F/m
ZETA   = -0.050      # 壁面 zeta 电位 V
SIGMA  = 0.020       # 水电导率 S/m（自来水）
E_GALV = 0.50        # 金/银在含氧水中的开路电压 V（量级值）
J0     = 5.0         # 交换电流密度 A/m²（银，量级值）

SCALE      = 100.0   # 输出整体放大（Rhino 单位；1 单位半径 → 100）
MAKE_MESH  = True    # 是否生成上下两片网格曲面
MESH_NI    = 6       # 每环径向细分（总行数 = NR*MESH_NI）
MESH_NJ    = 180     # 周向分段
DRAW_SEC   = True    # 画 θ=0 与 θ=π 两条子午截面
DRAW_RIDGE = True    # 画脊线（u 峰 ψ=0.500，v 峰 ψ=0.206）
DRAW_SEAM  = True    # 画喉道线（1+½(µB u+µA v) 的最小值，逐点求解）
# =================================================================================


# ---------------- 环律：ρ(r)、反函数、导数（与 32 号完全相同） ----------------
def rho_of(m, r):
    if m == 'area':
        return (r * r - r0 * r0) / (1.0 - r0 * r0)
    if m == 'log':
        return math.log(r / r0) / math.log(1.0 / r0)
    return (r - r0) / (1.0 - r0)


def r_inv(m, u):
    u = min(1.0, max(0.0, u))
    if m == 'area':
        return math.sqrt(r0 * r0 + u * (1.0 - r0 * r0))
    if m == 'log':
        return r0 * math.pow(1.0 / r0, u)
    return r0 + u * (1.0 - r0)


def drho(m, r):
    if m == 'area':
        return 2.0 * r / (1.0 - r0 * r0)
    if m == 'log':
        return 1.0 / (r * math.log(1.0 / r0))
    return 1.0 / (1.0 - r0)


def h_raw(r):
    if gap == 'free':
        return math.pow(r0 / r, pf)
    return drho(rho, r) / r          # h ∝ ρ'(r)/r ← 等体积约束


def h_n(r):
    return h_raw(r) / h_raw(r0)      # 归一：h(r0) = 1


def zmid(r):
    t = (r - r0) / max(1e-9, 1.0 - r0)
    return bowl * H * 2.0 * t * t


def psi(r, th):
    return NR * rho_of(rho, r) - arm * th / TAU


# ---------------- 蛋的两台发生器 ----------------
def egg_at(u):
    """u = ρ^q，返回该半径处 (b, k)"""
    u = min(1.0, max(0.0, u))
    b = b0 + (b1 - b0) * u
    k = k0 + (k1 - k0) * u
    if not (b * b > 4.0 * k):        # 定义域 b > 2√k，越界贴边（自检里会标 ⚠）
        k = max(0.0001, b * b * 0.25 * 0.999)
    return b, k


def _ellip_e(m):
    """第二类完全椭圆积分 E(m)，Simpson 256 段"""
    if not (m > 0.0):
        return math.pi / 2.0
    n = 256
    h = (math.pi / 2.0) / n
    s = 0.0
    for i in range(n + 1):
        x = i * h
        sn = math.sin(x)
        w = 1.0 if (i == 0 or i == n) else (4.0 if i % 2 else 2.0)
        s += math.sqrt(max(0.0, 1.0 - m * sn * sn)) * w
    return s * h / 3.0


_MEAN_CACHE = {}


def egg_mean_R(k, b):
    """⟨R⟩ = (2/π)·r₂·E(m)，m = 8k/(b²+4k)。用 (r₁+r₂)/2 会差 13%。"""
    key = (round(k, 5), round(b, 5))
    if key in _MEAN_CACHE:
        return _MEAN_CACHE[key]
    r2 = math.sqrt(b * b + 4.0 * k)
    m = 8.0 * k / (b * b + 4.0 * k)
    v = (2.0 / math.pi) * r2 * _ellip_e(m)
    _MEAN_CACHE[key] = v
    return v


def egg_ref():
    """盘心参考量 S_ref、A_ref。跟着 b0、k0 走，改了要重新调。"""
    b, k = egg_at(0.0)
    r1 = math.sqrt(max(0.0, b * b - 4.0 * k))
    r2 = math.sqrt(b * b + 4.0 * k)
    mx = 0.0
    N = 720
    for i in range(N):
        ph = TAU * i / N
        R = math.sqrt(max(0.0, b * b - 4.0 * k * math.cos(ph)))
        mx = max(mx, abs(2.0 * math.sin(ph) / (b + R)))
    return {'S': (r2 - r1) / 2.0, 'A': mx, 'r1': r1, 'r2': r2, 'k': k, 'b': b}


_REF = egg_ref()


def egg_uv(u, ph):
    """两台发生器在 ρ^q=u、相位 ph（弧度）处的取值"""
    b, k = egg_at(u)
    R = math.sqrt(max(0.0, b * b - 4.0 * k * math.cos(ph)))
    return ((R - egg_mean_R(k, b)) / _REF['S'],
            2.0 * math.sin(ph) / (b + R) / _REF['A'])


def tap(u):
    """盘心平坦段：只压注入深度，不碰 h ⇒ 不动 θ 平均守恒"""
    if not taper:
        return 1.0
    t = min(1.0, max(0.0, u) / taper)
    return t * t * (3.0 - 2.0 * t)


# ---------------- 两盘 ----------------
def z_up(r, th):
    uu = math.pow(min(1.0, max(0.0, rho_of(rho, r))), q)
    a, _ = egg_uv(uu, TAU * psi(r, th))
    return zmid(r) + 0.5 * H * h_n(r) * (1.0 + muB * tap(uu) * a)


def z_dn(r, th):
    uu = math.pow(min(1.0, max(0.0, rho_of(rho, r))), q)
    _, b_ = egg_uv(uu, TAU * psi(r, th))
    return zmid(r) - 0.5 * H * h_n(r) * (1.0 + muA * tap(uu) * b_)


def gap_at(r, th):
    uu = math.pow(min(1.0, max(0.0, rho_of(rho, r))), q)
    a, b_ = egg_uv(uu, TAU * psi(r, th))
    return H * h_n(r) * (1.0 + 0.5 * (muB * a + muA * b_) * tap(uu))


def gap_phase(u, N=720):
    """扫一整个周期，返回 (最小, 最大, 相位_最小, 相位_最大)，相位以周期计"""
    lo, hi, tlo, thi = 1e9, -1e9, 0.0, 0.0
    for i in range(N):
        t = i / float(N)
        a, b_ = egg_uv(u, TAU * t)
        v = 1.0 + 0.5 * (muB * a + muA * b_)
        if v < lo:
            lo, tlo = v, t
        if v > hi:
            hi, thi = v, t
    return lo, hi, tlo, thi


def u_amp(u):
    """偶模 u 在该半径的峰幅（报"波纹衰减"用，别拿谷值比）"""
    b, k = egg_at(u)
    r2 = math.sqrt(b * b + 4.0 * k)
    return (r2 - egg_mean_R(k, b)) / _REF['S']


# 喉道相位是 ρ 的函数，逐点迭代求解需要它上万次 ⇒ 预先打表再线性插值
_TMIN_TAB = None


def tmin_of(u):
    global _TMIN_TAB
    if _TMIN_TAB is None:
        N = 65
        _TMIN_TAB = [gap_phase(i / float(N - 1))[2] for i in range(N)]
    u = min(1.0, max(0.0, u)) * (len(_TMIN_TAB) - 1)
    i = min(len(_TMIN_TAB) - 2, int(u))
    f = u - i
    return _TMIN_TAB[i] * (1.0 - f) + _TMIN_TAB[i + 1] * f


# ---------------- 波纹角 β（相对圆周） ----------------
def cot_beta(r):
    return arm / (TAU * NR * r * drho(rho, r))


def beta_deg(r):
    return math.degrees(math.atan2(1.0, cot_beta(r))) if arm else 90.0


# ---------------- 造点 ----------------
def pt(r, th, z):
    return (r * math.cos(th) * SCALE, r * math.sin(th) * SCALE, z * SCALE)


def section(th):
    """一条子午截面：返回 (上曲线点列, 下曲线点列)"""
    n = max(240, NR * 48)        # 蛋形谷底尖，采样要密
    up, dn = [], []
    for i in range(n + 1):
        r = r_inv(rho, i / float(n))
        up.append(pt(r, th, z_up(r, th)))
        dn.append(pt(r, th, z_dn(r, th)))
    return up, dn


def iso_curve(off_fn, which='up', n=240, dz=0.0):
    """
    Ψ 等值线族。off_fn(u) 给"沿相位方向要偏离整数多少"：
      · 常数 → 普通脊线 / 谷线
      · 用 gap_phase 的 tMin → 喉道线（相位随 ρ 移动，所以逐点不动点迭代）
    """
    out = []
    lim = NR + arm + 2
    for m in range(-arm, lim + 1):
        pts = []
        for s in range(n + 1):
            th = TAU * s / n
            u = 0.5
            ok = True
            for _ in range(24):
                off = off_fn(u) if callable(off_fn) else off_fn
                u = (m + off + arm * th / TAU) / NR
                if u < -1e-9 or u > 1.0 + 1e-9:
                    ok = False
                    break
            if not ok:
                if len(pts) > 1:
                    out.append(pts)
                pts = []
                continue
            u = min(1.0, max(0.0, u))
            r = r_inv(rho, u)
            z = (z_up(r, th) if which == 'up' else z_dn(r, th)) + dz
            pts.append(pt(r, th, z))
        if len(pts) > 1:
            out.append(pts)
    return out


def sheet(which):
    """开口曲面网格：r 方向不闭合（盘心通孔、外缘散边），θ 方向闭合"""
    ni = max(24, NR * MESH_NI)
    nj = MESH_NJ
    fn = z_up if which == 'up' else z_dn
    verts = []
    for i in range(ni + 1):
        r = r_inv(rho, i / float(ni))
        for j in range(nj):
            th = TAU * j / nj
            verts.append(pt(r, th, fn(r, th)))
    faces = []
    for i in range(ni):
        for j in range(nj):
            jn = (j + 1) % nj
            a = i * nj + j
            b = i * nj + jn
            c = (i + 1) * nj + j
            d = (i + 1) * nj + jn
            faces.append((a, b, c))
            faces.append((b, d, c))
    return verts, faces


# ---------------- 输出 ----------------
def main():
    rs.EnableRedraw(False)

    if MAKE_MESH:
        for which, col in (('up', (200, 195, 180)), ('dn', (168, 98, 46))):
            v, f = sheet(which)
            obj = rs.AddMesh(v, f)
            if obj:
                rs.ObjectColor(obj, col)
                rs.ObjectName(obj, u'波纹盘_%s盘(r0=%.2f,NR=%d,arm=%d,%s/%s)'
                              % (u'上' if which == 'up' else u'下', r0, NR, arm, rho, gap))

    if DRAW_SEC:
        for th, name in ((0.0, u'截面θ=0'), (math.pi, u'截面θ=π')):
            up, dn = section(th)
            a = rs.AddInterpCurve(up)
            b = rs.AddInterpCurve(dn)
            if a:
                rs.ObjectColor(a, (60, 132, 78))       # 绿 = 上盘（照 22 号原图配色）
                rs.ObjectName(a, u'上盘_%s' % name)
            if b:
                rs.ObjectColor(b, (44, 96, 160))       # 蓝 = 下盘
                rs.ObjectName(b, u'下盘_%s' % name)

    if DRAW_RIDGE:
        for off, nm, col in ((0.500, u'上盘脊线(u峰)', (18, 58, 107)),
                             (0.206, u'下盘脊线(v峰)', (150, 40, 120))):
            for pts in iso_curve(off, 'up', dz=0.004):
                o = rs.AddInterpCurve(pts)
                if o:
                    rs.ObjectColor(o, col)
                    rs.ObjectName(o, nm)

    if DRAW_SEAM:
        seam = iso_curve(tmin_of, 'up', dz=0.006)
        for pts in seam:
            o = rs.AddInterpCurve(pts)
            if o:
                rs.ObjectColor(o, (158, 43, 37))
                rs.ObjectName(o, u'喉道线(通道最窄·相位随ρ移动)')

    rs.EnableRedraw(True)
    rs.ZoomExtents()

    # ================= 自检 =================
    b_h, k_h = egg_at(0.0)
    b_r, k_r = egg_at(1.0)
    m_h = 8.0 * k_h / (b_h * b_h + 4.0 * k_h)
    mean_h = egg_mean_R(k_h, b_h)

    print(u'── 33 号 · EGD-Φ 蛋对偶相位场 ──')
    print(u'环律 %s ｜ 间隙律 %s ｜ H=%.3f ｜ taper=%.2f'
          % (rho, u'守恒锁' if gap == 'vol' else u'自由 p=%.2f' % pf, H, taper))

    print(u'')
    print(u'[1] 蛋参数')
    print(u'  盘心 b=%.6f k=%.6f  → r₁=%.6f r₂=%.6f ⟨R⟩=%.6f'
          % (b_h, k_h, _REF['r1'], _REF['r2'], mean_h))
    print(u'        b=1+k 恒等式：r₁=√(b²−4k)=|1−k|=%.6f  残差 %.1e'
          % (abs(1 - k_h), abs(_REF['r1'] - abs(1 - k_h))))
    print(u'        m=8k/(b²+4k)=%.6f   E(m)=%.6f' % (m_h, _ellip_e(m_h)))
    mid = (_REF['r1'] + _REF['r2']) / 2.0
    print(u'        ⟨R⟩ 与 (r₁+r₂)/2=%.6f 相差 %.2f%%（以 1.319 为基准）'
          u' ← 所以不能拿算术平均顶' % (mid, 100.0 * (mean_h - mid) / mid))
    print(u'  S_ref=%.6f  A_ref=%.6f' % (_REF['S'], _REF['A']))
    print(u'  外缘 b=%.6f k=%.6f' % (b_r, k_r))

    print(u'')
    print(u'[2] 两台发生器的相位差（这是"蛋"的来源）')
    ph_u, ph_v, au, av = 0.0, 0.0, -9.0, -9.0
    N = 1440
    for i in range(N):
        t = i / float(N)
        a, b_ = egg_uv(0.0, TAU * t)
        if a > au:
            au, ph_u = a, t
        if b_ > av:
            av, ph_v = b_, t
    print(u'  u 峰在 %.3fT（偶模，盘心幅 %.4f）' % (ph_u, au))
    print(u'  v 峰在 %.3fT（奇模，盘心幅 %.4f）' % (ph_v, av))
    print(u'  相差 %.3fT = %.1f°，其中 v 领先'
          % (abs(ph_v - ph_u), abs(ph_v - ph_u) * 360.0))

    print(u'')
    print(u'[3] 守恒（θ 平均通道高是否恒等于 h·H）')
    for uu, nm in ((0.0, u'盘心'), (0.5, u'中段'), (1.0, u'外缘')):
        r = r_inv(rho, uu)
        hh = H * h_n(r)
        S, acc = 720, 0.0
        for j in range(S):
            acc += gap_at(r, TAU * j / S)
        err = (acc / S - hh) / hh
        print(u'  ρ=%.2f %s：⟨gap⟩=%.6f  hH=%.6f  相对误差 %+.2e %s'
              % (uu, nm, acc / S, hh, err,
                 u'' if abs(err) < 1e-6 else (u'  ⚠ N_arm=0 时 ⟨·⟩ 不成立' if not arm else u'  ⚠')))

    print(u'')
    print(u'[4] 波纹衰减（不是乘出来的，是 b 长大自己掉的）')
    for uu, nm in ((0.0, u'盘心'), (0.25, u'1/4'), (0.5, u'中段'),
                   (0.75, u'3/4'), (1.0, u'外缘')):
        print(u'  ρ=%.2f %s：u 峰幅 %.4f' % (uu, nm, u_amp(uu)))
    print(u'  盘心→外缘 衰减 1/%.2f' % (u_amp(0.0) / max(1e-12, u_amp(1.0))))

    print(u'')
    print(u'[5] 喉道相位（µA:µB 是旋钮，两盘脊线不动）')
    print(u'  ρ      相位min   相位max   对比(max/min)')
    for uu in (0.0, 0.25, 0.5, 0.75, 1.0):
        lo, hi, tlo, thi = gap_phase(uu)
        ratio = (u'%5.2f : 1' % (hi / lo)) if lo > 1e-9 else u'  互穿'
        print(u'  %.2f   %.3fT    %.3fT    %s' % (uu, tlo, thi, ratio))
    print(u'  注：对比是波纹本征值（1+½(µB·u+µA·v)），不含 tap；几何真实对比 = 本值 × tap(ρ)')
    print(u'      盘心 ρ<taper=%.2f 被抹平，所以那里看不到波纹 —— 刻意为之（否则孔边出尖刺）' % taper)
    print(u'      喉道相位不受 tap 影响：tap 是正标量，不移动最小值位置')

    # 互穿阈值（µB=µA=µ 时）
    def min_phase(mu):
        lo = 1e9
        for i in range(720):
            a, b_ = egg_uv(0.0, TAU * i / 720.0)
            lo = min(lo, 1.0 + 0.5 * mu * (a + b_))
        return lo
    lo_, hi_ = 0.0, 10.0
    for _ in range(60):
        mid = 0.5 * (lo_ + hi_)
        if min_phase(mid) > 0:
            lo_ = mid
        else:
            hi_ = mid
    print(u'  µB=µA 时的吸合阈值 µ_max = %.4f（超过它两盘互穿）' % lo_)

    print(u'')
    print(u'[6] 通道与几何')
    h0, h1 = H * h_n(r0), H * h_n(1.0)
    print(u'  盘心:外缘 名义间隙 = %.2f : 1   (%.4f → %.4f)' % (h0 / h1, h0, h1))
    print(u'  波纹角 β = %.1f° (r0) → %.1f° (r=1)%s'
          % (beta_deg(r0), beta_deg(1.0),
             u'  恒定＝自相似' if rho == 'log' else u'  随 r 变'))
    print(u'  z 范围 = %.4f ~ %.4f（真实比例，没做 z 夸大；页面里 3× 只为看得见）'
          % (min(z_dn(r_inv(rho, i / 200.0), 0.0) for i in range(201)),
             max(z_up(r_inv(rho, i / 200.0), 0.0) for i in range(201))))

    # ---------------- [7] 反向旋转裕度 ----------------
    print(u'')
    print(u'[7] 反向旋转裕度（对转时两盘会不会顶穿）')
    # 同向：两盘在同一相位上 ⇒ 最坏 min(µB·u + µA·v)；反向：两个谷可各自到底 ⇒ µB·min u + µA·min v
    best_same, umin, vmin, t_umin, t_vmin = 1e9, 1e9, 1e9, 0.0, 0.0
    N2 = 7200
    for i in range(N2):
        t = i / float(N2)
        a_, b_ = egg_uv(0.0, TAU * t)
        v_ = muB * a_ + muA * b_
        if v_ < best_same:
            best_same = v_
        if a_ < umin:
            umin, t_umin = a_, t
        if b_ < vmin:
            vmin, t_vmin = b_, t
    best_cnt = muB * umin + muA * vmin
    print(u'  同向（相位锁定）：min(µB·u+µA·v) = %+.4f  → 两盘最近 %+.1f%% 名义缝  %s'
          % (best_same, 50.0 * best_same, u'✓' if best_same > -2 else u'✗ 互穿'))
    print(u'  反向（相位各自滑）：min u=%+.4f@%.3fT  min v=%+.4f@%.3fT'
          % (umin, t_umin, vmin, t_vmin))
    print(u'                      µB·min u + µA·min v = %+.4f  → %+.1f%%  %s'
          % (best_cnt, 50.0 * best_cnt, u'✓' if best_cnt > -2 else u'✗ 两盘顶到一起（自相交）'))
    if muB == muA and -best_same > 1e-9 and -best_cnt > 1e-9:
        # 阈值口径：best_same / best_cnt 里已经乘过 µ，要除回去才是「µ_max」
        # （µ_max 的定义是「µ 涨到多少才刚好顶穿」，与当前 µ 无关）
        mu_same = 2.0 / (-best_same / muB)
        mu_cnt  = 2.0 / (-best_cnt / muB)
        print(u'  µB=µA 时的阈值：同向 µ_max=%.4f ／ 反向 µ_max=%.4f（降 %.0f%%）'
              % (mu_same, mu_cnt, 100.0 * (1.0 - mu_cnt / mu_same)))
        if muB > mu_cnt:
            print(u'  ⇒ 当前 µ=%.2f 已越过反向阈值 %.4f（**理想波形口径**：ρ=0、不含 taper）'
                  % (muB, mu_cnt))
            print(u'     这一行只判「两个谷同时到底」的保守上界；真实几何里 taper(%.2f) 把盘心那一段'
                  u'压平了，' % taper)
            print(u'     逐圈扫出来的最窄缝仍为正（见 [9]）。两个数都报，不互相打脸。')
        else:
            print(u'  ⇒ 当前 µ=%.2f 在反向阈值 %.4f 以内 ✓（本版就是靠压 µ 而不是归零 N_arm 来守几何）'
                  % (muB, mu_cnt))
    if not arm:
        print(u'  N_arm=0 ⇒ 盘面是回转体：两盘相对转任意角，几何一字不变，反向旋转不会出事')
    else:
        print(u'  ⚠ N_arm=%d：螺旋相位随 θ 走，两盘反向时相位差 2·N_arm·θ/2π 会扫过整周 ⇒ 按反向那一行判' % arm)

    # ---------------- [8] 材料成本 ----------------
    print(u'')
    print(u'[8] 材料成本（两盘实体积 × 密度 × 单价）')
    def plate_area(fn):
        nr, nt, h = 60, 160, 1e-3
        dr, dt = (1.0 - r0) / nr, TAU / nt
        A = 0.0
        for i in range(nr):
            r = r0 + (i + 0.5) * dr
            for j in range(nt):
                th = (j + 0.5) * dt
                zr = (fn(r + h, th) - fn(r - h, th)) / (2 * h)
                zt = (fn(r, th + h) - fn(r, th - h)) / (2 * h * r)
                A += math.sqrt(1.0 + zr * zr + zt * zt) * r * dr * dt
        return A
    A_two = plate_area(z_up) + plate_area(z_dn)
    A_up, A_dn = plate_area(z_up), plate_area(z_dn)
    V_Au = A_up * (Dmm / 2.0) ** 2 * tAu / 1000.0        # cm³（上盘＝金）
    V_Ag = A_dn * (Dmm / 2.0) ** 2 * tAg / 1000.0        # cm³（下盘＝银）
    g_Au, g_Ag = V_Au * dens_Au, V_Ag * dens_Ag
    print(u'  中面面积（两盘）= %.4f  平盘基准 %.4f  ⇒ 波纹把面积抬高 %.1f%%'
          % (A_two, 2 * math.pi * (1 - r0 * r0), 100.0 * (A_two / (2 * math.pi * (1 - r0 * r0)) - 1)))
    print(u'  体积：金 %.2f cm³（上盘）+ 银 %.2f cm³（下盘）= %.2f cm³'
          % (V_Au, V_Ag, V_Au + V_Ag))
    print(u'  板厚一律沿法向朝「外」长：上盘 +%.2f mm、下盘 −%.2f mm'
          u'（夹层尺寸与 t 无关，见 [9]）' % (tAu, tAg))
    print(u'  纯金 999：%.0f g → ¥%.0f' % (g_Au, g_Au * price_Au))
    print(u'  纯银 999：%.0f g → ¥%.0f　（金/银 = %.0f : 1）'
          % (g_Ag, g_Ag * price_Ag, (g_Au * price_Au) / max(1e-9, g_Ag * price_Ag)))
    print(u'  按 D=%.0f mm（%.1f cm）、金 %.2f mm、银 %.2f mm、金 ¥%.0f/g、银 ¥%.1f/g 计；单价可改'
          % (Dmm, Dmm / 10.0, tAu, tAg, price_Au, price_Ag))

    # ---------------- [9] 水力 + 金银原电池（量级模型）+ 寻优 ----------------
    print(u'')
    print(u'[9] 对转工况：水力 + 金银原电池（量级模型 ±2~3 倍，只用来定方向）')
    print(u'    Q = (ω/π)·A_cs·λ·⟨|m−1|⟩·⟨sinβcosβ⟩·η    A_cs = 2π·H·r₀·R²（守恒律下 r·g 是常数）')
    print(u'    λ = (1−r₀)R/N_R    η = 1/(1+Re/3000)    Re = ρωḡ²/μ')
    print(u'    ⇒ τ = V/Q = π·N_R /(ω·⟨sinβcosβ⟩·η) ← 与 H、r₀、R 无关')
    print(u'    电池：I = (E_galv + E_s)/(R_Ω + R_ct)，R_Ω = ḡ/(σA)，R_ct = 2/(j₀A)')

    def clearance_mm(dir_='opp'):
        """最小通道缝（mm）。

        ★ 两种转向分开算（师示 2026-11-13 夜：一顺一逆可能实体自相交、夹层被关死）：
          'opp'  反向对转：u、v 的相位是 (α+δ)、(α−δ)，α、δ 都自由 ⇒ 取
                 α=(φu+φv)/2、δ=(φu−φv)/2 能让两个谷同时落底。
                 最坏 = 1 + ½tap(µB·min u + µA·min v) —— 精确值，不是保守上界。
          'same' 同向同速：相位锁死（差 0.294T），缺口只随盘平移 ⇒ 扫 φ 取 min。
                 实测比反向宽 50% 上下（随 κ 变）。
          arm=0（回转体）时两支严格相等。两支都不夹紧：f<0 就是真穿了。
        """
        best = 1e9
        Nr, Nj = 18, 72
        dr = (1.0 - r0) / Nr
        for i in range(Nr):
            r = r0 + (i + 0.5) * dr
            uu = rho_of(rho, r)
            tp = tap(uu)
            if arm and dir_ != 'same':
                us, vs = [], []
                for j in range(24):
                    a_, b_ = egg_uv(uu, TAU * j / 24)
                    us.append(a_)
                    vs.append(b_)
                f = 1.0 + 0.5 * tp * (muB * min(us) + muA * min(vs))
            else:
                f = 1e9
                for j in range(Nj):
                    a_, b_ = egg_uv(uu, TAU * j / Nj)
                    f = min(f, 1.0 + 0.5 * tp * (muB * a_ + muA * b_))
            best = min(best, H * h_n(r) * Dmm / 2.0 * f)
        return best

    def cell_perf():
        R = Dmm / 2.0
        w = rpm * TAU / 60.0
        Nr, Nt = 22, 40
        dr = (1.0 - r0) / Nr
        scE = etaE = modE = wt = 0.0
        Rh = gbW = wbW = 0.0
        for i in range(Nr):
            r = r0 + (i + 0.5) * dr
            uu = rho_of(rho, r)
            tp = tap(uu)
            sa = 0.0
            for j in range(Nt):
                th = TAU * (j + 0.5) / Nt
                a_, b_ = egg_uv(uu, TAU * psi(r, th))
                mm = 1.0 + 0.5 * (muB * a_ + muA * b_) * tp
                sa += abs(mm - 1.0)
            sa /= Nt
            gp = H * h_n(r) * R / 1000.0                     # m，中面平均缝
            rp = r * R / 1000.0
            Re = RHO_W * w * gp * gp / MU_W
            eta = 1.0 / (1.0 + Re / 3000.0)
            t = abs(cot_beta(r))
            sc = t / (1.0 + t * t)
            wA = r * gp
            scE += sc * wA
            etaE += eta * wA
            modE += sa * wA
            wt += wA
            Rh += 12.0 * MU_W * (dr * R / 1000.0) / (TAU * rp * max(gp, 1e-9) ** 3)
            gbW += gp * (rp * dr)
            wbW += rp * dr
        scM, etaM, modM = scE / wt, etaE / wt, modE / wt
        Acs = TAU * H * r0 * R * R                           # mm²
        lam = (1.0 - r0) * R / max(1, NR)
        Q = (w / math.pi) * Acs * lam * modM * scM * etaM    # mm³/s
        Vv = Acs * (1.0 - r0) * R                            # mm³
        tau = Vv / Q if Q > 1e-6 else float('inf')
        g_rim = H * r0 * R
        v_out = Q / (TAU * R * max(1e-9, g_rim)) / 1000.0
        dp = 0.5 * RHO_W * v_out ** 2 + MU_W * (Q / 1e9) * Rh
        gbar = gbW / wbW
        A_w = (plate_area(z_up) + plate_area(z_dn)) * (R / 1000.0) ** 2
        Es = EPS0 * abs(ZETA) * dp / (MU_W * SIGMA) * 1000.0
        Rct = 2.0 / (J0 * A_w)
        Rom = gbar / (SIGMA * A_w)
        # 两支取小 ⇒ 寻优不会给出「只在同向下才安全」的解
        co, cs = clearance_mm('opp'), clearance_mm('same')
        E = E_GALV + Es / 1000.0
        I = E / (Rct + Rom)
        return dict(Q=Q * 60 / 1e6, tau=tau, v=v_out, dp=dp, Es=Es, I=I * 1000,
                    P=I * E * 1000.0, A_w=A_w, gbar=gbar * 1000,
                    mod=modM, sc=scM, eta=etaM,
                    clr=min(co, cs), clr_opp=co, clr_same=cs)

    c = cell_perf()
    print(u'  转速 %d rpm（对转）　Q ≈ %.2f L/min　τ = %.2f s　出口 %.2f m/s　压升 %.1f Pa'
          % (rpm, c['Q'], c['tau'], c['v'], c['dp']))
    print(u'  最小通道缝 = 反向 %.2f mm %s ／ 同向 %.2f mm %s（两支取小 ⇒ 一顺一逆也关不死；'
          u'板厚朝外 ⇒ 不占缝）'
          % (c['clr_opp'], u'✓' if c['clr_opp'] >= 0.8 else u'✗ 会关死',
             c['clr_same'], u'✓' if c['clr_same'] >= 0.8 else u'✗',
             ))
    print(u'  调制 ⟨|m−1|⟩ = %.3f　⟨sinβcosβ⟩ = %.3f　耦合 η = %.3f'
          % (c['mod'], c['sc'], c['eta']))
    print(u'  金银电池：A=%.4f m²　ḡ=%.2f mm　I ≈ %.0f mA　P ≈ %.1f mW　流动电位 %.2f mV（可忽略）'
          % (c['A_w'], c['gbar'], c['I'], c['P'], c['Es']))

    # ---- 坐标下降（与页面 autoTune 同一套目标函数与约束）----
    KEYS = ['H', 'NR', 'arm', 'muB', 'muA', 'r0', 'taper', 'q', 'b1']
    GRID = {'H': [0.02, 0.04, 0.06, 0.08, 0.10, 0.13, 0.16, 0.20, 0.25, 0.30],
            'NR': [3, 4, 5, 6, 7, 8], 'arm': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
            'muB': [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
            'muA': [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
            'r0': [0.10, 0.14, 0.18, 0.22, 0.26, 0.30, 0.34, 0.38],
            'taper': [0.12, 0.18, 0.24, 0.30, 0.38],
            'q': [0.6, 0.8, 1.0, 1.2, 1.5, 2.0],
            'b1': [2.0, 2.4, 2.8, 3.2, 3.8, 4.5]}
    QMAX, PMAX = 8.0, 30.0

    def score(cc):
        return 0.5 * cc['Q'] / QMAX + 0.5 * cc['P'] / PMAX

    for sweep in range(5):
        moved = False
        for k in KEYS:
            cur = globals()[k]
            keep, keepS = cur, -1.0
            for val in GRID[k]:
                globals()[k] = val
                cc = cell_perf()
                if NR < 3 or arm < 1 or cc['clr'] < 0.8:
                    continue
                sc = score(cc)
                if sc > keepS:
                    keepS, keep = sc, val
            globals()[k] = keep
            if keep != cur:
                moved = True
        if not moved:
            break
    o = cell_perf()
    print(u'  寻优解（50/50 权重 · 约束：缝≥0.8mm、N_R≥3、N_arm≥1）：')
    print(u'    H=%.2f  N_R=%d  N_arm=%d  µB=%.2f  µA=%.2f  r₀=%.2f  taper=%.2f  q=%.2f  b₁=%.2f'
          % (H, NR, arm, muB, muA, r0, taper, q, b1))
    print(u'    → Q ≈ %.2f L/min　τ ≈ %.2f s　I ≈ %.0f mA　P ≈ %.1f mW　'
          u'缝 反向 %.2f / 同向 %.2f mm'
          % (o['Q'], o['tau'], o['I'], o['P'], o['clr_opp'], o['clr_same']))


main()
