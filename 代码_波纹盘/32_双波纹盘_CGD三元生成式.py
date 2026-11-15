# -*- coding: utf-8 -*-
"""
32 · 双波纹盘 · CGD 三元生成式（守恒 × 生长 × 对偶）
=====================================================
Rhino / rhinoscriptsyntax 版。与
    代码_波纹盘/AAA_双波纹盘_CGD三元生成式_实验台.html
同一套公式、同一批参数，改一处两边对得上。

三条算子
--------
A 守恒（间隙律 h）：
    等体积约束 h(r)·r·Δr(r) = 常数  ⇒  h(r) ∝ Δr(r)/r = 1/(N_R·r·ρ'(r))
      · 环律 lin  → Δr 常数   → h ∝ 1/r
      · 环律 area → Δr ∝ 1/r  → h = 常数      （Keely 的 √n 等面积分环）
      · 环律 log  → Δr ∝ r    → h ∝ 1/r²      （唯一自相似）
B 生长（扫描线）：
    Ψ(r,θ) = N_R·ρ(r) − N_arm·θ/2π ，波纹面 W = cos 2πΨ
    脊线 = Ψ 的整数值等值线，谷线 = 半整数；cot β = N_arm/(2π N_R r ρ'(r))
C 对偶（镜像偏置）：
    上盘 z↑ = +g + c(r) ，下盘 z↓ = −g′ + c(r)
    g = ½·h(r)·[1 + m·cos2πΨ] ，g′ 用 Ψ+Δφ
    ⇒ 峰谷自动垂直对齐；m=1 且 Δφ=0 时两盘沿谷线相切，切出 N_R×N_arm 个封闭腔

盘心/盘缘都不封口：只画 r∈[r0,1] 的开口面，不做端盖、不做盘心竖墙。
（同一句要求已同步改回参数台 22 号：见 _patch_open_rim_v1.py 的 revolveOpen）
"""

import math
import rhinoscriptsyntax as rs

# ============================ 参数（与网页面板一一对应） ============================
r0     = 0.20     # 盘心比：通孔半径 / 外缘半径（同时是 1/r 律的奇点规避半径）
NR     = 5        # 径向纹数（"5 个等距环"就是 5）
arm    = 5        # 螺旋臂数（0 = 同心，没有螺旋）
H      = 0.24     # 盘心处通道名义高度（外缘半径归一为 1）
mod    = 0.95     # 波纹深度比 m：0=平板，1=谷处两盘相切
dphi   = 0.0      # 上下盘相位错位 Δφ：0=峰峰对齐，0.5=峰谷交错（通道恒高）
bowl   = 0.26     # 中面碗形矢高（×H×2，0 = 平盘）
rho    = 'lin'    # 环律：'lin' | 'area' | 'log'
gap    = 'vol'    # 间隙律：'vol'=守恒锁（由环律反解）| 'free'=自由指数 pf
pf     = 1.0      # 仅 gap='free' 时生效：h ∝ (r0/r)^pf

SCALE      = 100.0   # 输出整体放大（Rhino 单位；1 单位半径 → 100）
MAKE_MESH  = True    # 是否生成上下两片网格曲面（False 则只画曲线，跑得更快）
MESH_NI    = 6       # 每环径向细分（总行数 = NR*MESH_NI）
MESH_NJ    = 180     # 周向分段
DRAW_SEC   = True    # 画 θ=0 与 θ=π 两条子午截面
DRAW_RIDGE = True    # 画脊线（Ψ 整数）
DRAW_SEAM  = True    # 画谷线（Ψ 半整数，m=1 时是两盘的相切线）
# =================================================================================


# ---------------- 环律：ρ(r)、反函数、导数 ----------------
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


# ---------------- 间隙律 ----------------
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
    return NR * rho_of(rho, r) - arm * th / (2.0 * math.pi)


def g_up(r, th):
    return 0.5 * H * h_n(r) * (1.0 + mod * math.cos(2.0 * math.pi * psi(r, th)))


def g_dn(r, th):
    return 0.5 * H * h_n(r) * (1.0 + mod * math.cos(2.0 * math.pi * (psi(r, th) + dphi)))


def z_up(r, th):
    return zmid(r) + g_up(r, th)


def z_dn(r, th):
    return zmid(r) - g_dn(r, th)


def cot_beta(r):
    return arm / (2.0 * math.pi * NR * r * drho(rho, r))


