# -*- coding: utf-8 -*-
"""p=7 是否特殊：环数家族筛选 + q 上限判据"""
import math, itertools

ALPHA_INV = 137.035999084

def N(p, g):
    return (p ** (g + 1) - 1) // (p - 1)

print("=== 1. 环数 N(p,g) 命中 α⁻¹×10^k（相对误差 <1e-3）===")
hits = []
for p in range(2, 13):
    for g in range(1, 13):
        n = N(p, g)
        for k in range(0, 5):
            tgt = ALPHA_INV * (10 ** k)
            e = n / tgt - 1
            if abs(e) < 1e-3:
                hits.append((abs(e), p, g, k, n, e))
hits.sort()
for e, p, g, k, n, err in hits[:12]:
    print(f"  p={p:2d} g={g:2d} k={k}  N={n:>14}  vs {ALPHA_INV*10**k:>14.3f}  err={err*100:+.4f}%")
print(f"  候选总数 {len(hits)} / 11×12×5 = 660")

print("\n=== 2. 视野内（p,g ≤ 9）N 与 137257 ≈ 137.036×1002 的关系 ===")
for p in (7,):
    for g in range(1, 10):
        n = N(p, g)
        print(f"  p=7 g={g}: N={n:>9}  N/137.036={n/ALPHA_INV:>10.3f}")

print("\n=== 3. 一阶判据 q ≤ sin(π/p) 与实测（g=2, ρ=0.06）===")
meas = {2: 0.87, 3: 0.63, 4: 0.54, 5: 0.52, 6: 0.51, 7: 0.47, 8: 0.44, 9: 0.43}
for p, q in meas.items():
    s = math.sin(math.pi / p)
    print(f"  p={p}: sin(π/p)={s:.4f}  实测 q_max={q:.2f}  实测/判据={q/s:.3f}")

print("\n=== 4. pq = 1（每层总周长守恒）对应的 q ===")
for p in range(2, 10):
    print(f"  p={p}: q=1/p={1/p:.4f}  与 q_max={meas.get(p,float('nan')):.2f} 的比={1/p/meas.get(p,1):.3f}")

print("\n=== 5. 让 g 层都全展开需要多少环 ===")
for p in (7, 8):
    for cut in (3, 4, 5, 6):
        need = sum(p ** l for l in range(cut + 1))
        print(f"  p={p} cut={cut} → 需要 {need:>10} 环才全展开")
    print(f"  p={p} 全 8 层 → {N(p,7):>10} 环")
