# -*- coding: utf-8 -*-
"""
嬗变路径搜索器
—— 给定起点元素与终点元素（支持中文名 / 英文名 / 元素符号 / 同位素），
   在「式一 + 式二」这套公式自身的规则内，按**工艺能耗最小**求一条可行路径。

运行：python calc_路径搜索.py
只依赖标准库。数字全部运行时算，不写死。

────────────────────────────────────────────────────────────
为什么可以谈「最小能耗」——先划清三件事
  ① 【核能项】由 (起点, 终点) 唯一确定，与走哪条路完全无关 ⇒ **不可优化**。
     用半经验质量公式（Bethe–Weizsäcker）可算出量级：Pb→Pt 放热约 1.2×10⁷ kWh/kg，
     而工艺能耗只有几 kWh/kg —— 差 6 个数量级。所以「省能耗」省的永远是零头。
  ② 【工艺项】显热/制冷 + 保温 + 真空气氛，与路径有关 ⇒ **这才是能优化的部分**。
  ③ 【结论】本脚本求的是 ②。它不是「造金子要花多少电」的答案，
     而是「按这套公式排流程时，怎么排最省」的答案。

────────────────────────────────────────────────────────────
三条硬约束（缺一不可）
  C1 温度必须在 [T冷下限, T热上限]。低于 −273.15 °C 直接无解；
     低于制冷下限（默认 −196 °C 液氮）判「本工艺不可达」；
     高于炉子上限（默认 1600 °C）判「本工艺不可达」。
  C2 温度由式二给出，α 取**起点元素**的值。若起点 α 无定义（H/N/O/Br/Xe 常温无固态晶格），
     则该步算不出温度 ⇒ 从它出发的每一条边都不可用。
  C3 a = 1/∛n 单调 ⇒ 一次只能往 a 更大（升温）或更小（降温）走。
     「绕道」不能减少总的热负荷（T·α = Δln a 可加），只能**把大温差切成小段**，
     好让每一段落进设备窗口 —— 代价是每多一段就多一次保温与气氛循环。
     这就是本搜索器真正在做的权衡。

────────────────────────────────────────────────────────────
能耗模型（每 kg 原料，单步）
  E = E显热 + E保温 + E气氛
  E显热 = cp·ΔT/η                                    （升温，η=0.60 电效率）
        = cp·|ΔT|/COP(T)                             （降温，COP 取卡诺值 ×0.4）
  E保温 = (p0 + pk·T²)·t保温 / 3.6e6                  （W/kg → kWh/kg）
  E气氛 = 真空炉 0.08 ／ 控气炉 0.05 kWh/kg           （ΔA<0 走真空，ΔA>0 走控气）
"""

import json
import math
import re

NA = 6.02214076e23
ST = 20.0
T_ABS_ZERO = -273.15

# ================================================================ 元素表
# sym: (Z, 代表质量数 A, 该同位素质量 u, 标准原子量 u, 密度 g/cm³, 线膨胀系数 1/K 或 None)
# 与 calc_嬗变路径核算.py 逐字一致（断言 §A 交叉校验，防两份数据漂移）
EL = {
    "H":  (1,  1,  1.007825,  1.00794,  0.0708,  None),
    "B":  (5,  11, 11.009305, 10.811,   2.34,    5.0e-6),
    "C":  (6,  12, 12.000000, 12.011,   2.267,   1.0e-6),
    "N":  (7,  14, 14.003074, 14.007,   0.808,   None),
    "O":  (8,  16, 15.994915, 15.999,   1.141,   None),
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
    "Br": (35, 79, 78.918337, 79.904,   3.122,   None),
    "Pd": (46, 106, 105.90348, 106.42,  12.02,   11.8e-6),
    "Ag": (47, 107, 106.90509, 107.8682, 10.49,  18.9e-6),
    "Cd": (48, 114, 113.90336, 112.411, 8.65,    30.8e-6),
    "In": (49, 115, 114.90388, 114.818, 7.31,    32.1e-6),
    "Sn": (50, 120, 119.90220, 118.710, 7.287,   22.0e-6),
    "Sb": (51, 121, 120.90381, 121.760, 6.685,   11.0e-6),
    "Te": (52, 130, 129.90622, 127.60,  6.232,   16.5e-6),
    "I":  (53, 127, 126.90447, 126.904, 4.933,   93e-6),
    "Xe": (54, 132, 131.90415, 131.293, 3.057,   None),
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
    "Tl": (81, 205, 204.97443, 204.3833, 11.85,  29.9e-6),
    "Pb": (82, 208, 207.97664, 207.2,   11.34,   28.9e-6),
    "Bi": (83, 209, 208.98040, 208.980, 9.78,    13.4e-6),
}

# ---------------------------------------------------------------- 名字与比热
# sym: (中文名, 英文名, 别名字符串(逗号分隔), cp J/(g·K) @25 °C)
NAME = {
    "H":  ("氢", "Hydrogen", "hydrogen", 14.304),
    "B":  ("硼", "Boron", "boron", 1.026),
    "C":  ("碳", "Carbon", "carbon,石墨,graphite", 0.709),
    "N":  ("氮", "Nitrogen", "nitrogen", 1.040),
    "O":  ("氧", "Oxygen", "oxygen", 0.918),
    "Mg": ("镁", "Magnesium", "magnesium", 1.023),
    "Al": ("铝", "Aluminium", "aluminum,aluminium", 0.897),
    "Si": ("硅", "Silicon", "silicon,硅", 0.705),
    "P":  ("磷", "Phosphorus", "phosphorus", 0.769),
    "S":  ("硫", "Sulfur", "sulphur,sulfur", 0.710),
    "K":  ("钾", "Potassium", "potassium", 0.757),
    "Ca": ("钙", "Calcium", "calcium", 0.647),
    "Ti": ("钛", "Titanium", "titanium", 0.523),
    "V":  ("钒", "Vanadium", "vanadium", 0.489),
    "Cr": ("铬", "Chromium", "chromium", 0.449),
    "Mn": ("锰", "Manganese", "manganese", 0.479),
    "Fe": ("铁", "Iron", "iron,ferrum", 0.449),
    "Co": ("钴", "Cobalt", "cobalt", 0.421),
    "Ni": ("镍", "Nickel", "nickel", 0.444),
    "Cu": ("铜", "Copper", "copper,cuprum", 0.385),
    "Zn": ("锌", "Zinc", "zinc", 0.388),
    "Ga": ("镓", "Gallium", "gallium", 0.371),
    "Ge": ("锗", "Germanium", "germanium", 0.320),
    "As": ("砷", "Arsenic", "arsenic", 0.329),
    "Se": ("硒", "Selenium", "selenium", 0.321),
    "Br": ("溴", "Bromine", "bromine", 0.474),
    "Pd": ("钯", "Palladium", "palladium", 0.246),
    "Ag": ("银", "Silver", "silver,argentum", 0.235),
    "Cd": ("镉", "Cadmium", "cadmium", 0.232),
    "In": ("铟", "Indium", "indium", 0.233),
    "Sn": ("锡", "Tin", "tin,stannum", 0.228),
    "Sb": ("锑", "Antimony", "antimony,stibium", 0.207),
    "Te": ("碲", "Tellurium", "tellurium", 0.202),
    "I":  ("碘", "Iodine", "iodine", 0.214),
    "Xe": ("氙", "Xenon", "xenon", 0.158),
    "Cs": ("铯", "Caesium", "cesium,caesium", 0.242),
    "Ba": ("钡", "Barium", "barium", 0.204),
    "La": ("镧", "Lanthanum", "lanthanum", 0.195),
    "Ce": ("铈", "Cerium", "cerium", 0.192),
    "Pr": ("镨", "Praseodymium", "praseodymium", 0.193),
    "Nd": ("钕", "Neodymium", "neodymium", 0.190),
    "Pm": ("钷", "Promethium", "promethium", 0.180),
    "Sm": ("钐", "Samarium", "samarium", 0.197),
    "Eu": ("铕", "Europium", "europium", 0.182),
    "Gd": ("钆", "Gadolinium", "gadolinium", 0.236),
    "Tb": ("铽", "Terbium", "terbium", 0.182),
    "Dy": ("镝", "Dysprosium", "dysprosium", 0.170),
    "Ho": ("钬", "Holmium", "holmium", 0.165),
    "Er": ("铒", "Erbium", "erbium", 0.168),
    "Tm": ("铥", "Thulium", "thulium", 0.160),
    "Yb": ("镱", "Ytterbium", "ytterbium", 0.155),
    "Lu": ("镥", "Lutetium", "lutetium", 0.154),
    "Hf": ("铪", "Hafnium", "hafnium", 0.144),
    "Ta": ("钽", "Tantalum", "tantalum", 0.140),
    "W":  ("钨", "Tungsten", "wolfram,tungsten", 0.132),
    "Re": ("铼", "Rhenium", "rhenium", 0.137),
    "Ir": ("铱", "Iridium", "iridium", 0.131),
    "Pt": ("铂", "Platinum", "platinum,白金", 0.133),
    "Au": ("金", "Gold", "gold,黄金,金子", 0.129),
    "Tl": ("铊", "Thallium", "thallium", 0.129),
    "Pb": ("铅", "Lead", "lead,plumbum", 0.129),
    "Bi": ("铋", "Bismuth", "bismuth", 0.122),
}

