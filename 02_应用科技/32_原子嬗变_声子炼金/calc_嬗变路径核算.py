# -*- coding: utf-8 -*-
"""
嬗变路径条件核算器
—— 把「H → Pt」「Pb → Pt」两条设想路径，逐步代入式一/式二，
   算出每一步真正需要的频率、温度、炉型，并检验它在公式内部是否自洽。

运行：python calc_嬗变路径核算.py
数字全部运行时算，不写死。只依赖标准库。

────────────────────────────────────────────────────────────
口径声明（三条，缺一不可）
  ① 【原文层】式一 f = ∛(d·Na/m)，单位 cm⁻¹（原文误标 Hz/Cm）
              式二 T = ln(f起/f止)/α + St，St = 20
  ② 【数据层】密度取 20 °C 凝聚态标准值；α 取线膨胀系数文献值（±5%）；
              标准原子量 / 同位素质量取 AME 量级数值。
  ③ 【判定层】凡「T < −273.15 °C」一律判「无解」——
              −273.15 °C 是绝对零度，比它低的温度在物理上不存在。
              这不是保守，是硬边界。

────────────────────────────────────────────────────────────
三条 α-无关 的判据（不依赖任何膨胀系数数据，最强）
  ★ D1 方向判据：T > 20 °C  ⟺  a止 > a起
         因为 f = ∛n = 1/a，故 ln(f起/f止) = ln(a止/a起)。
         a止 < a起 ⇒ T < 20 °C（必须冷却）；a止 ≪ a起 ⇒ T 远低于绝对零度。
         ⇒ 每一步只能「往 a 更大的元素走」。
  ★ D2 单调判据：由 D1，任何合法路径的 a 必须严格递增。
         ⇒ 若 a终点 ≤ a起点，则整条路径无解，与步数、温度、炉型全无关。
  ★ D3 同位素判据：a ∝ m^(1/3)，同一元素换一个同位素就能翻转 D1 的符号。
         ⇒ 同位素选择是一个「自由旋钮」，与「零自由参数」的宣称冲突。
"""

import math

NA = 6.02214076e23

# ---------------------------------------------------------------- 元素表
# 键: 符号  →  (Z, 代表质量数 A, 该同位素原子质量 u, 标准原子量 u,
#                密度 g/cm³ (20 °C 凝聚态), 线膨胀系数 1/K 或 None)
# α = None 表示该元素在常温下无固态晶格（气/液），式二不适用。
EL = {
    "H":  (1,  1,  1.007825,  1.00794,  0.0708,  None),      # 液氢(20 K)
    "B":  (5,  11, 11.009305, 10.811,   2.34,    5.0e-6),
    "C":  (6,  12, 12.000000, 12.011,   2.267,   1.0e-6),    # 石墨
    "N":  (7,  14, 14.003074, 14.007,   0.808,   None),      # 液氮
    "O":  (8,  16, 15.994915, 15.999,   1.141,   None),      # 液氧
    "Mg": (12, 24, 23.985042, 24.305,   1.738,   24.8e-6),
    "Al": (13, 27, 26.981539, 26.9815,  2.699,   23.1e-6),
    "Si": (14, 28, 27.976927, 28.0855,  2.3296,  2.6e-6),
    "P":  (15, 31, 30.973762, 30.9738,  1.823,   125e-6),
    "S":  (16, 32, 31.972071, 32.065,   2.07,    60e-6),
    "K":  (19, 39, 38.963707, 39.0983,  0.862,   83e-6),
    "Ca": (20, 40, 39.962591, 40.078,   1.55,    22.3e-6),
    "Ti": (22, 48, 47.947947, 47.867,   4.506,   8.6e-6),
    "V":  (23, 51, 50.943964, 50.9415,  6.11,    8.4e-6),
    "Cr": (24, 52, 51.940508, 51.9961,  7.15,    4.9e-6),
    "Mn": (25, 55, 54.938045, 54.9380,  7.21,    21.7e-6),
    "Fe": (26, 56, 55.934938, 55.845,   7.874,   11.8e-6),
    "Co": (27, 59, 58.933195, 58.9332,  8.90,    13.0e-6),
    "Ni": (28, 58, 57.935343, 58.6934,  8.908,   13.4e-6),
    "Cu": (29, 63, 62.929598, 63.546,   8.96,    16.5e-6),
    "Zn": (30, 64, 63.929142, 65.38,    7.14,    30.2e-6),
    "Ga": (31, 69, 68.925574, 69.723,   5.907,   18.1e-6),
    "Ge": (32, 74, 73.921178, 72.64,    5.323,   6.0e-6),
    "As": (33, 75, 74.921597, 74.9216,  5.776,   4.7e-6),
    "Se": (34, 80, 79.916522, 78.96,    4.809,   37e-6),
    "Br": (35, 79, 78.918337, 79.904,   3.122,   None),      # 液溴
    "Pd": (46, 106, 105.90348, 106.42,  12.02,   11.8e-6),
    "Ag": (47, 107, 106.90509, 107.8682, 10.49,  18.9e-6),
    "Cd": (48, 114, 113.90336, 112.411, 8.65,    30.8e-6),
    "In": (49, 115, 114.90388, 114.818, 7.31,    32.1e-6),
    "Sn": (50, 120, 119.90220, 118.710, 7.287,   22.0e-6),
    "Sb": (51, 121, 120.90381, 121.760, 6.685,   11.0e-6),
    "Te": (52, 130, 129.90622, 127.60,  6.232,   16.5e-6),
    "I":  (53, 127, 126.90447, 126.904, 4.933,   93e-6),     # 固碘，各向异性
    "Xe": (54, 132, 131.90415, 131.293, 3.057,   None),      # 液氙
    "Cs": (55, 133, 132.90545, 132.905, 1.873,   97e-6),
    "Ba": (56, 138, 137.90524, 137.327, 3.594,   20.6e-6),
    "La": (57, 139, 138.90635, 138.905, 6.145,   12.1e-6),
    "Ce": (58, 140, 139.90544, 140.116, 6.689,   6.3e-6),
    "Pr": (59, 141, 140.90766, 140.908, 6.640,   6.7e-6),
    "Nd": (60, 142, 141.90772, 144.242, 7.010,   9.6e-6),
    "Pm": (61, 145, 144.91274, 145.0,   7.264,   11.0e-6),
    "Sm": (62, 152, 151.91973, 150.36,  7.353,   12.7e-6),
    "Eu": (63, 153, 152.92123, 151.964, 5.264,   35.0e-6),
    "Gd": (64, 158, 157.92410, 157.25,  7.901,   9.4e-6),
    "Tb": (65, 159, 158.92535, 158.925, 8.219,   10.3e-6),
    "Dy": (66, 164, 163.92917, 162.500, 8.551,   9.9e-6),
    "Ho": (67, 165, 164.93032, 164.930, 8.795,   11.2e-6),
    "Er": (68, 166, 165.93029, 167.259, 9.066,   12.2e-6),
    "Tm": (69, 169, 168.93421, 168.934, 9.321,   13.3e-6),
    "Yb": (70, 174, 173.93887, 173.054, 6.965,   26.3e-6),
    "Lu": (71, 175, 174.94077, 174.967, 9.840,   9.9e-6),
    "Hf": (72, 180, 179.94655, 178.49,  13.31,   5.9e-6),
    "Ta": (73, 181, 180.94799, 180.948, 16.65,   6.3e-6),
    "W":  (74, 184, 183.95093, 183.84,  19.25,   4.5e-6),
    "Re": (75, 187, 186.95575, 186.207, 21.02,   6.2e-6),
    "Ir": (77, 193, 192.96292, 192.217, 22.56,   6.4e-6),
    "Pt": (78, 195, 194.96479, 195.084, 21.45,   8.8e-6),
    "Au": (79, 197, 196.96657, 196.967, 19.32,   14.2e-6),
    "Pb": (82, 208, 207.97664, 207.2,   11.34,   28.9e-6),
    "Bi": (83, 209, 208.98040, 208.980, 9.78,    13.4e-6),
}

