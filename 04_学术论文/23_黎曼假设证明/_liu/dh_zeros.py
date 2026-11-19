# -*- coding: utf-8 -*-
"""
Davenport-Heilbronn 函数 f(s) 的零点计算（自算，不引二手）
f(s) = (1-i a)/2 * L(s,chi) + (1+i a)/2 * L(s,chibar)
chi mod 5, chi(2)=i ; a = (sqrt(10-2sqrt5)-2)/(sqrt5-1)
"""
import json, sys, os
import mpmath as mp

mp.mp.dps = 25

def chi(n):
    r = n % 5
    return {1: mp.mpc(1), 2: mp.mpc(0, 1), 3: mp.mpc(0, -1), 4: mp.mpc(-1)}.get(r, mp.mpc(0))

def L(s, conj=False):
    """Dirichlet L mod 5 via Hurwitz zeta: L(s,chi) = 5^-s sum_a chi(a) zeta(s,a/5)"""
    tot = mp.mpc(0)
    for a in range(1, 5):
        c = chi(a)
        if c == 0:
            continue
        if conj:
            c = mp.conj(c)
        tot += c * mp.zeta(s, mp.mpf(a) / 5)
    return mp.power(5, -s) * tot

sqrt5 = mp.sqrt(5)
sqrt10m2s5 = mp.sqrt(10 - 2 * sqrt5)
alpha = (sqrt10m2s5 - 2) / (sqrt5 - 1)

def f(s):
    return (1 - 1j * alpha) / 2 * L(s) + (1 + 1j * alpha) / 2 * L(s, conj=True)

def g(s):
    return mp.power(mp.pi / 5, -s / 2) * mp.gamma((s + 1) / 2) * f(s)

def fv(x, y):
    """fast float-ish evaluation returning complex"""
    return complex(f(mp.mpc(x, y)))

# ---------- 0. 函数方程自检 ----------
print("alpha =", mp.nstr(alpha, 15))
for s in [mp.mpc(0.3, 7.1), mp.mpc(0.75, 23.4), mp.mpc(0.5, 85.7)]:
    a1, a2 = g(s), g(1 - s)
    print("  FE check s=%s  |g(s)-g(1-s)| = %s" % (mp.nstr(s, 6), mp.nstr(abs(a1 - a2), 5)))

# ---------- 1. 临界线上的零点 ----------
def on_line_zeros(tmax=110.0, dt=0.05):
    ts = []
    prev = None
    grid = []
    t = 0.05
    while t < tmax:
        grid.append(t)
        t += dt
    vals = []
    for t in grid:
        vals.append(f(mp.mpc(mp.mpf(1) / 2, t)))
    out = []
    for i in range(len(grid) - 2):
        v0, v1, v2 = vals[i], vals[i + 1], vals[i + 2]
        # sign change of Im around a minimum of |f| -> refine by Newton on complex
        if abs(v1) < abs(v0) and abs(v1) < abs(v2):
            z = mp.mpc(mp.mpf(1) / 2, grid[i + 1])
            try:
                for _ in range(60):
                    d = (f(z + mp.mpf('1e-12')) - f(z - mp.mpf('1e-12'))) / mp.mpf('2e-12')
                    step = f(z) / d
                    z = z - step
                    if abs(step) < mp.mpf('1e-22'):
                        break
            except ZeroDivisionError:
                continue
            if abs(f(z)) < mp.mpf('1e-18') and abs(z.imag) < tmax:
                out.append([float(z.real), float(z.imag)])
    return out

# ---------- 2. 平面零点搜索（找离线零点） ----------
def plane_zeros(smin=0.05, smax=0.98, tmin=0.05, tmax=130.0, ds=0.02, dt=0.1):
    ss = []
    x = smin
    while x <= smax:
        ss.append(x)
        x += ds
    tt = []
    y = tmin
    while y <= tmax:
        tt.append(y)
        y += dt
    M = [[abs(fv(x, y)) for y in tt] for x in ss]
    cand = []
    for i in range(1, len(ss) - 1):
        for j in range(1, len(tt) - 1):
            v = M[i][j]
            if v < 1e-2:
                ok = True
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        if (di or dj) and M[i + di][j + dj] < v:
                            ok = False
                if ok:
                    cand.append((ss[i], tt[j]))
    out = []
    for (x, y) in cand:
        z = mp.mpc(x, y)
        try:
            for _ in range(80):
                d = (f(z + mp.mpf('1e-13')) - f(z - mp.mpf('1e-13'))) / mp.mpf('2e-13')
                step = f(z) / d
                z = z - step
                if abs(step) < mp.mpf('1e-23'):
                    break
        except ZeroDivisionError:
            continue
        if abs(f(z)) < mp.mpf('1e-17') and tmin < z.imag < tmax and smin < z.real < smax:
            out.append([float(z.real), float(z.imag)])
    # dedupe
    ded = []
    for p in sorted(out, key=lambda q: q[1]):
        if not any(abs(p[0] - q[0]) < 1e-4 and abs(p[1] - q[1]) < 1e-4 for q in ded):
            ded.append(p)
    return ded

print("scanning critical line ...")
ON = on_line_zeros(110.0)
print("  found", len(ON))
print("scanning plane ...")
OFF = plane_zeros()
print("  found", len(OFF))

res = {"alpha": float(alpha), "on": ON, "plane": OFF}
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "dh_zeros.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)

print("\n--- critical-line zeros (first 12) ---")
for p in ON[:12]:
    print("   %.1f + %.8fi" % (p[0], p[1]))
print("\n--- plane zeros, sorted by t (first 24) ---")
for p in OFF[:24]:
    print("   %.6f + %.6fi   |sigma-1/2| = %.6f" % (p[0], p[1], abs(p[0] - 0.5)))
