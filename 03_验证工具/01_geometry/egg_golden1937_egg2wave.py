# -*- coding: utf-8 -*-
"""
egg_golden1937_egg2wave.py — 黄金极限蛋 (k_E=1.937087) 与「蛋 → 波纹盘」自然转换
================================================================================
由 egg_algorithm_comparison.py 改造：参数从八度蛋 (k_E=2) 改为黄金极限蛋 (k_E=1.937087)

【一】黄金极限蛋参数（黄金比恒等式）
------------------------------------
  k_E = R/r = z2/z1      (cos(alpha) 在分子分母抵消)
  取 z1 = 1, z2 = 1.937087:
      z0        = (1 + k_E^2)/(1 + k_E) = 1.618034 = PHI
      tan(alpha)= z1*z2*(z2-z1)/(z1+z2) = 0.618034 = 1/PHI
      alpha     = 31.717474 deg
      l_N       = 2/z0 = 1.236068 = 2/PHI

【二】Rhino 参数映射（本项目首次显式推导，经八度蛋回代校验）
----------------------------------------------------------
      b = z0            k = tan(alpha)            m = k
  校验: 八度蛋 z1=1,z2=2 → z0=5/3, tan(alpha)=2/3
        → k=2/3, b=5/3  == 项目既有代码中的常量 ✔

  黄金极限蛋 → k = 1/PHI = 0.618034, b = PHI = 1.618034, m = 1/PHI

【三】「蛋 → 波纹盘」的自然转换（本义纠正）
------------------------------------------
  ⚠️ 纠正 01_双波纹盘曲线_代码级追踪与修正.md 的错误结论。
     该文档断言「波纹盘 = 纯正弦波，与蛋形无关」，把两者割裂成
     互不相干的两个几何对象 —— 这扭曲了原始笔记的本义。

  真实关系（见 10_蛋公式转成sin波.py 的原始思路）：
     蛋形曲线由两个分量构成（Rhino 参数方程）
         径向分量  w(t) = 2 sin t / (b + sqrt(b^2 - 4k cos t))   ← 这就是波纹
         轴向分量  h(t) = 蛋的高度剖面（蛋形轮廓）
     把「径向分量」沿角度 t 展开，得到的就是波纹盘的波纹曲线。

     它不是纯正弦！分母 (b + sqrt(b^2 - 4k cos t)) 随 cos t 变化：
        t 小时分母小 → 波被抬高；t 大时分母大 → 波被压低
     结果是波峰被推向「前缘」—— 天然的蛋形不对称性被带进波形。

     这是「蛋 → 波」最自然的转换：
        不需要引入任何额外的人为正弦假设，
        不需要 R0 ± A·sin(n·t) 这种外加的对称波，
        波纹就是蛋形曲线自身的径向分量。

【四】输出
----------
  egg_golden1937_egg2wave.png — 六面板综合图
     A 黄金极限蛋闭合曲线（锥切 vs Rhino 叠加验证）
     B 蛋→波自然展开：w(t) 沿 t 展开 = 波纹
     C 蛋波 vs 纯正弦（归一化，展示不对称性）
     D 波纹盘极坐标：r(theta) = R0 + A*w_hat(n*theta)
     E 上下双盘咬合与间隙 gap(theta)
     F 谐波谱 FFT（蛋波含高次谐波，纯正弦只有基频）
"""
import sys, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from egg_curve import EggParams, EggCurve

# 全 ASCII 标签：系统 Python 的 matplotlib 缺中文字形，会渲染成方块
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


# =====================================================================
# 常量：黄金比与黄金极限蛋
# =====================================================================
PHI = (1.0 + np.sqrt(5.0)) / 2.0                                  # 1.618034
KE_GOLDEN = (PHI**2 + np.sqrt(PHI**4 + 4.0*PHI)) / (2.0*PHI)      # 1.937087
Z1, Z2 = 1.0, KE_GOLDEN

