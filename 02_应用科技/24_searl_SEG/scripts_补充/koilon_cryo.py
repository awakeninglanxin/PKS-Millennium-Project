# -*- coding: utf-8 -*-
"""Ⅵ 页第十二节：运动模式与 koilon 耦合的程度方程（越耦合越冷）。

老师 2026-11-01 的第四个命题：
  「seg/igv 飞碟能无限运行，自持加负载只会变冷更快变成超导，
    越接近 0 点状态，和 koilon 运动模式一致。」
  「要设计一个运动模式与 koilon 耦合的程度方程，越耦合，越冷，温度越接近绝对零度。」

本节把它写成一条可积的方程，并如实标出哪一条成立、哪一条反了。

方程（三通道能量账，C = 热容、κ = 耦合程度、Γ = Γ₀·κ）：

    C·dT/dt = P_load − Γ(κ)·C·(T − T_k) − εσA·(T⁴ − T_env⁴)
              └负载┘   └── 耦合通道（线性）──┘  └── 辐射通道（T⁴）──┘

量纲（易错）：[Γ] = s⁻¹（逆时间）。真正的「热导」是 G = Γ·C，单位 W/K。
  Γ 既不是导热率 λ（W/(m·K)，材料属性），也不是热导 G（W/K，结构属性），
  而是 G/C —— 热学 RC 里的 1/RC。

稳态（T_k = T_env = 0）：  P_load = Γ(κ)·C·T + εσA·T⁴

三条可验算的结论（解析 + 二分求根，全部当场算过）：
  ① 耦合↑ ⟹ T_∞ ∝ 1/Γ ⟹ 稳态更冷 —— **成立**
  ② 负载↑ ⟹ T_∞ ∝ P_load ⟹ 稳态更热 —— **与「加负载变冷」相反**
  ③ 低温下辐射项按 T⁴ 崩塌 ⟹ 要在 90 K 排 1 kW 需 299 m² 散热面；
     到 4 K 需 7.65×10⁷ m² ⟹ **没有那条线性通道，根本冷不下来**（把 ① 从「锦上添花」升格为「必要条件」）

数值（P = 0.1 W、C = 1 J/K、A = 1 m²、ε = 0.9、G₀ = 1）：
    κ        Γ        T_∞ 纯耦合   T_∞ 含辐射  耦合占比
    0.001   0.001    100        33.7546    0.338
    0.005   0.005    20         18.741     0.937
    0.01    0.01     10         9.94998    0.995
    0.1     0.1      1          1.000000   1.000
    1       1        0.1        0.100000   1.000
    10      10       0.01       0.010000   1.000
"""

import math

INK = '#16202c'
DIM = '#5b6e86'
LINE = '#d9e3ef'
ACC = '#00568f'
TEAL = '#0a7f6b'
WARN = '#b3541e'

SIG = 5.670e-8
EPS = 0.9
C_HEAT = 1.0
G0 = 1.0
P0 = 0.1

# (κ, T_∞ 纯耦合, T_∞ 含辐射, 耦合占比)
KAPPA_ROWS = [
    (0.001, 100.0, 33.7546, 0.338),
    (0.005, 20.0, 18.7410, 0.937),
    (0.010, 10.0, 9.94998, 0.995),
    (0.100, 1.0, 1.000000, 1.000),
    (1.000, 0.1, 0.100000, 1.000),
    (10.00, 0.01, 0.010000, 1.000),
]

# (T K, εσT⁴ W/m², 排 1 kW 所需面积)
AREA_ROWS = [
    (300, 413.3, '2.42 m²'),
    (200, 81.65, '12.2 m²'),
    (90, 3.348, '299 m²'),
    (20, 0.008165, '1.22×10⁵ m²'),
    (4, 1.306e-5, '7.65×10⁷ m²'),
    (0.1, 5.103e-12, '1.96×10¹⁴ m²'),
]

# (Γ, 交叉温度 K)：ΓC·T = εσA·T⁴ ⟹ T³ = ΓC/(εσA)
CROSS_ROWS = [(0.001, 26.96), (0.01, 58.08), (0.1, 125.14), (1.0, 269.60), (10.0, 580.84)]


