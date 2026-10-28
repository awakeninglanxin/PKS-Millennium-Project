# -*- coding: utf-8 -*-
"""
完成度推进 · 命令行入口（模块 4/4）
===================================

  python _run_advance.py stats    # 三个 demo 流场的全量判据（含新判据 χ̂、μ）
  python _run_advance.py scale    # R1 尺度不变性双重检验
  python _run_advance.py gauge    # Q 的 ± 规范自由度检验
  python _run_advance.py iso      # 各向同性化对照（陶障碍 C 组）
  python _run_advance.py evolve   # 真 NS 伪谱演化（f = 0），时间序列判据

⚠️ 数值工具，不构成证明。
"""

import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import _diagnostics as dg          # noqa: E402
import _scale_invariance as si     # noqa: E402

FIELDS = {
    'abc': (dg.abc_flow, 'ABC 流（Beltrami，高对称）'),
    'tg': (dg.taylor_green, 'Taylor–Green 涡（高对称）'),
    'helix': (dg.double_helix, '双螺旋涡管对（手性交替）'),
}


def _field(name, n):
    fn, tag = FIELDS[name]
    return fn(n), tag


def _fmt(x, w=13):
    return f'{x:>{w}.6e}' if abs(x) < 1e5 or x == 0 else f'{x:>{w}.4f}'


def cmd_stats(a):
    print('=' * 78)
    print('全量判据统计（强涡度集 Ω_λ，λ = %.2f）' % a.lam)
    print('  Q      = e₂·H_tf·e₁        ★ 规范相关：e₁→−e₁ 时变号')
    print('  Qhat   = Q/|ω|²            ★ 归一化，但**仍**规范相关')
    print('  chihat = −tr(H_tf·Ŝ)/|ω|²  ★ 规范无关、尺度不变（本轮新增）')
    print('  mu     = |h₁₂|/(|h₁₁|+|h₂₂|)  ★ 规范无关、无纲')
    print('=' * 78)
    hdr = (f'{"流场":<26}{"⟨Q⟩":>14}{"⟨Q̂⟩":>14}{"⟨χ̂⟩":>14}'
           f'{"⟨μ⟩":>12}{"Q<0%":>8}{"χ̂>0%":>8}')
    print(hdr)
    print('-' * 78)
    for name in ('abc', 'tg', 'helix'):
        u, tag = _field(name, a.n)
        s = si.stats(u, lam=a.lam, nu=a.nu)
        print(f'{tag:<26}{_fmt(s["Q"], 14)} {_fmt(s["Qhat"], 14)} '
              f'{_fmt(s["chihat"], 14)} {_fmt(s["mu"], 12)} '
              f'{s["Q_neg_frac"]*100:>7.1f}%{s["chi_pos_frac"]*100:>7.1f}%')
    print('=' * 78)
    print('判读：χ̂ > 0 ⇒ 压力 Hessian 反抗应变（耗尽）；χ̂ < 0 ⇒ 助推。')
    print('      Q 列的符号仅供参考，务必与 gauge 子命令一起看。')
    print('=' * 78)