def beta_deg(r):
    return math.degrees(math.atan2(1.0, cot_beta(r))) if arm else 90.0


# ---------------- 造点 ----------------
def pt(r, th, z):
    return (r * math.cos(th) * SCALE, r * math.sin(th) * SCALE, z * SCALE)


def section(th):
    """一条子午截面：返回 (上曲线点列, 下曲线点列)"""
    n = max(180, NR * 36)
    up, dn = [], []
    for i in range(n + 1):
        r = r_inv(rho, i / float(n))
        up.append(pt(r, th, z_up(r, th)))
        dn.append(pt(r, th, z_dn(r, th)))
    return up, dn


def ridges(half, n=240):
    """脊线（half=False，Ψ 整数）/ 谷线（half=True，Ψ 半整数）"""
    out = []
    lim = NR + arm + 2
    for m in range(-arm, lim + 1):
        pts = []
        for s in range(n + 1):
            th = 2.0 * math.pi * s / n
            u = (m + (0.5 if half else 0.0) + arm * th / (2.0 * math.pi)) / NR
            if u < -1e-9 or u > 1.0 + 1e-9:
                if len(pts) > 1:
                    out.append(pts)
                pts = []
                continue
            r = r_inv(rho, u)
            pts.append(pt(r, th, z_up(r, th) + 0.004))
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
            th = 2.0 * math.pi * j / nj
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
                rs.ObjectColor(a, (138, 90, 32))
                rs.ObjectName(a, u'上盘_%s' % name)
            if b:
                rs.ObjectColor(b, (168, 83, 42))
                rs.ObjectName(b, u'下盘_%s' % name)

    if DRAW_RIDGE:
        for pts in ridges(False):
            o = rs.AddInterpCurve(pts)
            if o:
                rs.ObjectColor(o, (18, 58, 107))
                rs.ObjectName(o, u'脊线(Ψ=整数)')

    if DRAW_SEAM:
        for pts in ridges(True):
            o = rs.AddInterpCurve(pts)
            if o:
                rs.ObjectColor(o, (158, 43, 37))
                rs.ObjectName(o, u'谷线(Ψ=半整数·相切线)')

    rs.EnableRedraw(True)
    rs.ZoomExtents()

    # ---------------- 自检 ----------------
    h0, h1 = H * h_n(r0), H * h_n(1.0)
    gap_max = h0 * (1.0 + mod)
    gap_min = h0 * abs(1.0 - mod) if dphi == 0 else h0
    vol = 0.0
    S = 600
    for i in range(S):
        r = r_inv(rho, (i + 0.5) / S)
        drd = 1.0 / drho(rho, r)
        vol += 2.0 * math.pi * r * (H * h_n(r)) * drd / S

    print(u'── 32 号 · CGD 三元生成式 ──')
    print(u'环律 %s ｜ 间隙律 %s' % (rho, u'守恒锁' if gap == 'vol' else u'自由 p=%.2f' % pf))
    print(u'盘心:外缘 间隙 = %.2f : 1   (%.4f → %.4f)' % (h0 / h1, h0, h1))
    print(u'波纹角 β = %.1f° (r0) → %.1f° (r=1)%s'
          % (beta_deg(r0), beta_deg(1.0), u'  恒定＝自相似' if rho == 'log' else u'  随 r 变'))
    print(u'相邻脊线间距比 = ×%.3f / 环' % math.pow(1.0 / r0, 1.0 / max(1, NR)))
    print(u'通道 峰/谷 = %.4f / %.4f %s'
          % (gap_max, gap_min, u'（m=1 且 Δφ=0：谷处相切）' if (mod >= 0.999 and dphi == 0) else u''))
    print(u'Δφ=%.2f ⇒ %s' % (dphi, u'通道处处等距' if dphi == 0.5 else u'通道随相位脉动'))
    if mod >= 0.999 and dphi == 0 and arm:
        print(u'相切腔数 ≈ NR×N_arm = %d' % (NR * arm))
    print(u'通道总容积 = %.4f' % vol)
    print(u'每环容积  = %.4f  （离散度应 ≈0，真实偏差见网页第三节）' % (vol / NR))
    print(u'角动量预言 ω(r)/ω(r0) = (r0/r)² ：1 : 0.250 : 0.111 : 0.063 : 0.040')


main()
