# -*- coding: utf-8 -*-
"""方面转圆环 ChartForATorus —— 数学自检（核心映射 / 极限行为 / 派生量）"""
import math
import ref as R

PI = math.pi
TWO_PI = 2 * PI
OK = [0]
BAD = []


def ck(name, cond, extra=''):
    if cond:
        OK[0] += 1
    else:
        BAD.append(name)
        print('  ✗', name, extra)


def near(name, got, want, tol=1e-12, extra=''):
    ck(name, abs(got - want) <= tol, 'got=%r want=%r %s' % (got, want, extra))


def nearv(name, got, want, tol=1e-11):
    m = max(abs(a - b) for a, b in zip(got, want))
    ck(name, m <= tol, 'maxΔ=%.3e got=%s want=%s'
       % (m, tuple(round(x, 12) for x in got), tuple(round(x, 12) for x in want)))


# ---------------------------------------------------------------- A：λ = 0 环面
print('=' * 74)
print('A 区：λ = 0 是椭圆截面环面（主半径 2π/3、管径向 π/3、轴向 1，中心 (π,π,0)）')
print('=' * 74)
A, B, C = 2 * PI / 3, PI / 3, 1.0
mx = 0.0
N = 179
for i in range(N):
    u = TWO_PI * i / (N - 1)
    for j in range(N):
        v = TWO_PI * j / (N - 1)
        g = R.torus_to_plane(0.0, u, v)
        w = (PI + (A + B * math.cos(v)) * math.cos(u),
             PI + (A + B * math.cos(v)) * math.sin(u),
             C * math.sin(v))
        mx = max(mx, max(abs(p - q) for p, q in zip(g, w)))
near('λ=0 与解析环面逐点吻合（%d×%d 采样）' % (N, N), mx, 0.0, 1e-13)
nearv('λ=0 外侧点 (u=0,v=0) = (2π, π, 0)  ← A+B = π', R.torus_to_plane(0, 0, 0),
      (TWO_PI, PI, 0.0), 1e-13)
near('λ=0 最内点 x（u=π,v=π）= π − π/3', R.torus_to_plane(0, PI, PI)[0], PI - (A - B), 1e-13)
near('λ=0 最内点 x（u=π,v=0）= 0  ← 挖到轴心', R.torus_to_plane(0, PI, 0)[0], 0.0, 1e-13)
near('λ=0 顶部 z = 1（v=π/2）', R.torus_to_plane(0, 0, PI / 2)[2], 1.0, 1e-13)
near('λ=0 底部 z = −1（v=3π/2）', R.torus_to_plane(0, 0, 3 * PI / 2)[2], -1.0, 1e-13)

# ---------------------------------------------------------------- B：λ = 1 圆柱
print()
print('=' * 74)
print('B 区：λ = 1 是圆柱（半径 π、轴 (π,π)、z = π − v），且两支在该处严格连续')
print('=' * 74)
CASES = [(0.0, 0.0), (1.1, 2.2), (PI, PI), (5.9, 0.4), (3.3, 6.1)]
for (u, v) in CASES:
    nearv('λ→1 左右极限连续 u=%.2f v=%.2f' % (u, v),
          R.torus_to_plane(1.0 - 1e-12, u, v), R.torus_to_plane(1.0 + 1e-12, u, v), 1e-10)
    nearv('λ=1 闭式（x=π(1+cos u), y=π(1+sin u), z=π−v）u=%.2f v=%.2f' % (u, v),
          R.torus_to_plane(1.0, u, v),
          (PI * (1 + math.cos(u)), PI * (1 + math.sin(u)), PI - v), 1e-12)
near('λ=1 u=0 半径 = 2π（π(1+1)）', R.torus_to_plane(1, 0, 0)[0], TWO_PI, 1e-13)
near('λ=1 u=π 半径 = 0（轴心）', R.torus_to_plane(1, PI, 0)[0], 0.0, 1e-13)
near('λ=1 v=0 → z = π', R.torus_to_plane(1, 0, 0)[2], PI, 1e-13)
near('λ=1 v=2π → z = −π', R.torus_to_plane(1, 0, TWO_PI)[2], -PI, 1e-13)

# ---------------------------------------------------------------- C：λ = 2 平面
print()
print('=' * 74)
print('C 区：λ = 2 是 xy 平面上的方形（x = v，y = 2π − u，z ≡ 0）')
print('=' * 74)
for (u, v) in [(0.0, 0.0), (1.7, 3.3), (PI, PI), (TWO_PI, TWO_PI)]:
    nearv('λ=2 闭式 u=%.3f v=%.3f' % (u, v), R.torus_to_plane(2.0, u, v), (v, TWO_PI - u, 0.0), 1e-12)