# Rhino 参数（本脚本推导的映射 b=z0, k=tan(alpha)）
K_RHINO = 1.0 / PHI          # = 0.618034 = tan(alpha)
B_RHINO = PHI                # = 1.618034 = z0
M_RHINO = 1.0 / PHI

# 波纹盘参数
R0 = 1.0            # 盘基准半径
AMP = 0.18          # 波纹振幅（相对 R0）
N_BANDS = 8         # 波纹数


# =====================================================================
# Rhino / Schauberger 参数方程（与 egg_variations 中 x_func / y_func 同形）
# =====================================================================
def radial(t, b=B_RHINO, k=K_RHINO, a=1.0):
    """
    径向分量 w(t) —— 这就是「波纹」。
    注意：在 10_蛋公式转成sin波.py 中此式被命名为 y(t)。
    分母 (b + sqrt(b^2 - 4k cos t)) 随 cos t 单调变化，
    把纯正弦改造成前陡后缓的不对称波。
    """
    return a * (2.0*np.sin(t) / (b + np.sqrt(b**2 - 4.0*k*np.cos(t))))


def axial(t, b=B_RHINO, k=K_RHINO, a=1.0, m=M_RHINO):
    """
    轴向分量 h(t) —— 蛋的高度剖面。
    与 radial(t) 配对构成蛋形闭合曲线 (radial, axial)。
    """
    s = np.sqrt(b**2 - 4.0*k)
    term1 = -((np.sqrt(1.0 + k**2) * (-s + np.sqrt(b**2 - 4.0*k*np.cos(np.pi))))
              / (2.0*k))
    term2 = ((1.0/(2.0*np.sqrt(1.0 + k**2))) *
             (((k**2 - 1.0)/k)*b + ((k**2 + 1.0)/k)*np.sqrt(b**2 - 4.0*k*np.cos(t)))) \
            - ((b*(-1.0 + k**2) + s*(1.0 + k**2)) / (2.0*k*np.sqrt(1.0 + k**2)))
    return a * (m*term1 + term2)


def golden_egg_params():
    """黄金极限蛋的 EggParams"""
    return EggParams(Z1, Z2)


# =====================================================================
# 波形分析：量化「蛋波」相对「纯正弦」的不对称性
# =====================================================================
def analyse_wave(n_sample=20000):
    """返回蛋波与纯正弦的对比指标"""
    t = np.linspace(0.0, 2.0*np.pi, n_sample, endpoint=False)
    w = radial(t)
    s = np.sin(t)

    # 去均值 + 按峰值归一化，便于形状对比
    w_c = w - np.mean(w)
    s_c = s - np.mean(s)
    w_n = w_c / np.max(np.abs(w_c))
    s_n = s_c / np.max(np.abs(s_c))

    # 波峰位置（正半周的极大值）
    half = n_sample // 2
    i_w = int(np.argmax(w_n[:half]))
    i_s = int(np.argmax(s_n[:half]))
    t_peak_w = t[i_w]
    t_peak_s = t[i_s]

    # ---- 上升 / 下降 时间（以零穿越点为界）----
    # w(0) = 0 且 w(pi) = 0 严格成立（分子 sin t = 0），
    # 所以 rise = t_peak - 0,  fall = pi - t_peak。
    # 纯正弦: rise = fall = pi/2 -> ratio = 1（对称）
    # 蛋波  : 峰位前移 -> rise < fall（前缘陡、后缘缓）
    def timing(sig):
        i_pk = int(np.argmax(sig[:half]))
        i_tr = half + int(np.argmin(sig[half:]))
        rise = t[i_pk] - t[0]
        fall = t[half] - t[i_pk]
        return rise, fall, i_pk, i_tr

    rise_w, fall_w, i_pk_w, i_tr_w = timing(w_n)
    rise_s, fall_s, i_pk_s, i_tr_s = timing(s_n)

    # ---- 峰 / 谷 幅值不对称 ----
    # ⚠️ 不用三阶矩（偏度）：w(t) 是关于 t=0 的奇函数，
    #    整周期 mean(w^3) 恒为 0，对蛋波和正弦都给 0，无区分度。
    #    改用 正峰幅值 / 负谷幅值：蛋波前尖后钝，峰应高于谷。
    crest_w = float(np.max(w_n[:half]))
    trough_w = float(abs(np.min(w_n[half:])))
    crest_s = float(np.max(s_n[:half]))
    trough_s = float(abs(np.min(s_n[half:])))

    return {
        't': t, 'w_raw': w, 's_raw': s,
        'w_n': w_n, 's_n': s_n,
        't_peak_w': t_peak_w, 't_peak_s': t_peak_s,
        'peak_shift_deg': np.degrees(t_peak_s - t_peak_w),
        'rise_w': rise_w, 'fall_w': fall_w,
        'rise_s': rise_s, 'fall_s': fall_s,
        'ratio_w': rise_w / fall_w,
        'ratio_s': rise_s / fall_s,
        'crest_trough_w': crest_w / trough_w,
        'crest_trough_s': crest_s / trough_s,
    }


