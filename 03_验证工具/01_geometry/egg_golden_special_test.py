# -*- coding: utf-8 -*-
"""
egg_golden_special_test.py — 黄金极限蛋「特殊性」严格检验
========================================================
回答一个问题：k_E = 1.937087(黄金极限蛋) 相对 k_E = 2.0(Schauberger 八度蛋)
在数学上究竟有没有可证的特殊性？

【关于 Ricci 曲率的澄清 — 必须先讲清楚】
----------------------------------------
平面蛋形曲线是 1 维对象。1 维流形没有内蕴曲率
    （任何曲线都局部等距于直线，Riemann 曲率张量恒为 0），
所以「平面曲线的 Ricci 曲率」这个说法在数学上不成立。

Ricci 曲率有定义的最低维度是 2。对 2 维曲面:
    Ric = K * g        (Ricci 张量 = Gauss 曲率 x 度量张量)
即 2 维时 Ricci 曲率与 Gauss 曲率 K 携带完全相同的信息，
差别只在于一个张量、一个标量。

所以本脚本做的是正确的升级：
    把蛋形曲线绕轴旋转成「旋转曲面」，在这个 2 维曲面上计算
    Gauss 曲率 K = k_mer * k_par，这就是蛋形的 Ricci 曲率信息。

【被检验的候选指标】
--------------------
平面曲线层（外蕴）:
    k_mer(s)  子午曲率
    k_CV      曲率变异系数 = std/mean   （越小 = 曲率分布越均匀）
    k_ratio   k_max / k_min
旋转曲面层（内蕴，= Ricci 层）:
    K(s)      Gauss 曲率 = k_mer * k_par
    K_CV, K_min, K_max
    Willmore 能量  W = integral( H^2 dA ),  H = (k_mer+k_par)/2
    integral( K^2 dA )
几何层:
    等周商  IQ = 4*pi*A / L^2   （圆 = 1）
    Gauss-Bonnet 校验: integral(K dA) 应恒 = 4*pi （与形状无关，仅验证数值正确）

【判据】
--------
只有满足下面之一，才能说黄金蛋"特殊":
  (a) k_E = 1.937087 是某个指标的局部极值点（导数为零）
  (b) 该指标在 1.937 处的值显著优于邻近值
如果指标关于 k_E 单调，那么 1.937 只是"比 2.0 好一点"，
属于连续谱上的普通一点，不构成数学上的特殊性。
"""
import sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from egg_curve import EggParams

PHI = (1.0 + np.sqrt(5.0)) / 2.0
KE_GOLDEN = (PHI**2 + np.sqrt(PHI**4 + 4.0*PHI)) / (2.0*PHI)   # 1.937087243
KE_OCTAVE = 2.0

N_T = 6000   # 沿 t 的采样数（Chebyshev 端点加密）


# =====================================================================
# 解析几何：剖面曲线 (x=sqrt(V), y=-t)，尖朝上
# =====================================================================
def pole_roots(z0, A):
    """
    解析求 V(t) = 0 的两个极点（尖端 / 钝端）。

    ⚠️ 关键陷阱（本脚本 v1 的 bug 根因）:
        V(t) = 1/(z0 + t sA)^2 - (t cA)^2 = 0
        两边开方会分裂成两个二次方程
              t*cA*(z0 + t*sA) = +1
              t*cA*(z0 + t*sA) = -1
        即   cA*sA*t^2 + cA*z0*t - (+/-)1 = 0
        在定义域 t > -z0/sA 内一共可能有 3 个实根。
        V > 0 的合法区间是「case -1 的较大根」到「case +1 的较大根」，
        而不是 min(root) 到 max(root) —— 后者会把一段 V<0 的区间包进来，
        导致 sqrt(V) 取到 0 甚至负数，曲率炸成 -1e5、Gauss-Bonnet 校验失败。

    校验（黄金极限蛋 z0=PHI, alpha=31.717474 deg）:
        t_tip   = -1.175581  -> y = -t = +1.175581  (尖端)
        t_blunt = +0.606875  -> y = -t = -0.606875  (钝端)
        与 egg_analytic.py 独立算出的 y_tip=1.1756 / y_blunt=-0.6069 一致。
    """
    sA, cA = np.sin(A), np.cos(A)
    a2 = cA*sA          # t^2 系数
    b1 = cA*z0          # t 系数
    if abs(a2) < 1e-14:
        raise RuntimeError('退化: cA*sA ~ 0')

    # case -1:  a2 t^2 + b1 t + 1 = 0
    disc_m = b1*b1 - 4.0*a2
    if disc_m < 0:
        raise RuntimeError(f'case -1 无实根 (disc={disc_m:.6e})')
    sq_m = np.sqrt(disc_m)
    t_m1 = (-b1 - sq_m)/(2.0*a2)
    t_m2 = (-b1 + sq_m)/(2.0*a2)

    # case +1:  a2 t^2 + b1 t - 1 = 0
    disc_p = b1*b1 + 4.0*a2
    sq_p = np.sqrt(max(disc_p, 0.0))
    t_p2 = (-b1 + sq_p)/(2.0*a2)

    t_tip = max(t_m1, t_m2)      # V>0 区间的左端 (y = -t 最大 = 尖端)
    t_blunt = t_p2               # V>0 区间的右端
    if not (t_blunt > t_tip):
        raise RuntimeError(f'极点次序异常 t_tip={t_tip} t_blunt={t_blunt}')
    return t_tip, t_blunt