mxz = 0.0
for i in range(60):
    for j in range(60):
        mxz = max(mxz, abs(R.torus_to_plane(2.0, TWO_PI * i / 59, TWO_PI * j / 59)[2]))
near('λ=2 整面 z 恒为 0（60×60 采样）', mxz, 0.0, 1e-13)

# ------------------------------------------------------------ D：中间态闭式形态
print()
print('=' * 74)
print('D 区：中间态的闭式形态（0 < λ < 1 与 1 < λ < 2）')
print('=' * 74)
for (u, v) in [(0.3, 1.9), (PI, PI), (4.4, 0.2)]:
    k = 2.5 + 0.5 * math.cos(v)
    nearv('λ=0.5 闭式 k=2.5+0.5cos v（u=%.1f v=%.1f）' % (u, v), R.torus_to_plane(0.5, u, v),
          (PI + PI / 3 * k * math.cos(u), PI + PI / 3 * k * math.sin(u),
           -0.5 * (v - PI) + 0.5 * math.sin(v)), 1e-12)
for (u, v) in [(0.9, 2.5), (PI, 0.1)]:
    nearv('λ=1.5 闭式（u=%.1f v=%.1f）' % (u, v), R.torus_to_plane(1.5, u, v),
          (0.5 * v + 0.5 * PI * (1 + math.cos(u)),
           0.5 * (TWO_PI - u) + 0.5 * PI * (1 + math.sin(u)),
           -0.5 * (v - PI)), 1e-12)

# ------------------------------------------------------------------ E：PlotRange
print()
print('=' * 74)
print('E 区：bbox 全落在 PlotRange 内，端点值精确')
print('=' * 74)
pr = R.plot_range(0.2)
for lam in [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0]:
    b = R.bbox(lam, 96)
    inside = all(pr[k][0] - 1e-9 <= b[k][0] and b[k][1] <= pr[k][1] + 1e-9 for k in range(3))
    ck('λ=%.2f bbox 落在 PlotRange 内' % lam, inside,
       tuple((round(x, 4), round(y, 4)) for x, y in b))
b0, b2 = R.bbox(0.0, 128), R.bbox(2.0, 128)
near('λ=0 x 下界 = 0', b0[0][0], 0.0, 1e-12)
near('λ=0 x 上界 = 2π', b0[0][1], TWO_PI, 1e-12)
near('λ=0 z 范围 = [−1,1]', b0[2][1] - b0[2][0], 2.0, 1e-12)
near('λ=2 x 下界 = 0', b2[0][0], 0.0, 1e-12)
near('λ=2 x 上界 = 2π', b2[0][1], TWO_PI, 1e-12)
near('λ=2 z 跨度 = 0', b2[2][1] - b2[2][0], 0.0, 1e-13)

# --------------------------------------------------------------------- F：法向
print()
print('=' * 74)
print('F 区：数值法向 ⇔ λ=0 解析法向')
print('=' * 74)


def analytic_normal(u, v):
    n = (C * math.cos(v) * math.cos(u), C * math.cos(v) * math.sin(u), B * math.sin(v))
    L = math.sqrt(sum(t * t for t in n))
    return tuple(t / L for t in n)


mxn = 0.0
for i in range(24):
    for j in range(24):
        u = TWO_PI * (i + 0.5) / 24
        v = TWO_PI * (j + 0.5) / 24
        a, b = R.surface_normal(0.0, u, v), analytic_normal(u, v)
        mxn = max(mxn, max(abs(p - q) for p, q in zip(a, b)))
near('λ=0 数值法向 ⇔ 解析法向（24×24，避开退化点）', mxn, 0.0, 1e-6)
ck('法向是单位向量', abs(sum(t * t for t in R.surface_normal(0.0, 1.0, 1.0)) - 1) < 1e-12)
nearv('λ=2（平面）法向恒为 (0,0,1)（∂u×∂v = (0,−1,0)×(1,0,0)）',
      R.surface_normal(2.0, 1.0, 1.0), (0.0, 0.0, 1.0), 1e-12)
ck('真退化（λ=2 且 u、v 同时不走）不会产出 NaN',
   all(math.isfinite(t) for t in R.surface_normal(2.0, 1.0, 1.0)))