def harmonic_spectrum(w_n, s_n, n_harm=9):
    """FFT 谐波幅值（归一化到基频）"""
    def spec(x):
        F = np.abs(np.fft.rfft(x)) / (len(x)/2.0)
        return F[:n_harm+1]
    Fw, Fs = spec(w_n), spec(s_n)
    return (Fw / Fw[1]), (Fs / Fs[1])     # 以基频=1 归一化


# =====================================================================
# 绘图
# =====================================================================
def main():
    ep = golden_egg_params()
    alpha_deg = np.degrees(ep.alpha)

    print("=" * 74)
    print("黄金极限蛋 Golden Limit Egg  (k_E = 1.937087)")
    print("=" * 74)
    print(f"  PHI            = {PHI:.9f}")
    print(f"  k_E  (z2/z1)   = {ep.k_E:.9f}")
    print(f"  z0             = {ep.z0:.9f}   = PHI")
    print(f"  tan(alpha)     = {np.tan(ep.alpha):.9f}   = 1/PHI")
    print(f"  alpha          = {alpha_deg:.6f} deg")
    print(f"  l_N = 2/z0     = {ep.l_N:.9f}   = 2/PHI")
    print(f"  R = {ep.R:.6f}   r = {ep.r:.6f}   R/r = {ep.R/ep.r:.6f}")
    print()
    print(f"  Rhino 映射: k = 1/PHI = {K_RHINO:.9f}")
    print(f"              b = PHI   = {B_RHINO:.9f}")
    print(f"              m = k     = {M_RHINO:.9f}")
    print(f"  判别式 b^2 - 4k = {B_RHINO**2 - 4*K_RHINO:.9f}  (须 > 0)")

    # ---- 蛋形曲线：锥切 t-参数化（基准）----
    egg = EggCurve(ep)
    x_cone, y_cone = egg.get_curve_points_t(600)

    # ---- 蛋形曲线：Rhino 参数方程 ----
    t_r = np.linspace(0.0, 2.0*np.pi, 2000)
    x_rhino_raw = radial(t_r)      # 蛋形水平宽度（径向分量）
    y_rhino_raw = axial(t_r)       # 蛋形垂直高度（轴向分量）
    # 原始 (x_raw, y_raw) 是垂直蛋，但尖朝下（t=0 在底部）。
    # 把 y 轴翻转，使蛋尖朝上，与 Cone section 同向。
    x_rhino, y_rhino = x_rhino_raw, -y_rhino_raw
    # 平移使与锥切曲线对齐（Rhino 轴向分量未居中）
    x_rhino = x_rhino - np.mean(x_rhino)
    y_rhino = y_rhino - (np.max(y_rhino) + np.min(y_rhino))/2.0 \
              + (np.max(y_cone) + np.min(y_cone))/2.0

    # ---- 波形分析 ----
    wa = analyse_wave()
    Fw, Fs = harmonic_spectrum(wa['w_n'], wa['s_n'])

    print()
    print("─" * 74)
    print("「蛋 → 波纹盘」自然转换：蛋波 vs 纯正弦")
    print("─" * 74)
    print(f"  波峰位置  蛋波 = {np.degrees(wa['t_peak_w']):7.3f} deg")
    print(f"            正弦 = {np.degrees(wa['t_peak_s']):7.3f} deg")
    print(f"  峰位前移  = {wa['peak_shift_deg']:.3f} deg   <-- 蛋形不对称带入波形")
    print(f"  上升时间  蛋波 = {wa['rise_w']:.4f} rad   正弦 = {wa['rise_s']:.4f} rad")
    print(f"  下降时间  蛋波 = {wa['fall_w']:.4f} rad   正弦 = {wa['fall_s']:.4f} rad")
    print(f"  升/降比   蛋波 = {wa['ratio_w']:.5f}  正弦 = {wa['ratio_s']:.5f}"
          f"   (正弦恒为 1 = 前后对称)")
    print(f"  峰/谷幅值比 蛋波 = {wa['crest_trough_w']:.5f}  正弦 = {wa['crest_trough_s']:.5f}")
    print(f"  2次谐波   蛋波 = {Fw[2]:.5f}    正弦 = {Fs[2]:.5f}")
    print(f"  3次谐波   蛋波 = {Fw[3]:.5f}    正弦 = {Fs[3]:.5f}")

    # =================================================================
    # 图形布局（手动 add_axes，避免 gridspec + bbox_inches 造成比例失真）
    # =================================================================
    fig = plt.figure(figsize=(19.0, 13.2))
    fig.patch.set_facecolor('white')

    COL = [0.052, 0.372, 0.692]      # 三列左边界
    WID = 0.268
    ROW1_Y, ROW2_Y = 0.575, 0.145
    HGT = 0.362

    axA = fig.add_axes([COL[0], ROW1_Y, WID, HGT])
    axB = fig.add_axes([COL[1], ROW1_Y, WID, HGT])
    axC = fig.add_axes([COL[2], ROW1_Y, WID, HGT])
    axD = fig.add_axes([COL[0], ROW2_Y, WID, HGT])
    axE = fig.add_axes([COL[1], ROW2_Y, WID, HGT])
    axF = fig.add_axes([COL[2], ROW2_Y, WID, HGT])

    GOLD = '#c8912a'
    GOLD_D = '#8c5e12'
    GOLD_L = '#f0c76a'
    EGGW = '#d1495b'      # 蛋波（砖红）
    SINE = '#5a6b7d'      # 纯正弦（灰蓝）

    # ---------- A: 黄金极限蛋闭合曲线 ----------
    axA.fill(x_cone, y_cone, color=GOLD_L, alpha=0.55, zorder=1)
    axA.plot(x_cone, y_cone, color=GOLD_D, lw=2.6, zorder=3,
             label='Cone section (t-param)')
    axA.plot(x_rhino, y_rhino, color=EGGW, lw=1.6, ls='--', alpha=0.85, zorder=4,
             label=f'Rhino (k=1/PHI, b=PHI)')
    i_tip = int(np.argmax(y_cone))
    i_blunt = int(np.argmin(y_cone))
    axA.plot([x_cone[i_tip]], [y_cone[i_tip]], 'o', color=GOLD_D, ms=8, zorder=5)
    axA.plot([x_cone[i_blunt]], [y_cone[i_blunt]], 's', color='#6a1b4d', ms=7, zorder=5)
    axA.annotate(f' sharp tip\n y={y_cone[i_tip]:.4f}',
                 xy=(x_cone[i_tip], y_cone[i_tip]),
                 xytext=(x_cone[i_tip]+0.10, y_cone[i_tip]+0.30),
                 fontsize=8.5, color=GOLD_D, fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color=GOLD_D, lw=1.1))
    axA.annotate(f' blunt end\n y={y_cone[i_blunt]:.4f}',
                 xy=(x_cone[i_blunt], y_cone[i_blunt]),
                 xytext=(x_cone[i_blunt]+0.10, y_cone[i_blunt]-0.34),
                 fontsize=8.5, color='#6a1b4d', fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color='#6a1b4d', lw=1.1))
    axA.set_aspect('equal')
    axA.grid(True, alpha=0.25, ls=':')
    axA.legend(fontsize=7.8, loc='lower left', framealpha=0.9)
    axA.set_title('A. Golden Limit Egg  (k_E = 1.937087)',
                  fontsize=11.5, fontweight='bold', pad=8)
    axA.text(0.03, 0.97,
             f'z0 = PHI = {ep.z0:.6f}\n'
             f'tan(a) = 1/PHI = {np.tan(ep.alpha):.6f}\n'
             f'a = {alpha_deg:.4f} deg',
             transform=axA.transAxes, fontsize=8, va='top',
             family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fff8e6',
                       edgecolor=GOLD, alpha=0.92))

    # ---------- B: 蛋 → 波 自然展开 ----------
    axB.axhline(0, color='gray', lw=0.8, alpha=0.6)
    t2 = np.linspace(0, 4*np.pi, 4000)
    axB.plot(t2, radial(t2), color=EGGW, lw=2.2, label='radial w(t)  = RIPPLE')
    for p in [np.pi, 2*np.pi, 3*np.pi, 4*np.pi]:
        axB.axvline(p, color='gray', lw=0.6, ls=':', alpha=0.5)
    axB.set_xlim(0, 4*np.pi)
    axB.set_xticks([0, np.pi, 2*np.pi, 3*np.pi, 4*np.pi])
    axB.set_xticklabels(['0', 'pi', '2pi', '3pi', '4pi'], fontsize=8.5)
    axB.grid(True, alpha=0.25, ls=':')
    axB.legend(fontsize=8.5, loc='upper right')
    axB.set_xlabel('t  (rotation angle)', fontsize=9.5)
    axB.set_ylabel('radial offset  w(t)', fontsize=9.5)
    axB.set_title('B. Egg -> Wave: unwrap the radial component',
                  fontsize=11.5, fontweight='bold', pad=8)
    axB.text(0.03, 0.05,
             'w(t) = 2 sin t / ( b + sqrt(b^2 - 4k cos t) )\n'
             'No artificial sine is injected.\n'
             'The ripple IS the egg radial profile.',
             transform=axB.transAxes, fontsize=7.8, va='bottom',
             family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fff0f1',
                       edgecolor=EGGW, alpha=0.9))

    # ---------- C: 蛋波 vs 纯正弦 ----------
    axC.axhline(0, color='gray', lw=0.8, alpha=0.6)
    axC.plot(wa['t'], wa['s_n'], color=SINE, lw=1.8, ls='--',
             label='pure sine  sin(t)')
    axC.plot(wa['t'], wa['w_n'], color=EGGW, lw=2.2,
             label='egg wave  w(t)')
    axC.axvline(wa['t_peak_w'], color=EGGW, lw=1.0, ls=':', alpha=0.8)
    axC.axvline(wa['t_peak_s'], color=SINE, lw=1.0, ls=':', alpha=0.8)
    axC.plot([wa['t_peak_w']], [1.0], 'o', color=EGGW, ms=7, zorder=5)
    axC.plot([wa['t_peak_s']], [1.0], 'o', color=SINE, ms=6, zorder=5)
    axC.annotate(f'{np.degrees(wa["t_peak_w"]):.1f} deg',
                 xy=(wa['t_peak_w'], 1.0), xytext=(wa['t_peak_w']-0.95, 0.86),
                 fontsize=8.5, color=EGGW, fontweight='bold')
    axC.annotate(f'{np.degrees(wa["t_peak_s"]):.1f} deg',
                 xy=(wa['t_peak_s'], 1.0), xytext=(wa['t_peak_s']+0.16, 0.93),
                 fontsize=8.5, color=SINE, fontweight='bold')
    axC.set_xlim(0, 2*np.pi)
    axC.set_xticks([0, np.pi/2, np.pi, 3*np.pi/2, 2*np.pi])
    axC.set_xticklabels(['0', 'pi/2', 'pi', '3pi/2', '2pi'], fontsize=8.5)
    axC.grid(True, alpha=0.25, ls=':')
    axC.legend(fontsize=8.5, loc='lower left')
    axC.set_xlabel('t', fontsize=9.5)
    axC.set_ylabel('normalized amplitude', fontsize=9.5)
    axC.set_title('C. Egg wave vs pure sine (asymmetry)',
                  fontsize=11.5, fontweight='bold', pad=8)
    axC.text(0.03, 0.05,
             f'crest shift    = {wa["peak_shift_deg"]:+.2f} deg\n'
             f'rise/fall      = {wa["ratio_w"]:.4f}  (sine = 1.0000)\n'
             f'crest/trough   = {wa["crest_trough_w"]:.4f}  (sine = 1.0000)\n'
             f'harmonics H2/H3 = {Fw[2]:.4f} / {Fw[3]:.4f}',
             transform=axC.transAxes, fontsize=7.8, va='bottom',
             family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fff8e6',
                       edgecolor=GOLD, alpha=0.92))

    # ---------- D: 波纹盘极坐标 ----------
    th = np.linspace(0, 2*np.pi, 4000)
    w_hat = radial(N_BANDS*th)
    w_hat = w_hat / np.max(np.abs(w_hat))
    s_hat = np.sin(N_BANDS*th)

    r_egg = R0 + AMP*w_hat
    r_sin = R0 + AMP*s_hat

    axD.plot(r_sin*np.cos(th), r_sin*np.sin(th), color=SINE, lw=1.5,
             ls='--', alpha=0.8, label='R0 + A*sin(n*th)')
    axD.plot(r_egg*np.cos(th), r_egg*np.sin(th), color=EGGW, lw=2.0,
             label='R0 + A*w_hat(n*th)')
    axD.plot(R0*np.cos(th), R0*np.sin(th), color=GOLD, lw=1.0, alpha=0.7)
    axD.set_aspect('equal')
    axD.grid(True, alpha=0.25, ls=':')
    axD.legend(fontsize=8, loc='upper right')
    axD.set_title(f'D. Ripple disc profile  (n = {N_BANDS} bands)',
                  fontsize=11.5, fontweight='bold', pad=8)
    axD.text(0.03, 0.03,
             f'R0 = {R0}   A = {AMP}   n = {N_BANDS}\n'
             'solid = egg-derived ripple\n'
             'dashed = naive sine ripple',
             transform=axD.transAxes, fontsize=7.8, va='bottom',
             family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fff0f1',
                       edgecolor=EGGW, alpha=0.9))

    # ---------- E: 双盘咬合与间隙 ----------
    up_egg = R0 + AMP*w_hat
    lo_egg = R0 - AMP*w_hat
    up_sin = R0 + AMP*s_hat
    lo_sin = R0 - AMP*s_hat

    axE.plot(th, up_sin, color=SINE, lw=1.3, ls='--', alpha=0.7)
    axE.plot(th, lo_sin, color=SINE, lw=1.3, ls='--', alpha=0.7,
             label='sine discs')
    axE.fill_between(th, lo_sin, up_sin, color=SINE, alpha=0.16)
    axE.plot(th, up_egg, color=EGGW, lw=1.9, label='egg discs')
    axE.plot(th, lo_egg, color=EGGW, lw=1.9)
    axE.fill_between(th, lo_egg, up_egg, color=EGGW, alpha=0.16)
    axE.axhline(R0, color=GOLD, lw=1.0, alpha=0.8)
    axE.set_xlim(0, 2*np.pi)
    axE.set_xticks([0, np.pi/2, np.pi, 3*np.pi/2, 2*np.pi])
    axE.set_xticklabels(['0', 'pi/2', 'pi', '3pi/2', '2pi'], fontsize=8.5)
    axE.grid(True, alpha=0.25, ls=':')
    axE.legend(fontsize=8, loc='upper right')
    axE.set_xlabel('theta', fontsize=9.5)
    axE.set_ylabel('radius', fontsize=9.5)
    axE.set_title('E. Double disc engagement & gap',
                  fontsize=11.5, fontweight='bold', pad=8)

    # 间隙对比（插图式标注）
    gap_egg = up_egg - lo_egg
    gap_sin = up_sin - lo_sin
    axE.text(0.03, 0.03,
             f'gap_egg: max {gap_egg.max():.4f}  min {gap_egg.min():.4f}\n'
             f'gap_sin: max {gap_sin.max():.4f}  min {gap_sin.min():.4f}\n'
             f'egg gap duty (<=50%) = {np.mean(gap_egg <= (gap_egg.max()*0.5))*100:.1f}%\n'
             f'sin gap duty (<=50%) = {np.mean(gap_sin <= (gap_sin.max()*0.5))*100:.1f}%',
             transform=axE.transAxes, fontsize=7.6, va='bottom',
             family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fff8e6',
                       edgecolor=GOLD, alpha=0.92))

    # ---------- F: 谐波谱 ----------
    nh = 9
    idx = np.arange(1, nh+1)
    bw = 0.38
    axF.bar(idx - bw/2, Fw[1:nh+1], bw, color=EGGW, alpha=0.85,
            label='egg wave')
    axF.bar(idx + bw/2, Fs[1:nh+1], bw, color=SINE, alpha=0.75,
            label='pure sine')
    axF.set_xticks(idx)
    axF.set_xticklabels([str(i) for i in idx], fontsize=8.5)
    axF.set_yscale('log')
    axF.set_ylim(1e-6, 2.0)
    axF.grid(True, alpha=0.25, ls=':', axis='y')
    axF.legend(fontsize=8.5)
    axF.set_xlabel('harmonic number', fontsize=9.5)
    axF.set_ylabel('|amplitude| / fundamental', fontsize=9.5)
    axF.set_title('F. Harmonic spectrum (FFT)', fontsize=11.5,
                  fontweight='bold', pad=8)
    axF.text(0.03, 0.05,
             f'egg  H2={Fw[2]:.4f}  H3={Fw[3]:.4f}\n'
             f'sine H2={Fs[2]:.2e}  H3={Fs[3]:.2e}\n'
             'Egg ripple carries real harmonics.',
             transform=axF.transAxes, fontsize=7.6, va='bottom',
             family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fff8e6',
                       edgecolor=GOLD, alpha=0.92))

    # ---------- 标题 + 底部信息栏 ----------
    fig.suptitle('Golden Limit Egg (k_E = 1.937087 = PHI root)  ->  Egg-to-Wave: '
                 'the natural ripple-disc curve',
                 fontsize=15, fontweight='bold', y=0.977)

    info = (
        "PARAM MAP (derived here, verified against the octave egg):   "
        "b = z0 = PHI = 1.618034      k = tan(alpha) = 1/PHI = 0.618034      m = k\n"
        "Octave check:  z1=1, z2=2  ->  z0=5/3, tan(a)=2/3  ->  k=2/3, b=5/3  ==  existing project constants\n"
        "CORE CLAIM:  the ripple-disc wave is NOT an injected sine.  It is the EGG curve's own radial component\n"
        "             w(t) = 2 sin t / ( b + sqrt(b^2 - 4k cos t) ),  whose denominator varies with cos t, pushing\n"
        f"             the crest {wa['peak_shift_deg']:.2f} deg forward and producing genuine harmonics "
        f"(H2={Fw[2]:.4f}, H3={Fw[3]:.4f})."
    )
    fig.text(0.052, 0.048, info, fontsize=8.6, va='bottom', ha='left',
             family='monospace', linespacing=1.65,
             bbox=dict(boxstyle='round', facecolor='#fffdf5',
                       edgecolor=GOLD, alpha=0.95, pad=0.75))

    save_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             'egg_golden1937_egg2wave.png')
    plt.savefig(save_path, dpi=155)
    plt.close()
    print()
    print(f"[saved] {save_path}")
    return save_path


if __name__ == '__main__':
    main()
