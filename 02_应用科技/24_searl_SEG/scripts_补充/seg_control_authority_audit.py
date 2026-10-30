# -*- coding: utf-8 -*-
"""
seg_control_authority_audit.py  ——  §7.5.14 控制权限的全部数字

问题：Carr / OTC-X1 那套「12 块周缘电磁铁，差分调阻转向」在控制论上到底能给出几个自由度？
      真三环 SEG 又能给几个？

方法：把每个执行器写成一列 6 维 wrench，拼成 6xN 控制分配矩阵 A，
      rank(A) = 该几何能独立产生的 wrench 维数（= 可操纵的自由度上限，与功率无关）。
      秩用两遍修正 Gram-Schmidt 求，判据是残差相对范数。

所有配置只用到 numpy-free 的纯 Python，任何解释器都能跑。

分节：
  A  控制分配矩阵的构造 + 单环的解析约束（三条线性约束 ⟹ 上限 3）
  B  单环各种倾角的秩（证明「倾斜」换不掉三条约束，只换耦合方式）
  C  多环 / 分层 / 切向分量的秩（找 rank 6 的最小配方）
  D  倾转表：rank 3 几何下横向平移的唯一途径与推力代价
  E  陀螺刚度：转速与机动性的直接对冲
  F  Carr 的数字：转速 vs 材料、储能 vs TNT、700 hp vs 实测
"""
import math

# ---------------------------------------------------------------- 工具
def unit(v):
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v]

def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0]]

def rank_mgs(cols, tol=1e-8):
    """两遍修正 Gram-Schmidt 求列向量组的秩。"""
    basis = []
    for c in cols:
        n0 = math.sqrt(sum(x * x for x in c))
        if n0 == 0.0:
            continue
        v = list(c)
        for _ in range(2):                       # 两遍，数值更稳
            for b in basis:
                d = sum(v[i] * b[i] for i in range(6))
                for i in range(6):
                    v[i] -= d * b[i]
        n1 = math.sqrt(sum(x * x for x in v))
        if n1 / n0 > tol:
            basis.append([x / n1 for x in v])
    return len(basis), basis

def wrench(r, u, s=1.0):
    """力 u（单位向量）作用在位置 r 上，产生的 6 维 wrench [F; M]。"""
    f = [s * x for x in u]
    m = cross(r, f)
    return f + m

def ring(R, N, beta_deg, gamma_deg=0.0, z=0.0, phase=0.0):
    """一圈 N 块磁铁。beta = 相对轴向的倾角（0=纯轴向 90=纯径向），
       gamma = 相对径向的切向偏角（0=无切向分量）。"""
    b = math.radians(beta_deg)
    g = math.radians(gamma_deg)
    out = []
    for k in range(N):
        phi = 2 * math.pi * k / N + phase
        r = [R * math.cos(phi), R * math.sin(phi), z]
        # 局部三轴：径向 e_r、切向 e_t、轴向 e_z
        er = [math.cos(phi), math.sin(phi), 0.0]
        et = [-math.sin(phi), math.cos(phi), 0.0]
        # beta 从 +z 转向 +r；gamma 再从 r 转向 t
        u = [0.0, 0.0, 0.0]
        for i in range(3):
            u[i] = math.sin(b) * (math.cos(g) * er[i] + math.sin(g) * et[i]) + math.cos(b) * (1.0 if i == 2 else 0.0)
        out.append((r, unit(u)))
    return out

def build(acts):
    return [wrench(r, u) for (r, u) in acts]

def show_A(name, acts):
    cols = build(acts)
    rk, basis = rank_mgs(cols)
    print('  %-40s 执行器 %2d   rank %d' % (name, len(cols), rk))
    return rk, basis

def describe_null(basis):
    """把「不可达方向」描述成 F/M 的主要分量（用于确认约束形态）。"""
    # 与 basis 正交补的 6-rk 个方向
    import itertools
    null = []
    for cand in ([1,0,0,0,0,0],[0,1,0,0,0,0],[0,0,1,0,0,0],
                 [0,0,0,1,0,0],[0,0,0,0,1,0],[0,0,0,0,0,1]):
        v = list(cand)
        for _ in range(2):
            for b in basis:
                d = sum(v[i]*b[i] for i in range(6))
                for i in range(6):
                    v[i] -= d*b[i]
        n = math.sqrt(sum(x*x for x in v))
        if n < 1e-7:
            null.append('span')
        else:
            null.append(unit(v))
    return null

