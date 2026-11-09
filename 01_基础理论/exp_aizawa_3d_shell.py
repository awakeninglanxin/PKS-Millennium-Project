# -*- coding: utf-8 -*-
"""
exp_aizawa_3d_shell.py
=========================================================================
补齐上一轮漏掉的 3D 视图：把 2D 拟合出的那条「蛋形闭合曲线」绕 z 轴
旋转成壳（实际是一个桶形/环面壳，不是实心蛋），与真实 RK4 的
(x, y, z) 点云叠在同一张【等轴测】图里，并给出可证伪的包含率。

数据源（全部逐字来自老师项目，无插值、无手填）：
  [3D 方程] 04_学术论文/23_黎曼假设证明/_web/90_js.html L1512 azDeriv
            L1519 azStep (DT=0.02) / L1560 azBuild (2600 步瞬态 + 24000 步每 3 点)
            L1621 azProj —— 标准 30° 等轴角，正交无透视，单一尺度 sc
  [2D 蛋形] 01_基础理论/AAA_PKS代码族_3D参数台.html L2704 f2Egg
            + 上一轮 exp_egg_phase_boundary.py 的拟合结果 egg_phase_fit.json

⚠ 等轴比（老师 2026-11-06 要求 / SOUL 铁律 243）：
   3D 投影里 x/y/z 共用同一个 sc，绝不许分轴 scale。
   绕 z 轴 yaw 自转会让物体坐标轴的屏幕投影长度发生【轴测缩短】
   （|ex| = sc*sqrt(1-cos(yaw)sin(yaw))），这是正交投影的几何效应，
   不是轴比失真；页面会把三个长度如实显示出来，不隐瞒。

产物：aizawa_3d_shell.json（供网页内联，体积很小；3D 点云由页面 JS
      用同一套 RK4 实时重算，本脚本另给一份 Python 基准供逐点核对）
"""

import json
import math
import os
import re
import numpy as np

from exp_egg_phase_boundary import rk4  # 同一套 az_deriv + DT=0.02

HERE = os.path.dirname(os.path.abspath(__file__))
FIT = os.path.join(HERE, 'egg_phase_fit.json')
OUT = os.path.join(HERE, 'aizawa_3d_shell.json')
PAGE = os.path.join(HERE, 'AAA_Aizawa_3D等轴测_蛋形壳.html')

CASES = [
    ('shot1', 0.695, 4.0),   # 老师截图 1：b=0.695
    ('shot3', 0.710, 5.7),   # 老师截图 3
    ('default', 0.700, 3.5),  # 原页面默认（lambda_1>0，混沌）
]
NB = 140  # z 分箱数


def build3(b, d, n_trans=2600, n_tot=24000):
    """与 90_js.html azBuild() 逐字一致，但保留 (x,y,z) 而非只留 (z,r)。"""
    s = np.array([0.1, 0.0, 0.0])
    for _ in range(n_trans):
        s = rk4(s, b, d)
        if not np.all(np.isfinite(s)) or np.max(np.abs(s)) > 12:
            s = np.array([0.1, 0.0, 0.0])
    P = []
    for i in range(n_tot):
        s = rk4(s, b, d)
        if not np.all(np.isfinite(s)) or np.max(np.abs(s)) > 12:
            s = np.array([0.1, 0.0, 0.0])
            continue
        if i % 3:
            continue
        if math.hypot(s[0], s[1]) > 6:
            continue
        P.append((s[0], s[1], s[2]))
    return np.array(P)


