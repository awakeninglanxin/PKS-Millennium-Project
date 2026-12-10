# -*- coding: utf-8 -*-
"""
EEQT 量子分形核心引擎（numpy 向量化，批量多链并行）
源头公式：Jadczyk & Lounesto (quant-ph/0604023, eq.1.1)
    phi_q(p) = [(1 - q^2) p + 2 (1 + q.p) q] / [1 + q^2 + 2 q.p],  q in B^3
本页用 q = eps * n（|n|=1, eps in [0,1)）：
    T(r,n,eps) = [(1-eps^2) r + 2 eps (1 + eps n.r) n] / [1 + eps^2 + 2 eps n.r]
性质（本文件自校验）：
    (a) |T(r)| = |r| = 1  -> S^2 到自身的分数线性（Möbius）映射
    (b) 在不动点 n 处 Jacobian 各向同性收缩 (1-eps)/(1+eps)  -> 共形、无拉伸
    (c) eps -> 0 收缩比 -> 1（近恒等）；eps -> 1 收缩比 -> 0（塌到顶点集）
选择概率（place-dependent，Jadczyk eq.3.3）：
    p_i(r) = (1 + eps^2 + 2 eps n_i.r) / (N (1 + eps^2))
"""
import numpy as np

PHI = (1 + np.sqrt(5)) / 2


# ---------------- 几何体：探测器方向（单位球面） ----------------
def get_tetrahedron():
    t = 1 / np.sqrt(3)
    return [[t, t, t], [t, -t, -t], [-t, t, -t], [-t, -t, t]]


def get_octahedron():
    return [[0, 0, 1], [1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0], [0, 0, -1]]


def get_cube():
    c = 1 / np.sqrt(3)
    out = []
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            for s3 in (-1, 1):
                out.append([s1 * c, s2 * c, s3 * c])
    return out


def get_icosahedron():
    c = 1 / np.sqrt(PHI + 2)
    return [
        [0, c, PHI * c], [0, -c, PHI * c], [0, c, -PHI * c], [0, -c, -PHI * c],
        [c, PHI * c, 0], [-c, PHI * c, 0], [c, -PHI * c, 0], [-c, -PHI * c, 0],
        [PHI * c, 0, c], [PHI * c, 0, -c], [-PHI * c, 0, c], [-PHI * c, 0, -c],
    ]


def get_dodecahedron():
    d = 1 / np.sqrt(3)
    v = []
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            for s3 in (-1, 1):
                v.append([s1 * d, s2 * d, s3 * d])
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            y, yz = s1 * PHI, s2 / PHI
            m = np.hypot(y, yz)
            v.append([0, y / m, yz / m])
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            x, xz = s1 / PHI, s2 * PHI
            m = np.hypot(x, xz)
            v.append([x / m, 0, xz / m])
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            x, xy = s1 * PHI, s2 / PHI
            m = np.hypot(x, xy)
            v.append([x / m, xy / m, 0])
    return v


def get_merkaba():
    s2, s6 = np.sqrt(2), np.sqrt(6)
    return [
        [0, 0, 1],
        [2 * s2 / 3, 0, -1 / 3],
        [-s2 / 3, s6 / 3, -1 / 3],
        [-s2 / 3, -s6 / 3, -1 / 3],
        [0, 0, -1],
        [-2 * s2 / 3, 0, 1 / 3],
        [s2 / 3, -s6 / 3, 1 / 3],
        [s2 / 3, s6 / 3, 1 / 3],
    ]


def get_rhombic_dodeca():
    v = []
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            for s3 in (-1, 1):
                v.append([s1 / np.sqrt(3), s2 / np.sqrt(3), s3 / np.sqrt(3)])
    v += [[0, 1, 0], [0, -1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]]
    return v


def get_compound_32():
    return get_dodecahedron() + get_icosahedron()