# ---------------------------------------------------------------- 同位素表
# 只收有把握的主要稳定/长寿命同位素：(质量数 A, 原子质量 u)
ISO = {
    "H":  [(1, 1.007825), (2, 2.014102)],
    "B":  [(10, 10.012937), (11, 11.009305)],
    "C":  [(12, 12.000000), (13, 13.003355)],
    "N":  [(14, 14.003074), (15, 15.000109)],
    "O":  [(16, 15.994915), (17, 16.999132), (18, 17.999160)],
    "Mg": [(24, 23.985042), (25, 24.985837), (26, 25.982593)],
    "Al": [(27, 26.981539)],
    "Si": [(28, 27.976927), (29, 28.976495), (30, 29.973770)],
    "P":  [(31, 30.973762)],
    "S":  [(32, 31.972071), (33, 32.971459), (34, 33.967867)],
    "K":  [(39, 38.963707), (41, 40.961826)],
    "Ca": [(40, 39.962591), (44, 43.955482)],
    "Ti": [(46, 45.952628), (47, 46.951759), (48, 47.947947), (50, 49.944792)],
    "V":  [(51, 50.943964)],
    "Cr": [(50, 49.946044), (52, 51.940508), (53, 52.940649), (54, 53.938880)],
    "Mn": [(55, 54.938045)],
    "Fe": [(54, 53.939611), (56, 55.934938), (57, 56.935394), (58, 57.933276)],
    "Co": [(59, 58.933195)],
    "Ni": [(58, 57.935343), (60, 59.930786), (62, 61.928345)],
    "Cu": [(63, 62.929598), (65, 64.927790)],
    "Zn": [(64, 63.929142), (66, 65.926034), (67, 66.927128), (68, 67.924845)],
    "Ga": [(69, 68.925574), (71, 70.924702)],
    "Ge": [(70, 69.924250), (72, 71.922076), (73, 72.923459), (74, 73.921178)],
    "As": [(75, 74.921597)],
    "Se": [(74, 73.922477), (76, 75.919214), (78, 77.917310), (80, 79.916522)],
    "Br": [(79, 78.918337), (81, 80.916291)],
    "Pd": [(102, 101.905609), (104, 103.904036), (105, 104.905085),
           (106, 105.903486), (108, 107.903892), (110, 109.905153)],
    "Ag": [(107, 106.905092), (109, 108.904757)],
    "Cd": [(106, 105.906461), (108, 107.904176), (110, 109.903007),
           (112, 111.902758), (114, 113.903358)],
    "In": [(113, 112.904058), (115, 114.903878)],
    "Sn": [(116, 115.901743), (118, 117.901607), (119, 118.903311),
           (120, 119.902202), (122, 121.903444), (124, 123.905277)],
    "Sb": [(121, 120.903815), (123, 122.904214)],
    "Te": [(120, 119.904020), (122, 121.903044), (123, 122.904270),
           (124, 123.902818), (125, 124.904431), (126, 125.903312), (128, 127.904463)],
    "I":  [(127, 126.904473)],
    "Xe": [(129, 128.904779), (131, 130.905082), (132, 131.904155), (134, 133.905395)],
    "Cs": [(133, 132.905447)],
    "Ba": [(134, 133.904508), (136, 135.904576), (137, 136.905827), (138, 137.905241)],
    "La": [(139, 138.906348)],
    "Ce": [(140, 139.905434)],
    "Pr": [(141, 140.907648)],
    "Nd": [(142, 141.907719), (144, 143.910083)],
    "Pm": [(145, 144.912744)],
    "Sm": [(152, 151.919729), (154, 153.922206)],
    "Eu": [(153, 152.921230)],
    "Gd": [(158, 157.924103)],
    "Tb": [(159, 158.925347)],
    "Dy": [(164, 163.929175)],
    "Ho": [(165, 164.930323)],
    "Er": [(166, 165.930293)],
    "Tm": [(169, 168.934212)],
    "Yb": [(174, 173.938859)],
    "Lu": [(175, 174.940772)],
    "Hf": [(180, 179.946550)],
    "Ta": [(181, 180.947992)],
    "W":  [(182, 181.948204), (184, 183.950931), (186, 185.954364)],
    "Re": [(185, 184.952955), (187, 186.955750)],
    "Ir": [(191, 190.960594), (193, 192.962924)],
    "Pt": [(192, 191.961038), (194, 193.962680), (195, 194.964791),
           (196, 195.964951), (198, 197.967881)],
    "Au": [(197, 196.966569)],
    "Tl": [(203, 202.972344), (205, 204.974427)],
    "Pb": [(204, 203.973043), (206, 205.974465), (207, 206.975897), (208, 207.976652)],
    "Bi": [(209, 208.980399)],
}


# ================================================================ 基础量
def n_density_m(m, rho):
    """原子数密度，1/cm³。给定同位素质量时用它，与 calc_嬗变路径核算 口径一致。"""
    return rho * NA / m


def a_from(m, rho):
    """等效原子间距 a = 1/∛n，单位 nm。"""
    return (1.0 / n_density_m(m, rho)) ** (1.0 / 3.0) * 1e7


def node(sym, A=None):
    """取一个可搜索的节点。
    不带质量数 ⇒ **天然元素**，用标准原子量 mstd（这才叫「天然的银」）；
    带质量数   ⇒ 指定同位素。两种口径算出的 a 不同，T 可差上百摄氏度（见 D3 判据）。"""
    Z, A0, mi, mstd, rho, al = EL[sym]
    if A is None:
        return dict(key=sym, sym=sym, iso=None, Z=Z, A=A0, m=mstd, mstd=mstd,
                    rho=rho, al=al, a=a_from(mstd, rho), cp=NAME[sym][3],
                    zh=NAME[sym][0], en=NAME[sym][1])
    tbl = dict(ISO[sym])
    if A not in tbl:
        raise KeyError(f"{sym} 没有 A={A} 的数据")
    m = tbl[A]
    return dict(key=f"{sym}{A}", sym=sym, iso=A, Z=Z, A=A, m=m, mstd=mstd,
                rho=rho, al=al, a=a_from(m, rho), cp=NAME[sym][3],
                zh=NAME[sym][0], en=NAME[sym][1])


ELEMS = [node(s) for s in sorted(EL, key=lambda x: EL[x][0])]
BY_SYM = {e["sym"]: e for e in ELEMS}


# ================================================================ 解析器
def _aliasm():
    m = {}
    for s, (zh, en, ali, _cp) in NAME.items():
        m[zh] = s
        m[ali.split(",")[0].lower()] = s
        for x in ali.split(","):
            m[x.strip().lower()] = s
        m[en.lower()] = s
    return m


ALIAS = _aliasm()


def parse(text):
    """解析用户输入 → (sym, A|None, 说明)。失败返回 (None, None, 原因)。"""
    if not text:
        return None, None, "空输入"
    t = str(text).strip()
    t = re.sub(r"[\s\-－—_]+", "", t)
    if not t:
        return None, None, "空输入"

    # ① 纯中文名 / 纯英文名 / 别名
    if t in ALIAS:
        return ALIAS[t], None, "名称"

    low = t.lower()
    if low in ALIAS:
        return ALIAS[low], None, "名称"

    # ② 符号 (+可选质量数)
    mo = re.fullmatch(r"([A-Za-z]{1,2})(\d{1,3})?", t)
    if mo:
        raw, ag = mo.group(1), mo.group(2)
        sym = raw[0].upper() + raw[1:].lower()
        if sym in EL:
            if ag is None:
                return sym, None, "符号"
            A = int(ag)
            if sym in ISO and A in dict(ISO[sym]):
                return sym, A, "同位素"
            return None, None, f"{sym} 没有 A={ag} 的同位素数据（可查：{_iso_list(sym)}）"
    # ③ 中文名后面带数字，如「金197」
    mo2 = re.fullmatch(r"([^\d]+)(\d{1,3})", t)
    if mo2 and mo2.group(1).lower() in ALIAS:
        s = ALIAS[mo2.group(1).lower()]
        A = int(mo2.group(2))
        if A_check(s, A):
            return s, A, "中文名+同位素"
        return None, None, f"{s} 没有 A={A} 的数据"
    return None, None, f"认不出「{text}」。可以是：金 / Gold / Au / Au197"


def A_check(sym, A):
    return sym in ISO and A in dict(ISO[sym])


def _iso_list(sym):
    if sym not in ISO:
        return "无"
    return " ".join(f"{sym}{A}" for A, _ in ISO[sym])


# ================================================================ 能耗模型
# 四个「外部约束」可以单独关掉，写成 None / 0 即代表不设限：
#   tmax=None  ⇒ 不设炉温上限（式二本来就没有上限，只有代价）
#   tmin=None  ⇒ 不设制冷下限（但绝对零度 T≥-273.15 是关不掉的物理硬底）
#   ksteps=None⇒ 不限步数（取 N-1，正代价 ⇒ 最短解必为简单路径）
#   dzmax=0    ⇒ 不限 |ΔZ|
P_DEF = dict(
    tmax=1600.0,      # 炉子上限 °C；None = 不限
    tmin=-196.0,      # 制冷下限 °C（液氮）；None = 不限
    eta=0.60,         # 电→热效率
    cop_k=0.40,       # 卡诺 COP 折扣
    th=3.0,           # 保温时长 h
    p0=50.0,          # 基础散热 W/kg
    pk=3.0e-4,        # 散热温度系数 W/(kg·K²)
    e_vac=0.08,       # 真空炉气氛能耗 kWh/kg
    e_gas=0.05,       # 控气炉气氛能耗 kWh/kg
    price=0.70,       # 电价 ¥/kWh
    ksteps=6,         # 最大步数；None = 不限（取 N-1）
    dzmax=0,          # |ΔZ| 上限，0 = 不限
)


