# -*- coding: utf-8 -*-
"""
末段抖振：为什么椭圆在 v=0 附近「抓不住」（§18.7 复核脚本）

判据：控制有效性 g(p) = |dV/dv| / |grad V|
  本系统 ẋ=v、v̇=u（单通道），所以「梯度与控制方向的正交程度」= 这一点的控制能不能改 V。
  g→0 ⇒ 需要 |u|→∞ ⇒ 在饱和下只能靠漂移穿过 ⇒ 来回切换（抖振）。

关键解析结果（V = r/R(φ) 的 Minkowski 泛函，φ 从原点量）：
  dV/dv = cosφ/R + R'·sinφ/R²
  grad V 的模 = sqrt(1+(R'/R)²)/R
  ⇒ g(φ) = |cosφ + ρ·sinφ| / sqrt(1+ρ²)，  ρ ≡ R'/R
  ⇒ g = 0  ⇔  tanφ = −1/ρ
  对「轴对齐」的椭圆：ρ(90°)=0 ⇒ φ=90°/270° 处 g 恒为 0（两个顶点，切线平行于控制方向）。
"""
import math

LA, LB = 8.0, 2.4
UMIN, UMAX = -8.0, 2.4


# ── 形状 ──────────────────────────────────────────────────────
def egg_pts(k, b, c, th_deg, dv, n=12000):
    mu = 4 * k / (b * b)
    th = math.radians(th_deg)
    o = []
    for i in range(n + 1):
        t = math.pi * (1 - math.cos(math.pi * i / n))
        r = (2 / b) / (1 + math.sqrt(max(1 - mu * math.cos(t), 0)))
        u = t - th
        o.append((dv + c * r * math.sin(u), -r * math.cos(u)))
    return o


def ell_pts(A, B, x0, n=12000):
    return [(A * math.cos(2 * math.pi * i / n), x0 + B * math.sin(2 * math.pi * i / n))
            for i in range(n)]


def star(pts, bins=1024):
    """把形状转成「以原点为中心」的极坐标半径表；返回 None 表示原点不在内部/非星形"""
    R = [0.0] * bins
    for v, x in pts:
        r = math.hypot(v, x)
        if r < 1e-12:
            continue
        i = int((math.atan2(x, v) % (2 * math.pi)) / (2 * math.pi) * bins) % bins
        R[i] = max(R[i], r)
    for i in range(bins):
        if R[i] == 0.0:
            return None
    return R


def Rf(R, phi):
    B = len(R)
    idx = (phi % (2 * math.pi)) / (2 * math.pi) * B
    i0 = int(idx) % B
    i1 = (i0 + 1) % B
    w = idx - int(idx)
    return R[i0] * (1 - w) + R[i1] * w


def rho_of(R, phi, h=1e-4):
    """ρ = R'/R"""
    r = Rf(R, phi)
    Rp = (Rf(R, phi + h) - Rf(R, phi - h)) / (2 * h)
    return Rp / r


def g_of(R, phi):
    rho = rho_of(R, phi)
    return abs(math.cos(phi) + rho * math.sin(phi)) / math.sqrt(1 + rho * rho)


def Vof(R, v, x):
    r = math.hypot(v, x)
    if r < 1e-15:
        return 0.0
    return r / Rf(R, math.atan2(x, v) % (2 * math.pi))


def dVdv(R, v, x, h=2e-3):
    return (Vof(R, v + h, x) - Vof(R, v - h, x)) / (2 * h)


def area2(R, n=4096):
    s = 0.0
    for i in range(n):
        p = 2 * math.pi * i / n
        s += 0.5 * Rf(R, p) ** 2 * (2 * math.pi / n)
    return s


# ── 1. 控制有效性谱 ───────────────────────────────────────────
def g_spectrum(name, R, n=720):
    gs = [(g_of(R, 2 * math.pi * i / n), 2 * math.pi * i / n) for i in range(n)]
    gmin = min(gs)
    blind = [p for g, p in gs if g < 0.10]
    q05 = sorted(g for g, _ in gs)[int(0.05 * n)]
    print("  %-8s min g=%.4f @φ=%.0f°   g(90°)=%.3f   g(270°)=%.3f   g<0.10 占 %.0f%%"
          % (name, gmin[0], math.degrees(gmin[1]),
             g_of(R, math.pi / 2), g_of(R, 3 * math.pi / 2), 100 * len(blind) / n))
    return gmin, len(blind) / n