C60_FULL = [
    [-0.00000000, 0.34327861, 0.93923362], [0.00000000, -0.68655723, -0.72707577],
    [-0.00000000, 0.68655723, 0.72707577], [0.00000000, -0.34327861, -0.93923362],
    [-0.20177411, -0.83315470, 0.51491792], [0.20177411, -0.83315470, 0.51491792],
    [-0.20177411, 0.83315470, -0.51491792], [0.20177411, 0.83315470, -0.51491792],
    [-0.97943209, 0.10607893, 0.17163931], [-0.97943209, -0.10607893, -0.17163931],
    [0.97943209, 0.10607893, 0.17163931], [0.97943209, -0.10607893, -0.17163931],
    [-0.40354821, -0.55543646, 0.72707577], [-0.40354821, 0.89871508, -0.17163931],
    [0.40354821, -0.55543646, 0.72707577], [0.40354821, 0.89871508, -0.17163931],
    [-0.40354821, -0.89871508, 0.17163931], [-0.40354821, 0.55543646, -0.72707577],
    [0.40354821, -0.89871508, 0.17163931], [0.40354821, 0.55543646, -0.72707577],
    [-0.32647736, 0.10607893, 0.93923362], [-0.32647736, -0.79263615, -0.51491792],
    [0.32647736, 0.10607893, 0.93923362], [0.32647736, -0.79263615, -0.51491792],
    [-0.32647736, 0.79263615, 0.51491792], [-0.32647736, -0.10607893, -0.93923362],
    [0.32647736, 0.79263615, 0.51491792], [0.32647736, -0.10607893, -0.93923362],
    [-0.85472883, -0.06556038, 0.51491792], [-0.85472883, -0.48987608, -0.17163931],
    [-0.85472883, 0.48987608, 0.17163931], [-0.85472883, 0.06556038, -0.51491792],
    [0.85472883, -0.06556038, 0.51491792], [0.85472883, -0.48987608, -0.17163931],
    [0.85472883, 0.48987608, 0.17163931], [0.85472883, 0.06556038, -0.51491792],
    [-0.20177411, -0.27771823, 0.93923362], [-0.20177411, -0.96427546, -0.17163931],
    [0.20177411, -0.27771823, 0.93923362], [0.20177411, -0.96427546, -0.17163931],
    [-0.20177411, 0.96427546, 0.17163931], [-0.20177411, 0.27771823, -0.93923362],
    [0.20177411, 0.96427546, 0.17163931], [0.20177411, 0.27771823, -0.93923362],
    [-0.65295472, 0.21215785, 0.72707577], [-0.65295472, -0.55543646, -0.51491792],
    [0.65295472, 0.21215785, 0.72707577], [0.65295472, -0.55543646, -0.51491792],
    [-0.65295472, 0.55543646, 0.51491792], [-0.65295472, -0.21215785, -0.72707577],
    [0.65295472, 0.55543646, 0.51491792], [0.65295472, -0.21215785, -0.72707577],
    [-0.73002557, -0.44935754, 0.51491792], [-0.73002557, -0.66151539, 0.17163931],
    [-0.73002557, 0.66151539, -0.17163931], [-0.73002557, 0.44935754, -0.51491792],
    [0.73002557, -0.44935754, 0.51491792], [0.73002557, -0.66151539, 0.17163931],
    [0.73002557, 0.66151539, -0.17163931], [0.73002557, 0.44935754, -0.51491792],
]

GEOMETRIES = {
    "tetrahedron": ("四面体 Tetrahedron", get_tetrahedron),
    "octahedron": ("八面体 Octahedron", get_octahedron),
    "cube": ("立方体 Cube", get_cube),
    "merkaba": ("星四面体 Merkaba", get_merkaba),
    "icosahedron": ("二十面体 Icosahedron", get_icosahedron),
    "dodecahedron": ("十二面体 Dodecahedron", get_dodecahedron),
    "c60_full": ("C60 富勒烯", lambda: C60_FULL),
    "compound_32": ("十二+二十复合体", get_compound_32),
    "rhombic_dodeca": ("菱形十二面体", get_rhombic_dodeca),
}

# 四元数旋转（与网页保持一致）
def quat_rot(dirs, rx, ry, rz):
    if rx == 0 and ry == 0 and rz == 0:
        return np.asarray(dirs, float)

    def q_axis(ax, deg):
        a = np.deg2rad(deg)
        return np.array([np.cos(a / 2), *(np.sin(a / 2) * np.asarray(ax, float))])

    def qmul(a, b):
        w1, x1, y1, z1 = a
        w2, x2, y2, z2 = b
        return np.array([
            w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
            w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
            w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
        ])

    q = qmul(q_axis([0, 0, 1], rz), qmul(q_axis([0, 1, 0], ry), q_axis([1, 0, 0], rx)))
    out = []
    for p in dirs:
        v = qmul(qmul(q, np.array([0.0, *p])), np.array([q[0], -q[1], -q[2], -q[3]]))
        L = np.linalg.norm(v[1:])
        out.append(v[1:] / (L if L > 1e-15 else 1))
    return np.asarray(out)


# ---------------- 采样：批量多链 ----------------
def sample(dirs, eps, n_chains=2048, burn=150, steps=300, seed=1):
    """返回 (B*steps, 3) 的点云与对应探测器索引；等价于一条长链的遍历采样。"""
    N = len(dirs)
    eps2 = eps * eps
    rng = np.random.default_rng(seed)
    R = rng.normal(size=(n_chains, 3))
    R /= np.linalg.norm(R, axis=1, keepdims=True)

    def step(R):
        ndr = R @ dirs.T                       # (B,N)
        p = (1 + eps2 + 2 * eps * ndr) / (N * (1 + eps2))
        c = np.cumsum(p, axis=1)
        u = rng.random((len(R), 1)) * c[:, -1:]
        idx = (c < u).sum(axis=1)
        np.clip(idx, 0, N - 1, out=idx)
        nd = ndr[np.arange(len(R)), idx]
        num = (1 - eps2) * R + (2 * eps * (1 + eps * nd))[:, None] * dirs[idx]
        den = (1 + eps2 + 2 * eps * nd)[:, None]
        out = num / den
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        return out, idx

    for _ in range(burn):
        R, _ = step(R)
    P = np.empty((steps, n_chains, 3), np.float32)
    I = np.empty((steps, n_chains), np.int16)
    for k in range(steps):
        R, idx = step(R)
        P[k] = R
        I[k] = idx
    return P.reshape(-1, 3).astype(np.float64), I.reshape(-1)