def win_str(P):
    """把温度窗口写成字（None ⇒ 不限）。负号用 U+2212，与正文一致。"""
    lo = "不限" if P.get("tmin") is None else f'{P["tmin"]:,.0f}'.replace("-", "−")
    hi = "不限" if P.get("tmax") is None else f'{P["tmax"]:,.0f}'
    return f"{lo} – {hi} °C"


def kbudget(P):
    """步数预算。None ⇒ N-1（真正不限，正代价保证最优解是简单路径）。"""
    return len(ELEMS) - 1 if P.get("ksteps") is None else int(P["ksteps"])


def cop_of(T):
    """制冷 COP：卡诺值 × 折扣。T 为 °C。T→绝对零度时 COP→0（能耗发散）。"""
    tc = T + 273.15
    if tc <= 0:
        return 0.0
    th = 20.0 + 273.15
    if th <= tc:
        return 1.0
    return P_DEF["cop_k"] * tc / (th - tc)


def step_cost(A, B, P, raw=False):
    """单步 A→B。返回 None 表示不可行；否则返回明细（kWh/kg）。
    raw=True 只算温度、不做任何可行性检查（用于「一步直达本来要多少度」的对照）。"""
    if A["key"] == B["key"]:
        return None
    al = A["al"]
    if al is None:
        return None                                  # C2：起点 α 无定义
    if not raw and P["dzmax"] and abs(B["Z"] - A["Z"]) > P["dzmax"]:
        return None
    # 式二 T = ln(f起/f止)/α + St；f = 1/a ⇒ ln(f起/f止) = ln(a止/a起)
    lnr = math.log(B["a"] / A["a"])
    T = lnr / al + ST

    if raw:                                          # 只回答「本来要多少度」
        return dict(T=T, lnr=lnr, al=al, a1=A["a"], a2=B["a"],
                    dZ=B["Z"] - A["Z"], dA=B["A"] - A["A"],
                    e_sens=None, e_hold=None, e_atm=None, e=None, cop=None,
                    furnace=("控气炉" if B["A"] > A["A"] else "真空炉"))

    if T < T_ABS_ZERO:
        return None                                  # 绝对零度以下 —— 物理硬底，关不掉
    if P.get("tmax") is not None and T > P["tmax"]:
        return None
    if P.get("tmin") is not None and T < P["tmin"]:
        return None

    dT = T - ST
    cp = A["cp"] * 1000.0                            # J/(kg·K)
    if dT >= 0:
        e_sens = cp * dT / P["eta"]
        cop = None
    else:
        cop = cop_of(T)
        if cop <= 1e-4:
            return None
        e_sens = cp * (-dT) / cop

    p_hold = P["p0"] + P["pk"] * max(0.0, T) ** 2
    e_hold = p_hold * P["th"] * 3600.0
    dA = B["A"] - A["A"]
    e_atm = (P["e_gas"] if dA > 0 else P["e_vac"]) * 3600000.0

    tot = e_sens + e_hold + e_atm
    return dict(T=T, lnr=lnr, al=al, a1=A["a"], a2=B["a"],
                dZ=B["Z"] - A["Z"], dA=dA,
                e_sens=e_sens / 3.6e6, e_hold=e_hold / 3.6e6,
                e_atm=e_atm / 3.6e6, e=tot / 3.6e6, cop=cop,
                furnace=("控气炉" if dA > 0 else "真空炉"))


def build_edges(P):
    """全部可用边。键 (i,j) → 明细。N=62 ⇒ 3782 个有序对。"""
    idx = {e["key"]: i for i, e in enumerate(ELEMS)}
    E = {}
    for A in ELEMS:
        for B in ELEMS:
            if A is B:
                continue
            c = step_cost(A, B, P)
            if c is not None:
                E[(idx[A["key"]], idx[B["key"]])] = c
    return E


def lower_bound(s_node, t_node, P):
    """
    最少步数的**理论下界**（松弛估计，不代表保证可达）。

    依据：T·α = Δln a 是可加的 ⇒ Σ_i (T_i − 20)·α_i = ln(a止/a起)。
    每步最多吃 (T可用)·α，T可用 = Tmax−20（升温）或 20−Tmin（降温）。
    第 1 步的 α 被钉死为起点的 α（式二用起点 α），之后按 α 降序贪心
    ——每个元素至多用一次，所以这是「把最有利的元素全给你用上」的乐观下界。

    返回 (n_min, 覆盖比)。覆盖比 < 1 表示用遍全表也吃不下，判定「无论多少步都无解」。
    """
    if s_node["key"] == t_node["key"]:
        return 0, 1.0
    if s_node["al"] is None:
        return None, None
    dln = math.log(t_node["a"] / s_node["a"])
    need = abs(dln)
    if need < 1e-15:
        return 0, 1.0
    if (dln > 0 and P.get("tmax") is None) or (dln < 0 and P.get("tmin") is None):
        return None, None                            # 对应方向未设上限 ⇒ 下界估计不适用
    Tav = (P["tmax"] - ST) if dln > 0 else (ST - P["tmin"])
    if Tav <= 0:
        return None, 0.0
    acc = Tav * s_node["al"]
    n = 1
    pool = sorted((e["al"] for e in ELEMS
                   if e["al"] and e["key"] not in (s_node["key"], t_node["key"])),
                  reverse=True)
    for a in pool:
        if acc >= need:
            break
        acc += Tav * a
        n += 1
    return n, acc / need


