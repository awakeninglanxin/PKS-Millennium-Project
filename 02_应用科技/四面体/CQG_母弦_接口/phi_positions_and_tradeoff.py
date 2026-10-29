# -*- coding: utf-8 -*-
"""
两个问题放在一起算：
  Q1 同一个约束数 k 下，只改「选哪几条线」（位置分布）能不能改变 d？
     —— 如果能，位置就是一根免费杠杆；如果不能，位置只影响覆盖、不影响边界。
  Q2 代价-收益曲线：加约束 / 加方向 / 换码族，各自换到多少 d，拐点在哪？

线族（3x3x3，27 格）：
  轴向   27 条（每条 3 格）
  体对角  4 条（每条 3 格）
  面对角 12 条（每条 3 格：2 角格 + 1 面心格）
共 43 条。若 27 列满秩 ⇒ d = ∞。

d 的定义：ker(A) 中非零向量的最小支撑（A 行 = 约束，列 = 27 格，元素 0/1）。
全程 Fraction 精确消元，0 浮点。
"""
from fractions import Fraction as F
from itertools import product, combinations
import json, math, random, sys, time

PHI = (1 + 5 ** 0.5) / 2
NV = 27                                    # 变量个数（27 格）
CELLS = list(product(range(3), repeat=3))
IDX = {c: i for i, c in enumerate(CELLS)}


# ---------------------------------------------------------------- 线族
def build_families():
    axis, body, face = [], [], []

    # 轴向：固定两个坐标，沿第三个走
    for d in range(3):
        o = [k for k in range(3) if k != d]
        for a in range(3):
            for b in range(3):
                axis.append([IDX[tuple(t if k == d else (a if k == o[0] else b)
                                       for k in range(3))] for t in range(3)])
    # 体对角：8 角格里的 4 条主对角
    for s in [(1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1)]:
        body.append([IDX[tuple(t if x == 1 else 2 - t for x in s)] for t in range(3)])
    # 面对角：每个面 2 条，共 12 条（穿 2 角格 + 1 面心格）
    for axis_fixed in range(3):                       # 哪个坐标被固定=哪个面
        for val in (0, 2):
            others = [k for k in range(3) if k != axis_fixed]
            for diag in (0, 1):
                ln = []
                for t in range(3):
                    p = [0, 0, 0]
                    p[axis_fixed] = val
                    # 另两个坐标沿对角线走：t 与 (t 或 2-t)
                    p[others[0]] = t
                    p[others[1]] = t if diag == 0 else 2 - t
                    ln.append(IDX[tuple(p)])
                face.append(ln)
    return {"轴向": axis, "体对角": body, "面对角": face}


FAM = build_families()
ALL31 = FAM["轴向"] + FAM["体对角"]                  # 43 条中的前 31 条
ALL43 = FAM["轴向"] + FAM["体对角"] + FAM["面对角"]


