# -*- coding: utf-8 -*-
"""
A 档（第二版）：Kuramoto + SHIL 退火仿真，与线性代数、随机采样三方对拍。

模型（COBI 标准形式；SHIL 取负号使稳定点落在 0 与 pi）：
    dθ_i/dt = ω_i + K Σ_j J_ij sin(θ_j − θ_i) − I(t) sin(2θ_i)
    I(t) 从 I0 线性升到 I1（退火：先让耦合决定构型，再锁相）
二值化：σ_i = sign(cos θ_i)

代数基准：
    J_ij = −2 (AᵀA)_ij (i≠j),  H = −Σ_{i<j} J_ij σ_iσ_j,  |Aσ|² = H + Σdeg = H + 93
    全 +1 : |Aσ|² = 279, H = 186
    下界 : 线和 ∈ {−3,−1,1,3} ⇒ |Aσ|² ≥ 31, H ≥ −62

三方对照（本轮核心）：
    动力学（退火 / 不退火）  vs  随机采样  —— 如果随机不比动力学差，物理计算是负收益
"""
import itertools
import math
import random
import sys
import time

import magic31 as M

NC = 27
A = [[0] * NC for _ in range(31)]
for r, line in enumerate(M.LINES31):
    for c in line:
        A[r][c] = 1

DEG = [sum(A[r][i] for r in range(31)) for i in range(NC)]
SUM_DEG = sum(DEG)

NBR = [[] for _ in range(NC)]
for i in range(NC):
    for j in range(NC):
        if i == j:
            continue
        s = sum(A[r][i] * A[r][j] for r in range(31))
        if s:
            NBR[i].append((j, -2.0 * s))
N_EDGE = sum(len(x) for x in NBR) // 2

fails = 0
nchk = 0


def chk(cond, label, detail=""):
    global fails, nchk
    nchk += 1
    if not cond:
        fails += 1
        print("  X %s   %s" % (label, detail))


def line_sums(sig):
    return [sum(sig[i] for i in line) for line in M.LINES31]


def absA2(sig):
    return float(sum(s * s for s in line_sums(sig)))


def H_of(sig):
    s = 0.0
    for i in range(NC):
        for j, wij in NBR[i]:
            if j > i:
                s += wij * sig[i] * sig[j]
    return -s


def deriv(th, w, K, I):
    d = [0.0] * NC
    for i in range(NC):
        acc = 0.0
        ti = th[i]
        for j, wij in NBR[i]:
            acc += wij * math.sin(th[j] - ti)
        d[i] = w[i] + K * acc - I * math.sin(2.0 * ti)
    return d


def run(seed, T=40.0, dt=0.005, K=1.0, I0=0.0, I1=30.0, wvar=0.0):
    rnd = random.Random(seed)
    th = [rnd.uniform(0.0, 2.0 * math.pi) for _ in range(NC)]
    w = [rnd.gauss(0.0, wvar) if wvar > 0 else 0.0 for _ in range(NC)]
    nstep = max(1, int(round(T / dt)))
    for step in range(nstep):
        I = I0 + (I1 - I0) * (step / float(nstep))
        k1 = deriv(th, w, K, I)
        th2 = [th[i] + 0.5 * dt * k1[i] for i in range(NC)]
        k2 = deriv(th2, w, K, I)
        th3 = [th[i] + 0.5 * dt * k2[i] for i in range(NC)]
        k3 = deriv(th3, w, K, I)
        th4 = [th[i] + dt * k3[i] for i in range(NC)]
        k4 = deriv(th4, w, K, I)
        th = [th[i] + dt / 6.0 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i])
              for i in range(NC)]
    return th


def binarize(th):
    return [1 if math.cos(t) > 0 else -1 for t in th]


def bin_err(th):
    return max(abs(math.sin(t)) for t in th)