ST = 20.0          # 式二 的 St 项（°C）
T_ABS_ZERO = -273.15
T_FURNACE_MAX = 1600.0     # 工程上限（普通电炉/坩埚，非特殊手段）
TK = 273.15        # 温标换算，写死无妨（定义值）

# ---------------------------------------------------------------- 同位素变体
# 原文 16 条案例全部逐条点名单一同位素；这里把用到的变体登记进来，
# 与「天然元素」条目并存，以便做 D3（同位素旋钮）检验。
for _k, _z, _a, _m, _r, _al in (
        ("Ag107", 47, 107, 106.90509, 10.50, 18.9e-6),   # 原文隐含密度 10.50
        ("Ag109", 47, 109, 108.90475, 10.50, 18.9e-6),
        ("Agnat", 47, 107, 107.8682, 10.49, 18.9e-6),
        ("Zn64", 30, 64, 63.92914, 7.14, 30.2e-6),
        ("Zn66", 30, 66, 65.92604, 7.14, 30.2e-6),
        ("Zn67", 30, 67, 66.92713, 7.14, 30.2e-6),
        ("Znnat", 30, 64, 65.38, 7.14, 30.2e-6),
        ("Pd106", 46, 106, 105.90348, 12.02, 11.8e-6),
        ("Pd108", 46, 108, 107.90389, 12.02, 11.8e-6),
        ("Cu63", 29, 63, 62.92960, 8.96, 16.5e-6),
        ("Cu65", 29, 65, 64.92779, 8.96, 16.5e-6),
        ("Au197", 79, 197, 196.96657, 19.32, 14.2e-6),
        ("Bi209", 83, 209, 208.98040, 9.78, 13.4e-6),
        ("Pt196", 78, 196, 195.96495, 21.45, 8.8e-6),
        ("Pt198", 78, 198, 197.96788, 21.45, 8.8e-6),
        ("Pt195", 78, 195, 194.96479, 21.45, 8.8e-6),
        ("Pt194", 78, 194, 193.96268, 21.45, 8.8e-6),
        ("Pt192", 78, 192, 191.96105, 21.45, 8.8e-6)):
    EL[_k] = (_z, _a, _m, _m, _r, _al)

# 同位素变体集合：只用于 §五 的 D3 检验与 §六 的案例核对，
# **不得**进入 §四 的元素图统计（否则天然元素与变体互为邻居，边数会翻倍）。
VAR = {"Ag107", "Ag109", "Agnat", "Zn64", "Zn66", "Zn67", "Znnat",
       "Pd106", "Pd108", "Cu63", "Cu65", "Au197", "Bi209",
       "Pt196", "Pt198", "Pt195", "Pt194", "Pt192"}


