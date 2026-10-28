# -*- coding: utf-8 -*-
"""
各向同性化对照实验（完成度推进 · 模块 2/4）
============================================

对应主论文 §7 / 03 文档「判据 3 · C 组」。

为什么要做（陶哲轩 2014 障碍定理的直接后果）
--------------------------------------------
陶构造了一个**平均化 NS**，它保留能量恒等式、继承几乎所有范数上界，却仍爆破。
⇒ 若我们的"几何判据"在把方向结构抹掉之后**照样给出同样的数值**，
   说明我们用到的不是"平均化会破坏的结构"，而是在做范数黑箱 ⇒ 违规。

本模块做的正是这个"抹掉"的便宜版本：

    保持能谱 E(k) **逐模不变**，只把极化/相位方向结构换成随机的。

    isotropize(u):
        1. 生成随机实场 w → Leray 投影（⇒ 无散，但方向结构完全随机）
        2. 对每个 k 用标量 s(k) = sqrt(|û(k)|² / |ŵ(k)|²) 缩放 ŵ
           · 标量缩放不破坏无散（ŵ ⊥ k 已成立）
           · s(k) 偶对称 ⇒ 不破坏厄米性
           · 结果：每个 k 的能量 |û'(k)|² = |û(k)|² ⇒ **E(k) 逐模相同**

    于是原场与各向同性对照场拥有**完全相同的能谱**，唯一差别是
    涡度方向场 ξ 与应变/压力 Hessian 之间的几何对齐关系。

判读
----
  判据必须用**规范无关**的量（否则测的是规范伪影，见 _scale_invariance）：
      ⟨|Q̂|⟩    跨块耦合的绝对强度（规范无关）
      ⟨μ⟩      跨块/对角比（规范无关）
      ⟨χ̂⟩      共轴反抗指数（规范无关，但信噪低，需看 chi_snr）
      ⟨|∇ξ|²⟩  方向场扭曲度（规范无关，纯几何）
  若这些量在原场 vs 对照场之间差异显著（|z| 大）⇒ 判据确实用到了方向结构 ✅
  若差异不显著 ⇒ 判据基本由能谱决定 ⇒ 范数黑箱，危险信号 ❌

⚠️ 数值工具，不构成任何证明。
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import _diagnostics as dg          # noqa: E402
import _scale_invariance as si     # noqa: E402


def isotropize(u, seed=0):
    """
    保持 E(k) 逐模不变，抹掉极化/相位方向结构。返回无散实场。
    """
    rng = np.random.default_rng(seed)
    w = rng.normal(size=u.shape)
    w = dg.leray_project(w)

    uhat = np.fft.fftn(u, axes=(1, 2, 3))
    what = np.fft.fftn(w, axes=(1, 2, 3))
    P = (np.abs(uhat) ** 2).sum(0)          # 目标能量（逐模）
    Q = (np.abs(what) ** 2).sum(0)          # 随机场能量（逐模）
    s = np.sqrt(P / np.maximum(Q, 1e-300))  # 标量、偶对称
    out = np.real(np.fft.ifftn(what * s, axes=(1, 2, 3)))
    return out


def energy_spectrum(u, nbins=None):
    """球壳能谱 E(k)（按 |k| 分箱），用于验证 isotropize 是否保谱。"""
    n = u.shape[1]
    KX, KY, KZ = dg._kgrid(n)
    kmag = np.sqrt(KX ** 2 + KY ** 2 + KZ ** 2)
    uhat = np.fft.fftn(u, axes=(1, 2, 3))
    e = 0.5 * (np.abs(uhat) ** 2).sum(0)
    idx = np.round(kmag).astype(int)
    nb = idx.max() + 1 if nbins is None else nbins
    out = np.zeros(nb)
    np.add.at(out, idx.ravel(), e.ravel())
    return out


def spectrum_max_reldiff(a, b):
    """两个能谱的最大相对偏差（忽略空箱）。"""
    m = (a > 1e-12) | (b > 1e-12)
    denom = np.maximum(np.maximum(a[m], b[m]), 1e-300)
    return float(np.max(np.abs(a[m] - b[m]) / denom))


def trial(u, seeds=5, lam=0.5, nu=1e-4):
    """
    对原场做 seeds 次各向同性化，返回 (原场统计, 对照均值, 对照标准差, z 分数)。
    """
    keys = ['Qhat_abs', 'mu', 'chihat', 'gxi2', 'alpha', 'Q']
    base = si.stats(u, lam=lam, nu=nu)
    base['Qhat_abs'] = abs(base['Qhat'])

    samples = {k: [] for k in keys}
    spec_err = []
    e0 = energy_spectrum(u)
    for sd in range(seeds):
        w = isotropize(u, seed=sd)
        spec_err.append(spectrum_max_reldiff(e0, energy_spectrum(w)))
        s = si.stats(w, lam=lam, nu=nu)
        s['Qhat_abs'] = abs(s['Qhat'])
        for k in keys:
            samples[k].append(s[k])

    out = {}
    for k in keys:
        arr = np.array(samples[k], dtype=float)
        m, sd_ = float(arr.mean()), float(arr.std(ddof=1)) if len(arr) > 1 else 0.0
        z = (base[k] - m) / sd_ if sd_ > 0 else float('nan')
        out[k] = dict(base=base[k], ctrl_mean=m, ctrl_std=sd_, z=z)
    out['_spec_err'] = float(max(spec_err))
    out['_chi_snr'] = base.get('chi_snr', float('nan'))
    return out


KEYS = ['Qhat_abs', 'mu', 'chihat', 'gxi2', 'alpha']
LABEL = {
    'Qhat_abs': '⟨|Q̂|⟩  跨块耦合绝对强度',
    'mu': '⟨μ⟩     跨块/对角比',
    'chihat': '⟨χ̂〉    共轴反抗指数',
    'gxi2': '⟨|∇ξ|²⟩ 方向场扭曲度',
    'alpha': '⟨α⟩     沿涡度拉伸率',
    'Q': '⟨Q⟩     （规范相关，仅供参考）',
}


def run(a):
    from _run_advance import FIELDS  # 复用 demo 流场表

    print('=' * 84)
    print('陶障碍 · C 组对抗实验：各向同性化对照')
    print('  原场与各向同性对照场拥有**逐模相同**的能谱 E(k)，')
    print('  唯一差别是涡度方向场与应变/压力 Hessian 的几何对齐。')
    print(f'  分辨率 {a.n}³   随机种子数 {a.seeds}   λ = {a.lam}')
    print('=' * 84)

    for name in ('abc', 'tg', 'helix'):
        fn, tag = FIELDS[name]
        u = fn(a.n)
        r = trial(u, seeds=a.seeds, lam=a.lam, nu=a.nu)
        print(f'\n--- {tag} ---')
        print(f'  能谱保真度：max 相对偏差 = {r["_spec_err"]:.2e}'
              + ('   ✅' if r['_spec_err'] < 1e-8 else '   ⚠️'))
        print(f'  {"量":<28}{"原场":>15}{"对照(均值±标准差)":>26}{"z":>10}')
        for k in KEYS:
            d = r[k]
            print(f'  {LABEL[k]:<28}{d["base"]:>15.5e}'
                  f'{d["ctrl_mean"]:>15.5e} ± {d["ctrl_std"]:>8.3e}'
                  f'{d["z"]:>10.2f}')
        d = r['Q']
        print(f'  {LABEL["Q"]:<28}{d["base"]:>15.5e}'
              f'{d["ctrl_mean"]:>15.5e} ± {d["ctrl_std"]:>8.3e}'
              f'{d["z"]:>10.2f}')

    print('\n' + '=' * 84)
    print('判读：')
    print('  |z| 大（≳ 3）⇒ 该量依赖方向结构 ⇒ 陶合规的方向 ✅')
    print('  |z| 小       ⇒ 该量基本只由能谱决定 ⇒ 范数黑箱，危险 ❌')
    print('  注意 ⟨|∇ξ|²⟩ 是最纯粹的方向场几何量，它若都不区分 ⇒ 结论很糟。')
    print('=' * 84)
