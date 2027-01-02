# -*- coding: utf-8 -*-
"""Python 黄金基准：2D凹凸表面环绕以太梯度线CosineOffsetCurves-author.nb

nb 逐字规范（Module[{pp=200,pp1=160,L=3Pi,α=6}]）：
  cos[x,{a,b}]   = a·Cos[x]/Sqrt[Cos[x]^2]·Sqrt[Cos[x]^2]^b
                 = a·cos(x)·|cos(x)|^(b-1)                    （轮廓线，黑）
  f'(x)          = -a·b·sin(x)·|cos(x)|^(b-1)
                 = -a·b·sin(x)·(Cos[x]^2)^((b-1)/2)           （闭式，数值差分验证 1e-10）
  cosDir[x,{a,b}]= {a·b·(Cos[x]^2)^((b-1)/2)·Sin[x], 1} / Sqrt[1+a²b²(Cos[x]^2)^(b-1)Sin[x]²]
                 = (-f', 1)/Sqrt[1+f'^2]                      （左单位法向，第二分量恒正）
  ε  = 1/3.·2L/pp1 = 2L/480 = π/80
  dx = ControlActive[4(2L+2ε)/pp1, (2L+2ε)/pp1]                （粗 41 点 / 细 161 点）
  points = {x, cos[x,{a,b}]} 网格；dirs = cosDir 归一化（本就单位，#/Norm[#] 保险）
  curve   = Plot[cos, {x,-L,L}, Black, Thickness[0.01], MaxRecursion->0]   （均匀 51 点）
  红线族  = Line /@ Transpose[{points+15dirs, points-15dirs}]  （161 条长法向线，长 30）
  青线族  = Table[{RGBColor[.1,.4,.4x], Line[points-αx·dirs], Line[points+αx·dirs]}, {x,0,1,1/24}]
            （25 层 offset 曲线，颜色 (0.1,0.4,0)→(0.1,0.4,0.4)）
  PlotRange {{-L,L},{-5,5}}，PlotRangeClipping->True，ImageSize {450,300}
  Manipulate：a∈[-2,2] 默认 1（amplitude of the function）；b∈[-2,2] 默认 1（exponent of the function）
"""
import math

TAU = 2.0 * math.pi

L = 3.0 * math.pi                # 9.42477796076938
PP = 200
PP1 = 160
ALPHA = 6.0
RED_HALF = 15.0
N_LAYERS = 25                    # {x,0,1,1/24} → 25 层
EPS = (1.0 / 3.0) * 2.0 * L / PP1     # π/80 = 0.0392699081698724
DX_FINE = (2.0 * L + 2.0 * EPS) / PP1  # 241π/6400 = 0.118300…
NPTS_FINE = PP1 + 1              # 161
DX_COARSE = 4.0 * (2.0 * L + 2.0 * EPS) / PP1
NPTS_COARSE = PP1 // 4 + 1       # 41
PLOT_Y = (-5.0, 5.0)
IMG_W, IMG_H = 450.0, 300.0
BLACK_TH = 0.01                  # Thickness 相对图像宽 → 4.5px @450
THIN_TH = 0.001                  # → 0.45px @450
PLOT_PTS = 51                    # Plot 默认 PlotPoints->50 + MaxRecursion->0


def cosf(x, a, b):
    """nb 的 cos[x,{a,b}]：底 |cos x| 恒正（不精确命中 0），任意实 b 无复数。"""
    return a * math.cos(x) * abs(math.cos(x)) ** (b - 1.0)


def fp(x, a, b):
    """f'(x) = -a·b·sin(x)·(cos²x)^((b-1)/2)"""
    return -a * b * math.sin(x) * (math.cos(x) ** 2.0) ** ((b - 1.0) / 2.0)


def cos_dir(x, a, b):
    """nb 的 cosDir = (-f', 1)/Sqrt[1+f'^2]（左单位法向）。返回 (nx, ny)。"""
    t = a * b * (math.cos(x) ** 2.0) ** ((b - 1.0) / 2.0) * math.sin(x)   # = -f'
    n = math.sqrt(1.0 + t * t)
    return (t / n, 1.0 / n)


def grid_x(npts, dx):
    """Table 网格：x = -L-ε + i·dx，i = 0..npts-1（细 161 / 粗 41）。"""
    return [-L - EPS + i * dx for i in range(npts)]


def curve_pts(a, b):
    """Plot 语义：均匀 51 点，x ∈ [-L, L]。"""
    xs = [-L + i * (2.0 * L) / (PLOT_PTS - 1) for i in range(PLOT_PTS)]
    return [(x, cosf(x, a, b)) for x in xs]


def layer_color(k, n_layers=N_LAYERS):
    """RGBColor[.1,.4,.4x]，x = k/(n_layers-1)（步长 1/24 ⇔ 25 层）。"""
    xk = k / (n_layers - 1.0)
    return (0.1, 0.4, 0.4 * xk)


def offset_family(a, b, npts=NPTS_FINE, dx=DX_FINE):
    """返回 (points, dirs, red_lines, layers)。
    red_lines: 每采样点一条 [P+15d, P-15d]；
    layers: k=0..24 两条折线 points∓α·xk·dirs（Layer 0 两条重合于 points）。"""
    xs = grid_x(npts, dx)
    pts = [(x, cosf(x, a, b)) for x in xs]
    dirs = []
    for x in xs:
        nx, ny = cos_dir(x, a, b)
        m = math.hypot(nx, ny)
        dirs.append((nx / m, ny / m))
    red = [((pts[i][0] + RED_HALF * dirs[i][0], pts[i][1] + RED_HALF * dirs[i][1]),
            (pts[i][0] - RED_HALF * dirs[i][0], pts[i][1] - RED_HALF * dirs[i][1]))
           for i in range(len(pts))]
    layers = []
    for k in range(N_LAYERS):
        xk = k / (N_LAYERS - 1.0)
        off = ALPHA * xk
        minus = [(pts[i][0] - off * dirs[i][0], pts[i][1] - off * dirs[i][1])
                 for i in range(len(pts))]
        plus = [(pts[i][0] + off * dirs[i][0], pts[i][1] + off * dirs[i][1])
                for i in range(len(pts))]
        layers.append((layer_color(k), minus, plus))
    return pts, dirs, red, layers


CASES = [
    dict(a=1.0, b=1.0),      # 原版默认
    dict(a=1.5, b=0.5),
    dict(a=-1.2, b=2.0),
    dict(a=2.0, b=-1.0),
    dict(a=0.3, b=1.999),
    dict(a=-2.0, b=-2.0),
]