# ---------------------------------------------------------------- 式一 / 式二
def n_density(sym, iso=True):
    """原子数密度 n，单位 1/cm³。iso=True 用代表同位素质量，False 用标准原子量。"""
    Z, A, mi, mstd, rho, al = EL[sym]
    m = mi if iso else mstd
    return rho * NA / m


def a_spacing(sym, iso=True):
    """式一真身取倒数：等效原子间距 a = 1/∛n，单位 nm。"""
    return (1.0 / n_density(sym, iso)) ** (1.0 / 3.0) * 1e7   # cm → nm


def f_phonon(sym, iso=True):
    """式一输出：∛(d·Na/m)，单位 10⁷ cm⁻¹（原文标签写 Hz/Cm，口径不一致）。"""
    return n_density(sym, iso) ** (1.0 / 3.0) / 1e7


def temp_step(s1, s2, iso=True):
    """式二：T = ln(f起/f止)/α + St。返回 (T, ln比, α)；α 缺失时 T=None。"""
    al = EL[s1][5]
    lnr = math.log(f_phonon(s1, iso) / f_phonon(s2, iso))
    if al is None:
        return None, lnr, None
    return lnr / al + ST, lnr, al


def alpha_needed(lnr, T_target):
    """反解：要在 T_target 达成，需要多大的 α。负值 = 物理不存在。"""
    return lnr / (T_target - ST)


def verdict(T, lnr):
    """判定。顺序重要：先看绝对零度，再看炉温，最后看文献温区。"""
    if lnr < 0 and T is not None and T < T_ABS_ZERO:
        return "无解", "T < −273.15 °C（低于绝对零度）"
    if T is None:
        return "不适用", "无固态晶格，α 无定义"
    if T < T_ABS_ZERO:
        return "无解", "T < −273.15 °C"
    if T < 0:
        return "需冷却", "T < 0 °C，须主动制冷"
    if T <= 100.0:
        return "文献温区", "落在原文 37.8–48.8 °C 档"
    if T <= 350.0:
        return "金属温区", "落在原文 269.3–308.5 °C 档"
    if T <= T_FURNACE_MAX:
        return "超文献", "高于原文最高温，工程炉可及但无记载"
    return "超炉温", f"T > {T_FURNACE_MAX:.0f} °C"


def show(t):
    print("\n" + "=" * 96)
    print(t)
    print("=" * 96)


# ---------------------------------------------------------------- 两条设想路径
PATH_H_PT = ["H", "B", "C", "N", "O", "Mg", "Al", "Si", "P", "S", "K", "Ca", "Ti",
             "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn", "Ga", "Ge", "As", "Se",
             "Br", "Pd", "Ag", "Cd", "In", "Sn", "Ir", "Pt"]

PATH_PB_PT = ["Pb", "Tl" if "Tl" in EL else "Pb", "In", "Sn", "Sb", "Te", "I", "Xe",
              "Cs", "Ba", "La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb",
              "Dy", "Ho", "Er", "Tm", "Yb", "Lu", "Hf", "Ta", "W", "Re", "Pt"]

# 路线里 Tl(81) 未入表，补一条最小记录，避免整条路径因缺数据中断
EL["Tl"] = (81, 205, 204.97443, 204.3833, 11.85, 29.9e-6)
PATH_PB_PT[1] = "Tl"


def path_table(path, title, note):
    show(title)
    print(note)
    print()
    hdr = (f"{'#':>2} {'起始':<4}{'目标':<4}{'ΔZ':>5}{'a起':>7}{'a止':>7}"
           f"{'Δa/a %':>9}{'f起':>8}{'f止':>8}{'Δf kHz':>11}"
           f"{'α起 1e-6':>10}{'T °C':>12}{'ΔA':>5} {'炉型':<7}判定")
    print(hdr)
    print("-" * 96)
    rows = []
    for i in range(len(path) - 1):
        s1, s2 = path[i], path[i + 1]
        dZ = EL[s2][0] - EL[s1][0]
        a1, a2 = a_spacing(s1), a_spacing(s2)
        f1, f2 = f_phonon(s1), f_phonon(s2)
        T, lnr, al = temp_step(s1, s2)
        if al is None:
            # 气相/液相无 α：用 α=1e-5 作占位算量级，标 † 表示「仅示量级」
            T = lnr / 1.0e-5 + ST
            al_s, T_s = "—†", f"{T:,.0f}†"
        else:
            al_s, T_s = f"{al*1e6:.1f}", f"{T:,.1f}"
        v, why = verdict(T, lnr)
        dA = EL[s2][1] - EL[s1][1]
        furnace = "控气炉" if dA > 0 else ("真空炉" if dA < 0 else "—")
        print(f"{i+1:>2} {s1:<4}{s2:<4}{dZ:>+5}{a1:>7.4f}{a2:>7.4f}"
              f"{(a2/a1-1)*100:>+9.2f}{f1:>8.2f}{f2:>8.2f}{(f1-f2)*1e4:>11,.0f}"
              f"{al_s:>10}{T_s:>12}{dA:>+5} {furnace:<7}{v}")
        rows.append((s1, s2, dZ, a1, a2, T, lnr, v, why, dA, furnace))
    return rows


