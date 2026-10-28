#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
magic31 —— 3x3x3 幻立方 31 条线的独立校验器 / 定位器

不是一个网页的附属脚本，是一个可以单独调用的工具。
给定任意 27 个整数，回答三件事：

  1) 31 条线（27 轴向 + 4 体对角）破了几条、哪几条、每条差多少；
  2) 要解释这些破线，最少得动几个格、动哪几个、每个该改成什么；
  3) 如果 31 条线一条没破，是不是就一定合法？—— 不是。盲区是 4 维的，
     `null` 子命令把盲区方向直接打出来。

用法
  python magic31.py check 1 2 3 ... (共 27 个数)
  python magic31.py check --file arr.txt          任意空白/逗号分隔
  printf '...' | python magic31.py check -
  python magic31.py check --json                 机器可读输出
  python magic31.py fix --file arr.txt           输出修正后的数组（报告走 stderr）
  python magic31.py fix --file arr.txt --out ok.txt
  python magic31.py fix --file arr.txt --no-perm 不要求修完是 1..27 排列
  python magic31.py gen                          生成一个真幻立方
  python magic31.py tamper --k 3                 生成 3 格篡改样例
  python magic31.py tamper --blind               生成 8 角格隐形扰动
  python magic31.py null                         打印盲区（零空间）基
  python magic31.py lines                        列出 31 条线的编号与坐标
  python magic31.py selftest [--deep]            自检（--deep 做 k<=7 穷举）
  python magic31.py measure [--m 400]            实测定位率曲线
  python magic31.py demo                         跑五种典型情形

退出码
  0  通过 31 条线，且是 1..27 排列
  1  有破线
  3  31 条线全过，但不是 1..27 排列（可能落在盲区）
  4  fix 找不到修正方案
  2  输入错误

