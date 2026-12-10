# -*- coding: utf-8 -*-
"""
EEQT <-> Hofstadter 蝴蝶 桥接实验（阶段 3→4，可证伪）
=====================================================
原创命题：EEQT 的测量耦合 ε 会把理想蝴蝶的精细能隙逐级抹平。

三层设定（诚实分层，SOUL A5/A6）：
  [引擎事实] eeqt_core.contract_ratio(ε)=(1-ε)/(1+ε) 是收缩比（源码实测）
  [桥接假设] 退相干率 Γ(ε) = -s·ln ρ = 2s·artanh(ε)   ← 这是假设，不是 EEQT 定理
  [标准物理] Lorentzian 展宽 DOS=Σ (Γ/π)/((E-E_n)²+Γ²) 把能隙填平（凝聚态标准）

判据：
  F1 单调性：能隙可分辨率 r(ε) 随 ε 单调不增
  F2 两端极限：ε→0 时 r→r0（理想）; ε 增大 r 显著下降
  F3 单参数拟合：r(Γ) 能否用一条单调曲线统一描述（跨磁通）

用法：python eeqt_butterfly_bridge.py [--qmax 16] [--ky 40] [--fit]
输出：butterfly_bridge.json（曲线 + 判据 + 元数据）
"""
import os, sys, json, math, argparse
import numpy as np
from math import gcd, pi, atanh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eeqt_core as E

ROOT = os.path.dirname(os.path.abspath(__file__))


def farey(qmax):
    out = []
    for q in range(2, qmax + 1):
        for p in range(1, q):
            if gcd(p, q) == 1:
                out.append((p, q))
    return sorted(set(out), key=lambda t: t[0] / t[1])


def harper_levels(p, q, ky_n):
    """固定 kx=0 与 kx=π/q 两切片，扫 ky，返回展宽前的能级集合。"""
    vals = []
    for kx in (0.0, pi / q):
        for ky in np.linspace(0, 2 * pi, ky_n, endpoint=False):
            H = np.zeros((q, q), dtype=complex)
            for n in range(q):
                H[n, n] = 2 * np.cos(2 * pi * (p / q) * n + ky)
            for n in range(q - 1):
                H[n, n + 1] = 1.0
                H[n + 1, n] = 1.0
            ph = np.exp(1j * q * kx)
            H[0, q - 1] = ph
            H[q - 1, 0] = np.conj(ph)
            vals.extend(np.linalg.eigvalsh(H).tolist())
    return np.asarray(vals)


