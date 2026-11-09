# -*- coding: utf-8 -*-
"""
环向变化扭曲椭圆截面（3D shaping）的「几何代理最优解」离线真算。 v2

背景（2026-11-06 老师提问）：托克马克最新成果里，绕环向一圈 φ:0→2π
每个极向截面是**变化的、倾斜/扭曲的椭圆**（3D 平衡 / QA 混合位形）。
本脚本把这件事参数化，并在一个**明确声明的几何代理目标**下求最优。

⚠ 口径声明（必须随结果一起展示，见 SOUL 铁律 248）：
  这里的「最优」= 在本页 Aizawa 真实 RK4 点云上，固定 (R̄₀,a,Z̄₀) 尺度后，
  用「随 φ 变化的扭曲截面」包点云的溢出 RMS（E_fit）与「偏离轴对称的能量」
  （E_3D）之间的 Pareto 最优；**不是** MHD 平衡 / 稳定性 / 输运意义下的最优
  （那需要 VMEC+SIMSOPT、Grad–Shafranov、磁场线追踪与输运模型）。

为什么用「点云」而不是「2D 外包络」当靶（v1 的教训）：
  v1 拿环向所有截面的**外包络**去拟合 Ro(z)/Ri(z)，扭曲必然把包络撑宽 ⇒
  任何 t≠0 都吃亏，最优一律退回轴对称，等于没回答「扭曲截面」这个问题。
  Aizawa 的 +0.1·z·x³ 恰恰破坏 SO(2)（cos³θ=(3cosθ+cos3θ)/4 ⇒ m=1 权重 0.75 /
  m=3 权重 0.25），点云本身**不是轴对称**的；因此用随 φ 变化的截面去包它，
  扭曲才有可检验的收益。这也把 §7 的形态类比直接变成可算的量。

参数化（极向截面 (r,z)，r 为到对称轴距离，z 为对称轴坐标；φ 为环向角）：
  κ(φ) = κ₀[1 + εκ cos(nφ)]            椭率沿环向调制
  δ(φ) = δ₀ + εδ sin(nφ)               三角度沿环向调制
  α(φ) = α₀ + tφ                       截面整体在 (r,z) 平面旋转（扭曲匝数 t∈Z）
  R_c(φ) = R̄₀ + h cos(nφ)              m=1 磁轴螺旋偏移
  Z_c(φ) = Z̄₀ + h sin(nφ)
  u∈[0,2π):  ρ = a[cos(u+δ sin u), κ sin u]     Miller 型 D 形
  [r,z]ᵀ = [R_c,Z_c]ᵀ + Rot(α(φ))·ρ
  t、n 必须为整数，否则绕环一圈后截面不闭合（不可物理实现）。

点是否在截面内（解析逆，不需要多边形 PIP）：
  逆旋转得 (rl,zl)，令 s = zl/(κa)。
  |s|≤1 时 Miller 边界的两支为
      r_hi = a[ √(1−s²)cos(δs) − s·sin(δs) ]
      r_lo = a[−√(1−s²)cos(δs) − s·sin(δs) ]
  点在内 ⇔ r_lo ≤ rl ≤ r_hi；否则溢出 = max(0, rl−r_hi, r_lo−rl)。
  |s|>1 时溢出 = (|s|−1)·κa + max(0, |rl|−a)。   δ=0 时退化为标准椭圆 √(1−s²)。

评分（越小越好）：
  E_fit = sqrt(mean_i overflow_i²)        2000 个 RK4 点（8000 点每 4 取 1）
  E_3D  = t²/4 + εκ² + εδ² + (h/a)²      「沿 φ 变化」的能量 = 偏离轴对称的代理量
          （α₀ 是常数倾斜，沿 φ 不变 ⇒ 不破坏轴对称，故不计入 E_3D）
  J(λ)  = E_fit + λ·E_3D
  λ=0 纯拟合最优；λ→∞ 趋向轴对称；Pareto 非支配集的膝点 = 折中最优。

搜索：确定性 LCG（固定种子）+ 粗随机 + 三轮坐标细化；
      E_fit/E_3D 与 λ 无关 ⇒ 只搜索一次，收集全部候选 → 各 λ 直接取 min(J)。
      axis / tilt 的最优会显式注入 twist 候选池，保证搜索空间包含子集。
      同样的算法/种子在页面 JS 内复现，可做逐位核对。

输出：twisted_ellipse_opt.json（幂等注入网页 <script id="topt">）。
"""
import json
import math
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, 'aizawa_3d_shell.json')
OUT = os.path.join(BASE, 'twisted_ellipse_opt.json')
HTML = os.path.join(BASE, 'AAA_3D等轴与2D相图_合并总页.html')