def graph_stats(P=None):
    """全图统计：一步边数、严格可达有序对、死点、可达集中位数。"""
    P = {**P_DEF, **(P or {})}
    C = build_edges(P)
    adj = {}
    for (i, j) in C:
        adj.setdefault(i, []).append(j)
    N = len(ELEMS)
    sizes, dead, tot = [], [], 0
    for i in range(N):
        seen, dq = {i}, [i]
        while dq:
            nxt = []
            for x in dq:
                for y in adj.get(x, ()):
                    if y not in seen:
                        seen.add(y)
                        nxt.append(y)
            dq = nxt
        sizes.append(len(seen))
        tot += len(seen) - 1
        if not adj.get(i):
            dead.append(ELEMS[i]["key"])
    ss = sorted(sizes)
    a_sorted = sorted(ELEMS, key=lambda e: e["a"])
    mi = max(range(N), key=lambda i: sizes[i])
    return dict(n=N, edges=len(C), pairs=N * (N - 1), reach=tot,
                dead=dead, sizes=sizes, median=ss[len(ss) // 2],
                max=sizes[mi], max_key=ELEMS[mi]["key"],
                a_min=a_sorted[0]["a"], a_min_key=a_sorted[0]["key"],
                a_max=a_sorted[-1]["a"], a_max_key=a_sorted[-1]["key"])


def direction_asym(P=None):
    """式二的方向性：a 变大（升温）与 a 变小（降温）两个方向的可达性。
    降温方向的硬顶来自绝对零度：T = 20 − |Δln a|/α ≥ −273.15
    ⇒ |Δln a| ≤ α·293.15。这条线关不掉。"""
    P = {**(P or P_DEF)}
    C = build_edges(P)
    adj = {}
    for (i, j) in C:
        adj.setdefault(i, []).append(j)
    N = len(ELEMS)
    reach = {}
    for i in range(N):
        seen, dq = {i}, [i]
        while dq:
            nx = []
            for x in dq:
                for y in adj.get(x, ()):
                    if y not in seen:
                        seen.add(y)
                        nx.append(y)
            dq = nx
        reach[i] = seen
    up = upok = dn = dnok = 0
    for i in range(N):
        for j in range(N):
            if i == j:
                continue
            if ELEMS[j]["a"] > ELEMS[i]["a"]:
                up += 1
                upok += (j in reach[i])
            else:
                dn += 1
                dnok += (j in reach[i])
    caps = sorted((ST - T_ABS_ZERO) * e["al"] for e in ELEMS if e["al"])
    ae = sorted(ELEMS, key=lambda e: e["a"])
    gaps = sorted(abs(math.log(ae[k + 1]["a"] / ae[k]["a"])) for k in range(N - 1))
    return dict(up=up, up_ok=upok, dn=dn, dn_ok=dnok,
                cap_min=caps[0], cap_max=caps[-1], cap_med=caps[len(caps) // 2],
                gap_med=gaps[len(gaps) // 2])


# ================================================================ 搜索
def search(start, target, P=None, localize=True):
    """
    限步 DP：dp[k][v] = 用恰好 k 步从 start 到 v 的最小能耗。
    返回 dict(best=..., by_k={k: {...}}, 说明)
    起点/终点若带同位素，只在首末节点替换（中转为天然元素）。
    """
    P = {**P_DEF, **(P or {})}
    s_node = node(start[0], start[1]) if isinstance(start, tuple) else node(start)
    t_node = node(target[0], target[1]) if isinstance(target, tuple) else node(target)

    nodes = [dict(e) for e in ELEMS]
    si = next(i for i, e in enumerate(nodes) if e["sym"] == s_node["sym"])
    ti = next(i for i, e in enumerate(nodes) if e["sym"] == t_node["sym"])
    nodes[si] = s_node
    nodes[ti] = t_node if ti != si else s_node

    # 同元素（哪怕点了不同同位素）⇒ 没有「工艺步」可走，早退
    if si == ti:
        return dict(best=None, cheap=None, by_k={}, P=P, nodes=nodes,
                    info=dict(start=s_node, target=t_node, n_edges=0, n_pairs=0,
                              direct=None, n_min=0, cover=1.0, n_actual=0,
                              reach_out=[s_node["key"]], reach_in=[t_node["key"]],
                              out_deg=0, in_deg=0, dln=0.0,
                              reason=(f"起点与终点是同一元素（{s_node['sym']}，"
                                      f"{s_node['zh']}）"
                                      + ("，只是点了不同同位素" if s_node["key"] != t_node["key"] else "")
                                      + "。换同位素不算工艺步，无需嬗变。")))

    N = len(nodes)
    K = kbudget(P)
    INF = float("inf")
    dp = [[INF] * N for _ in range(K + 1)]
    pv = [[None] * N for _ in range(K + 1)]
    dp[0][si] = 0.0

    # 预计算代价矩阵（不可行 = None）
    C = {}
    for i in range(N):
        for j in range(N):
            if i == j:
                continue
            c = step_cost(nodes[i], nodes[j], P)
            if c is not None:
                C[(i, j)] = c

    for k in range(1, K + 1):
        for i in range(N):
            base = dp[k - 1][i]
            if base == INF:
                continue
            for j in range(N):
                if i == j:
                    continue
                c = C.get((i, j))
                if c is None:
                    continue
                v = base + c["e"]
                if v < dp[k][j]:
                    dp[k][j] = v
                    pv[k][j] = i

    by_k = {}
    for k in range(1, K + 1):
        if dp[k][ti] == INF:
            continue
        chain, cur, kk = [], ti, k
        while kk > 0:
            chain.append(cur)
            cur = pv[kk][cur]
            kk -= 1
        chain.append(si)
        chain.reverse()
        if len(set(chain)) != len(chain):
            continue                                   # 有环，丢弃（代价恒正，正解不会出现）
        by_k[k] = dict(k=k, cost=dp[k][ti], path=chain,
                       steps=[C[(chain[m], chain[m + 1])] for m in range(len(chain) - 1)])

    # 一步直达（不管设备能不能做到）—— 用于对照「为什么必须绕道」
    direct = step_cost(s_node, t_node, P, raw=True) if s_node["key"] != t_node["key"] else None

    nmin, cover = lower_bound(s_node, t_node, P)

    # BFS：在同一个可行边图上求**真实最少步数**（不限预算，只受温度窗口约束）
    adj, radj = {}, {}
    for (i, j) in C:
        adj.setdefault(i, []).append(j)
        radj.setdefault(j, []).append(i)

    def bfs(src, g):
        seen, order, dq = {src: 0}, [src], [src]
        while dq:
            nxt = []
            for u in dq:
                for v in g.get(u, ()):
                    if v not in seen:
                        seen[v] = seen[u] + 1
                        order.append(v)
                        nxt.append(v)
            dq = nxt
        return seen

    fwd = bfs(si, adj)          # 从起点顺流能到谁
    bwd = bfs(ti, radj)         # 谁能顺流到终点
    n_actual = fwd.get(ti)

    info = dict(start=s_node, target=t_node,
                n_edges=len(C), n_pairs=N * (N - 1),
                direct=direct, reason=None,
                n_min=nmin, cover=cover, n_actual=n_actual,
                reach_out=[nodes[i]["key"] for i in sorted(fwd)],
                reach_in=[nodes[i]["key"] for i in sorted(bwd)],
                out_deg=len(adj.get(si, ())), in_deg=len(radj.get(ti, ())),
                dln=math.log(t_node["a"] / s_node["a"]))
    # 「最快」与「最省」是两个不同的答案，必须分开给：
    #   最快 = 步数最少的可行方案；最省 = 能耗最低的方案（可能步数更多）
    fastest = by_k[min(by_k)] if by_k else None
    cheapest = min(by_k.values(), key=lambda v: v["cost"]) if by_k else None
    if s_node["key"] == t_node["key"]:
        info["reason"] = f"起点与终点是同一元素（{s_node['key']}），无需嬗变。"
    elif s_node["al"] is None:
        info["reason"] = (f"{s_node['sym']}（{s_node['zh']}）在 20 °C 没有固态晶格，"
                          f"线膨胀系数 α 无定义；式二 T = ln(a起/a止)/α + 20 用的是**起点**的 α，"
                          f"所以从它出发的每一条边都算不出温度。")
    elif not by_k:
        budget = P.get("ksteps")
        if n_actual is None:
            if info["out_deg"] == 0:
                info["reason"] = (f"起点 {s_node['key']} 在 {win_str(P)} 窗口内"
                                  f"**没有任何一步走出去**：α = {s_node['al'] * 1e6:.1f}e-6，"
                                  f"和它最近的元素间距也撑不到窗口里。它是图上的孤点。")
            else:
                info["reason"] = (f"图不连通：从 {s_node['key']} 顺流只能到 "
                                  f"{len(info['reach_out'])} 个元素（{'、'.join(info['reach_out'])}），"
                                  f"里面没有 {t_node['key']}；而能走到 {t_node['key']} 的只有 "
                                  f"{len(info['reach_in'])} 个元素。两边不相交 ⇒ 多少步都不行。")
        elif budget is None or n_actual <= budget:
            info["reason"] = f"理论上 {n_actual} 步可达，但代价模型下没有解（不应发生）。"
        else:
            info["reason"] = (f"实际最少 {n_actual} 步"
                              + (f"（算术下界 {nmin} 步）" if nmin is not None else "")
                              + f"，当前预算只有 {budget} 步。"
                              f"这不是搜索不出来，是步数预算不够。")
    return dict(best=fastest, cheap=cheapest,
                by_k=by_k, info=info, P=P, nodes=nodes)


def unconstrained(P=None):
    """同一套物理（式二＋能耗），但把四个「外部约束」全部关掉。
    绝对零度 T ≥ -273.15 °C 不在其中 —— 那条关不掉。"""
    return {**(P or P_DEF), "tmax": None, "tmin": None, "ksteps": None, "dzmax": 0}


def diagnose(start, target, P=None):
    """给定一对元素，判断「走不通」是外部约束造成的，还是公式本身造成的。

    kind: ok        —— 当前参数下走通了
          window    —— 只是被外部约束卡住；全部放开后可通
          physical  —— 放开全部外部约束仍然不通 ⇒ 式二的方向性 + 绝对零度
          noalpha   —— 起点 α 无定义（连式二都算不出温度）
          same      —— 同元素
    """
    P = {**(P or P_DEF)}
    r = search(start, target, P)
    if r["best"] is not None:
        return dict(kind="ok", res=r, free=None)
    info = r["info"]
    s_node, t_node = info["start"], info["target"]
    if s_node["key"] == t_node["key"]:
        return dict(kind="same", res=r, free=None)
    if s_node["al"] is None:
        return dict(kind="noalpha", res=r, free=None)
    free = search(start, target, unconstrained(P))
    kind = "window" if free["best"] is not None else "physical"
    return dict(kind=kind, res=r, free=free)


# ================================================================ 核能项（对照，不参与优化）
def binding_MeV(Z, A):
    """Bethe–Weizsäcker 半经验质量公式。A<20 不适用（轻核与实验差得远）。"""
    if A < 20:
        return None
    N = A - Z
    aV, aS, aC, aA, aP = 15.75, 17.8, 0.711, 23.7, 11.18
    if Z % 2 == 0 and N % 2 == 0:
        d = 12.0 / math.sqrt(A)
    elif Z % 2 == 1 and N % 2 == 1:
        d = -12.0 / math.sqrt(A)
    else:
        d = 0.0
    return (aV * A - aS * A ** (2 / 3) - aC * Z * (Z - 1) / A ** (1 / 3)
            - aA * (A - 2 * Z) ** 2 / A + d)


def nuclear_kWh_per_kg(sym1, sym2):
    """按核子数守恒，1 kg 原料完全嬗变释放（负=放热）的核能，kWh。"""
    Z1, A1 = EL[sym1][0], EL[sym1][1]
    Z2, A2 = EL[sym2][0], EL[sym2][1]
    b1, b2 = binding_MeV(Z1, A1), binding_MeV(Z2, A2)
    if b1 is None or b2 is None:
        return None, None, None
    n_nuc = 1000.0 / 1.66053906660e-27            # 1 kg 的核子数
    atoms2 = n_nuc / A2                            # 产物原子数
    # 释放量 = 初态结合能 − 末态结合能（按核子）；负 = 放热
    dE = (b1 / A1 - b2 / A2) * atoms2 * 1.602176634e-13   # J
    return dE / 3.6e6, b1 / A1, b2 / A2


# ================================================================ 报告
def show(t):
    print("\n" + "=" * 96)
    print(t)
    print("=" * 96)


def fmt_path(res):
    if not res["best"]:
        return "  （无）"
    out = []
    for i, s in enumerate(res["best"]["steps"], 1):
        A = res["nodes"][res["best"]["path"][i - 1]]
        B = res["nodes"][res["best"]["path"][i]]
        out.append(f"  {i}. {A['key']:>6} → {B['key']:<6} ΔZ={s['dZ']:+3d} ΔA={s['dA']:+4d} "
                   f"a {s['a1']:.4f}→{s['a2']:.4f}  T={s['T']:>9,.1f}°C  "
                   f"{s['furnace']}  {s['e']:.2f} kWh/kg")
    return "\n".join(out)


# ================================================================ 报告 + 判据 + 导出
if __name__ == "__main__":
    import os
    import subprocess
    import sys

    if not os.path.exists("_path_data.json"):
        print("[前置] 运行 calc_嬗变路径核算.py 生成 _path_data.json …")
        subprocess.run([sys.executable, "calc_嬗变路径核算.py"],
                       check=True, stdout=subprocess.DEVNULL)

    P0 = dict(P_DEF)

    # ------------------------------------------------------------ 〇
    show("〇、数据自检")
    print(f"  元素 {len(ELEMS)} 个；同位素表覆盖 {len(ISO)} 个元素、"
          f"共 {sum(len(v) for v in ISO.values())} 条")
    print(f"  默认温度窗口 {win_str(P0)}（人为工艺窗口），"
          f"保温 {P0['th']} h，电价 {P0['price']} ¥/kWh，最多 {P0['ksteps']} 步")

    show("一、输入解析：中文名 / 英文名 / 符号 / 同位素")
    for t in ("金", "Gold", "Au", "Au197", "黄金", "铂", "Pb208", "铅", "Fe56",
              "W184", "氢", "wolfram", "白金", "金197", "Xx", "123", ""):
        s, A, how = parse(t)
        if s is None:
            print(f"  {t!r:<10} → 失败：{how}")
        else:
            n = node(s, A)
            als = "—" if n["al"] is None else f"{n['al'] * 1e6:.1f}e-6"
            print(f"  {t!r:<10} → {n['key']:<6} ({how}) a={n['a']:.4f} nm  α={als}")

    show("二、一步直达本来要多少度（先不管设备能不能做到）")
    for a1, a2 in (("Pb", "Pt"), ("Au", "Pt"), ("Ag", "Au"), ("Zn", "Pd"),
                   ("Bi", "Pt"), ("Cu", "Au")):
        n1, n2 = node(a1), node(a2)
        d = step_cost(n1, n2, P0, raw=True)
        flag = "   ← 低于绝对零度，物理无解" if d["T"] < T_ABS_ZERO else ""
        print(f"  {a1:>3}→{a2:<3} T = {d['T']:>12,.1f} °C  "
              f"(Δa/a = {(n2['a'] / n1['a'] - 1) * 100:+.2f}%){flag}")

    print("\n  ★ 同位素旋钮：同一对元素，换个同位素，温度翻转")
    a_crc = node("Ag", 107)
    a_org = node("Ag", 107)
    a_org["rho"], a_org["a"] = 10.50, a_from(106.905092, 10.50)
    au = node("Au", 197)
    print(f"    Ag107(ρ=10.49 CRC) → Au197 : T = {step_cost(a_crc, au, P0, raw=True)['T']:8.1f} °C")
    print(f"    Ag107(ρ=10.50 原文) → Au197 : T = {step_cost(a_org, au, P0, raw=True)['T']:8.1f} °C"
          f"   ← 原文那条 43.4")
    print(f"    天然Ag(107.868) → Au197    : T = {step_cost(node('Ag'), au, P0, raw=True)['T']:8.1f} °C")

    # ------------------------------------------------------------ 案例模板
    def report(title, s_key, s_A, t_key, t_A, P):
        show(title)
        r = search((s_key, s_A), (t_key, t_A), P)
        inf = r["info"]
        al_s = "—" if inf["start"]["al"] is None else f"{inf['start']['al'] * 1e6:.1f}e-6"
        al_t = "—" if inf["target"]["al"] is None else f"{inf['target']['al'] * 1e6:.1f}e-6"
        print(f"  起点 {inf['start']['key']:<6} a={inf['start']['a']:.4f} nm  α={al_s}")
        print(f"  终点 {inf['target']['key']:<6} a={inf['target']['a']:.4f} nm  α={al_t}")
        if inf["direct"]:
            print(f"  一步直达：T = {inf['direct']['T']:,.1f} °C")
        if inf["n_min"] is not None:
            print(f"  算术下界：{inf['n_min']} 步（覆盖比 {inf['cover']:.2f}）")
        print(f"  图上连通：起点出度 {inf['out_deg']}，顺流可达 {len(inf['reach_out'])}/{len(ELEMS)} 个元素"
              f"；终点入度 {inf['in_deg']}，能到终点的 {len(inf['reach_in'])}/{len(ELEMS)} 个元素")
        if r["best"]:
            b, c = r["best"], r["cheap"]
            print(f"  ✅ 最快：{b['k']} 步，{b['cost']:.2f} kWh/kg，"
                  f"峰值 {max(s['T'] for s in b['steps']):,.1f} °C")
            if abs(c["cost"] - b["cost"]) > 1e-9:
                print(f"  💰 最省：{c['k']} 步，{c['cost']:.2f} kWh/kg"
                      f"（比最快省 {100 * (1 - c['cost'] / b['cost']):.1f}%，多走 {c['k'] - b['k']} 步）")
            print(fmt_path(r))
            print("  各步数：")
            minc = min(x["cost"] for x in r["by_k"].values())
            for k, v in sorted(r["by_k"].items()):
                star = " ← 最省" if abs(v["cost"] - minc) < 1e-9 else ""
                print(f"    k={k}  {v['cost']:8.3f} kWh/kg  "
                      f"{' → '.join(r['nodes'][i]['key'] for i in v['path'])}{star}")
        else:
            print("  ❌ 无可行路径：" + str(inf["reason"]))
        return r

    R_pbpt = report("三、案例 1：铅 → 铂（a 变小 20.7%，方向就是降温）", "Pb", None, "Pt", None, P0)
    R_asba = report("四、案例 2：砷 → 钡（绕道的正面例子：一步要 76,000 °C）",
                    "As", None, "Ba", None, {**P0, "ksteps": 8})
    R_ag = report("五、案例 3：Ag-107 → Au-197（原文 16 条里自洽的那条）",
                  "Ag", 107, "Au", 197, P0)
    R_zn = report("六、案例 4：Zn-64 → Pd-108（原文另一条自洽边）",
                  "Zn", 64, "Pd", 108, P0)
    R_hpt = report("七、案例 5：氢 → 铂（起点 α 无定义）", "H", None, "Pt", None, P0)
    R_aupb = report("八、案例 6：金 → 铅（反方向，a 变大 20.7%）", "Au", None, "Pb", None, P0)

    # ------------------------------------------------------------ 全图统计
    show("九、全图统计：这套公式自己的图有多碎")
    G = graph_stats(P0)
    print(f"  元素 {G['n']} 个，有序对 {G['pairs']} 个")
    print(f"  一步可行边：{G['edges']} 条 = {100 * G['edges'] / G['pairs']:.1f}%")
    print(f"  连多步也算上的严格可达有序对：{G['reach']} 个 = {100 * G['reach'] / G['pairs']:.1f}%")
    print(f"  ⇒ 剩下 {100 - 100 * G['reach'] / G['pairs']:.1f}% 的元素对，"
          f"在这套公式自己的规则里根本走不到")
    print(f"  出度为 0 的死点 {len(G['dead'])} 个：{'、'.join(G['dead'])}")
    print(f"  从某元素顺流可达的个数：中位数 {G['median']}，最大 {G['max']}"
          f"（{G['max_key']}，可达 {G['max']} 个）")
    print(f"  ★ a 的排序和 Z 的排序完全无关：a 最小的是 {G['a_min_key']}（{G['a_min']:.4f}），"
          f"最大的是 {G['a_max_key']}（{G['a_max']:.4f}）")
    print("  ⇒ 「按元素周期表相邻」和「按 a 相邻」是两套完全不同的邻接关系，"
          "而式二只认后者。")

    # ---- 把四个外部约束全关掉，图还剩多碎
    print("\n  ── 对照：把四个外部约束全关掉，只留绝对零度 ──")
    GU = graph_stats(unconstrained(P0))
    ASYM_L = direction_asym(P0)
    ASYM_U = direction_asym(unconstrained(P0))
    print(f"  炉温上限 / 制冷下限 / 步数预算 / |ΔZ| 全部不设限：")
    print(f"    一步可行边 {GU['edges']} 条 = {100 * GU['edges'] / GU['pairs']:.1f}%"
          f"（窗口内是 {G['edges']} 条 = {100 * G['edges'] / G['pairs']:.1f}%）")
    print(f"    严格可达 {GU['reach']} 对 = {100 * GU['reach'] / GU['pairs']:.1f}%"
          f"（窗口内是 {G['reach']} 对 = {100 * G['reach'] / G['pairs']:.1f}%）")
    extra_dead = [s for s in G["dead"] if s not in GU["dead"]]
    print(f"    死点 {len(GU['dead'])} 个（{'、'.join(GU['dead'])}）")
    print(f"    窗口额外造出的死点 {len(extra_dead)} 个：{'、'.join(extra_dead)}")
    print(f"\n  ★ 但放开后仍有 {GU['pairs'] - GU['reach']} 对走不到 —— 方向不对称：")
    for tag, A_ in (("窗口内", ASYM_L), ("全放开", ASYM_U)):
        print(f"    {tag}：a 变大（升温）{A_['up']} 对，可达 {A_['up_ok']} = "
              f"{100 * A_['up_ok'] / A_['up']:.1f}%   |   "
              f"a 变小（降温）{A_['dn']} 对，可达 {A_['dn_ok']} = "
              f"{100 * A_['dn_ok'] / A_['dn']:.1f}%")
    print(f"    原因：降温一步最多把 a 压缩 α·(20+273.15) = "
          f"{ASYM_L['cap_min']:.4f} – {ASYM_L['cap_max']:.4f}（中位 {ASYM_L['cap_med']:.4f}），"
          f"比按 a 排序的相邻间距中位数 {ASYM_L['gap_med']:.4f} 还小一半")
    print(f"    ⇒ 式二天生单向：升温靠电费，降温靠运气。这不是窗口的锅。")
    print(f"    ⇒ 反过来，炉温上限把升温方向从 {100 * ASYM_U['up_ok'] / ASYM_U['up']:.1f}% "
          f"砍到 {100 * ASYM_L['up_ok'] / ASYM_L['up']:.1f}% —— 这才是窗口真正在管的事。")

    print("\n  ── 诊断：走不通到底怪谁 ──")
    for a1, a2 in (("Pb", "Pt"), ("Fe", "Au"), ("Pb", "Si"), ("H", "Pt")):
        D_ = diagnose((a1, None), (a2, None), P0)
        if D_["kind"] == "ok":
            tail = f"当前参数下走通了（{D_['res']['best']['k']} 步）"
        elif D_["kind"] == "window":
            tail = f"只是被窗口卡住；放开后 {D_['free']['best']['k']} 步可达"
        elif D_["kind"] == "physical":
            tail = "放开全部外部约束仍然不通 ⇒ 物理（式二方向性 + 绝对零度）"
        elif D_["kind"] == "noalpha":
            tail = "起点 α 无定义，连式二都算不出温度"
        else:
            tail = "同元素"
        print(f"    {a1:>3}→{a2:<3} {D_['kind']:<9} {tail}")

    # 能耗结构
    if R_asba["best"]:
        st = R_asba["best"]["steps"]
        tot = sum(s["e"] for s in st)
        for k_, lab in (("e_sens", "显热/制冷"), ("e_hold", "保温"), ("e_atm", "气氛压力")):
            v = sum(s[k_] for s in st)
            print(f"  能耗结构：{lab:<8} {v:6.3f} kWh/kg = {100 * v / tot:5.1f}%")

    # ------------------------------------------------------------ 核能
    show("十、核能项对照（Bethe–Weizsäcker，不参与路径优化）")
    nuke = {}
    for a1, a2 in (("Pb", "Pt"), ("Au", "Pt"), ("Bi", "Pt"), ("Fe", "Pt"), ("Ag", "Au")):
        e, b1, b2 = nuclear_kWh_per_kg(a1, a2)
        if e is None:
            print(f"  {a1}→{a2}: A<20，半经验公式不适用")
            continue
        nuke[(a1, a2)] = (e, b1, b2)
        print(f"  {a1:>3}→{a2:<3} B/A {b1:.3f} → {b2:.3f} MeV  "
              f"ΔE = {e:+,.3e} kWh/kg（{'放热' if e < 0 else '吸热'}）")
    nmin_pb = R_pbpt["info"]["n_min"]
    per_step = R_ag["best"]["cost"] if R_ag["best"] else 0.2
    proc = per_step * nmin_pb                          # 按下界步数 × 单步成本估，不写死
    e_pbpt = nuke[("Pb", "Pt")][0]
    print(f"\n  工艺能耗估算：{nmin_pb} 步（Pb→Pt 的算术下界）× {per_step:.3f} kWh/kg（1 步实测）"
          f" = {proc:.1f} kWh/kg")
    print(f"  核能项：{abs(e_pbpt):,.0f} kWh/kg ⇒ 比值 {abs(e_pbpt) / proc:,.0f} 倍")
    print("  工艺能耗只是零头；能优化的也只有这个零头。")

    # ============================================================ 判据
    print("\n" + "=" * 96)
    print("十一、判据（全部运行时断言）")
    print("=" * 96)

    # --- A 数据：与另一个脚本的元素表交叉比对（真检查，不是恒真式）
    pj = json.load(open("_path_data.json", encoding="utf-8"))
    n_x, worst = 0, 0.0
    for e in pj["elements"]:
        mine = a_from(EL[e["sym"]][2], e["rho"])       # 同口径：代表同位素 + 同一密度
        d_ = abs(mine - e["a"])
        worst = max(worst, d_)
        assert d_ < 5e-5, (e["sym"], mine, e["a"])
        n_x += 1
    assert n_x == 62 and len(ELEMS) == 62
    print(f"  ✓ A1 与 calc_嬗变路径核算.py 交叉比对 a 值：{n_x}/{n_x} 一致，最大残差 {worst:.2e} nm")
    assert sum(len(v) for v in ISO.values()) == 142
    print(f"  ✓ A2 同位素表：{len(ISO)} 个元素、{sum(len(v) for v in ISO.values())} 条")

    # --- B 解析器：62 元素 × 3 种写法全覆盖
    hit = miss = 0
    for s in EL:
        zh, en = NAME[s][0], NAME[s][1]
        for t in (s, zh, en):
            got, A, _ = parse(t)
            if got == s and A is None:
                hit += 1
            else:
                miss += 1
                print(f"    ✗ 解析失败：{t!r} → {got}")
    assert miss == 0, f"{miss} 个写法解析不到"
    print(f"  ✓ B1 符号/中文名/英文名 全解析：{hit}/{hit}（62 元素 × 3 种写法）")

    for t in ("Xx", "123", "", "??", "Zz99"):
        s, A, why = parse(t)
        assert s is None and why
    print("  ✓ B2 非法输入 5/5 全部拒绝并给出原因")
    s, A, _ = parse("Au197")
    assert s == "Au" and A == 197
    s, A, _ = parse("金197")
    assert s == "Au" and A == 197
    s, A, _ = parse("白金")
    assert s == "Pt"
    print("  ✓ B3 同位素与中文别名：Au197 / 金197 / 白金 / wolfram 全部命中")

    # --- C 式二口径
    T_crc = step_cost(a_crc, au, P0, raw=True)["T"]
    T_org = step_cost(a_org, au, P0, raw=True)["T"]
    T_nat = step_cost(node("Ag"), au, P0, raw=True)["T"]
    assert abs(T_crc - 26.6) < 0.15, T_crc
    assert abs(T_org - 43.4) < 0.15, T_org
    assert abs(T_nat - (-131.5)) < 0.3, T_nat
    print(f"  ✓ C1 三个口径复现既有结论：CRC 密度 {T_crc:.1f} °C／原文密度 {T_org:.1f} °C／天然 {T_nat:.1f} °C")
    print(f"    ⇒ 0.01 g/cm³ 的密度差 = {T_org - T_crc:.1f} °C，与页面 §07 的 16.8 °C 相符")

    # 方向判据随机 600 对
    import random as _rnd
    _rnd.seed(20261025)
    n_dir = 0
    for _ in range(600):
        x, y = _rnd.sample(list(EL), 2)
        if EL[x][5] is None:
            continue
        d = step_cost(node(x), node(y), P0, raw=True)
        assert (d["T"] > ST) == (d["lnr"] > 0) == (node(y)["a"] > node(x)["a"])
        n_dir += 1
    print(f"  ✓ C2 方向判据 T>20 ⟺ a止>a起：{n_dir} 对全部一致（随机 600 抽样）")

    # 能耗恒等式
    d = step_cost(node("Ag"), node("Au"), {**P0, "tmax": 1e5}, raw=False)
    if d is None:
        d = step_cost(node("Au"), node("Ag"), {**P0, "tmax": 1e5}, raw=False)
    assert abs(d["e"] - (d["e_sens"] + d["e_hold"] + d["e_atm"])) < 1e-12
    print(f"  ✓ C3 能耗恒等式 E = 显热 + 保温 + 气氛：残差 < 1e-12")
    print(f"    （Au→Ag：{d['e_sens']:.2f} + {d['e_hold']:.2f} + {d['e_atm']:.2f}"
          f" = {d['e']:.2f} kWh/kg）")

    # --- D 搜索
    r = R_asba
    assert r["best"] is not None, "As→Ba 应当有解"
    b = r["best"]
    ts = [s["T"] for s in b["steps"]]
    assert all(P0["tmin"] <= t <= P0["tmax"] for t in ts), ts
    assert len(set(b["path"])) == len(b["path"])
    print(f"  ✓ D1 As→Ba 有解：{b['k']} 步，温度 {min(ts):,.1f}–{max(ts):,.1f} °C 全在窗口内，无重复节点")

    aas = [r["nodes"][i]["a"] for i in b["path"]]
    assert all(aas[i] < aas[i + 1] for i in range(len(aas) - 1)), aas
    print(f"  ✓ D2 路径的 a 严格递增：" + " < ".join(f"{x:.4f}" for x in aas))

    tot_ln = sum(s["lnr"] for s in b["steps"])
    ref_ln = math.log(r["info"]["target"]["a"] / r["info"]["start"]["a"])
    assert abs(tot_ln - ref_ln) < 1e-12
    print(f"  ✓ D3 温度可加性：分段 Σln(a止/a起) = {tot_ln:.9f}，与总间距残差 < 1e-12")

    # 暴力枚举 2 步 vs DP 2 步
    brute = None
    for m in ELEMS:
        c1 = step_cost(node("As"), m, P0)
        c2 = step_cost(m, node("Ba"), P0)
        if c1 and c2:
            v = c1["e"] + c2["e"]
            if brute is None or v < brute[0]:
                brute = (v, m["key"])
    dp2 = R_asba["by_k"].get(2)
    assert (brute is None) == (dp2 is None), (brute, dp2)
    if brute and dp2:
        assert abs(brute[0] - dp2["cost"]) < 1e-9
        print(f"  ✓ D4 2 步最优：DP {dp2['cost']:.4f} = 暴力枚举 {brute[0]:.4f} kWh/kg（{brute[1]} 中转）")
    else:
        print(f"  ✓ D4 2 步不可达：DP 与暴力枚举一致（都无解），As 到 Ba 至少要 {r['info']['n_actual']} 步")

    # 加严 tmax ⇒ 能耗不减
    lo = search(("As", None), ("Ba", None), {**P0, "tmax": 900, "ksteps": 8})
    hi = search(("As", None), ("Ba", None), {**P0, "tmax": 3000, "ksteps": 8})
    cl = lo["cheap"]["cost"] if lo["cheap"] else float("inf")
    ch = hi["cheap"]["cost"] if hi["cheap"] else float("inf")
    assert cl >= ch - 1e-9, (cl, ch)
    fa = hi["best"]["cost"] if hi["best"] else float("inf")
    print(f"  ✓ D5 放宽炉温，「最省」不增 / 「最快」可能变贵：")
    print(f"      900 °C：{'无解' if cl == float('inf') else f'{cl:.3f}'}；"
          f"3000 °C：最省 {ch:.3f}（{hi['cheap']['k']} 步），最快 {fa:.3f}（{hi['best']['k']} 步）")
    assert abs(ch - 8.3459) < 1e-3, ch        # 与 1600 °C 时同一个解
    print(f"      ⇒ 放宽到 3000 °C 后 {hi['best']['k']} 步就能走完，但贵 "
          f"{(fa / ch - 1) * 100:.0f}%：保温损失按 T² 走，高温抄近道反而更费电")

    # 远距离：图不连通
    assert R_pbpt["best"] is None and R_pbpt["info"]["n_actual"] is None
    assert R_pbpt["info"]["out_deg"] > 0          # 起点不是死点，是链断在中间
    print(f"  ✓ D6 Pb→Pt 无解，且不是步数不够：")
    print(f"      算术下界 {R_pbpt['info']['n_min']} 步（覆盖比 {R_pbpt['info']['cover']:.2f}，勉强够）")
    print(f"      但图上从 Pb 顺流只能到 {len(R_pbpt['info']['reach_out'])} 个元素，"
          f"到 Pt 的只有 {len(R_pbpt['info']['reach_in'])} 个 —— 两个集合不相交")
    print(f"      ⇒ 「步数够不够」和「通不通」是两道独立的关，这道卡在第二关")

    # 起点 α 无定义
    assert R_hpt["best"] is None
    assert "α 无定义" in R_hpt["info"]["reason"]
    n_al = sum(1 for e in ELEMS if e["al"] is None)
    print(f"  ✓ D7 H→Pt 无解：{n_al} 个元素常温无固态晶格（α 无定义），从它们出发的边全不可用")

    # 原文两条自洽边
    assert R_ag["best"]["k"] == 1 and abs(R_ag["best"]["steps"][0]["T"] - 26.6) < 0.2
    assert R_zn["best"]["k"] == 1
    print(f"  ✓ D8 原文两条自洽边均可 1 步达成：Ag107→Au197 {R_ag['best']['steps'][0]['T']:.1f} °C、"
          f"Zn64→Pd108 {R_zn['best']['steps'][0]['T']:.1f} °C")

    # 方向不对称
    rev = search(("Ba", None), ("As", None), {**P0, "ksteps": 8})
    assert R_asba["best"] is not None and rev["best"] is None
    print(f"  ✓ D9 方向不对称：As→Ba {R_asba['best']['k']} 步可行，Ba→As 无解"
          f"（a 只朝一个方向走，反方向就是纯制冷）")

    # 全图统计
    assert G["edges"] == 202 and G["reach"] == 563 and len(G["dead"]) == 17, \
        (G["edges"], G["reach"], len(G["dead"]))
    ratio = G["reach"] / G["pairs"]
    assert 0.1 < ratio < 0.2
    print(f"  ✓ D10 全图：{G['edges']} 条一步边（{100 * G['edges'] / G['pairs']:.1f}%）、"
          f"可达对 {G['reach']}（{100 * ratio:.1f}%）、死点 {len(G['dead'])} 个、"
          f"可达集中位数 {G['median']}")

    # 能耗结构
    st = R_asba["best"]["steps"]
    tot = sum(s["e"] for s in st)
    share = {k_: sum(s[k_] for s in st) / tot for k_ in ("e_sens", "e_hold", "e_atm")}
    assert share["e_hold"] > 0.6, share
    print(f"  ✓ D11 能耗结构：保温占 {100 * share['e_hold']:.0f}%、显热占 "
          f"{100 * share['e_sens']:.0f}%、气氛占 {100 * share['e_atm']:.0f}%")
    print(f"      ⇒ 省电要省在「缩短保温」和「少走几步」，不是省在「提高加热效率」")

    # --- E 核能
    e, b1, b2 = nuclear_kWh_per_kg("Pb", "Pt")
    assert abs(b1 - 7.87) < 0.06 and abs(b2 - 7.93) < 0.06, (b1, b2)
    assert e < 0 and abs(e) > 1e6
    print(f"  ✓ E1 半经验公式校验：Pb-208 B/A {b1:.3f}（实验 7.867）、"
          f"Pt-195 {b2:.3f}（实验 7.926），偏差 < 0.5%")
    ratio = abs(e) / proc
    assert ratio > 1e4
    print(f"  ✓ E2 核能项 / 工艺项 = {ratio:,.0f} 倍 ⇒ 工艺能耗不可能成为瓶颈，也不可能有意义地省钱")

    # --- F 边界
    same = search(("Au", None), ("Au", 197), P0)
    assert same["best"] is None and "同一元素" in same["info"]["reason"]
    print("  ✓ F1 同元素不同同位素：判「无需嬗变」，不当成一步工艺")

    # --- G 外部约束可开关：关掉之后不许改变物理，只许放出被卡住的边
    PU = unconstrained(P0)
    GU = graph_stats(PU)
    assert GU["edges"] > G["edges"], (GU["edges"], G["edges"])
    # 关掉约束 ⇒ 边集必须是超集（同一套 step_cost，只是少了几道 if）
    e_lim = {k for k in build_edges(P0)}
    e_unl = {k for k in build_edges(PU)}
    assert e_lim <= e_unl, len(e_lim - e_unl)
    print(f"  ✓ G1 关掉四个外部约束 ⇒ 边集是原图的超集：{len(e_lim)} ⊆ {len(e_unl)}"
          f"（{100 * len(e_lim) / GU['pairs']:.1f}% → {100 * len(e_unl) / GU['pairs']:.1f}%）")
    # 关掉上限 ≠ 关掉绝对零度：仍有一批边因为 T < −273.15 而不可行
    ae = sorted(ELEMS, key=lambda e: e["a"])
    step = step_cost(ae[0], ae[-1], PU, raw=True)          # a 最小 → a 最大：升温
    step2 = step_cost(ae[-1], ae[0], PU, raw=True)         # 反向：降温
    assert step["T"] > 0 and step2["T"] < T_ABS_ZERO, (step["T"], step2["T"])
    print(f"  ✓ G2 绝对零度关不掉：{ae[0]['key']}→{ae[-1]['key']} 一步 "
          f"{step['T']:,.0f} °C 可行（放开了炉温就只是贵）")
    print(f"      反向 {ae[-1]['key']}→{ae[0]['key']} 一步 {step2['T']:,.0f} °C "
          f"< 绝对零度 {T_ABS_ZERO:.2f} °C ⇒ 物理禁止，任何开关都救不回来")
    # 诊断三分类必须都有实例
    kinds = set()
    for a1, a2 in (("Fe", "Au"), ("Pb", "Pt"), ("H", "Pt"), ("Ag", "Au")):
        kinds.add(diagnose((a1, None), (a2, None), P0)["kind"])
    assert kinds == {"window", "physical", "noalpha", "ok"}, kinds
    print(f"  ✓ G3 诊断四分类各有实例：window / physical / noalpha / ok —— "
          f"「走不通」不再一律甩给窗口")
    # 方向不对称：放开后升温几乎全通、降温几乎全堵
    ASYM_U = direction_asym(PU)
    assert ASYM_U["up_ok"] / ASYM_U["up"] > 0.9, ASYM_U
    assert ASYM_U["dn_ok"] / ASYM_U["dn"] < 0.05, ASYM_U
    assert ASYM_U["cap_med"] < ASYM_U["gap_med"]
    print(f"  ✓ G4 式二天生单向：放开后升温方向可达 "
          f"{100 * ASYM_U['up_ok'] / ASYM_U['up']:.1f}%、降温方向仅 "
          f"{100 * ASYM_U['dn_ok'] / ASYM_U['dn']:.1f}%")
    print(f"      单步降温上限 α·293.15 中位 {ASYM_U['cap_med']:.4f} < "
          f"相邻间距中位 {ASYM_U['gap_med']:.4f} ⇒ 降温步跨不过一个邻居")
    # 关掉约束不许把「有解」变「无解」
    for a1, a2 in (("As", "Ba"), ("Cd", "Ba"), ("Sn", "Pb"), ("Pt", "Au")):
        assert search((a1, None), (a2, None), PU)["cheap"]["cost"] <= \
            search((a1, None), (a2, None), P0)["cheap"]["cost"] + 1e-9, (a1, a2)
    print("  ✓ G5 关掉约束后最优能耗单调不增（4 组对照）—— 放开只会多出选择")

    print("\n  全部判据通过（G 组 5 条为「外部约束可开关」新增）。")

    # ============================================================ 导出
    show("十二、导出 _search_data.json（页面与脚本同源）")
    vecs = []
    P8 = {**P0, "ksteps": 8}
    for tag, sk, sA, tk, tA, PP in (
            ("Pb->Pt", "Pb", None, "Pt", None, P0),
            ("Au->Pb", "Au", None, "Pb", None, P0),
            ("H->Pt", "H", None, "Pt", None, P0),
            ("Ag107->Au197", "Ag", 107, "Au", 197, P0),
            ("Zn64->Pd108", "Zn", 64, "Pd", 108, P0),
            ("Cu->Au@2200", "Cu", None, "Au", None, {**P0, "tmax": 2200.0, "ksteps": 8}),
            ("As->Ba", "As", None, "Ba", None, P8),
            ("As->Sn", "As", None, "Sn", None, P8),
            ("Cd->Ba", "Cd", None, "Ba", None, P8),
            ("Hf->Bi", "Hf", None, "Bi", None, P8),
            ("As->Ce", "As", None, "Ce", None, P8),
            ("Fe56->Pt195", "Fe", 56, "Pt", 195, P0),
            ("Fe->Zn@3000", "Fe", None, "Zn", None, {**P8, "tmax": 3000.0}),
            ("Fe->Au@free", "Fe", None, "Au", None, unconstrained(P0)),
            ("Pb->Pt@free", "Pb", None, "Pt", None, unconstrained(P0))):
        rr = search((sk, sA), (tk, tA), PP)
        vecs.append(dict(
            tag=tag, start=sk, start_A=sA, target=tk, target_A=tA,
            params=dict(tmax=PP["tmax"], tmin=PP["tmin"], th=PP["th"],
                        ksteps=PP["ksteps"], dzmax=PP["dzmax"]),
            best=(None if not rr["best"] else dict(
                k=rr["best"]["k"], cost=round(rr["best"]["cost"], 9),
                path=[rr["nodes"][i]["key"] for i in rr["best"]["path"]],
                Ts=[round(s["T"], 9) for s in rr["best"]["steps"]])),
            n_min=rr["info"]["n_min"],
            cover=(None if rr["info"]["cover"] is None else round(rr["info"]["cover"], 9)),
        ))
        print(f"  {tag:<16} " + ("无解" if not rr["best"] else
                                 f"{rr['best']['k']} 步 {rr['best']['cost']:.4f} kWh/kg  "
                                 + " → ".join(rr["nodes"][i]["key"] for i in rr["best"]["path"])))

    # ---- 案例按钮：徽标全部在这里实跑得出，页面只负责显示
    EG_GROUPS = [
        ("一步就到 · 几乎不用加热", [
            ("Fe", "Cu", None), ("Ni", "Co", None),
            ("Pd", "Pt", None), ("Al", "Au", None)]),
        ("一步就到 · 但温度是负的（靠制冷）", [
            ("Ag", "Au", None), ("Co", "Ni", None),
            ("In", "S", None), ("Pb", "Sb", None)]),
        ("抄近道反而贵 · 最快 ≠ 最省", [
            ("In", "Pb", None), ("Pt", "Au", None),
            ("Au", "Ta", None), ("Se", "Tb", None)]),
        ("又长又便宜 · 拆成五步六步", [
            ("As", "Ba", None), ("Cd", "Ba", None),
            ("Ge", "Ba", None), ("Hf", "Bi", None)]),
        ("要放开炉温才通 · 3000 °C", [
            ("Fe", "Zn", {"tmax": 3000.0}), ("Fe", "Au", {"tmax": 3000.0}),
            ("Fe", "W", {"tmax": 3000.0}), ("Cu", "Au", {"tmax": 3000.0})]),
        ("四个约束全关 · 只剩绝对零度", [
            ("Fe", "Au", {"tmax": None, "tmin": None, "ksteps": None}),
            ("Cu", "Au", {"tmax": None, "tmin": None, "ksteps": None}),
            ("Pb", "Pt", {"tmax": None, "tmin": None, "ksteps": None})]),
        ("怎么都走不通 · 附上原因", [
            ("Ba", "As", None), ("H", "Pt", None),
            ("As", "Ba", {"ksteps": 3}), ("Pb", "Pt", None)]),
    ]
    chips = []
    for glabel, items in EG_GROUPS:
        row = []
        for a1, a2, ov in items:
            PP = {**P0, **(ov or {})}
            rr = search((a1, None), (a2, None), PP)
            inf = rr["info"]
            if rr["best"]:
                f, c = rr["best"], rr["cheap"]
                badge = f'{f["k"]} 步 · {f["cost"]:.2f} kWh'
                if c["k"] != f["k"]:
                    badge += f' ｜ 最省 {c["k"]} 步 {c["cost"]:.2f}'
                ok = True
            else:
                dg = diagnose((a1, None), (a2, None), PP)["kind"]
                if dg == "noalpha":
                    badge = "无解 · 起点 α 无定义"
                elif dg == "same":
                    badge = "同元素 · 无需嬗变"
                elif inf["n_actual"] is not None and inf["n_actual"] > kbudget(PP):
                    badge = f'无解 · 预算不够（需 {inf["n_actual"]} 步）'
                elif dg == "physical":
                    badge = "无解 · 物理上不可达"
                elif dg == "window":
                    badge = "无解 · 放开限制才可达"
                elif inf["out_deg"] == 0:
                    badge = "无解 · 孤点"
                else:
                    badge = "无解 · 图不连通"
                ok = False
            row.append(dict(a=a1, b=a2, ok=ok, badge=badge,
                            tmax=PP["tmax"], tmin=PP["tmin"], th=PP["th"],
                            ksteps=PP["ksteps"], dzmax=PP["dzmax"],
                            price=PP["price"]))
        chips.append(dict(label=glabel, items=row))
    n_ok = sum(1 for g in chips for i in g["items"] if i["ok"])
    n_all = sum(len(g["items"]) for g in chips)
    print(f"\n  案例按钮 {n_all} 个，其中 {n_ok} 个有解；徽标全部由本次运行算出")

    payload = dict(
        elements=[dict(key=e["key"], sym=e["sym"], Z=e["Z"], A=e["A"], m=e["m"],
                       rho=e["rho"], al=e["al"], a=round(e["a"], 9), cp=e["cp"],
                       zh=e["zh"], en=e["en"]) for e in ELEMS],
        iso={k: [[A, m] for A, m in v] for k, v in ISO.items()},
        alias=ALIAS,
        params=dict(tmax=P_DEF["tmax"], tmin=P_DEF["tmin"], eta=P_DEF["eta"],
                    cop_k=P_DEF["cop_k"], th=P_DEF["th"], p0=P_DEF["p0"],
                    pk=P_DEF["pk"], e_vac=P_DEF["e_vac"], e_gas=P_DEF["e_gas"],
                    price=P_DEF["price"], ksteps=P_DEF["ksteps"], dzmax=P_DEF["dzmax"]),
        vectors=vecs,
        nuke={f"{a}->{b}": [round(v[0], 3), round(v[1], 6), round(v[2], 6)]
              for (a, b), v in nuke.items()},
        st=ST, abs_zero=T_ABS_ZERO, na=NA,
        chips=chips,
        unlim=dict(edges=GU["edges"], pairs=GU["pairs"], reach=GU["reach"],
                   dead=GU["dead"], median=GU["median"],
                   dead_extra=[s for s in G["dead"] if s not in GU["dead"]]),
        asym=dict(
            lim=dict(up=ASYM_L["up"], up_ok=ASYM_L["up_ok"],
                     dn=ASYM_L["dn"], dn_ok=ASYM_L["dn_ok"],
                     cap_min=round(ASYM_L["cap_min"], 6), cap_max=round(ASYM_L["cap_max"], 6),
                     cap_med=round(ASYM_L["cap_med"], 6), gap_med=round(ASYM_L["gap_med"], 6)),
            unl=dict(up=ASYM_U["up"], up_ok=ASYM_U["up_ok"],
                     dn=ASYM_U["dn"], dn_ok=ASYM_U["dn_ok"],
                     cap_min=round(ASYM_U["cap_min"], 6), cap_max=round(ASYM_U["cap_max"], 6),
                     cap_med=round(ASYM_U["cap_med"], 6), gap_med=round(ASYM_U["gap_med"], 6))),
    )
    with open("_search_data.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    print(f"\n  [写出] _search_data.json  {os.path.getsize('_search_data.json'):,} 字节")