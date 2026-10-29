# -*- coding: utf-8 -*-
"""
「核对方向」到底能不能提高 d ？

三件事分开算：
  A. 杨辉三角：横向和 2^n 与浅对角线和 F_{n+1} —— 确认两个恒等式，并判断它们是不是"一对"
  B. 3x3x3：轴向 27 条 / +体对角 4 条 / +面对角 12 条，d 各是多少
  C. 斐波那契型「稠密递推」约束的 d —— 这才是黄金比真正待的地方
  D. 加权不变性：权重从全 1 换成斐波那契 / 随机，d 变不变
  E. 上界：同样 27 变量、4 维零空间，编码理论的 Singleton 界给多少

最小支撑 d = ker A 里非零向量的最小支撑大小。
求解用「必要条件剪枝 + 精确有理数判秩」：
  必要条件 —— 某条线在支撑集里只碰到 1 个变量 ⇒ 该线之和 = 那一项 ≠ 0 ⇒ 矛盾。
"""
from fractions import Fraction as F
from itertools import product
import json, sys, time

# ============================================================ A. 杨辉三角
def pascal(nmax):
    rows = [[1]]
    for i in range(1, nmax + 1):
        p = rows[-1]
        rows.append([1] + [p[j] + p[j + 1] for j in range(len(p) - 1)] + [1])
    return rows

ROWS = pascal(18)


def horiz_sums():
    return [sum(r) for r in ROWS]


def shallow_diag_sums():
    """第 n 行的浅对角线和：sum_k C(n-k, k)，即 C(n,0)+C(n-1,1)+C(n-2,2)+..."""
    out = []
    for n, row in enumerate(ROWS):
        s = 0
        k = 0
        while n - k >= k:
            s += ROWS[n - k][k]
            k += 1
        out.append(s)
    return out


def fibs(n):
    a, b, out = 1, 1, []
    for _ in range(n):
        out.append(a)
        a, b = b, a + b
    return out


