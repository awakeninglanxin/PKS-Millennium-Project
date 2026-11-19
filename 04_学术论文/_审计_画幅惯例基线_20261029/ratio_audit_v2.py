# -*- coding: utf-8 -*-
"""
九轴「比例」轴常数集的实测审计（修正版：按源码实际的 11 个常数，不是简历里的 8 个）

源码出处：D:/AAA我的文件/PKS_千禧难题_GitHub版/04_学术论文/AAA_审美打分台.html
  const KONST = {"φ":1.6180339887, "1/φ":0.6180339887, "φ²":2.6180339887,
                 "√2":1.4142135624, "√3":1.7320508076, "√5":2.2360679775,
                 "1+√2":2.4142135624, "μ":1.3247179572, "e":2.7182818285,
                 "π":3.1415926536, "3/2":1.5}
  μ = 塑料常数，x³ = x + 1 的唯一实根（plastic number）

要回答的三件事：
  A. 11 个常数彼此分得开吗（最小相对间距）
  B. 加入 √7 / 用 √7 换 e，间距会变好还是变坏
  C. 常见画幅在容差内命中常数集的比例（零假设基线）
"""
import json, math

PHI = (1 + 5 ** 0.5) / 2

KONST = {
    "φ": 1.6180339887, "1/φ": 0.6180339887, "φ²": 2.6180339887,
    "√2": 1.4142135624, "√3": 1.7320508076, "√5": 2.2360679775,
    "1+√2": 2.4142135624, "μ": 1.3247179572, "e": 2.7182818285,
    "π": 3.1415926536, "3/2": 1.5,
}
SQRT7 = 7 ** 0.5


def rel(a, b):
    return abs(a - b) / max(a, b) * 100


def pairwise_min(d):
    ks = sorted(d.items(), key=lambda x: x[1])
    rows = []
    for i in range(len(ks) - 1):
        rows.append((ks[i][0], ks[i + 1][0], ks[i][1], ks[i + 1][1],
                     rel(ks[i][1], ks[i + 1][1])))
    rows.sort(key=lambda r: r[4])
    return rows


def min_pair(d):
    r = pairwise_min(d)[0]
    return {"对": [r[0], r[1]], "值": [round(r[2], 4), round(r[3], 4)], "差距%": round(r[4], 2)}


def audit():
    out = {}

    # ---- A. 11 个常数 ----
    rows = pairwise_min(KONST)
    out["A_11个常数"] = {
        "元素": list(KONST.keys()),
        "最小间距对": min_pair(KONST),
        "最紧的 4 对": [[r[0], r[1], round(r[4], 2)] for r in rows[:4]],
    }

    # ---- B. 加入 √7 ----
    d9 = dict(KONST); d9["√7"] = SQRT7
    out["B_加√7"] = {
        "元素数": len(d9),
        "最小间距对": min_pair(d9),
        "√7 最近的三个邻居": sorted(
            [(k, round(rel(v, SQRT7), 2)) for k, v in KONST.items()], key=lambda x: x[1])[:3],
    }
    # 用 √7 换掉 e
    d_e2r7 = {k: v for k, v in KONST.items() if k != "e"}
    d_e2r7["√7"] = SQRT7
    out["B_√7换e"] = {"元素数": len(d_e2r7), "最小间距对": min_pair(d_e2r7)}

    # 用 √7 换掉 μ
    d_mu2r7 = {k: v for k, v in KONST.items() if k != "μ"}
    d_mu2r7["√7"] = SQRT7
    out["B_√7换μ"] = {"元素数": len(d_mu2r7), "最小间距对": min_pair(d_mu2r7),
                     "√7 与 φ² 差": round(rel(SQRT7, PHI ** 2), 2)}

    # ---- C. 画幅惯例基线 ----
    frames = {
        "A4（210×297，长/短）": 297 / 210,
        "3:2 全画幅传感器": 3 / 2, "4:3 微四三": 4 / 3,
        "16:9 视频": 16 / 9, "16:10 显示器": 16 / 10,
        "1:1 方图": 1.0, "5:4 大画幅": 5 / 4,
    }
    # 九轴算的是「长边/短边」≥1 的比例；1/φ 类 <1 的常数不参与画幅匹配
    usable = {k: v for k, v in KONST.items() if v >= 1.0}
    base = {}
    for name, r in frames.items():
        best = min(((k, rel(r, v)) for k, v in usable.items()), key=lambda x: x[1])
        base[name] = {"比例": round(r, 4), "最近常数": best[0], "偏差%": round(best[1], 2)}
    out["C_画幅基线"] = base

    # 命中数（按容差）
    hit = {}
    for tol in (1, 2, 3, 5):
        hits = [n for n, v in base.items() if v["偏差%"] <= tol]
        hit["±%d%%" % tol] = {"命中": len(hits), "总数": len(frames),
                              "命中率%": round(100 * len(hits) / len(frames), 1),
                              "名单": hits}
    out["C_命中统计"] = hit

    # 随机比例的零假设：在 [1, 3] 上均匀取 20000 个比例，看 min 偏差分布
    import random
    rng = random.Random(7)
    mins = []
    for _ in range(20000):
        r = rng.uniform(1.0, 3.0)
        mins.append(min(rel(r, v) for v in usable.values()))
    mins.sort()
    out["C_零假设"] = {
        "随机比例 min偏差 中位数%": round(mins[len(mins) // 2], 2),
        "随机比例 min偏差 10%分位%": round(mins[int(len(mins) * 0.1)], 2),
        "随机比例 ≤3% 的比例%": round(100 * sum(1 for x in mins if x <= 3) / len(mins), 1),
        "随机比例 ≤1% 的比例%": round(100 * sum(1 for x in mins if x <= 1) / len(mins), 1),
    }

    # μ 与 4:3 的距离（单独点出）
    out["D_μ核查"] = {
        "μ 值": 1.3247179572,
        "μ 的身份": "塑料常数 plastic number，x³ = x + 1 的唯一实根",
        "μ 与 4:3 的偏差%": round(rel(1.3247179572, 4 / 3), 2),
        "μ 与 φ 的偏差%": round(rel(1.3247179572, PHI), 2),
        "μ 与 √2 的偏差%": round(rel(1.3247179572, 2 ** 0.5), 2),
    }
    return out


if __name__ == "__main__":
    r = audit()
    print(json.dumps(r, ensure_ascii=False, indent=2))
    with open("ratio_audit_v2.json", "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
