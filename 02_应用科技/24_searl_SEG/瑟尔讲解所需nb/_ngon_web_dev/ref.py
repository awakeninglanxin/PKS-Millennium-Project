# -*- coding: utf-8 -*-
"""（超美）多边形可变反射迭代图形 IterativelyReflectedNGons — Python 黄金参考

逐字复刻 nb 的四段定义：

  reflectLine[Line[l_], Line[{p1_, p2_}]] := Block[
      {dir = #/Norm[#]&[p2 - p1], nor},
      nor = Reverse[dir] {-1, 1};
      Line[Map[(p1 + (# - p1) - 2 (# - p1).nor nor) &, l]]];

  initialSquenchednGon[n_, α_] :=
      Line[Table[If[EvenQ[k], 1, α] {Cos[k Pi/n], Sin[k Pi/n]}, {k, 0, 2 n}]] // N;

  reflectAll[Line[l_]] := reflectLine[Line[l], Line[#]] & /@ Partition[l, 2, 1];

  iteratedReflectedGraphics[o_, n_, α_, pl_] := Module[{aux, prs},
      aux = Reverse@MapIndexed[{Hue[0.8 (#2[[1]] - 1)/Max[o, 1]],
                                ControlActive[Opacity[1], Opacity[.5]],
                                Thickness[(o + 2 - #2[[1]]) 0.005], #1} &,
              NestList[Flatten[reflectAll /@ #] &, {initialSquenchednGon[n, α]}, o]] /. Line -> pl;
      prs = Max[Abs[#]]& /@ Transpose[Level[Cases[aux, _pl, Infinity], {-2}]];
      Graphics[aux, ImageSize -> {500, 400},
               PlotRange -> {prs[[1]] {-1, 1}, prs[[2]] {-1, 1}},
               ImagePadding -> {{20, 20}, {20, 20}}]];
"""
import math


# ---------------------------------------------------------------- 1. 初始「压扁 n 边形」
def initial_squenched_ngon(n, alpha):
    """Table[If[EvenQ[k], 1, α] {Cos[k Pi/n], Sin[k Pi/n]}, {k, 0, 2n}]

    共 2n+1 个点（首末尾重合，天然闭合）：
      偶数 k → 半径 1（外圈）   奇数 k → 半径 α（内圈）
      α = 1   ⇒ 正 2n 边形
      |α| < 1 ⇒ 内凹星形（锯齿）
      α < 0   ⇒ 内外反相（相位翻转的半圈）
    """
    pts = []
    for k in range(2 * n + 1):
        r = 1.0 if (k % 2 == 0) else float(alpha)
        th = k * math.pi / n
        pts.append((r * math.cos(th), r * math.sin(th)))
    return pts


# ---------------------------------------------------------------- 2. 关于一条直线做镜像
def reflect_line(pts, p1, p2):
    """reflectLine[Line[l], Line[{p1, p2}]]

    dir = Normalize[p2 - p1]
    nor = Reverse[dir] {-1, 1}          ← 把 dir 逆时针转 90°，得到单位法向
    p'  = p1 + (p - p1) - 2 ((p - p1).nor) nor      ← 标准镜面反射（镜面过 p1）
    """
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(dx, dy)
    if L == 0:
        return list(pts)
    dx, dy = dx / L, dy / L
    nx, ny = -dy, dx                     # Reverse[{dx,dy}]*{-1,1}
    x1, y1 = p1
    out = []
    for (x, y) in pts:
        vx, vy = x - x1, y - y1
        d = vx * nx + vy * ny            # (p-p1).nor
        out.append((x1 + vx - 2.0 * d * nx,
                    y1 + vy - 2.0 * d * ny))
    return out


# ---------------------------------------------------------------- 3. 对每条边当镜子反射一次
def reflect_all(pts):
    """reflectAll[Line[l]] := reflectLine[Line[l], Line[#]] & /@ Partition[l, 2, 1]

    Partition[l, 2, 1] = 所有「相邻两点」构成的镜面 ⇒ 得到 2n 条新折线（l 有 2n+1 点）
    """
    return [reflect_line(pts, pts[i], pts[i + 1]) for i in range(len(pts) - 1)]


# ---------------------------------------------------------------- 4. 逐代迭代
def generations(o, n, alpha):
    """NestList[Flatten[reflectAll /@ #] &, {初始}, o]

    第 g 代有 (2n)^g 条折线；全长 = 1 + 2n + (2n)^2 + ... + (2n)^o
    """
    gens = [[initial_squenched_ngon(n, alpha)]]
    for _ in range(o):
        nxt = []
        for L in gens[-1]:
            nxt.extend(reflect_all(L))
        gens.append(nxt)
    return gens


# ---------------------------------------------------------------- 5. 样式（Hue / Thickness）
def hue_rgb(h):
    """Mathematica Hue[h]（等价 Hue[h,1,1]）→ (r,g,b)"""
    h = h % 1.0
    x = h * 6.0
    i = int(math.floor(x)) % 6
    f = x - math.floor(x)
    return [(1.0, f, 0.0),
            (1.0 - f, 1.0, 0.0),
            (0.0, 1.0, f),
            (0.0, 1.0 - f, 1.0),
            (f, 0.0, 1.0),
            (1.0, 0.0, 1.0 - f)][i]


