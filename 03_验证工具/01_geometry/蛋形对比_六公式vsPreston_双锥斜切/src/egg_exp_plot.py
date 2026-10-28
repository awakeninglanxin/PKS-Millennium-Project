# -*- coding: utf-8 -*-
"""
egg_exp_plot.py -- 把「指数蛋」与既有三体系画成一张四面板对照图
==================================================================
  A  四条轮廓叠加（长轴 = 1，钝端朝下）：黄金极限蛋 / 八度蛋 / Preston 最优 / 指数蛋 a=1
  B  a 的单参数曲线：形状指数 SI(a) 与端点曲率比 kappa(a)
  C  轮廓差（对黄金蛋 / 八度蛋 / Preston）随 a 的变化 + 各自最优 a
  D  a 的形状族（六条不同 a 的轮廓叠画，长轴 = 1）

输出：figs/egg_exp_vs_family.png
跑法：python src/egg_exp_plot.py
"""
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import gridspec

HERE = os.path.dirname(os.path.abspath(__file__))
ARCH = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import egg_exp_curve as X                      # noqa: E402
import egg_harmonic_symmetry as H              # noqa: E402
import egg_six_vs_preston as M                 # noqa: E402

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

C_GOLD = '#c8912a'
C_OCT = '#7d3c98'
C_RED = '#c0392b'
C_CYAN = '#0b7285'
C_INK, C_DIM, C_LINE = '#1c1c1c', '#767676', '#e2e1dc'

IN_JSON = os.path.join(ARCH, 'data', 'egg_exp_curve.json')
IN_OCT = os.path.join(ARCH, 'data', 'egg_feat_octave.json')
OUT_PNG = os.path.join(ARCH, 'figs', 'egg_exp_vs_family.png')


# ---------------------------------------------------------------- 工具
def outline_norm(x, y):
    """长轴 = 1、居中、钝端朝下（复用主脚本 norm_curve 的约定）"""
    Xc, Yc = M.norm_curve(x, y)
    return np.asarray(Xc, float), np.asarray(Yc, float)


def curve_of(kE, n_half=4000):
    e = H.GoldenEgg(kE, n_half=n_half)
    return np.asarray(e.x, float), np.asarray(e.y, float)


def preston_curve(c1, c2, c3, B):
    pp = M.preston_profile(c1, c2, c3, B, 1.0)
    x, y = np.asarray(pp['x'], float), np.asarray(pp['y'], float)
    return H.mirror_closed(x, y)


def si_of(x, y):
    return 2.0 * float(np.max(np.abs(x))) / float(np.ptp(y))


def check_margins(path, min_px=8):
    """★ 自检：出图四边必须留白 ≥ min_px 像素。

    为什么必须做：本图 B 面板是 twinx，右侧多一层 y 轴刻度 + 轴标签，
    真看图时抓到「右边缘内容贴边 0 px ⇒ 标签被裁掉半个字」。
    只靠肉眼在缩略图上看不出来，所以把判据写成代码 —— 违背就抛错，不许静默出图。
    """
    from PIL import Image
    im = np.asarray(Image.open(path).convert('RGB'))
    nz = np.any(im < 245, axis=2)
    H, W = nz.shape
    cols = np.nonzero(nz.any(axis=0))[0]
    rows = np.nonzero(nz.any(axis=1))[0]
    m = {'left': int(cols.min()), 'right': int(W - 1 - cols.max()),
         'top': int(rows.min()), 'bottom': int(H - 1 - rows.max())}
    print('  边距自检（px）：left=%d  top=%d  right=%d  bottom=%d'
          % (m['left'], m['top'], m['right'], m['bottom']))
    bad = [k for k, v in m.items() if v < min_px]
    if bad:
        raise RuntimeError('图像内容贴边/被裁：%s（要求 ≥ %d px）' % (', '.join(bad), min_px))
    return m