坐标约定 idx(x,y,z) = 9x + 3y + z，x/y/z 取 0..2。
"""

from __future__ import annotations

import argparse
import itertools
import json
import random
import re
import sys
from fractions import Fraction

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

NC = 27
DIM = 3


# ---------------------------------------------------------------- 坐标与线

def idx(x: int, y: int, z: int) -> int:
    return 9 * x + 3 * y + z


def coord(i: int):
    return (i // 9, (i // 3) % 3, i % 3)


def fmt_coord(i: int) -> str:
    x, y, z = coord(i)
    return "(%d,%d,%d)" % (x, y, z)


def axial_lines():
    """27 条轴向线：沿 3 个轴各 9 条。"""
    out = []
    for axis in range(3):
        others = [i for i in range(3) if i != axis]
        for b in range(3):
            for c in range(3):
                cells = []
                for t in range(3):
                    p = [0, 0, 0]
                    p[axis] = t
                    p[others[0]] = b
                    p[others[1]] = c
                    cells.append(idx(*p))
                out.append(tuple(cells))
    return out


def body_diags():
    """4 条体对角线。"""
    out = []
    for s in range(4):
        cells = []
        for t in range(3):
            p = [t if not (s >> k) & 1 else 2 - t for k in range(3)]
            cells.append(idx(*p))
        out.append(tuple(cells))
    return out


def face_diag(axis, lvl, hand):
    """平面（垂直于 axis、该轴坐标 = lvl）上的一条面对角线。hand=+1 取主对角。"""
    others = [i for i in range(3) if i != axis]
    cells = []
    for t in range(3):
        p = [0, 0, 0]
        p[axis] = lvl
        p[others[0]] = t
        p[others[1]] = t if hand > 0 else 2 - t
        cells.append(idx(*p))
    return tuple(cells)


# 18 条面对角分三类，别搞混：
#   FACE_ALL   12 条 —— 落在 x/y/z = 0 或 2 这 6 个边界面上，每面 2 条
#   FACE_HAND6  6 条 —— 上面 12 条里，每面取同一条手性的那条
#   FACE_MID6   6 条 —— 落在 x=1 / y=1 / z=1 三个中央切面上
# 记住：FACE_MID6 对这 31 条线是**冗余**的（加进去秩不变），
# 所以「31 + 6 条中央切面对角 = 37 条」是错的读法；37 必须是 31 + FACE_HAND6。
FACE_ALL = [face_diag(axis, lvl, hand)
            for axis in range(3) for lvl in (0, 2) for hand in (1, -1)]
FACE_HAND6 = [face_diag(axis, lvl, 1) for axis in range(3) for lvl in (0, 2)]
FACE_MID6 = [face_diag(axis, 1, hand) for axis in range(3) for hand in (1, -1)]

AXIAL = axial_lines()
BODY = body_diags()

LINES31 = AXIAL + BODY
LINES37 = LINES31 + FACE_HAND6
LINES43 = LINES31 + FACE_ALL
LINES49 = LINES31 + FACE_ALL + FACE_MID6

assert len(AXIAL) == 27 and len(BODY) == 4
assert len(FACE_ALL) == 12 and len(FACE_HAND6) == 6 and len(FACE_MID6) == 6
assert len(LINES31) == 31 and len(LINES37) == 37 and len(LINES43) == 43 and len(LINES49) == 49
assert len(set(LINES49)) == 49, "49 条线必须两两不同"

_CAT = {}
for _i, _L in enumerate(AXIAL):
    _CAT[_L] = ("axial", _i)
for _i, _L in enumerate(BODY):
    _CAT[_L] = ("body", _i)
for _i, _L in enumerate(FACE_ALL):
    _CAT[_L] = ("face", _i)
for _i, _L in enumerate(FACE_MID6):
    _CAT[_L] = ("mid", _i)

# 每个格落在哪几条线（31 条线口径）
CELL_LINES = [[li for li, L in enumerate(LINES31) if c in L] for c in range(NC)]

# 9 个平行面组（用于分组报告；与轴向线冗余）
PLANES = []
for axis in range(3):
    others = [i for i in range(3) if i != axis]
    for lvl in range(3):
        cells = []
        for b in range(3):
            for c in range(3):
                p = [0, 0, 0]
                p[axis] = lvl
                p[others[0]] = b
                p[others[1]] = c
                cells.append(idx(*p))
        PLANES.append((axis, lvl, tuple(cells)))

ANG = "xyz"


def line_label(li: int, lines=None) -> str:
    lines = LINES31 if lines is None else lines
    L = lines[li]
    kind, k = _CAT[L]
    if kind == "axial":
        axis = k // 9
        b = (k % 9) // 3
        c = k % 3
        others = [i for i in range(3) if i != axis]
        return "轴向 %s  %s=%d,%s=%d" % (ANG[axis], ANG[others[0]], b, ANG[others[1]], c)
    if kind == "body":
        return "体对角 #%d  %s" % (k + 1, ["xxx", "yxx", "xyx", "xxy"][k])
    src = FACE_ALL if kind == "face" else FACE_MID6
    m = src[k]
    tag = "面对角" if kind == "face" else "面对角(中央切面)"
    return "%s #%d  %s→%s" % (tag, k + 1, fmt_coord(m[0]), fmt_coord(m[2]))


# ---------------------------------------------------------------- 线性代数

def incidence(lines, ncols=NC):
    A = [[0] * ncols for _ in lines]
    for li, L in enumerate(lines):
        for c in L:
            A[li][c] = 1
    return A


def rref(rows, ncols):
    """返回 (简化行阶梯形, 主元列)。精确有理数。"""
    A = [[Fraction(v) for v in row] for row in rows]
    piv = []
    r = 0
    for c in range(ncols):
        p = None
        for i in range(r, len(A)):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][c]
        A[r] = [v / pv for v in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols)]
        piv.append(c)
        r += 1
        if r == len(A):
            break
    return A[:r], piv


def rank_and_null(rows, ncols):
    R, piv = rref(rows, ncols)
    free = [c for c in range(ncols) if c not in piv]
    basis = []
    for f in free:
        v = [Fraction(0)] * ncols
        v[f] = Fraction(1)
        for i, c in enumerate(piv):
            v[c] = -R[i][f]
        basis.append(v)
    return len(piv), basis


def solve(rows, rhs, ncols):
    """解 rows·x = rhs。返回 (ok, 特解, 零空间基, 秩)。"""
    A = [[Fraction(v) for v in row] + [Fraction(b)] for row, b in zip(rows, rhs)]
    piv = []
    r = 0
    for c in range(ncols):
        p = None
        for i in range(r, len(A)):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][c]
        A[r] = [v / pv for v in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols + 1)]
        piv.append(c)
        r += 1
        if r == len(A):
            break
    for i in range(r, len(A)):
        if all(A[i][c] == 0 for c in range(ncols)) and A[i][ncols] != 0:
            return False, None, None, len(piv)
    x = [Fraction(0)] * ncols
    for i, c in enumerate(piv):
        x[c] = A[i][ncols]
    free = [c for c in range(ncols) if c not in piv]
    basis = []
    for f in free:
        v = [Fraction(0)] * ncols
        v[f] = Fraction(1)
        for i, c in enumerate(piv):
            v[c] = -A[i][f]
        basis.append(v)
    return True, x, basis, len(piv)


def to_int_vec(v):
    """把有理向量整体放大成整数向量（去掉分母）。"""
    den = 1
    for q in v:
        den = den * q.denominator // _gcd(den, q.denominator)
    return [int(q * den) for q in v]


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


# ---------------------------------------------------------------- 核心判据

def line_sums(state, lines=None):
    lines = LINES31 if lines is None else lines
    return [sum(state[i] for i in L) for L in lines]


def infer_target(state, lines=None, explicit=None):
    """推断每条线应有的和。"""
    lines = LINES31 if lines is None else lines
    if explicit is not None:
        return explicit, "命令行指定 --sum %d" % explicit
    if sorted(state) == list(range(1, NC + 1)):
        return 42, "输入是 1..27 的排列 ⇒ 3x3x3 幻立方常数 42"
    if sum(state) == 378:
        return 42, "27 个值的总和 = 378（= 1..27 的总和）⇒ 常数 42"
    if all(1 <= v <= NC for v in state) and len(set(state)) >= NC - 3:
        return 42, ("%d 个值全落在 1..27 内、只有 %d 处重复 ⇒ 判为「1..27 排列被改动」，"
                    "常数 42" % (NC, NC - len(set(state))))
    sums = line_sums(state, lines)
    best, bcnt = 0, -1
    for s in set(sums):
        c = sums.count(s)
        if c > bcnt:
            best, bcnt = s, c
    return best, ("取线和里的众数（%d/%d 条线相同）。输入既非 1..27 排列、总和也不是 378，"
                  "目标线和不唯一，建议显式给 --sum" % (bcnt, len(lines)))


def blind_dirs(lines=None):
    """返回 (秩, 零空间基)。零空间非零向量 = 加在数组上不改变任何一条线和的扰动。"""
    lines = LINES31 if lines is None else lines
    A = incidence(lines)
    return rank_and_null(A, NC)


def corner_pattern(delta=1):
    """8 个角格、按 (x+y+z)/2 奇偶取 ±delta 的隐形扰动。"""
    v = [0] * NC
    for x in (0, 2):
        for y in (0, 2):
            for z in (0, 2):
                sgn = 1 if ((x + y + z) // 2) % 2 == 0 else -1
                v[idx(x, y, z)] = sgn * delta
    return v


def is_permutation(state):
    return sorted(state) == list(range(1, NC + 1))


# ---- 定位

def _minimal_hitting_sets(broken_cells, maxk):
    """所有 ≤maxk 的**极小**命中集（每步加入都必须覆盖新破线 ⇒ 只产出极小集）。"""
    cover = {}
    for pos, cells in enumerate(broken_cells):
        for c in cells:
            cover[c] = cover.get(c, 0) | (1 << pos)
    cells = sorted(cover)
    full = (1 << len(broken_cells)) - 1
    found = []

    def dfs(start, covered, chosen):
        if covered == full:
            found.append(tuple(chosen))
            return
        if len(chosen) >= maxk:
            return
        rest = full & ~covered
        for i in range(start, len(cells)):
            m = cover[cells[i]] & rest
            if not m:
                continue
            chosen.append(cells[i])
            dfs(i + 1, covered | m, chosen)
            chosen.pop()

    dfs(0, 0, [])
    minimal = [s for s in found if not any(set(t) < set(s) for t in found)]
    return sorted(set(minimal), key=lambda s: (len(s), s))


def _hitting_sets(broken_cells, maxk, max_sets=20000):
    """
    返回所有**恰好≤maxk 格**、覆盖全部破线的集合（不是只返回极小集）。

    ⚠️ 两步走，缺一不可：
      ① 枚举极小集（DFS 剪枝只对极小集完备）；
      ② 把每个极小集**补齐到 maxk 格**（任意加格）。
    只做 ① 会漏掉真实支撑集：它常不是极小的（自身有个更小的子集也覆盖全部破线），
    而那个小子集在 31 条线上往往无解，于是真支撑集被当成「非极小」丢掉。
    2026-10-26 实测：k=8/9 时有 14/120 例因此报「找不到方案」，用真实支撑集 explain 却有解。
    """
    mins = _minimal_hitting_sets(broken_cells, maxk)
    pool = sorted({c for L in broken_cells for c in L})
    out = set()
    for M in mins:
        need = maxk - len(M)
        if need < 0:
            continue
        if need == 0:
            out.add(tuple(sorted(M)))
            continue
        rest = [c for c in pool if c not in set(M)]
        for extra in itertools.combinations(rest, need):
            out.add(tuple(sorted(set(M) | set(extra))))
    res = sorted(out, key=lambda s: (len(s), s))
    return res[:max_sets]


def explain(state, support, lines=None, target=None):
    """
    严格判断：把 support 里的格改成某个值，能不能让 31 条线全部等于 target。
    方程：对每条线 L，sum_{i in L∩S} d_i = target - 当前和(L)。
    未破的线也纳入（要求 d 在它上面和为 0，否则改完反而破了别的线）。
    返回 (ok, 自由度, d 的特解, 零空间基)。
    """
    lines = LINES31 if lines is None else lines
    if target is None:
        target = infer_target(state, lines)[0]
    cur = line_sums(state, lines)
    S = list(support)
    pos = {c: j for j, c in enumerate(S)}
    rows, rhs = [], []
    for li, L in enumerate(lines):
        row = [0] * len(S)
        for c in L:
            if c in pos:
                row[pos[c]] = 1
        rows.append(row)
        rhs.append(target - cur[li])
    ok, x, basis, _ = solve(rows, rhs, len(S))
    return ok, (len(basis) if ok else None), x, basis


def localize(state, lines=None, target=None, maxk=3):
    """逐 k 找最小可解释支撑集。"""
    lines = LINES31 if lines is None else lines
    if target is None:
        target = infer_target(state, lines)[0]
    sums = line_sums(state, lines)
    broken = [li for li, s in enumerate(sums) if s != target]
    out = {"target": target, "broken": broken, "k": None, "sets": [], "trace": []}
    if not broken:
        return out
    broken_cells = [lines[li] for li in broken]
    cand_all = sorted({c for cells in broken_cells for c in cells})

    for k in range(1, maxk + 1):
        sets = _hitting_sets(broken_cells, k)
        sets = [s for s in sets if len(s) == k]
        good = []
        for s in sets:
            ok, free, x, basis = explain(state, s, lines, target)
            if ok:
                good.append({"support": list(s), "free": free,
                             "delta": [int(v) if v.denominator == 1 else float(v) for v in x]})
        out["trace"].append({"k": k, "hitting": len(sets), "explainable": len(good)})
        if good:
            out["k"] = k
            out["sets"] = good
            return out
    return out


def check(state, lines=None, target=None, maxk=3):
    lines = LINES31 if lines is None else lines
    tgt, why = infer_target(state, lines, target)
    sums = line_sums(state, lines)
    broken = [{"line": li, "label": line_label(li, lines),
               "sum": sums[li], "diff": sums[li] - tgt}
              for li in range(len(lines)) if sums[li] != tgt]
    planes = []
    for axis, lvl, cells in PLANES:
        s = sum(state[i] for i in cells)
        if s != tgt * 3:
            planes.append({"axis": "xyz"[axis], "level": lvl, "sum": s})
    perm = is_permutation(state)
    res = {
        "permutation": perm,
        "target": tgt,
        "target_reason": why,
        "lines_total": len(lines),
        "lines_broken": broken,
        "planes_broken": planes,
        "blind_dim": NC - blind_dirs(lines)[0],
        "verdict": None,
        "localize": None,
    }
    if not broken:
        res["verdict"] = "pass" if perm else "pass_not_perm"
    else:
        res["verdict"] = "broken"
        res["localize"] = localize(state, lines, tgt, maxk)
    return res


# ---- 修正

def _perm_plausible(state):
    """输入看着像「1..27 排列被改过」：所有值都仍落在 1..27 内。"""
    return all(1 <= v <= NC for v in state)


def _variants(support, x, basis, span=40):
    """
    解族 = x + Σ t_j·basis_j（t 取小范围整数）。只保留让每格 delta 都成整数的组合。
    产出 (delta_dict, need_check)：dim==0 时 explain 已保证全过，无需复验；
    有自由度时必须逐个复验 —— 否则会漏掉「改完反而破了别的线」的解。
    """
    m = len(support)
    dim = len(basis)
    if dim == 0:
        ts, need = [()], False
    else:
        vals = list(range(-span, span + 1))
        if len(vals) ** dim <= 6000:
            ts = list(itertools.product(vals, repeat=dim))
        else:                       # 维数过高：只沿单轴扫 + 全零
            ts = [()] + [(0,) * a + (t,) + (0,) * (dim - 1 - a)
                         for a in range(dim) for t in vals]
        need = True
    out = []
    for t in ts:
        d, bad = {}, False
        for j in range(m):
            v = x[j]
            for a, tv in enumerate(t):
                if tv:
                    v = v + tv * basis[a][j]
            if isinstance(v, Fraction):
                if v.denominator != 1:
                    bad = True
                    break
                v = int(v)
            d[support[j]] = int(v)
        if not bad:
            out.append((d, need))
    return out


def fix(state, lines=None, target=None, maxk=3, want_perm=None,
        span=40, limit=5):
    """
    求修正方案：改最少的格，使所有线都等于 target，且（默认）修完仍是 1..27 排列。

    want_perm: None ⇒ 自动（所有值都落在 1..27 内就要求排列）。
               这个约束不是装饰：它把「哪些格该改、改成几」从欠定变成常可定。
    返回 {target, target_reason, want_perm, broken, broken_idx, plans,
          n_solutions, note}；plans 每项 {fixed, edits, nchg, mag, perm, free}。
    """
    lines = LINES31 if lines is None else lines
    tgt, why = infer_target(state, lines, target)
    if want_perm is None:
        want_perm = _perm_plausible(state)
    sums = line_sums(state, lines)
    broken = [li for li, s in enumerate(sums) if s != tgt]
    res = {"target": tgt, "target_reason": why, "want_perm": want_perm,
           "broken": len(broken), "broken_idx": broken, "plans": [],
           "n_solutions": 0, "note": ""}

    if not broken:
        if is_permutation(state):
            res["plans"] = [{"fixed": list(state), "edits": [], "nchg": 0,
                             "mag": 0, "perm": True, "free": 0}]
            res["n_solutions"] = 1
            res["note"] = "31 条线全过，且是 1..27 排列，无需修正。"
        else:
            res["note"] = ("31 条线全过，但不是 1..27 排列 ⇒ 落在 4 维盲区。"
                           "校验层在这一步失效：沿零空间的任何偏移都不会被看见，"
                           "无法唯一还原（方向见 `null` 子命令）。")
        return res

    broken_cells = [lines[li] for li in broken]
    seen, plans = set(), []
    for k in range(1, maxk + 1):
        sets = [s for s in _hitting_sets(broken_cells, k) if len(s) == k]
        for s in sets:
            ok, free, x, basis = explain(state, s, lines, tgt)
            if not ok:
                continue
            for d, need in _variants(s, x, basis, span):
                fixed = [state[i] + d.get(i, 0) for i in range(NC)]
                if need and line_sums(fixed, lines) != [tgt] * len(lines):
                    continue
                key = tuple(fixed)
                if key in seen:
                    continue
                perm = is_permutation(fixed)
                if want_perm and not perm:
                    continue
                seen.add(key)
                edits = [{"cell": i, "coord": coord(i), "old": state[i],
                          "new": fixed[i], "delta": fixed[i] - state[i]}
                         for i in range(NC) if fixed[i] != state[i]]
                plans.append({"fixed": fixed, "edits": edits, "nchg": len(edits),
                              "mag": sum(abs(e["delta"]) for e in edits),
                              "perm": perm, "free": free})
        # 最小 k 一旦有解就停：k+1 格必然不是「改得最少」
        if plans:
            break

    plans.sort(key=lambda p: (not p["perm"], p["nchg"], p["mag"], p["free"]))
    res["n_solutions"] = len(plans)
    res["plans"] = plans[:limit]
    if not plans:
        res["note"] = ("在 ≤%d 格内找不到修正方案（要求修完是排列：%s）。"
                       "可能篡改格数更多（试 --maxk 4），或目标线和不等于 %d"
                       "（试 --sum），或输入本就不是排列（试 --no-perm）。"
                       % (maxk, "是" if want_perm else "否", tgt))
    elif len(plans) == 1:
        res["note"] = "解唯一。"
    else:
        res["note"] = ("共 %d 个方案，按「改的格数少 → 改动量小 → 保排列」排序，"
                       "列出前 %d 个。" % (len(plans), min(limit, len(plans))))
    return res


def report_fix(state, res):
    """修正报告走 stderr，stdout 只留 27 个数 —— 这样 `fix | check` 天然可用。"""
    W = sys.stderr.write
    W("目标线各 = %d（%s）\n" % (res["target"], res["target_reason"]))
    W("破线 %d / %d    要求修完仍是 1..27 排列：%s\n"
      % (res["broken"], len(LINES31), "是" if res["want_perm"] else "否"))
    W("-" * 58 + "\n")
    for n, p in enumerate(res["plans"], 1):
        W("方案 %d：改 %d 格，总改动量 %d，自由度 %d%s\n"
          % (n, p["nchg"], p["mag"], p["free"], "（唯一解）" if p["free"] == 0 else ""))
        for e in p["edits"]:
            W("  #%-2d (%d,%d,%d)  %4d → %-4d  %+d\n"
              % (e["cell"], e["coord"][0], e["coord"][1], e["coord"][2],
                 e["old"], e["new"], e["delta"]))
        if not p["edits"]:
            W("  无需改动。\n")
        c = check(p["fixed"], LINES31, res["target"], maxk=1)
        W("  验算：破 %d 条线；1..27 排列：%s\n"
          % (len(c["lines_broken"]), "是" if c["permutation"] else "否"))
    W("-" * 58 + "\n")
    W(res["note"] + "\n")


# ---------------------------------------------------------------- 输出

def _v(x):
    return int(x) if isinstance(x, Fraction) and x.denominator == 1 else (
        float(x) if isinstance(x, Fraction) else x)


def print_check(state, res, maxk=3):
    print("输入：27 个整数")
    for x in range(3):
        layers = []
        for y in range(3):
            layers.append(" ".join("%3d" % state[idx(x, y, z)] for z in range(3)))
        print("  x=%d  %s" % (x, "  |  ".join(layers)))
    print()
    print("目标线和：%d   （%s）" % (res["target"], res["target_reason"]))
    print("1..27 排列：%s" % ("是" if res["permutation"] else "否"))
    print()

    nb = len(res["lines_broken"])
    print("%d 条线：%d 通过 / %d 破" % (res["lines_total"], res["lines_total"] - nb, nb))
    for b in res["lines_broken"]:
        print("  #%-2d %-28s 和=%d  差 %+d"
              % (b["line"], b["label"], b["sum"], b["diff"]))
    print()
    print("9 个平行面组：%d 破" % len(res["planes_broken"]))
    for p in res["planes_broken"]:
        print("  %s=%d 面  和=%d" % (p["axis"], p["level"], p["sum"]))
    print()

    loc = res["localize"]
    if loc is None:
        print("判定：31 条线全过。")
        if res["permutation"]:
            print("      ⇒ 合法幻立方。")
        else:
            print("      ⇒ 不合法。这不是 1..27 排列，却一条线都没破 ——")
            print("        说明改动落在了盲区里（见 `python magic31.py null`）。")
        return
    print("定位（逐 k 找最小可解释支撑集，上限 %d 格）：" % maxk)
    for t in loc["trace"]:
        print("  k=%d：命中集 %d 个，能解释 %d 个" % (t["k"], t["hitting"], t["explainable"]))
    if loc["k"] is None:
        print("  ⇒ 在 %d 格以内解释不了。可能改动 ≥%d 格，"
              "也可能有改动落在盲区（不在这几条破线上）。" % (maxk, maxk + 1))
        return
    print("  ⇒ 最少 %d 格。可行解 %d 个：" % (loc["k"], len(loc["sets"])))
    for s in loc["sets"]:
        parts = []
        for c, d in zip(s["support"], s["delta"]):
            parts.append("%d%s %+d" % (c, fmt_coord(c), d))
        extra = "解唯一" if s["free"] == 0 else "还差 %d 个自由变量（只定住了一部分）" % s["free"]
        print("     {%s}   %s" % (" ; ".join(parts), extra))
    if len(loc["sets"]) == 1 and loc["sets"][0]["free"] == 0:
        print("  ⇒ 定位确定。")
    else:
        print("  ⇒ 定位不确定：%d 个候选。" % len(loc["sets"]))


def print_null():
    rank, basis = blind_dirs(LINES31)
    dim = NC - rank
    print("31 条线的约束矩阵：31 x 27，秩 %d，零空间 %d 维。" % (rank, dim))
    print("以下每个向量加在任意数组上，31 条线的和都不变（逐条验算）：")
    print()
    for k, v in enumerate(basis, 1):
        iv = to_int_vec(v)
        A = incidence(LINES31)
        assert all(sum(A[li][c] * iv[c] for c in range(NC)) == 0
                   for li in range(len(LINES31))), "零空间基不自洽"
        big = [(c, iv[c]) for c in range(NC) if iv[c] != 0]
        print("  n%d  支撑 %d 格：%s" % (
            k, len(big),
            ", ".join("%d%s%+d" % (c, fmt_coord(c), w) for c, w in big)))
    print()
    v8 = corner_pattern(1)
    A = incidence(LINES31)
    ok8 = all(sum(A[li][c] * v8[c] for c in range(NC)) == 0 for li in range(len(LINES31)))
    print("8 角格棋盘符号扰动：在零空间里 = %s（支撑 %d 格）"
          % ("是" if ok8 else "否", sum(1 for x in v8 if x)))
    print("⇒ 「31 条线全过」只能证明改动落在 %d 维零空间里；零空间非零。"
          % dim)


# ---------------------------------------------------------------- 生成

_GF3_CACHE = None


def _all_gf3_cubes():
    """
    用 GF(3) 上的线性映射直接造幻立方 —— 不是搜索。

    令值 = 9*x1 + 3*x2 + x3 + 1，其中 (x1,x2,x3) = M·(a,b,c) mod 3。
    M 的 9 个元素全取 1 或 2（都非零）⇒ 沿任一轴走一步，三个输出位都循环
    0→1→2 ⇒ 每条轴向线的三个数字各取一遍 0,1,2 ⇒ 和三恒为 9*3+3*3+3+3 = 42。
    M 在 GF(3) 上可逆 ⇒ 27 个三元组被双射到 1..27 ⇒ 27 个值互异。
    剩下只要体对角线也成立 —— 512 个候选里恰好 6 个满足。
    """
    global _GF3_CACHE
    if _GF3_CACHE is not None:
        return _GF3_CACHE
    out = []
    for bits in range(512):
        M = [[1 + ((bits >> (i * 3 + j)) & 1) for j in range(3)] for i in range(3)]
        st = [0] * NC
        for a in range(3):
            for b in range(3):
                for c in range(3):
                    v = (a, b, c)
                    d = [sum(M[i][j] * v[j] for j in range(3)) % 3 for i in range(3)]
                    st[idx(a, b, c)] = 9 * d[0] + 3 * d[1] + d[2] + 1
        if sorted(st) == list(range(1, NC + 1)) and all(
                sum(st[i] for i in L) == 42 for L in LINES31):
            out.append(st)
    _GF3_CACHE = out
    return out


def gen_magic(seed=0):
    """返回一个（确定性的）合法幻立方。公式法，不搜索、不靠运气。"""
    cubes = _all_gf3_cubes()
    if not cubes:
        return None
    return list(cubes[seed % len(cubes)])


# ---------------------------------------------------------------- 自检

class Panel:
    def __init__(self):
        self.total = 0
        self.passed = 0
        self.rows = []
        self.fails = []

    def chk(self, name, cond, detail=""):
        self.total += 1
        ok = bool(cond)
        if ok:
            self.passed += 1
        else:
            self.fails.append(name)
        self.rows.append((ok, name, detail))
        print("  %s %s%s" % ("OK  " if ok else "FAIL", name,
                             ("   [" + str(detail) + "]") if detail != "" else ""))

    def report(self):
        print()
        print("=" * 68)
        print("自检结果：%d / %d 通过" % (self.passed, self.total))
        if self.fails:
            print("失败项：")
            for f in self.fails:
                print("  - " + f)
        else:
            print("失败项：无")
        return self.passed == self.total


def selftest(deep=False):
    P = Panel()
    print("magic31 自检")
    print("-" * 68)

    print("[1] 结构：31 条线、27 个格、签名")
    P.chk("轴向 27 + 体对角 4 = 31", len(AXIAL) == 27 and len(BODY) == 4
          and len(LINES31) == 31, "31")
    sig = [tuple(CELL_LINES[c]) for c in range(NC)]
    P.chk("27 个格的线签名两两互异",
          len(set(sig)) == NC, "%d 个互异 / %d 个格" % (len(set(sig)), NC))
    deg = [len(s) for s in sig]
    P.chk("度数分布：中心 7、8 角各 4、其余 18 个各 3",
          deg[idx(1, 1, 1)] == 7
          and all(len(CELL_LINES[idx(x, y, z)]) == 4
                  for x in (0, 2) for y in (0, 2) for z in (0, 2))
          and sorted(deg).count(3) == 18,
          "中心%d 角%d 其余%d" % (deg[idx(1, 1, 1)],
                                len(CELL_LINES[idx(0, 0, 0)]), sorted(deg).count(3)))
    P.chk("每条线 3 个格", all(len(L) == 3 for L in LINES31), "31 条")

    print()
    print("[2] 四种约束集的秩与零空间（精确有理数消元）")
    expect = [(31, 23, 4), (37, 26, 1), (43, 27, 0), (49, 27, 0)]
    for (n, r_exp, d_exp), lines in zip(expect, (LINES31, LINES37, LINES43, LINES49)):
        rank, basis = rank_and_null(incidence(lines), NC)
        P.chk("%d 条线 ⇒ 秩 %d / 零空间 %d" % (n, r_exp, d_exp),
              rank == r_exp and (NC - rank) == d_exp,
              "实测 秩%d 零%d" % (rank, NC - rank))
    r_mid, _ = rank_and_null(incidence(LINES31 + FACE_MID6), NC)
    P.chk("6 条中央切面对角是冗余的：31+6 仍为秩 23（这是最容易读错的一处）",
          r_mid == 23, "实测 秩%d" % r_mid)
    r3, _ = rank_and_null(incidence(LINES31 + FACE_HAND6[:3]), NC)
    P.chk("六面同手对角每加一条各升 1 秩（前 3 条 ⇒ 秩 25）",
          r3 == 25, "实测 秩%d" % r3)
    per = [rank_and_null(incidence(LINES31 + [L]), NC)[0] for L in FACE_MID6]
    P.chk("6 条中央切面对角逐条单独加，秩全部仍是 23（逐条都在行空间里）",
          all(r == 23 for r in per), "六条秩 = %s" % per)

    print()
    print("[3] 8 角格盲区：delta 取三个值，31 条线必须一条不破")
    cubes = _all_gf3_cubes()
    P.chk("GF(3) 公式法在 512 个线性映射中找出 6 个幻立方", len(cubes) == 6,
          "%d 个" % len(cubes))
    base = gen_magic(7)
    P.chk("取出的幻立方是 1..27 排列且 31 条线全 42",
          base is not None and is_permutation(base)
          and all(s == 42 for s in line_sums(base)),
          "排列%s / 破%d条" % (is_permutation(base) if base else "无",
                            sum(1 for s in line_sums(base) if s != 42) if base else -1))
    if base is None or not is_permutation(base):
        print("  幻立方不成立，后续依赖它的检查全部作废")
        return P.report()
    for delta in (1, 6, -6):
        v = corner_pattern(delta)
        st = [base[i] + v[i] for i in range(NC)]
        sums = line_sums(st)
        planes = [sum(st[i] for i in cells) for _, _, cells in PLANES]
        P.chk("delta=%+d：31 条线全 42、9 个面组全 126、数组已变" % delta,
              all(s == 42 for s in sums) and all(p == 126 for p in planes)
              and st != base,
              "破 %d 条 / 面组破 %d / 变 %s"
              % (sum(1 for s in sums if s != 42),
                 sum(1 for p in planes if p != 126), st != base))
    A = incidence(LINES31)
    P.chk("8 角格模式本身在零空间里（31 条逐条内积为 0）",
          all(sum(A[li][c] * corner_pattern(1)[c] for c in range(NC)) == 0
              for li in range(31)), "31/31")

    print()
    print("[4] 最小隐形扰动 = 8（必要条件筛选 + 零空间判定）")

    def enum_fixed_k(lines, k, count_nodes=None):
        n = len(lines)
        cm = [0] * NC
        for li, L in enumerate(lines):
            for c in L:
                cm[c] |= (1 << li)
        suf = [0] * (NC + 1)
        for i in range(NC - 1, -1, -1):
            suf[i] = suf[i + 1] | cm[i]
        cnt = [0] * n
        res = []
        chosen = []
        nodes = [0]

        def dead(next_i):
            for li in range(n):
                if cnt[li] == 1 and not (suf[next_i] >> li) & 1:
                    return True
            return False

        def dfs(i, need, depth):
            if need == 0:
                if all(c != 1 for c in cnt):
                    res.append(tuple(chosen))
                return
            if NC - i < need:
                return
            for j in range(i, NC - need + 1):
                m = cm[j]
                chosen.append(j)
                for li in range(n):
                    if (m >> li) & 1:
                        cnt[li] += 1
                nodes[0] += 1
                if not dead(j + 1):
                    dfs(j + 1, need - 1, depth + 1)
                for li in range(n):
                    if (m >> li) & 1:
                        cnt[li] -= 1
                chosen.pop()

        dfs(0, k, 0)
        if count_nodes is not None:
            count_nodes.append(nodes[0])
        return res

    # 剪枝等价性：小 k 时与全量暴力枚举逐个比对
    agree = True
    brute_total = 0
    kmax_eq = 6 if deep else 4
    for k in range(1, kmax_eq + 1):
        fast = set(enum_fixed_k(LINES31, k))
        slow = set()
        for comb in itertools.combinations(range(NC), k):
            cs = set(comb)
            brute_total += 1
            hit = [len(cs & set(L)) for L in LINES31]
            if all(h != 1 for h in hit):
                slow.add(comb)
        if fast != slow:
            agree = False
    P.chk("剪枝枚举 == 全量暴力枚举（k=1..%d，共 %d 个子集）" % (kmax_eq, brute_total),
          agree, "两法结果集合完全一致" if agree else "不一致，剪枝有错")

    small = 0
    for k in range(1, 8):
        small += len(enum_fixed_k(LINES31, k))
    P.chk("k<=7 没有任何子集能通过必要条件（Σ C(27,k) = 1,235,623，剪枝后命中 0）",
          small == 0, "命中 %d" % small)

    cand8 = enum_fixed_k(LINES31, 8)
    P.chk("k=8 通过必要条件的子集恰好 1 个（C(27,8) = 2,220,075 中）",
          len(cand8) == 1, "%d 个" % len(cand8))
    if len(cand8) == 1:
        S = cand8[0]
        corners = tuple(sorted(idx(x, y, z) for x in (0, 2) for y in (0, 2) for z in (0, 2)))
        P.chk("这个唯一候选就是 8 个角格", tuple(sorted(S)) == corners,
              "一致" if tuple(sorted(S)) == corners else "不是角格")
        sub = [[incidence(LINES31)[li][c] for c in S] for li in range(31)]
        rank, basis = rank_and_null(sub, 8)
        P.chk("该候选的零空间维数 = 1（隐形扰动只有一个方向）",
              len(basis) == 1, "秩 %d / 零空间 %d" % (rank, len(basis)))

    print()
    print("[5] 37 条线：解族只有 3 个不同值，永不可能是 1..27 排列")
    A37 = incidence(LINES37)
    ok, x0, basis, rank = solve(A37, [42] * len(LINES37), NC)
    P.chk("37 条线可解（存在线和全 42 的实解）", ok, "秩 %d" % rank)
    P.chk("37 条线零空间恰 1 维", ok and len(basis) == 1, "零 %d" % (len(basis) if ok else -1))
    if ok:
        n0 = basis[0]
        # 按 (x0_i, n0_i) 分组 —— 同一组的格在任意 t 下同值
        groups = {}
        for i in range(NC):
            groups.setdefault((x0[i], n0[i]), []).append(i)
        pairs = sorted((int(a), int(b)) for a, b in groups)
        P.chk("按斜率分组：x0/n0 只取 3 种组合（+t / 14 / 28−t）",
              pairs == [(0, 1), (14, 0), (28, -1)], str(pairs))
        counts = [len({x0[i] + t * n0[i] for i in range(NC)}) for t in range(-20, 21)]
        P.chk("t 取 −20..20 共 41 个整数：不同值个数最大恰为 3、从不出现 1..27 那么多个",
              max(counts) == 3 and max(counts) < 27,
              "min %d / max %d" % (min(counts), max(counts)))
        deg = [t for t, c in zip(range(-20, 21), counts) if c < 3]
        P.chk("退化只发生在孤立点 t=+14（三条仿射函数恰好撞在一起）",
              deg == [14], "退化点 %s" % deg)
        P.chk("因此 37 条线无 1..27 解：任何 t 下最多只有 3 个不同值",
              max(counts) < 27, "最多 %d 个不同值" % max(counts))

    print()
    print("[6] 43 / 49 条线：解唯一且全 14 ⇒ 与 1..27 矛盾")
    for n, lines in ((43, LINES43), (49, LINES49)):
        ok, x, basis, rank = solve(incidence(lines), [42] * len(lines), NC)
        P.chk("%d 条线：秩 27、解唯一" % n, ok and len(basis) == 0 and rank == 27,
              "秩 %d 零 %d" % (rank, len(basis) if ok else -1))
        if ok and len(basis) == 0:
            P.chk("%d 条线：唯一解是每格 14（用了重复值）" % n,
                  all(v == 14 for v in x), "全 %s" % ("14" if all(v == 14 for v in x) else "非14"))

    print()
    print("[7] 单格定位：27 个格 x 3 种偏差 = 81 例必须全部定位对")
    hit = 0
    for c in range(NC):
        for d in (1, -3, 5):
            st = list(base)
            st[c] += d
            r = localize(st, LINES31, 42, maxk=2)
            if r["k"] == 1 and len(r["sets"]) == 1 and r["sets"][0]["support"] == [c]:
                hit += 1
    P.chk("81 例单格篡改全部定位到正确格（含改后仍是排列/不是排列两种）",
          hit == 81, "%d/81" % hit)
    # 负对照：1 格解释不了的样例必须报「k>=2」，否则 explain() 可能是恒真的
    st2 = list(base)
    st2[0] += 5
    st2[26] -= 4
    rk1 = localize(st2, LINES31, 42, maxk=1)
    P.chk("负对照：两格反向改动 ⇒ k=1 必须无解（防 explain 恒真）",
          rk1["k"] is None, "k=%s，破 %d 条" % (rk1["k"], len(rk1["broken"])))
    rk2 = localize(st2, LINES31, 42, maxk=2)
    P.chk("同一负对照：升到 k=2 后恰有解，且支撑就是那两个格",
          rk2["k"] == 2 and any(set(s["support"]) == {0, 26} for s in rk2["sets"]),
          "k=%s 可行解 %d 个" % (rk2["k"], len(rk2["sets"])))

    print()
    print("[8] 检测：k=1..8 随机扰动，是否每次都有线破（漏检必须严格落在零空间）")
    rnd = random.Random(20261026)
    A31 = incidence(LINES31)
    miss = 0
    trials = 0
    fake = 0  # 未检出、但扰动不在零空间里 ⇒ 判据失效（真漏检）
    first_miss = None
    for k in range(1, 9):
        for _ in range(40):
            S = rnd.sample(range(NC), k)
            st = list(base)
            v = [0] * NC
            for c in S:
                d = rnd.choice([-9, -7, -5, -3, -2, -1, 1, 2, 3, 5, 7, 9])
                st[c] += d
                v[c] = d
            trials += 1
            if all(s == 42 for s in line_sums(st)):
                miss += 1
                if not all(sum(A31[li][c] * v[c] for c in range(NC)) == 0
                           for li in range(31)):
                    fake += 1
                if first_miss is None:
                    first_miss = S
    P.chk("%d 例随机扰动的真漏检数 = 0（未检出的必然严格落在零空间）"
          % trials, fake == 0,
          "未触发 %d 例 / 其中不在零空间 %d 例" % (miss, fake))
    if miss:
        P.chk("首个未触发样例的支撑大小与 [4] 的最小性不冲突（>=8）",
              len(first_miss) >= 8, "支撑 %d 格" % len(first_miss))

    print()
    print("[9] 判据活着：改一格必须报出该格所在的所有线，不多不少")
    st = list(base)
    st[0] += 1
    r = check(st, LINES31, 42)
    P.chk("单格 +1 ⇒ 破线条数 == 该格度数（%d）" % len(CELL_LINES[0]),
          len(r["lines_broken"]) == len(CELL_LINES[0]),
          "破 %d 条 / 该格在 %d 条线上" % (len(r["lines_broken"]), len(CELL_LINES[0])))
    st2 = list(base)
    st2[0] += 1
    st2[26] += 1
    r2 = check(st2, LINES31, 42)
    union = len(set(CELL_LINES[0]) | set(CELL_LINES[26]))
    P.chk("两格同向 +1 ⇒ 破线数 == 两条线集的并集大小（%d）" % union,
          len(r2["lines_broken"]) == union,
          "破 %d 条 / 并集 %d 条" % (len(r2["lines_broken"]), union))
    v8 = corner_pattern(3)
    st3 = [base[i] + v8[i] for i in range(NC)]
    r3 = check(st3, LINES31, 42)
    P.chk("8 角格扰动 ⇒ 校验器报「全过但不是排列」，不会误报成合法",
          r3["verdict"] == "pass_not_perm", r3["verdict"])

    print()
    print("[10] 变异测试：把判据改坏，看自检会不会红（不会红 = 假绿）")

    def judge31(st, target=42):
        return all(sum(st[i] for i in L) == target for L in LINES31)

    bad = list(base)
    bad[0] += 1
    P.chk("M1 判据能区分好坏输入：合法幻立方 True / 单格 +1 后 False",
          judge31(base) and not judge31(bad), "True → False")
    n41 = len(check(base, LINES31, 41)["lines_broken"])
    P.chk("M2 target 用 41 代 42 ⇒ 合法幻立方被判破 31 条（判据吃 target）",
          n41 == 31, "破 %d/31" % n41)
    zero = [0] * NC
    st_bad = [base[i] + zero[i] for i in range(NC)]
    P.chk("M3 把 8 角格模式换成零向量后，[3] 的「数组已变」断言会红（它有载荷）",
          st_bad == base, "换零向量后 st == base 成立")
    two = list(base)
    two[0] += 5
    two[26] -= 4
    bl = [set(LINES31[b["line"]]) for b in check(two, LINES31, 42)["lines_broken"]]
    common = set.intersection(*bl) if bl else set()
    P.chk("M4 负对照里没有任何格同时落在全部破线上 ⇒ k=1 从集合层面就不可能",
          len(bl) > 0 and len(common) == 0,
          "破线 %d 条 / 公共格 %d 个" % (len(bl), len(common)))
    okx, _, _, _ = explain(bad, [13], LINES31, 42)
    P.chk("M5 explain() 会拒绝错误支撑：把单格篡改的支撑硬说成中心格 13 ⇒ 无解",
          okx is False, "无解" if okx is False else "居然有解")

    print()
    print("[11] 修正：改最少的格恢复 31 条线（并独立复核修完仍是 1..27 排列）")

    fix_cases = [("k=1", [(13, 7)]), ("k=2", [(0, 5), (26, -4)]),
                 ("k=3", [(0, 5), (13, -3), (26, 2)])]
    back = lines_ok = perm_ok = uniq = True
    got = {}
    for name, edits in fix_cases:
        st = list(base)
        for c, d in edits:
            st[c] += d
        r = fix(st, LINES31, None, maxk=3, want_perm=True, limit=99)
        got[name] = st
        if not r["plans"]:
            back = lines_ok = perm_ok = uniq = False
            print("    %s：无解（不该发生）" % name)
            continue
        p = r["plans"][0]
        back = back and (p["fixed"] == base)
        lines_ok = lines_ok and all(sum(p["fixed"][i] for i in L) == 42
                                    for L in LINES31)
        perm_ok = perm_ok and is_permutation(p["fixed"])
        uniq = uniq and r["n_solutions"] == 1
    P.chk("1/2/3 格三组篡改都被还原成原幻立方（逐格比 27 个数）",
          back, "三组全等" if back else "有组不等")
    P.chk("还原后的数组 31 条线全 = 42（这里自己重算，不信任内部状态）",
          lines_ok, "31 条 x 3 加法")
    P.chk("还原后的数组是 1..27 排列", perm_ok, "sorted == 1..27")
    P.chk("k≤3 时修正解唯一 ⇒ 排列约束在这一档是冗余复核，不是筛子",
          uniq, "三组都只有 1 个方案")

    rp = fix(list(base), LINES31, None, 3, want_perm=True, limit=5)
    P.chk("合法输入 ⇒ 0 改动、0 破线、解唯一",
          len(rp["plans"]) == 1 and rp["plans"][0]["nchg"] == 0,
          "改 %d 格" % (rp["plans"][0]["nchg"] if rp["plans"] else -1))

    vb = corner_pattern(6)
    sb = [base[i] + vb[i] for i in range(NC)]
    rb = fix(sb, LINES31, None, 3, limit=5)
    P.chk("8 角格盲区 ⇒ fix 不给「修正」并明说是盲区（不假装能修）",
          (not rb["plans"]) and ("盲区" in rb["note"]), rb["note"][:22])

    s3 = list(base)
    s3[0] += 100
    r3 = fix(s3, LINES31, None, 3, limit=3)
    P.chk("有值跑出 1..27 ⇒ 自动放开排列约束，仍给可用修正（线全 = 42）",
          (not r3["want_perm"]) and bool(r3["plans"])
          and all(sum(p["fixed"][i] for i in L) == 42
                  for p in r3["plans"] for L in LINES31),
          "want_perm=%s 解数=%d" % (r3["want_perm"], r3["n_solutions"]))

    plans0 = fix(got["k=1"], LINES31, None, 3, want_perm=True, limit=1)["plans"]
    P.chk("edits 自洽：nchg == len(edits)，且每项 new−old == delta",
          bool(plans0) and plans0[0]["nchg"] == len(plans0[0]["edits"])
          and all(e["new"] - e["old"] == e["delta"] for e in plans0[0]["edits"]),
          ("%d 条改动" % len(plans0[0]["edits"])) if plans0 else "无解")

    print()
    print("[12] 库接口 magic31_api：别的项目一句话接上")
    try:
        import magic31_api as api
        api_ok, api_err = True, ""
    except Exception as ex:                     # noqa: BLE001
        api_ok, api_err = False, repr(ex)
    P.chk("magic31_api 可以 import（同目录门面，不含算法）", api_ok, api_err or "ok")
    if api_ok:
        sa = api.make(7)
        ta = list(sa)
        ta[13] += 7
        P.chk("api.ok / api.broken / api.repair 与内部实现同口径",
              sa == base and api.ok(sa) and (not api.ok(ta))
              and api.broken(ta) == [b["line"] for b in check(ta)["lines_broken"]]
              and api.repair(ta) == sa,
              "改 1 格 → 破 %d 条 → 修回" % len(api.broken(ta)))
        bva = corner_pattern(6)
        bsa = [sa[i] + bva[i] for i in range(NC)]
        P.chk("盲区上 api 三信号同时到位：ok=False / broken=[] / repair=None",
              (not api.ok(bsa)) and api.broken(bsa) == [] and api.repair(bsa) is None,
              "False / [] / None")

    return P.report()


# ---------------------------------------------------------------- 实测定位率

def measure(m=200, seed=20261026):
    base = gen_magic(7)
    if base is None:
        print("生成幻立方失败")
        return
    rnd = random.Random(seed)
    print("定位率实测（每档 %d 个随机样例，偏差取自 ±1..±9）" % m)
    print("%-4s %-10s %-10s %-10s" % ("k", "定位对", "定位率", "平均破线"))
    rows = []
    for k in range(1, 9):
        ok = 0
        bl = 0
        for _ in range(m):
            S = rnd.sample(range(NC), k)
            st = list(base)
            for c in S:
                st[c] += rnd.choice([-9, -7, -5, -3, -2, -1, 1, 2, 3, 5, 7, 9])
            bl += len([x for x in line_sums(st) if x != 42])
            r = localize(st, LINES31, 42, maxk=k + 1)
            if r["k"] == k and len(r["sets"]) == 1 and set(r["sets"][0]["support"]) == set(S):
                ok += 1
        rows.append((k, ok, 100.0 * ok / m, bl / m))
        print("%-4d %-10s %-10s %-10.1f" % (k, "%d/%d" % (ok, m), "%.1f%%" % (100.0 * ok / m), bl / m))
    return rows


# ---------------------------------------------------------------- 输入

def parse_numbers(text):
    return [int(x) for x in re.findall(r"-?\d+", text)]


def flatten(obj):
    if isinstance(obj, (list, tuple)):
        out = []
        for x in obj:
            out.extend(flatten(x) if isinstance(x, (list, tuple)) else [int(x)])
        return out
    return [int(obj)]


def read_state(args):
    if args.stdin or (args.words and args.words == ["-"]):
        txt = sys.stdin.read()
        return parse_numbers(txt), "stdin"
    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            txt = f.read()
        if args.file.lower().endswith(".json"):
            return flatten(json.loads(txt)), args.file
        return parse_numbers(txt), args.file
    if args.words:
        vals = []
        for w in args.words:
            vals.append(int(w))
        return vals, "命令行"
    return None, None


def print_state_grid(state):
    for x in range(3):
        rows = []
        for y in range(3):
            rows.append(" ".join("%3d" % state[idx(x, y, z)] for z in range(3)))
        print("  x=%d  %s" % (x, "  |  ".join(rows)))


# ---------------------------------------------------------------- demo

def demo():
    base = gen_magic(7)
    print("=" * 68)
    print("情形 1：合法幻立方")
    print("=" * 68)
    r = check(base, LINES31, None)
    print_check(base, r)
    print()
    print("=" * 68)
    print("情形 2：单格 +6")
    print("=" * 68)
    st = list(base)
    st[13] += 6
    print_check(st, check(st, LINES31, None, maxk=3))
    print()
    print("=" * 68)
    print("情形 3：8 角格隐形扰动（全绿，但数组已经变了）")
    print("=" * 68)
    v = corner_pattern(6)
    st = [base[i] + v[i] for i in range(NC)]
    print_check(st, check(st, LINES31, None, maxk=3))
    print()
    print("=" * 68)
    print("情形 4：两格同时改（1 格解释不了，必须升到 2 格）")
    print("=" * 68)
    st = list(base)
    st[0] += 5
    st[26] -= 4
    print_check(st, check(st, LINES31, None, maxk=3))
    print()
    print("=" * 68)
    print("情形 5：盲区方向（零空间基）")
    print("=" * 68)
    print_null()


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="magic31",
        description="3x3x3 幻立方 31 条线的独立校验器 / 定位器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="例子：\n"
               "  python magic31.py check 1 2 3 ... \n"
               "  python magic31.py check --file arr.txt\n"
               "  python magic31.py demo\n")
    sub = ap.add_subparsers(dest="cmd")

    c = sub.add_parser("check", help="校验 27 个数")
    c.add_argument("words", nargs="*")
    c.add_argument("--file")
    c.add_argument("--stdin", action="store_true")
    c.add_argument("--sum", type=int, default=None, dest="target_sum")
    c.add_argument("--maxk", type=int, default=3)
    c.add_argument("--json", action="store_true")

    fx = sub.add_parser("fix", help="输出修正后的数组（默认只打印，不动原文件）")
    fx.add_argument("words", nargs="*")
    fx.add_argument("--file")
    fx.add_argument("--stdin", action="store_true")
    fx.add_argument("--sum", type=int, default=None, dest="target_sum")
    fx.add_argument("--maxk", type=int, default=3)
    fx.add_argument("--no-perm", action="store_true",
                    help="不要求修完仍是 1..27 排列")
    fx.add_argument("--limit", type=int, default=5)
    fx.add_argument("--out", default=None, help="写入此文件（默认 stdout）")
    fx.add_argument("--json", action="store_true")

    sub.add_parser("gen", help="生成一个合法幻立方").add_argument("--seed", type=int, default=7)

    t = sub.add_parser("tamper", help="生成篡改样例")
    t.add_argument("--k", type=int, default=1)
    t.add_argument("--blind", action="store_true")
    t.add_argument("--seed", type=int, default=7)
    t.add_argument("--json", action="store_true")

    sub.add_parser("null", help="打印盲区基")
    sub.add_parser("lines", help="列出 31 条线")
    st = sub.add_parser("selftest", help="自检")
    st.add_argument("--deep", action="store_true")
    me = sub.add_parser("measure", help="实测定位率")
    me.add_argument("--m", type=int, default=200)
    sub.add_parser("demo", help="五种典型情形")

    args = ap.parse_args(argv)
    cmd = args.cmd or "demo"

    if cmd == "check":
        state, src = read_state(args)
        if state is None:
            ap.print_help()
            return 2
        if len(state) != NC:
            print("错误：需要 %d 个数，收到 %d 个（来源：%s）" % (NC, len(state), src))
            return 2
        res = check(state, LINES31, args.target_sum, args.maxk)
        if args.json:
            print(json.dumps({"state": state, "result": res}, ensure_ascii=False,
                             default=lambda o: _v(o), indent=2))
        else:
            print_check(state, res, args.maxk)
        if res["verdict"] == "broken":
            return 1
        return 0 if res["verdict"] == "pass" else 3

    if cmd == "fix":
        state, src = read_state(args)
        if state is None:
            ap.print_help()
            return 2
        if len(state) != NC:
            print("错误：需要 %d 个数，收到 %d 个（来源：%s）" % (NC, len(state), src))
            return 2
        res = fix(state, LINES31, args.target_sum, args.maxk,
                  want_perm=(False if args.no_perm else None), limit=args.limit)
        if args.json:
            print(json.dumps({"state": state, "result": res}, ensure_ascii=False,
                             default=_v, indent=2))
        else:
            report_fix(state, res)
        if not res["plans"]:
            # 全过但不是排列 = 落在盲区，与 check 的 3 保持一致；其余是「修不了」
            return 3 if res["broken"] == 0 else 4
        best = res["plans"][0]
        line = " ".join(str(v) for v in best["fixed"])
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(line + "\n")
            sys.stderr.write("已写入 %s（改 %d 格）\n" % (args.out, best["nchg"]))
        else:
            print(line)
        return 0

    if cmd == "gen":
        st = gen_magic(args.seed)
        if st is None:
            print("生成失败", file=sys.stderr)
            return 1
        print(" ".join(str(x) for x in st))
        print_state_grid(st)
        return 0

    if cmd == "tamper":
        base = gen_magic(args.seed)
        if base is None:
            print("生成失败", file=sys.stderr)
            return 1
        if args.blind:
            st = [base[i] + corner_pattern(6)[i] for i in range(NC)]
            note = "8 角格 ±6 隐形扰动"
        else:
            rnd = random.Random(args.seed * 31 + args.k)
            S = rnd.sample(range(NC), args.k)
            st = list(base)
            for c in S:
                st[c] += rnd.choice([-9, -5, -3, -2, -1, 1, 2, 3, 5, 9])
            note = "%d 格随机扰动 @ %s" % (args.k, sorted(S))
        if args.json:
            print(json.dumps({"state": st, "note": note}, ensure_ascii=False, indent=2))
        else:
            print("# " + note)
            print(" ".join(str(x) for x in st))
            print_state_grid(st)
        return 0

    if cmd == "null":
        print_null()
        return 0

    if cmd == "lines":
        for li, L in enumerate(LINES31):
            print("#%-2d %-30s %s" % (li, line_label(li),
                                      " ".join("%d%s" % (c, fmt_coord(c)) for c in L)))
        return 0

    if cmd == "selftest":
        ok = selftest(args.deep)
        return 0 if ok else 1

    if cmd == "measure":
        measure(args.m)
        return 0

    demo()
    return 0


if __name__ == "__main__":
    sys.exit(main())