def styles(o):
    """MapIndexed 给的 k = 1..o+1；Reverse 后是「后画的后代 → 先画的祖先」顺序

    Hue[0.8 (k-1)/Max[o,1]]          —— k 小（祖先）→ 红，k 大（后代）→ 品红
    Thickness[(o+2-k) 0.005]         —— k 小（祖先）→ 粗，k 大（后代）→ 细
    """
    m = max(o, 1)
    return [{'k': k,
             'hue': 0.8 * (k - 1) / m,
             'rgb': hue_rgb(0.8 * (k - 1) / m),
             'thickness': (o + 2 - k) * 0.005}
            for k in range(1, o + 2)]


# ---------------------------------------------------------------- 6. PlotRange
def plot_range(gens):
    """prs = Max[Abs[#]]& /@ Transpose[Level[Cases[aux,_pl,∞],{-2}]]

    即：所有点的 x 绝对最大值、y 绝对最大值（**分轴独立**）
    ⇒ PlotRange -> {{-mx,mx},{-my,my}}
    """
    mx = 0.0
    my = 0.0
    for g in gens:
        for L in g:
            for (x, y) in L:
                if abs(x) > mx: mx = abs(x)
                if abs(y) > my: my = abs(y)
    return mx, my


# ---------------------------------------------------------------- 7. 等距变换（矩阵法，用于快查/对拍）
def edge_transforms(n, alpha):
    """把「关于第 j 条边的反射」写成仿射变换 (A|b)：x -> A x + b

    A = I - 2 n nᵀ（2×2，对称正交，det = -1），b = 2 (p1·n) n
    即 reflect_line 的仿射形式。
    """
    P = initial_squenched_ngon(n, alpha)
    Ts = []
    for j in range(len(P) - 1):
        (x1, y1), (x2, y2) = P[j], P[j + 1]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        dx, dy = dx / L, dy / L
        nx, ny = -dy, dx
        d = x1 * nx + y1 * ny               # p1 · n
        a11 = 1 - 2 * nx * nx
        a12 = -2 * nx * ny
        a21 = -2 * ny * nx
        a22 = 1 - 2 * ny * ny
        Ts.append((a11, a12, a21, a22, 2 * d * nx, 2 * d * ny))
    return Ts


def apply_T(T, p):
    a11, a12, a21, a22, b1, b2 = T
    x, y = p
    return (a11 * x + a12 * y + b1, a21 * x + a22 * y + b2)


def compose(T1, T2):
    """T1 ∘ T2 （先 T2 后 T1）"""
    a11, a12, a21, a22, b1, b2 = T1
    c11, c12, c21, c22, d1, d2 = T2
    return (a11 * c11 + a12 * c21,
            a11 * c12 + a12 * c22,
            a21 * c11 + a22 * c21,
            a21 * c12 + a22 * c22,
            a11 * d1 + a12 * d2 + b1,
            a21 * d1 + a22 * d2 + b2)


def generations_fast(o, n, alpha):
    """矩阵版：第 g 代第 (i1..ig) 条线 = R_{i1} · R_{i2} · ... · R_{ig} 作用于初始多边形

    推导（第 2 代为例）：
      L = R_i(P)，它的第 j 条边被 R_i 搬到轴 A = R_i(边 j) 上；
      关于轴 A 的反射 = R_i ∘ R_j ∘ R_i⁻¹（共轭）；
      作用在 L 上：(R_i R_j R_i⁻¹) R_i (P) = R_i R_j (P)
      ⇒ T_(i,j) = R_i · R_j          ← 是**右乘**新边，不是左乘！
    递推：T^(g) = T^(g-1) · R_j。
    与逐点反射**严格等价**（见 ref_test.py 的对拍，逐点最大偏差 < 1e-12），
    但复杂度从「每条线 × 每点 × 逐次反射」降到「每条线 × 一次 3×3 仿射乘」。
    """
    P = initial_squenched_ngon(n, alpha)
    Rs = edge_transforms(n, alpha)
    gens_T = [[(1.0, 0.0, 0.0, 1.0, 0.0, 0.0)]]        # 第 0 代：恒等
    for _ in range(o):
        cur = []
        for T in gens_T[-1]:
            for R in Rs:
                cur.append(compose(T, R))               # ← 右乘（原先误写成 compose(R, T)）
        gens_T.append(cur)
    out = []
    for g in gens_T:
        out.append([[apply_T(T, p) for p in P] for T in g])
    return out


# ---------------------------------------------------------------- 自检
if __name__ == '__main__':
    import sys
    n, a, o = 5, 1.385, 2
    g = generations(o, n, a)
    print('代数分布 :', [len(x) for x in g], ' 合计', sum(len(x) for x in g))
    mx, my = plot_range(g)
    print('PlotRange : x ±%.6f  y ±%.6f' % (mx, my))
    print('样式     :')
    for s in styles(o):
        print('   k=%d  Hue=%.4f  rgb=(%.4f,%.4f,%.4f)  线宽=%.4f'
              % (s['k'], s['hue'], s['rgb'][0], s['rgb'][1], s['rgb'][2], s['thickness']))
    print('初始 %d 点，前 4 点 :' % len(g[0][0]))
    for p in g[0][0][:4]:
        print('   (%.6f, %.6f)' % p)
    sys.stdout.flush()