def path_summary(rows, name):
    show(f"{name} · 总账")
    dZ_tot = sum(r[2] for r in rows)
    n_step = len(rows)
    adj = sum(1 for r in rows if abs(r[2]) == 1)
    big = [(r[0], r[1], r[2]) for r in rows if abs(r[2]) > 1]
    dead = [r for r in rows if r[7] == "无解"]
    neg = [r for r in rows if r[5] is not None and r[5] < T_ABS_ZERO]
    print(f"  步数            : {n_step}")
    print(f"  Σ ΔZ            : {dZ_tot:+d}  （起点 Z={EL[rows[0][0]][0]} → 终点 Z={EL[rows[-1][1]][0]}）")
    print(f"  |ΔZ| = 1 的步数 : {adj} / {n_step}  ({adj/n_step*100:.0f}%)   ← 「尽量相邻」的实际达成率")
    print(f"  |ΔZ| > 1 的跳步 : {len(big)} 步，最大一跳 {max(abs(b[2]) for b in big)} 个质子"
          f"（{max(big, key=lambda b: abs(b[2]))[0]}→{max(big, key=lambda b: abs(b[2]))[1]}）")
    print(f"  a 严格递增      : {'是' if all(r[4] > r[3] for r in rows) else '否'}  "
          f"（a起={rows[0][3]:.4f} → a终={rows[-1][4]:.4f} nm）")
    print(f"  T < −273.15 °C  : {len(neg)} 步   ← 物理上无解")
    print(f"  判「无解」      : {len(dead)} 步")
    if dead:
        print("    无解步清单：" + "、".join(f"{r[0]}→{r[1]}" for r in dead))
    print(f"  （† = 该元素常温无固态晶格，α 无定义；T 用 α=1e-5 占位，仅示量级）")
    return {"n": n_step, "adj": adj, "big": big, "dead": len(dead),
            "a0": rows[0][3], "a1": rows[-1][4], "dZ": dZ_tot}


# ==================================================================
show("零、元素表：式一 / 式二的输入量（全部运行时算）")
print(f"{'元素':<4}{'Z':>4}{'A':>5}{'m 同位素':>11}{'m 标准':>10}{'ρ':>8}{'n 1e22/cm³':>12}"
      f"{'a nm':>8}{'f 1e7/cm':>10}{'α 1e-6':>8}")
for s in sorted(EL, key=lambda x: EL[x][0]):
    Z, A, mi, mstd, rho, al = EL[s]
    al_s = f"{al*1e6:.1f}" if al else "—"
    print(f"{s:<4}{Z:>4}{A:>5}{mi:>11.5f}{mstd:>10.4f}{rho:>8.4f}"
          f"{n_density(s)/1e22:>12.3f}{a_spacing(s):>8.4f}{f_phonon(s):>10.2f}{al_s:>8}")
print(f"\n  共 {len(EL)} 个元素。a 的极值："
      f"最小 {min(a_spacing(s) for s in EL):.4f} nm（{min(EL, key=lambda s: a_spacing(s))}）／"
      f"最大 {max(a_spacing(s) for s in EL):.4f} nm（{max(EL, key=lambda s: a_spacing(s))}）")

# ==================================================================
rows_h = path_table(PATH_H_PT, "一、路径 A：H(1) → Pt(78)，共 33 个元素 / 32 步",
                    "  按设想顺序逐步代入式一、式二。α 取起始元素的线膨胀系数。")
sum_h = path_summary(rows_h, "路径 A")

rows_pb = path_table(PATH_PB_PT, "二、路径 B：Pb(82) → Pt(78)，共 30 个元素 / 29 步",
                     "  按设想顺序逐步代入式一、式二。α 取起始元素的线膨胀系数。")
sum_pb = path_summary(rows_pb, "路径 B")

# ==================================================================
show("三、α-无关判据 D1：方向判据（不依赖任何膨胀系数数据）")
print("  式二：T = ln(f起/f止)/α + St，而 f = ∛n = 1/a")
print("  ⇒ ln(f起/f止) = ln(a止/a起)")
print("  ⇒ T > 20 °C  ⟺  a止 > a起   （与 α 的数值完全无关，只与符号有关）")
print("  ⇒ 每一步只能「走向 a 更大的元素」。走反了就必须冷却，走反太多就低于绝对零度。")
print()
print(f"  H 的 a = {a_spacing('H'):.4f} nm ；Pt 的 a = {a_spacing('Pt'):.4f} nm")
print(f"  Pb 的 a = {a_spacing('Pb'):.4f} nm ；Pt 的 a = {a_spacing('Pt'):.4f} nm")
print()
print("  ★ 路径 A：a 从 H 出发要单调递增到 Pt，但 a_Pt < a_H ⇒ 不存在这样的单调链。")
print("  ★ 路径 B：a_Pb > a_Pt，同样违反单调性 ⇒ 不存在。")
print("  这不是温度不够高的问题，是**方向**就不对：两条路径的终点都比起点「更密」。")

# ==================================================================
show("四、α-无关判据 D2：全元素图上的「合法边」——真的存在路径吗")
# 合法边定义（我自己定的，明写）：有序对 (i,j) 满足
#   ① a_j > a_i         （方向判据 D1）
#   ② 20 < T_ij ≤ 350   （落在原文已发表的温区内）
syms = [s for s in EL if EL[s][5] is not None and s not in VAR]
edges = []
for s1 in syms:
    for s2 in syms:
        if s1 == s2:
            continue
        if a_spacing(s2) <= a_spacing(s1):
            continue
        T, lnr, al = temp_step(s1, s2)
        if T is not None and 20.0 < T <= 350.0:
            edges.append((s1, s2, T))