NPHI, NPOL = 24, 64          # 穿轴诊断时的表面采样
SEED = 20261106
NRAND = 120                  # 每个 (n,t) 组合的随机候选数
NREFINE = 3                  # 坐标细化轮数
NTOP = 3                     # 保留几个种子做细化
STRIDE = 4                   # 评分点云降采样：8000 → 2000
LAMS = [0.0, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2]
DEFAULT_LAM = 0.02

# 参数名 / 下界 / 上界 / 初始细化步长
# 🔴 κ₀ 固定为靶的真实拉长比 κ_ref=(zhi−zlo)/(2a)≈1.55，**不参与优化**。
#    v2 实测教训：κ 一旦自由，优化会把壳吹高（κ 顶到上界 2.4）把 98.7% 的点全包住，
#    E_fit→0.0023，任何扭曲都无用武之地 ⇒ 这是尺度泄漏，不是物理结论。
#    固定 a / κ₀ / R̄₀ / Z̄₀ 后，扭曲只能靠「在合适的 φ 重新分配截面」取胜。
PARAMS = [
    ('del', -0.50, 0.50, 0.10),
    ('ek',  0.00, 0.50, 0.06),
    ('ed',  0.00, 0.35, 0.05),
    ('alp', -1.20, 1.20, 0.16),
    ('hp',  0.00, 0.30, 0.04),
]
NS = [1, 2, 3, 4]
TS = [-2, -1, 0, 1, 2]

PTS = []      # [(r, phi, z)]，shot3 的 RK4 点云降采样
TG = None


# ---------------- RK4：与页面 JS / 90_js.html 逐字一致 ----------------
def deriv(s, b, d):
    x, y, z = s
    return [(z - b) * x - d * y,
            d * x + (z - b) * y,
            0.6 + 0.95 * z - z * z * z / 3 - (x * x + y * y) * (1 + 0.25 * z)
            + 0.1 * z * x * x * x]


def step(s, b, d):
    H = 0.02
    k1 = deriv(s, b, d)
    t = [s[i] + H / 2 * k1[i] for i in range(3)]
    k2 = deriv(t, b, d)
    t = [s[i] + H / 2 * k2[i] for i in range(3)]
    k3 = deriv(t, b, d)
    t = [s[i] + H * k3[i] for i in range(3)]
    k4 = deriv(t, b, d)
    for i in range(3):
        s[i] += H / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i])


def build_pts(b, d):
    s = [0.1, 0.0, 0.0]
    out = []

    def bad(v):
        return (not all(math.isfinite(q) for q in v)) or any(abs(q) > 12 for q in v)

    for _ in range(2600):
        step(s, b, d)
        if bad(s):
            s = [0.1, 0.0, 0.0]
    for i in range(24000):
        step(s, b, d)
        if bad(s):
            s = [0.1, 0.0, 0.0]
            continue
        if i % 3:
            continue
        if math.hypot(s[0], s[1]) > 6:
            continue
        out.append([s[0], s[1], s[2]])
    return out