def cmd_scale(a):
    print('=' * 78)
    print('R1 尺度不变性 · 双重检验')
    print('  A 组：u → 3u      期望 ⟨Q⟩×9、⟨Q̂⟩×1')
    print('  B 组：λ=2 NS 缩放 期望 ⟨Q⟩×16、⟨Q̂⟩×1、⟨χ̂⟩×1')
    print('=' * 78)
    for name in ('abc', 'helix'):
        u, tag = _field(name, a.n)
        r = si.scale_report(u, lam=a.lam, nu=a.nu)
        print(f'\n--- {tag} ---')
        print(f'{"":<24}{"⟨Q⟩":>15}{"⟨Q̂⟩":>15}{"⟨χ̂⟩":>15}{"‖ω‖_∞":>14}')
        for t, q, qh, ch, om in r['rows']:
            print(f'{t:<24}{_fmt(q,15)}{_fmt(qh,15)}{_fmt(ch,15)}{_fmt(om,14)}')
        rt, ex, tol = r['ratio'], r['expect'], r['tol']
        print(f'  ' + '-' * 68 + f'   （B 组低通 |m| ≤ {r["kc"]}）')
        for k in ('A_Q', 'A_qhat', 'A_chihat', 'B_Q', 'B_qhat', 'B_chihat'):
            got, want, t = rt[k], ex[k], tol[k]
            if got != got:                       # NaN
                mark = '—'
            else:
                mark = '✅' if abs(got - want) <= t * abs(want) else '❌'
            print(f'  {k:<12} 实测 {got:>12.5f}   期望 {want:>8.2f}'
                  f'   容差 ±{t*100:>4.0f}%   {mark}')
    print('\n' + '=' * 78)
    print('结论口径：')
    print('  · A 组（幅度 ×3）无混叠，是干净的量纲检验：⟨Q⟩×9 精确、⟨Q̂⟩×1 精确')
    print('    ⇒ Q ~ u²/L²，与 |ω|² 同量纲；归一化 ⟨Q/|ω|²⟩ 才是无纲量。')
    print('  · B 组（真 NS 缩放 λ=2）受离散采样与混叠限制，只判量级。')
    print('  · 共同后果：裸 ⟨Q⟩ 的「→ 0」判据是**尺度伪影**——')
    print('    只要把镜头往细尺度推（λ→0），Q 自带 λ⁴ 因子会自动趋 0，')
    print('    与"耗尽是否失效"无关。必须用 ⟨Q̂⟩ 或 ⟨χ̂⟩。')
    print('=' * 78)


def cmd_gauge(a):
    print('=' * 78)
    print('规范自由度检验：特征向量只定义到 ±')
    print('=' * 78)
    for name in ('abc', 'tg', 'helix'):
        u, tag = _field(name, a.n)
        g = si.gauge_report(u, lam=a.lam, nu=a.nu)
        print(f'\n--- {tag} ---')
        print(f'{"规范":<18}{"⟨Q⟩":>15}{"⟨Q̂⟩":>15}{"Q<0 占比":>12}'
              f'{"⟨χ̂⟩":>15}{"⟨μ⟩":>12}')
        for k, v in g.items():
            print(f'{k:<18}{_fmt(v["Q"],15)}{_fmt(v["Qhat"],15)}'
                  f'{v["Q_neg_frac"]*100:>11.1f}%{_fmt(v["chihat"],15)}'
                  f'{_fmt(v["mu"],12)}')
    print('\n' + '=' * 78)
    print('若 ⟨Q⟩/Q<0 占比随规范整列变号 ⇒ 主论文 §4.4 / 03 文档里那张')
    print('「⟨Q⟩ 符号」判据表在规范固定前**不可用于判定**，必须改用 χ̂ / μ。')
    print('=' * 78)


def cmd_iso(a):
    import _isotropy_control as ic
    ic.run(a)


def cmd_evolve(a):
    import _ns_solver as ns
    ns.run(a)


def main():
    ap = argparse.ArgumentParser(description='A/B 框架完成度推进工具')
    sub = ap.add_subparsers(dest='cmd', required=True)

    def common(p):
        p.add_argument('--n', type=int, default=32)
        p.add_argument('--nu', type=float, default=1e-4)
        p.add_argument('--lam', type=float, default=0.5)

    p = sub.add_parser('stats'); common(p); p.set_defaults(f=cmd_stats)
    p = sub.add_parser('scale'); common(p); p.set_defaults(f=cmd_scale)
    p = sub.add_parser('gauge'); common(p); p.set_defaults(f=cmd_gauge)

    p = sub.add_parser('iso'); common(p)
    p.add_argument('--seeds', type=int, default=5)
    p.set_defaults(f=cmd_iso)

    p = sub.add_parser('evolve'); common(p)
    p.add_argument('--ic', default='helix', choices=list(FIELDS))
    p.add_argument('--T', type=float, default=20.0)
    p.add_argument('--dt', type=float, default=0.01)
    p.add_argument('--every', type=int, default=50, help='每多少步采样一次')
    p.add_argument('--out', default=None, help='CSV 输出路径')
    p.set_defaults(f=cmd_evolve)

    a = ap.parse_args()
    a.f(a)
    return 0


if __name__ == '__main__':
    sys.exit(main())