# ============================================================ 通用：最小支撑
def rref_rank(cols, n_rows, mod=None):
    """cols: list of 列向量（每个长度 n_rows）。返回秩。"""
    M = [[c[i] for c in cols] for i in range(n_rows)]  # n_rows x k
    rows, k = n_rows, len(cols)
    piv = 0
    for c in range(k):
        p = None
        for i in range(piv, rows):
            if M[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        M[piv], M[p] = M[p], M[piv]
        pv = M[piv][c]
        if mod is None:
            for i in range(piv + 1, rows):
                if M[i][c] != 0:
                    f = F(M[i][c]) / pv
                    for c2 in range(c, k):
                        M[i][c2] -= f * M[piv][c2]
        else:
            inv = pow(int(pv), -1, mod)
            for i in range(piv + 1, rows):
                if M[i][c] != 0:
                    f = int(M[i][c]) * inv % mod
                    for c2 in range(c, k):
                        M[i][c2] = (M[i][c2] - f * M[piv][c2]) % mod
        piv += 1
        if piv == rows:
            break
    return piv


def has_kernel(S, A, mod=None):
    """A 的列限制到 S 是否有非零核"""
    k = len(S)
    cols = [[A[r][j] for r in range(len(A))] for j in S]
    return rref_rank(cols, len(A), mod) < k


def min_support(n, lines, weights=None, mod=None, kmax=14, verbose=True):
    """返回 (d, 一个最小支撑)。weights: 与 lines 同长的权重列表，缺省全 1。"""
    m = len(lines)
    if weights is None:
        weights = [[1] * len(ln) for ln in lines]
    A = [[0] * n for _ in range(m)]
    for r, ln in enumerate(lines):
        for t, j in enumerate(ln):
            A[r][j] = weights[r][t]

    lines_of = [[] for _ in range(n)]
    for r, ln in enumerate(lines):
        for j in ln:
            lines_of[j].append(r)

    undec = [len(ln) for ln in lines]
    cnt = [0] * m
    chosen = []

    def dfs(x, need):
        if need == 0:
            return all(c != 1 for c in cnt)
        if n - x < need:
            return False
        # 分支1：不选 x
        bad = False
        for r in lines_of[x]:
            undec[r] -= 1
            if undec[r] == 0 and cnt[r] == 1:
                bad = True
        if not bad and dfs(x + 1, need):
            for r in lines_of[x]:
                undec[r] += 1
            return True
        for r in lines_of[x]:
            undec[r] += 1
        # 分支2：选 x
        bad = False
        for r in lines_of[x]:
            undec[r] -= 1
            cnt[r] += 1
            if undec[r] == 0 and cnt[r] == 1:
                bad = True
        chosen.append(x)
        if not bad and dfs(x + 1, need - 1):
            chosen.pop()
            for r in lines_of[x]:
                undec[r] += 1
                cnt[r] -= 1
            return True
        chosen.pop()
        for r in lines_of[x]:
            undec[r] += 1
            cnt[r] -= 1
        return False

    for k in range(2, kmax + 1):
        chosen.clear()
        for r in range(m):
            undec[r] = len(lines[r])
            cnt[r] = 0
        # 枚举所有过必要条件的 k 子集，逐个判秩
        sol = []
        hit = []

        def enum(x, need):
            if hit:
                return
            if need == 0:
                if has_kernel(list(sol), A, mod):
                    hit.extend(sol)
                return
            if n - x < need:
                return
            # 不选
            bad = False
            for r in lines_of[x]:
                undec[r] -= 1
                if undec[r] == 0 and cnt[r] == 1:
                    bad = True
            if not bad:
                enum(x + 1, need)
            for r in lines_of[x]:
                undec[r] += 1
            if hit:
                return
            # 选
            bad = False
            for r in lines_of[x]:
                undec[r] -= 1
                cnt[r] += 1
                if undec[r] == 0 and cnt[r] == 1:
                    bad = True
            sol.append(x)
            if not bad:
                enum(x + 1, need - 1)
            sol.pop()
            for r in lines_of[x]:
                undec[r] += 1
                cnt[r] -= 1

        t0 = time.time()
        enum(0, k)
        if verbose:
            print("    k=%-2d 用时 %.2fs" % (k, time.time() - t0), file=sys.stderr)
        if hit:
            return k, sorted(hit)
    return None, None


# ============================================================ B. 3x3x3 线族
def cube3d():
    cells = list(product(range(3), repeat=3))
    idx = {c: i for i, c in enumerate(cells)}
    fam = {}

    axis = []
    for d in range(3):
        o = [k for k in range(3) if k != d]
        for a in range(3):
            for b in range(3):
                axis.append([idx[tuple(t if k == d else (a if k == o[0] else b)
                                       for k in range(3))] for t in range(3)])
    fam["轴向 27"] = axis

    body = []
    for s in [(1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1)]:
        body.append([idx[tuple(t if x == 1 else 2 - t for x in s)] for t in range(3)])
    fam["+体对角 4"] = axis + body

    face = []
    for fixed in range(3):
        for val in (0, 2):
            others = [k for k in range(3) if k != fixed]
            for flip in (0, 1):
                ln = []
                for t in range(3):
                    p = [0, 0, 0]
                    p[fixed] = val
                    p[others[0]] = t
                    p[others[1]] = (2 - t) if flip else t
                    ln.append(idx[tuple(p)])
                face.append(ln)
    fam["+面对角 12"] = axis + body + face

    # 只加面对角、不加体对角，看是谁在起作用
    fam["轴向+面对角(不含体对角)"] = axis + face

    return fam


def check_board(axis):
    """8 角格棋盘：在每条线上的和是否为 0"""
    cells = list(product(range(3), repeat=3))
    idx = {c: i for i, c in enumerate(cells)}
    d = [0] * 27
    for c in cells:
        if all(v in (0, 2) for v in c):
            d[idx[c]] = 1 if sum(1 for v in c if v == 2) % 2 == 0 else -1
    return d


# ============================================================ C. 斐波那契链
def fib_chain(N):
    """变量 x0..xN，约束 x_n - x_{n-1} - x_{n-2} = 0，n=2..N"""
    lines, weights = [], []
    for n in range(2, N + 1):
        lines.append([n, n - 1, n - 2])
        weights.append([1, -1, -1])
    return lines, weights, N + 1


def adj_chain(N):
    """变量 x0..xN，约束 x_n - x_{n-1} = 0"""
    lines, weights = [], []
    for n in range(1, N + 1):
        lines.append([n, n - 1])
        weights.append([1, -1])
    return lines, weights, N + 1


def ring(N):
    """环：x_n = x_{n-1}，最后 x_0 = x_N，形成闭环"""
    lines, weights, _n = adj_chain(N)
    lines.append([0, N])
    weights.append([1, -1])
    return lines, weights, N + 1


# ============================================================ 主
def main():
    out = {}

    # ---- A
    hs = horiz_sums()
    ds = shallow_diag_sums()
    fs = fibs(len(ROWS) + 2)
    a = {
        "横向和 2^n": hs[:11],
        "浅对角线和": ds[:11],
        "F_{n+1}": [fs[n + 1] for n in range(11)],
        "浅对角线和 == F_{n+1}": all(ds[i] == fs[i + 1] for i in range(len(ds))),
        "横向和 == 2^n": all(hs[i] == 2 ** i for i in range(len(hs))),
        "横向和与 d=2^r 的关系": "d(r)=2^r 与「第 r 行和」是同一个数 2^r 的两种算法，不是两个量",
    }
    idxlist = [i for i in range(len(ds)) if i > 0 and ds[i] in [2 ** j for j in range(20)]]
    a["同时是 2 的幂的浅对角线和"] = [(i, ds[i]) for i in idxlist]
    out["A_杨辉三角"] = a

    # ---- B
    fam = cube3d()
    b = {}
    board = check_board(None)
    for name, lines in fam.items():
        ok = all(sum(board[j] for j in ln) == 0 for ln in lines)
        A = [[1 if j in ln else 0 for j in range(27)] for ln in lines]
        rank = rref_rank([[A[r][j] for r in range(len(A))] for j in range(27)], len(A))
        if rank == 27:
            d, sup = "inf(满秩)", None
        else:
            d, sup = min_support(27, lines, kmax=27, verbose=False)
        b[name] = {"线数": len(lines), "秩": rank, "零空间维数": 27 - rank, "d": d,
                    "角格棋盘是否合法": bool(ok),
                    "最小支撑": [[i // 9, (i // 3) % 3, i % 3] for i in sup] if sup else None}
        print("B  %-26s 线数=%-3d 秩=%-3d 零空间=%-3d d=%-8s 棋盘合法=%s"
              % (name, len(lines), rank, 27 - rank, d, ok), file=sys.stderr)
    out["B_立方线族"] = b

    # ---- C
    c = {}
    for N in (4, 6, 8, 10, 12):
        lines, w, n = fib_chain(N)
        d, sup = min_support(n, lines, weights=w, kmax=n, verbose=False)
        c["斐波那契链 N=%d" % N] = {"变量": n, "约束": len(lines), "零空间维数": n - (len(lines)),
                                    "d": d}
    for N in (4, 6, 8):
        lines, w, n = adj_chain(N)
        d, sup = min_support(n, lines, weights=w, kmax=n, verbose=False)
        c["相邻差分链 N=%d" % N] = {"变量": n, "d": d}
        lines2, w2, n2 = ring(N)
        d2, _ = min_support(n2, lines2, weights=w2, kmax=n2, verbose=False)
        c["闭环环 N=%d" % N] = {"变量": n2, "d": d2}
    out["C_递推链"] = c
    print("C  %s" % json.dumps(c, ensure_ascii=False), file=sys.stderr)

    # ---- D 加权不变性
    fam_axis = fam["轴向 27"]
    d1, _ = min_support(27, fam_axis, kmax=12, verbose=False)
    fibw = [[fs[t] for t in range(len(ln))] for ln in fam_axis]
    d2, _ = min_support(27, fam_axis, weights=fibw, kmax=12, verbose=False)
    # 每条线按「位置」取 1, φ 的连分数逼近 3/2, 5/3 —— 用整数比避免浮点
    w3 = [
        [[3, 2, 1], [2, 3, 1], [1, 2, 3]][d]
        for d in range(3)
        for _ in range(9)
    ]
    d3, _ = min_support(27, fam_axis, weights=w3, kmax=12, verbose=False)
    out["D_加权不变性"] = {
        "全 1 权重 d": d1,
        "斐波那契权重 d": d2,
        "1/2/3 型权重 d": d3,
        "结论": "权重非零即可，d 不变（r=1 时任意两格都能配平 ⇒ 张量积结构保持）",
    }
    print("D  全1=%s 斐波那契=%s 1/2/3=%s" % (d1, d2, d3), file=sys.stderr)

    # ---- E 上界
    out["E_界"] = {
        "母弦": {"n": 27, "k": 4, "d_实际": 8, "Singleton界 n-k+1": 27 - 4 + 1,
                  "差距": (27 - 4 + 1) / 8},
        "说明": "Singleton 界 d ≤ n-k+1 对任意线性码成立；8 远未到界，说明 0/1 稀疏约束不是好的码族",
    }

    print(json.dumps(out, ensure_ascii=False, indent=2))
    return out


if __name__ == "__main__":
    r = main()
    with open("direction_vs_density.json", "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