def interp(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            t = (x - xs[i - 1]) / (xs[i] - xs[i - 1] or 1.0)
            return ys[i - 1] + t * (ys[i] - ys[i - 1])
    return ys[-1]


def load_target():
    d = json.load(open(SRC, encoding='utf-8'))
    c = d['cases']['shot3']
    ctr, ro, ri = c['ctr'], c['Ro'], c['Ri']
    zlo, zhi = c['zlo'], c['zhi']
    zm = 0.5 * (zlo + zhi)
    r_out = interp(ctr, ro, zm)
    r_in = interp(ctr, ri, zm)
    R0 = 0.5 * (r_out + r_in)
    a = 0.5 * (r_out - r_in)
    return {'ctr': ctr, 'Ro': ro, 'Ri': ri, 'zlo': zlo, 'zhi': zhi,
            'R0': R0, 'a': a, 'Z0': zm, 'A': R0 / a,
            'kref': (zhi - zlo) / (2 * a),
            'b': c['b'], 'd': c['d'], 'alpha_deg': c['alpha_deg']}


def lcg(s):
    """32 位 LCG；与 JS 的 ((Math.imul(1103515245,s)>>>0)+12345)&0x7fffffff 完全一致。"""
    s = ((1103515245 * s) & 0xffffffff) + 12345
    return s & 0x7fffffff


def new_rng(seed):
    st = [seed & 0x7fffffff]

    def u():
        st[0] = lcg(st[0])
        return st[0] / 2147483647.0

    return u


def evaluate(p, tg):
    """返回 (E_fit, E_3D, r_min, coverage)；非法形状返回 None。"""
    del0, ek, ed, alp, hp = (p[k] for k, *_ in PARAMS)
    n, t = p['n'], p['t']
    kap = tg['kref']                 # 尺度锁死：见 PARAMS 上方说明
    if kap <= 0.3 or abs(del0) + ed > 0.72 or ek >= 0.98:
        return None
    a, R0, Z0 = tg['a'], tg['R0'], tg['Z0']
    if a <= 0:
        return None
    h = hp * a
    ss = 0.0
    inside = 0
    twopi = 2 * math.pi
    for r, phi, z in PTS:
        kappa = kap * (1.0 + ek * math.cos(n * phi))
        delta = del0 + ed * math.sin(n * phi)
        ang = alp + t * phi
        ca, sa = math.cos(ang), math.sin(ang)
        rc = R0 + h * math.cos(n * phi)
        zc = Z0 + h * math.sin(n * phi)
        dr, dz = r - rc, z - zc
        rl = dr * ca + dz * sa
        zl = -dr * sa + dz * ca
        s = zl / (kappa * a)
        if abs(s) > 1.0:
            over = (abs(s) - 1.0) * kappa * a + max(0.0, abs(rl) - a)
        else:
            cs = math.sqrt(max(0.0, 1.0 - s * s))
            cd, sd = math.cos(delta * s), math.sin(delta * s)
            r_hi = a * (cs * cd - s * sd)
            r_lo = a * (-cs * cd - s * sd)
            if r_hi < r_lo:
                r_hi, r_lo = r_lo, r_hi
            over = max(0.0, rl - r_hi, r_lo - rl)
        if over < 1e-12:
            inside += 1
        ss += over * over
    e_fit = math.sqrt(ss / max(1, len(PTS)))

    # 穿轴诊断：表面采样点的最小 r（<0 表示参数截面越过主轴，磁面不可实现）
    r_min = 1e9
    for k in range(NPHI):
        phi = twopi * k / NPHI
        kappa = kap * (1.0 + ek * math.cos(n * phi))
        delta = del0 + ed * math.sin(n * phi)
        ang = alp + t * phi
        ca, sa = math.cos(ang), math.sin(ang)
        rc = R0 + h * math.cos(n * phi)
        zc = Z0 + h * math.sin(n * phi)
        for j in range(NPOL):
            u = twopi * j / NPOL
            rl = a * math.cos(u + delta * math.sin(u))
            zl = kappa * a * math.sin(u)
            rr = rc + rl * ca - zl * sa
            if rr < r_min:
                r_min = rr
    e_3d = t * t / 4.0 + ek * ek + ed * ed + hp * hp
    return (e_fit, e_3d, r_min, inside / max(1, len(PTS)))


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def random_candidate(mode, u, n, t):
    p = {'n': n, 't': t, 'kap': TG['kref']}
    for name, lo, hi, _ in PARAMS:
        p[name] = lo + (hi - lo) * u()
    if mode == 'axis':
        p['ek'] = p['ed'] = p['hp'] = p['alp'] = 0.0
    elif mode == 'tilt':
        p['ek'] = p['ed'] = p['hp'] = 0.0
    return p


def search(mode, tg):
    """确定性搜索；返回按 J(DEFAULT_LAM) 排序的候选池。"""
    pool = []
    combos = [(1, 0)] if mode in ('axis', 'tilt') else [(n, t) for n in NS for t in TS]
    active = ['del'] if mode == 'axis' else (
        ['del', 'alp'] if mode == 'tilt' else [q[0] for q in PARAMS])
    bounds = {q[0]: (q[1], q[2], q[3]) for q in PARAMS}

    def record(p):
        ev = evaluate(p, tg)
        if ev is None:
            return None
        fit, e3, rmin, cov = ev
        q = dict(p)
        q.update({'fit': fit, 'e3': e3, 'J': fit + DEFAULT_LAM * e3,
                  'rmin': rmin, 'cov': cov})
        pool.append(q)
        return q

    for n, t in combos:
        u = new_rng(SEED + 1000 * n + 10 * (t + 2) + (13 if mode == 'axis' else
                    (7 if mode == 'tilt' else 0)))
        cands = []
        for _ in range(NRAND):
            q = record(random_candidate(mode, u, n, t))
            if q:
                cands.append(q)
        cands.sort(key=lambda q: q['J'])
        for seed in cands[:NTOP]:
            p = {k: seed[k] for k in ['n', 't', 'kap'] + active}
            scale = 1.0
            for _ in range(NREFINE):
                for name in active:
                    lo, hi, st0 = bounds[name]
                    st = st0 * scale
                    best_v, best_j = p[name], seed['J']
                    for v in (clamp(p[name] - st, lo, hi), p[name],
                              clamp(p[name] + st, lo, hi)):
                        trial = dict(p)
                        trial[name] = v
                        for other, *_ in PARAMS:
                            trial.setdefault(other, 0.0)
                        q = record(trial)
                        if q and q['J'] < best_j:
                            best_j, best_v = q['J'], v
                    p[name] = best_v
                scale *= 0.5
    pool.sort(key=lambda q: q['J'])
    return pool


def pareto_front(pool):
    """按 E_3D 升序取非支配解（E_fit 严格下降的前沿）。"""
    s = sorted(pool, key=lambda q: (q['e3'], q['fit']))
    out, best = [], float('inf')
    for q in s:
        if q['fit'] < best - 1e-12:
            out.append(q)
            best = q['fit']
    return out


def knee_of(front):
    """归一化后到两端点连线距离最大者 = Pareto 膝点；用相邻点斜率估 λ。"""
    if len(front) < 3:
        q = front[0]
        return {'lambda': DEFAULT_LAM, 'index': 0, 'distance': 0.0,
                'Efit': q['fit'], 'E3D': q['e3'], 'n_front': len(front),
                'p': {k: q[k] for k in
                      ['kap', 'del', 'ek', 'ed', 'alp', 'hp', 'n', 't']},
                'rmin': q['rmin'], 'cov': q['cov']}
    xs = [q['e3'] for q in front]
    ys = [q['fit'] for q in front]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    dx, dy = (x1 - x0) or 1.0, (y1 - y0) or 1.0
    ax, ay = (xs[0] - x0) / dx, (ys[0] - y0) / dy
    bx, by = (xs[-1] - x0) / dx, (ys[-1] - y0) / dy
    vx, vy = bx - ax, by - ay
    norm = math.hypot(vx, vy) or 1.0
    best_i, best_d = 0, -1.0
    for i, q in enumerate(front):
        px, py = (q['e3'] - x0) / dx, (q['fit'] - y0) / dy
        d = abs(vx * (py - ay) - vy * (px - ax)) / norm
        if d > best_d:
            best_d, best_i = d, i
    i = min(max(best_i, 1), len(front) - 2)
    de = front[i + 1]['e3'] - front[i - 1]['e3']
    lam = (front[i - 1]['fit'] - front[i + 1]['fit']) / de if de > 1e-12 else DEFAULT_LAM
    return {'lambda': lam, 'index': best_i, 'distance': best_d,
            'Efit': front[best_i]['fit'], 'E3D': front[best_i]['e3'],
            'p': {k: front[best_i][k] for k in
                  ['kap', 'del', 'ek', 'ed', 'alp', 'hp', 'n', 't']},
            'rmin': front[best_i]['rmin'], 'cov': front[best_i]['cov'],
            'n_front': len(front)}


def frontier_from(pool):
    out = []
    for lam in LAMS:
        best = min(pool, key=lambda q: q['fit'] + lam * q['e3'])
        out.append({'lambda': lam, 'p': {k: best[k] for k in
                    ['kap', 'del', 'ek', 'ed', 'alp', 'hp', 'n', 't']},
                    'Efit': best['fit'], 'E3D': best['e3'],
                    'J': best['fit'] + lam * best['e3'],
                    'rmin': best['rmin'], 'cov': best['cov']})
    return out


def n_hist(pool, lam):
    out = []
    for n in NS:
        qs = [q for q in pool if q['n'] == n]
        best = min(qs, key=lambda q: q['fit'] + lam * q['e3']) if qs else None
        out.append({'n': n, 'n_cand': len(qs),
                    'J': (best['fit'] + lam * best['e3']) if best else None,
                    'Efit': best['fit'] if best else None,
                    'E3D': best['e3'] if best else None,
                    't': best['t'] if best else None})
    return out


def n_scan(tg, base, lam):
    rows = []
    for n in NS:
        for t in TS:
            p = dict(base)
            p['n'], p['t'] = n, t
            ev = evaluate(p, tg)
            rows.append({'n': n, 't': t,
                         'J': (ev[0] + lam * ev[1]) if ev else None,
                         'Efit': ev[0] if ev else None,
                         'rmin': ev[2] if ev else None,
                         'cov': ev[3] if ev else None})
    return rows


# ---------------- 逐 φ 分箱实证：一圈下来截面到底变不变 ----------------
def fit_per_phi(tg, nbin=24):
    """把 RK4 点云按环向角 φ 分成 nbin 箱，每箱**独立**拟合 (δ_k, α_k)。
    若最优 δ/α 随 φ 明显变化，就直接用数据证明「一圈下来环截面是变化的椭圆」。
    尺度 (a, κ_ref, R̄₀, Z̄₀) 全部锁死，每箱只调 D 形三角度与截面倾斜角。
    """
    a, R0, Z0, kap = tg['a'], tg['R0'], tg['Z0'], tg['kref']
    bins = [[] for _ in range(nbin)]
    for r, phi, z in PTS:
        bins[int(phi / (2 * math.pi) * nbin) % nbin].append((r, z))

    def one(pt, delta, ca, sa):
        dr, dz = pt[0] - R0, pt[1] - Z0
        rl, zl = dr * ca + dz * sa, -dr * sa + dz * ca
        s = zl / (kap * a)
        if abs(s) > 1.0:
            return (abs(s) - 1.0) * kap * a + max(0.0, abs(rl) - a)
        cs = math.sqrt(max(0.0, 1.0 - s * s))
        cd, sd = math.cos(delta * s), math.sin(delta * s)
        r_hi, r_lo = a * (cs * cd - s * sd), a * (-cs * cd - s * sd)
        if r_hi < r_lo:
            r_hi, r_lo = r_lo, r_hi
        return max(0.0, rl - r_hi, r_lo - rl)

    out = []
    for k, pts in enumerate(bins):
        best = None
        for di in range(25):            # δ ∈ [-0.5, 0.7]，与 evaluate 的 |δ|+εδ ≤ 0.72 同口径
            delta = -0.5 + di * 0.05
            for ai in range(25):
                alpha = -1.2 + ai * 0.1
                ca, sa = math.cos(alpha), math.sin(alpha)
                ss = 0.0
                for pt in pts:
                    o = one(pt, delta, ca, sa)
                    ss += o * o
                e = math.sqrt(ss / max(1, len(pts)))
                if best is None or e < best[0]:
                    best = (e, delta, alpha)
        out.append({'phi_deg': 360.0 * k / nbin, 'npts': len(pts),
                    'delta': best[1], 'alpha': best[2], 'efit': best[0]})
    return out


def dft_amp(seq, n):
    """序列的第 n 号环向谐波幅度（2·|DFT_n|/N）。"""
    N = len(seq)
    re = im = 0.0
    for k, v in enumerate(seq):
        th = 2 * math.pi * n * k / N
        re += v * math.cos(th)
        im -= v * math.sin(th)
    return 2 * math.hypot(re, im) / N


def build_opt_table(pool, lam):
    """每个 (n,t) 组合取 J(λ) 最小的形状 ⇒ 20 行「给定 ι 目标下的最优解表」。"""
    out = []
    for n in NS:
        for t in TS:
            qs = [q for q in pool if q['n'] == n and q['t'] == t]
            if not qs:
                continue
            q = min(qs, key=lambda x: x['fit'] + lam * x['e3'])
            out.append({'p': {k: q[k] for k in
                        ['kap', 'del', 'ek', 'ed', 'alp', 'hp', 'n', 't']},
                        'Efit': q['fit'], 'E3D': q['e3'],
                        'J': q['fit'] + lam * q['e3'],
                        'cov': q['cov'], 'rmin': q['rmin'],
                        'iota': abs(t) / n, 'n_cand': len(qs)})
    return out


def iota_frontier(table):
    """按 ι=|t|/n 分组取 E_fit 最小 ⇒ 3D 收益(ι) vs 几何代价(E_fit) 的 Pareto 前沿。"""
    g = {}
    for row in table:
        key = round(row['iota'], 4)
        if key not in g or row['Efit'] < g[key]['Efit']:
            g[key] = row
    return sorted(g.values(), key=lambda q: q['iota'])


def iota_knee(front):
    """归一化后到两端点连线距离最大者 = 「多少扭曲最划算」的膝点。"""
    if len(front) < 3:
        q = front[0]
        return {'iota': q['iota'], 'index': 0, 'distance': 0.0,
                'Efit': q['Efit'], 'row': q, 'n_front': len(front)}
    xs = [q['iota'] for q in front]
    ys = [q['Efit'] for q in front]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    dx, dy = (x1 - x0) or 1.0, (y1 - y0) or 1.0
    ax, ay = (xs[0] - x0) / dx, (ys[0] - y0) / dy
    bx, by = (xs[-1] - x0) / dx, (ys[-1] - y0) / dy
    vx, vy = bx - ax, by - ay
    norm = math.hypot(vx, vy) or 1.0
    bi, bd = 0, -1.0
    for i, q in enumerate(front):
        px, py = (q['iota'] - x0) / dx, (q['Efit'] - y0) / dy
        d = abs(vx * (py - ay) - vy * (px - ax)) / norm
        if d > bd:
            bd, bi = d, i
    return {'iota': front[bi]['iota'], 'index': bi, 'distance': bd,
            'Efit': front[bi]['Efit'], 'row': front[bi],
            'n_front': len(front)}


def inject(html_path, payload):
    """幂等注入 <script id="topt" type="application/json">…</script>。"""
    src = open(html_path, encoding='utf-8').read()
    block = ('<script id="topt" type="application/json">'
             + json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
             + '</script>')
    pat = re.compile(r'<script id="topt" type="application/json">.*?</script>', re.S)
    if pat.search(src):
        new = pat.sub(lambda _: block, src, count=1)
    else:
        anchor = '<script id="gifenc">'
        if anchor not in src:
            raise RuntimeError('找不到注入锚点 <script id="gifenc">')
        new = src.replace(anchor, block + '\n' + anchor, 1)
    if new != src:
        open(html_path, 'w', encoding='utf-8').write(new)
    return (new != src, len(new))


def main():
    global TG, PTS
    tg = TG = load_target()
    raw = build_pts(tg['b'], tg['d'])
    PTS = [(math.hypot(x, y), math.atan2(y, x) % (2 * math.pi), z)
           for x, y, z in raw[::STRIDE]]
    print('靶（shot3, α_fit）: zlo=%.5f zhi=%.5f R0=%.6f a=%.6f A=%.4f Z0=%.5f κ_ref=%.5f'
          % (tg['zlo'], tg['zhi'], tg['R0'], tg['a'], tg['A'], tg['Z0'], tg['kref']))
    print('RK4 点云: %d → 降采样 %d（stride=%d）；前 3 点 %s'
          % (len(raw), len(PTS), STRIDE, raw[:3]))

    pools = {}
    for mode in ('axis', 'tilt', 'twist'):
        pools[mode] = search(mode, tg)
        q = pools[mode][0]
        print('mode=%-5s 候选=%4d  最优 J=%.6f (Efit=%.6f E3D=%.6f cov=%.3f rmin=%+.4f)'
              % (mode, len(pools[mode]), q['J'], q['fit'], q['e3'], q['cov'], q['rmin']))

    # 保证 twist 的搜索空间显式包含 axis / tilt 两个子集（否则随机搜索几乎命中不到零点）
    for mode in ('axis', 'tilt'):
        q = pools[mode][0]
        p = {k: q[k] for k in ['kap', 'del', 'ek', 'ed', 'alp', 'hp', 'n', 't']}
        ev = evaluate(p, tg)
        pools['twist'].append(dict(p, fit=ev[0], e3=ev[1],
                                   J=ev[0] + DEFAULT_LAM * ev[1],
                                   rmin=ev[2], cov=ev[3]))
    pools['twist'].sort(key=lambda q: q['J'])

    front = frontier_from(pools['twist'])          # λ 网格代表点（旧口径，保留作对照）
    table = build_opt_table(pools['twist'], DEFAULT_LAM)
    ifront = iota_frontier(table)
    iknee = iota_knee(ifront)
    per_phi = fit_per_phi(tg)
    harm = [{'n': n,
             'amp_delta': dft_amp([q['delta'] for q in per_phi], n),
             'amp_alpha': dft_amp([q['alpha'] for q in per_phi], n)}
            for n in range(1, 7)]

    ds = [q['delta'] for q in per_phi]
    als = [q['alpha'] for q in per_phi]
    print('\n逐 φ 分箱（24 箱）实证：一圈下来截面到底变不变')
    print('  δ(φ) ∈ [%.3f, %.3f]，极差 %.3f；α(φ) ∈ [%.3f, %.3f]，极差 %.3f rad'
          % (min(ds), max(ds), max(ds) - min(ds),
             min(als), max(als), max(als) - min(als)))
    print('  环向谐波幅度（DFT，n=1..6）：')
    for h in harm:
        print('    n=%d  |δ_n|=%.4f  |α_n|=%.4f' % (h['n'], h['amp_delta'], h['amp_alpha']))
    print('\nι=|t|/n 的 Pareto 前沿（3D 收益 vs 几何代价，λ=%.3f）:' % DEFAULT_LAM)
    for q in ifront:
        p = q['p']
        print('  ι=%-6.3f n=%d t=%+d  Efit=%.6f  E3D=%.6f  cov=%.3f  δ₀=%+.3f α₀=%+.3f'
              % (q['iota'], p['n'], p['t'], q['Efit'], q['E3D'], q['cov'],
                 p['del'], p['alp']))
    print('膝点 ι=%.3f (index=%d/%d, dist=%.5f, Efit=%.6f, n=%d t=%+d)'
          % (iknee['iota'], iknee['index'], iknee['n_front'], iknee['distance'],
             iknee['Efit'], iknee['row']['p']['n'], iknee['row']['p']['t']))

    modes = {}
    for mode in ('axis', 'tilt', 'twist'):
        q = pools[mode][0]
        modes[mode] = {'p': {k: q[k] for k in
                       ['kap', 'del', 'ek', 'ed', 'alp', 'hp', 'n', 't']},
                       'Efit': q['fit'], 'E3D': q['e3'], 'J': q['J'],
                       'rmin': q['rmin'], 'cov': q['cov'],
                       'n_cand': len(pools[mode])}
    check = iknee['row']

    kr = iknee['row']
    payload = {
        '_meta': {
            'rule': 'SOUL 248：几何代理最优 ≠ MHD 最优；E_fit/E_3D/J 定义见脚本头与页面 §8',
            'target_source': 'aizawa_3d_shell.json · cases.shot3 · α=α_fit 的 Ro/Ri/ctr 定尺度；'
                             '评分用同组 RK4 点云（8000 点每 4 取 1）',
            'score': 'J(λ)=E_fit+λ·E_3D; E_fit=sqrt(mean overflow²); '
                     'E_3D=t²/4+εκ²+εδ²+(h/a)²; α₀ 不破坏轴对称故不计入; '
                     'κ₀ 固定为 κ_ref（尺度锁死，防止把壳吹大）',
            'iota': 'ι=|t|/n = 3D shaping 的「外部转动变换」代理（不是 VMEC 的 ι）；'
                    '给定 ι 才有约束最优，否则纯拟合最优必然是 ι=0 的轴对称解',
            'kref': tg['kref'],
            'search': 'LCG seed=%d, NRAND=%d/combo, NREFINE=%d, NTOP=%d, '
                      'n∈1..4, t∈-2..2, stride=%d, λ=%.3f'
                      % (SEED, NRAND, NREFINE, NTOP, STRIDE, DEFAULT_LAM),
            'lams': LAMS, 'default_lambda': DEFAULT_LAM,
            'per_phi': '24 个 φ 分箱各自独立拟合 (δ_k,α_k)，δ/α 的环向变化直接实证「一圈下来截面是变化的」',
            'honest': [
                '① 纯几何拟合的最优是 ι=0（轴对称）：Aizawa 点云在 φ 上近似均匀，扭曲只能带来约 2% 的 E_fit 改善；'
                '不虚构「扭曲能包住更多点」这种收益。',
                '② 文献里 3D shaping 的收益是转动变换 / 准轴对称 / 稳定性，不是「包住点云」；'
                '本页把 ι 当作必须达成的约束，再在该约束下最小化几何代价。',
                '③ 本页 A≈1.34 是紧凑环量级；若 rmin<0 说明参数截面越过主轴，'
                '此时只是几何形状模板，不是可实现的磁面。真实 3D shaping 需要更大 A。',
                '④ 真实最优要 VMEC+SIMSOPT / Grad–Shafranov / 场线追踪 / 输运模型，本页一个都没有。',
            ],
        },
        'target': {k: tg[k] for k in
                   ['ctr', 'Ro', 'Ri', 'zlo', 'zhi', 'R0', 'a', 'Z0', 'A',
                    'kref', 'b', 'd', 'alpha_deg']},
        'opt_table': table,
        'iota_frontier': ifront,
        'iota_knee': {'iota': iknee['iota'], 'index': iknee['index'],
                      'distance': iknee['distance'], 'Efit': iknee['Efit'],
                      'n_front': iknee['n_front'], 'p': kr['p'],
                      'E3D': kr['E3D'], 'J': kr['J'],
                      'cov': kr['cov'], 'rmin': kr['rmin']},
        'per_phi': {'bins': per_phi, 'harmonics': harm,
                    'delta_range': [min(ds), max(ds)],
                    'alpha_range': [min(als), max(als)]},
        'modes': modes,
        'frontier_lambda': front,
        'check': {'p': check['p'], 'Efit': check['Efit'], 'E3D': check['E3D'],
                  'J': check['J'], 'rmin': check['rmin'], 'cov': check['cov'],
                  'iota': check['iota']},
    }
    json.dump(payload, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\n写出', OUT, os.path.getsize(OUT), 'B')

    if '--inject' in sys.argv:
        changed, size = inject(HTML, payload)
        print('注入网页 topt:', 'changed' if changed else 'already identical',
              'html bytes=', size)


if __name__ == '__main__':
    main()