def main():
    print("=" * 74)
    print("一、控制有效性 g(φ)=|cosφ+ρsinφ|/sqrt(1+ρ²)   （0=控制对该处无效）")
    print("=" * 74)
    Re = star(egg_pts(0.3343, 1.1564, 1.900, 106.4, 0.5435))
    Rl = star(ell_pts(2.0856, 0.8800, 0.1200))
    print("  星形化：蛋形 %s，椭圆 %s  （None = 原点不在内部）"
          % ("OK" if Re else "FAIL", "OK" if Rl else "FAIL"))
    if not Re or not Rl:
        return
    print("  面积：蛋 %.4f   椭圆 %.4f" % (area2(Re), area2(Rl)))
    g_spectrum("蛋形", Re, 720)
    g_spectrum("椭圆", Rl, 720)

    print()
    print("  椭圆在 v=0 两侧的近轴行为（解析：ρ(90°)=0 ⇒ g≡0 于整条 v=0 线）：")
    for x in (0.20, 0.50, 0.80, 0.98):
        v = 1e-3
        print("    (v=1e-3, x=%.2f)  g_ell=%.5f" % (x, g_of(Rl, math.atan2(x, v))))
    print("  蛋形同一摞点：")
    for x in (0.20, 0.50, 0.80):
        v = 1e-3
        print("    (v=1e-3, x=%.2f)  g_egg=%.4f" % (x, g_of(Re, math.atan2(x, v))))

    # 盲带「面积」：g<0.1 的集合测度（网格法）
    print()
    print("=" * 74)
    print("二、盲区测度：g<0.1 的点在形状内部占多大面积")
    print("=" * 74)
    for name, R in (("蛋形", Re), ("椭圆", Rl)):
        N = 320
        cnt = tot = 0
        vmax = max(Rf(R, 2 * math.pi * i / 720) for i in range(720))
        xmax = vmax
        for i in range(N):
            for j in range(N):
                v = -vmax + 2 * vmax * (i + .5) / N
                x = -xmax + 2 * xmax * (j + .5) / N
                if Vof(R, v, x) >= 0.97:
                    continue
                tot += 1
                if g_of(R, math.atan2(x, v) if abs(v) + abs(x) > 1e-9 else 0) < 0.10:
                    cnt += 1
        print("  %-6s 内域格点 %d，g<0.10 占 %.2f%%" % (name, tot, 100 * cnt / max(tot, 1)))

    # ── 3. 离散抖振仿真 ───────────────────────────────────────
    print()
    print("=" * 74)
    print("三、离散仿真（单通道 CLF + 饱和 + 50Hz + 测量噪声 σ=5e-3）")
    print("  律： u = clamp( -λ·V·Vv/(Vv²+ε²), UMIN, UMAX )")
    print("=" * 74)

    def sim(R, lam=2.0, eps=2e-2, dt=2e-3, Tc=0.02, Tmax=20.0, sig=5e-3,
            v0=1.60, x0=0.55, vend=0.02, seed=7):
        st = seed
        def rnd():
            nonlocal st
            st = (1103515245 * st + 12345) % (2 ** 31)
            return st / 2 ** 31 - 0.5
        v, x = v0, x0
        t = 0.0
        u_prev = 0.0
        tv = 0.0
        flips = 0
        us = []
        lat = []
        while t < Tmax:
            vm, xm = v + sig * rnd(), x + sig * rnd()
            V = Vof(R, vm, xm)
            if V < vend:
                break
            Vv = dVdv(R, vm, xm)
            u = -lam * V * Vv / (Vv * Vv + eps * eps)
            u = UMIN if u < UMIN else (UMAX if u > UMAX else u)
            if us and (u > 0) != (us[-1] > 0) and abs(u - u_prev) > 0.5:
                flips += 1
            tv += abs(u - u_prev)
            us.append(u)
            u_prev = u
            if V < 0.25:
                lat.append(x)
            # 状态推进
            n = int(round(Tc / dt))
            for _ in range(n):
                v += u * dt
                x += v * dt
                if v < -12:
                    v = -12
            t += Tc
        return t, tv, flips, (max(lat) - min(lat)) if len(lat) > 1 else 0.0

    print("  %-6s %8s %8s %8s %10s" % ("形状", "收敛t(s)", "TV(u)", "翻转次", "末段横向摆幅"))
    for name, R in (("蛋形", Re), ("椭圆", Rl)):
        ts, tvs, fl, la = [], [], [], []
        for s in (7, 23, 91, 137, 251):
            t, tv, f, l = sim(R, seed=s)
            ts.append(t); tvs.append(tv); fl.append(f); la.append(l)
        n = len(ts)
        print("  %-6s %8.2f %8.2f %8.1f %10.4f"
              % (name, sum(ts) / n, sum(tvs) / n, sum(fl) / n, sum(la) / n))

    # 椭圆对照：把 ε 调到极小（"不怕抖"的理想实现）看是否救得回来
    print()
    print("  敏感性：ε（防抖项）对椭圆的影响")
    for eps in (5e-2, 2e-2, 5e-3):
        t, tv, f, l = sim(Rl, eps=eps)
        print("    ε=%.0e  收敛 t=%.2fs  TV=%.1f  翻转=%.0f  横向摆幅=%.3f" % (eps, t, tv, f, l))
    print("  蛋形同扫：")
    for eps in (5e-2, 2e-2, 5e-3):
        t, tv, f, l = sim(Re, eps=eps)
        print("    ε=%.0e  收敛 t=%.2fs  TV=%.1f  翻转=%.0f  横向摆幅=%.3f" % (eps, t, tv, f, l))


if __name__ == "__main__":
    main()