def shell_bands(curve, nb=NB):
    """把 (z,r) 闭合曲线拆成单值的【外壁 Ro(z)】与【内壁 Ri(z)】。

    曲线是绕 (z_c, r_c) 的闭合环：竖线 z=const 与它一般交于两点，
    大的属外壁、小的属内壁。绕 z 轴旋转这条闭合曲线，得到的就是
    「中间鼓、两端收」的桶形壳（26_sec10.html 图 10 的说法），不是实心蛋。

    ⚠ 必须对多边形【逐边求交】，不能「按 z 分箱取落在箱里的曲线点」——
      曲线只有 361 点、分 140 箱时每箱常只有 1~2 点，取 max 会系统性
      低估外壁，把正常的点误判成「溢出」（第一版就踩了这个坑）。
    """
    z, r = curve[:, 0], curve[:, 1]
    zlo, zhi = float(z.min()), float(z.max())
    ctr = zlo + (np.arange(nb) + 0.5) * (zhi - zlo) / nb

    z0, z1 = z[:-1], z[1:]
    r0, r1 = r[:-1], r[1:]
    dz = z1 - z0
    good = np.abs(dz) > 1e-12
    z0, z1, r0, r1, dz = z0[good], z1[good], r0[good], r1[good], dz[good]

    Ro = np.full(nb, np.nan)
    Ri = np.full(nb, np.nan)
    for k, zq in enumerate(ctr):
        m = ((z0 <= zq) & (z1 > zq)) | ((z1 <= zq) & (z0 > zq))
        if not m.any():
            continue
        rv = r0[m] + (zq - z0[m]) / dz[m] * (r1[m] - r0[m])
        Ro[k], Ri[k] = rv.max(), rv.min()
    for arr in (Ro, Ri):
        ok = np.isfinite(arr)
        if ok.sum() < 2:
            arr[:] = 0.0
        else:
            arr[~ok] = np.interp(ctr[~ok], ctr[ok], arr[ok])
    return ctr, Ro, Ri, zlo, zhi


def env_bands(P, nb=NB):
    """对照组：数据【自己】的桶形壳。

    沿用 90_js.html azBuild() 的 AZ.env 口径：沿 z 分箱，
    r 的 0.97 分位 = 外壁、0.16 分位 = 内壁。
    """
    z, r = P[:, 2], np.hypot(P[:, 0], P[:, 1])
    zlo, zhi = float(z.min()), float(z.max())
    edges = np.linspace(zlo, zhi, nb + 1)
    ctr = 0.5 * (edges[:-1] + edges[1:])
    Ro = np.full(nb, np.nan)
    Ri = np.full(nb, np.nan)
    for k in range(nb):
        m = (z >= edges[k]) & (z <= edges[k + 1])
        if m.sum() >= 5:
            Ro[k] = np.quantile(r[m], 0.97)
            Ri[k] = np.quantile(r[m], 0.16)
    for arr in (Ro, Ri):
        ok = np.isfinite(arr)
        arr[~ok] = np.interp(ctr[~ok], ctr[ok], arr[ok])
    return ctr, Ro, Ri, zlo, zhi


def coverage(P, ctr, Ro, Ri, zlo, zhi, b):
    """3D 视角才问得出的问题：真点云有多少落在蛋形壳【里面】？"""
    z = P[:, 2]
    r = np.hypot(P[:, 0], P[:, 1])
    inz = (z >= zlo) & (z <= zhi)
    n = int(P.shape[0])
    ov = np.interp(z[inz], ctr, Ro)
    iv = np.interp(z[inz], ctr, Ri)
    rr = r[inz]
    outer = rr > ov
    inner = rr < iv
    inside = ~(outer | inner)
    # z=b 薄切片（90_js.html azBuild 的 w=0.028 口径）
    sl = r[np.abs(z - b) <= 0.028]
    return {
        'npts': n,
        'n_in_z': int(inz.sum()),
        'n_outside_z': int((~inz).sum()),
        'n_inside': int(inside.sum()),
        'n_outer': int(outer.sum()),
        'n_inner': int(inner.sum()),
        'pct_inside': float(100.0 * inside.sum() / max(inz.sum(), 1)),
        'pct_outer': float(100.0 * outer.sum() / max(inz.sum(), 1)),
        'pct_inner': float(100.0 * inner.sum() / max(inz.sum(), 1)),
        'over_mean': float(np.mean(rr[outer] - ov[outer])) if outer.any() else 0.0,
        'over_max': float(np.max(rr[outer] - ov[outer])) if outer.any() else 0.0,
        'zmin': float(z.min()), 'zmax': float(z.max()),
        'rmax': float(r.max()), 'rmin': float(r.min()),
        'slice_n': int(sl.size),
        'slice_A': float(np.quantile(sl, 0.25)) if sl.size else 0.0,
        'slice_B': float(np.quantile(sl, 0.93)) if sl.size else 0.0,
        'slice_sigma': float(np.quantile(sl, 0.93) - np.quantile(sl, 0.25)) if sl.size else 0.0,
        'R_at_b': float(np.interp(b, ctr, Ro)),
    }


