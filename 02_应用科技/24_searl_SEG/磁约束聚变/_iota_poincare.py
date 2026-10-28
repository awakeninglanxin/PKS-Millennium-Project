# -*- coding: utf-8 -*-
"""
_iota_poincare.py —— 「闭合 vs 缠满」的最小可复现演示
============================================================================
🔴 定位说明（务必先读，别误用）
----------------------------------------------------------------------------
本脚本 **不是** MHD 平衡求解器，也 **不** 复现 Landreman 的解析解。它只构造一个
「满足 ∇·B=0 且磁面严格嵌套、旋转变换 ι 可任意指定」的**运动学玩具场**，
用来演示一个物理结论：

    ι 为有理数  → 磁力线首尾闭合  → 庞加莱截面上只有孤立点
    ι 为无理数 / 带磁剪切 → 磁力线永回不到起点 → 把整层磁面铺满

**它缺的正是 Landreman 那两族解的贡献** —— 力平衡 (`∇×B)×B = ∇p` 与光滑性。
所以本脚本的价值是「把力平衡之外的那部分看懂」，以及给后续接真解提供验证脚手架。

----------------------------------------------------------------------------
数学构造（单值、可直接验算，不是人为凑的）
----------------------------------------------------------------------------
取同心圆环面座标  (ψ, θ, φ)：
    ρ  = √(x²+y²),   ψ = (ρ − R0)² + z²      ← ψ = 磁面标签（通俗说就是"小半径²"）
    θ  = atan2(z, ρ − R0)                     ← 极向角
    φ  = atan2(y, x)                          ← 环向角

取｜如教科书｜的散度自由形式（用反变分量构造，天然单值，没有 φ 分支切割问题）：

    B = f(ψ) · [ ι(ψ)·(∇φ × ∇ψ) + (∇ψ × ∇θ) ]

为什么它自动满足 ∇·B = 0：在 (ψ,θ,φ) 座标里，取  √g·B^φ = f(ψ)（与 θ、φ 无关）、
B^θ = ι(ψ)·B^φ，散度方程退化成 ∂(√g B^θ)/∂θ + ∂(√g B^φ)/∂φ = 0 → 恒成立。
（本脚本不做这步推导，而是**用有限差分直接数值验**给你看。）

沿磁力线有 dθ/dφ = ι(ψ)、ψ = const → ψ 层就是磁面，ι 就是旋转变换。

----------------------------------------------------------------------------
用法
----------------------------------------------------------------------------
    python _iota_poincare.py              # 默认：ι=2 vs ι=0.618… 带剪切
    python _iota_poincare.py --iota 3     # 换成 ι=3（整数，必定闭合）
    python _iota_poincare.py --iota 2.5   # 改成 ι=2.5（有理数 5/2，闭合但多次穿 maple）
    python _iota_poincare.py --turns 200  # 多绕几圈看"铺满"过程
============================================================================
"""
import argparse
import os

import numpy as np

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

R0 = 1.0            # 大半径
R_MINOR = 0.30      # 参考小半径（墙面）


# ---------------------------------------------------------------------- 座标
def coords(x, y, z):
    """返回 (ψ, θ, φ, ρ, rz)，其中 rz = ρ − R0。"""
    rho = np.hypot(x, y)
    rz = rho - R0
    psi = rz * rz + z * z
    th = np.arctan2(z, rz)
    ph = np.arctan2(y, x)
    return psi, th, ph, rho, rz


def grads(x, y, z):
    """返回 ∇ψ, ∇θ, ∇φ（笛卡尔分量）。解析式，单值。"""
    rho = np.hypot(x, y)
    rz = rho - R0
    if rho < 1e-12:
        rho = 1e-12
    # ∇ψ = ∇(rz² + z²)
    gp = np.array([
        2.0 * rz * x / rho,
        2.0 * rz * y / rho,
        2.0 * z,
    ])
    # θ = atan2(z, rz):  dθ/dz = rz/d,  dθ/d(rz) = −z/d,  d(= rz²+z²)
    d = rz * rz + z * z
    if d < 1e-14:
        d = 1e-14
    gt = np.array([
        (-z / d) * (x / rho),
        (-z / d) * (y / rho),
        (rz / d),
    ])
    # φ = atan2(y, x)
    r2 = x * x + y * y
    if r2 < 1e-14:
        r2 = 1e-14
    gph = np.array([-y / r2, x / r2, 0.0])
    return gp, gt, gph


