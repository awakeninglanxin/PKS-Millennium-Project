# -*- coding: utf-8 -*-
"""
末段抖振 第三轮（定稿）：§18.7 复核脚本

结论要报的那个数：**末段通道上的控制增益 g₀ ≡ |∂V/∂v|/|∇V| 在 v→0 时的极限**
  · 轴对齐椭圆：g₀ ≡ 0（顶点就在 v 轴上，∂V/∂v 恒等于 0）
  · 蛋形（θ*=106.4°，斜置）：g₀ > 0

修了两处口径：
  ① R(φ) 表做滑动平均（否则尖点附近 R' 抖动，盲弧统计变成碎点）
  ② 初态改为「沿 φ=50°、各自 V=0.85」⇒ 同一相对起点，避免某个形状起点在外部
"""
import math

LA, LB = 8.0, 2.4
UMIN, UMAX = -8.0, 2.4


def egg_pts(k, b, c, th_deg, dv, n=16000):
    mu = 4 * k / (b * b)
    th = math.radians(th_deg)
    o = []
    for i in range(n + 1):
        t = math.pi * (1 - math.cos(math.pi * i / n))
        r = (2 / b) / (1 + math.sqrt(max(1 - mu * math.cos(t), 0)))
        u = t - th
        o.append((dv + c * r * math.sin(u), -r * math.cos(u)))
    return o


def ell_pts(A, B, x0, rot_deg=0.0, n=16000):
    cr, sr = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    return [(cr * (A * math.cos(2 * math.pi * i / n)) - sr * (B * math.sin(2 * math.pi * i / n)),
             x0 + sr * (A * math.cos(2 * math.pi * i / n)) + cr * (B * math.sin(2 * math.pi * i / n)))
            for i in range(n)]


def star(pts, bins=2048, smooth=9):
    R = [0.0] * bins
    for v, x in pts:
        r = math.hypot(v, x)
        if r < 1e-12:
            continue
        i = int((math.atan2(x, v) % (2 * math.pi)) / (2 * math.pi) * bins) % bins
        R[i] = max(R[i], r)
    if any(r == 0.0 for r in R):
        return None
    h = smooth // 2
    S = [sum(R[(i + k) % bins] for k in range(-h, h + 1)) / smooth for i in range(bins)]
    return S


def Rf(R, phi):
    B = len(R)
    idx = (phi % (2 * math.pi)) / (2 * math.pi) * B
    i0 = int(idx) % B
    i1 = (i0 + 1) % B
    w = idx - int(idx)
    return R[i0] * (1 - w) + R[i1] * w


def rho_of(R, phi, h=2e-3):
    return (Rf(R, phi + h) - Rf(R, phi - h)) / (2 * h) / Rf(R, phi)


def g_of(R, phi):
    rho = rho_of(R, phi)
    return abs(math.cos(phi) + rho * math.sin(phi)) / math.sqrt(1 + rho * rho)


def g_at(R, v, x):
    return g_of(R, math.atan2(x, v) % (2 * math.pi))


def Vof(R, v, x):
    r = math.hypot(v, x)
    if r < 1e-15:
        return 0.0
    return r / Rf(R, math.atan2(x, v) % (2 * math.pi))


def dVdv(R, v, x, h=1e-3):
    return (Vof(R, v + h, x) - Vof(R, v - h, x)) / (2 * h)


def dVdx(R, v, x, h=1e-3):
    return (Vof(R, v, x + h) - Vof(R, v, x - h)) / (2 * h)


def area2(R, n=4096):
    return 0.5 * sum(Rf(R, 2 * math.pi * i / n) ** 2 for i in range(n)) * (2 * math.pi / n)


def start_at(R, phi_deg, V0=0.85):
    r = V0 * Rf(R, math.radians(phi_deg))
    return r * math.cos(math.radians(phi_deg)), r * math.sin(math.radians(phi_deg))


def sim(R, lam=2.0, eps=2e-2, dt=2e-3, Tc=0.02, Tmax=25.0, sig=5e-3,
        phi0=50.0, V0=0.85, vend=0.02, seed=7):
    st = seed

    def rnd():
        nonlocal st
        st = (1103515245 * st + 12345) % (2 ** 31)
        return st / 2 ** 31 - 0.5

    v, x = start_at(R, phi0, V0)
    t, u_prev, tv, flips, vmin, vmax = 0.0, 0.0, 0.0, 0, 9.0, -9.0
    prevsign = 0
    while t < Tmax:
        vm, xm = v + sig * rnd(), x + sig * rnd()
        V = Vof(R, vm, xm)
        if V < vend:
            return t, tv, flips, (vmax - vmin), True
        Vv = dVdv(R, vm, xm)
        u = -lam * V * Vv / (Vv * Vv + eps * eps)
        u = UMIN if u < UMIN else (UMAX if u > UMAX else u)
        if V < 0.25:
            vmin, vmax = min(vmin, v), max(vmax, v)
            if prevsign and (u > 0) != (prevsign > 0) and abs(u - u_prev) > 0.5:
                flips += 1
            prevsign = u
        tv += abs(u - u_prev)
        u_prev = u
        for _ in range(int(round(Tc / dt))):
            v += u * dt
            x += v * dt
            if v < -12:
                v = -12
        t += Tc
    return t, tv, flips, (vmax - vmin), False


