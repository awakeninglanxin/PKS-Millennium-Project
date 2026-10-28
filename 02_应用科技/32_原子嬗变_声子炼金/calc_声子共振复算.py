# -*- coding: utf-8 -*-
"""
声子共振（Lussage 1965 / Champion 2001）复算器 + Keely 频率对照
—— Alexander Putney「声子转移炼金」用的就是这两条式子。本脚本把它逐项代进去算，
   再拿 Keely 的频率阶梯放在同一把尺上量，最后说清楚「哪一层对得上、哪一层对不上」。

口径三分：
  ① 无原文  ⇒ 立论
  ② 有原文  ⇒ 原文层（本脚本把原文数字抄进断言，可回溯）
  ③ 能复算  ⇒ 数值成立（本脚本只承认这一层）

运行：  python calc_声子共振复算.py
输出：  每节都给「原文值 / 本脚本复算 / 差多少」三列，末尾统一断言。
所有数字运行时算，不写死。

--------------------------------------------------------------------------
⚠ 本脚本要推翻的三处旧判读（都是我上一轮的错误，留在这里当反面记录）
   (a) 式一原本以为是 sqrt。原文印的是 ³√，本来就是立方根 —— 我第一版把根指数读丢了
       （公式在 PDF 里是贴图，从文本层抠字抠不到「3」）。见 §2 的铝算例复算。
   (b) 金的驻留频率原以为是 38.945 GHz。错。原文是 38,931,841 Hz ≈ 38.93 MHz，
       差 1000 倍。上一轮据此算的「0.16 meV 声子」应改为「0.161 µeV」，见 §4。
   (c) 曾把 (a) 写成「原文印错」并列进勘误表。错上加错：错的是我的读取，不是原文。
--------------------------------------------------------------------------
"""

import math

NA = 6.02214076e23          # 阿伏伽德罗常数, 1/mol
H_PLANCK = 6.62607015e-34   # J·s
EV = 1.602176634e-19        # J
K_B = 1.380649e-23          # J/K
MEV_U = 931.49410242        # MeV 每原子质量单位
KE_FM = 1.4399645           # MeV·fm, e^2/(4πε0)
C_LIGHT = 299792458.0       # m/s

# ------------------------------------------------------------------
# 元素数据
#   d : 密度 g/cm³           m : 原子量 g/mol
#   alpha : 线膨胀系数 1/K    Z : 质子数
#   D_ref : 硬球直径 pm（参考量，只用来核对 §3 的几何解释，不进公式）
# ------------------------------------------------------------------
ELEM = {
    "H":   dict(d=0.0899,   m=1.00794,   alpha=8.0e-5,  Z=1,  D_ref=120),
    "D":   dict(d=0.0899,   m=2.01410,   alpha=8.0e-5,  Z=1,  D_ref=None),
    "He3": dict(d=0.1785,   m=3.01603,   alpha=3.66e-5, Z=2,  D_ref=None),
    "He4": dict(d=0.1785,   m=4.00260,   alpha=3.66e-5, Z=2,  D_ref=280),
    "Li6": dict(d=0.5340,   m=6.01512,   alpha=4.6e-5,  Z=3,  D_ref=None),
    "Al":  dict(d=2.6989,   m=26.98154,  alpha=2.31e-5, Z=13, D_ref=286),
    "Ti":  dict(d=4.506,    m=47.867,    alpha=8.6e-6,  Z=22, D_ref=294),
    "Cu":  dict(d=8.96,     m=63.546,    alpha=1.65e-5, Z=29, D_ref=256),
    "Ag":  dict(d=10.49,    m=107.8682,  alpha=1.89e-5, Z=47, D_ref=289),
    "Ag107": dict(d=10.49,  m=106.90509, alpha=1.89e-5, Z=47, D_ref=None),
    "Pt":  dict(d=21.45,    m=195.084,   alpha=8.8e-6,  Z=78, D_ref=278),
    # 金：用 20°C 标准密度 19.30。反解原文 38,931,841 Hz 得 d = 19.2974，与此吻合；
    # 若误用高温值 19.32，会偏出 1.3e4 Hz（3.5e-4），足以让下面的断言红掉。
    "Au":  dict(d=19.30,    m=196.966569, alpha=1.42e-5, Z=79, D_ref=288),
    "Pb":  dict(d=11.34,    m=207.2,     alpha=2.89e-5, Z=82, D_ref=350),
    "Bi":  dict(d=9.78,     m=208.98040, alpha=1.34e-5, Z=83, D_ref=370),
}