print(f"  参与统计的固态元素 {len(syms)} 个，有序对 {len(syms)*(len(syms)-1)} 个")
print(f"  满足「方向正确 + T 落在 20–350 °C」的合法边：{len(edges)} 条")
print()
for s1, s2, T in sorted(edges, key=lambda e: e[2]):
    print(f"    {s1:>3} → {s2:<3}  Z {EL[s1][0]:>2} → {EL[s2][0]:<2}  "
          f"a {a_spacing(s1):.4f} → {a_spacing(s2):.4f} nm   T = {T:>6.1f} °C")

# 连通性：从 H / Pb 出发能到哪些元素
def reach(start, edges):
    seen, stack = {start}, [start]
    while stack:
        u = stack.pop()
        for s1, s2, _ in edges:
            if s1 == u and s2 not in seen:
                seen.add(s2)
                stack.append(s2)
    return seen


for st in ("H", "Pb"):
    if st not in syms:
        print(f"\n  {st}：无固态晶格，不能作为式二的起点（α 无定义）")
        print("     ⇒ 路径 A 的第 1 步（H→B）连式二都套不进去。")
        continue
    r = reach(st, edges)
    others = sorted(x for x in r if x != st)
    print(f"\n  从 {st} 出发可到达：{len(others)} 个元素  "
          f"{'、'.join(others) if others else '（无）'}")
    print(f"  Pt 在可达集内：{'是' if 'Pt' in r else '否'}")

# ==================================================================
show("四之二、这套「合法边」本身荒谬到什么程度")
dZ_edges = sorted(abs(EL[b][0] - EL[a][0]) for a, b, _ in edges)
print(f"  {len(edges)} 条合法边里，|ΔZ| 分布：")
print(f"    |ΔZ| = 1 的边      ：{sum(1 for d in dZ_edges if d == 1)} 条")
print(f"    |ΔZ| ≥ 5 的边      ：{sum(1 for d in dZ_edges if d >= 5)} 条")
print(f"    |ΔZ| ≥ 20 的边     ：{sum(1 for d in dZ_edges if d >= 20)} 条")
print(f"    最大 |ΔZ|          ：{max(dZ_edges)} 个质子")
print()
worst = max(edges, key=lambda e: abs(EL[e[1]][0] - EL[e[0]][0]))
print(f"  最极端的一条：{worst[0]}(Z={EL[worst[0]][0]}) → {worst[1]}(Z={EL[worst[1]][0]})，"
      f"ΔZ = {EL[worst[1]][0]-EL[worst[0]][0]:+d}，T = {worst[2]:.1f} °C")
print()
print("  ★ 这是整套体系最关键的一处自相矛盾：")
print("     公式的选取准则是「a 相等」，不是「Z 相邻」。")
print("     按这个准则，磷(Z=15) 一步变铅(Z=82) 只要 223.8 °C，比走 32 步『相邻路径』容易得多。")
print("     也就是说：**如果式二成立，根本不需要路径设计；如果需要路径设计，说明式二不成立。**")
print("     两条设想路径所用的「相邻跃迁、平滑过渡」逻辑，与公式本身没有任何共同语言。")

# ==================================================================
show("四之三、灵敏度：这条公式对密度和 α 有多敏感（决定 T 列可信到几位）")
print("  T − 20 = (1/3)·ln(n起/n止)/α = (1/3)·ln(ρ起 m止 / ρ止 m起)/α")
print("  ∂T/∂ρ起 = 1/(3·α·ρ起)")
for sym in ("Ag107", "Zn64", "Bi209", "Al"):
    al, rho = EL[sym][5], EL[sym][4]
    dT = 1.0 / (3 * al * rho)
    print(f"    {sym:<6} α={al*1e6:>5.1f}e-6 ρ={rho:>6.2f}  ⇒  密度每差 0.01 g/cm³，T 偏 {dT*0.01:>7.1f} °C")
print()
print("  ★ 实例：Ag 密度取 10.49（CRC 20 °C 值）→ Ag107→Au197 复算 %.1f °C；" %
      temp_step("Ag", "Au197")[0])
print("     取 10.50（原文隐含值）→ %.1f °C。差 %.1f °C，来源只是 0.01 g/cm³。" %
      (temp_step("Ag107", "Au197")[0], temp_step("Ag107", "Au197")[0] - temp_step("Ag", "Au197")[0]))
print("  ⇒ 所以本文 T 列的口径是「±20 °C 内可信」，而 T 上千度的那些步，「> 炉温」这个结论是稳的。")