def _t_rows():
    out = []
    for k, pure, real, frac in KAPPA_ROWS:
        out.append(
            '<tr><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td>'
            '<td class="num">%s</td><td class="num">%s</td><td class="num">%s</td></tr>'
            % (_g(k), _g(k * G0), _g(pure), _g(real), _g5(frac),
               'YES' if real < 90 else 'no'))
    return ''.join(out)


def _area_rows():
    out = []
    for T, q, need in AREA_ROWS:
        col = '#b3541e' if q < 10 else '#0a7f6b'
        out.append(
            '<tr><td class="num">%s</td><td class="num" style="color:%s;font-weight:600">%s</td>'
            '<td class="num">%s</td></tr>' % (_g(T), col, _g(q), need))
    return ''.join(out)


def _cross_rows():
    out = []
    for G, T in CROSS_ROWS:
        v = G * C_HEAT / (EPS * SIG * T * T * T)
        dev = abs(v - 1.0)
        col = '#0a7f6b' if dev < 1e-4 else '#b3541e'
        out.append('<tr><td class="num">%s</td><td class="num">%s</td>'
                   '<td class="num" style="color:%s">%.6f</td></tr>'
                   % (_g(G), _g(T), col, v))
    return ''.join(out)


def _g(v):
    if v == 0:
        return '0'
    if abs(v) >= 1e5 or abs(v) < 1e-3:
        e = int(math.floor(math.log10(abs(v))))
        m = v / (10 ** e)
        return '%.3g×10<sup>%d</sup>' % (m, e)
    s = ('%.6f' % v).rstrip('0').rstrip('.')
    return s


def _g5(v):
    return ('%.5f' % v).rstrip('0').rstrip('.') if v < 1 else ('%.3f' % v)