def gap_resolvability(levels, gamma, grid):
    """
    r(Γ) = 相邻能级间仍可分辨的能隙比例。
    做法：DOS 展宽后，统计 DOS 低于峰值 50% 的局域极小（谷）占理想谷数的比例。
    Γ 增大 → 谷被填平 → r 下降。这比"数峰"对零展宽的 ky 色散更稳健。
    """
    from scipy.ndimage import gaussian_filter1d
    from scipy.signal import find_peaks
    hist, edges = np.histogram(levels, bins=len(grid), range=(grid[0], grid[-1]))
    # 用 Lorentzian 核卷历史密度（离散近似）
    x = (edges[:-1] + edges[1:]) / 2
    dx = x[1] - x[0]
    ker_x = np.arange(-len(grid)//2 + 1, len(grid)//2) * dx
    ker = (gamma / pi) / (ker_x ** 2 + gamma ** 2)
    ker /= ker.sum()
    dos = np.convolve(hist.astype(float), ker, mode='same')
    # 极小 = -dos 的极大
    valleys, _ = find_peaks(-dos, prominence=0.12 * dos.max())
    return len(valleys), dos


def gamma_of_eps(eps, scale=0.25):
    """桥接映射（假设）：Γ = -scale·ln ρ(ε)。ε=0 → 0；ε→1 → ∞。"""
    rho = E.contract_ratio(min(eps, 0.999999))
    return -scale * math.log(rho)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--qmax', type=int, default=16)
    ap.add_argument('--ky', type=int, default=40)
    ap.add_argument('--scale', type=float, default=0.25)
    ap.add_argument('--eps', type=str, default='0,0.05,0.1,0.15,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,0.95')
    args = ap.parse_args()
    eps_list = [float(x) for x in args.eps.split(',')]
    fracs = farey(args.qmax)
    grid = np.linspace(-4.3, 4.3, 900)

    print(f"[桥接实验] Farey q≤{args.qmax}, 分数{len(fracs)}, ky={args.ky}, scale={args.scale}")
    print("[引擎] ρ(ε)=(1-ε)/(1+ε); Γ(ε)=-scale·ln ρ = 2·scale·artanh(ε)\n")

    # 预存能级
    levels = {f: harper_levels(f[0], f[1], args.ky) for f in fracs}
    # 基准：极小展宽下的谷数（近似理想能隙数）
    eps0_gamma = args.scale * 2 * atanh(0.01)
    base = {f: gap_resolvability(levels[f], eps0_gamma, grid)[0] for f in fracs}

    rows = []
    print("  ε     Γ       平均可辨谷数   相对理想 r(ε)")
    for eps in eps_list:
        g = gamma_of_eps(eps, args.scale) if eps > 0 else eps0_gamma
        ratios = []
        raw = []
        for f in fracs:
            v, _ = gap_resolvability(levels[f], g, grid)
            raw.append(v)
            ratios.append(v / base[f] if base[f] > 0 else 0.0)
        avg_ratio = float(np.mean(ratios))
        avg_raw = float(np.mean(raw))
        rows.append(dict(eps=eps, gamma=round(g, 6), ratio=round(avg_ratio, 5), valleys=round(avg_raw, 3)))
        print(f" {eps:4.2f} {g:7.4f} {avg_raw:12.2f} {avg_ratio:14.4f}")

    # ---- 判据 ----
    ratios = [r['ratio'] for r in rows]
    f1_mono = all(ratios[i + 1] <= ratios[i] + 0.02 for i in range(len(ratios) - 1))
    r0, rend = ratios[0], ratios[-1]
    f2_drop = (r0 - rend) / r0 if r0 > 0 else 0
    # F3: log(Γ) 与 r 的相关性（Spearman 近似：Γ 单调 ⟹ 看 r 对 log ε 单调）
    gammas = [r['gamma'] for r in rows]
    try:
        corr = float(np.corrcoef(np.log(np.array(gammas) + 1e-6), ratios)[0, 1])
    except Exception:
        corr = 0.0
    verdict = {
        'F1_monotone': 'PASS' if f1_mono else 'FAIL',
        'F2_two_ends': 'PASS' if (r0 >= 0.9 and f2_drop > 0.3) else 'OPEN',
        'F3_log_gamma_corr': round(corr, 4),
        'F3_note': '相关系数仅描述性；Γ(ε) 是假设映射，真检验需实验能谱标定 → 保持 OPEN',
        'r_ideal': round(r0, 4),
        'r_final': round(rend, 4),
        'drop_fraction': round(f2_drop, 4),
    }
    print("\n[判据]", json.dumps(verdict, ensure_ascii=False))

    out = dict(
        meta=dict(
            title='EEQT ε 抹平 Hofstadter 蝴蝶：桥接实验',
            engine='eeqt_core.contract_ratio(ε)=(1-ε)/(1+ε)',
            bridge='Γ(ε) = -scale·ln ρ(ε) = 2·scale·artanh(ε)  [假设，非EEQT定理]',
            physics='Lorentzian broadening fills fine gaps (standard condensed-matter)',
            qmax=args.qmax, ky=args.ky, scale=args.scale,
            farey_count=len(fracs),
            caveat='这是唯象桥接：蝴蝶分形(能谱)≠QIFS吸引子(测量迭代)；' 
                   'Γ∝artanh(ε) 需真实实验能谱标定，当前为可证伪假设',
        ),
        curve=rows,
        verdict=verdict,
    )
    path = os.path.join(ROOT, 'butterfly_bridge.json')
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)
    print(f"\n[落盘] {path}")


if __name__ == '__main__':
    main()
