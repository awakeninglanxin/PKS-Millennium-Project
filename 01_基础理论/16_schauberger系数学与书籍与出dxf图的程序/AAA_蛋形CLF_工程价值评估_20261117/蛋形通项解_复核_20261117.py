# -*- coding: utf-8 -*-
"""蛋形内切透镜 · 通项解复核（2026-11-17）
对应页面 §15.9。核心：b 不再搜索，由二次不等式正根闭式给出。
  ρ ≡ 1/b，g(t) = 2/(1+√(1−μcos t))
  v = dv + c·ρ·g(t)·sin(t−θ)，x = −ρ·g(t)·cos(t−θ)
  上界 x ≤ LX − v²/(2a)  ⇒  Aρ² + Buρ + Cu ≤ 0
      A = c²g²sin²u, Bu = 2c·dv·g sin u − 2a·g cos u, Cu = dv² − 2a·LX
  下界 x ≥ −LX + v²/(2b) ⇒  Aρ² + Blρ + Cl ≤ 0
      Bl = 2c·dv·g sin u + 2b·g cos u, Cl = dv² − 2b·LX
  ρ_max = min_t 正根 ⇒ b_min = 1/ρ_max；面积 A = c·ρ²·S(μ)，S(μ)=2∫dt/(1+√(1−μcos t))²
用法：python 蛋形通项解_复核_20261117.py
"""
import math

LA, LB, LX = 8.0, 2.4, 1.0
VS = math.sqrt(4 * LX * LA * LB / (LA + LB))
AREA_LENS = 4 * LX * VS - (VS ** 3 / 3) * (1 / LA + 1 / LB)


def grid(mu, n):
    ts, gs = [], []
    for i in range(n):
        t = math.pi * (1 - math.cos(math.pi * i / n))      # 两端加密（t→0 是尖点）
        ts.append(t)
        gs.append(2.0 / (1.0 + math.sqrt(max(1 - mu * math.cos(t), 0.0))))
    return ts, gs


def rho_max(c, th, dv, ts, gs, n):
    best = 1e18
    c2 = c * c
    for i in range(n):
        u = ts[i] - th
        sg = gs[i] * math.sin(u)
        cg = gs[i] * math.cos(u)
        A = c2 * sg * sg
        for B, C in ((2 * c * dv * sg - 2 * LA * cg, dv * dv - 2 * LA * LX),
                     (2 * c * dv * sg + 2 * LB * cg, dv * dv - 2 * LB * LX)):
            d = B * B - 4 * A * C
            if d < 0:
                continue
            if A < 1e-13:
                if B <= 0:
                    continue
                r = -C / B
            else:
                r = 2 * C / (-B - math.sqrt(d))
                if r <= 0:
                    r = (-B + math.sqrt(d)) / (2 * A)
            if 0 < r < best:
                best = r
    return best


def S_shape(mu, n=40000):
    h = 2 * math.pi / n
    return 2 * sum(1.0 / (1.0 + math.sqrt(max(1 - mu * math.cos((i + .5) * h), 0))) ** 2
                   for i in range(n)) * h


def fit(mu, c, th, dv, ts, gs, n, Smu):
    r = rho_max(c, th, dv, ts, gs, n)
    return None if not (0 < r < 1e15) else (c * r * r * Smu, 1 / r)


def solve(mu=1.0, n=720, seeds=((1.92, 107, 0.54), (1.60, 100, 0.45), (2.10, 112, 0.58))):
    ts, gs = grid(mu, n)
    Smu = S_shape(mu)
    best = (-1, None)
    for c0, t0, d0 in seeds:
        p = [c0, math.radians(t0), d0]
        cur = fit(mu, *p, ts, gs, n, Smu)
        if not cur:
            continue
        ar, b = cur
        st = [0.06, math.radians(1.8), 0.025]
        for _ in range(12):
            moved, guard = True, 0
            while moved and guard < 90:
                guard += 1
                moved = False
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        for k in (-1, 0, 1):
                            if not (i or j or k):
                                continue
                            q = [p[0] + i * st[0], p[1] + j * st[1], p[2] + k * st[2]]
                            if not (0.35 < q[0] < 4.2):
                                continue
                            got = fit(mu, *q, ts, gs, n, Smu)
                            if got and got[0] > ar + 1e-11:
                                ar, b = got
                                p = q
                                moved = True
            st = [s * 0.5 for s in st]
        if ar > best[0]:
            best = (ar, (p[0], math.degrees(p[1]), p[2], b))
    return best


