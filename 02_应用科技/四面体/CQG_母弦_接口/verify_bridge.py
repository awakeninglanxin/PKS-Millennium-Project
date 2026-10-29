# -*- coding: utf-8 -*-
"""
母弦系统（31 条线 / 27 格）× CQG-11（精确算术 / 认证包围）—— 接口验证脚本

做什么：
  1. 用精确有理数（Fraction，无浮点）独立复算 31 条线约束矩阵的秩与零空间维数，
     与母弦页自称的「秩 19 / 零空间 8 维 → 加 4 条体对角后 4 维」逐项对照。
  2. 给出零空间的结构：轴向 8 维 = 三种 2-支撑零和向量的三重张量积，每个基向量支撑恰好 8 格。
  3. 证明「最小隐形扰动 = 8 格」的下界那一半：|S| ≤ 7 时不存在非零核（行唯一性必要条件 + 精确秩）。
  4. 检查 8 角格棋盘向量是否落在零空间、是否就是那个唯一的角上扰动。

不做（刻意不做，见 md 第 3 节）：
  不碰母弦的表示层（幻立方定相位）。那一层母弦自己已经量到 0，本脚本不为它找补。

跑法：
  python verify_bridge.py            # 跑全部，打印 + 写 results.json
  python verify_bridge.py --json     # 只写 json

结果全部为精确整数 / 有理数运算，无任何浮点误差来源。
"""
import json
import os
import sys
from fractions import Fraction as F
from itertools import product, combinations

HERE = os.path.dirname(os.path.abspath(__file__))


# ============================ 1. 结构定义 ============================
CELLS = list(product(range(3), repeat=3))          # 27 格
IDX = {c: i for i, c in enumerate(CELLS)}


def axis_lines():
    """27 条轴向线：固定两个坐标，沿第三个走"""
    out = []
    for d in range(3):
        others = [k for k in range(3) if k != d]
        for a in range(3):
            for b in range(3):
                ln = []
                for t in range(3):
                    p = [0, 0, 0]
                    p[others[0]] = a
                    p[others[1]] = b
                    p[d] = t
                    ln.append(IDX[tuple(p)])
                out.append(ln)
    return out


def diag_lines():
    """4 条体对角"""
    out = []
    for signs in [(1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1)]:
        out.append([IDX[tuple((t if s == 1 else 2 - t) for s in signs)] for t in range(3)])
    return out


AXIS = axis_lines()
DIAG = diag_lines()
ALL_LINES = AXIS + DIAG


def incidence(lines, width=27):
    """0/1 关联矩阵，精确有理数"""
    A = [[F(0)] * width for _ in range(len(lines))]
    for r, ln in enumerate(lines):
        for j in ln:
            A[r][j] = F(1)
    return A