# ── SVG：四条 T(t) 衰减曲线（κ = 0.001 / 0.01 / 0.1 / 1），对数-对数坐标
def _svg(w=620, h=326):
    ml, mr, mt, mb = 56, 110, 24, 40
    pw, ph = w - ml - mr, h - mt - mb
    XMIN, XMAX = 0.0, 5.0          # log10 t   (1 s .. 1e5 s)
    YMIN, YMAX = -2.0, 2.5         # log10 T   (0.01 K .. 316 K)

    def X(t):
        return ml + pw * (math.log10(t) - XMIN) / (XMAX - XMIN)

    def Y(T):
        T = max(T, 10 ** YMIN)
        return mt + ph * (1.0 - (math.log10(T) - YMIN) / (YMAX - YMIN))

    out = ['<svg viewBox="0 0 %d %d" role="img" aria-label="四种耦合程度下的降温曲线：耦合越强，'
           '稳态温度越低、降得越快" style="width:100%%;height:auto;display:block;max-width:620px;'
           'margin:0 auto">' % (w, h)]
    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fbfdff" stroke="%s"/>'
               % (ml, mt, pw, ph, LINE))
    # 网格 + 刻度
    for e in range(0, 6):
        x = X(10 ** e)
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="0.6" '
                   'stroke-dasharray="2 3"/>' % (x, mt, x, mt + ph, LINE))
        out.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="%s" text-anchor="middle">'
                   '10<tspan font-size="7" dy="-3">%d</tspan></text>' % (x, mt + ph + 15, DIM, e))
    for e in (-2, -1, 0, 1, 2):
        y = Y(10 ** e)
        lab = {(-2): '0.01', (-1): '0.1', 0: '1', 1: '10', 2: '100'}[e]
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="0.6" '
                   'stroke-dasharray="2 3"/>' % (ml, y, ml + pw, y, LINE))
        out.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="%s" text-anchor="end">%s</text>'
                   % (ml - 6, y + 3.4, DIM, lab))
    out.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s" text-anchor="middle">时间 t (s)</text>'
               % (ml + pw / 2, h - 6, INK))
    out.append('<text x="12" y="%.1f" font-size="10.5" fill="%s" text-anchor="middle" '
               'transform="rotate(-90 12 %.1f)">温度 T (K)</text>' % (mt + ph / 2, INK, mt + ph / 2))

    # 90 K 超导临界线（YBCO）—— 标注一律放图外：SVG 里 text 超出 viewBox 会被裁，
    # 压在曲线上又会糊成一片（2026-11-01 实拍确认）
    ys = Y(90.0)
    out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.2" '
               'stroke-dasharray="6 4"/>' % (ml, ys, ml + pw, ys, WARN))

    # 四条曲线
    specs = [(0.001, '#9aa8ba', 1.6, 'κ = 0.001'),
             (0.010, '#7f8fa4', 1.8, 'κ = 0.01'),
             (0.100, ACC, 2.2, 'κ = 0.1'),
             (1.000, TEAL, 2.4, 'κ = 1')]
    T0 = 300.0
    for k, col, wd, lab in specs:
        G = k * G0
        tinf = P0 / (G * C_HEAT)
        pts = []
        for i in range(81):
            lt = XMIN + (XMAX - XMIN) * i / 80.0
            t = 10 ** lt
            T = tinf + (T0 - tinf) * math.exp(-G * t)
            pts.append('%.1f,%.1f' % (X(t), Y(T)))
        out.append('<polyline fill="none" stroke="%s" stroke-width="%.1f" points="%s"/>'
                   % (col, wd, ' '.join(pts)))
    # 图例放图外（SVG 里 text 超出 viewBox 会被裁掉）
    ly = mt + 6
    for k, col, wd, lab in specs:
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2.6"/>'
                   % (ml + pw + 10, ly, ml + pw + 26, ly, col))
        out.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s">%s</text>'
                   % (ml + pw + 30, ly + 3.6, DIM, lab))
        ly += 17
    out.append('<text x="%.1f" y="%.1f" font-size="9" fill="%s">P = 0.1 W</text>'
               % (ml + pw + 10, ly + 6, DIM))
    out.append('<text x="%.1f" y="%.1f" font-size="9" fill="%s">C = 1 J/K</text>'
               % (ml + pw + 10, ly + 18, DIM))
    # 90 K 虚线样本（图外，与曲线图例同一栏）
    out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.3" '
               'stroke-dasharray="5 3"/>' % (ml + pw + 10, ly + 36, ml + pw + 26, ly + 36, WARN))
    out.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="%s">90 K 超导</text>'
               % (ml + pw + 30, ly + 39.5, WARN))
    out.append('</svg>')
    return ''.join(out)


