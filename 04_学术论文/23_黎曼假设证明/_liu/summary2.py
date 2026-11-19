# -*- coding: utf-8 -*-
"""轻量版：DH 临界线前若干零点 + 折叠统计"""
import json, os, math
import mpmath as mp
mp.mp.dps = 18
HERE = os.path.dirname(os.path.abspath(__file__))

def chi(n):
    return {1: mp.mpc(1), 2: mp.mpc(0, 1), 3: mp.mpc(0, -1), 4: mp.mpc(-1)}.get(n % 5, mp.mpc(0))
def L(s, conj=False):
    tot = mp.mpc(0)
    for a in range(1, 5):
        c = chi(a)
        tot += (mp.conj(c) if conj else c) * mp.zeta(s, mp.mpf(a) / 5)
    return mp.power(5, -s) * tot
alpha = (mp.sqrt(10 - 2 * mp.sqrt(5)) - 2) / (mp.sqrt(5) - 1)
def f(s):
    return (1 - 1j * alpha) / 2 * L(s) + (1 + 1j * alpha) / 2 * L(s, conj=True)

zs = []
t = 0.1
dt = 0.05
best = None
TEND = 62.0
while t < TEND:
    v = abs(f(mp.mpc(mp.mpf(1) / 2, t)))
    if v < 0.12:
        z = mp.mpc(mp.mpf(1) / 2, t)
        for _ in range(28):
            d = (f(z + mp.mpf('1e-10')) - f(z - mp.mpf('1e-10'))) / mp.mpf('2e-10')
            step = f(z) / d
            z = z - step
            if abs(step) < mp.mpf('1e-16'):
                break
        if abs(f(z)) < mp.mpf('1e-12'):
            if not zs or abs(z.imag - zs[-1][1]) > 1e-3:
                zs.append([float(z.real), float(z.imag)])
                print("  %.6f + %.6fi" % (zs[-1][0], zs[-1][1]), flush=True)
    t += dt

# 折叠统计
zeros = json.load(open(os.path.join(HERE, '..', '_web_zeros.json'), encoding='utf-8'))
TWO_PI = 2 * math.pi
per = {}
for z in zeros:
    k = int(z // TWO_PI)
    per[k] = per.get(k, 0) + 1
vals = sorted(per.values())
last = [z for z in zeros if z > zeros[-1] - TWO_PI]
print("\nwindows", len(per), "per-window min/med/max", vals[0], vals[len(vals)//2], vals[-1])
print("last window", [round(z, 3) for z in last])
print("turns", round(zeros[-1] / TWO_PI, 2))

json.dump({"online": zs,
           "offline": [0.808517182457, 85.699348485378],
           "mirror": [0.191482817543, 85.699348485378],
           "fold_windows": len(per), "fold_max": vals[-1],
           "last_window": last},
          open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8"), indent=1)
print("saved")
