# -*- coding: utf-8 -*-
"""定点搜索：t 在 84~88 之间、σ 在 0.74~0.88 之间的 DH 零点（文献报过一个 ≈0.8085+85.6993i）"""
import json, os
import mpmath as mp
mp.mp.dps = 20
HERE = os.path.dirname(os.path.abspath(__file__))

def chi(n):
    return {1: mp.mpc(1), 2: mp.mpc(0, 1), 3: mp.mpc(0, -1), 4: mp.mpc(-1)}.get(n % 5, mp.mpc(0))

def L(s, conj=False):
    tot = mp.mpc(0)
    for a in range(1, 5):
        c = chi(a)
        if conj:
            c = mp.conj(c)
        tot += c * mp.zeta(s, mp.mpf(a) / 5)
    return mp.power(5, -s) * tot

alpha = (mp.sqrt(10 - 2 * mp.sqrt(5)) - 2) / (mp.sqrt(5) - 1)
def f(s):
    return (1 - 1j * alpha) / 2 * L(s) + (1 + 1j * alpha) / 2 * L(s, conj=True)

SMIN, SMAX, DS = 0.74, 0.88, 0.01
TMIN, TMAX, DT = 84.0, 88.0, 0.02
ss = [SMIN + i * DS for i in range(int(round((SMAX - SMIN) / DS)) + 1)]
tt = [TMIN + j * DT for j in range(int(round((TMAX - TMIN) / DT)) + 1)]
print("grid", len(ss), "x", len(tt), flush=True)

M = [[abs(f(mp.mpc(x, y))) for y in tt] for x in ss]
print("grid done", flush=True)

cand = []
for i in range(1, len(ss) - 1):
    for j in range(1, len(tt) - 1):
        v = M[i][j]
        if v < 5e-2:
            ok = True
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if (di or dj) and M[i + di][j + dj] < v:
                        ok = False
            if ok:
                cand.append((ss[i], tt[j]))
print("candidates", cand, flush=True)

out = []
for (x, y) in cand:
    z = mp.mpc(x, y)
    for _ in range(60):
        d = (f(z + mp.mpf('1e-12')) - f(z - mp.mpf('1e-12'))) / mp.mpf('2e-12')
        step = f(z) / d
        z = z - step
        if abs(step) < mp.mpf('1e-20'):
            break
    print("  refined %.12f + %.12fi  |f|=%.3e" % (float(z.real), float(z.imag), float(abs(f(z)))), flush=True)
    if abs(f(z)) < mp.mpf('1e-15'):
        out.append([float(z.real), float(z.imag)])

with open(os.path.join(HERE, "dh_fixed.json"), "w", encoding="utf-8") as fh:
    json.dump({"zeros": out}, fh, indent=1)
print("saved", len(out))