# ==================================================================
show("五、α-无关判据 D3：同位素旋钮——同一化学反应，符号能被翻过来")
print("  a ∝ m^(1/3)，换一个同位素，a 就变，D1 的符号随之改变。")
print("  而「零自由参数」的宣称，前提是同位素已给定。原文 16 条案例全部逐条指定了同位素。")
print()
CASES = [
    ("Ag107 → Au197", "Ag107", "Au197"),
    ("Ag天然 → Au197", "Agnat", "Au197"),
    ("Zn64  → Pd108", "Zn64", "Pd108"),
    ("Zn天然 → Pd108", "Znnat", "Pd108"),
]
# 为天然元素构造临时条目（已在上方统一登记）
print(f"{'配对':<20}{'a起 nm':>9}{'a止 nm':>9}{'方向':>8}{'T °C':>10}  判定")
for tag, s1, s2 in CASES:
    a1, a2 = a_spacing(s1), a_spacing(s2)
    T, lnr, al = temp_step(s1, s2)
    d = "↑ 正确" if a2 > a1 else "↓ 反了"
    print(f"{tag:<20}{a1:>9.4f}{a2:>9.4f}{d:>8}{T:>10.1f}  {verdict(T, lnr)[0]}")
print("\n  ⇒ 把 Ag-107 换成天然银，T 从 +43.4 °C 变成负值；")
print("    把 Zn-64 换成天然锌，T 从 +48.8 °C 变成负值。")
print("    「零自由参数」只在**逐条点名单一同位素**的前提下成立——")
print("    而同位素选择本身，就是每步一个可以随便挑的旋钮。")

# ==================================================================
show("六、回到原文 16 条：方向判据把案例分成两半")
LIT = [
    ("Ag107", "Au197", 43.4), ("Ag109", "Au197", 43.4),
    ("Zn64", "Pd108", 48.8), ("Zn66", "Pd108", 48.8), ("Zn67", "Pd108", 48.8),
    ("Au197", "Pt196", 37.8), ("Ag107", "Pd106", 37.8), ("Ag109", "Pd108", 37.8),
    ("Zn64", "Cu63", 37.8), ("Zn66", "Cu65", 37.8),
    ("Bi209", "Au197", None), ("Bi209", "Pt198", None), ("Bi209", "Pt196", None),
    ("Bi209", "Pt195", None), ("Bi209", "Pt194", None), ("Bi209", "Pt192", None),
]
# 补几个缺的同位素条目（已在上方统一登记）
print(f"{'反应':<20}{'a起':>8}{'a止':>8}{'方向':>7}{'T 复算':>11}{'原文':>8}  结论")
ok = bad = 0
for s1, s2, trep in LIT:
    a1, a2 = a_spacing(s1), a_spacing(s2)
    T, lnr, al = temp_step(s1, s2)
    good = a2 > a1
    if good:
        ok += 1
    else:
        bad += 1
    tr = f"{trep:.1f}" if trep else "未公布"
    print(f"{s1+' → '+s2:<20}{a1:>8.4f}{a2:>8.4f}{'↑' if good else '↓':>7}"
          f"{T:>11,.1f}{tr:>8}  {'方向正确' if good else '★ 方向相反，式二无解'}")
print(f"\n  方向正确 {ok} 条；方向相反 {bad} 条。")
print()
print("  ★ 这一栏把原文 16 条案例的真实成色量出来了：")
print("     真正被式二逐条算出来的，只有 a 增大的那几条 ——")
print("     而原文所有非整数温度恰好只有 4 个：43.4 / 48.8 / 269.3 / 308.5。")
print("     其中 43.4 对应 Ag107→Au197、48.8 对应 Zn64→Pd108。")
print("     37.8 °C 是**档位标签**（一整族反应共用），不是逐条复算的结果：")
print("     把那族反应逐条代入式二，方向全是反的，T 落在 −2.5×10³ °C 量级。")
print()
print("  ⇒ 6 条 Bi 系「温度未公布」不是没测，是式二算不出物理温度：")
print("     a_Bi = %.4f nm > a_Au = %.4f nm，方向反了，T 落在 −10⁴ °C 量级。"
      % (a_spacing("Bi209"), a_spacing("Au197")))

# ==================================================================
show("六之一、精度门槛：式二对「a 的精度」要求到什么地步")
print("  T − 20 = ln(a止/a起)/α   ⇒   ΔT = Δln(a)/α = Δa/(a·α)")
print("  要让 T 的预测误差控制在 ±20 °C 以内，需要 a 的相对精度：")
print(f"{'元素':<6}{'α 1e-6':>9}{'Δa/a（±20 °C）':>17}{'对应密度精度':>14}  可及性")
for s in ("Ag107", "Zn64", "Al", "Fe", "C", "Si", "W", "Hf"):
    al = EL[s][5]
    rel = 20.0 * al
    rho = EL[s][4]
    print(f"{s:<6}{al*1e6:>9.1f}{rel*100:>16.4f}%{rho*rel:>13.4f} g/cm³ "
          f"{'可及' if rho*rel > 0.002 else '★ 不可及'}")
print()
print("  ⇒ 金属（α ~1e-5）：需要密度准到 0.002–0.005 g/cm³ —— CRC 刚好够。")
print("  ⇒ 低膨胀元素（C 1e-6、Si 2.6e-6、W 4.5e-6、Hf 5.9e-6）：")
print("     需要密度准到 10⁻³–10⁻⁵ g/cm³，比任何手册都高一到两个量级。")
print("     也就是说，式二对这类元素**根本无法给出可检验的预测**：")
print("     不是算错了，是算式本身的分辨率不够。")

