# -*- coding: utf-8 -*-
"""两套方案下「α 能否从结构自然涌现」的枚举检验。

方案一：p=7（每环数 7），q、ρ 为自由参数
方案二：L0 匝数 1680→240，层数 L0…L7（8 层），p=7

判据只用**离散结构量**（不含拟合出来的 q、ρ）。三因子半整数幂枚举：
    v = x^e1 · y^e2 · z^e3,  e ∈ {-3,-2.5,...,3}
对 137.035999084 与一串对照靶值分别计命中数（1e-4 / 1e-6）。
"""
import math, itertools, json

PI = math.pi
S = math.sqrt(1 + PI * PI)          # 3.2969083...
s = S / 7                            # 级比 s = √(1+π²)/7

def Nsum(p, k):                       # 1 + p + … + p^k
    return (p ** (k + 1) - 1) // (p - 1)

# ---- 结构量 ----
N7 = Nsum(7, 6)      # p=7, L0…L6 共 7 层 → 137257 环
N8 = Nsum(7, 7)      # p=7, L0…L7 共 8 层 → 960800 环
print("N(7,7层)=%d   N(7,8层)=%d   127.95? α⁻¹(m_Z)" % (N7, N8))
print("N(2,7层)=%d" % Nsum(2, 6))

SETS = {
  "方案一 p=7（旧集+环数）": {
      "π": PI, "S": S, "s": s, "7": 7.0, "2": 2.0, "5": 5.0, "6": 6.0,
      "1680": 1680.0, "137257": float(N7),
  },
  "方案二 L0=240 / 8 层": {
      "π": PI, "S": S, "s": s, "7": 7.0, "2": 2.0, "5": 5.0, "6": 6.0,
      "240": 240.0, "1680": 1680.0, "8": 8.0, "960800": float(N8),
      "7^8": float(7 ** 8),
  },
  "旧集（对照，p=2）": {
      "π": PI, "S": S, "s": s, "7": 7.0, "2": 2.0, "5": 5.0, "6": 6.0, "1680": 1680.0,
  },
}

TARGETS = {
    "α⁻¹(0)=137.035999": 137.035999084,
    "对照 100": 100.0, "对照 120": 120.0, "对照 150": 150.0,
    "对照 180": 180.0, "对照 200": 200.0, "对照 250": 250.0,
    "α⁻¹(m_Z)=127.95": 127.95,
}

E = [k / 2 for k in range(-6, 7) if k != 0]      # ±0.5 … ±3

def scan(setname, vals, tol, decade=False):
    names = list(vals)
    pows = {n: [vals[n] ** e for e in E] for n in names}
    hits = {k: [] for k in TARGETS}
    best = (1e9, "", 0.0)
    ntest = 0
    for i, j, k in itertools.combinations(range(len(names)), 3):
        a, b, c = names[i], names[j], names[k]
        for x in pows[a]:
            for y in pows[b]:
                for z in pows[c]:
                    v = x * y * z
                    ntest += 1
                    for tname, tv in TARGETS.items():
                        d = abs(v - tv)
                        if d <= tol:
                            hits[tname].append((a, b, c, round(v, 9)))
                    if decade:
                        for q10 in (1e-3, 1e-2, 1e-1, 1e1, 1e2, 1e3):
                            vv = v * q10
                            for tname, tv in TARGETS.items():
                                if abs(vv - tv) <= tol:
                                    hits[tname].append((a, b, c, "×%g" % q10, round(vv, 9)))
                    d = abs(v - TARGETS["α⁻¹(0)=137.035999"]) / 137.036
                    if d < best[0]:
                        best = (d, "%s^? · %s^? · %s^?" % (a, b, c), v)
    return ntest, hits, best

out = {}
for name, vals in SETS.items():
    for decade in (False, True):
        ntest, hits, best = scan(name, vals, 1e-4, decade)
        tag = name + ("（含 10^k 十倍自由）" if decade else "")
        print("\n=== %s ===  表达式 %d 个" % (tag, ntest))
        for t in TARGETS:
            print("   %-22s 命中 %d" % (t, len(hits[t])))
        print("   最接近 α⁻¹：rel=%.3e  v=%.9f" % (best[0], best[2]))
        out[tag] = {t: len(hits[t]) for t in TARGETS}
        if hits["α⁻¹(0)=137.035999"]:
            print("   α 命中样例：", hits["α⁻¹(0)=137.035999"][:6])

json.dump(out, open("_alpha_p7_hits.json", "w"), ensure_ascii=False, indent=1)