def sweep(tag, seeds, **kw):
    sols = {}
    t0 = time.time()
    be = 0.0
    for sd in seeds:
        th = run(sd, **kw)
        be = max(be, bin_err(th))
        sg = binarize(th)
        key = tuple(sg)
        if key in sols:
            sols[key]["hit"] += 1
        else:
            sols[key] = {"e": absA2(sg), "hit": 1}
    vals = sorted(s["e"] for s in sols.values())
    print("  [%s] %d 次 → %d 个不同解 | 最优 %.0f | 中位 %.0f | 残差 %.4f | %.1f s"
          % (tag, len(list(seeds)), len(sols), vals[0],
             vals[len(vals) // 2], be, time.time() - t0))
    print("     能量分布 %s" % vals)
    return sols, vals


print("=" * 70)
print("0) 代数基准自检")
print("=" * 70)
print("  27 spin · %d 条耦合 · Σdeg = %d" % (N_EDGE, SUM_DEG))
ones = [1] * NC
chk(abs(absA2(ones) - 279.0) < 1e-9, "全 +1 的 |Aσ|² 不是 279", str(absA2(ones)))
chk(abs(H_of(ones) - 186.0) < 1e-9, "全 +1 的 H 不是 186", str(H_of(ones)))
rnd = random.Random(7)
ident_ok = 0
for _ in range(200):
    sg = [rnd.choice((-1, 1)) for _ in range(NC)]
    if abs(absA2(sg) - (H_of(sg) + SUM_DEG)) < 1e-9:
        ident_ok += 1
chk(ident_ok == 200, "恒等式 |Aσ|² = H + Σdeg 不成立", "%d/200" % ident_ok)
print("  恒等式：200 个随机 σ 上 %d/200 成立" % ident_ok)
print("  下界 |Aσ|² ≥ 31 ⇔ H ≥ −62")

print()
print("=" * 70)
print("1) 随机采样基线（不看任何动力学，纯撒点）")
print("=" * 70)
t0 = time.time()
N_RAND = 200000
best_rand = 1e9
hist = {}
r2 = random.Random(2026)
for _ in range(N_RAND):
    sg = [1 if r2.getrandbits(1) else -1 for _ in range(NC)]
    e = absA2(sg)
    if e < best_rand:
        best_rand = e
    hist[e] = hist.get(e, 0) + 1
print("  %d 个随机 σ：最优 |Aσ|² = %.0f （下界 31）| %.1f s"
      % (N_RAND, best_rand, time.time() - t0))
print("  分布前 6 档: %s"
      % sorted(hist.items(), key=lambda kv: kv[0])[:6])

print()
print("=" * 70)
print("2) 不退火（I 恒为 30）—— 完全钉死相位")
print("=" * 70)
hard = list(range(12))
s_hard, v_hard = sweep("不退火", hard, I0=30.0, I1=30.0)

print()
print("=" * 70)
print("3) 退火（I 从 0 线性升到 30）")
print("=" * 70)
s_ann, v_ann = sweep("退火", hard, I0=0.0, I1=30.0)

print()
print("=" * 70)
print("4) 慢退火（T 加倍）")
print("=" * 70)
s_slow, v_slow = sweep("慢退火", hard, I0=0.0, I1=30.0, T=80.0)

print()
print("=" * 70)
print("5) 三方判决")
print("=" * 70)
print("  随机采样最好   : %.0f" % best_rand)
print("  动力学·不退火  : %.0f" % v_hard[0])
print("  动力学·退火    : %.0f" % v_ann[0])
print("  动力学·慢退火  : %.0f" % v_slow[0])
chk(v_ann[0] <= best_rand, "退火后还不如随机撒点 ⇒ 物理计算负收益",
    "%.0f > %.0f" % (v_ann[0], best_rand))
chk(v_ann[0] <= v_hard[0], "退火反而更差 ⇒ 退化曲线画反了",
    "%.0f > %.0f" % (v_ann[0], v_hard[0]))

print()
print("=" * 70)
print("6) 对拍：零空间位移在物理上不可分辨")
print("=" * 70)
rank, basis = M.blind_dirs()
basis = [[int(x) for x in v] for v in basis]
legal = []
seen = set()
for c in itertools.product(range(-3, 4), repeat=4):
    if all(v == 0 for v in c):
        continue
    d = tuple(sum(ck * vk[i] for ck, vk in zip(c, basis)) for i in range(NC))
    if any(v not in (-2, 0, 2) for v in d):
        continue
    neg = tuple(-v for v in d)
    if d in seen or neg in seen:
        continue
    seen.add(d)
    legal.append((c, d))
print("  合法位移（分量 ∈ {−2,0,2}）共 %d 个" % len(legal))

tested = 0
same = 0
for c, d in legal:
    # 构造与 d 相容的 σ：d=+2 处 σ 必为 −1，d=−2 处必为 +1，d=0 处任取
    for fill in itertools.product((-1, 1), repeat=sum(1 for v in d if v == 0)):
        sg = []
        k = 0
        for v in d:
            if v == 2:
                sg.append(-1)
            elif v == -2:
                sg.append(1)
            else:
                sg.append(fill[k])
                k += 1
        sg2 = [sg[i] + d[i] for i in range(NC)]
        if any(abs(v) != 1 for v in sg2):
            chk(False, "构造的 σ+δ 不在 {±1}", "")
            continue
        tested += 1
        if line_sums(sg) == line_sums(sg2):
            same += 1
        chk(abs(absA2(sg2) - absA2(sg)) < 1e-9, "位移后能量变了", "")
chk(tested > 0, "一个组合都没测到 ⇒ 判据空转（无对象即 FAIL）", "")
chk(same == tested, "存在位移使 31 条线和改变", "%d/%d" % (same, tested))
print("  测了 %d 组 (σ, σ+δ)" % tested)
print("  31 条线和完全不变: %d/%d" % (same, tested))
print("  ⇒ 这些构型在物理机上不可区分：线和相同、能量相同、只是格子值差 2")

print()
print("=" * 70)
if fails:
    print("FAIL %d / %d" % (fails, nchk))
else:
    print("OK  %d 条判据全部成立" % nchk)
print("=" * 70)
sys.exit(1 if fails else 0)