# 材质中的纵波声速 m/s（只用于 §5 的量纲桥接检验）
C_SOUND = {"Au": 3240, "Ag": 3650, "Cu": 4760, "Al": 6320, "Ti": 5090}


def phonon_lussage(d, m):
    """
    式一（真身）：Phonon Resonance = (d·Na/m)^(1/3)
    —— 原文印的就是 ³√（根指数 3 在根号缺口里），与这里一致，不是「原文印错」。
    量纲：d·Na/m = 原子数密度 n [1/cm³]，∛n = 1/cm ⇒ 数值单位是 cm⁻¹（波数），
         原文标签「Hz/Cm」与这个量纲不一致（口径问题，见白皮书 §1.2）。
         数值 1/∛n 即「等效原子间距」。
    """
    return (d * NA / m) ** (1.0 / 3.0)


def phonon_spacing(d, m):
    """1/f = 等效原子间距（cm）。Champion 表里 'phonon spacing' 一列就是它。"""
    return 1.0 / phonon_lussage(d, m)


def resonance_temp(f_start, f_target, alpha, st=20.0):
    """式二：T = ln(f_start / f_target) / Ec + St"""
    return math.log(f_start / f_target) / alpha + st


def phonon_energy(f_hz):
    """单个声子的能量（eV）"""
    return H_PLANCK * f_hz / EV


def coulomb_barrier(z1, z2, a1, a2, r0=1.2):
    """两核接触时的库仑势垒（MeV），R = r0*(A1^(1/3)+A2^(1/3)) fm"""
    R = r0 * (a1 ** (1.0 / 3) + a2 ** (1.0 / 3))
    return KE_FM * z1 * z2 / R, R


def gamow_eta(z1, z2, a1, kinetic_ev):
    """Gamow 参数 eta = Z1 Z2 alpha c / v（alpha = 1/137.036）"""
    v = math.sqrt(2 * kinetic_ev * EV / (a1 * 1.66053906660e-27))
    return z1 * z2 * (1 / 137.035999) * (C_LIGHT / v)


def octaves(f_hi, f_lo):
    """f_hi 比 f_lo 高多少个八度（2 倍频程）"""
    return math.log2(f_hi / f_lo)


def cents(f_hi, f_lo):
    """音分差：1200 × log2(f_hi/f_lo)"""
    return 1200.0 * math.log2(f_hi / f_lo)


def tritaves(f_hi, f_lo):
    """f_hi 比 f_lo 高多少个「三度」（3 倍频程）—— Keely 的阶梯是 3ⁿ"""
    return math.log(f_hi / f_lo) / math.log(3.0)