# ---------------------------------------------------------------------- 场
def field_factory(iota_fun, f=-1.0):
    """
    返回 B(pos) —— 只依赖 ψ 的散度自由场。

    ⚠️ 为什么默认 f = −1：直接算一下就知道项 I `(∇ψ×∇θ)` 沿 **−φ̂**，
    沿 +B 走会让 φ **递减**，庞加莱截面永远等不到 φ = 2π（本脚本初版就这么卡住的）。
    乘 −1 把走向翻过来即可；注意 dθ/dφ = ι 是**两个分量一起变号后的比值**，
    不受这个整体负号影响 → 旋转变换仍是 ι。
    """
    def B(p):
        x, y, z = p
        psi, _, _, _, _ = coords(x, y, z)
        gp, gt, gph = grads(x, y, z)
        return f * (iota_fun(psi) * np.cross(gph, gp) + np.cross(gp, gt))
    return B


def make_iota(kind, iota_val=2.0, shear=0.35):
    """两种旋转变换剖面。"""
    if kind == 'const':
        return lambda psi: iota_val
    psi_max = R_MINOR ** 2
    b = 0.6180339887498949        # 黄金比共轭 —— 最"无理"的无理数
    return lambda psi: b + shear * (psi / psi_max)


# ------------------------------------------------------------- 无散度自检
def div_check(B, n=48, half=None, seed=7, verbose=True):
    """有限差分测 ∇·B。注意：避开座标奇异轴（z 轴、θ 奇异的小圆心）。"""
    if half is None:
        half = R_MINOR * 0.8
    rng = np.random.default_rng(seed)
    worst = 0.0
    worst_rel = 0.0
    scale_ref = 0.0
    for _ in range(n):
        # 只在「环向一段 + 远离轴」的安全区采样，避开 atan2 的切割
        th = rng.uniform(0.15, 2 * np.pi - 0.15)
        rr = rng.uniform(0.06, half)
        ph = rng.uniform(-0.9, 0.9)
        x = (R0 + rr * np.cos(th)) * np.cos(ph)
        y = (R0 + rr * np.cos(th)) * np.sin(ph)
        z = rr * np.sin(th)
        h = 1e-5
        # 在局部正交标架方向差分（比沿全局轴更稳）
        u = np.array([-np.sin(ph), np.cos(ph), 0.0])          # 环向
        v = np.array([-np.sin(th) * np.cos(ph), -np.sin(th) * np.sin(ph), np.cos(th)])  # 极向
        w = np.cross(u, v)
        div = 0.0
        for e in (u, v, w):
            bp = B(np.array([x, y, z]) + h * e)
            bm = B(np.array([x, y, z]) - h * e)
            div += np.dot(bp - bm, e) / (2 * h)
        mag = np.linalg.norm(B(np.array([x, y, z])))
        worst = max(worst, abs(div))
        if mag > 1e-12:
            worst_rel = max(worst_rel, abs(div) / mag)
        scale_ref = max(scale_ref, np.linalg.norm(np.array([x, y, z])))
    if verbose:
        print(f'  ∇·B 最大绝对值      = {worst:.3e}')
        print(f'  ∇·B / |B| 最大相对值 = {worst_rel:.3e}   （网格距 h = 1e-5，'
              f'所得为差分截断量级）')
    return worst, worst_rel