def inject_page(payload):
    """把数据幂等地注入页面（整块替换，重跑不会重复插入）。

    页面本身是纯源码：HTML + JS 手写，数据只占这一块
    <script id="d3data" type="application/json">…</script>。
    改页面其它部分不受影响，改数据只需重跑本脚本。
    """
    if not os.path.exists(PAGE):
        print('! 页面不存在，跳过注入：', PAGE)
        return
    h = open(PAGE, encoding='utf-8').read()
    block = ('<script id="d3data" type="application/json">'
             + payload + '</script>')
    pat = r'<script id="d3data" type="application/json">.*?</script>'
    n = len(re.findall(pat, h, flags=re.S))
    if n != 1:
        raise RuntimeError(f'页面里 d3data 块应恰好 1 个，实测 {n} 个，拒绝注入')
    h = re.sub(pat, lambda _: block, h, count=1, flags=re.S)
    open(PAGE, 'w', encoding='utf-8').write(h)
    print('-> 已注入', PAGE, len(h), 'chars')


def main():
    fit = json.load(open(FIT, encoding='utf-8'))
    out = {'_meta': {
        'proj': '30deg 等轴测，正交无透视，xyz 共用单一尺度 sc（SOUL 铁律 243）',
        'rk4': '90_js.html L1512/L1519/L1560 逐字复现，DT=0.02，2600 瞬态 + 24000 步每 3 点',
        'egg': 'egg_phase_fit.json 的 egg_fit.curve（f2Egg 拟合，361 点闭合曲线）',
        'note': '3D 点云由页面 JS 用同一套 RK4 实时重算；本文件的 js_baseline 供逐点核对',
    }, 'cases': {}}

    for name, b, d in CASES:
        P = build3(b, d)
        curve = np.array(fit[name]['egg_fit']['curve'])
        ctr, Ro, Ri, zlo, zhi = shell_bands(curve)
        cov = coverage(P, ctr, Ro, Ri, zlo, zhi, b)
        ectr, eRo, eRi, ezlo, ezhi = env_bands(P)
        cov_env = coverage(P, ectr, eRo, eRi, ezlo, ezhi, b)
        ef = fit[name]['egg_fit']

        out['cases'][name] = {
            'b': b, 'd': d,
            'z0': ef['z0'], 'alpha_deg': ef['alpha_deg'],
            'A': ef['A'], 'B': ef['B'], 'rot_deg': ef['rot_deg'],
            'rms_rel': ef['rms_rel'],
            'env_box': fit[name]['env_box'],
            'alpha_crit_deg': fit[name]['alpha_crit_deg'],
            'curve': curve.round(5).tolist(),           # 经线母线 (z, r)
            'ctr': ctr.round(5).tolist(),
            'Ro': Ro.round(5).tolist(),                  # 蛋形壳外壁
            'Ri': Ri.round(5).tolist(),                  # 蛋形壳内壁
            'zlo': zlo, 'zhi': zhi,
            'env_ctr': ectr.round(5).tolist(),
            'env_Ro': eRo.round(5).tolist(),             # 数据自己的壳（对照）
            'env_Ri': eRi.round(5).tolist(),
            'cov': cov,
            'cov_env': cov_env,
            'js_baseline': P[:8].round(9).tolist(),     # JS/Python 一致性基准
        }

        print(f'[{name}] b={b} d={d}  点数={cov["npts"]}  '
              f'z=[{cov["zmin"]:.3f},{cov["zmax"]:.3f}] r_max={cov["rmax"]:.3f}')
        print(f'   切片 A={cov["slice_A"]:.4f} B={cov["slice_B"]:.4f} '
              f'sigma={cov["slice_sigma"]:.4f} (n={cov["slice_n"]})')
        print(f'   蛋形壳 包含 {cov["pct_inside"]:.2f}% | 溢出外壁 {cov["pct_outer"]:.2f}% '
              f'(均 {cov["over_mean"]:.4f} 峰 {cov["over_max"]:.4f}) | 内柱 {cov["pct_inner"]:.2f}%')
        print(f'   数据壳 包含 {cov_env["pct_inside"]:.2f}% | 溢出外壁 {cov_env["pct_outer"]:.2f}% '
              f'| 内柱 {cov_env["pct_inner"]:.2f}%   ← 上界对照')
        print(f'   z 落在曲线范围外 {cov["n_outside_z"]} 点；'
              f'R(b)={cov["R_at_b"]:.4f}；拟合 alpha={ef["alpha_deg"]:.2f}deg '
              f'临界={fit[name]["alpha_crit_deg"]:.2f}deg')
        print()

    payload = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(payload)
    print('->', OUT, os.path.getsize(OUT), 'bytes')
    inject_page(payload)


if __name__ == '__main__':
    main()