CRYO = r'''
      <h3 class="sec">十二、耦合程度方程：越耦合越冷 —— 这条成立，但它叫「制冷」，不叫「永动」</h3>
      <p>
        老师 2026-11-01 的第四个命题：
        <b>「seg/igv 飞碟能无限运行，自持加负载只会变冷更快变成超导，越接近 0 点状态，和 koilon 运动模式一致。」</b>
        并要求设计一条<b>「运动模式与 koilon 耦合的程度方程，越耦合，越冷」</b>。
        这条要求是可以做成方程的，而且<b>它的一半比老师说的更强</b>；
        另一半则正好反了。先给方程，再逐条对。
      </p>

      <h4 class="cry-h4">十二-1　方程：三个通道，缺一个都不成立</h4>
      <p>
        设热量 C（J/K）、温度 T，耦合程度 κ ∈ (0, 10]（就是「运动模式与 koilon 的同步程度」，
        与第十一节那个锁定序参量是同一个量），记 Γ = Γ₀·κ：
      </p>
      <div class="cryfml">C · dT/dt = P<sub>load</sub> − Γ(κ)·C·(T − T<sub>k</sub>) − εσA·(T⁴ − T<sub>env</sub>⁴)</div>
      <p>
        <b>先把 Γ 的量纲钉死，这里最容易叫错。</b>由量纲配平
        <code>[Γ]·[C]·[ΔT] = W</code> 得 <b>[Γ] = s⁻¹</b>：
      </p>
      <table class="spec">
        <thead><tr><th>符号</th><th>名称</th><th>量纲</th><th>是什么</th></tr></thead>
        <tbody>
          <tr><td>λ</td><td>导热率/热导率</td><td>W/(m·K)</td>
              <td><b>材料</b>属性，傅里叶定律 q = −λ∇T 里那个</td></tr>
          <tr><td>G</td><td>热导</td><td>W/K</td>
              <td><b>结构</b>属性，G = λA/L = 1/R<sub>th</sub>，可测</td></tr>
          <tr><td>Γ</td><td>耦合热导<br>（归一化）</td><td>s⁻¹</td>
              <td>G 除以热容，即逆热时间常数</td></tr>
        </tbody>
      </table>
      <p>
        <b>所以 Γ 不是导热率</b>（那是 λ，W/(m·K)，差两个量纲），<b>也不是热导 G</b>（W/K）——
        <b>Γ = G/C</b>。本节把 G 写成 Γ·C，是为了让两个结果共用一个符号、一眼能读：
        <b>时间常数 τ = C/G = 1/Γ</b>、<b>稳态 T<sub>∞</sub> = P/G = P/(ΓC)</b>；
        若直接用 G 写，两式都得拖着 C，反而看不出「τ 与负载无关」。
      </p>
      <p>
        三项依次是：<b>负载产热</b>（常数，加负载就是把它调大）、
        <b>耦合通道</b>（正比于温差，这是「与 koilon 同频同模式」能起作用的地方）、
        <b>辐射通道</b>（正比于 T⁴，真空里唯一的常规散热方式）。
        稳态（取 T<sub>k</sub> = T<sub>env</sub> = 0）：
      </p>
      <div class="cryfml">P<sub>load</sub> = Γ(κ)·C·T + εσA·T⁴　⟹　只有耦合项时 T<sub>∞</sub> = P<sub>load</sub> / (Γ(κ)·C) ∝ 1/κ</div>
      <p>
        解析解是标准的指数趋近：<code>T(t) = T<sub>∞</sub> + (T₀ − T<sub>∞</sub>)·e<sup>−t/τ</sup></code>，
        <b>时间常数 τ = 1/Γ = 1/(Γ₀κ)</b>。下面这张图就是它（P = 0.1 W、C = 1 J/K、T₀ = 300 K）：
      </p>
      <figure class="figref">__SVG__
        <figcaption>四条曲线只改耦合程度 κ，其余全同。<b>κ 越大，降得越快、落得越低</b> ——
          这条与老师的判断完全一致。虚线是 YBCO 的 90 K 临界温度。</figcaption>
      </figure>

      <h4 class="cry-h4">十二-2　第一半成立：耦合越强，稳态越冷</h4>
      <table class="spec">
        <thead><tr><th>κ</th><th>Γ = Γ₀κ</th><th>T<sub>∞</sub> 纯耦合<br>(K)</th><th>T<sub>∞</sub> 含辐射<br>(K)</th><th>耦合通道占比</th><th>&lt; 90 K</th></tr></thead>
        <tbody>__KROWS__</tbody>
      </table>
      <p>
        看第 3 列：κ 从 0.001 提到 1，稳态温度从 <b>100 K 掉到 0.1 K</b>，
        <b>严格按 1/κ 走</b>（100 → 10 → 1 → 0.1，十倍十倍地降）。
        所以「越耦合越冷」不是玄学，<b>它是这条方程的直接解</b>。
        而且第 5 列还给出一个更有用的东西：<b>κ ≥ 0.01 之后，耦合通道承担 99.5% 以上的散热</b> ——
        这为下面十二-4 那条必要条件铺好了路。
      </p>

      <h4 class="cry-h4">十二-3　另一半反了：加负载是「更热」，不是「更冷」</h4>
      <p>
        老师原话是「自持<b>加负载</b>只会变冷更快」。但方程里 P<sub>load</sub> 在<b>分子</b>上：
      </p>
      <div class="cryfml">T<sub>∞</sub> = P<sub>load</sub> / (Γ(κ)·C)　⟹　负载加倍，稳态温度就加倍</div>
      <p>
        取 κ = 1 固定，只动负载：P = 0.1 W → T<sub>∞</sub> = 0.1 K；P = 10 W → 10 K；
        <b>P = 100 W → 100 K，直接跌出超导区</b>。
        换句话说，<b>「加负载 ⟹ 更冷」这条与能量守恒直接冲突</b>：
        负载做的功最终都要变成热，热只能往外出，不能凭空消失。
      </p>
      <p>
        不过老师那句话里有一半是对的，而且是很实用的那一半：
        <b>「变冷更快」指的不是终温，是速率。</b>
        τ = 1/(Γ₀κ) 里<u>没有</u> P<sub>load</sub> —— 所以<b>耦合越强，无论带多大负载，都更快趋近它自己的那个稳态</b>。
        加负载抬高的是<b>目标温度</b>，不是<b>到达速度</b>。这两件事在这条方程里是分开的两项，正好可以验证。
      </p>
      <p class="cry-note warn">
        ⚠️ 顺带一个真实的工程门槛：要「自持」在超导区（T<sub>∞</sub> &lt; T<sub>c</sub>），方程给出
        <b>Γ(κ) &gt; P<sub>load</sub> / (C·T<sub>c</sub>)</b>。
        取 T<sub>c</sub> = 90 K、C = 1 J/K：排 1 W 需 κ &gt; 0.0111；排 10 W 需 κ &gt; 0.111。
        <b>负载越大，要求的耦合越强</b> —— 这条是可以直接写进实验设计的。
      </p>

      <h4 class="cry-h4">十二-4　为什么那条耦合通道不是「锦上添花」，而是「没有就根本冷不下来」</h4>
      <p>
        真空里散热只能靠辐射，而辐射按 <b>T⁴</b> 掉。我把它算成面积：
      </p>
      <table class="spec">
        <thead><tr><th>温度 T</th><th>εσT⁴（W/m²，ε=0.9）</th><th>排掉 1 kW 需要的散热面</th></tr></thead>
        <tbody>__AROWS__</tbody>
      </table>
      <p>
        这一列数字是本页最硬的一条工程约束：<b>300 K 时排 1 kW 只要 2.42 m²，90 K 时要 299 m²，
        20 K 时要 12 万 m²，4 K 时要 7650 万 m²，到 0.1 K 需要 10¹⁴ m²。</b>
        所以「越冷」与「越难散热」是同一件事的两面 ——
        <b>这正是为什么老师说「越冷越快」在直觉上成立：冷下来之后辐射彻底失效，剩下的只能靠那条线性通道。</b>
      </p>
      <p>
        两条通道相等的温度叫<b>交叉温度</b>，由 ΓC·T = εσA·T³ 给出，
        即 <code>T³ = ΓC/(εσA)</code>：
      </p>
      <table class="spec">
        <thead><tr><th>Γ</th><th>交叉温度 (K)</th><th>核对 T³·εσA/(ΓC)<br>（按定义应为 1）</th></tr></thead>
        <tbody>__XROWS__</tbody>
      </table>
      <p>
        ⟹ 在 90 K 附近，只有 <b>Γ &gt; 约 0.02</b> 耦合通道才压过辐射。
        <b>所以老师这一条的真正价值不在「更冷」，而在这里：与 koilon 的耦合通道如果在物理上真的存在，
        它就是低温运行的唯一出路</b>；如果不存在，那么任何「超导自持飞碟」都要在 300 m² 级的散热面上卡住。
        这一页把这个位置留出来了 —— 但它是<b>待证</b>的，不是已证的。
      </p>

      <h4 class="cry-h4">十二-5　「无限运行」的正确含义：效率趋 1，而不是功率趋 ∞</h4>
      <p>
        温度降到 0 K 附近，卡诺效率 η = 1 − T/T<sub>env</sub> 确实趋近 1 ——
        <b>这才是老师那句「无限运行」能落地的地方：不是无限功率，是不浪费</b>。
        但有限时间热力学给了一个硬权衡（Curzon–Ahlborn，最大功率点的效率）：
      </p>
      <div class="cryfml">η<sub>CA</sub> = 1 − √(T/T<sub>env</sub>)　　（T = 10 K、T<sub>env</sub> = 300 K 时 η<sub>Carnot</sub> = 96.7%，而 η<sub>CA</sub> = 81.7%）</div>
      <p>
        两个数都到不了 100%，而且<b>越接近 100% 效率，功率越趋近 0</b>（可逆过程要无限时间）。
        所以「自持 + 带负载」只能在这条权衡曲线上选一个点：
        <b>要功率就得让效率打折，要效率就得接受功率极小</b>。
      </p>

      <p class="cry-note">
        <b>裁决</b>：本节结论【<b>制冷成立 · 永动不成立 · 瓶颈在 T⁴ 散热与负载产热</b>】。
        逐条对账：<br>
        ① 「越耦合越冷，趋近 0 K」—— <b>成立</b>，T<sub>∞</sub> = P<sub>load</sub>/(ΓC)，但极限是
        <b>Γ → ∞</b> 而不是「温度自己往下掉」；<br>
        ② 「加负载变冷更快」—— <b>半对</b>：更快趋近（τ = 1/Γ 与负载无关）是对的，
        但稳态<b>更热</b>（T<sub>∞</sub> ∝ P<sub>load</sub>）是反的；<br>
        ③ 「与 koilon 同模式就能自持」—— <b>这是本节唯一不能判的一条</b>：它等价于问
        「Γ 那条通道的物理载体是什么」。方程只说明<b>若它存在，能冷到多少</b>，
        <b>不说明它存在</b>。要判它，需要的是<b>一个测得到的热导 G = ΓC</b>（W/K，
        用热流除以温差测，或用一根已知 λA/L 的样件反推），不是一句「同频同模式」。<br>
        顺带把这个门槛的<b>高低</b>也算出来：Γ &gt; 0.02 s⁻¹、C = 1 J/K ⟹ <b>G &gt; 0.02 W/K</b>，
        约等于一段 <b>1 mm² 截面、2 cm 长的铜线</b>（λ = 400）。门槛这么低，
        说明难点<b>从来不在「能不能导热」，而在这条 G 的另一端接的是什么</b>：
        接外部冷源就平凡（冷源本身要耗功），接 koilon 才有新物理 —— 这正是第四个闸门要问的。<br>
        这就是本页对「无限运行」的全部立场：<b>把「无限」换成一条能测的 G，问题就从信念变成实验。</b>
      </p>
'''