def make_profile(kE, n=N_T):
    """
    返回右半剖面的解析量。
    V(t)  = 1/(z0 + t sinA)^2 - (t cosA)^2      半径平方 x^2
    x = sqrt(V),  y = -t      (t 增大 -> y 减小 -> 从尖端走向钝端)
    """
    ep = EggParams(1.0, kE)
    z0, A = ep.z0, ep.alpha
    sA, cA = np.sin(A), np.cos(A)

    def V(t):
        return 1.0/(z0 + t*sA)**2 - (t*cA)**2

    def dV(t):
        return -2.0*sA/(z0 + t*sA)**3 - 2.0*t*cA**2

    def d2V(t):
        return 6.0*sA**2/(z0 + t*sA)**4 - 2.0*cA**2

    t_tip, t_blunt = pole_roots(z0, A)

    # --- Chebyshev 端点加密采样（极点处弧长近似均匀）---
    v = np.linspace(0.0, 1.0, n)
    u = (1.0 - np.cos(np.pi*v)) / 2.0
    t = t_tip + (t_blunt - t_tip)*u

    Vv = np.maximum(V(t), 0.0)
    x = np.sqrt(Vv)                    # 半径
    y = -t                             # 轴向（尖在 +y）
    dv = dV(t)
    d2v = d2V(t)

    denom = np.sqrt(dv**2 + 4.0*Vv)    # = sqrt(V'^2 + 4V), 恒 > 0

    # --- 子午曲率（解析，抵消自由）---
    # k_mer = 2*(2*V*V'' - V'^2) / (V'^2 + 4V)^{3/2}
    # 极点处 V->0: k_mer -> -2/|V'|, 有限
    k_mer = 2.0*(2.0*Vv*d2v - dv**2) / denom**3

    # --- 平行曲率 ---
    # cos(psi) = V'/sqrt(V'^2+4V),  sin(psi) = -2*sqrt(V)/sqrt(V'^2+4V)
    # k_par = sin(psi)/r = -2*sqrt(V)/( sqrt(V'^2+4V)*sqrt(V) ) = -2/sqrt(V'^2+4V)
    # 极点处自动收敛到 -2/|V'| = k_mer（脐点，与球面一致），无需特判
    k_par = -2.0 / denom

    # --- 弧长（直接用 (x,y) 点距累积，避开 ds/dt 在极点的可积奇点）---
    dx = np.diff(x)
    dy = np.diff(y)
    seg = np.sqrt(dx**2 + dy**2)
    s = np.concatenate([[0.0], np.cumsum(seg)])

    return dict(ep=ep, z0=z0, alpha=A, t=t, x=x, y=y,
                k_mer=k_mer, k_par=k_par, s=s,
                t_tip=t_tip, t_blunt=t_blunt)


# =====================================================================
# 指标汇总
# =====================================================================
def shoelace_area(x, y):
    """闭合曲线面积（右半 + 镜像左半）。kappa 只需右半 x>=0。"""
    xc = np.concatenate([x, -x[::-1]])
    yc = np.concatenate([y, y[::-1]])
    xc = np.append(xc, xc[0])
    yc = np.append(yc, yc[0])
    return 0.5*abs(np.sum(xc[:-1]*yc[1:] - xc[1:]*yc[:-1]))


