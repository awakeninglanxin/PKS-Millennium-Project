# -*- coding: utf-8 -*-
"""精确版：137.036 能否写成结构量的「三/四因子半整数幂」？

不做网格（网格会漏），而是解方程：
    ln T = Σ e_i ln b_i ，e_i ∈ {±0.5, ±1, …, ±3}
对三因子：给定 (b1,b2) 的 e1,e2（13² 种），直接解出 e3，看它离半整数有多远。
    |e3 − nearest_half| · ln b3  ⇔  相对误差
同样对一串对照靶值做，比较「可表示性」。
"""
import math, itertools, json

PI = math.pi
S = math.sqrt(1 + PI * PI)
s = S / 7
N7 = (7 ** 7 - 1) // 6      # 137257
N8 = (7 ** 8 - 1) // 6      # 960800

SETS = {
 "方案一 p=7": {"π": PI, "S": S, "s": s, "7": 7., "2": 2., "5": 5., "6": 6.,
                "1680": 1680., "137257": float(N7)},
 "方案二 L0=240/8层": {"π": PI, "S": S, "s": s, "7": 7., "2": 2., "5": 5., "6": 6.,
                       "240": 240., "1680": 1680., "8": 8., "960800": float(N8),
                       "7^8": float(7 ** 8)},
 "旧集 p=2": {"π": PI, "S": S, "s": s, "7": 7., "2": 2., "5": 5., "6": 6., "1680": 1680.},
}

TARGETS = {
 "137.035999（α⁻¹ 低能）": 137.035999084,
 "127.95（α⁻¹ 在 m_Z）": 127.95,
 "100": 100., "120": 120., "150": 150., "180": 180., "200": 200., "250": 250.,
}
E = [k / 2 for k in range(-6, 7) if k != 0]
REL_TOL = 1e-5          # 比 α 的实验精度(1e-10) 松 5 个数量级，够宽容

def nearest_half(x):
    return round(2 * x) / 2.0

def best_three(names, vals, T):
    lt = math.log(T)
    best = (9.9, None)
    for i, j, k in itertools.combinations(range(len(names)), 3):
        b1, b2, b3 = vals[names[i]], vals[names[j]], vals[names[k]]
        l1, l2, l3 = math.log(abs(b1)), math.log(abs(b2)), math.log(abs(b3))
        for e1 in E:
            for e2 in E:
                e3 = (lt - e1 * l1 - e2 * l2) / l3
                d = abs(e3 - nearest_half(e3))          # 距半整数的格距
                if d < best[0]:
                    best = (d, (names[i], e1, names[j], e2, names[k], nearest_half(e3), e3))
    return best

def best_four(names, vals, T):
    lt = math.log(T)
    best = (9.9, None)
    for idx in itertools.combinations(range(len(names)), 4):
        b = [vals[names[q]] for q in idx]
        lb = [math.log(abs(x)) for x in b]
        for e1 in E:
            for e2 in E:
                for e3 in E:
                    e4 = (lt - e1 * lb[0] - e2 * lb[1] - e3 * lb[2]) / lb[3]
                    d = abs(e4 - nearest_half(e4))
                    if d < best[0]:
                        best = (d, tuple([names[idx[0]], e1, names[idx[1]], e2,
                                          names[idx[2]], e3, names[idx[3]], nearest_half(e4)]))
    return best

def relerr(d, base):
    return abs(math.exp(d * math.log(base)) - 1) if base > 1 else float('nan')

report = {}
for setname, vals in SETS.items():
    names = list(vals)
    print("\n" + "=" * 70)
    print(setname, "（%d 个结构量）" % len(names))
    for tname, T in TARGETS.items():
        d3, ex3 = best_three(names, vals, T)
        d4, ex4 = best_four(names, vals, T)
        # 用最接近的那个因子的 ln 把格距换成相对误差
        base = max(vals.values())
        r3 = abs(math.exp(d3 * math.log(base)) - 1)
        r4 = abs(math.exp(d4 * math.log(base)) - 1)
        ok3 = "✓可表示" if r3 < REL_TOL else "✗(%d 个数量级外)" % max(0, int(math.log10(r3 / REL_TOL)))
        print("  %-22s 三因子格距 %.4f（rel~%.1e %s）  四因子格距 %.4f（rel~%.1e）"
              % (tname, d3, r3, ok3, d4, r4))
        if tname.startswith("137"):
            print("      三因子最接近：%s^%.1f · %s^%.1f · %s^%.4f" % (ex3[0], ex3[1], ex3[2], ex3[3], ex3[4], ex3[5]))
            print("      解出的 e4 = %.4f（最近半整数 %.1f，差 %.4f）  四因子最接近：%s" % (ex4[7], ex4[7], d4, ex4[:7]))
    report[setname] = "done"

json.dump(report, open("_alpha_exact.json", "w"), ensure_ascii=False, indent=1)