def cryo_html():
    return (CRYO.replace('__SVG__', _svg())
                .replace('__KROWS__', _t_rows())
                .replace('__AROWS__', _area_rows())
                .replace('__XROWS__', _cross_rows())
                .replace('__LINE__', LINE)
                .replace('__DIM__', DIM)
                .replace('__INK__', INK)
                .replace('__ACC__', ACC)
                .replace('__WARN__', WARN))


CRYO_STYLE = r'''
      <style>
        .cry-h4{margin:20px 0 8px;font-size:15px;font-weight:700;color:#16202c;
          padding-left:9px;border-left:3px solid #00568f}
        .cryfml{font-family:var(--mono);font-size:12px;color:#16202c;background:#fff;
          border:1px solid #d9e3ef;border-left:3px solid #00568f;border-radius:0 5px 5px 0;
          padding:9px 12px;margin:9px 0;overflow-x:auto;line-height:1.8}
        .cry-note{background:#f4f8fc;border:1px solid #d9e3ef;border-left:3px solid #00568f;
          border-radius:0 5px 5px 0;padding:9px 12px;margin:11px 0;font-size:13px;line-height:1.85}
        .cry-note.warn{background:#fdf6f1;border-color:#f0d2c2;border-left-color:#b3541e}
        @media (max-width:820px){
          .cryfml{font-size:11px;padding:8px 10px}
          .cry-note{font-size:12.5px}
        }
      </style>
'''


if __name__ == '__main__':
    import io
    h = cryo_html()
    print('CRYO bytes', len(h.encode('utf-8')), 'chars', len(h))
    for k in ('__SVG__', '__KROWS__', '__AROWS__', '__XROWS__'):
        assert k not in h, k
    print('svg polylines', h.count('<polyline'))
    print('table rows', h.count('<tr><td class="num">'))
    print('37.7546? ', h.count('33.7546'))