# ================================================================ A
print('=' * 78)
print('A  控制分配矩阵与单环的三条解析约束')
print('=' * 78)
print("""
  每个执行器：位置 r，单位方向 u，力 F = s·u，产出的 6 维 wrench 列向量
      [ u ; r x u ] * s
  把 N 个执行器拼成 6xN 的 A，rank(A) 就是「这个几何能独立产生的 wrench 维数」。
  它与功率、电压、磁铁强度全无关 —— 只取决于几何（位置 + 方向）。

  单环解析形态：r = (R cos, R sin, 0)，u = (sinB cos, sinB sin, cosB)
      F     = s ( sinB cos, sinB sin, cosB )
      r x F = s R cosB ( sin, -cos, 0 )
  由此立刻读出三条线性约束（B 为相对轴向的倾角）：
      Mx =  R cotB · Fy
      My = -R cotB · Fx
      Mz =  0
  三条约束、每条独立 ⟹ 维数上限 6 - 3 = 3。与管理几块铁、怎么绕线无关。
""")

# ================================================================ B
print('=' * 78)
print('B  单环：倾角只是换约束，换不掉上限')
print('=' * 78)
R0 = 6.86            # 45 ft 整机半径
for beta in (0, 15, 30, 45, 60, 75, 90):
    acts = ring(R0, 12, beta)
    rk, basis = show_A('单环 R=%.2f  beta=%2d deg  12 块' % (R0, beta), acts)
    if 0 < beta < 90:
        print('       kappa = R cot(beta) = %.3f' % (R0 / math.tan(math.radians(beta))))
    elif beta == 0:
        print('       kappa -> inf，约束退化为 Fx = 0, Fy = 0, Mz = 0')
    else:
        print('       kappa = 0，约束退化为 Mx = 0, My = 0, Fz = 0')

print()
print('  ── 单环的秩永远是 2 或 3，与倾角、与块数无关。')
print('     倾角改变的只是「哪三个自由度被留下」，不改变自由度个数。')

# ================================================================ C
print()
print('=' * 78)
print('C  要抬到 rank 5 / 6，必须让 kappa 随执行器变化')
print('=' * 78)
print('  kappa = R cot(beta)  ⟹  改 R 或改 beta 都能让 kappa 不再单一。')
print('  kappa 一旦有 2 个以上取值，Mx=kFy 与 My=-kFx 两条约束就同时对不上，只剩 Mz=0。')
print()

CFG = []
# 单环交替倾角（不需要三环，只要相邻磁铁反向倾）
acts = []
for k in range(12):
    beta = 45 if k % 2 == 0 else -45
    acts.append(ring(R0, 1, beta, 0, 0, 2*math.pi*k/12)[0])
CFG.append(('单环 R=6.86  倾角交替 +45/-45（kappa 两个值）', acts))

# 三环同心共面，纯轴向
acts = []
for R in (2.0, 4.4, 6.86):
    acts += ring(R, 12, 0)
CFG.append(('三环同心共面 纯轴向（kappa 全为 inf）', acts))

# 三环同心共面 倾 45
acts = []
for R in (2.0, 4.4, 6.86):
    acts += ring(R, 12, 45)
CFG.append(('三环同心共面 倾 45（kappa = 2.00/4.40/6.86）', acts))

# 三环同心共面 倾 45 + 切向 30
acts = []
for R in (2.0, 4.4, 6.86):
    acts += ring(R, 12, 45, 30)
CFG.append(('三环同心共面 倾 45 + 切向 30', acts))

# 两环异径 倾 45 + 切向 45
acts = []
for R in (3.0, 6.86):
    acts += ring(R, 12, 45, 45)
CFG.append(('两环异径(3.0/6.86) 倾 45 + 切向 45', acts))

# 两层同径 倾 45 + 切向 45（只分层，不加半径差）
acts = []
for z in (-0.4, 0.4):
    acts += ring(R0, 12, 45, 45, z)
CFG.append(('两层同径(z=+-0.4) 倾 45 + 切向 45', acts))

# 两层同径 倾 45（无切向）
acts = []
for z in (-0.4, 0.4):
    acts += ring(R0, 12, 45, 0, z)
CFG.append(('两层同径(z=+-0.4) 倾 45（无切向）', acts))

for nm, acts in CFG:
    rk, basis = show_A(nm, acts)

print()
print('  ── 结论：')
print('     · kappa 单一 且 无切向  ⟹ rank 3（Mz 也拿不到）')
print('     · kappa 有 2 个以上取值  ⟹ rank 5（只剩 Mz 一条约束）')
print('     · 再有切向分量 gamma != 0 ⟹ rank 6')
print('     · 只分层、不加半径差 ⟹ kappa 仍单一 ⟹ 仍是 5，分层本身不加自由度')

