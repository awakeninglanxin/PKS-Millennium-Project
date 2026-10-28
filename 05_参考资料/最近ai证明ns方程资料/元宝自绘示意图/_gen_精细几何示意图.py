# -*- coding: utf-8 -*-
"""
A/B 命题「精细几何」三条线索示意图生成器
对应元宝对话中三张自绘示意图的等价复刻（原图 URL 为签名链接，403 取不到）
输出：同目录下 01/02/03 三张 PNG
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'SimSun']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['savefig.dpi'] = 110

OUT = os.path.dirname(os.path.abspath(__file__))


# ----------------------------------------------------------------------
# 图 1：涡度方向相干 —— 三种方向场 / 衰减率 / dyadic 层级求和
# ----------------------------------------------------------------------
def fig1():
    fig = plt.figure(figsize=(15.5, 5.4))
    gs = fig.add_gridspec(1, 3, wspace=0.26, left=0.045, right=0.985,
                          top=0.845, bottom=0.10)

    # 第一行左：三种方向场（横排三小块）
    hostA = fig.add_subplot(gs[0, 0])
    hostA.set_axis_off()
    hostA.set_title('A. 涡度方向场 $\\xi=\\omega/|\\omega|$ 的三种局部行为',
                    fontsize=11.5, y=1.06)

    n = 21
    x = np.linspace(-1, 1, n)
    X, Y = np.meshgrid(x, x)
    R = np.hypot(X, Y)
    TH = np.arctan2(Y, X)
    mask = R > 0.075

    # ① Lipschitz：方向基本恒定 + 微小光滑扰动 → 无拓扑缺陷
    a1 = 0.30 * np.sin(2.2 * R) * np.cos(TH)
    # ② bmo_{1/|log r|}：高频振荡，但幅度被 1/|log r| 压平 → 越靠核心越相干
    amp2 = 1.0 / np.maximum(np.abs(np.log(np.maximum(R, 1e-3))), 0.30)
    a2 = 5.2 * amp2 * np.sin(30.0 * R)
    # ③ 拓扑缺陷：径向刺猬场（绕数 +1）
    a3 = TH

    cases = [(a1, '① Lipschitz\n方向基本恒定，无缺陷'),
             (a2, '② bmo$_{1/|\\log r|}$\n振荡，越近核心越压平'),
             (a3, '③ 拓扑缺陷（绕数 +1）\n像包住 $S^2$，抹不平')]
    pos = hostA.get_position()
    for k, (ang, ttl) in enumerate(cases):
        w = pos.width / 3.35
        ax = fig.add_axes([pos.x0 + k * w * 1.10, pos.y0 + 0.02, w,
                           pos.height * 0.94])
        U, V = np.cos(ang), np.sin(ang)
        dev = np.abs(np.angle(np.exp(1j * (ang - a1))))
        ax.quiver(X[mask], Y[mask], U[mask], V[mask], dev[mask],
                  cmap='hot', clim=(0, np.pi / 2),
                  pivot='mid', scale=16, width=0.05)
        if k == 1:
            ax.add_patch(plt.Circle((0, 0), 0.24, fill=False, ec='green',
                                    lw=1.8, ls='--'))
            ax.text(0, -1.22, '绿圈=奇异核心', ha='center', fontsize=7.5,
                    color='green')
        if k == 2:
            ax.add_patch(plt.Circle((0, 0), 0.11, fill=False, ec='b',
                                    lw=1.5, ls=':'))
        ax.set_xlim(-1.05, 1.05); ax.set_ylim(-1.05, 1.05)
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_aspect('equal')
        ax.set_title(ttl, fontsize=8.4, pad=4)

    # 第一行中：衰减速度
    axB = fig.add_subplot(gs[0, 1])
    r = np.logspace(-5, 0, 900)
    axB.semilogx(r, 0 * r + 1, color='#8c8c8c', lw=1.6, ls=':',
                 label='无权重 bmo（常值）')
    axB.semilogx(r, 1 / np.maximum(np.abs(np.log(r)), 1e-9), color='#e07b00',
                 lw=2.4, label='$1/|\\log r|$  ← bmo$_{1/|\\log r|}$')
    axB.semilogx(r, np.sqrt(np.maximum(r, 1e-30)), color='#1f77b4', lw=1.7,
                 label='Hölder $1/2$  ($r^{1/2}$)')
    axB.semilogx(r, np.maximum(r, 1e-30), color='#2ca02c', lw=1.7,
                 label='Lipschitz ($r$)')
    axB.set_xlim(1e-5, 1); axB.set_ylim(0, 1.05)
    axB.invert_xaxis()
    axB.set_xlabel('→ 逼近奇点：半径 $r$ 减小', fontsize=9.5)
    axB.set_ylabel('方向场的平均振荡', fontsize=9.5)
    axB.set_title('B. 方向摆动随尺度的衰减', fontsize=11.5)
    axB.grid(alpha=0.30, ls='--')
    axB.legend(fontsize=8, loc='upper left', framealpha=0.92)

    # 第一行右：dyadic 层级求和
    axC = fig.add_subplot(gs[0, 2])
    N = np.arange(1, 61)
    axC.plot(N, np.cumsum(2.0 ** (-N * 0.5)), color='#2ca02c', lw=1.8,
             label='Lipschitz：迅速收敛')
    axC.plot(N, np.cumsum(2.0 ** (-N * 0.25)), color='#1f77b4', lw=1.8,
             label='Hölder $1/2$：仍收敛')
    axC.plot(N, np.cumsum(1.0 / N), color='#e07b00', lw=2.6,
             label='$\\Sigma\\,1/N$：对数发散（慢）')
    axC.plot(N, N.astype(float), color='#8c8c8c', lw=1.6, ls=':',
             label='无权重 bmo：线性发散')
    axC.set_xlabel('dyadic 层级 $N$（每层尺度减半）', fontsize=9.5)
    axC.set_ylabel('累计方向摆动', fontsize=9.5)
    axC.set_title('C. 核 $\\sim|x-y|^{-3}$ 的 dyadic 累计', fontsize=11.5)
    axC.set_ylim(0, 9)
    axC.grid(alpha=0.30, ls='--')
    axC.legend(fontsize=8, loc='upper left', framealpha=0.92)

    note = ('注：bmo$_{1/|\\log r|}$ 光靠径向积分仍对数发散，其闭合靠 dyadic 层级求和 + '
            '调和测度最大值原理（Bradshaw–Grujić）。橙色曲线离收敛只差一层窗户纸 —— '
            '捅破它需要额外结构，不是把估计做细就能拿到。')
    fig.text(0.5, 0.012, note, ha='center', fontsize=9, color='#444')

    fig.suptitle('线索一：涡度方向相干性「耗尽」奇异性'
                 '（Constantin–Fefferman 1993 → bmo$_{1/|\\log r|}$）',
                 fontsize=13, y=0.965)
    fig.savefig(os.path.join(OUT,
                '01_涡度方向相干_三种方向场_衰减率_dyadic求和.png'),
                bbox_inches='tight')
    plt.close(fig)


# ----------------------------------------------------------------------
# 图 2：三维涡几何 —— 直管 / 弯管 / 反平行细丝 + 压力 Hessian 块结构
# ----------------------------------------------------------------------
def _tube(ax, x0=0.0, y0=0.0, radius=0.42, color='#1f77b4', z0=0.0, z1=6.0,
          bend=0.0, twist=3.0, nz=140, nth=26, alpha=0.30):
    z = np.linspace(z0, z1, nz)
    th = np.linspace(0, 2 * np.pi, nth)
    Z, THM = np.meshgrid(z, th)
    cx = x0 + bend * (Z ** 2) / 40.0
    cy = y0 + 0 * Z
    X = cx + radius * np.cos(THM)
    Y = cy + radius * np.sin(THM)
    ax.plot_surface(X, Y, Z, color=color, alpha=alpha, linewidth=0,
                    antialiased=True, shade=True)
    t = np.linspace(0, 1, 600)
    zz = z0 + (z1 - z0) * t
    cxx = x0 + bend * (zz ** 2) / 40.0
    ph = twist * t * 2 * np.pi
    for off in (0, np.pi):
        ax.plot(cxx + radius * np.cos(ph + off),
                y0 + radius * np.sin(ph + off), zz, color=color, lw=1.9)


def fig2():
    fig = plt.figure(figsize=(15, 8.2))
    labels = ['① 直涡管（$z$-平移对称）\n$Q\\equiv 0$：转不动',
              '② 弯管 + 截面扭转\n$Q$ 可非零：转得动',
              '③ 反平行细丝对（不共面）\n$Q$ 可非零：真三维']

    for k in range(3):
        ax = fig.add_subplot(2, 3, k + 1, projection='3d')
        if k == 0:
            _tube(ax, 0, 0, 0.42, '#1f77b4', bend=0.0, twist=3.0)
        elif k == 1:
            _tube(ax, -0.35, 0, 0.40, '#e07b00', bend=1.2, twist=3.0)
        else:
            # 两条反平行细丝：沿 z 走，x 方向错开，y 方向反向扰动
            _tube(ax, -0.62, 0, 0.26, '#8e44ad', bend=0.0, twist=4.0)
            _tube(ax, +0.62, 0, 0.26, '#c0392b', bend=0.0, twist=-4.0)
            # 中部靠拢（红虚线）表示互相诱导应变
            ax.plot([-0.62, 0.62], [0, 0], [3.0, 3.0], color='#c0392b',
                    ls='--', lw=1.6)
            ax.text(0, 0, 3.45, '互相诱导应变', ha='center', fontsize=8,
                    color='#c0392b')

        ax.set_title(labels[k], fontsize=9.6, pad=6)
        ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([])
        ax.set_box_aspect((1, 1, 2.15))
        ax.view_init(elev=17, azim=-62)

        if k != 2:
            O = np.array([0.0, 0.0, 3.0])
            for v, c, nm in [(np.array([1.0, 0, 0]), '#1f77b4', '$e_1$'),
                             (np.array([0, 1.0, 0]), '#2ca02c', '$e_2$'),
                             (np.array([0, 0, 1.2]), '#666666', '$z$')]:
                ax.quiver(*O, *v, color=c, arrow_length_ratio=0.26, lw=1.7)
                ax.text(*(O + v * 1.20), nm, fontsize=9, color=c)
        if k == 0:
            ax.text2D(0.58, 0.24, '× 转不动（虚弧）', transform=ax.transAxes,
                      color='#8c8c8c', fontsize=10.5)
        elif k == 1:
            ax.text2D(0.56, 0.24, '→ 转得动（橙实弧）', transform=ax.transAxes,
                      color='#e07b00', fontsize=10.5)

    mats = [
        (np.array([[1.00, 0.30, 0.00], [0.30, 1.00, 0.00], [0.00, 0.00, 1.00]]),
         '直管：块对角（轴向孤立）'),
        (np.array([[1.00, 0.30, 0.25], [0.30, 1.00, 0.20], [0.25, 0.20, 1.00]]),
         '弯管：全耦合'),
        (np.array([[1.00, 0.35, 0.30], [0.35, 1.00, 0.28], [0.30, 0.28, 1.00]]),
         '细丝对：全耦合'),
    ]
    for k, (M, ttl) in enumerate(mats):
        ax = fig.add_subplot(2, 3, k + 4)
        ax.imshow(M, cmap='RdBu_r', vmin=-1, vmax=1)
        ax.set_xticks(range(3)); ax.set_yticks(range(3))
        ax.set_xticklabels(['$e_1$', '$e_2$', '$z$'], fontsize=10)
        ax.set_yticklabels(['$e_1$', '$e_2$', '$z$'], fontsize=10)
        ax.set_title(ttl, fontsize=10, pad=7)
        for i in range(3):
            for j in range(3):
                v = M[i, j]
                if k == 0 and (i == 2 or j == 2) and i != j:
                    ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1,
                                               fill=False, ec='#555',
                                               ls='--', lw=1.5))
                    ax.text(j, i, '0', ha='center', va='center', fontsize=10,
                            color='#555')
                else:
                    ax.text(j, i, f'{v:.2f}', ha='center', va='center',
                            fontsize=8.6, color='#111')

    fig.suptitle('线索二/三：真三维涡几何 —— 对称性把压力 Hessian 阉割成块对角，'
                 '而「耗尽」恰恰需要跨块的那一刀（$Q=e_2\\cdot H_{tf}\\cdot e_1$）',
                 fontsize=12.5, y=0.972)
    fig.text(0.5, 0.012,
             '注：矩阵数值为示意，只表达「哪一格为 0 / 不为 0」的拓扑事实，非任何流场的真实计算。'
             '$H_{rz}\\neq0$ 只是打开可能性；$Q$ 的符号（耗尽 vs 增强）仍是无解的核心问题。',
             ha='center', fontsize=8.8, color='#444')
    fig.subplots_adjust(top=0.885, bottom=0.075, hspace=0.34, wspace=0.20)
    fig.savefig(os.path.join(OUT,
                '02_三维涡几何_直管_弯管_反平行细丝_H矩阵块结构.png'),
                bbox_inches='tight')
    plt.close(fig)


# ----------------------------------------------------------------------
# 图 3：拓扑冒泡（HMHF 型）四联图
# ----------------------------------------------------------------------
def fig3():
    fig = plt.figure(figsize=(12.2, 9.6))
    gs = fig.add_gridspec(2, 2, hspace=0.40, wspace=0.26,
                          left=0.075, right=0.975, top=0.885, bottom=0.085)

    # ① 拓扑从哪来：S² 上的像
    ax = fig.add_subplot(gs[0, 0], projection='3d')
    th = np.linspace(0, np.pi, 300); ph = np.linspace(0, 2 * np.pi, 400)
    THm, PHm = np.meshgrid(th, ph)
    ax.plot_surface(np.sin(THm) * np.cos(PHm), np.sin(THm) * np.sin(PHm),
                    np.cos(THm), color='#dfe9f5', alpha=0.30, linewidth=0)
    rng = np.random.default_rng(7)
    pts = rng.normal([0, 0, 1], 0.22, size=(300, 3))
    pts /= np.linalg.norm(pts, axis=1, keepdims=True)
    ax.scatter(*pts.T, s=10, c='#1f77b4', alpha=0.85,
               label='平滑场：像收敛到一点')
    q = rng.normal(size=(900, 3))
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    ax.scatter(*q.T, s=4, c='#c0392b', alpha=0.28,
               label='泡：像包住整个 $S^2$（荷=1）')
    ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([])
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=16, azim=30)
    ax.set_title('① 拓扑从哪来：$\\xi$ 是映到 $S^2$ 的映照',
                 fontsize=11.5, pad=2)
    ax.legend(fontsize=8.2, loc='lower left', framealpha=0.92)

    # ② 分水岭在斜率 -1
    ax = fig.add_subplot(gs[0, 1])
    r = np.logspace(-3, 0.3, 500)
    for a, c, ls in [(0.5, '#2ca02c', '-'), (1.0, '#c0392b', '-'),
                     (1.5, '#1f77b4', '--')]:
        ax.loglog(r, r ** a, color=c, lw=2.3, ls=ls, label=f'$a={a}$')
    ax.axvline(0.12, color='#8c8c8c', ls=':', lw=1.5)
    ax.text(0.016, 2.2, '泡内部：\n梯度饱和', fontsize=8.6, color='#555')
    ax.set_xlabel('离泡心距离', fontsize=10)
    ax.set_ylabel('方向场梯度 $|\\nabla\\xi|$ 的尾巴', fontsize=10)
    ax.set_title('② 分水岭在斜率 $a=1$（尾巴 $\\sim r^{a}$）', fontsize=11.5)
    ax.grid(alpha=0.30, which='both', ls='--')
    ax.legend(fontsize=9)

    # ③ 每层新增摆动
    ax = fig.add_subplot(gs[1, 0])
    N = np.arange(0, 12)
    for a, c, ls in [(0.5, '#2ca02c', '-'), (1.0, '#c0392b', '-'),
                     (1.5, '#1f77b4', '--')]:
        ax.semilogy(N, 2.0 ** (N * (a - 1.0)), 'o-', color=c, lw=2.1,
                    ls=ls, ms=4.5, label=f'$a={a}$')
    ax.axhline(1.0, color='#c0392b', lw=1.0, ls=':')
    ax.set_xlabel('dyadic 层级 $N$（距离每减半）', fontsize=10)
    ax.set_ylabel('该层新增方向摆动\n$2^{N(a-1)}$', fontsize=10)
    ax.set_title('③ 核心：$a=1$ 时摆动恒为 1 —— 焊死在边界', fontsize=11.5)
    ax.grid(alpha=0.30, which='both', ls='--')
    ax.legend(fontsize=9)

    # ④ 有限时间发生
    ax = fig.add_subplot(gs[1, 1])
    s = np.linspace(0.002, 1.0, 600)
    ax.loglog(s, np.sqrt(s), color='#8e44ad', lw=2.3,
              label='泡尺度 $\\lambda(t)\\sim\\sqrt{t^*-t}$')
    ax.loglog(s, s ** -0.5, color='#c0392b', lw=2.3,
              label='梯度峰值 $\\sim(t^*-t)^{-1/2}$')
    ax.invert_xaxis()
    ax.set_xlabel('→ 逼近奇点：剩余时间 $t^*-t$', fontsize=10)
    ax.set_ylabel('尺度 / 梯度峰值', fontsize=10)
    ax.set_title('④ 它是有限时间发生的', fontsize=11.5)
    ax.grid(alpha=0.30, which='both', ls='--')
    ax.legend(fontsize=9)

    fig.suptitle('线索四：拓扑冒泡 —— 几何耗尽路线内嵌的几何奇点机制（HMHF 型）',
                 fontsize=13, y=0.965)
    fig.text(0.5, 0.014,
             '边界提醒：纯 HMHF 的有限时间 bubbling 是已证事实；但涡度方向场还额外带流体输运、'
             '交叉扩散与切向应变，它是否真会冒泡，目前是结构类比与推断，不是定理。',
             ha='center', fontsize=8.9, color='#444')
    fig.savefig(os.path.join(OUT, '03_拓扑冒泡_HMHF_四联图.png'),
                bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    fig1(); fig2(); fig3()
    for f in sorted(os.listdir(OUT)):
        if f.lower().endswith('.png'):
            print('OK', f, os.path.getsize(os.path.join(OUT, f)) // 1024, 'KB')