# ------------------------------------------------------- G：网格 / 标签 / 转盘
print()
print('=' * 74)
print('G 区：网格 / 边界 / 形态标签 / 转盘控件')
print('=' * 74)
verts, quads = R.mesh(0.3, 9)
ck('mesh(9) 顶点数 = (9+1)² = 100', len(verts) == 100, len(verts))
ck('mesh(9) 四边形数 = 81', len(quads) == 81, len(quads))
ck('首四边形索引 (0,10,11,1)  ← 行主序 (u_i,v_j)→(u_{i+1},v_j)→(u_{i+1},v_{j+1})→(u_i,v_{j+1})',
   quads[0] == (0, 10, 11, 1), quads[0])
ck('第 9 个四边形索引 (8,18,19,9)', quads[8] == (8, 18, 19, 9), quads[8])
ck('绕序与 surface_normal 的 ∂u×∂v 同向（恰 0 个翻转）',
   all((q[1] - q[0]) == 10 and (q[2] - q[1]) == 1 and (q[3] - q[2]) == -10 for q in quads[:9]), quads[:3])
loops = R.boundary_loops(1.0, 16)
ck('边界 4 条闭环', len(loops) == 4, len(loops))
ck('边界每条 17 点', all(len(L) == 17 for L in loops), [len(L) for L in loops])
nearv('λ=1 的 v=0 边界第 9 点 = TorusToPlane[1,π,0]', loops[0][8], R.torus_to_plane(1.0, PI, 0.0), 1e-13)
nearv('λ=1 的 u=0 边界第 9 点 = TorusToPlane[1,0,π]', loops[2][8], R.torus_to_plane(1.0, 0.0, PI), 1e-13)

ck('label(0.0)=2-Torus', R.label(0.0) == '2-Torus')
ck('label(0.499)=2-Torus', R.label(0.499) == '2-Torus')
ck('label(0.5)=Cylinder（nb 写 λ<1/2，0.5 归 Cylinder）', R.label(0.5) == 'Cylinder')
ck('label(1.199)=Cylinder', R.label(1.199) == 'Cylinder')
ck('label(1.2)=Plane', R.label(1.2) == 'Plane')
ck('label(2.0)=Plane', R.label(2.0) == 'Plane')

ck('HAND 是 5 点多边形', len(R.HAND) == 5, len(R.HAND))
nearv('HAND[0] = (−7/30, −3/100)', R.HAND[0], (-7 / 30, -0.03), 1e-15)
nearv('HAND[2] = (0.7, 0.01)', R.HAND[2], (0.7, 0.01), 1e-15)
nearv('HAND[3] = 指尖 (0.78, 0)', R.HAND[3], (0.78, 0.0), 1e-15)
L_, S_ = R.dial_ticks()
ck('长刻度 17 条（0…2π 步 π/8）', len(L_) == 17, len(L_))
ck('短刻度 16 条（π/16…2π 步 π/8）', len(S_) == 16, len(S_))
near('末条长刻度 = 2π', L_[-1], TWO_PI, 1e-15)
near('首条短刻度 = π/16', S_[0], PI / 16, 1e-15)
near('末条短刻度 = 2π − π/16', S_[-1], TWO_PI - PI / 16, 1e-13)
lab = R.dial_labels()
ck('标签 8 个（Rest@Range[−π,π,π/4]）', len(lab) == 8, len(lab))
near('标签首 = −3π/4', lab[0], -3 * PI / 4, 1e-15)
near('标签末 = π', lab[-1], PI, 1e-15)
near('norm_angle(0,1) = π/2', R.norm_angle(0, 1), PI / 2, 1e-15)
near('norm_angle(−1,0) = π（负角补 2π）', R.norm_angle(-1, 0), PI, 1e-15)
near('norm_angle(0,−1) = 3π/2', R.norm_angle(0, -1), 3 * PI / 2, 1e-15)
nearv('normalize_pt(3,4) = (0.6,0.8)', R.normalize_pt(3, 4), (0.6, 0.8), 1e-15)
nearv('normalize_pt(0,0) 退化 → (1,0)', R.normalize_pt(0, 0), (1.0, 0.0), 1e-15)

print()
print('=' * 74)
print('通过 %d 项，失败 %d 项' % (OK[0], len(BAD)))
if BAD:
    for b in BAD:
        print('  ✗', b)
    raise SystemExit(1)
print('全部通过 ✓')
