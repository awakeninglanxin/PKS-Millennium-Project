# -*- coding: utf-8 -*-
"""
34 蛋形曲线（Eilinie / egg curve）判别式复现
================================================
来源：老师 2026-11-14 截图。截图里是一页德文教材 + 3DXM 的 User Cartesian 曲线面板。
本脚本只做一件事：把那张图上被输入框截断的参数式**验证**出来，并给出解析判据。

数学（推导见 AAA_蛋形曲线算法_学习笔记.md §2）
------------------------------------------------
教材定义（逐字）：
    α  = arctan((z2 - z1)/(y2 - y1)) = k = tan(α)
    z0 = (z1*y2 + z2*y1)/(y2 + y1)
    y_i = 1/z_i 代入  ⇒  z0 = (z1^2 + z2^2)/(z1 + z2) ≡ b

3DXM 里手输的参数式（x(t) 完整可见）：
    x(t) = 2*sin(t) / ( b + sqrt(b^2 - 4*k*cos(t)) ) * ( 1 - sin(c*pi*t)/(2*c*pi) )
    y(t) = ...（右端被面板截断，本脚本用与 x 同构的 rho*cos(t) 代替）
    z(t) = 0

令 r = (b + sqrt(b^2 - 4k cos t))/2，rho = 1/r，则
    r^2 - b r + k cos t = 0            (★)
    k*rho^2*cos t - b*rho + 1 = 0      (★') 极坐标形式
    x = rho sin t, y = rho cos t

存在性判据：
    Δ(t) = b^2 - 4k cos t，cos t 取遍 [-1,1] ⇒ min Δ = b^2 - 4|k|
    b^2 - 4|k| >= 0  ⇔ 曲线闭合
    b^2 - 4|k| =  0  ⇔ 尖点（两支在该点合并）
    b^2 - 4|k| <  0  ⇔ 断开成两支（"羚羊角"）
    注：k 的**符号**只决定蛋朝上还是朝下，闭合性只看 |k|。

与我们 EGD 页面的关系：κ = 4|k|/b² ∈ [0,1]，κ=1 ⇔ min Δ=0 ⇔ 尖点。
用法：
    python 34_蛋形曲线_判别式复现.py
输出：
    AAA_蛋形曲线_复现_判别式与断开.png
    AAA_蛋形曲线_复现_波纹sin与三角.png
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# 1. 曲线本体
# ---------------------------------------------------------------------------
def egg_rho(b, k, t):
    """rho(t) = 2 / (b + sqrt(b^2 - 4k cos t))；判别式为负处返回 nan（曲线断开）。"""
    d = b * b - 4.0 * k * np.cos(t)
    d = np.where(d < 0.0, np.nan, d)
    return 2.0 / (b + np.sqrt(d))


def egg_xy(b, k, t, ripple=None, c=7):
    """ripple=None | 'sin' | 'tri'；调制只乘在 x 上（与截图一致）。"""
    rho = egg_rho(b, k, t)
    x = rho * np.sin(t)
    y = rho * np.cos(t)
    if ripple == 'sin':
        x = x * (1.0 - np.sin(c * np.pi * t) / (2.0 * c * np.pi))
    elif ripple == 'tri':
        x = x * (1.0 - np.arcsin(np.sin(c * np.pi * t)) / (2.0 * c * np.pi))
    return x, y


def disc(b, k, t):
    """Δ(t) = b^2 - 4k cos t"""
    return b * b - 4.0 * k * np.cos(t)


# ---------------------------------------------------------------------------
# 2. 判据表（打印，供文档引用）
# ---------------------------------------------------------------------------
def report():
    print('%-8s %-10s %-12s %-12s %-9s %s' %
          ('b', 'k', 'min Δ=b^2-4|k|', 'b^2+4k', 'kappa', '形状'))
    cases = [(5 / 3, +2 / 3), (5 / 3, -2 / 3), (5 / 3, -0.79664),
             (1.0, 0.0), (2.0, 1.0), (2.0, 1.05)]
    for b, k in cases:
        dmin = b * b - 4 * abs(k)
        d2 = b * b + 4 * k
        kap = 4 * abs(k) / (b * b)
        if dmin < 0:
            sh = '断开（t≈π 附近无实根）'
        elif abs(dmin) < 1e-12:
            sh = '尖点（kappa=1 极限）'
        elif k > 0:
            sh = '闭合蛋·上圆下收'
        elif k < 0:
            sh = '闭合蛋·上收下圆'
        else:
            sh = '圆'
        print('%-8.4f %-10.5f %-14.6f %-12.6f %-9.4f %s' % (b, k, dmin, d2, kap, sh))

    b, k = 5 / 3, -0.79664
    thr = -(b * b) / (4 * abs(k))          # cos t < thr ⇒ Δ < 0
    if abs(thr) <= 1:
        a = np.degrees(np.arccos(thr))
        print('\nb=%.4f k=%.5f：cos t < %.4f（即 t ∈ (%.1f°, %.1f°)）时 Δ<0 ⇒ 曲线在该段张口'
              % (b, k, thr, a, 360 - a))


# ---------------------------------------------------------------------------
# 3. 出图
# ---------------------------------------------------------------------------
def figA():
    t = np.linspace(0, 2 * np.pi, 6000)
    fig, ax = plt.subplots(2, 2, figsize=(11, 10), dpi=130)
    cases = [(5 / 3, 2 / 3, 'A  rho=2/(b+sqrt(b^2-4k cos t))   b=5/3 k=+2/3'),
             (5 / 3, -2 / 3, 'B  same family              b=5/3 k=-2/3'),
             (5 / 3, -0.79664, 'C  same family            b=5/3 k=-0.79664 (discriminant goes negative)'),
             (1.0, -0.6, 'D  x=a cos t , y=b sin t/(1-k sin t)   a=b=1 k=-0.6')]
    for a_, (b, k, ttl) in zip(ax.flat, cases):
        if ttl.startswith('D'):
            x, y = np.cos(t), np.sin(t) / (1 - k * np.sin(t))
        else:
            x, y = egg_xy(b, k, t)
        a_.plot(x, y, lw=1.6, color='#b03021')
        a_.set_aspect('equal'); a_.grid(alpha=.25)
        a_.set_title(ttl, fontsize=8.5)
        a_.axhline(0, color='#999', lw=.5); a_.axvline(0, color='#999', lw=.5)
    fig.suptitle('reconstruction of the egg-curve family (discriminant test)', fontsize=11)
    fig.tight_layout()
    out = os.path.join(HERE, 'AAA_蛋形曲线_复现_判别式与断开.png')
    fig.savefig(out); plt.close(fig)
    print('saved', out)


def figB():
    b, k, c = 5 / 3, 2 / 3, 7
    t = np.linspace(0, 2, 6000)
    fig, ax = plt.subplots(1, 3, figsize=(15, 5.2), dpi=130)
    for a_, (mode, ttl) in zip(ax, [('none', 'base egg (no ripple)'),
                                    ('sin', 'x * (1 - sin(c*pi*t)/(2c*pi))   c=7'),
                                    ('tri', 'x * (1 - arcsin(sin(c*pi*t))/(2c*pi))')]):
        x, y = egg_xy(b, k, t, ripple=None if mode == 'none' else mode, c=c)
        a_.plot(x, y, lw=1.1, color='#b03021')
        a_.set_aspect('equal'); a_.grid(alpha=.25); a_.set_title(ttl, fontsize=9)
    fig.tight_layout()
    out = os.path.join(HERE, 'AAA_蛋形曲线_复现_波纹sin与三角.png')
    fig.savefig(out); plt.close(fig)
    print('saved', out)


def main():
    report()
    figA()
    figB()


if __name__ == '__main__':
    main()