def dense_ok(b, c, th_deg, dv, mu=1.0, n=40000):
    th = math.radians(th_deg)
    worst = -1e9
    for i in range(n + 1):
        t = math.pi * (1 - math.cos(math.pi * i / n))
        r = (2 / b) / (1 + math.sqrt(max(1 - mu * math.cos(t), 0.0)))
        u = t - th
        v, x = dv + c * r * math.sin(u), -r * math.cos(u)
        worst = max(worst, x - (LX - v * v / (2 * LA)), (-LX + v * v / (2 * LB)) - x)
    return worst


if __name__ == "__main__":
    print("S(1) = %.6f　透镜面积 = %.6f　v* = %.4f" % (S_shape(1.0), AREA_LENS, VS))
    for mu in (0.96, 0.98, 0.99, 1.0):
        ar, (c, th, dv, b) = solve(mu)
        print("μ=%.2f → %.4f (%.2f%%)　c=%.4f θ=%.2f° dv=%.4f b=%.5f k=%.5f"
              % (mu, ar, 100 * ar / AREA_LENS, c, th, dv, b, b * b / 4))
    ar, (c, th, dv, b) = solve(1.0)
    print("稠密 4 万点复核：最大越界 %+.2e（<0 为内切）" % dense_ok(b, c, th, dv))

# ─────────────────────────────────────────────────────────────
# 附：θ*（最优方位角）的通项 —— 页面 §15.10
#   s = (a−b)/(a+b) 是透镜的归一化不对称度（= 透镜尖的 x 坐标），
#   θ* ≈ arccos(−0.44·s)。a=b ⇒ θ*=90°（严格）；a>b ⇒ θ*>90°；a<b ⇒ θ*<90°。
#   临界（μ=1）与非临界（μ<1）可合并同一条：两支 |θ 差| 中位 <1°，最大 4.4°。
# ─────────────────────────────────────────────────────────────
import math as _m


def s_of(a, b):
    return (a - b) / (a + b)


def theta_star_est(a, b, k=0.4436):
    return _m.degrees(_m.acos(max(-1.0, min(1.0, -k * s_of(a, b)))))


def double_check():
    for a, b in ((4, 4), (8, 2.4), (2, 2.4), (1.2, 12)):
        print("(a=%g,b=%g)  s=%+.3f  θ*≈%.1f°" % (a, b, s_of(a, b), theta_star_est(a, b)))

# ─────────────────────────────────────────────────────────────
# 附：θ*（最优方位角）的通项 —— 页面 §15.10
#   s = (a−b)/(a+b) 是透镜的归一化不对称度（= 透镜尖的 x 坐标），
#   θ* ≈ arccos(−0.44·s)。a=b ⇒ θ*=90°（严格）；a>b ⇒ θ*>90°；a<b ⇒ θ*<90°。
#   临界（μ=1）与非临界（μ<1）可合并同一条：两支 |θ 差| 中位 <1°，最大 4.4°。
# ─────────────────────────────────────────────────────────────
import math as _m


def s_of(a, b):
    return (a - b) / (a + b)


def theta_star_est(a, b, k=0.4436):
    return _m.degrees(_m.acos(max(-1.0, min(1.0, -k * s_of(a, b)))))


def double_check():
    for a, b in ((4, 4), (8, 2.4), (2, 2.4), (1.2, 12)):
        print("(a=%g,b=%g)  s=%+.3f  θ*≈%.1f°" % (a, b, s_of(a, b), theta_star_est(a, b)))