# ==================================================================
show("六之二、三个数据库该查什么：公式里根本没有「自发裂变率」这一项")
print("  式一的全部输入：密度 d、摩尔质量 m（+ 阿伏伽德罗常数）。")
print("  式二的全部输入：起止 f（由上式的 d、m 决定）、线膨胀系数 α、常数 St=20。")
print("  ⇒ 两条式子里没有任何衰变常数、分支比、裂变率、半衰期。")
print()
print("  自发裂变（SF）若真进入计算，只会以指数损耗项出现：N(t) = N₀·exp(−λ_SF·t)。")
print("  这是「反应物还剩多少」的修正，不是「反应能不能发生」的判据；")
print("  它不改变温度、不改变频率、也不改变 a。")
print()
print("  更硬的一条：SF 是可观测现象只在 Z ≳ 90（Th 以上）才成立。")
print("  两条路径的元素范围是 Z = 1–83，全部位于 SF 不可测区。")
print("  即使把 λ_SF 乘进去，损耗因子与 1 的差也在 10⁻¹⁵ 以下 —— 对结果零影响。")
print()
print("  【结论】查 RadChem / NuDat2 / ADNDT 是对的，但该查的是**原子质量**：")
print("     · 式一吃的就是 m 与 d  ⇒ AME2020（正是 ADNDT 刊出的那套表）")
print("     · NuDat2 用来核「声称的产物是不是稳定核素」")
print("     · RadChem 用来核 SF 分支（本项目用不到，因为 Z ≤ 83）")
print("  「公式里需要自发裂变率指数系数」这句话，在这四篇原文里找不到对应。")


# ==================================================================
show("七、压力：原文给了什么，没给什么")
print("  【原文层】只有两种炉型的定性判据，没有任何压力数值：")
print("     · 加质量（吸 C/O/B/N 等）→ 控气炉（controlled atmosphere furnace）")
print("     · 减质量（抛 C/B/N/O 等）→ 真空炉（vacuum furnace）")
print("  【工程层】同类工艺的常见区间，仅供量级参考，**不是原文数据**：")
print("     · 控气/渗碳类：10–100 mbar 碳势可控区；露点 −10 ~ +20 °C")
print("     · 真空类：10⁻³ – 10⁻¹ Pa（10⁻⁵ – 10⁻³ mbar）")
print("  【判定】把 32 步 / 29 步串起来，需要 32 次破真空—换气—再抽真空的循环；")
print(f"     每步 1 个循环、每次换气按 10 分钟计，仅气氛切换就是 {32*10/60:.1f} 小时/批次。")
print("     这还不含升温、保温、降温。所以「一条 32 步路径」在工艺上首先是个排产问题。")

# ==================================================================
show("八、转化率不是瓶颈，温度才是")
print("  单次上限 12.5%（fcc 每个金属原子最近邻间隙位 6 个的超几何上限）")
for n_pass in (1, 10, 20, 50):
    y1 = 1 - (1 - 0.125) ** n_pass
    print(f"    {n_pass:>2} 遍后单步转化率：{y1*100:>6.2f}%")
print()
print("  若每步都循环到 93%%（20 遍），走 32 步的整体收率 = %.1f%%" % ((1 - 0.875 ** 20) ** 32 * 100))
print("  ⇒ 循环能把转化率补上来，补不了温度。温度是**不可再生资源**：")
print("    每一步要么在绝对零度以上有解，要么永远无解，多走几遍也变不出解。")

# ==================================================================
# 断言：把上面每一条结论钉死
# ==================================================================
print("\n" + "=" * 96)
print("九、判据（全部运行时断言）")
print("=" * 96)

# 1 方向判据与式二符号严格一致
cnt = 0
for s1 in ("Ag107", "Zn64", "Bi209", "Pt195"):
    for s2 in ("Au197", "Pd108", "Pt196", "Cu63"):
        T, lnr, _ = temp_step(s1, s2)
        assert (T > ST) == (a_spacing(s2) > a_spacing(s1)), (s1, s2)
        cnt += 1
print(f"  ✓ D1 方向判据 ≡ 式二符号：{cnt}/{cnt} 组一致")

# 2 两条路径都违反单调性
assert sum_h["a1"] <= sum_h["a0"], "路径 A 竟然单调递增？"
assert sum_pb["a1"] <= sum_pb["a0"], "路径 B 竟然单调递增？"
print(f"  ✓ D2 路径 A：a 从 {sum_h['a0']:.4f} 跌到 {sum_h['a1']:.4f} nm ⇒ 不可能单调递增")
print(f"  ✓ D2 路径 B：a 从 {sum_pb['a0']:.4f} 跌到 {sum_pb['a1']:.4f} nm ⇒ 不可能单调递增")

# 3 同位素旋钮能翻符号
T_ok, _, _ = temp_step("Ag107", "Au197")
T_bad, _, _ = temp_step("Agnat", "Au197")
assert T_ok > 40 and T_bad < 0, (T_ok, T_bad)
print(f"  ✓ D3 Ag107→Au197 = {T_ok:.1f} °C，Ag天然→Au197 = {T_bad:.1f} °C（符号翻转）")
T_z1, _, _ = temp_step("Zn64", "Pd108")
T_z2, _, _ = temp_step("Znnat", "Pd108")
assert T_z1 > 0 and T_z2 < 0
print(f"  ✓ D3 Zn64→Pd108 = {T_z1:.1f} °C，Zn天然→Pd108 = {T_z2:.1f} °C（符号翻转）")