# --------------------------------------------------------- 磁力线积分 + 截面
def trace_poincare(B, r0=R_MINOR * 0.45, th0=0.0, turns=80, steps_per_turn=900):
    """
    RK4 沿磁力线积分，记录每次穿过 φ = 2πk 时的 (r, θ)。

    做法要点（踩坑备忘）：θ、φ 都是 atan2，**必须用增量 unwrap 成连续量**，
    否则一过 ±π 就跳变，穿面判定全错。物理量分析全部在连续量上做。
    """
    p = np.array([(R0 + r0 * np.cos(th0)), 0.0, r0 * np.sin(th0)])
    psi0, _, _, _, _ = coords(p[0], p[1], p[2])

    th_cont = th0
    ph_cont = 0.0
    th_raw_prev = th0
    ph_raw_prev = 0.0
    ds = 2 * np.pi / max(60, steps_per_turn)

    hits = []
    psi_drift = 0.0
    total_phi = 2 * np.pi * turns
    guard = 0

    while ph_cont < total_phi and guard < turns * steps_per_turn * 6:
        guard += 1
        def unit(q):
            b = B(q)
            nb = np.linalg.norm(b)
            return b / nb if nb > 1e-14 else None

        k1 = unit(p)
        if k1 is None:
            break
        k2 = unit(p + 0.5 * ds * k1)
        k3 = unit(p + 0.5 * ds * k2)
        k4 = unit(p + ds * k3)
        if k2 is None or k3 is None or k4 is None:
            break
        pn = p + (ds / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)

        psi_n, th_n, ph_n, _, _ = coords(pn[0], pn[1], pn[2])
        dth = th_n - th_raw_prev
        dph = ph_n - ph_raw_prev
        dth = (dth + np.pi) % (2 * np.pi) - np.pi          # unwrap 增量到 (−π, π]
        dph = (dph + np.pi) % (2 * np.pi) - np.pi
        th_new = th_cont + dth
        ph_new = ph_cont + dph

        # 该步跨过了哪些 φ = 2πk 平面？
        kk = int(np.floor(ph_cont / (2 * np.pi))) + 1
        while kk * 2 * np.pi <= ph_new + 1e-15:
            cross = kk * 2 * np.pi
            frac = (cross - ph_cont) / (ph_new - ph_cont) if abs(ph_new - ph_cont) > 1e-18 else 0.0
            th_hit = th_cont + frac * dth
            rr_hit = np.sqrt(psi0 + frac * (psi_n - psi0))
            hits.append((rr_hit, th_hit))
            kk += 1

        psi_drift = max(psi_drift, abs(psi_n - psi0))
        p = pn
        th_cont, ph_cont = th_new, ph_new
        th_raw_prev, ph_raw_prev = th_n, ph_n

    return hits, psi0, psi_drift


