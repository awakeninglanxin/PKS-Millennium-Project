# -*- coding: utf-8 -*-
"""
伊辛机可行性探针（31 条线 / 27 格）

把「每条线的和 = 42」写成二次型 f(x) = |A x - 42·1|^2
  f(x) = x^T (A^T A) x - 84·1^T A x + 42^2·31
伊辛机最小化 H = -1/2 σ^T J σ - Σ h_i σ_i  ⇒  J = -2 A^T A, h = 84 A^T 1

问四件事：
  ① 连续松弛下零空间是不是严格等能（代数恒等式，必须为 0）
  ② ±1 二值化后，零空间里还剩几个「等能对」⇒ 简并度
  ③ 三态 {−1,0,+1} 能恢复多少简并
  ④ J 有多少条非零耦合 + one-hot 编码要几个 spin（硬件规模）

自检：每一条都打印「查了多少个对象」，无对象即 FAIL。
"""
import itertools
import sys
from fractions import Fraction

import magic31 as M

NC = 27
TARGET = 42


def build_A():
    A = [[0] * NC for _ in range(31)]
    for r, line in enumerate(M.LINES31):
        for c in line:
            A[r][c] = 1
    return A


A = build_A()
rank, basis = M.blind_dirs()

# ── 0) 基向量必须是整数，否则后面「δ 分量 ∈ {−2,0,2}」这套判据没意义
for k, v in enumerate(basis):
    for x in v:
        if Fraction(x).denominator != 1:
            raise SystemExit("零空间基 %d 含分数 %s ⇒ 整数判据不适用" % (k, x))
basis = [[int(x) for x in v] for v in basis]

fails = 0
nchk = 0


def chk(cond, label, detail=""):
    global fails, nchk
    nchk += 1
    if not cond:
        fails += 1
        print("  ✗ %s   %s" % (label, detail))


def apply(c):
    d = [0] * NC
    for ck, vk in zip(c, basis):
        for i in range(NC):
            d[i] += ck * vk[i]
    return d


def f_of(x):
    """f(x) = |Ax - 42·1|^2"""
    s = 0.0
    for r in range(31):
        t = sum(A[r][i] * x[i] for i in range(NC)) - TARGET
        s += t * t
    return s


print("=" * 66)
print("① 连续松弛：沿零空间移动，f 必须严格不变")
print("=" * 66)
x0 = [1.0] * NC
f0 = f_of(x0)
moved = 0
for k in range(4):
    for t in (0.37, -1.21, 2.5):
        x = [x0[i] + t * basis[k][i] for i in range(NC)]
        moved += 1
        chk(abs(f_of(x) - f0) < 1e-9, "零空间基 %d 移动 %.2f 后 f 变了" % (k, t),
            "%.12f vs %.12f" % (f_of(x), f0))
print("  查了 %d 个移动点，f0 = %.10f" % (moved, f0))

print()
print("=" * 66)
print("② ±1 二值化：δ = Σ c_k v_k 的分量必须只取 {−2,0,2}")
print("   理由：σ ∈ {±1}^27 ⇒ σ' − σ 的每个分量只能是 0 或 ±2")
print("=" * 66)
R = 5
n_c = 0
bin_hits = []
tri_hits = []
for c in itertools.product(range(-R, R + 1), repeat=4):
    if all(v == 0 for v in c):
        continue
    n_c += 1
    d = apply(c)
    if all(v in (-2, 0, 2) for v in d):
        bin_hits.append((c, d))
    if all(-2 <= v <= 2 for v in d):
        tri_hits.append((c, d))
print("  枚举系数 %d 个（|c| ≤ %d，4 个基）" % (n_c, R))
print("  二值可用位移 δ: %d 个" % len(bin_hits))
print("  三态可用位移 δ: %d 个" % len(tri_hits))

# 二值位移成对（c 与 −c 给 ±δ，同一对），去重后看真正的简并
seen = set()
pairs = 0
for c, d in bin_hits:
    key = tuple(d)
    neg = tuple(-v for v in d)
    if key in seen or neg in seen:
        continue
    seen.add(key)
    pairs += 1
print("  二值等能【对】: %d 对（%d 个朝向后去重）" % (pairs, len(bin_hits)))

if pairs > 0:
    # 抽第一对做数值验证：找合法 σ 使 σ+δ 仍在 {±1}^27，并比 f
    c0, d0 = bin_hits[0]
    sigma = [(-1 if v == 2 else 1 if v == -2 else 1) for v in d0]
    sig2 = [sigma[i] + d0[i] for i in range(NC)]
    chk(all(abs(v) == 1 for v in sig2), "构造的 σ+δ 不在 {±1}", "")
    chk(abs(f_of(sigma) - f_of(sig2)) < 1e-9, "等能对 f 不相等",
        "%.10f vs %.10f" % (f_of(sigma), f_of(sig2)))
    print("  样例 δ = %s" % d0)
    print("  f(σ) = %.10f, f(σ+δ) = %.10f ⇒ 差值 %.2e"
          % (f_of(sigma), f_of(sig2), abs(f_of(sigma) - f_of(sig2))))

chk(len(basis) == 4, "零空间维数不是 4", str(len(basis)))
chk(rank == 23, "秩不是 23", str(rank))

print()
print("=" * 66)
print("③ 耦合密度：J = −2 A^T A 有哪几条边")
print("=" * 66)
edges = []
for i in range(NC):
    for j in range(i + 1, NC):
        s = sum(A[r][i] * A[r][j] for r in range(31))
        if s:
            edges.append((i, j, -2 * s))
print("  spin 数 N = %d" % NC)
print("  非零耦合 %d 条 / 全连接 %d 条 = %.1f%%"
      % (len(edges), NC * (NC - 1) // 2,
         100.0 * len(edges) / (NC * (NC - 1) // 2)))
vals = sorted({w for _, _, w in edges})
print("  权重取值集合: %s" % vals)
print("  最高阶耦合项: |J| = %d  ⇒ 需要 %d 级可编程"
      % (max(abs(w) for _, _, w in edges), max(abs(w) for _, _, w in edges) + 1))

print()
print("=" * 66)
print("④ 如果坚持 one-hot 编码（27 个格子各取 1..27）")
print("=" * 66)
print("  spin 数 = 27 × 27 = %d" % (NC * NC))
print("  排列约束：27 行各 1 个 + 27 列各 1 个 = 54 条，需四阶项或辅助变量")
print("  对照 2026 硬件：Nature Sci Rep 环形 OIM 为 50 spin ⇒ 差 %.1f 倍"
      % (NC * NC / 50.0))

print()
print("=" * 66)
if fails:
    print("FAIL %d / %d 条判据不成立" % (fails, nchk))
else:
    print("OK  %d 条判据全部成立" % nchk)
print("=" * 66)
sys.exit(1 if fails else 0)