# 反例：单环 + 斜置纯切向
print()
acts = ring(R0, 12, 0, 90)
show_A('单环 纯切向(gamma=90)', acts)
print('      rank 仍是 3，但丢的是 Fz（升力）—— 对飞行器而言这比丢 Mz 更致命')

# ================================================================ D
print()
print('=' * 78)
print('D  倾转表：rank 3 几何下横向平移的唯一途径')
print('=' * 78)
print('  机体倾角 theta，推力沿机体轴 F，世界系竖直分量 F cos(theta) 必须 = mg，')
print('  横向分量 F sin(theta) = mg tan(theta) ⟹ 横向加速度 = g tan(theta)。')
print()
print('  %8s %12s %12s %10s' % ('theta', 'tan(theta)', '横向加速度', '推力代价'))
for th in (5, 10, 15, 20, 30, 45, 60, 75):
    t = math.tan(math.radians(th))
    print('  %6d° %12.4f %10.3f g %10s' % (th, t, t, '+%.1f%%' % (100 * (1/math.cos(math.radians(th)) - 1))))
print()
print('  Paul Hill《Unconventional Flying Objects》给的实操数：~30 deg、0.58 g、多 15% 推力。')
print('  本表 30 deg 一行：tan = %.4f、成本 +%.2f%% —— 两条独立来路吻合。'
      % (math.tan(math.radians(30)), 100*(1/math.cos(math.radians(30))-1)))

# ================================================================ E
print()
print('=' * 78)
print('E  陀螺刚度：转速与机动性的直接对冲')
print('=' * 78)
print('  刚性双转子装在机体上时 L_total = I1 w1 - I2 w2 守恒，')
print('  内力矩只能改 w，改不了 L_total ⟹ 机体要转，只能靠外力矩。')
print('  而机体的转动响应 Omega = tau / H，H = I w 就是陀螺角动量。')
print()
print('  %-34s %12s %14s %12s' % ('转子', 'H (kg m2/s)', 'Omega@100N.m', '转 90 度要'))
TAU = 100.0
for nm, m, R, rpm in (('50 kg / r 3.0 m / 3000 rpm', 50, 3.0, 3000),
                      ('200 kg / r 5.0 m / 6000 rpm', 200, 5.0, 6000),
                      ('800 kg / r 6.5 m / 20000 rpm', 800, 6.5, 20000)):
    I = 0.5 * m * R * R
    w = rpm * 2 * math.pi / 60
    H = I * w
    Om = TAU / H
    t = (math.pi / 2) / Om
    if t < 3600:
        ts = '%.1f 分钟' % (t / 60)
    elif t < 86400:
        ts = '%.1f 小时' % (t / 3600)
    else:
        ts = '%.1f 天' % (t / 86400)
    print('  %-34s %12.3e %14.3e %12s' % (nm, H, Om, ts))
print()
print('  ── 「转速越高效应越强」与「要能 maneuver」是同一个参数上的两个反向要求，')
print('     中间不存在免费解。这是三环 SEG 叙事里没有被写出来的代价。')

# ================================================================ F
print()
print('=' * 78)
print('F  Carr / OTC-X1 的数字')
print('=' * 78)
print('  F1  转速 vs 材料（铝，rho=2700，sigma = rho v^2，屈服 310 MPa）')
YIELD = 310e6
print('  %-40s %11s %12s %12s' % ('工况', 'v (m/s)', '环向应力', 'x 屈服'))
for nm, R, rpm in (('45 ft 整机 R=6.86 m @ 40000 rpm', 6.86, 40000),
                   ('30 cm 缩比 R=0.15 m @ 40000 rpm', 0.15, 40000),
                   ('30 cm 缩比 R=0.15 m @ 68000 rpm', 0.15, 68000)):
    w = rpm * 2 * math.pi / 60
    v = w * R
    a = w * w * R
    sg = 2700 * v * v
    print('  %-40s %11.1f %12.3e %12s' % (nm, v, sg, '%.0f' % (sg / YIELD)))
print()
print('     45 ft @40000 rpm 的向心加速度 = %.3e m/s2 = %.2e g'
      % ((40000*2*math.pi/60)**2 * 6.86, (40000*2*math.pi/60)**2 * 6.86 / 9.80665))
print('     ⟹ 材料上先死，与电磁有没有效应无关。')

print()
print('  F2  若真转起来，储能多少')
for m in (2000, 5000):
    I = 0.5 * m * 6.86 ** 2
    w = 40000 * 2 * math.pi / 60
    E = 0.5 * I * w * w
    print('     %d kg 盘 -> I=%.3e kg m2, KE=%.3e J = %.1f GJ = %.1f 吨 TNT'
          % (m, I, E, E / 1e9, E / 4.184e9))

