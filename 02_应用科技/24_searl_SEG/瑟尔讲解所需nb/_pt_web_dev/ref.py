# -*- coding: utf-8 -*-
"""勾股树 —— Python 黄金参考实现（逐字复刻 .nb 的 PythagorasTree + Manipulate）

原版 nb：勾股树.nb
  PythagorasTree[p1_, bend_:12] := Module[{...}]
  Manipulate[Graphics[{With[{pt = PythagorasTree[m, n]},
      MapIndexed[{EdgeForm[{Thickness[.005], ColorData["Rainbow"][1 - First@#2/Length[pt]]}],
                  Opacity[.7], ColorData["Rainbow"][First@#2/Length[pt]], #} &, pt]]},
    ImageSize -> {400, 400}, Background -> Append[ColorData["Rainbow"][0.5], .3]],
   {{m, 3, "steps"}, 1, 4, 1, Appearance -> "Labeled"}, {{n, 5.35, "bend"}, 2, 10},
   SaveDefinitions -> True]

说明：每个多边形是 7 个顶点（首尾重合）的自交折线 —— 它实际是「两个子方块」的
并集边界（两方块只在公共角点 C 处相碰，C 落在 P3→P4 与 P6→P1 两段上）。
按非零环绕规则填充即得并集，描边恰好也只走真实的方边。

关于配色：Mathematica 的 ColorData["Rainbow"] **内置在内核里**，本机只装了免费的
Wolfram Player（其内核不对外求值），系统文件里也找不到彩虹渐变的 RGB 数据
（已翻遍 ColorData.mx / Kernel/SystemResources，只有名字表与 X11 色表）。
因此网页用一组控制点拟合出「Mathematica 风格彩虹」，走向一致、逐位不同，
并在页面上同时提供 18 种 colormap 可选（默认仍是这个 rainbow）。
"""
import math

# ---------------------------------------------------------------- 几何
def pythagoras_tree(p1, bend=12.0, eps=0.005, guard=4000000):
    """逐字复刻。返回折线列表，每条 7 个顶点（首尾相同）。"""
    p = 2 ** p1
    xx = 0.0
    yy = 0.0
    scale = -1.0
    f = math.pi / bend

    cc = math.cos(f)
    ss = math.sin(f)
    a1 = -cc * ss
    a2 = cc * cc
    b1 = a1 + a2
    b2 = -a1 + a2
    c1 = b2
    c2 = 1.0 - b1
    d1 = 1.0 - a1
    d2 = 1.0 - a2

    x1 = 0.0
    y1 = 0.0
    u1 = 1.0
    v1 = 0.0
    q = 0
    j = 1

    x2, y2, u2, v2 = {}, {}, {}, {}
    s = {0: 1}

    tree = [[(xx, yy), (xx + scale, yy), (xx + scale, yy + scale),
             (xx, yy + scale), (xx, yy)]]

    done = False
    it = 0
    while not done:
        it += 1
        if it > guard:
            raise RuntimeError('PythagorasTree 未收敛（guard 触发）')

        m = q + j
        x = u1 - x1
        y = v1 - y1
        xa = x1 + a1 * x - a2 * y
        ya = y1 + a2 * x + a1 * y
        xb = x1 + b1 * x - b2 * y
        yb = y1 + b2 * x + b1 * y
        x2[m] = x1 + c1 * x - c2 * y
        y2[m] = y1 + c2 * x + c1 * y
        u2[m] = x1 + d1 * x - d2 * y
        v2[m] = y1 + d2 * x + d1 * y
        sxy = x * x + y * y
        s[m] = 1

        tree.append([
            (xx + scale * x1, yy - scale * y1),
            (xx + scale * xa, yy - scale * ya),
            (xx + scale * xb, yy - scale * yb),
            (xx + scale * u1, yy - scale * v1),
            (xx + scale * u2[m], yy - scale * v2[m]),
            (xx + scale * x2[m], yy - scale * y2[m]),
            (xx + scale * x1, yy - scale * y1),
        ])

        x1, y1, u1, v1 = xa, ya, xb, yb

        if m == p or sxy < eps:
            k = 1
            while s.get(m - k, 0) == 0:
                k += 1
            if m == k:
                done = True
            else:
                q = m - k
                x1, y1, u1, v1 = x2[q], y2[q], u2[q], v2[q]
                s[q] -= 1
                j = 0
        j += 1

    return tree


def bbox(tree):
    xs = [pt[0] for poly in tree for pt in poly]
    ys = [pt[1] for poly in tree for pt in poly]
    return (min(xs), max(xs), min(ys), max(ys))


# ------------------------------------------------- Mathematica 风格彩虹
# 控制点（t: 0→1）。见文件头说明：这是拟合，不是官方逐位数据。
RAINBOW_STOPS = [
    (0.00, (0.471, 0.000, 0.522)),
    (0.08, (0.278, 0.086, 0.816)),
    (0.17, (0.043, 0.259, 0.976)),
    (0.25, (0.000, 0.510, 0.918)),
    (0.33, (0.000, 0.714, 0.784)),
    (0.42, (0.000, 0.851, 0.573)),
    (0.50, (0.137, 0.918, 0.310)),
    (0.58, (0.478, 0.878, 0.055)),
    (0.67, (0.788, 0.741, 0.000)),
    (0.75, (0.976, 0.541, 0.000)),
    (0.83, (1.000, 0.302, 0.000)),
    (0.92, (0.914, 0.078, 0.000)),
    (1.00, (0.706, 0.016, 0.149)),
]


def rainbow(t):
    """拟合彩虹，返回 (r,g,b) 0~255"""
    if t < 0:
        t = 0.0
    if t > 1:
        t = 1.0
    for i in range(1, len(RAINBOW_STOPS)):
        a, ca = RAINBOW_STOPS[i - 1]
        b, cb = RAINBOW_STOPS[i]
        if t <= b:
            k = 0.0 if b == a else (t - a) / (b - a)
            return tuple(round((ca[j] + (cb[j] - ca[j]) * k) * 255) for j in range(3))
    return tuple(round(v * 255) for v in RAINBOW_STOPS[-1][1])
