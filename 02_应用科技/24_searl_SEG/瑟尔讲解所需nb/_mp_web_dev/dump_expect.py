# -*- coding: utf-8 -*-
"""生成独立黄金基准 expect_mp.json，并做 Rodrigues 闭式自检。"""
import json, math, os
import ref

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = [
    dict(name='default_zero', a=[0, 0, 0, 0], zoom=0.08),
    dict(name='all_pos', a=[0.6, -0.4, 0.3, -0.2], zoom=0.08),
    dict(name='dipole_only', a=[1, 0, 0, 0], zoom=0.001),
    dict(name='quadrupole_only', a=[0, -1, 0, 0], zoom=0.15),
    dict(name='mixed_extreme', a=[-0.8, 0.9, -0.7, 0.5], zoom=0.045),
]
XS = [-1.0, -0.7, -0.35, 0.0, 0.35, 0.7, 1.0]
THS = [0.0, 0.2, 0.5, 1.0, math.pi / 2, 2.2, 2.8, math.pi]
PHS = [0.0, 0.7, 2.1, 4.5]


def poly_coeff(n):
    """由 Rodrigues 公式 (1/(2^n n!)) d^n/dx^n (x^2-1)^n 独立推导系数。"""
    # (x^2-1)^n 展开：sum_{k} C(n,k) (-1)^{n-k} x^{2k}
    p = [0.0] * (2 * n + 1)
    for k in range(n + 1):
        p[2 * k] = math.comb(n, k) * ((-1) ** (n - k))
    for _ in range(n):
        d = [0.0] * (len(p) - 1)
        for i in range(1, len(p)):
            d[i - 1] = p[i] * i
        p = d
    fac = 1.0 / (2 ** n * math.factorial(n))
    return [v * fac for v in p]


def polyval(coeff, x):
    return sum(c * x ** i for i, c in enumerate(coeff))


def polyder(coeff, x):
    return sum(i * c * x ** (i - 1) for i, c in enumerate(coeff) if i > 0)


def main():
    worst = dict(rodrigues=0.0, deriv=0.0, parity=0.0, orth=0.0,
                 tang_th=0.0, tang_ph=0.0, axisym=0.0)
    coeffs = {n: poly_coeff(n) for n in (2, 4, 6, 8)}
    # 自检 1：显式闭式 vs 独立 Rodrigues 符号微分系数
    for n in (2, 4, 6, 8):
        for x in XS:
            e = abs(ref.legendre_explicit(n, x) - polyval(coeffs[n], x))
            worst['rodrigues'] = max(worst['rodrigues'], e)
            e2 = abs(ref.dlegendre_explicit(n, x) - polyder(coeffs[n], x))
            worst['deriv'] = max(worst['deriv'], e2)
        worst['parity'] = max(worst['parity'],
                              abs(ref.legendre_explicit(n, 1) - 1),
                              abs(ref.legendre_explicit(n, -1) - 1))
    # 自检 2：Legendre 正交性 ∫_{-1}^1 P_n P_m dx = 2/(2n+1) δ_nm（Simpson）
    for n in (2, 4, 6, 8):
        for m in (2, 4, 6, 8):
            N = 800
            h = 2.0 / N
            s = 0.0
            for i in range(N + 1):
                x = -1 + i * h
                w = 1 if i in (0, N) else (4 if i % 2 else 2)
                s += w * ref.legendre_explicit(n, x) * ref.legendre_explicit(m, x)
            s *= h / 3
            want = 2.0 / (2 * n + 1) if n == m else 0.0
            worst['orth'] = max(worst['orth'], abs(s - want))
    # 自检 3：解析法向 ⟂ ∂P/∂θ, ∂P/∂φ；轴对称
    for c in CASES:
        a = c['a']
        for th in THS:
            if th in (0.0, math.pi):
                continue
            for ph in PHS:
                n = ref.surface_normal(th, ph, a)
                r = ref.r_of(th, a)
                dr = ref.dr_dtheta(th, a)
                st, ct = math.sin(th), math.cos(th)
                cp, sp = math.cos(ph), math.sin(ph)
                pt = [(dr * st + r * ct) * cp, (dr * st + r * ct) * sp, dr * ct - r * st]
                pf = [-r * st * sp, r * st * cp, 0.0]
                worst['tang_th'] = max(worst['tang_th'], abs(sum(pt[k] * n[k] for k in range(3))))
                worst['tang_ph'] = max(worst['tang_ph'], abs(sum(pf[k] * n[k] for k in range(3))))
                worst['axisym'] = max(worst['axisym'],
                                      abs(math.sqrt(sum(v * v for v in ref.surface_point(th, ph, a)))
                                          - abs(r)))
    lim = dict(rodrigues=1e-12, deriv=1e-11, parity=1e-12, orth=1e-6,
               tang_th=1e-10, tang_ph=1e-10, axisym=1e-12)
    for k, v in worst.items():
        if v > lim[k]:
            raise SystemExit('自检 %s 失败: %.3e > %.3e' % (k, v, lim[k]))
    print('黄金基准自检 PASS：' + ', '.join('%s=%.2e' % (k, v) for k, v in worst.items()))

    out = dict(cases=[], legendre={str(n): [polyval(coeffs[n], x) for x in XS] for n in (2, 4, 6, 8)},
               xs=XS, ths=THS, phs=PHS,
               note='Independent Rodrigues closed form; app.js uses 3-term recurrence')
    for c in CASES:
        a = c['a']
        verts, norms = ref.mesh(a)
        bb = ref.bounds(verts)
        cam = ref.camera(bb, 558.0 / 350.0, c['zoom'])
        out['cases'].append(dict(
            name=c['name'], a=a, zoom=c['zoom'],
            r=[ref.r_of(th, a) for th in THS],
            dr=[ref.dr_dtheta(th, a) for th in THS],
            pts=[[ref.surface_point(th, ph, a) for ph in PHS] for th in THS],
            norms=[[ref.surface_normal(th, ph, a) for ph in PHS] for th in THS],
            bounds=bb, cam=cam,
        ))
    path = os.path.join(HERE, 'expect_mp.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print('WROTE %s (%d bytes, %d cases)' % (path, os.path.getsize(path), len(CASES)))


if __name__ == '__main__':
    main()