def fit_ell_rot(rot_deg):
    best = (0.0, None)
    cr, sr = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    for A in [1.40 + 0.05 * i for i in range(24)]:
        for B in [0.55 + 0.04 * j for j in range(22)]:
            for x0 in [-0.30 + 0.06 * k for k in range(11)]:
                ok = True
                for i in range(90):
                    a = 2 * math.pi * i / 90
                    u, w = A * math.cos(a), B * math.sin(a)
                    v, x = cr * u - sr * w, x0 + sr * u + cr * w
                    if x > 1 - v * v / (2 * LA) + 1e-9 or x < -1 + v * v / (2 * LB) - 1e-9:
                        ok = False
                        break
                if ok and math.pi * A * B > best[0]:
                    best = (math.pi * A * B, (A, B, x0))
    return best


def main():
    Re = star(egg_pts(0.3343, 1.1564, 1.900, 106.4, 0.5435))
    Ra = star(ell_pts(2.0856, 0.8800, 0.1200))
    ar, par = fit_ell_rot(15.0)
    Rb = star(ell_pts(par[0], par[1], par[2], 15.0))
    sc = math.sqrt(area2(Re) / area2(Ra))
    Rc = star(ell_pts(2.0856 * sc, 0.8800 * sc, 0.1200))
    cases = [("A 椭圆·轴对齐", Ra), ("B 椭圆·转15°", Rb),
             ("C 椭圆·同面积", Rc), ("D 蛋形·θ*=106°", Re)]

    print("=" * 92)
    print("一、末段通道的控制增益 g₀ = |∂V/∂v|/|∇V| 在 v→0⁺ 时的值（0 = 控制完全失效）")
    print("=" * 92)
    print("  %-16s %7s %9s %9s %9s %9s" % ("形状", "面积", "x=0.15", "x=0.30", "x=0.60", "x=0.90"))
    for nm, R in cases:
        row = []
        for x in (0.15, 0.30, 0.60, 0.90):
            row.append(g_at(R, 1e-6, x))
        print("  %-16s %7.4f %9.5f %9.5f %9.5f %9.5f" % (nm, area2(R), *row))

    print()
    print("  解析核对（椭圆，中心在原点、轴对齐）：")
    print("    V = √(v²/A² + x²/B²)，∂V/∂v = v/(A²V) ⇒  v=0 时恒等于 0，与 x 无关")
    for x in (0.30, 0.60):
        v = 1e-4
        V = math.hypot(v, x)
        print("      A=1 B=1 数值：v=1e-4,x=%.2f  ∂V/∂v=%.3e  |∇V|=%.3f  g=%.5f"
              % (x, v / (1 * V), 1.0, (v / V) / 1.0))

    print()
    print("=" * 92)
    print("二、仿真：同一相对起点（φ=50°、V=0.85）、λ=2、ε=2e-2、50Hz、σ=5e-3")
    print("=" * 92)
    print("  %-16s %9s %8s %9s %9s %8s" % ("形状", "收敛t(s)", "成功率", "TV(u)", "末段|v|摆动", "翻转次"))
    for nm, R in cases:
        ts, tvs, fl, vb, ok = [], [], [], [], 0
        for s in (7, 23, 91, 137, 251):
            t, tv, f, band, done = sim(R, seed=s)
            ts.append(t); tvs.append(tv); fl.append(f); vb.append(band)
            ok += 1 if done else 0
        n = len(ts)
        print("  %-16s %9.2f %6d/5 %9.1f %9.4f %8.1f"
              % (nm, sum(ts) / n, ok, sum(tvs) / n, sum(vb) / n, sum(fl) / n))

    print()
    print("=" * 92)
    print("三、B 的代价：旋转 15° 让椭圆离开盲区，要付多少面积")
    print("=" * 92)
    A0 = area2(Ra)
    vstar = math.sqrt(4 * LA * LB / (LA + LB))
    lens = 4 * vstar - vstar ** 3 / 3 * (1 / LA + 1 / LB)
    for rot in (0, 5, 10, 15, 20, 25):
        ar_, pr = fit_ell_rot(rot)
        print("  旋转 %2d°  最大内切椭圆 A=%.3f B=%.3f x0=%+.2f  面积 %.4f → 占透镜 %.2f%%"
              % (rot, pr[0], pr[1], pr[2], ar_, 100 * ar_ / lens))

    print()
    print("=" * 92)
    print("四、ε 敏感性（A vs D）")
    print("=" * 92)
    print("  %-16s %8s %9s %8s %9s" % ("形状", "ε", "收敛t(s)", "成功率", "TV(u)"))
    for nm, R in (cases[0], cases[3]):
        for eps in (5e-2, 2e-2, 1e-2, 5e-3):
            r = [sim(R, eps=eps, seed=s) for s in (7, 23, 91)]
            print("  %-16s %8.0e %9.2f %6d/3 %9.1f"
                  % (nm, eps, sum(x[0] for x in r) / 3,
                     sum(1 for x in r if x[4]), sum(x[1] for x in r) / 3))


if __name__ == "__main__":
    main()
