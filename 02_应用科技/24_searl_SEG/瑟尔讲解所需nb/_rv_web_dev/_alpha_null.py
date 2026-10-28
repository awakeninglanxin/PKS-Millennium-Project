# -*- coding: utf-8 -*-
"""把「137.036 离这套结构量有多远」放到零分布里比较。

做法：
 1) 穷举所有三因子半整数幂表达式 v = ∏ b_i^{e_i}（e ∈ ±0.5…±3），存成有序数组；
 2) 取 2000 个 [50, 300] 的随机靶值，各自求「最近表达式」的相对误差 → 零分布；
 3) 看 137.035999 的相对误差落在零分布的哪个百分位。
如果它跟随机靶值一样普通 ⇒ 枚举法本身没有分辨力，不能拿"没命中"或"勉强命中"当证据。
"""
import math, itertools, numpy as np

PI = math.pi
S = math.sqrt(1 + PI * PI)
s = S / 7
N7 = (7 ** 7 - 1) // 6
N8 = (7 ** 8 - 1) // 6

SETS = {
 "方案一 p=7": {"π": PI, "S": S, "s": s, "7": 7., "2": 2., "5": 5., "6": 6.,
                "1680": 1680., "137257": float(N7)},
 "方案二 L0=240 / 8 层": {"π": PI, "S": S, "s": s, "7": 7., "2": 2., "5": 5., "6": 6.,
                       "240": 240., "1680": 1680., "8": 8., "960800": float(N8),
                       "7^8": float(7 ** 8)},
 "旧集 p=2": {"π": PI, "S": S, "s": s, "7": 7., "2": 2., "5": 5., "6": 6., "1680": 1680.},
}
E = np.array([k / 2 for k in range(-6, 7) if k != 0])

def build(vals):
    names = list(vals)
    logs = {n: math.log(vals[n]) for n in names}
    recs = []
    for a, b, c in itertools.combinations(names, 3):
        for e1 in E:
            for e2 in E:
                for e3 in E:
                    lv = e1 * logs[a] + e2 * logs[b] + e3 * logs[c]
                    recs.append((lv, a, e1, b, e2, c, e3))
    recs.sort()
    return recs

def probe(recs, logs, T, k=6):
    lt = math.log(T)
    i = int(np.searchsorted(logs, lt))
    cand = []
    for j in range(max(0, i - k), min(len(logs), i + k)):
        v = math.exp(logs[j]); cand.append((abs(v / T - 1), v, recs[j]))
    cand.sort(key=lambda x: x[0])
    return cand[0]

rng = np.random.default_rng(20261021)
rand_targets = rng.uniform(50, 300, 2000)

for name, vals in SETS.items():
    recs = build(vals)
    LOGS = np.array([r[0] for r in recs])
    print("\n" + "=" * 72)
    print("%s：表达式 %d 个（%d 个结构量）" % (name, len(recs), len(vals)))
    rel = np.empty(len(rand_targets))
    for idx, T in enumerate(rand_targets):
        rel[idx] = probe(recs, LOGS, T, 4)[0]
    d, v, r = probe(recs, LOGS, 137.035999084, 8)
    pct = (rel < d).mean() * 100
    print("  随机靶值最近相对误差：中位 %.2e，5%% 分位 %.2e，最好 %.2e"
          % (np.median(rel), np.percentile(rel, 5), rel.min()))
    print("  α⁻¹=137.035999 最近：%.9f（相对 %.2e）→ 比它更近的随机靶值占 %.1f%%"
          % (v, d, pct))
    print("  那个表达式：%s^%.1f · %s^%.1f · %s^%.1f" % (r[1], r[2], r[3], r[4], r[5], r[6]))
    # 顺便给「多少随机靶值能进 1e-4 / 1e-6」
    print("  随机靶值里进 1e-4 的占 %.1f%%，进 1e-6 的占 %.1f%%；α⁻¹ 的相对误差 %.1e"
          % ((rel < 1e-4).mean() * 100, (rel < 1e-6).mean() * 100, d))