# ------------------------------------------------------------------ 画图
def plot(results, out_png):
    """
    每条磁力线取 3 条（不同小半径 → 不同磁面）。
    ⚠️ 画之前把 θ 取到 mod 2π —— trait：本脚本积分出来的是**连续 θ**，
    一圈前进 ι·2π 会累积成很大的数，不模掉的话有理族也看不出"反复同一点"。
    """
    colors = ['#d62728', '#ff7f0e', '#2ca02c']
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 5.5))
    for ax, res in zip(axes, results):
        ax.add_artist(Circle((0, 0), R_MINOR, fill=False, ls='--',
                             lw=1.2, color='#888888'))
        for k, hk in enumerate(res['lines']):
            rr = np.array([h[0] for h in hk])
            th = np.mod(np.array([h[1] for h in hk]), 2 * np.pi)
            xs, ys = rr * np.cos(th), rr * np.sin(th)
            if res['closed']:
                ax.plot(xs, ys, 'o', ms=10, color=colors[k % 3],
                        mec='white', mew=0.9, alpha=0.95)
            else:
                ax.plot(xs, ys, '.', ms=2.0, color=colors[k % 3], alpha=0.65)
        ax.set_aspect('equal')
        lim = R_MINOR * 1.18
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_title(res['title'], fontsize=12.5)
        ax.set_xlabel('小半径 r · cos θ')
        ax.set_ylabel('r · sin θ')
        ax.grid(alpha=0.22)
        ax.text(0.02, 0.02, '\n'.join(res['note']), transform=ax.transAxes,
                fontsize=9, va='bottom', ha='left',
                bbox=dict(fc='#ffffee', ec='#bbbb88', alpha=0.92))
    fig.suptitle('庞加莱截面（φ = 0 平面）· 各取 3 条磁力线（3 层磁面）\n'
                 '左：ι 有理 → 反复落在同几点（闭合）　｜　右：ι 无理 + 剪切 → 把整层铺满',
                 fontsize=12.5)
    fig.tight_layout(rect=(0, 0, 1, 0.90))
    fig.savefig(out_png, dpi=135)
    plt.close(fig)
    print('  ✅ 图已写出：' + out_png)


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--iota', type=float, default=2.0,
                    help='第一族（无剪切、常 ι）的取值')
    ap.add_argument('--shear', type=float, default=0.35,
                    help='第二族的磁剪切强度')
    ap.add_argument('--turns', type=int, default=150, help='绕大环圈数')
    ap.add_argument('--steps', type=int, default=320, help='每圈的 RK4 步数')
    args = ap.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    out_png = os.path.join(here, 'Poincare_闭合vs缠满.png')

    print('=' * 76)
    print('  「闭合 vs 缠满」演示   ——  ∇·B=0 且磁面严格嵌套的运动学玩具场')
    print('  ⚠️ 本场**不满足** MHD 力平衡 (∇×B)×B = ∇p —— 那是 Landreman 那两族')
    print('     解真正的贡献，也是本脚本刻意留白的地方。')
    print('=' * 76)

    cases = [
        dict(kind='const', iota_val=args.iota,
             tag=f'第一族型：ι ≡ {args.iota:g}（有理数）'),
        dict(kind='shear', shear=args.shear,
             tag='第二族型：ι(ψ) 带剪切、几乎每层无理'),
    ]

    results = []
    starts = [0.08, 0.145, 0.21]                    # 3 层磁面
    for c in cases:
        iota = make_iota(c['kind'], c.get('iota_val', 2.0), c.get('shear', 0.35))
        B = field_factory(iota)
        print(f"\n[{c['tag']}]")
        div_check(B)
        lines, spreads, drifts, ncross = [], [], [], []
        for r0 in starts:
            hits, psi0, drift = trace_poincare(B, r0=r0, turns=args.turns,
                                               steps_per_turn=args.steps)
            lines.append(hits)
            ncross.append(len(hits))
            drifts.append(drift)
            if len(hits) > 1:
                # ⚠️ 散布必须在**笛卡尔坐标**里量：直接拿 (r, θ) 算会把「半径 ~0.1」
                # 和「角度 ~π 弧度」两个不同单位的量混在一起，得到的数没有几何意义。
                rr = np.array([h[0] for h in hits])
                th = np.mod(np.array([h[1] for h in hits]), 2 * np.pi)
                xs, ys = rr * np.cos(th), rr * np.sin(th)
                spreads.append(float(np.hypot(xs - xs.mean(),
                                              ys - ys.mean()).mean()))
            else:
                spreads.append(0.0)
            print(f'    r0={r0:.3f}: 穿越 {len(hits):>3} 次  '
                  f'ψ 漂移 {drift:.1e}  落点散布 {spreads[-1]:.4f}')
        closed = max(spreads) < 0.02
        print(f'  判定：{"闭合（只落在孤立几点）" if closed else "铺满整层磁面"}')
        results.append(dict(
            tag=c['tag'], lines=lines, closed=closed,
            title=('磁力线闭合 → 截面只剩几个点' if closed
                   else '磁力线永不回头 → 整层铺满'),
            note=[
                c['tag'],
                f'每条 {args.turns} 圈 / 穿越 ~{int(np.mean(ncross))} 次',
                f'ψ 漂移 ≤ {max(drifts):.1e}（锁在同一磁面）',
                f'落点散布 = {min(spreads):.4f} ~ {max(spreads):.4f}',
                '→ ' + ('闭合' if closed else '稠密铺满'),
            ]))

    plot(results, out_png)
    print('=' * 76)
    print('要点：ι 有理 → 磁力线闭合 → 容易与线圈谐波共振撕出磁岛，')
    print('      有理面上还会冒 J ∼ 1/x 型奇异平行电流；')
    print('      ι 无理 + 剪切 → 把磁面铺满，反而抹平共振 —— 真实仿星器要的是后者。')
    print('=' * 76)


if __name__ == '__main__':
    main()