print()
print('  F3  声称 vs 实测')
P_meas = 236 * 6 * 0.15
S_meas = 236 * 6
print('     Naing 实测：236 V x 6 A x PF 0.15 = %.1f W 实功率；视在 %.0f VA，无功 %.0f var'
      % (P_meas, S_meas, math.sqrt(S_meas**2 - P_meas**2)))
print('     Carr 声称：700 hp = %.1f kW  ->  差 %.0f 倍' % (700 * 0.7457, 700 * 0.7457 * 1000 / P_meas))
print('     Carr 声称：1000 tons 推力 = %.3e N；若整机 2 t 则 a = %.1f g'
      % (1000 * 907.18 * 9.80665, 1000 * 907.18 / 2000))

print()
print('  F4  OTC-X1 自述的 12,000 V 中央电池')
for Ah in (100, 1000):
    E = 12000 * Ah * 3600
    print('     12000 V / %4d Ah = %.2f MJ = %.2f kWh' % (Ah, E / 1e6, E / 3.6e6))

print()
# ================================================================ G
print()
print('=' * 78)
print('G  秩的谱：4 到底存不存在')
print('=' * 78)
print('  六条约束里，Mz=0 由「有无切向分量」决定，Mx=kFy 与 My=-kFx 由「kappa 是否单一」决定。')
print('  若粗略地只看「成立 / 不成立」，会推出秩只能是 {2,3,5,6}、跳过 4。')
print('  但这里有个隐藏前提：破除 Mx=kFy 需要该 kappa 组能独立给出 Fy；')
print('  破除 My=-kFx 需要它能独立给出 Fx。若某组只由「单块」构成，它沿一个方向')
print('  出力（Fx 与 Fy 由同一个 s 决定，不独立），就只能破除一条约束 -> rank 4。')
print('  下面用边缘配置实测这条边界：')
print()

EDGE = []
# 单环 12 块里只有 1 块反倾（kappa 出现两个值，但组间极不对称）
acts = []
for k in range(12):
    beta = -45 if k == 0 else 45
    acts.append(ring(R0, 1, beta, 0, 0, 2*math.pi*k/12)[0])
EDGE.append(('单环 12 块，仅 1 块反倾', acts))
# 只有 3 块反倾
acts = []
for k in range(12):
    beta = -45 if k % 4 == 0 else 45
    acts.append(ring(R0, 1, beta, 0, 0, 2*math.pi*k/12)[0])
EDGE.append(('单环 12 块，4 块反倾', acts))
# 单环同倾 45 + 1 块纯轴向（kappa 一个有限一个无穷）
acts = []
for k in range(12):
    beta = 0 if k == 0 else 45
    acts.append(ring(R0, 1, beta, 0, 0, 2*math.pi*k/12)[0])
EDGE.append(('单环 12 块，1 块纯轴向其余倾 45', acts))
# 单环交替 + 切向 30（单环能否直接 rank 6）
acts = []
for k in range(12):
    beta = 45 if k % 2 == 0 else -45
    acts.append(ring(R0, 1, beta, 30, 0, 2*math.pi*k/12)[0])
EDGE.append(('单环 12 块，倾角交替 +-45 且切向 30', acts))
# 单环交替 + 切向 30，但只 1 块带切向
acts = []
for k in range(12):
    beta = 45 if k % 2 == 0 else -45
    gam = 30 if k == 0 else 0
    acts.append(ring(R0, 1, beta, gam, 0, 2*math.pi*k/12)[0])
EDGE.append(('单环 12 块，倾角交替，仅 1 块带切向', acts))
# 三环同心 倾 45 + 切向 30，但切向只在最外环
acts = []
for R in (2.0, 4.4, 6.86):
    acts += ring(R, 12, 45, 30 if R > 6 else 0)
EDGE.append(('三环 倾 45，切向 30 只加在最外环', acts))

for nm, acts in EDGE:
    show_A(nm, acts)

print()
print('  ── 实测结论（与上面的粗推演不同，以实测为准）：')
print('     · rank 4 是**存在**的，但只在「kappa 组只覆盖一维力」时出现 ——')
print('       即单块异类（1 块反倾 / 1 块纯轴向），代价是左右完全不对称。')
print('     · 一旦异类组 >= 2 块且方向不同，就跳到 5。')
print('     · 对称配置（工程上唯一可用的那类）的秩谱是 {2, 3, 5, 6}，确实跳过 4。')
print('     ⟹ 「先做 3，以后补一点到 4」在对称几何里走不通；能补出来的第一档是 5。')

print('=' * 78)
print('全部数字由本脚本复算；无 numpy 依赖。')
print('=' * 78)