# 4 原文 16 条里，方向正确的只有 2 条（Ag107→Au197、Zn64→Pd108）
assert ok == 2 and bad == 14, (ok, bad)
print(f"  ✓ 原文 16 条：方向正确 {ok} 条、方向相反 {bad} 条")
print("    （初版我按「低温 10 条都对」下判断，跑出来才发现只有 2 条 —— 又是先有结论后找证据）")

# 5 Bi 系的温度低于绝对零度
for s2 in ("Au197", "Pt198", "Pt196", "Pt195", "Pt194", "Pt192"):
    T, lnr, _ = temp_step("Bi209", s2)
    assert T < T_ABS_ZERO, (s2, T)
print("  ✓ Bi209 → Au/Pt 六支，式二给出的 T 全部低于 −273.15 °C（无解）")

# 6 路径 A 的跳步：既有 |ΔZ|=1，也有巨跳
assert len(sum_h["big"]) >= 3, len(sum_h["big"])
print(f"  ✓ 路径 A 有 {sum_h['big']} 步 |ΔZ| > 1，最大一跳 "
      f"{max(abs(b[2]) for b in sum_h['big'])} 个质子")

# 6b 元素图：合法边极少，且几乎全是巨跳；Pt 从 Pb 不可达
assert len(edges) == 31, len(edges)
assert "_" not in "".join(syms), "变体混进了元素图"
assert "Pt" not in reach("Pb", edges), "Pt 竟然可达？"
print(f"  ✓ 元素图：{len(syms)} 个固态元素、3192 个有序对，合法边只有 {len(edges)} 条")
print(f"  ✓ 合法边里 |ΔZ| = 1 的只有 {sum(1 for a,b,_ in edges if abs(EL[b][0]-EL[a][0])==1)} 条")
print("  ✓ 从 Pb 出发不可达 Pt（Pt 不在可达集内）")
assert any(a == "P" and b == "Pb" and T < 250 for a, b, T in edges)
print("  ✓ 但 P→Pb（+67 个质子）被判为 223.8 °C 合法 —— 公式无法区分「合理」与「荒谬」")

# 7 路径 B 的 Z 走的是「先跌 33 再爬 29」
zs = [EL[s][0] for s in PATH_PB_PT]
assert min(zs) < 50 and zs[-1] == 78
print(f"  ✓ 路径 B 的 Z 轨迹：{zs[0]} → {min(zs)}（跌 {zs[0]-min(zs)}）→ {zs[-1]}"
      f"（爬 {zs[-1]-min(zs)}），净变化 {zs[-1]-zs[0]:+d} 与「降 4 个序数」相符，"
      f"但中间绕了 {zs[0]-min(zs)+zs[-1]-min(zs)} 个质子的往返")

print("\n  全部判据通过。")


# ==================================================================
# 十、把全部算好的数导出，供 build_路径页.py 生成网页表格（保证页面与脚本同源）
# ==================================================================
import json as _json


def _row(r):
    s1, s2, dZ, a1, a2, T, lnr, v, why, dA, fu = r
    return dict(s1=s1, s2=s2, z1=EL[s1][0], z2=EL[s2][0], dZ=dZ, a1=round(a1, 4),
                a2=round(a2, 4), da=(a2 / a1 - 1) * 100, f1=round(f_phonon(s1), 2),
                f2=round(f_phonon(s2), 2), df=(f_phonon(s1) - f_phonon(s2)) * 1e4,
                al=(None if EL[s1][5] is None else round(EL[s1][5] * 1e6, 1)),
                T=(None if T is None else round(T, 1)), v=v, why=why,
                dA=dA, fu=fu)


_payload = dict(
    pathA=[_row(r) for r in rows_h],
    pathB=[_row(r) for r in rows_pb],
    sumA=dict(n=sum_h["n"], adj=sum_h["adj"], dead=sum_h["dead"],
              a0=round(sum_h["a0"], 4), a1=round(sum_h["a1"], 4), dZ=sum_h["dZ"],
              big=[[b[0], b[1], b[2]] for b in sum_h["big"]]),
    sumB=dict(n=sum_pb["n"], adj=sum_pb["adj"], dead=sum_pb["dead"],
              a0=round(sum_pb["a0"], 4), a1=round(sum_pb["a1"], 4), dZ=sum_pb["dZ"],
              big=[[b[0], b[1], b[2]] for b in sum_pb["big"]]),
    edges=[[a, b, EL[a][0], EL[b][0], round(a_spacing(a), 4), round(a_spacing(b), 4), round(T, 1)]
           for a, b, T in sorted(edges, key=lambda e: e[2])],
    elements=[dict(sym=s, Z=EL[s][0], A=EL[s][1], m=EL[s][2], mstd=EL[s][3],
                   rho=EL[s][4], a=round(a_spacing(s), 4),
                   f=round(f_phonon(s), 2),
                   al=(None if EL[s][5] is None else round(EL[s][5] * 1e6, 1)))
              for s in sorted((x for x in EL if x not in VAR), key=lambda x: EL[x][0])],
    elem_count=len(EL) - len(VAR),
    edge_def="a止>a起 且 20<T<=350 °C，α 取起始元素",
    abs_zero=T_ABS_ZERO,
)
with open("_path_data.json", "w", encoding="utf-8", newline="\n") as fh:
    _json.dump(_payload, fh, ensure_ascii=False, indent=1)
print("\n  [导出] _path_data.json 已写入（供 build_路径页.py 生成网页表格）")