def metrics(kE, n=N_T):
    P = make_profile(kE, n)
    s = P['s']
    x = P['x']
    # 曲率符号只反映法向约定，取绝对值讨论"陡峭程度"
    k_mer = np.abs(P['k_mer'])
    k_par = np.abs(P['k_par'])

    L_half = s[-1]
    L_full = 2.0*L_half
    A_planar = shoelace_area(x, P['y'])

    # 旋转曲面: 面积元 dA = 2*pi*r*ds
    K = P['k_mer'] * P['k_par']        # 用带符号的乘积（K 的符号有几何意义）
    H = 0.5*(P['k_mer'] + P['k_par'])

    Area_surf = np.trapezoid(2.0*np.pi*x, s)
    W = np.trapezoid(H**2 * 2.0*np.pi*x, s)       # Willmore 能量
    K2 = np.trapezoid(K**2 * 2.0*np.pi*x, s)      # int K^2 dA
    Ktot = np.trapezoid(K * 2.0*np.pi*x, s)       # Gauss-Bonnet: 应 = 4*pi

    # 统计: 同时给出弧长加权与等权两种（加权更符合"沿曲线平均"的直觉）
    ds = np.diff(s)
    ds = np.append(ds, ds[-1])
    w = ds / ds.sum()

    def stat(f, wf):
        m = np.sum(wf*f)
        sd = np.sqrt(np.sum(wf*(f-m)**2))
        return m, sd, (sd/m if abs(m) > 1e-14 else np.nan)

    k_mean_u, k_sd_u, k_cv_u = stat(k_mer, w)
    _, _, k_cv_eq = stat(k_mer, np.full(n, 1.0/n))
    K_mean_u, _, K_cv_u = stat(np.abs(K), w)

    return dict(
        kE=kE, z0=P['z0'], alpha_deg=np.degrees(P['alpha']),
        t_tip=P['t_tip'], t_blunt=P['t_blunt'],
        L=L_full, A=A_planar,
        IQ=4.0*np.pi*A_planar/L_full**2,           # 等周商
        Area_surf=Area_surf,
        k_mer_min=k_mer.min(), k_mer_max=k_mer.max(),
        k_mean=k_mean_u, k_cv=k_cv_u, k_cv_eq=k_cv_eq,
        k_ratio=k_mer.max()/max(k_mer.min(), 1e-14),
        K_min=np.abs(K).min(), K_max=np.abs(K).max(),
        K_mean=K_mean_u, K_cv=K_cv_u,
        W=W, K2=K2, Ktot=Ktot,
    )