# ---------------------------------------------------------------- 主图
def main():
    d = json.load(open(IN_JSON, encoding='utf-8'))
    do = json.load(open(IN_OCT, encoding='utf-8'))
    gf = do['fits']['golden']
    a1, sweep = d['a1'], d['sweep']
    bg, bo = d['targets']['best_golden'], d['targets']['best_octave']
    A_MAX = d['meta']['a_max']

    # ---------- 数据 ----------
    gx, gy = curve_of(H.KE_GOLD)
    ox, oy = curve_of(H.KE_OCT)
    px, py = preston_curve(gf['c1'], gf['c2'], gf['c3'], gf['B'])
    ex, ey, _, _ = X.exp_curve(1.0, 6000)

    GX, GY = outline_norm(gx, gy)
    OX, OY = outline_norm(ox, oy)
    PX, PY = outline_norm(px, py)
    EX, EY = outline_norm(ex, ey)
    s_gold, s_oct = si_of(gx, gy), si_of(ox, oy)
    # ★ Preston 的 SI 必须用解析长轴 1.0（preston_profile 的 v 采样避开了端点，
    #   y 极差 = 0.99999·L，用 ptp 会把 SI 系统性抬高 1e-5 —— 见 ENGINEERING 142）
    s_pres = 2.0 * float(np.max(np.abs(px))) / 1.0
    s_exp = si_of(ex, ey)

    A_ = np.array([r['a'] for r in sweep])
    SI_ = np.array([r['SI'] for r in sweep])
    KP_ = np.array([r['kappa_ratio'] for r in sweep])
    DG_ = np.array([100 * r['vs_golden'] for r in sweep])
    DO_ = np.array([100 * r['vs_octave'] for r in sweep])
    DP_ = np.array([100 * r['vs_preston'] for r in sweep])

    fig = plt.figure(figsize=(13.8, 10.6), dpi=160)
    # ★ right 由 0.975 收到 0.948：B 面板是 twinx，右侧要同时容纳
    #   第二层 y 刻度（3.0/2.5/…）+ 旋转 90° 的轴标签，0.975 只剩 55 px ⇒ 标签被裁。
    gs = gridspec.GridSpec(2, 2, figure=fig, left=0.062, right=0.948,
                           top=0.880, bottom=0.062, hspace=0.30, wspace=0.245)
    fig.suptitle('第四种生成机制：指数蛋   $x^{2}+y^{2}+z^{2}=a\\,2^{z}$　'
                 '（正视 zx 平面，即 $x^{2}=a\\,2^{z}-z^{2}$）',
                 fontsize=15.5, y=0.962, color=C_INK)
    fig.text(0.5, 0.917,
             '闭合分支存在当且仅当 $0<a\\leq a_{\\max}=(2/\\ln 2)^{2}/2^{2/\\ln 2}=%.6f$　·　'
             '对照三条：黄金极限蛋 $k_E$=%.6f ／ 八度蛋 $k_E$=2 ／ Preston 四参数'
             % (A_MAX, H.KE_GOLD),
             ha='center', fontsize=10.6, color=C_DIM)

    # ================= A：四条轮廓 =================
    axA = fig.add_subplot(gs[0, 0])
    axA.axhline(0.0, color=C_LINE, lw=1.0, zorder=1)
    axA.axvline(0.0, color=C_LINE, lw=1.0, zorder=1)
    axA.plot(GX, GY, color=C_GOLD, lw=2.0, label='黄金极限蛋　SI = %.6f' % s_gold, zorder=3)
    axA.plot(OX, OY, color=C_OCT, lw=1.7, ls=(0, (6, 2.4)),
             label='八度蛋　SI = %.6f' % s_oct, zorder=3)
    axA.plot(PX, PY, color=C_RED, lw=1.5, ls=(0, (2.4, 1.7)),
             label='Preston 四参数　SI = %.6f' % s_pres, zorder=4)
    axA.plot(EX, EY, color=C_CYAN, lw=2.0, ls=(0, (7, 2.2, 1.6, 2.2)),
             label='指数蛋 $a$ = 1　SI = %.6f' % s_exp, zorder=2)
    axA.set_xlim(-0.455, 0.455)
    # ★ 底部多留 0.11（曲线只到 −0.5）——图例放这条空白带里，才不压曲线
    axA.set_ylim(-0.635, 0.545)
    axA.set_aspect('equal')
    axA.set_xlabel('半宽 / 长轴', fontsize=10.2)
    axA.set_ylabel('沿轴向的位置 / 长轴（钝端在下）', fontsize=10.2)
    axA.set_title('A　四条轮廓叠画（长轴 = 1）', fontsize=12.2, color=C_INK, pad=7)
    axA.legend(loc='lower center', ncol=2, fontsize=8.5, framealpha=0.96,
               borderpad=0.5, columnspacing=1.4, handlelength=2.6)
    axA.tick_params(labelsize=9)

    # ================= B：SI(a) 与 κ比(a) =================
    axB = fig.add_subplot(gs[0, 1])
    axB.plot(A_, SI_, color=C_CYAN, lw=2.1, label='形状指数 SI($a$)')
    axB.axhline(s_gold, color=C_GOLD, lw=1.3, ls=(0, (6, 2.4)))
    axB.text(0.045, s_gold + 0.006, '黄金蛋 SI = %.6f' % s_gold,
             color=C_GOLD, fontsize=8.8)
    axB.axhline(s_oct, color=C_OCT, lw=1.2, ls=(0, (3.4, 2.0)))
    axB.text(0.045, s_oct - 0.020, '八度蛋 SI = %.6f' % s_oct,
             color=C_OCT, fontsize=8.8)
    axB.plot([1.0], [s_exp], 'o', ms=7.4, mfc='white', mec=C_CYAN, mew=2.0, zorder=6)
    #   ★ 文字必须落在曲线下方：原来 s_exp+0.055 时文字顶边 0.855，正好压住
    #     x=0.80 处 SI≈0.845 的青色曲线；改成 +0.030 并加白底 bbox 双保险
    axB.annotate('$a$ = 1', xy=(1.0, s_exp), xytext=(0.78, s_exp + 0.030),
                 fontsize=9.4, color=C_CYAN, zorder=7,
                 arrowprops=dict(arrowstyle='-', color=C_CYAN, lw=0.9),
                 bbox=dict(fc='white', ec='none', alpha=0.92, pad=1.6))
    axB.plot([bg['a']], [bg['SI']], '*', ms=14, color=C_CYAN, zorder=6)
    axB.set_xlim(0.0, A_MAX * 1.015)
    axB.set_xlabel('$a$', fontsize=10.6)
    axB.set_ylabel('形状指数 SI = $2\\rho_{\\max}/L$', fontsize=10.2, color=C_CYAN)
    axB.tick_params(axis='y', labelcolor=C_CYAN, labelsize=9)
    axB.tick_params(axis='x', labelsize=9)
    axB.set_title('B　$a$ 的单调性：$a$ 越大，蛋越窄（SI 越小）',
                  fontsize=12.2, color=C_INK, pad=7)

    axB2 = axB.twinx()
    axB2.plot(A_, KP_, color=C_RED, lw=1.9, ls=(0, (5, 2)))
    axB2.axhline(1.0, color=C_DIM, lw=0.9, ls=':')
    axB2.set_ylabel('端点曲率比 $\\kappa_{tip}/\\kappa_{blunt}$', fontsize=10.2, color=C_RED)
    axB2.tick_params(axis='y', labelcolor=C_RED, labelsize=9)
    axB2.set_ylim(0.85, 3.4)
    axB2.plot([1.0], [a1['kappa_ratio']], 's', ms=7.0, mfc='white', mec=C_RED,
              mew=2.0, zorder=6)
    axB2.annotate('$a$ = 1 的 $\\kappa$ 比 = %.4f\n≈ 黄金蛋 %.4f（差 %.2f%%）'
                  % (a1['kappa_ratio'], d['reads']['golden']['kappa_ratio'],
                     100 * (a1['kappa_ratio'] / d['reads']['golden']['kappa_ratio'] - 1)),
                  xy=(1.0, a1['kappa_ratio']), xytext=(0.40, 0.30),
                  textcoords='axes fraction', fontsize=8.7, color=C_RED,
                  arrowprops=dict(arrowstyle='->', color=C_RED, lw=0.9),
                  bbox=dict(fc='#fbeeec', ec=C_RED, lw=0.7, alpha=0.92))
    h1, l1 = axB.get_legend_handles_labels()
    h2, l2 = axB2.get_legend_handles_labels()
    axB.legend(h1 + h2, l1 + l2, loc='upper right', fontsize=9.0, framealpha=0.94)

    # ================= C：轮廓差 =================
    axC = fig.add_subplot(gs[1, 0])
    axC.plot(A_, DG_, color=C_GOLD, lw=2.0, label='对黄金极限蛋')
    axC.plot(A_, DO_, color=C_OCT, lw=1.7, ls=(0, (6, 2.4)), label='对八度蛋')
    axC.plot(A_, DP_, color=C_RED, lw=1.3, ls=(0, (1.6, 1.4)), zorder=5,
             label='对 Preston 最优（与「对黄金蛋」几乎重合）')
    axC.plot([bg['a']], [100 * bg['vs_golden']], '*', ms=15, color=C_GOLD, zorder=6)
    axC.plot([bo['a']], [100 * bo['vs_octave']], '*', ms=13, color=C_OCT, zorder=6)
    axC.set_xlim(0.0, A_MAX * 1.015)
    axC.set_ylim(0.0, max(DG_.max(), DO_.max(), DP_.max()) * 1.10)
    axC.annotate('最贴黄金蛋\n$a$ = %.6f　差 %.3f%%' % (bg['a'], 100 * bg['vs_golden']),
                 xy=(bg['a'], 100 * bg['vs_golden']), xytext=(0.34, 0.44),
                 textcoords='axes fraction', fontsize=9.0, color=C_GOLD,
                 arrowprops=dict(arrowstyle='->', color=C_GOLD, lw=0.9),
                 bbox=dict(fc='#fbf5e8', ec=C_GOLD, lw=0.7, alpha=0.94))
    axC.annotate('最贴八度蛋\n$a$ = %.6f　差 %.3f%%' % (bo['a'], 100 * bo['vs_octave']),
                 xy=(bo['a'], 100 * bo['vs_octave']), xytext=(0.60, 0.72),
                 textcoords='axes fraction', fontsize=9.0, color=C_OCT,
                 arrowprops=dict(arrowstyle='->', color=C_OCT, lw=0.9),
                 bbox=dict(fc='#f5eef8', ec=C_OCT, lw=0.7, alpha=0.94))
    axC.axvline(1.0, color=C_CYAN, lw=1.2, ls=':')
    # ★ 标注必须避开右上角图例（真看图发现的实重叠）：
    #   原来放在 ylim 顶端 0.965 处、ha='left' ⇒ 正好被 legend 的白底盖住。
    #   改放轴底（曲线在 a=1 处最低也有 ~6.5%，底部 0–6% 是干净的空白带），
    #   并加白底 bbox 保证压不到网格线。
    axC.text(1.0, axC.get_ylim()[1] * 0.030, '$a$ = 1', color=C_CYAN, fontsize=9.2,
             ha='center', va='bottom',
             bbox=dict(fc='white', ec='none', alpha=0.92, pad=1.3))
    axC.set_xlabel('$a$', fontsize=10.6)
    axC.set_ylabel('轮廓差 = $\\max|\\Delta$半宽$|\\,/\\,\\max$半宽　（%）', fontsize=10.2)
    axC.set_title('C　指数蛋与三条既有曲线的最小最大偏差（同长轴 = 1，不做 SI 对齐）',
                  fontsize=12.2, color=C_INK, pad=7)
    axC.legend(loc='upper right', fontsize=9.4, framealpha=0.94)
    axC.tick_params(labelsize=9)
    axC.grid(alpha=0.16, lw=0.6)

    # ================= D：a 的形状族 =================
    axD = fig.add_subplot(gs[1, 1])
    axD.axhline(0.0, color=C_LINE, lw=1.0)
    axD.axvline(0.0, color=C_LINE, lw=1.0)
    A_FAM = [0.30, 0.60, 0.85, 1.00, bg['a'], 1.120]
    cols = plt.cm.viridis(np.linspace(0.10, 0.88, len(A_FAM)))
    for k, (av, cc) in enumerate(zip(A_FAM, cols)):
        fx, fy, _, _ = X.exp_curve(av, 4000)
        FX, FY = outline_norm(fx, fy)
        Rt, Rb = X.exp_pole_radii(av)
        kp = max(Rb, Rt) / min(Rb, Rt)
        lw = 2.6 if abs(av - 1.0) < 1e-9 else 1.7
        ls = '-' if abs(av - 1.0) < 1e-9 else (0, (5.5, 2.2))
        axD.plot(FX, FY, color=cc, lw=lw, ls=ls,
                 label='$a$ = %.4f　SI = %.4f　$\\kappa$ 比 = %.4f'
                       % (av, si_of(fx, fy), kp))
    axD.set_xlim(-0.455, 0.455)
    # ★ 底部多留 0.18 —— 6 行图例（2 列 = 3 行）放空白带，不压曲线
    axD.set_ylim(-0.680, 0.545)
    axD.set_aspect('equal')
    axD.set_xlabel('半宽 / 长轴', fontsize=10.2)
    axD.set_ylabel('沿轴向的位置 / 长轴（钝端在下）', fontsize=10.2)
    axD.set_title('D　$a$ 的形状族：往 $a_{\\max}$ 走，上端由圆顶（$\\rho\\sim\\sqrt{\\varepsilon}$）'
                  '收成尖点（$\\rho\\sim\\varepsilon$）',
                  fontsize=11.6, color=C_INK, pad=7)
    axD.legend(loc='lower center', ncol=2, fontsize=7.5, framealpha=0.96,
               borderpad=0.45, columnspacing=1.1, handlelength=2.4)
    axD.tick_params(labelsize=9)

    fig.savefig(OUT_PNG, facecolor='white')
    print('已写出 %s' % OUT_PNG)
    check_margins(OUT_PNG)
    print('  A 面板 SI：黄金 %.6f / 八度 %.6f / Preston %.6f / 指数 a=1 %.6f'
          % (s_gold, s_oct, s_pres, s_exp))
    print('  最贴黄金蛋 a = %.6f（%.4f%%）；最贴八度蛋 a = %.6f（%.4f%%）'
          % (bg['a'], 100 * bg['vs_golden'], bo['a'], 100 * bo['vs_octave']))


if __name__ == '__main__':
    main()
