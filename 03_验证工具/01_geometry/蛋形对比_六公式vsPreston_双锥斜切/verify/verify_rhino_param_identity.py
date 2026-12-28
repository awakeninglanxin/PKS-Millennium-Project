# -*- coding: utf-8 -*-
"""verify_rhino_param_identity.py  (2026-12-28)

核对「六公式之 B（Rhino / Schauberger 参数式）」与正视截面实线 A1/A3 是同一条蛋，
并给出双波纹盘实验台 amp(t) 各档在 [0.5π, 8π] 上的起/末幅值。

B 式： x(t) = 2 sin t / ( b + sqrt(b^2 - 4k cos t) )          b = z0, k = tan(alpha)
       y(t) = m*T1(t) + T2(t)  （m 只把 y 作仿射平移/缩放，不改变曲线形状）
       令 z(t) = z_tip - T2(t)，则 x(t) == halfWidth(z(t)) 逐点成立。

输出：每条蛋的最大逐点偏差 max | |x(t)| - halfWidth(z(t)) | 与端值校验。
"""
import math
import numpy as np

PHI = (1 + math.sqrt(5)) / 2


def cut(z0, k):
    """由 b=z0, k=tan(alpha) 解出切平面截线的 z 区间 [zl, zh]（与网页 zRange 同口径）。"""
    al = math.atan(k)
    sa, ca = math.sin(al), math.cos(al)
    A = ca * sa
    B = -ca * z0
    zh = (-B - math.sqrt(B * B - 4 * A)) / (2 * A)      # 小正根
    zl = (-B - math.sqrt(B * B + 4 * A)) / (2 * A)      # 负根
    return zl, zh, sa, ca


def xb(t, b, k):
    return 2 * np.sin(t) / (b + np.sqrt(np.maximum(0.0, b * b - 4 * k * np.cos(t))))


def t2(t, b, k):
    q = math.sqrt(1 + k * k)
    s1 = math.sqrt(max(0.0, b * b - 4 * k))
    s2 = np.sqrt(np.maximum(0.0, b * b - 4 * k * np.cos(t)))
    return (1 / (2 * q)) * (((k * k - 1) / k) * b + ((k * k + 1) / k) * s2) \
           - (b * (k * k - 1) + s1 * (1 + k * k)) / (2 * k * q)


def main():
    t = np.linspace(0, 2 * np.pi, 400001)
    cases = [
        ('黄金极限蛋  b=phi, k=1/phi', PHI, 1 / PHI),
        ('八度蛋      b=5/3, k=2/3  ', 5 / 3, 2 / 3),
        ('近球预设    b=1.14, k=tan14deg', 1.14, math.tan(math.radians(14))),
    ]
    print('%-34s %10s %10s %12s %14s' % ('case', 'zl', 'zh', 'T2(pi)-L', 'max||x|-w(z)||'))
    for name, b, k in cases:
        zl, zh, sa, ca = cut(b, k)
        x = xb(t, b, k)
        T2 = t2(t, b, k)
        z = zh - T2
        w = np.sqrt(np.maximum(0.0, 1 / (b - z * sa) ** 2 - (z * ca) ** 2))
        err = np.abs(np.abs(x) - w).max()
        print('%-34s %10.6f %10.6f %12.3e %14.3e' % (name, zl, zh, abs(T2.max() - (zh - zl)), err))
    print()
    print('x(t) 定义域端点：x(0)=%.3e, x(pi)=%.3e（应为 0：t=0 蛋尖、t=pi 钝端）' % (xb(np.array([0.0]), PHI, 1 / PHI)[0], xb(np.array([np.pi]), PHI, 1 / PHI)[0]))
    print()
    print('amp 各档（黄金蛋，N=5, p=1, s=1，t 从 0.5pi 到 8pi = 3.75 圈）：')
    N, p, s = 5, 1, 1
    lo, hi = 0.5 * math.pi, 8 * math.pi
    lN = math.log(N + 1)

    def amp(fam, tt):
        if fam == 'off': return 1.0
        if fam == 'pow': return 1 / ((1 + tt / (2 * math.pi)) ** p * lN)
        if fam == 'exp': return math.exp(-p * tt / (2 * math.pi)) / lN
        if fam == 'hyp': return lo / tt
        return 1.0

    for fam in ['off', 'pow', 'exp', 'hyp']:
        print('  %-4s amp(t_lo)=%.5f  amp(t_hi)=%.5f  圈尺度比=%.4f' % (fam, amp(fam, lo), amp(fam, hi), amp(fam, hi) / amp(fam, lo)))


if __name__ == '__main__':
    main()