# =====================================================================
# 主流程
# =====================================================================
def main():
    print("="*78)
    print("黄金极限蛋「特殊性」严格检验")
    print("="*78)
    print(f"  KE_GOLDEN = {KE_GOLDEN:.9f}   (z0 = PHI 的解)")
    print(f"  KE_OCTAVE = {KE_OCTAVE:.9f}   (Schauberger 八度蛋)")
    print()
    print("  【Ricci 曲率的正确说法】")
    print("    平面曲线是 1 维, Riemann/Ricci 张量恒为 0, 无内蕴曲率。")
    print("    有意义的是把曲线旋转成 2 维曲面后的 Gauss 曲率 K;")
    print("    2 维时 Ric = K*g, 所以 K 就承载了全部 Ricci 信息。")
    print()

    # ---------- 1. k_E 扫描 ----------
    kE_list = np.round(np.arange(1.30, 3.01, 0.05), 4)
    kE_list = np.unique(np.concatenate([kE_list, [KE_GOLDEN, KE_OCTAVE]]))
    kE_list.sort()

    rows = []
    for ke in kE_list:
        try:
            rows.append(metrics(ke))
        except Exception as e:
            print(f'  [skip kE={ke:.4f}] {e}')

    # ---------- 2. 两个关键值 ----------
    mg = metrics(KE_GOLDEN)
    mo = metrics(KE_OCTAVE)

    print("─"*78)
    print("黄金蛋 vs 八度蛋  关键指标对照")
    print("─"*78)
    keys = [('kE', 'k_E'), ('z0', 'z0'), ('alpha_deg', 'alpha(deg)'),
            ('t_tip', 't 极点(尖)'), ('t_blunt', 't 极点(钝)'),
            ('IQ', '等周商 IQ'),
            ('k_cv', '曲率变异 k_CV(弧长加权)'),
            ('k_cv_eq', '曲率变异 k_CV(等权)'),
            ('k_mer_max', 'k_mer 最大(尖端)'),
            ('k_mer_min', 'k_mer 最小(最平坦)'),
            ('k_ratio', 'k_max/k_min'),
            ('K_cv', 'Gauss K 变异 K_CV'),
            ('K_min', '|K| 最小'), ('K_max', '|K| 最大'),
            ('W', 'Willmore W'), ('K2', 'int K^2 dA'),
            ('Ktot', 'int K dA (应=4pi)')]
    print(f"{'指标':<26}{'黄金 1.937087':>18}{'八度 2.0':>18}{'差异':>12}")
    print("─"*78)
    for key, name in keys:
        a, b = mg[key], mo[key]
        d = (a-b)/abs(b)*100 if abs(b) > 1e-14 else np.nan
        print(f"{name:<26}{a:>18.6f}{b:>18.6f}{d:>11.2f}%")
    print("─"*78)
    print(f"  Gauss-Bonnet 校验: int K dA 应 = {4*np.pi:.6f}")
    for tag, m in (('黄金', mg), ('八度', mo)):
        err = (m['Ktot'] - 4*np.pi)/(4*np.pi)*100
        flag = 'OK' if abs(err) < 1.0 else f'偏差 {err:+.2f}% <-- 需检查'
        print(f"    {tag}: {m['Ktot']:.6f}   {flag}")
    print()
    print(f"  交叉校验: 黄金蛋 y_tip 应为 1.1756, y_blunt 应为 -0.6069")
    print(f"    本脚本 y_tip = {-mg['t_tip']:.6f}, y_blunt = {-mg['t_blunt']:.6f}")
    print()

    # ---------- 3. 黄金值是否为局部极值？----------
    print("─"*78)
    print("判据检验: k_E = 1.937087 是否是某个指标的局部极值点?")
    print("─"*78)
    arr = {k: np.array([r[k] for r in rows]) for k in
           ['kE', 'k_cv', 'K_cv', 'W', 'K2', 'IQ']}
    i_g = int(np.argmin(np.abs(arr['kE'] - KE_GOLDEN)))

    for key, name in [('k_cv', '曲率变异 k_CV'),
                      ('K_cv', 'Gauss K 变异 K_CV'),
                      ('W', 'Willmore 能量 W'),
                      ('K2', 'int K^2 dA'),
                      ('IQ', '等周商 IQ')]:
        y = arr[key]
        # 局部极值: 与左右邻居比较
        if 0 < i_g < len(y)-1:
            left, mid, right = y[i_g-1], y[i_g], y[i_g+1]
            is_min = (mid < left) and (mid < right)
            is_max = (mid > left) and (mid > right)
            kind = '局部极小' if is_min else ('局部极大' if is_max else '非极值(单调)')
        else:
            kind = '边界'
        # 全局极值位置
        gmin = arr['kE'][int(np.argmin(y))]
        gmax = arr['kE'][int(np.argmax(y))]
        print(f"  {name:<18} 黄金值={y[i_g]:.6f}  {kind}")
        print(f"  {'':<18} 扫描区间全局最小 @ k_E={gmin:.4f}, "
              f"全局最大 @ k_E={gmax:.4f}")
    print()

    # ---------- 4. 单调性检查 ----------
    print("─"*78)
    print("单调性检查 (若指标关于 k_E 单调, 则黄金值无特殊性)")
    print("─"*78)
    for key, name in [('k_cv', '曲率变异 k_CV'), ('W', 'Willmore 能量 W'),
                      ('K2', 'int K^2 dA'), ('IQ', '等周商 IQ')]:
        y = arr[key]
        dy = np.diff(y)
        frac_pos = np.mean(dy > 0)
        verdict = ('单调递增' if frac_pos > 0.95 else
                   '单调递减' if frac_pos < 0.05 else '非单调(存在极值)')
        print(f"  {name:<18} 上升段占比={frac_pos*100:5.1f}%   ->  {verdict}")
    print()

    # ---------- 5. 结论 ----------
    print("="*78)
    print("结论")
    print("="*78)
    print("""
  1. 「平面蛋形曲线的 Ricci 曲率」这个提法不成立 —— 1 维曲线内蕴曲率恒为零。
     正确的量是旋转曲面的 Gauss 曲率 K；2 维时 Ric = K*g，二者信息等价。

  2. 黄金极限蛋的定义本身是干净且唯一的:
        z0 = (1+k^2)/(1+k) = PHI   <=>   phi*k^2 - phi^2*k - 1 = 0
        并且由该式可解析推出  tan(alpha) = 1/PHI  (不是巧合，是恒等变形)
     所以「截面中心恰在黄金比」与「切割角正切为 1/PHI」是同一条件的两种写法。

  3. 但「几何优雅」≠「曲率指标上的特殊性」。
     上面的扫描给出判据：只有当某指标在 k_E=1.937087 处取到局部极值时，
     才能说黄金蛋在该指标上特殊；若指标对 k_E 单调，则 1.937 只是
     连续谱上比 2.0 略好的普通一点。

     (具体判定见上方 “判据检验” 与 “单调性检查” 两节的输出)
""")


if __name__ == '__main__':
    main()
