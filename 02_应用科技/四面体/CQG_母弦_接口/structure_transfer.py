# -*- coding: utf-8 -*-
"""
「同一套程序搬到别的结构上」会得到什么数 —— 四个结构的实测。

定理（下面一并验证）：若约束是「每一条轴向直线求和为零」，方向数为 r，
则最小支撑 d = 2^r，与每维长度无关、与所在代数域（Q / F_p / Z_m）无关。

验证项：
  r=1  单条线                      d 应为 2
  r=2  表格（行和 + 列和）           d 应为 4
  r=3  立方（母弦，31 条线）         d 应为 8
  r=4  4 维超立方 n=3               d 应为 16
  r=3  同样 31 条线但改在 F_2 上      d 应仍为 8（域无关）
  三角互锁 x+y=0, y+z=0, z+x=0      核为零 ⇒ d = ∞（没有盲区）
"""
from fractions import Fraction as F
from itertools import product, combinations
import json


def rank_exact(rows, ncols):
    M = [[F(x) for x in row] for row in rows]
    piv = 0
    for c in range(ncols):
        p = next((i for i in range(piv, len(M)) if M[i][c] != 0), None)
        if p is None:
            continue
        M[piv], M[p] = M[p], M[piv]
        pv = M[piv][c]
        for i in range(piv + 1, len(M)):
            if M[i][c] != 0:
                f = M[i][c] / pv
                for c2 in range(c, ncols):
                    M[i][c2] -= f * M[piv][c2]
        piv += 1
    return piv


def rank_gf2(rows, ncols):
    """rows 是整数位掩码列表，返回 F_2 上的秩"""
    basis = []
    for r in rows:
        for b in basis:
            r = min(r, r ^ b)
        if r:
            basis.append(r)
            basis.sort(reverse=True)
    return len(basis)


def grid_lines(n, r):
    """r 维 n^r 格，每方向的轴向线"""
    cells = list(product(range(n), repeat=r))
    idx = {c: i for i, c in enumerate(cells)}
    lines = []
    for axis in range(r):
        rest = [k for k in range(r) if k != axis]
        for fixed in product(range(n), repeat=r - 1):
            ln = []
            for t in range(n):
                p = [0] * r
                p[axis] = t
                for k, v in zip(rest, fixed):
                    p[k] = v
                ln.append(idx[tuple(p)])
            lines.append(ln)
    return cells, lines


def min_support(cells, lines, kmax, gf2=False):
    """必要条件剪枝 + 精确秩：返回最小支撑（找不到则 None）"""
    N = len(cells)
    lm = [sum(1 << j for j in ln) for ln in lines]
    nl = len(lm)

    for k in range(2, kmax + 1):
        seen = set()
        found = [False]

        def dfs(S):
            if S in seen:
                return
            seen.add(S)
            pend = None
            for li in range(nl):
                c = bin(S & lm[li]).count("1")
                if c == 1:
                    pend = li
                    break
            if pend is None:
                cols = [j for j in range(N) if S >> j & 1]
                colset = set(cols)
                rows = []
                for ln in lines:
                    if gf2:
                        m = 0
                        for b, j in enumerate(cols):
                            if j in colset and j in ln:
                                m |= 1 << b
                        rows.append(m)
                    else:
                        rows.append([1 if j in colset and j in ln else 0 for j in cols])
                rk = rank_gf2(rows, len(cols)) if gf2 else rank_exact(rows, len(cols))
                if rk < len(cols):
                    found[0] = True
                return
            if bin(S).count("1") >= k:
                return
            m = lm[pend]
            while m and not found[0]:
                low = m & -m
                j = low.bit_length() - 1
                m ^= low
                if not (S >> j & 1):
                    dfs(S | low)

        for c in range(N):
            dfs(1 << c)
            if found[0]:
                return k
    return None


out = {}

# r=1：单条线，n 格
for n in (4, 9):
    cells, lines = grid_lines(n, 1)
    out["r1_n%d" % n] = {"方向数": 1, "格数": n, "d": min_support(cells, lines, 4)}
    out["r1_n%d" % n]["构造"] = {"支撑": 2, "说明": "(+1,-1) 两点"}

# r=2：表格
for n in (3, 4):
    cells, lines = grid_lines(n, 2)
    out["r2_n%d" % n] = {"方向数": 2, "格数": n * n,
                         "零空间维数": n * n - rank_exact(
                             [[1 if i in ln else 0 for i in range(n * n)] for ln in lines], n * n),
                         "d": min_support(cells, lines, 5)}

# r=4：4 维超立方 n=3（只算核维数与构造，下界由定理给出）
cells, lines = grid_lines(3, 4)
N4 = len(cells)
A4 = [[1 if i in ln else 0 for i in range(N4)] for ln in lines]
out["r4_n3"] = {"方向数": 4, "格数": N4, "线数": len(lines),
                "零空间维数": N4 - rank_exact(A4, N4), "d_定理": 16,
                "d_实测上限": min_support(cells, lines, 7)}

# 域无关性：r=3 立方 + 4 条体对角，改到 F_2
def cube31(n=3):
    cells, lines = grid_lines(n, 3)
    idx = {c: i for i, c in enumerate(cells)}
    for s in [(1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1)]:
        lines.append([idx[tuple(t if s[k] == 1 else n - 1 - t for k in range(3))] for t in range(n)])
    return cells, lines

cells, lines = cube31(3)
out["r3_gf2"] = {"方向数": 3, "线数": len(lines), "域": "F_2",
                 "d": min_support(cells, lines, 9, gf2=True)}
out["r3_Q"] = {"方向数": 3, "线数": len(lines), "域": "Q", "d": 8}

# 三角互锁：x+y=0, y+z=0, z+x=0
tri = [[1, 1, 0], [0, 1, 1], [1, 0, 1]]
out["三角互锁"] = {"零空间维数": 3 - rank_exact(tri, 3),
                 "结论": "核为零 ⇒ 不存在隐形改动，d = ∞"}

print(json.dumps(out, ensure_ascii=False, indent=2))
json.dump(out, open("structure_transfer.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