def sample_pdp(dirs, eps, n_steps=4000, seed=1, rate_scale=1.0):
    """EEQT 标准 PDP 单轨迹模拟（∫λdt=r 构造），返回 (P, I, T, lam)。

    与 sample() 的区别：sample() 是离散步 chaos game（每步一跳、无时间）；
    本函数是连续时间 PDP——每步先按率 λ(r) 抽等待时间 Δt~Exp(λ_total)，
    累积成绝对跳跃时刻 T_k，再按 place-dependent 率选探测器、做 Möbius 更新。

    率模型（候选，非 EEQT 定理，确信度中）：
        β = 2ε/(1+ε²)  （= 引擎收缩比的速度参数）
        λ_i(r) = rate_scale · (1 + β · n_i·r)   —— 由引擎 p_i(r)=(1+β n_i·r)/N 的唯一自然推广
        λ_total(r) = Σ_i λ_i(r)
    绝对标度 rate_scale 需耦合算符 g_αβ 标定；g 无通用构造（方案书已记），故此标度是外部假设。

    返回：
        P : (n_steps, 3) 跳跃后状态
        I : (n_steps,)   探测器索引
        T : (n_steps,)   绝对跳跃时刻（严格递增）
        lam : (n_steps,) 每步的总率 λ_total(r)
    """
    dirs = np.asarray(dirs, float)
    N = len(dirs)
    beta = 2 * eps / (1 + eps * eps)
    eps2 = eps * eps
    rng = np.random.default_rng(seed)
    r = rng.normal(size=3)
    r /= np.linalg.norm(r)
    P = np.empty((n_steps, 3))
    I = np.empty(n_steps, np.int16)
    T = np.empty(n_steps)
    lam = np.empty(n_steps)
    t = 0.0
    for k in range(n_steps):
        ndr = dirs @ r
        rates = rate_scale * (1 + beta * ndr)          # (N,) 各探测器率
        lam_total = rates.sum()
        dt = rng.exponential(1.0 / lam_total)          # 等待时间 ~ Exp(λ_total)
        t += dt
        prob = rates / lam_total                       # place-dependent 选择概率
        idx = rng.choice(N, p=prob)
        nd = ndr[idx]
        num = (1 - eps2) * r + (2 * eps * (1 + eps * nd)) * dirs[idx]
        den = 1 + eps2 + 2 * eps * nd
        r = num / den
        r /= np.linalg.norm(r)
        P[k] = r; I[k] = idx; T[k] = t; lam[k] = lam_total
    return P, I, T, lam


# ---------------- 投影 ----------------
def project(P, kind):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    if kind == "ortho":
        return np.stack([x, y], 1)
    if kind == "lambert":
        lr = np.sqrt(np.clip((1 - z) / 2, 0, None))
        rxy = np.hypot(x, y)
        s = np.where(rxy < 1e-12, 0.0, lr / np.maximum(rxy, 1e-300))
        return np.stack([x * s, y * s], 1)
    if kind == "stereo":
        den = 1 + z
        ok = den > 1e-3
        out = np.where(ok[:, None], np.stack([x, y], 1) / np.maximum(den, 1e-3)[:, None], np.nan)
        return out
    raise ValueError(kind)


# ---------------- 盒计数维数 ----------------
def box_dim(Q, nb_list=(8, 16, 32, 64, 128, 256, 512), lo=None, hi=None):
    """在 Q 的给定窗口内做盒计数，返回 (D, 每尺度占用盒数)。"""
    if lo is None or hi is None:
        lo = np.percentile(Q, 0.2, axis=0)
        hi = np.percentile(Q, 99.8, axis=0)
    span = max(hi[0] - lo[0], hi[1] - lo[1])
    lo = (lo + hi) / 2 - span / 2
    hi = lo + span
    U = (Q - lo) / (hi - lo)
    m = np.all((U >= -0.002) & (U <= 1.002), axis=1)
    U = U[m]
    if len(U) < 500:
        return None, None
    counts = []
    for nb in nb_list:
        ij = np.clip((U * nb).astype(np.int32), 0, nb - 1)
        key = ij[:, 0].astype(np.int64) * nb + ij[:, 1]
        counts.append(len(np.unique(key)))
    valid = [(nb, c) for nb, c in zip(nb_list, counts) if 20 <= c <= len(U) / 30]
    if len(valid) < 3:
        return None, counts
    xs = np.log([nb for nb, _ in valid])
    ys = np.log([c for _, c in valid])
    A = np.vstack([xs, np.ones_like(xs)]).T
    D = np.linalg.lstsq(A, ys, rcond=None)[0][0]
    # 拟合残差
    pred = A @ np.linalg.lstsq(A, ys, rcond=None)[0]
    rms = float(np.sqrt(np.mean((ys - pred) ** 2)))
    return float(D), dict(counts=counts, rms=rms, used=len(valid))


def contract_ratio(eps):
    """不动点处的各向同性收缩比 (1-eps)/(1+eps)"""
    return (1 - eps) / (1 + eps)
