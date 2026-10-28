# -*- coding: utf-8 -*-
"""核验 anu3级螺旋*.py 里的 B/N/T 关系。

原式（anu3级螺旋 正确.py:46-76）：
    den = 1 + a(c cos t + b)
    x = k(-m + sin t) sin(d t)/den,  y = k(-m + sin t) cos(d t)/den,  z = -k cos t · c
    T = r'/|r'|          (np.gradient 差分)
    N = r''/|r''|        ← 注意：直接取二阶导方向，**没有投影掉切向分量**
    B = (T × N)/|T × N|
子级（sweep_level1, 第 91-93 行）：
    P_child = P + R1·(cos θ · N + sin θ · B),  θ = twist · t
    ⇒ 缠绕面 = span{N, B}，子级**轴** = 该面的法向 = N × B（而非 T）
"""
import numpy as np

# ---- 原式参数（正确.py 的 __main__）----
K, M, A, B_, C, D = 2401.0, 0.66, 1.0, 1.414, 0.75, 7
R1 = 49.0
N0 = 1680


def curve(t):
    den = 1 + A * (C * np.cos(t) + B_)
    s = -M + np.sin(t)
    return np.stack([K * s * np.sin(D * t) / den,
                     K * s * np.cos(D * t) / den,
                     -K * np.cos(t) * C], 1)


def d1(t, h=1e-6):
    return (curve(t + h) - curve(t - h)) / (2 * h)


def d2(t, h=2e-4):
    return (curve(t + h) - 2 * curve(t) + curve(t - h)) / (h * h)


def unit(v):
    return v / np.linalg.norm(v, axis=1, keepdims=True)


t = np.linspace(-np.pi, np.pi, 200001)[:-1]
P = curve(t)
T_raw = d1(t)
N_raw = d2(t)

T = unit(T_raw)
Ntheirs = unit(N_raw)                                   # 原式：不投影
Nfix = unit(N_raw - np.sum(N_raw * T, 1, keepdims=True) * T)   # 标准主法向
Btheirs = unit(np.cross(T, Ntheirs))
Bfix = np.cross(T, Nfix)

dTN = np.abs(np.sum(T * Ntheirs, 1))

print('=== 1) 原式 N = r\'\'/|r\'\'| 与切线的正交性（200000 点）===')
print('  |T·N|   max=%.6f  mean=%.6f  p95=%.6f' % (dTN.max(), dTN.mean(), np.percentile(dTN, 95)))
print('  ⇒ 等价于法向倾斜 %.3f°（max）/ %.3f°（mean）' %
      (np.degrees(np.arcsin(dTN.max())), np.degrees(np.arcsin(dTN.mean()))))

# 子级缠绕面的真实法向 = N × B
axis = np.cross(Ntheirs, Btheirs)
axis = unit(axis)
dTA = np.abs(np.sum(T * axis, 1))
print('\n=== 2) 子级实际"轴"= N×B 与切线 T 的夹角 ===')
print('  |T·axis| max=%.6f mean=%.6f  ⇒ 最大偏 %.3f°' %
      (dTA.max(), dTA.mean(), np.degrees(np.arccos(min(1, dTA.min()))) if False else
       np.degrees(np.arccos(1 - 0)) if False else np.degrees(np.arccos(np.clip(dTA.min(), -1, 1)))))
print('  理论：N×B = T − (T·N)N  ⇒ |T·axis| = √(1−|T·N|²)，与上面一致：%.6f' %
      np.sqrt(1 - dTN.mean() ** 2))

print('\n=== 3) 修正后（Gram-Schmidt）===')
e1 = np.abs(np.sum(T * Nfix, 1)).max()
e2 = np.abs(np.linalg.norm(Nfix, axis=1) - 1).max()
e3 = np.abs(np.sum(T * Bfix, 1)).max()
e4 = np.abs(np.sum(Nfix * Bfix, 1)).max()
print('  max|T·N|=%.2e  max(|N|−1)=%.2e  max|T·B|=%.2e  max|N·B|=%.2e' % (e1, e2, e3, e4))

# ---- 4) 匝长 / 半径递推 ----
seg = np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1)
L = seg.sum()
print('\n=== 4) 半径递推（子级直径 = 父级匝距）===')
print('  L0 全弧长 %.4f   7 个"瓣"  ⇒ 一瓣长 %.4f' % (L, L / 7))
for turns_name, tn in (('按 7 瓣', 7), ('按 1680 匝', 1680)):
    tl = L / tn
    r1 = tl / 14.0
    print('  以 %s 计：匝距 %.6f → r1 = %.6f（R1/R0 = %.4f）' % (
        turns_name, tl, r1, r1 / K))
print('  纯几何级比 √(1+π²)/7 = %.10f' % (np.sqrt(1 + np.pi ** 2) / 7))
print('  正确.py 用 R1/R0 = %.6f ；螺旋.py 用 1/7 = %.6f' % (49 / 2401, 1 / 7))
