# -*- coding: utf-8 -*-
"""把 scan2.json 压成页面要用的数：可靠区间、每维衰减率、精度预算。"""
import json
import numpy as np

rows = json.load(open("scan2.json", encoding="utf-8"))
FLOOR = 1e-15          # 保守的可测地板（Gram 相对误差 ~1e-16，取 10 倍余量）

print("%-5s %-4s %-4s %-12s %-12s" % ("L", "K", "dim", "margin", "prime-rel"))
for r in rows:
    flag = "" if r["margin"] > FLOOR else "  <<floor"
    print("%-5.1f %-4d %-4d %-12.3e %-12.2e%s" % (r["L"], r["K"], r["dim"],
                                                  r["margin"], r["rel_gap"], flag))

# 每维衰减率（对每个 L，用可测点做线性拟合 log10(margin) ~ a*dim）
print("\n-- 斜率（dex / dim）--")
fit = {}
for L in sorted({r["L"] for r in rows}):
    pts = [(r["dim"], np.log10(r["margin"])) for r in rows
           if r["L"] == L and r["margin"] > FLOOR]
    if len(pts) >= 3:
        d = np.array([p[0] for p in pts], float)
        y = np.array([p[1] for p in pts], float)
        a, b = np.polyfit(d, y, 1)
        fit[L] = (a, b)
        print("L=%4.1f  slope=%+.3f dex/dim  (n=%d, dims %s)"
              % (L, a, len(pts), [int(x) for x in d]))

# 每个 L 上「还有几维可以测」
print("\n-- 可测维数上限 --")
for L in sorted({r["L"] for r in rows}):
    ok = [r["dim"] for r in rows if r["L"] == L and r["margin"] > FLOOR]
    print("L=%4.1f  max dim = %d" % (L, max(ok) if ok else 0))

json.dump({str(k): v for k, v in fit.items()}, open("fits.json", "w"), indent=1)
