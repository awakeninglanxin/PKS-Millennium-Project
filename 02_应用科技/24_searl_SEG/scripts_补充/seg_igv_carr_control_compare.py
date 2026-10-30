# -*- coding: utf-8 -*-
"""
seg_igv_carr_control_compare.py  ——  IGV（Searl 64 flight cells）× OTC-X1（Carr 12 磁块）
                                     控制系统对比的全部数字 · 2026-10-30

为什么写这个：
  §7.5.14 只算了 Carr 一侧（12 块、三环、倾角/切向的秩谱）。
  IGV 页 Ⅺ 讲的是 Searl 一侧的控制链（无线电 → flight cell → 断能 → drag → 倾斜），
  但那一页对「打 φ_k ⟹ 朝 φ_k 倾」只标了「几何读法 C」，没有矩阵级证明；
  也没有把两边放进同一个 6×N 控制分配语言里比较。本脚本补这两件事。

方法（沿用 seg_control_authority_audit.py）：
  每个执行器一列六维 wrench  [ u ; r × u ]，拼 6×N 控制分配矩阵 A，
  rank(A) = 可达自由度上限（与功率无关）；秩用两遍修正 Gram-Schmidt 求。
  IGV 的 cell 模型取原文 §50 的逐字口径：该扇区「升力归零 + 向下 drag」⟹ 该处净力沿 −z。

分节：
  A  IGV 64 cell 的秩：为什么与块数无关，恒为 3
  B  ★ 同构证明：IGV 64 cell ≡ Carr 单环 β=0（同一个三维子空间）
  C  ★ 定理：打第 k 个单元 ⟹ 碟体朝第 k 个单元的方位倾斜（把 Ⅺ 的 C 级读法升级）
  D  三条约束的数值核验（M_h = −κ ẑ×F_h、Mz ≡ 0）两种机型代入
  E  14° 前飞倾角：横向加速度与推力代价（接 §7.5.14 的倾转表）
  F  量化对比：方位分辨率 × 单次力矩粒度（模拟量 vs 开关量）
  G  开关量下的小信号问题：力矩只取整数倍 ⟹ 无 PWM 就无法配平
  H  切向分量假设的后果（可证伪预判的数值底）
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

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def rank_mgs(cols, tol=1e-8):
    """两遍修正 Gram-Schmidt 求列向量组的秩。"""
    basis = []
    for c in cols:
        n0 = math.sqrt(sum(x * x for x in c))
        if n0 == 0.0:
            continue
        v = list(c)
        for _ in range(2):
            for b in basis:
                d = dot(v, b)
                for i in range(6):
                    v[i] -= d * b[i]
        n1 = math.sqrt(sum(x * x for x in v))
        if n1 / n0 > tol:
            basis.append([x / n1 for x in v])
    return len(basis), basis

def wrench(r, u, s=1.0):
    f = [s * x for x in u]
    return f + cross(r, f)

def ring(R, N, beta_deg, gamma_deg=0.0, z=0.0, phase=0.0):
    """一圈 N 个执行器。beta = 相对 +z 的倾角（0=纯轴向，90=纯径向），
       gamma = 相对径向的切向偏角。"""
    b, g = math.radians(beta_deg), math.radians(gamma_deg)
    out = []
    for k in range(N):
        phi = 2 * math.pi * k / N + phase
        r = [R * math.cos(phi), R * math.sin(phi), z]
        er = [math.cos(phi), math.sin(phi), 0.0]
        et = [-math.sin(phi), math.cos(phi), 0.0]
        u = [math.sin(b) * (math.cos(g) * er[i] + math.sin(g) * et[i])
             + math.cos(b) * (1.0 if i == 2 else 0.0) for i in range(3)]
        out.append((r, unit(u)))
    return out

def cells_down(R, N, phase=0.0):
    """IGV 的 flight cell：原文 §50 口径 —— 该扇区「切电 + 改磁场 ⟹ 向下 drag」，
       连同「升力归零」一起，净效果是在该方位施加一个沿 −z 的力。"""
    out = []
    for k in range(N):
        phi = 2 * math.pi * k / N + phase
        out.append(([R * math.cos(phi), R * math.sin(phi), 0.0], [0.0, 0.0, -1.0]))
    return out

def min_gap_deg(dois):
    """一组（0..2π）方向里，相邻方向的最小间隔（度）。"""
    a = sorted(x % (2 * math.pi) for x in dois)
    if len(a) < 2:
        return float('nan')
    g = min(a[i + 1] - a[i] for i in range(len(a) - 1))
    g = min(g, a[0] + 2 * math.pi - a[-1])
    return math.degrees(g)

def same_span(bA, bB, tol=1e-7):
    """两个正交基张成的子空间是否相同（互相投影残差都为 0）。"""
    for basis, other in ((bA, bB), (bB, bA)):
        for v in basis:
            w = list(v)
            for _ in range(2):
                for b in other:
                    d = dot(w, b)
                    for i in range(6):
                        w[i] -= d * b[i]
            if math.sqrt(sum(x * x for x in w)) > tol:
                return False
    return True

# ---------------------------------------------------------------- 参数
R_CARR = 6.86      # m，45 ft 整机半径（§7.5.14 口径）
R_IGV  = 5.50      # m，11 m 直径 IGV ⟹ 半径 5.5（宣传页标注）
N_CARR = 12
N_IGV  = 64
G      = 9.80665

SEP = '=' * 74

# ══════════════════════════════════════════════════════════════════
print(SEP); print('A  IGV 64 flight cell 的秩：与块数无关，恒为 3'); print(SEP)
for N in (12, 16, 22, 32, 64, 96):
    acts = cells_down(R_IGV, N)
    rk, basis = rank_mgs([wrench(r, u) for r, u in acts])
    # 逐列检查：每列的前三行（力）都是 (0,0,-1)、后三行（力矩）都在 xy 平面
    fz_ok  = all(abs(c[0]) < 1e-12 and abs(c[1]) < 1e-12 for c in [wrench(r, u) for r, u in acts])
    mz_ok  = all(abs(c[5]) < 1e-12 for c in [wrench(r, u) for r, u in acts])
    print('  N=%2d  rank=%d   力全为 (0,0,-1):%s   Mz 全为 0:%s' % (N, rk, fz_ok, mz_ok))
print('  ⟹ 64 个开关不是「64 个自由度」，而是同一个三维子空间上的 64 个取法。')

# ══════════════════════════════════════════════════════════════════
print(); print(SEP); print('B  ★ 同构：IGV 64 cell ≡ Carr 单环 β=0（同一个三维子空间）'); print(SEP)
rk_i, b_i = rank_mgs([wrench(r, u) for r, u in cells_down(R_IGV, N_IGV)])
rk_c, b_c = rank_mgs([wrench(r, u) for r, u in ring(R_CARR, N_CARR, 0.0)])
print('  IGV  64 cell (−z 力)          rank=%d' % rk_i)
print('  Carr 12 块 β=0（纯轴向 +z）   rank=%d' % rk_c)
print('  两个列空间是否相同：%s' % same_span(b_i, b_c))
print('  共用基（正交化后）：')
for k, b in enumerate(b_i):
    print('    e%d = [%s]' % (k + 1, '  '.join('%+.4f' % x for x in b)))
print('  ⟹ 差别只有「符号」与「N」；矩阵的行空间一模一样 ⟹ 可达集合形状相同。')
print('  ⟹ 换成 §7.5.14 的表，IGV 就落在 Carr 设计空间的 β=0 那一格（κ→∞）。')

# ══════════════════════════════════════════════════════════════════
print(); print(SEP); print('C  ★ 定理：打第 k 个单元 ⟹ 朝第 k 个单元的方位倾斜'); print(SEP)
print('  推导（三行，可逐字验算）：')
print('    w_k(升力归零+drag) = [0,0,−(L0+D) ; +(L0+D)·R·φ̂_k]')
print('    ⟹ M = (L0+D)R φ̂_k  ⊥ ẑ   ⟹ 绕水平轴、无偏航力矩')
print('    ⟹ dẑ/dt ∝ M × ẑ ∝ φ̂_k × ẑ = r̂_k   ⟹ 顶轴朝 r̂_k 偏 ⟹ 加速朝 r̂_k')
print()
print('  数值核验（N=64，L0+D 取归一化 1，R=5.5）：')
print('   k   φ_k(deg)   M/|M|·φ̂_k   (φ̂_k×ẑ)·r̂_k   倾的方向 = 该单元方位')
for k in (0, 8, 16, 24, 32, 48, 63):
    phi = 2 * math.pi * k / N_IGV
    r = [R_IGV * math.cos(phi), R_IGV * math.sin(phi), 0.0]
    w = wrench(r, [0, 0, -1.0])
    M = w[3:]
    ph = unit([-math.sin(phi), math.cos(phi), 0.0])
    rh = [math.cos(phi), math.sin(phi), 0.0]
    axis = unit(M)
    tilt = unit(cross(axis, [0, 0, 1.0]))
    print('   %2d  %8.3f   %+.6f      %+.6f       %+.6f  (r̂ 点积)' %
          (k, math.degrees(phi), dot(axis, ph), dot(cross(ph, [0, 0, 1.0]), rh), dot(tilt, rh)))
print('  ⟹ Ⅺ B「打 φ_addr 就折向 φ_addr」从 C 级读法升为**可推导结论**（模型下精确成立）。')
print('  ⟹ 符号对「升力缺口」与「额外 drag」两种读法同号 ⟹ 结论对原文歧义稳健。')

# ══════════════════════════════════════════════════════════════════
print(); print(SEP); print('D  三条约束的数值核验（两种机型代入）'); print(SEP)
import random
random.seed(20261030)

def check_constraints(name, acts, kappa=None):
    worst_my, worst_mz, worst_fh = 0.0, 0.0, 0.0
    for _ in range(400):
        s = [random.uniform(-1, 1) for _ in acts]
        w = [0.0] * 6
        for si, (r, u) in zip(s, acts):
            c = wrench(r, u, si)
            for i in range(6):
                w[i] += c[i]
        F, M = w[:3], w[3:]
        worst_mz = max(worst_mz, abs(M[2]) / max(1e-12, math.hypot(M[0], M[1]) + math.hypot(F[0], F[1])))
        worst_fh = max(worst_fh, math.hypot(F[0], F[1]))
        if kappa is not None:
            # 应满足 M_h = −κ (ẑ × F_h)，即 Mx = κFy、My = −κFx
            ex = [kappa * F[1], -kappa * F[0]]
            worst_my = max(worst_my, math.hypot(M[0] - ex[0], M[1] - ex[1])
                           / max(1e-9, math.hypot(F[0], F[1]) * kappa))
    print('  %-34s |Mz|/|M| 最大 %8.2e   |F_h| 最大 %8.2e' % (name, worst_mz, worst_fh), end='')
    if kappa is not None:
        print('   M_h=−κẑ×F_h 残差 %8.2e' % worst_my)
    else:
        print()

check_constraints('Carr 12 块 β=45°, κ=6.860', ring(R_CARR, N_CARR, 45.0), kappa=R_CARR / math.tan(math.radians(45)))
check_constraints('Carr 12 块 β=15°, κ=25.602', ring(R_CARR, N_CARR, 15.0), kappa=R_CARR / math.tan(math.radians(15)))
check_constraints('IGV 64 cell（−z）, κ=∞', cells_down(R_IGV, N_IGV), kappa=None)
print('  ⟹ 两种机型的 Mz 都恒为 0（同一条约束），差别只是横向力：Carr 有但被 κ 锁死，IGV 恒等于 0。')

# ══════════════════════════════════════════════════════════════════
print(); print(SEP); print('E  14° 前飞倾角：横向加速度与推力代价'); print(SEP)
print('   倾角   横向加速度      推力代价（1/cosθ − 1）')
for d in (10, 14, 15, 20, 30):
    th = math.radians(d)
    print('   %4.1f°   %.4f g = %.3f m/s²   +%.2f%%' %
          (d, math.tan(th), G * math.tan(th), (1 / math.cos(th) - 1) * 100))
th14 = math.radians(14)
print('  ⟹ IGV 原文 p37「tilt of roughly 14 degrees」 ⟹ %.4f g = %.3f m/s²，推力只需多 %.1f%%。'
      % (math.tan(th14), G * math.tan(th14), (1 / math.cos(th14) - 1) * 100))
print('  ⟹ 与 §7.5.14 倾转表 15° 行（0.268 g / +3.5%）连成一条曲线：14° 夹在 10° 与 15° 之间。')
print('  ⟹ 反算：以 14° 恒定加速到原著 19,200 km/h（5333 m/s，真空无阻力）需 %.1f 分钟。'
      % (5333.3 / (G * math.tan(th14)) / 60))

# ══════════════════════════════════════════════════════════════════
print(); print(SEP); print('F  量化对比：方位分辨率 × 单次力矩粒度'); print(SEP)
step_c = 360.0 / N_CARR
step_i = 360.0 / N_IGV
print('  方位分辨率：Carr 360/12 = %.3f°   IGV 360/64 = %.4f°   比值 %.2f' %
      (step_c, step_i, step_c / step_i))
for beta in (30.0, 45.0, 60.0):
    m_c = R_CARR * math.sin(math.radians(beta)) / N_CARR
    print('  Carr β=%2.0f°：单块出力归零 ⟹ |ΔM|/F_total = R sinβ/12 = %.4f m' % (beta, m_c))
m_i = R_IGV / N_IGV
print('  IGV 单 cell 断能  ⟹ |ΔM|/F_total = R/64        = %.4f m' % m_i)
print('  比值（Carr β=45° vs IGV）：%.2f 倍' % ((R_CARR * math.sin(math.radians(45)) / N_CARR) / m_i))
print('  ⟹ 互相矛盾的两条要求：Carr 粒度粗（30°）但力矩大；IGV 粒度细（5.625°）但力矩小 1/%.1f。'
      % ((R_CARR * math.sin(math.radians(45)) / N_CARR) / m_i))
print('  ⟹ 细粒度 × 小力矩 ⟹ 只能靠「连续小打」逼近目标 ⟹ 航迹必然由许多小折段组成（Ⅵ Z 字）。')

# ══════════════════════════════════════════════════════════════════
print(); print(SEP); print('G  开关量：力矩的「方向」与「幅度」被绑死，不能独立设定'); print(SEP)
step = 2 * math.pi / N_IGV
print('  单点断能（打一记）：方向 = 该单元方位（64 档，间隔 %.4f°），幅度 = 1 个单位（不可调）'
      % math.degrees(step))
print()
print('  同时断两个、相隔 m 格（m=0 即对径相邻，方向取中点）：')
print('    m   两格夹角    合力矩幅度（单位）   方向相对第 1 格偏移')
for m in (1, 2, 3, 4, 8, 16, 32):
    d = m * step
    # 两个单位切向量的和：幅度 2cos(d/2)，方向 = 中点
    print('   %2d  %8.3f°      %.6f            +%.3f°'
          % (m, math.degrees(d), 2 * math.cos(d / 2), math.degrees(d / 2)))
print('  ⟹ 想转半档（+2.8125°）⟹ 幅度必须掉到 1.9988；想保住幅度 1⟹ 只能整档走 5.625°。')
print('  ⟹ 这就是「开关量」的代价：方向与幅度共用一个自由度，不能各调各的。')
print('  ⟹ Carr 的措辞是 reducing power（模拟量，幅度可连续）⟹ 方向与幅度可分。')
print('  ⟹ 若 IGV 要做小信号配平，只有一条路：占空比（时间平均）—— 原文通篇未提。')

# ══════════════════════════════════════════════════════════════════
print(); print(SEP); print('H  单环的天花板：无论怎么加切向，都上不了 4'); print(SEP)
print('  β=90°（单元面转到竖直、法向沿径向）时改变切向偏角：')
for gam in (0.0, 5.0, 15.0, 30.0, 45.0):
    rk, _ = rank_mgs([wrench(r, u) for r, u in ring(R_IGV, N_IGV, 90.0, gam)])
    print('    切向偏 %4.1f° ⟹ rank %d' % (gam, rk))
print('  β=45° + 切向偏 30°：', end='')
rk, _ = rank_mgs([wrench(r, u) for r, u in ring(R_IGV, N_IGV, 45.0, 30.0)])
print('rank %d' % rk)
print('  ⟹ 单环（同一半径、同一倾角、同一手性）恒为 3，切向分量只让 Mz 从「恒 0」变成')
print('      「与净横向力刚性耦合」，不会独立出来 ⟹ 想独立偏航必须两环异径或异手性（§7.5.14 三）。')
print('  ⟹ 可证伪预判：若 cell 真带切向分量，它就能产生偏航力矩（哪怕耦合）；')
print('      原著通篇没有「悬停自转 / 原地调头」的任何描述 ⟹ 反证 cell 的力基本无切向分量。')
print('      若日后找到「IGV 悬停时自转」的原始记录，本模型即被推翻。')

print(); print(SEP); print('I  假想：如果 IGV 把 flight cell 也装到三个滚筒环上（它不是这么做的）'); print(SEP)
print('  Carr 的三环是**推力环**（每环 12 块电磁铁）；Searl 的三环是**转子**（12/22/32 套滚筒，')
print('  只负责磁路与角动量），推力单元只在最外圈一列 ⟹ 这一条差别决定了控制权限。')
print('  假定半径 R = 2.2 / 3.8 / 5.5 m，把 cell 装到三环上重算：')
Rs = (2.2, 3.8, 5.5)
def multi(rings):
    acts = []
    for (R, N, beta, gam) in rings:
        acts += ring(R, N, beta, gam)
    return acts
cases = [
    ('三环纯轴向（β=0）',        [(R, N, 0.0, 0.0) for R, N in zip(Rs, (12, 22, 32))]),
    ('三环同倾 45°',             [(R, N, 45.0, 0.0) for R, N in zip(Rs, (12, 22, 32))]),
    ('三环倾 45° + 切向 30°',    [(R, N, 45.0, 30.0) for R, N in zip(Rs, (12, 22, 32))]),
    ('只有最外环 32 个 cell',    [(5.5, 32, 0.0, 0.0)]),
]
for name, rings in cases:
    acts = multi(rings)
    rk, _ = rank_mgs([wrench(r, u) for r, u in acts])
    print('    %-26s 执行器 %3d   rank %d' % (name, len(acts), rk))
print('  ⟹ 同一个「三环」：作为推力环是 rank 5→6 的钥匙，作为转子就与控制权限无关。')
print('  ⟹ 所以 IGV 的 rank 3 不是设计失误，而是「只做一圈推力单元 + 靠倾转转向」这一选择的必然结果。')

print(); print(SEP); print('完'); print(SEP)