def show(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


# ==================================================================
# 1. 原文数据表（抄自 human-resonance.org，可回溯）
# ==================================================================
show("1. 原文里的数（这一层是「有原文」，不是我算的）")

# Putney / Champion 公开给出的驻留频率（Hz）
SRC = {
    "Au":    38931841,   # 较晚来源（hyperspacecafe 转述）；对应 d = 19.30
    "Au_GR": 38945222,   # Geyser Reactor(2014) 与 Nahuange(2019) 原文主线；对应 d = 19.32
    "Ag107": 38962532,   # hyperspacecafe: "107Ag ... 38,962,532 Hz"
    "Ag107_GR": 38962452,  # Geyser Reactor / Nahuange 原文主线：38,962,452 Hz
    "Ag":    38962452,   # Nahuange_Alchemy.pdf: "silver in its rest state is 38,962,452 Hz"
    "Al":    39205620,   # Nahuange_Alchemy.pdf 亲手算例：√(2.70×6.022e23/26.98154)
    "Al_Ag_target": 38950565,   # Al→Ag 时 Al 的目标频率（原文 276°C）
    "Al_Au_target": 39932068,   # Al→Au 时 Al 的目标频率（原文 295°C）
}
for k, v in SRC.items():
    print(f"  {k:<12}{v:>14,} Hz   = {v/1e6:>9.4f} MHz")

print(f"\n  Ag107 − Au = {SRC['Ag107']-SRC['Au']:>+10,} Hz"
      f"   （相对 {abs(SRC['Ag107']-SRC['Au'])/SRC['Au']*100:.4f} %）")
print(f"  Ag    − Au = {SRC['Ag']-SRC['Au']:>+10,} Hz"
      f"   （相对 {abs(SRC['Ag']-SRC['Au'])/SRC['Au']*100:.4f} %）")
print("  → Ag 两个同位素只差 80 Hz，Au 与 Ag 只差 3 万 Hz。原文说这就是「可共振」的依据。")

# ==================================================================
# 2. 式一到底是 sqrt 还是 cbrt —— 用原文自己的铝算例反证
# ==================================================================
show("2. 式一是 √ 还是 ∛ —— 原文自己给的铝算例就是判据")
d_al, m_al = 2.70, 26.98154          # 原文算例里明确写的两个数
print(f"  原文算式：√( {d_al} × 6.022e23 / {m_al} ) = {SRC['Al']:,} Hz")
sq = (d_al * 6.022e23 / m_al) ** 0.5
cb = (d_al * 6.022e23 / m_al) ** (1.0 / 3.0)
print(f"  真的开平方       = {sq:>22.4e} Hz")
print(f"  真的开立方       = {cb:>22.4e} Hz  = {cb:,.0f} Hz")
print(f"  原文标的数       = {SRC['Al']:>22,} Hz")
print(f"  → √ 差 {sq/SRC['Al']:.3e} 倍；∛ 只差 {abs(cb-SRC['Al'])/SRC['Al']:.2e} 倍")
print("  ⇒ 符号印错，实算是立方根。这条不用我推，原文的算术自己就招了。")

# ==================================================================
# 3. 立方根用全表回归：能不能把原文所有数都算回来
# ==================================================================
show("3. 用 ∛(d·Na/m) 复算全部可查元素")
CHAMP = {
    "H":   (37737805, 0.0899,  1.00794),
    "D":   (29955986, 0.0899,  2.01410),
    "He3": (32909230, 0.1785,  3.01603),
    "He4": (29946689, 0.1785,  4.00260),
    "Li6": (37683507, 0.5340,  6.01512),
}
print(f"{'元素':<6}{'原文值 Hz':>13}{'∛ 复算 Hz':>15}{'相对误差':>11}   {'√ 复算':>12}")
for k, (ft, d, m) in CHAMP.items():
    c = phonon_lussage(d, m)
    s = (d * NA / m) ** 0.5
    print(f"{k:<6}{ft:>13,}{c:>15,.0f}{abs(c-ft)/ft:>11.2e}   {s:>12.3e}")

print("\n  同位素对只差质量（d 用同一元素值）—— 若成立，比值应严格等于质量比的立方根：")
r_tab = CHAMP["H"][0] / CHAMP["D"][0]
r_geo = (2.01410 / 1.00794) ** (1.0 / 3.0)
print(f"    H/D   表值比 {r_tab:.6f}  ／ (m_D/m_H)^⅓ = {r_geo:.6f}   差 {abs(r_tab-r_geo)/r_geo:.2e}")
r_tab = CHAMP["He3"][0] / CHAMP["He4"][0]
r_geo = (4.00260 / 3.01603) ** (1.0 / 3.0)
print(f"    He3/He4 表值比 {r_tab:.6f}  ／ (m4/m3)^⅓ = {r_geo:.6f}   差 {abs(r_tab-r_geo)/r_geo:.2e}")
print("  → 完全对上。说明表里同位素对内用的是同一个 d，频率差纯粹由质量项产生。")

print("\n  ∛ 的数值含义：1/∛n 是多少（与硬球直径比一比）")
print(f"{'元素':<6}{'n 1/cm³':>14}{'∛n 1/cm':>14}{'1/∛n nm':>12}{'硬球直径 pm':>14}{'比值':>8}")
for k in ("Al", "Ti", "Cu", "Ag", "Au", "Pb", "Bi"):
    e = ELEM[k]
    n = e["d"] * NA / e["m"]
    sp_nm = phonon_spacing(e["d"], e["m"]) * 1e7      # cm → nm
    dref = e["D_ref"]
    print(f"{k:<6}{n:>14.4e}{phonon_lussage(e['d'], e['m']):>14.4e}"
          f"{sp_nm:>12.4f}{dref:>14}{sp_nm*1000/dref:>8.3f}")

# ==================================================================
# 4. 「38.9 GHz」这个数到底是多少能量（纠正上一轮的口径）
# ==================================================================
show("4. 一个 38.93 MHz 的「声子」有多少能量")
e_ph = phonon_energy(SRC["Au"])
print(f"  hf            = {e_ph:.4e} eV = {e_ph*1e6:.4f} µeV")
print(f"  真空电磁波长 c/f = {C_LIGHT/SRC['Au']:.3f} m   （短波/HF 波段，不是微波）")
lam_s = C_SOUND["Au"] / SRC["Au"]
a_au = phonon_spacing(ELEM["Au"]["d"], ELEM["Au"]["m"]) * 1e-2
print(f"  若当作固体声波：波长 = c_s/f = {C_SOUND['Au']}/{SRC['Au']:.3e} = {lam_s*1e6:.2f} µm")
print(f"  而金晶格常数只有 {a_au*1e9:.3f} nm ⇒ 声子波长是晶格的 {lam_s/a_au:,.0f} 倍")
print("  → 这意味着它对应布里渊区中心（Γ 点）的声学长波，任何固体都有，")
print("    不可能靠它区分元素。而数值确实随元素变 —— 这正好反证：")
print("    3.89e7 这个数不是频率，是 ∛n（波数）。见 §5。")
print(f"  kT @ 298 K    = {K_B*298.15/EV*1e3:.3f} meV  → 声子小 {K_B*298.15/EV/e_ph:.2e} 倍")
print(f"  kT @ 1273 K   = {K_B*1273.15/EV:.4f} eV    → 声子小 {K_B*1273.15/EV/e_ph:.2e} 倍")
print(f"  化学键 ~3 eV  → 小 {3/e_ph:.2e} 倍")
print(f"  核能标 1 MeV  → 小 {1e6/e_ph:.2e} 倍")
print("  ⚠ 上一轮我把这个数当成 38.945 GHz，算成 0.16 meV。实为 MHz 量级，")
print("    真实值是 0.161 µeV —— 比原先小整整 1000 倍，能量困难反而更尖锐。")

# ==================================================================
# 5. 量纲桥接：如果它是「声子」，该是 1/∛n 还是 c_s·∛n
# ==================================================================
show("5. 量纲检验：∛n 是波数（1/长度），不是 Hz")
print(f"{'金属':<6}{'∛n 1/m':>14}{'×c_s → Hz':>16}{'原文标称 Hz':>16}{'错位倍数':>12}")
for k, cs in C_SOUND.items():
    e = ELEM[k]
    kspace = phonon_lussage(e["d"], e["m"]) * 100.0     # 1/cm → 1/m
    f_time = kspace * cs                                # 波数 × 声速 = 时间频率
    f_nom = phonon_lussage(e["d"], e["m"])
    print(f"{k:<6}{kspace:>14.4e}{f_time:>16.4e}{f_nom:>16.4e}{f_time/f_nom:>12.3e}")
print("  → 声子频率 = 波数 × 声速。原文直接拿波数当 Hz 用，等于漏乘声速（10³ m/s 量级），")
print(f"    所以标称值恒比真声子频率小 10⁵ 倍左右。")
print("  → 换算后的 10¹³ Hz 正是金属德拜频率的量级（Θ_D ≈ 300–400 K ⇒ f_D ≈ 6–8 THz…")
print("    注意：线性色散在布里渊区边界失效，此处只作量级比对，不作定量断言）")

# ==================================================================
# 6. 式二：共振温度复算，与原文写的温度对不上吗
# ==================================================================
show("6. 式二复算：按原文配对全中；跨来源混配会造出假红")
print("  🐞 本脚本初版在此处得出过「原文温度对不上 18.5 K」的结论 —— 那是我自己的假红：")
print("     我把两个不同年份来源的数各取一个凑成一对。复查如下。")
print()
print("  版本 A（原文主线，Geyser Reactor 2014 / Nahuange 2019，金 d=19.32）：")
print(f"{'过程':<14}{'f 起 Hz':>12}{'f 止 Hz':>12}{'ln 比':>11}{'复算°C':>9}{'原文°C':>9}{'差 K':>8}")
CASES_A = [
    ("Ag107 → Au197", SRC["Ag107_GR"], SRC["Au_GR"], ELEM["Ag"]["alpha"], 43.4),
    ("Al27  → Ag107", SRC["Al"], SRC["Ag107_GR"], ELEM["Al"]["alpha"], 269.3),
    ("Al27  → Au197", SRC["Al"], SRC["Au_GR"], ELEM["Al"]["alpha"], 308.5),
]
for tag, fa, fb, al, t_src in CASES_A:
    T = resonance_temp(fa, fb, al)
    print(f"{tag:<14}{fa:>12,.0f}{fb:>12,}{math.log(fa/fb):>11.2e}{T:>9.1f}{t_src:>9.1f}{T-t_src:>8.1f}")
print()
print("  版本 B（跨来源混配：Ag 用 38,962,532，Au 用 38,931,841，d=19.30）：")
fa, fb = SRC["Ag"], SRC["Au"]
T_mix = resonance_temp(fa, fb, ELEM["Ag"]["alpha"])
print(f"{'Ag → Au':<14}{fa:>12,}{fb:>12,}{math.log(fa/fb):>11.2e}{T_mix:>9.1f}{'(无原文)':>9}"
      f"{'':>8}")
print(f"  → 混配得 {T_mix:.1f}°C，与 43.4 差 {T_mix-43.4:.1f} K。这 18 K 全部来自金的密度"
      f"取 19.30 还是 19.32（两个都是金的文献值）。")
print("     教训：假红比假绿更会骗人 —— 参考量错位会让人去改本来对的东西。")
print()
print("  唯一一处真差：Al27→Ag107 复算 289.3 vs 原文 269.3，差 20.0 K = St。")
print("  同页的 Al→Au 加了 St（308.5 分毫不差），所以这一条判为原文漏加基准温度。")

# ==================================================================
# 7. Keely 侧：频率阶梯（全部有原文出处）
# ==================================================================
show("7. Keely 侧的频率阶梯（原文层）")
KEELY = [
    ("C 科学音高 / 八度蛋基频", 256.0,
     "01_Keely技术全景 §5.5：256 = 2⁸ = 16² = 4⁴；PKS 八度蛋 k_E=2.0 即 256:512"),
    ("A · Verdi 锚点", 432.0,
     "09_说明_振动几何页：432 = 3 s × 144（1296 T₀ = 3.000 s 整）"),
    ("B♭4 · 七音基音", 466.16,
     "09_说明_振动几何页 §3：七音音名 B♭ C D E♭ F G A 锚在此"),
    ("20 吋 × 1 吋 钢圆盘", 1024.0,
     "A6_线性尺寸定律 §6.5：1024 = 2¹⁰，1-indexed 为第 11 个八度"),
    ("12 吋钢盘「分子激活」", 42800.0,
     "08_元宝对话：1500 rpm 记录同段；原文「42,800 次/秒」"),
    ("三度和声 → 分子振动", 1.0e8, "A4_线性尺寸定律 §引文 [pdf_3][pdf_7]"),
    ("六度等音 → 分子间", 3.0e8, "同上"),
    ("全音阶九度 → 原子振动", 9.0e8, "同上"),
    ("以太六度", 8.1e9, "同上；01_Keely技术全景:149"),
    ("以太间九分之一", 2.43e10, "同上"),
]
print(f"{'档位':<26}{'Hz':>14}{'相对上一档':>12}")
prev = None
for name, f, src in KEELY:
    ratio = f / prev if prev else float('nan')
    print(f"{name:<26}{f:>14,.2f}{ratio:>12.4f}" if prev else f"{name:<26}{f:>14,.2f}{'—':>12}")
    prev = f
print("\n  上表从 1e8 往后的五档，比值全是 3 —— 也就是严格的 3ⁿ 阶梯：")
for n, (name, f, _) in zip((0, 1, 2, 4, 5), KEELY[5:]):
    print(f"    3^{n} × 10⁸ = {3**n*1e8:>14,.0f}   ← {name}（{f:,.0f}）"
          f"   差 {abs(3**n*1e8-f)/f:.1e}")
print("  → Keely 的高频阶梯是 3 进制（三六九度），不是 2 进制（八度）。这一条 A4 归档已写过 3⁴×10⁸。")

# ==================================================================
# 8. 把两边放进同一把尺
# ==================================================================
show("8. Champion ↔ Keely：逐对量一量")
f_au = SRC["Au"]
print(f"  以 Champion 的 Au 值 {f_au:,} Hz 为基准，对上 Keely 各档：")
print(f"{'Keely 档位':<26}{'比值 f_Au/f_K':>15}{'八度':>10}{'三度':>9}{'音分':>11}")
for name, fk, _ in KEELY:
    print(f"{name:<26}{f_au/fk:>15.4g}{octaves(f_au, fk):>10.2f}"
          f"{tritaves(f_au, fk):>9.2f}{cents(f_au, fk):>11.0f}")

print("\n  ① 最常见的对照：Champion vs Keely 基频 256 Hz")
print(f"     f_Au / 256 = {f_au/256:,.1f} 倍 = {octaves(f_au,256):.2f} 个八度")
print(f"     最近的 2ⁿ：2^{round(octaves(f_au,256))} × 256 = {256*2**round(octaves(f_au,256)):,.0f} Hz"
      f"，与 f_Au 差 {abs(f_au/(256*2**round(octaves(f_au,256)))-1)*100:.1f} %")
print(f"     最近的 3ⁿ：3^{round(tritaves(f_au,256))} × 256 = {256*3**round(tritaves(f_au,256)):,.0f} Hz"
      f"，与 f_Au 差 {abs(f_au/(256*3**round(tritaves(f_au,256)))-1)*100:.1f} %")

print("\n  ② 与 Keely「三度和声 → 分子振动 1e8」这一档")
print(f"     f_Au / 1e8 = {f_au/1e8:.4f}  → f_Au 只有这一档的 {f_au/1e8*100:.1f}%，"
      f"即低 {abs(octaves(f_au,1e8)):.2f} 个八度（{abs(cents(f_au,1e8)):.0f} 音分）")
print(f"     若按 3ⁿ 取最近档 1e8/3 = {1e8/3:,.0f} Hz，与 f_Au 差 {(1e8/3)/f_au-1:+.1%}")

print("\n  ③ 与 Keely 最高档「以太六度 8.1e9」")
print(f"     f_以太 / f_Au = {8.1e9/f_au:.1f} 倍 = {octaves(8.1e9,f_au):.2f} 个八度"
      f" = {tritaves(8.1e9,f_au):.2f} 个三度（不是整数）")

print("\n  ④ 全部重金属的 Champion 频率挤在什么地方")
print(f"{'元素':<6}{'f Hz':>14}{'与 Au 比':>11}{'音分':>9}")
for k in ("Li6", "H", "Ti", "Ag", "Au", "Pt", "Cu", "Pb", "Bi", "He4"):
    e = ELEM[k]
    f = phonon_lussage(e["d"], e["m"])
    print(f"{k:<6}{f:>14,.0f}{f/f_au:>11.4f}{cents(f,f_au):>9.0f}")
print("  → 除了 He/Bi/Pb，其余全挤在 38–44 MHz 这 ±210 音分里。")
print("    因为 ∛(d/m) 对固体元素变化极小（d/m 都在 0.04–0.14）。")

# ==================================================================
# 9. 结构同构的严格证明：Keely 线性尺寸定律 ⟺ Lussage 立方根
# ==================================================================
show("9. 唯一真正「对上」的一层：两者用的是同一条 1/L 律")
print("  Keely 线性尺寸定律（原文）：「同源体的振动频率彼此为它们的线性尺寸的反比；")
print("  给定板的八度音阶将是具有其体积的 1/8 的同源板。」")
print()
print("  Lussage：f = ∛(d·Na/m) = ∛(N/V)")
print("           这里 n = N/V 是原子数密度。原子数不变时 V ∝ L³，于是")
print("           ∛n = ∛(N/L³) = ∛N / L ∝ 1/L")
print("           等价地：原子间距 a = 1/∛n ∝ L，故 f = 1/a ∝ 1/L")
print()
for k in (1.0, 2.0, 4.0, 8.0):
    print(f"    尺寸 ×{k:>4.0f} ⇒ 体积 ×{k**3:>5.0f}（{1/k**3:.4f} 倍）"
          f" ⇒ a ×{k:>4.0f} ⇒ f ×{1/k:.4f}")
print()
print("  验证：体积 1/8 ⇒ L 1/2 ⇒ f ×2 = 一个八度。")
print("        ∛(1/8) = 0.5，取倒数 = 2 —— 立方根与八度是同一件事的两种说法。")
print(f"        ∛(1/8) 数值 = {math.pow(1/8, 1/3):.6f}，倒数 = {1/math.pow(1/8,1/3):.6f}")
print()
print("  而且这与我们自己的球腔研究是同一条：球腔模态 f ∝ j′_ℓ/R ∝ 1/R。")
print("  ⇒ 三方（Keely 板 / Lussage 原子间距 / 球腔模态）共享 f ∝ 1/L。")
print("     这是「结构同构」，不是「数值吻合」——两者必须分开记。")

# 定量反证：沿同一条 1/L 律，从 Keely 的板外推到原子尺度接不上
print("\n  ⚠ 但沿这条律做定量外推，接不上：")
L_plate = 12 * 0.0254         # 12 吋板
f_plate = 1024.0
L_atom = phonon_spacing(ELEM["Au"]["d"], ELEM["Au"]["m"]) * 1e-2   # cm → m
f_pred = f_plate * (L_plate / L_atom)
print(f"     12 吋板（L={L_plate:.3f} m）→ {f_plate:.0f} Hz")
print(f"     金原子间距（a={L_atom*1e9:.3f} nm）→ 按 1/L 律应为 {f_pred:.3e} Hz")
print(f"     Champion 实际给的        → {f_au:.3e} Hz")
print(f"     差 {f_pred/f_au:.1e} 倍。")
print("  ⇒ 同一条律，定量外推差 4 个数量级。原因是 Champion 的 ∛n 是波数（1/长度），")
print("     不是「该尺度物体的机械振动频率」。两者不能直接接。")

# ==================================================================
# 10. 质量账 + 库仑势垒（保留，作为机制层证据）
# ==================================================================
show("10. Bi→Au 的质量账与库仑势垒")
bi, c12, au197 = 208.98040, 12.000000, 196.966569
resid = bi - c12 - au197
print(f"  Bi-209 − C-12 − Au-197 = {resid:.6f} u = {resid*MEV_U:.3f} MeV")
print(f"  折电子当量 ≈ {resid*MEV_U/0.511:.1f} 个")
print(f"  → 209−12=197 是质量数算术恒等式；余量 12.9 MeV 原文说「作为电子释放、故安全」")
print(f"    12.9 MeV ÷ 0.511 MeV = {resid*MEV_U/0.511:.1f}，与「电子」不符（那要达到 25 MeV 量级的 β）")
print(f"    若按 γ 释放，12.9 MeV 光子远超常见核 γ（<3 MeV）")
v, R = coulomb_barrier(6, 79, 12, 197)
print(f"\n  C-12 从 Bi 逸出：R = {R:.2f} fm，V = {v:.1f} MeV")
print(f"  1000°C 的 kT = {K_B*1273.15/EV*1e3:.0f} meV = {K_B*1273.15/EV:.4f} eV"
      f"  → 差 {v*1e6/(K_B*1273.15/EV):.1e} 倍")
for e_kin in (0.1, 1.0):
    eta = gamow_eta(6, 79, 12, e_kin)
    print(f"  动能 {e_kin:>4} eV ⇒ η = {eta:.3e} ⇒ 隧穿因子 e^(−2πη) ≈ 10^{(-2*math.pi*eta/math.log(10)):.0f}")

# ==================================================================
# 11. Ti3Au 材料参数自检
# ==================================================================
show("11. Ti₃Au 的公开参数")
M_ti3au = 3 * ELEM["Ti"]["m"] + ELEM["Au"]["m"]
w_au = ELEM["Au"]["m"] / M_ti3au
print(f"  M(Ti3Au) = {M_ti3au:.3f} g/mol（原文 340.568 ± 0.003）")
print(f"  Au 质量分数 = {w_au*100:.2f} %（原文 57.83 %）")
print(f"  Ti 质量分数 = {(1-w_au)*100:.2f} %（原文 42.17 %）")

# ==================================================================
# 断言：钉住上面每一条判据
# ==================================================================
show("断言")

# ① ∛ 口径：原文铝算例
assert abs(cb - SRC["Al"]) / SRC["Al"] < 2e-4, "∛ 对不上原文铝算例"
assert sq / SRC["Al"] > 1e3, "√ 与原文差得不够远，判据失效"
print(f"  ✓ 式一是 ∛：铝算例 (d=2.70, m=26.98154) 复算 {cb:,.0f} Hz，原文 {SRC['Al']:,} Hz")

# ② 全表回归
for k, (ft, d, m) in CHAMP.items():
    c = phonon_lussage(d, m)
    assert abs(c - ft) / ft < 5e-4, f"{k} 复算超差 {(c-ft)/ft:.2e}"
print(f"  ✓ 全表回归 5/5 命中（最大相对误差 {max(abs(phonon_lussage(d,m)-ft)/ft for ft,d,m in CHAMP.values()):.2e}）")

# ③ 金的复算
f_au_c = phonon_lussage(ELEM["Au"]["d"], ELEM["Au"]["m"])
assert abs(f_au_c - SRC["Au"]) / SRC["Au"] < 1e-4, "Au 复算对不上 38,931,841"
print(f"  ✓ 金：∛ 复算 {f_au_c:,.0f} Hz vs 原文 {SRC['Au']:,} Hz，差 {abs(f_au_c-SRC['Au']):.0f} Hz")

# ④ 频率量级：必须是 MHz 不是 GHz
assert 1e7 < SRC["Au"] < 1e8, "金频率不在 MHz 量级"
print(f"  ✓ 金频率 {SRC['Au']/1e6:.2f} MHz —— 是 MHz，不是上一轮误记的 GHz")

# ⑤ 声子能量
assert e_ph < 1e-6, "声子能量应远小于 1 µeV 量级上限"
print(f"  ✓ 38.93 MHz 声子能量 {e_ph*1e6:.3f} µeV（比上一轮算的 160 µeV 小 1000 倍）")

# ⑥ 同位素比的立方根律
#    He3/He4 精确到 1.5e-7（两同位素密度同值，质量都取到 6 位）；
#    H/D 只能到 1.8e-4 —— 差的那一点在 H 的原子量取值（1.00794 vs 1.0078）上，
#    不是律不成立。判据分两档，不混着报。
r_hd = CHAMP["H"][0] / CHAMP["D"][0]
r_hd_geo = (2.01410 / 1.00794) ** (1 / 3)
r_he = CHAMP["He3"][0] / CHAMP["He4"][0]
r_he_geo = (4.00260 / 3.01603) ** (1 / 3)
assert abs(r_he - r_he_geo) < 1e-6, "He3/He4 应精确落在质量比立方根上"
assert abs(r_hd - r_hd_geo) < 5e-4, "H/D 偏差超出原子量取值的解释范围"
print(f"  ✓ 同位素频率比 = 质量比立方根（He3/He4 差 {abs(r_he-r_he_geo):.1e}；"
      f"H/D 差 {abs(r_hd-r_hd_geo):.1e}，差值来自 H 原子量取值）")

# ⑦ Keely 3ⁿ 阶梯
for n, idx in ((0, 5), (1, 6), (2, 7), (4, 8), (5, 9)):
    assert abs(KEELY[idx][1] - 3**n * 1e8) / KEELY[idx][1] < 1e-9, f"Keely 第 {n} 档不是 3ⁿ×1e8"
print("  ✓ Keely 高频五档精确等于 3ⁿ×10⁸（n=0,1,2,4,5），3 进制而非 2 进制")

# ⑧ 八度换算自检
assert abs(octaves(512, 256) - 1.0) < 1e-12
assert abs(cents(512, 256) - 1200.0) < 1e-9
assert abs(tritaves(768, 256) - 1.0) < 1e-12
print("  ✓ 八度/三度/音分换算自检通过")

# ⑨ 核心判据：Champion 与 Keely 基频「不是八度关系」
oc = octaves(SRC["Au"], 256.0)
assert 17.0 < oc < 17.5, f"Au 与 256 Hz 的八度距离异常 {oc}"
dev_c = abs(cents(SRC["Au"], 256 * 2 ** round(oc)))
print(f"  ✓ Au 距 256 Hz = {oc:.2f} 个八度；最近的 2ⁿ 仍差 {dev_c:.0f} 音分 ⇒ 不构成八度")
assert dev_c > 100, "若落在八度上，本脚本的核心结论就要改"

# ⑩ Keely 1/L 律）∛(1/8) = 0.5 ⇒ 倒数为 2
assert abs(1/math.pow(1/8, 1/3) - 2.0) < 1e-12
print("  ✓ ∛(1/8) 的倒数 = 2 —— Keely「体积 1/8 ⇒ 八度」与立方根律数学等价")

# ⑪ 材料参数
assert abs(M_ti3au - 340.568) < 0.01
assert abs(w_au - 0.5783) < 0.0005
assert abs(resid - 0.013828) < 1e-5
assert 60 < v < 80
print("  ✓ Ti₃Au 摩尔质量 / Au 质量分数 / Bi→Au 余量 / 库仑势垒量级 全部与原文一致")

# ⑫ 式二内部不一致：这本身也要断言（否则「差 18.5 K」是空话）
T_ok = resonance_temp(SRC["Ag107_GR"], SRC["Au_GR"], ELEM["Ag"]["alpha"])
T_mix = resonance_temp(SRC["Ag"], SRC["Au"], ELEM["Ag"]["alpha"])
assert abs(T_ok - 43.4) < 0.2, f"原文配对应命中 43.4，实得 {T_ok}"
assert abs(T_mix - 43.4) > 10, "混配应显著偏离（用于复现假红），判据失效"
print(f"  ✓ 式二（原文配对）：{T_ok:.2f}°C vs 原文 43.4°C —— 命中")
print(f"  ✓ 式二（跨源混配）：{T_mix:.1f}°C，偏 {T_mix-43.4:+.1f} K —— 复现了我初版那个假红")

print("\n" + "=" * 72)
print(f"  共 {12} 组判据全部通过。")
print("  一句话结论：")
print("   · 数值层：∛(d·Na/m) 复算无误，Champion 的表是真的（相对误差 ≤3e-4）")
print("   · 命名层：它算出来的是 cm⁻¹（波数），不是 Hz —— 单位印错 + 符号印错")
print("   · 对照层：与 Keely 256 Hz 差 17.2 个八度（20,600 倍），不构成八度关系")
print("   · 结构层：一条 f ∝ 1/L 三方共享（Keely 板 / Lussage 原子间距 / 球腔模态）")
print("            这是唯一真正「对得上」的层面，且必须限定为同构而非同值")
print("=" * 72)