# ---------------------------------------------------------------- 精确工具
def rref_rank(M, ncols):
    """M 为行列表，返回秩（Fraction 精确消元）。"""
    M = [row[:] for row in M]
    m = len(M)
    piv = 0
    for c in range(ncols):
        p = None
        for i in range(piv, m):
            if M[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        M[piv], M[p] = M[p], M[piv]
        pv = M[piv][c]
        for i in range(piv + 1, m):
            if M[i][c] != 0:
                f = M[i][c] / pv
                for c2 in range(c, ncols):
                    M[i][c2] -= f * M[piv][c2]
        piv += 1
        if piv == m:
            break
    return piv


def min_distance(lines, nvars=NV, kmax=None):
    """返回 (d, 支撑集或 None, 秩)。d 可能是 'inf'（满秩）。"""
    A = [[F(0)] * nvars for _ in range(len(lines))]
    masks = []
    for r, ln in enumerate(lines):
        m = 0
        for j in ln:
            A[r][j] = F(1)
            m |= 1 << j
        masks.append(m)
    rank = rref_rank([row[:] for row in A], nvars)
    if rank == nvars:
        return "inf", None, rank
    dim = nvars - rank

    # 必要条件传播：反复删掉「在某条选中线里是唯一成员」的变量
    lines_of = [[] for _ in range(nvars)]
    for r, ln in enumerate(lines):
        for j in ln:
            lines_of[j].append(masks[r])
    pool = (1 << nvars) - 1
    changed = True
    while changed:
        changed = False
        for j in range(nvars):
            if not (pool >> j) & 1:
                continue
            for L in lines_of[j]:
                if (L & pool) == (1 << j):          # 这条线里只剩它
                    pool &= ~(1 << j)
                    changed = True
                    break
    if pool == 0:
        return "inf", None, rank
    cand = [j for j in range(nvars) if (pool >> j) & 1]

    # 在候选池内按支撑大小递增枚举
    upper = kmax if kmax else len(cand)
    for s in range(2, min(upper, len(cand)) + 1):
        for S in combinations(cand, s):
            sm = 0
            for j in S:
                sm |= 1 << j
            ok = True
            for j in S:
                for L in lines_of[j]:
                    if (L & sm) == (1 << j):
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                continue
            sub = [[A[r][j] for j in S] for r in range(len(lines))]
            if rref_rank(sub, s) < s:
                return s, S, rank
    return "inf", None, rank


# ---------------------------------------------------------------- Q1 位置分布
def rule_uniform(k, pool):
    return pool[:k]


def rule_phi(k, pool):
    """按 frac(i*phi) 升序取前 k —— 低差异（不打散，按黄金比铺开）"""
    order = sorted(range(len(pool)), key=lambda i: (i * PHI) % 1.0)
    return [pool[i] for i in order[:k]]


def rule_stride(k, pool):
    """按最大间隔取 k 条（等距抽稀）"""
    n = len(pool)
    if k >= n:
        return pool[:]
    idx = sorted({round(i * (n - 1) / (k - 1)) for i in range(k)})
    return [pool[i] for i in idx]


def rule_random(k, pool, rng):
    sel = sorted(rng.sample(range(len(pool)), k))
    return [pool[i] for i in sel]


def q1_position_matters():
    """池 = 31 条（轴向+体对角）。同一个 k，四种选法的 d 差多少。"""
    pool = list(range(len(ALL31)))
    rng = random.Random(20261029)
    out = {}
    ks = [8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 31]
    for k in ks:
        rec = {}
        for name, sel in [("均匀取前k", rule_uniform),
                          ("φ 低差异", rule_phi),
                          ("等距抽稀", rule_stride)]:
            lines = [ALL31[i] for i in sel(k, pool)]
            d, sup, rank = min_distance(lines)
            rec[name] = {"d": d, "秩": rank, "支撑": [CELLS[j] for j in sup] if sup else None}
        # 随机：取 5 次，报 min / 中位 / max
        ds = []
        for _ in range(5):
            lines = [ALL31[i] for i in rule_random(k, pool, rng)]
            d, _, _ = min_distance(lines)
            ds.append(d if d == "inf" else int(d))
        ds_sorted = sorted(ds, key=lambda x: (x == "inf", x))
        rec["随机×5"] = {"d_min": ds_sorted[0], "d_中位": ds_sorted[2], "d_max": ds_sorted[-1], "全部": ds}
        out[str(k)] = rec
        print("Q1 k=%-2d  均匀=%-4s φ=%-4s 等距=%-4s 随机[%s]"
              % (k, rec["均匀取前k"]["d"], rec["φ 低差异"]["d"],
                 rec["等距抽稀"]["d"], ",".join(map(str, ds))), file=sys.stderr)
    return out


# ---------------------------------------------------------------- Q2 代价-收益
def q2_tradeoff():
    """逐族累加，给出 (约束数, d, 每格平均被检次数)。"""
    fams = [
        ("轴向 1 个方向（9 条）", FAM["轴向"][:9]),
        ("轴向 2 个方向（18 条）", FAM["轴向"][:18]),
        ("轴向 3 个方向（27 条）", FAM["轴向"][:]),
        ("轴向 + 体对角 4（31 条）", ALL31),
        ("轴向 + 面对角 12（39 条）", FAM["轴向"] + FAM["面对角"]),
        ("轴向 + 面对角 + 体对角（43 条）", ALL43),
    ]
    out = {}
    for name, lines in fams:
        d, sup, rank = min_distance(lines)
        k = len(lines)
        out[name] = {"约束数": k, "秩": rank, "零空间": NV - rank, "d": d,
                     "每格平均被检": round(3 * k / NV, 2),
                     "保护率%": (None if d == "inf" else round(100.0 * d / NV, 1))}
        print("Q2 %-32s k=%-2d 秩=%-2d 零空间=%-2d d=%-5s 每格被检=%.2f"
              % (name, k, rank, NV - rank, d, 3 * k / NV), file=sys.stderr)
    return out


# ---------------------------------------------------------------- Q3 三间隙
def three_gap_check():
    """φ 的旋转细分是否真的最均匀：间隙的种类数与极差比。"""
    alphas = {"φ-1 = 0.6180339887": PHI - 1,
              "√2-1 = 0.4142135": 2 ** 0.5 - 1,
              "√3-1 = 0.7320508": 3 ** 0.5 - 1,
              "√7-2 = 0.6457513": 7 ** 0.5 - 2,
              "e-2 = 0.7182818": math.e - 2,
              "π-3 = 0.1415926": math.pi - 3,
              "1/3（有理）": 1 / 3.0}
    out = {}
    for name, a in alphas.items():
        rec = {}
        for n in (13, 34, 89):
            pts = sorted(((i * a) % 1.0) for i in range(n))
            g = [pts[i + 1] - pts[i] for i in range(n - 1)] + [1 - pts[-1] + pts[0]]
            # 按 1e-9 容差归类
            uniq = []
            for x in g:
                if not any(abs(x - u) < 1e-9 for u in uniq):
                    uniq.append(x)
            uniq.sort()
            gpos = [x for x in g if x > 1e-12]      # 有理数会有重合点，间隙为 0
            rec["n=%d" % n] = {
                "间隙种类": len(uniq),
                "极差比": (round(max(gpos) / min(gpos), 4) if gpos else None),
                "最小间隙": round(min(g), 6),
                "最大间隙": round(max(g), 6),
                "重合点数": n - len(gpos),
            }
        out[name] = rec
        print("Q3 %-22s " % name + "  ".join(
            "n=%s:%d种,比%.3f" % (k.split("=")[1], v["间隙种类"], v["极差比"])
            for k, v in rec.items()), file=sys.stderr)
    return out


if __name__ == "__main__":
    t0 = time.time()
    res = {}
    res["Q3_三间隙"] = three_gap_check()
    res["Q2_代价收益"] = q2_tradeoff()
    res["Q1_位置分布"] = q1_position_matters()
    res["用时秒"] = round(time.time() - t0, 1)
    with open("phi_positions_and_tradeoff.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("\n总用时 %.1f s" % (time.time() - t0))