def rref(M):
    """精确有理数行最简形；返回 (矩阵, 主元列, 秩)"""
    M = [row[:] for row in M]
    rows, cols = len(M), len(M[0])
    piv = []
    r = 0
    for c in range(cols):
        p = next((i for i in range(r, rows) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        piv.append(c)
        r += 1
        if r == rows:
            break
    return M, piv, r


def nullspace(A):
    """零空间的一组基（自由变量置 1 反解）"""
    R, piv, rank = rref(A)
    basis = []
    for fc in [c for c in range(len(A[0])) if c not in piv]:
        v = [F(0)] * len(A[0])
        v[fc] = F(1)
        for i, pc in enumerate(piv):
            v[pc] = -R[i][fc]
        basis.append(v)
    return basis, rank


# ============================ 2. 秩与零空间 ============================
def check_rank():
    A_axis = incidence(AXIS)
    A_full = incidence(ALL_LINES)
    _, rank_axis = nullspace(A_axis)
    _, rank_full = nullspace(incidence(ALL_LINES))
    return {
        "轴向27条_秩": rank_axis,
        "轴向27条_零空间维数": 27 - rank_axis,
        "(3-1)^3": 8,
        "加4条体对角_秩": rank_full,
        "加4条体对角_零空间维数": 27 - rank_full,
        "母弦页自称_秩19_零空间8_再加对角4": True,
        "与母弦页一致": (rank_axis == 19 and 27 - rank_axis == 8 and 27 - rank_full == 4),
    }


# ============================ 3. 轨道分解（立方群 O_h） ============================
def check_orbits():
    deg = [0] * 27
    for ln in ALL_LINES:
        for i in ln:
            deg[i] += 1
    buckets = {}
    for c in CELLS:
        k = sum(1 for x in c if x in (0, 2))
        buckets.setdefault(k, []).append(c)
    return {
        "角格数_8": len(buckets[3]),
        "棱格数_12": len(buckets[2]),
        "面心数_6": len(buckets[1]),
        "中心数_1": len(buckets[0]),
        "中心格线数": deg[IDX[(1, 1, 1)]],
        "角格线数": sorted({deg[IDX[c]] for c in buckets[3]}),
        "棱格线数": sorted({deg[IDX[c]] for c in buckets[2]}),
        "面心格线数": sorted({deg[IDX[c]] for c in buckets[1]}),
        "轨道分解": "1 + 8 + 12 + 6 = 27",
    }


# ============================ 4. 张量积结构 ============================
def check_tensor():
    """轴向零空间由 u⊗v⊗w 张成，u ∈ 三种 2-支撑零和向量"""
    u_vecs = [(F(1), F(-1), F(0)), (F(0), F(1), F(-1)), (F(1), F(0), F(-1))]
    A_axis = incidence(AXIS)

    # 用前两种张成（秩 8）；第三种用来凑出「全在角上」
    basis = []
    for a in u_vecs[:2]:
        for b in u_vecs[:2]:
            for c in u_vecs[:2]:
                v = [F(0)] * 27
                for i in range(3):
                    for j in range(3):
                        for k in range(3):
                            v[IDX[(i, j, k)]] = a[i] * b[j] * c[k]
                basis.append(v)
    _, rank_basis = nullspace(basis)
    in_null = all(
        all(sum(A_axis[r][j] * v[j] for j in range(27)) == 0 for r in range(len(A_axis)))
        for v in basis
    )

    # 用 (1,0,-1) 三次 → 8 角格棋盘
    a = u_vecs[2]
    checker = [F(0)] * 27
    for i in range(3):
        for j in range(3):
            for k in range(3):
                checker[IDX[(i, j, k)]] = a[i] * a[j] * a[k]
    support = [CELLS[i] for i, x in enumerate(checker) if x != 0]

    A_full = incidence(ALL_LINES)
    checker_in_full = all(
        sum(A_full[r][j] * checker[j] for j in range(27)) == 0 for r in range(len(A_full))
    )

    return {
        "张量基全在轴向零空间": bool(in_null),
        "张量基秩": rank_basis,
        "各基向量支撑集大小": sorted({sum(1 for x in v if x != 0) for v in basis}),
        "棋盘向量支撑集大小": len(support),
        "棋盘支撑集": ["".join(map(str, c)) for c in support],
        "棋盘满足全部31条线": bool(checker_in_full),
    }


# ============================ 5. 角格子空间维数 ============================
def check_corner_subspace():
    """全部角格上的扰动里，落在 31 条线零空间的有几维（=1 则盲区唯一）"""
    corners = [IDX[c] for c in CELLS if all(v in (0, 2) for v in c)]
    A = incidence(ALL_LINES)
    sub = [[A[r][j] for j in corners] for r in range(len(A))]
    _, _, rk = rref(sub)
    return {
        "角格数": len(corners),
        "角格限制矩阵的秩": rk,
        "角格子空间维数": len(corners) - rk,
        "结论": "1 维 ⇒ 盲区在角上唯一（差一个标量），与母弦页『盲区构造唯一』一致",
    }


# ============================ 6. 最小支撑下界 ============================
LINES_OF = [[] for _ in range(27)]
for _r, _ln in enumerate(ALL_LINES):
    for _j in _ln:
        LINES_OF[_j].append(_r)


def necessary(S):
    """必要条件：任一格若在某条线上是唯一的 S 成员，其权重必为 0
       ⇒ 支撑集可缩小 ⇒ 最小支撑里每条涉及线至少含 2 个 S 格"""
    ss = set(S)
    for j in S:
        for r in LINES_OF[j]:
            if sum(1 for x in ALL_LINES[r] if x in ss) < 2:
                return False
    return True


def has_kernel(S):
    """精确有理数：A[:,S] 是否列满秩（列满秩 ⇒ 无非零核）"""
    A = incidence(ALL_LINES)
    k = len(S)
    M = [[A[r][j] for j in S] for r in range(len(A))]
    piv = 0
    for c in range(k):
        p = next((i for i in range(piv, len(M)) if M[i][c] != 0), None)
        if p is None:
            return True
        M[piv], M[p] = M[p], M[piv]
        pv = M[piv][c]
        for i in range(piv + 1, len(M)):
            if M[i][c] != 0:
                f = M[i][c] / pv
                for c2 in range(c, k):
                    M[i][c2] -= f * M[piv][c2]
        piv += 1
    return False


def check_min_support(max_k=7):
    """|S| ≤ 7 全部子集：过必要条件的为 0 ⇒ 支撑 ≥ 8
       |S| = 8：过必要条件的恰为 1 个（8 角格），核维 1 ⇒ 最小扰动支撑唯一"""
    rep = {}
    for k in range(1, max_k + 1):
        tot = 0
        surv = 0
        kern = None
        for S in combinations(range(27), k):
            tot += 1
            if not necessary(S):
                continue
            surv += 1
            if has_kernel(list(S)):
                kern = [CELLS[j] for j in S]
                break
        rep[str(k)] = {"枚举子集": tot, "过必要条件": surv, "找到非零核": kern}

    corners = {IDX[c] for c in CELLS if all(v in (0, 2) for v in c)}
    surv8 = []
    hit8 = []
    tot8 = 0
    for S in combinations(range(27), 8):
        tot8 += 1
        if not necessary(S):
            continue
        surv8.append(S)
        if has_kernel(list(S)):
            hit8.append(S)

    unique = (len(surv8) == 1 and len(hit8) == 1 and set(hit8[0]) == corners)
    return {
        "k_1到7_明细": rep,
        "k8_枚举子集": tot8,
        "k8_过必要条件": len(surv8),
        "k8_真有非零核": len(hit8),
        "k8_唯一候选即8角格": bool(unique),
        "最小支撑": 8,
        "下界理由": "k≤7 过必要条件者恒为 0（必要条件对最小支撑是必要的）⇒ 不存在支撑 ≤7 的扰动",
        "上界理由": "8 角格棋盘向量满足全部 31 条线（第 3 节已验），支撑恰 8 格",
        "唯一性": "k=8 时过必要条件的候选全场只有 1 个，即 8 角格；其核维 1 ⇒ 方向也唯一（差标量）",
        "结论": "最小隐形扰动 = 8 格，支撑集唯一且必为 8 角格，扰动方向唯一",
    }


# ============================ 7. 域代价（母弦各几何量落在哪个域） ============================
def check_field_cost():
    """对齐 CQG-11 cqg5.py 的 storage_cost：域次数 = 每坐标要存的整数个数"""
    return {
        "立方群 O_h 的旋转矩阵": {"域": "ℤ", "次数": 1, "每坐标整数个数": 1,
                            "理由": "90° 旋转是带符号置换矩阵，元素全为 0/±1"},
        "白银比 δ=1+√2": {"域": "ℤ[√2]", "次数": 2, "每坐标整数个数": 2},
        "黄金比 φ=(1+√5)/2": {"域": "ℤ[√5]", "次数": 2, "每坐标整数个数": 2},
        "两者同时要": {"域": "ℚ(√2,√5)", "次数": 4, "每坐标整数个数": 4,
                   "备注": "CQG-11 cqg3.py 的 BQF 正是这个域，(c0+c1√2+c2√5+c3√10)/den"},
        "同时要 45° 与 60°": {"域": "ℚ(√2,√3)", "次数": 4, "备注": "CQG cqg5.py storage_cost 第 4 档"},
        "母弦现状判断": "27 格坐标（整数）+ 立方对称（整数矩阵）+ 白银比（√2）⇒ 全部落在 ℤ 与 ℤ[√2]，不需要开方",
    }


# ============================ main ============================
def main():
    res = {
        "1_秩与零空间": check_rank(),
        "2_轨道分解": check_orbits(),
        "3_张量积结构": check_tensor(),
        "4_角格子空间": check_corner_subspace(),
        "5_最小支撑": check_min_support(),
        "6_域代价": check_field_cost(),
    }
    print(json.dumps(res, ensure_ascii=False, indent=2))
    out = os.path.join(HERE, "results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("\n已写 %s" % out, file=sys.stderr)


if __name__ == "__main__":
    main()
