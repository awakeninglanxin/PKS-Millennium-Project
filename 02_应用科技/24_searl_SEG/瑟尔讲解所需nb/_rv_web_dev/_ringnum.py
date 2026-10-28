# -*- coding: utf-8 -*-
T = {"a^-1=137.036": 137.035999084, "a^-1(mZ)=127.95": 127.95,
     "100": 100.0, "200": 200.0, "137.5": 137.5, "150": 150.0}
hits = {k: [] for k in T}
tot = 0
for p in range(2, 9):
    for g in range(1, 9):
        n = (p ** (g + 1) - 1) // (p - 1)
        for k in range(-3, 4):
            v = n / 10 ** k
            tot += 1
            for name, t in T.items():
                if abs(v / t - 1) <= 0.002:
                    hits[name].append((p, g, n, k, round(v, 4), (v / t - 1) * 100))
print(f"候选个数（p=2..8, g=1..8, 除以10^k, k=-3..3）：{tot}")
for name in T:
    print(f"\n{name}  ±0.2pct 命中 {len(hits[name])} 个：")
    for p, g, n, k, v, e in hits[name]:
        print(f"   p={p} g={g}  N={n}  /10^{k} = {v:.4f}  ({e:+.3f}pct)")
