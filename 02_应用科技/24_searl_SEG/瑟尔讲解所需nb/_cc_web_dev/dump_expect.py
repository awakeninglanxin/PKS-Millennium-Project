# -*- coding: utf-8 -*-
"""dump_expect.py — 生成 expect_cc.json（网页端在线对拍的黄金基准）
每 case 存 161 点网格上的 f / t(=-f') / n̂，以及常数与层颜色。
自检：f' 闭式 vs 中心差分；n̂ 单位长度；n̂·切向 ≈ 0；f 偶函数；2π 周期。
"""
import io
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref  # noqa

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'expect_cc.json')


def main():
    worst = {}

    def up(key, v):
        worst[key] = max(worst.get(key, 0.0), v)

    cases = []
    for cs in ref.CASES:
        a, b = cs['a'], cs['b']
        xs = ref.grid_x(ref.NPTS_FINE, ref.DX_FINE)
        f, t, nx, ny = [], [], [], []
        for x in xs:
            f.append(ref.cosf(x, a, b))
            t.append(-ref.fp(x, a, b))            # cosDir 分子 = -f'
            n = ref.cos_dir(x, a, b)
            nx.append(n[0])
            ny.append(n[1])
            # 自检 1：f' 闭式 vs 中心差分（避开 |cos| 过小处；大梯度下用相对误差）
            if abs(math.cos(x)) > 0.05:
                h = 1e-5
                fd = (ref.cosf(x + h, a, b) - ref.cosf(x - h, a, b)) / (2 * h)
                up('fp_err', abs(ref.fp(x, a, b) - fd) / (1.0 + abs(fd)))
            # 自检 2：n̂ 单位长度
            up('unit_err', abs(math.hypot(n[0], n[1]) - 1.0))
            # 自检 3：n̂ ⟂ 切向 (1, f')（n̂ = (-f',1)/n，点积 = -f'+f' = 0）
            d = ref.fp(x, a, b)
            up('perp_err', abs(n[0] * 1.0 + n[1] * d))
        # 自检 4：f 偶函数（网格上 x 与 -x 对称：网格中心对称）
        for i in range(ref.NPTS_FINE):
            j = ref.NPTS_FINE - 1 - i
            up('even_err', abs(f[i] - ref.cosf(-xs[i], a, b)))
            assert abs(xs[i] + xs[j]) < 1e-12
        # 自检 5：2π 周期（|cos|^(b-1) 与 sin/cos 同周期）
        for x in [0.3, 1.1, 2.7, -4.2]:
            up('period_err', abs(ref.cosf(x, a, b) - ref.cosf(x + ref.TAU, a, b)))
        cases.append(dict(a=a, b=b, xs=xs, f=f, t=t, nx=nx, ny=ny))

    # 常数自检
    assert abs(ref.EPS - math.pi / 80.0) < 1e-15
    assert abs(ref.DX_FINE - 241.0 * math.pi / 6400.0) < 1e-15
    assert abs(ref.grid_x(ref.NPTS_FINE, ref.DX_FINE)[-1] - (ref.L + ref.EPS)) < 1e-9
    assert ref.PLOT_PTS == 51
    # 层颜色端点
    c0, c24 = ref.layer_color(0), ref.layer_color(24)
    assert c0 == (0.1, 0.4, 0.0) and abs(c24[2] - 0.4) < 1e-15
    assert len(ref.offset_family(1, 1)[3]) == 25

    consts = dict(
        L=ref.L, eps=ref.EPS, dxFine=ref.DX_FINE, dxCoarse=ref.DX_COARSE,
        nptsFine=ref.NPTS_FINE, nptsCoarse=ref.NPTS_COARSE,
        alpha=ref.ALPHA, redHalf=ref.RED_HALF, layers=ref.N_LAYERS,
        plotY=list(ref.PLOT_Y), imgW=ref.IMG_W, imgH=ref.IMG_H,
        blackTh=ref.BLACK_TH, thinTh=ref.THIN_TH, plotPts=ref.PLOT_PTS,
        colors=[list(ref.layer_color(k)) for k in range(ref.N_LAYERS)],
    )
    data = dict(cases=cases, consts=consts)
    io.open(OUT, 'w', encoding='utf-8').write(json.dumps(data))
    print('WROTE %s (%d bytes)' % (OUT, len(json.dumps(data).encode())))
    for k, v in sorted(worst.items()):
        print('  selfcheck %-10s worst = %.3e' % (k, v))
    lim = dict(fp_err=1e-6, unit_err=1e-12, perp_err=1e-12,
               even_err=1e-12, period_err=1e-12)
    bad = [k for k, v in worst.items() if v > lim[k]]
    if bad:
        raise SystemExit('SELF-CHECK FAILED: %s' % bad)
    print('SELF-CHECK PASS (5 groups)')


if __name__ == '__main__':
    main()
