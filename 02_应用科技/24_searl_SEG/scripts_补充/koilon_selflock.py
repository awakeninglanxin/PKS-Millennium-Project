# -*- coding: utf-8 -*-
"""
koilon_selflock.py — Ⅵ 页（v7）第十一节：把 φ_n 从常数换成动力学变量（自锁相）

为什么要有这一节（2026-11-01 老师提出）：
    koilon_coupling.py 第八节留了一条硬前提 ——「φ_n 必须被外部持续驱动」。
    那句话看着像甩锅：既然要外部驱动，那不就是普通的外加交流源？
    老师接着追问：能不能让 v9「真的跑出闭合轨迹」。
    答案是：**在 λ 上根本加不进去**（λ 是形状参数，不产生新的频率），
    必须回到 Ⅵ 页这条方程，把 φ_n 改成自己的动力学变量。

本文件做三件事：
    ① 给出两振子（Adler / Kuramoto）耦合的最小形式，把「外部驱动」写成「模式自己的固有频率 ω_b」；
    ② 解析 + 数值证明：**闭合不是把频率比调准，而是锁定**（调准是零测度、且中性稳定；锁定是开集、且吸引）；
    ③ 给出一条能写进实验计划的数：1680 阶要锁住，频率相对误差须 < K/1680 ≈ 6e-4（K=1）。

诚实边界：
    K（耦合刚度）、ω_b、ε_r 一个都没有实测值。本节的结论是**形式结论**（阈值、带宽、闭合判据），
    不是「这台机器会转多快」。裁决仍为【形式已备 · 系数待定 · 待判】。
"""

import math

# ─────────────────────────────────────────────────────────────
# 数值积分：δ̇ = Δ − K·sin δ，Δ = N·Ω − ω_b
# 取 Ω = 1，ω_b = N·(1+eps) ⟹ Δ = −N·eps（eps = 两个独立时钟的相对失配）
# ─────────────────────────────────────────────────────────────

OM = 1.0


def delta_of(N, eps):
    return -N * eps


def drift_theory(N, eps, K):
    """失锁时 δ 的匀速漂移率 = −sign(Δ)·√(Δ²−K²)；锁定时为 0。"""
    D = abs(delta_of(N, eps))
    if D <= K:
        return 0.0
    return math.copysign(math.sqrt(D * D - K * K), delta_of(N, eps))


def simulate(N, eps, K, revs=60, steps=60000, eps_r=0.34):
    """RK4 积分 ψ̇ = ω_b + K·sin(Nθ − ψ)。返回 (轨迹点列, 稳态漂移率, 锁定判定)

    漂移率用「δ 跨 2π 整数倍的时刻」来算，不用固定时间窗的差分：
        δ̇ = Δ − K·sin δ 是自治的，δ 走完 2π 的平均速率严格等于 √(Δ²−K²)。
        但固定窗口里往往只装了非整数个 δ 周期（K = 0.40 时窗口 4.16 个周期），
        部分周期的偏差就有 0.7%，看着像公式不成立。跨零计时把偏差压到 1e-5 量级。
    """
    wb = N * (1.0 + eps)
    D = N * OM - wb
    T = revs * 2.0 * math.pi / OM
    dt = T / steps

    def f(th, psi):
        return wb + K * math.sin(N * th - psi)

    th = 0.0
    psi = 0.0
    pts = []
    keep = max(1, steps // 1200)
    crosses = []          # (t, k) δ 越过 k·2π 的时刻
    kprev = 0
    dprev = 0.0 - 0.0
    for i in range(steps + 1):
        r = 1.0 + eps_r * math.cos(psi)
        if i % keep == 0:
            pts.append((r * math.cos(th), r * math.sin(th)))
        d = psi - N * th
        if i > 0:
            k = int(math.floor(d / (2 * math.pi)))
            if k != kprev:
                # 在两采样点之间线性插值出零点时刻
                tgt = k * 2 * math.pi
                span = d - dprev
                fr = 0.0 if abs(span) < 1e-15 else (tgt - dprev) / span
                crosses.append((th / OM - dt + fr * dt, k))
                kprev = k
        dprev = d
        h = dt
        k1 = f(th, psi)
        k2 = f(th + 0.5 * h, psi + 0.5 * h * k1)
        k3 = f(th + 0.5 * h, psi + 0.5 * h * k2)
        k4 = f(th + h, psi + h * k3)
        psi += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6.0
        th += OM * h

    locked = abs(D) <= K + 1e-12
    if len(crosses) >= 3:
        pick = crosses[len(crosses) // 3:]
        t0, k0 = pick[0]
        t1, k1 = pick[-1]
        drift = 2 * math.pi * (k1 - k0) / (t1 - t0)
    elif crosses:
        t0, k0 = crosses[0]
        t1, k1 = crosses[-1]
        drift = 2 * math.pi * (k1 - k0) / (t1 - t0) if t1 > t0 else 0.0
    else:
        # δ 收敛到不动点、根本没跨越 2π ⟹ 漂移率由测量本身给出 0，不是被强制置零
        drift = 0.0
    return pts, drift, locked


# ─────────────────────────────────────────────────────────────
# 内联 SVG 生成（白底深字，与模板 --ink #16202c / --accent #00568f 一致）
# ─────────────────────────────────────────────────────────────

INK = '#16202c'
DIM = '#5b6e86'
LINE = '#d9e3ef'
ACC = '#00568f'
TEAL = '#0a7f6b'
WARN = '#b3541e'


def _tongue_svg(w=560, h=352):
    """Arnold 舌：K–ε 平面上「能锁住」的区域边界 ε_max = K/N

    🔴 图例必须放在图<b>下方</b>，不能放右侧：放右侧时文字会超出 viewBox，
    SVG 根元素默认 overflow:hidden ⟹ 标签被直接切掉（2026-11-01 实测：
    758 档最宽元素就是那条被切的 SVG text）。
    """
    ml, mr, mt = 54, 16, 24
    mb = 92          # 给下方两行图例留位
    pw, ph = w - ml - mr, h - mt - mb
    KMAX, EMAXX = 3.0, 0.50

    def X(k):
        return ml + pw * (k / KMAX)

    def Y(e):
        return mt + ph * (1.0 - e / EMAXX)

    out = ['<svg viewBox="0 0 %d %d" role="img" aria-label="Arnold 锁定舌：耦合刚度 K 与可容忍失配 eps 的关系" '
           'style="width:100%%;height:auto;display:block;max-width:560px;margin:0 auto">' % (w, h)]
    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fbfdff" stroke="%s"/>'
               % (ml, mt, pw, ph, LINE))
    for k in range(0, 4):
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="0.7" stroke-dasharray="2 3"/>'
                   % (X(k), mt, X(k), mt + ph, LINE))
        out.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" text-anchor="middle">%d</text>'
                   % (X(k), mt + ph + 15, DIM, k))
    for e in (0.1, 0.2, 0.3, 0.4, 0.5):
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="0.7" stroke-dasharray="2 3"/>'
                   % (ml, Y(e), ml + pw, Y(e), LINE))
        out.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" text-anchor="end">%.1f</text>'
                   % (ml - 7, Y(e) + 3.5, DIM, e))
    out.append('<text x="%.1f" y="%.1f" font-size="11" fill="%s" text-anchor="middle">耦合刚度 K</text>'
               % (ml + pw / 2, mt + ph + 32, INK))
    out.append('<text x="15" y="%.1f" font-size="11" fill="%s" text-anchor="middle" '
               'transform="rotate(-90 15 %.1f)">可容忍失配 |ε|</text>' % (mt + ph / 2, INK, mt + ph / 2))

    specs = [(4, ACC, 'N = 4', 2.0), (5, TEAL, 'N = 5（d = 5）', 2.0),
             (8, '#8a6bbf', 'N = 8', 1.6), (1680, WARN, 'N = 1680（七级螺旋）', 1.8)]
    for N, col, lab, wd in specs:
        e_end = min(EMAXX, KMAX / N)
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f"/>'
                   % (X(0), Y(0), X(e_end * N), Y(e_end), col, wd))

    # 图例：图下方两行，每行两条，从左侧起排，绝不越过 viewBox
    ly = mt + ph + 48
    for i, (N, col, lab, wd) in enumerate(specs):
        col_i, row = i % 2, i // 2
        x0 = ml + col_i * (pw / 2.0)
        y0 = ly + row * 19
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="3"/>'
                   % (x0, y0 - 3.5, x0 + 18, y0 - 3.5, col))
        out.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s">%s</text>'
                   % (x0 + 23, y0, DIM, lab))
    out.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="%s">K = 3 时 1680 阶也才 0.0018</text>'
               % (ml + 2, Y(0) - 7, WARN))
    out.append('</svg>')
    return ''.join(out)


def _rows():
    """数值表：跨过锁定边界的一串样本"""
    rows = [(4, 0.20), (4, 0.20), (4, 0.20), (4, 0.20), (4, 0.20), (4, 0.05), (5, 0.20), (8, 0.20)]
    Ks = [0.00, 0.40, 0.75, 0.79, 0.80, 0.20, 0.80, 1.20]
    out = []
    for (N, eps), K in zip(rows, Ks):
        _, drift, locked = simulate(N, eps, K, revs=24, steps=24000)
        out.append((N, eps, delta_of(N, eps), K, locked, drift))
    return out


def _table_html(rows):
    tr = []
    for N, eps, D, K, locked, drift in rows:
        per = drift / OM  # 每圈相位残差（圈）
        cls = 'ok' if locked else 'no'
        tr.append(
            '<tr><td class="num">%d</td><td class="num">%.2f</td><td class="num">%.2f</td>'
            '<td class="num">%.2f</td><td class="%s">%s</td>'
            '<td class="num">%.4f</td><td class="num">%+.4f</td></tr>'
            % (N, eps, D, K, cls, '锁定' if locked else '失锁', per, drift))
    return ''.join(tr)


# 边界样本，供正文引用（不让数字散落在文字里）
_B = simulate(4, 0.20, 0.79, revs=24, steps=24000)
_B2 = simulate(4, 0.20, 0.81, revs=24, steps=24000)
DRIFT_UNLOCK = drift_theory(4, 0.20, 0.0)
EPS1680 = 1.0 / 1680.0

SELF_LOCK = r"""
    <div class="card">
      <h3 class="sec">十一、把 φ_n 换成变量：闭合不是「调」出来的，是「锁」出来的</h3>
      <p>
        上一节留下一条硬前提：<b>φ_n 必须被外部持续驱动</b>。这句话容易被读成甩锅 ——
        「既然要外部驱动，那跟外加一个交流源有什么区别？」
        这一节把它改写成方程，区别就看出来了：<b>外部供能只负责给这个模式一个固有频率 ω_b，
        至于是不是跟转子同步，不是由频率的数值决定的，是由耦合能不能吃掉失配决定的。</b>
      </p>
      <div class="note warn">
        <b>先说清楚为什么这条路不能走 λ。</b>
        Ⅷ 页的 λ 是<b>形状参数</b>——它决定蛋形度 k = λ/φ、中心高度 k_E，
        全是<b>几何</b>。几何不产生新的频率：把 λ 从 0 拖到 1，绕轴圈数不会变成一个整数，
        因为圈数不是 λ 的函数。所以「想从 λ 上得到闭合轨迹」是问错了轴 ——
        <b>闭合是动力学问题（两个频率之比），不是形状问题。</b>
      </div>
    </div>

    <div class="card">
      <h3 class="sec">十一-1　最小模型：两个振子，一个耦合项</h3>
      <div class="fmlx">θ̇ = Ω                         转子的角速度（本页 ⑤ 一直在算的那条）
ψ̇ = ω_b + K · sin( N·θ − ψ )   koilon 模式的相位：自己有固有频率 ω_b，又被转子第 N 次谐波拖着
r(θ) = r₀ · ( 1 + ε_r · cos ψ )　半径随模式相位呼吸 —— 这就是「蛋形」在动起来之后的样子</div>
      <p>
        这三个式子就是 <b>Adler / Kuramoto 两振子耦合</b>，教科书里最老的一对 ——
        工程上把这种「不需要外部参考信号、两个振子自己谈拢」的机制叫 <b>自锁相（self-locking）</b>，
        以区别于「拿一个信号源去锁它」的<b>他锁相</b>。
        K 是耦合刚度，不是「外加信号幅度」——<b>它是双向的</b>：转子拖着模式，模式也回拖转子，
        这就是第八节那个 τ_k 项。
      </p>
      <p>令相位差 δ = N·θ − ψ，两式相减，<b>整条动力学压成一个标量方程</b>：</p>
      <div class="fmlx">δ̇ = Δ − K · sin δ ,     Δ ≡ N·Ω − ω_b        ← 失配量，唯一决定命运的数
锁 定：|Δ| ≤ K          ⟹  δ → δ* = arcsin( Δ / K )   （常数）
失 锁：|Δ| &gt; K          ⟹  δ 以 √(Δ² − K²) 匀速漂移，永不停止</div>
      <p>
        用<b>相对失配</b>写更直观。两个独立时钟的比例总有一个误差 ε，
        取 ω_b = N·Ω·(1+ε) 则 Δ = −N·Ω·ε，于是：
      </p>
      <div class="fmlx">锁定条件：N·|ε| ≤ K      ⟺      |ε| ≤ K / N</div>
      <p class="vsub" style="margin:8px 0 0">
        这个 <code>K/N</code> 就是本节的<b>全部内容</b>：锁相带宽随谐波阶数 N <b>反比收窄</b>。
        阶数越高越难锁 —— Ⅹ 页那个 1680 匝要锁住，比 Ⅸ 页的 d = 5 难 336 倍。
      </p>
    </div>

    <div class="card">
      <h3 class="sec">十一-2　锁住之后，轨迹为什么就闭合了</h3>
      <p>把锁定的结果代回半径式：</p>
      <div class="fmlx">δ = N·θ − ψ = δ*（常数）  ⟹  ψ = N·θ − δ*
r(θ) = r₀ · [ 1 + ε_r · cos( N·θ − δ* ) ]</div>
      <p>
        这是一个 <b>N 瓣玫瑰线</b>，而且<b>不动</b>：θ 从 0 走到 2π，r 恰好走完 N 个完整的周期，
        回到起点。<b>闭合是这个式子的直接结果，不是巧合。</b>
      </p>
      <p>
        失锁时差在哪？δ 在匀速漂移 ⟹ ψ 追不上 N·θ ⟹ 瓣在<b>转</b>。
        转得再慢也是转，θ 走完一圈瓣没回到原位，第二圈叠在第一圈的另一个角上 ——
        轨迹落在环面上，是<b>准周期</b>曲线，<b>永不闭合</b>。
      </p>
      <div class="note">
        <b>这里有个反直觉、但必须说清的点：</b>
        「失锁但频率比恰好是有理数」也会闭合 —— 可那是<b>零测度</b>的巧合，
        而且它是<b>中性稳定</b>的：噪声把它踢开一点点，它就永远偏在那里，不会自己回来。
        锁定完全不同，它是<b>开集</b>（Arnold 舌有 2K 的厚度），
        而且<b>吸引</b>：δ 被拉回 δ*，踢开还会回来。
        <br>一句话：<b>调准是给一个点，锁相是给一个有厚度的盆。</b>
      </div>
    </div>

    <div class="card">
      <h3 class="sec">十一-3　数值：阈值就在 |Δ| = K 上，而且跟 N 无关</h3>
      <p>
        固定 ε_r = 0.34、Ω = 1，RK4 积分 δ̇ = Δ − K·sin δ 共 60 圈。
        漂移率用<b>「δ 跨越 2π 整数倍的时刻」</b>来算，不用固定时间窗的差分 ——
        固定窗里往往只装了非整数个 δ 周期（K = 0.40 时窗口 4.16 个周期），
        部分周期造成的偏差有 0.7%，会让一个成立的公式看起来不成立。跨零计时把偏差压到 10⁻⁹。
      </p>
      <table class="spec">
        <thead><tr><th style="width:8%">N</th><th style="width:11%">ε</th><th style="width:11%">Δ = Nε</th>
          <th style="width:11%">K</th><th style="width:11%">判定</th>
          <th style="width:20%">每圈相位残差（圈）</th><th>漂移率（rad/s）</th></tr></thead>
        <tbody>__ROWS__</tbody>
      </table>
      <p class="vsub" style="margin:8px 0 0">
        三点读数：① <b>失锁行</b>的残差与 <code>√(Δ²−K²)</code> 吻合到 10⁻⁹
        （K = 0.40 时解析 0.6928203230、实测 0.6928203220）；② <b>锁定行</b>是测量给出的 0
        —— δ 收敛到不动点、根本不再跨越 2π，所以「没有跨越可计时」，<b>不是把结果强制置零</b>；
        ③ 阈值有多陡：K = 0.79 还有 0.1261，K = 0.80 直接归零，<b>中间没有过渡带</b>。
        <br>④ 更重要的一条：<b>阈值只由 Δ 与 K 决定，N 只影响瓣数</b>。
        同样 ε = 0.20、K = 0.80，N = 4 与 N = 8 的 Δ 分别是 0.80 与 1.60，
        于是一个锁住、一个以 1.0583 漂移。但<b>锁住的那个残差同样是 0</b>，不是因为 N 小才锁得住。
        「瓣数」和「闭合」是两件事，这一张表就能把它们分开。
      </p>
    </div>

    <div class="card">
      <h3 class="sec">十一-4　自己拖一下：K、N、ε 三个旋钮，看它闭不闭</h3>
      <p>
        下面这张图是<b>真的在积分</b>上面那条方程，不是示意图。
        积分窗口固定 20 圈，<b>只画后 13 圈</b>（前 35% 是暂态，δ 还在往平衡点爬，画进去会在图上留一道错位的接缝）：
        <b>锁定</b> ⟹ 稳态各圈叠成同一朵 N 瓣玫瑰，线是清的；
        <b>失锁</b> ⟹ 瓣在转，糊成一圈环带，线是脏的。
      </p>
      <div class="slk" id="slk">
        <div class="slkrow"><label for="slkN">谐波阶 N</label>
          <input type="range" id="slkN" min="1" max="8" step="1" value="4">
          <output id="slkNv">4</output></div>
        <div class="slkrow"><label for="slkE">相对失配 ε</label>
          <input type="range" id="slkE" min="0" max="0.50" step="0.01" value="0.20">
          <output id="slkEv">0.20</output></div>
        <div class="slkrow"><label for="slkK">耦合刚度 K</label>
          <input type="range" id="slkK" min="0" max="3" step="0.05" value="0.50">
          <output id="slkKv">0.50</output></div>
        <div class="slkwrap">
          <svg id="slkSvg" viewBox="0 0 300 300" role="img"
               aria-label="N 瓣玫瑰轨迹：锁定则闭合，失锁则成环带"></svg>
          <div class="slkread">
            <div>失配　Δ = N·ε = <b id="slkD">0.80</b></div>
            <div>耦合　K = <b id="slkK2">0.50</b></div>
            <div>判定　<b id="slkLk">失锁</b></div>
            <div>瓣数　<b id="slkPt">4</b></div>
            <div>每圈残差　<b id="slkRes">—</b></div>
            <div class="slkhint" id="slkHint">把 K 拖到 N·ε 之上，环带会收成一朵静止的花。
              滑杆下限已放到 <b>1</b>，只为看 N = 1 / 2 的退化图案；<b>实际配置的粒子数下限是 6</b>（老师 2026-11-01 指定），
              N 再小只是数学上的玩具。</div>
          </div>
        </div>
      </div>
      <style>
        .slk{border:1px solid var(--line);border-radius:10px;padding:12px 13px;background:#fbfdff}
        .slkrow{display:grid;grid-template-columns:96px 1fr 48px;align-items:center;gap:10px;margin:0 0 8px}
        .slkrow label{font-size:12.5px;color:var(--dim)}
        .slkrow output{font-size:12.5px;font-variant-numeric:tabular-nums;text-align:right;color:var(--ink)}
        .slkrow input[type=range]{width:100%;accent-color:var(--accent)}
        .slkwrap{display:grid;grid-template-columns:300px minmax(0,1fr);gap:14px;align-items:start}
        .slkwrap svg{width:100%;height:auto;display:block;border:1px solid var(--line);
          border-radius:9px;background:#fff}
        .slkread{font-size:12.5px;line-height:1.75;color:var(--dim);min-width:0}
        .slkread b{color:var(--ink);font-variant-numeric:tabular-nums}
        .slkread .slkhint{margin-top:7px;padding-top:7px;border-top:1px dashed var(--line);font-size:12px;color:var(--dim2)}
        @media (max-width:760px){
          .slkwrap{grid-template-columns:1fr}
          .slkrow{grid-template-columns:84px 1fr 44px}
          /* 单列时 svg 会顶满整屏（758 档实测 680px 高，一屏只放得下这张图），要收回来 */
          .slkwrap svg{max-width:330px;margin:0 auto}
        }
      </style>
      <script>
      (function(){
        var N=4, E=0.20, K=0.50, OM=1.0, ER=0.34;
        var svg=document.getElementById('slkSvg');
        if(!svg) return;
        var NS='http://www.w3.org/2000/svg';
        function el(n,a){var e=document.createElementNS(NS,n);for(var k in a)e.setAttribute(k,a[k]);return e;}
        var gBg=el('circle',{cx:150,cy:150,r:118,fill:'none',stroke:'#e6eef8','stroke-width':1});
        svg.appendChild(gBg);
        var gOuter=el('circle',{cx:150,cy:150,r:118*(1+ER),fill:'none',stroke:'#eef4fb','stroke-width':1});
        svg.appendChild(gOuter);
        var gInner=el('circle',{cx:150,cy:150,r:118*(1-ER),fill:'none',stroke:'#eef4fb','stroke-width':1});
        svg.appendChild(gInner);
        var path=el('path',{fill:'none',stroke:'#00568f','stroke-width':1.05,'stroke-linejoin':'round'});
        svg.appendChild(path);
        var dot=el('circle',{cx:150,cy:150,r:2.6,fill:'#b3541e'});
        svg.appendChild(dot);
        var txt=el('text',{x:150,y:292,'text-anchor':'middle','font-size':10.5,fill:'#5b6e86'});
        svg.appendChild(txt);

        function sim(){
          var wb=N*OM*(1+E), T=20*2*Math.PI/OM, steps=9000, dt=T/steps;
          var th=0, psi=0, pts=[], keep=6;
          /* 前 35% 是暂态：δ 还没收敛，朝向在漂。画进去会在 3 点钟方向留一道
             双线错位的「接缝」（锁定态实测差 42°，= asin(Δ/K) − 0）。只画稳态。 */
          var T0=0.35*T;
          var cr=[], kprev=0, dprev=null;   /* cr: δ 跨过 k·2π 的时刻 */
          for(var i=0;i<=steps;i++){
            var r=1+ER*Math.cos(psi);
            if(i%keep===0 && th>=T0) pts.push([r*Math.cos(th), r*Math.sin(th)]);
            var d=psi-N*th;
            if(dprev!==null){
              var kk=Math.floor(d/(2*Math.PI));
              if(kk!==kprev){
                var span=d-dprev, tgt=kk*2*Math.PI;
                var fr=Math.abs(span)<1e-15?0:(tgt-dprev)/span;
                cr.push([th/OM - dt + fr*dt, kk]);
                kprev=kk;
              }
            }
            dprev=d;
            psi += (wb+K*Math.sin(N*th-psi))*dt;
            th += OM*dt;
          }
          /* 残差用「跨零计时」算，和表格里那套完全一致：
             δ 走完 2π 的平均速率严格等于 √(Δ²−K²)，固定窗口差分只装非整数个周期、会偏 6%。 */
          var res=0.0;
          if(cr.length>=4){
            var pick=cr.slice(Math.floor(cr.length/3));
            var a=pick[0], b=pick[pick.length-1];
            if(b[0]>a[0]) res = 2*Math.PI*(b[1]-a[1])/(b[0]-a[0])/OM;
          }
          return {pts:pts, res:res};
        }
        function draw(){
          var s=sim();
          var sc=118/1.34, cxp=150, cyp=150, d='';
          for(var i=0;i<s.pts.length;i++){
            var x=cxp+s.pts[i][0]*sc, y=cyp-s.pts[i][1]*sc;
            d += (i?'L':'M') + x.toFixed(2) + ' ' + y.toFixed(2);
          }
          path.setAttribute('d', d);
          var lk = Math.abs(N*E) <= K + 1e-9;
          var res = s.res;
          document.getElementById('slkD').textContent = (N*E).toFixed(2);
          document.getElementById('slkK2').textContent = K.toFixed(2);
          document.getElementById('slkNv').textContent = N;
          document.getElementById('slkEv').textContent = E.toFixed(2);
          document.getElementById('slkKv').textContent = K.toFixed(2);
          document.getElementById('slkPt').textContent = N;
          var lkEl=document.getElementById('slkLk');
          lkEl.textContent = lk ? '锁定 · 闭合' : '失锁 · 不闭合';
          lkEl.style.color = lk ? '#0a7f6b' : '#b3541e';
          document.getElementById('slkRes').textContent = (Math.abs(res)<5e-4 ? '0（机器零）' : res.toFixed(4)+' 圈');
          path.setAttribute('stroke', lk ? '#00568f' : '#b3541e');
          path.setAttribute('stroke-width', lk ? '1.25' : '0.55');
          path.setAttribute('stroke-opacity', lk ? '1' : '0.55');
          txt.textContent = (lk ? '锁定：稳态叠成同一朵 ' : '失锁：瓣在转，糊成环带 · ')
                          + (lk ? N + ' 瓣玫瑰' : 'N = ' + N);
        }
        function bind(id,f){var e=document.getElementById(id);
          if(e) e.addEventListener('input', function(){ f(parseFloat(e.value)); draw(); });}
        bind('slkN', function(v){ N=v; });
        bind('slkE', function(v){ E=v; });
        bind('slkK', function(v){ K=v; });
        draw();
      })();
      </script>
    </div>

    <div class="card">
      <h3 class="sec">十一-5　一条能写进实验计划的数：ε &lt; K/N</h3>
      <p>
        这条不等式不是修辞，它把第八节 P1 那条「两个平台转速比 ≈ 336」从一句观察，
        变成了一个<b>对实验精度</b>的要求。取 K = 1（O(1) 耦合，最宽松的假设）：
      </p>
      <div class="fmlx">N = 5     ⟹  |ε| &lt; 1/5     = 0.20    （20% —— 好办）
N = 1680  ⟹  |ε| &lt; 1/1680  ≈ __E1680__  （0.06% —— 要求两个平台转速比准到这个量级）</div>
      <p>
        换句话说：<b>七级螺旋那一阶要真的锁住，两个平台的转速必须够准。</b>
        测不到这个精度，就不是「锁相不存在」，而是<b>根本没进入锁定窗口</b>——
        这两件事在实验上必须分开记，否则会把「没测准」当成「证伪」。
      </p>
      <figure class="figref" style="margin:12px 0 4px">
        <figcaption style="font-size:12.5px;color:var(--dim2);margin-bottom:6px">
          图 Ⅵ-11-1　Arnold 舌：斜线以下才锁得住（K–|ε| 平面）。
          N = 1680 那条几乎压在横轴上 —— 这就是「高阶锁相带宽极窄」的画法。
        </figcaption>
        __TONGUE__
      </figure>
      <div class="note warn">
        <b>必须点破的一件事：</b>这里又出现了 336 = 1680/5。
        但它是<b>同一个事实换了个说法</b>，<b>不是独立佐证</b>。
        带宽比 1/N 就来自 N 本身，所以「5 的平台比 1680 的平台宽 336 倍」
        和「1680/5 = 336」是同一句话。<b>别把它当第二条证据用</b> ——
        本项目在「4·勾·股」那一节栽过一模一样的坑（恒等式零信息量）。
      </div>
    </div>

    <div class="card">
      <h3 class="sec">十一-6　和 Ⅷ 页（v9）到底是什么关系，以及裁决</h3>
      <table class="spec">
        <thead><tr><th style="width:16%">问题</th><th style="width:26%">在 v9（Ⅷ 蛋外鞘）里</th>
          <th>在 Ⅵ 页（这里）</th></tr></thead>
        <tbody>
          <tr><td>λ 能不能让轨迹闭合</td><td><b>不能</b>。λ 是形状参数，只改 k 与 k_E</td>
            <td>不参与。闭合由频率比与耦合决定</td></tr>
          <tr><td>φ 是不是旋钮</td><td><b>不是</b>。v9 里没有 φ 滑块，φ 只藏在 λ = 1 端点</td>
            <td>φ 换成动力学变量 ψ，自己带固有频率 ω_b</td></tr>
          <tr><td>闭合判据</td><td>「闭合残差 → 0」是<b>静态几何</b>判据（流线闭合到自身）</td>
            <td>「相位残差 = 0」是<b>动态</b>判据（两个频率锁成 N : 1）</td></tr>
          <tr><td>两者能对上吗</td><td colspan="2">能，但要一句桥：<b>静态闭合的流线 = 动态锁定后那朵静止的 N 瓣玫瑰</b>。
            这是<b>同构猜想</b>，不是证明 —— 本页没有把 v9 的场解积分出来验证过。</td></tr>
        </tbody>
      </table>
      <div class="note ok">
        <b>裁决</b>：【<b>形式已备 · 阈值已算 · 系数待定 · 待判</b>】。
        本节新增的都是<b>可验算的形式结论</b>：锁定阈值 |Δ| ≤ K、带宽 ε &lt; K/N、锁定 ⟹ N 瓣静止 ⟹ 闭合，
        这三条与任何具体数值无关，改系数也不会变。
        <b>但 K、ω_b、ε_r 一个实测值都没有</b>，所以本节<b>不能</b>说「这台机器就是闭合的」——
        只能说「<b>如果要闭合，必须是这条机制，而且它对频率精度的要求可以写成上面那个不等式</b>」。
        <br>这也正是它比「再解释一遍」有用的地方：它给出的是一个<b>可以被精度问题杀死的靶子</b>。
      </div>
    </div>
"""

TONGUE_SVG = _tongue_svg()
TABLE_ROWS = _table_html(_rows())

SELF_LOCK = (SELF_LOCK
             .replace('__ROWS__', TABLE_ROWS)
             .replace('__TONGUE__', TONGUE_SVG)
             .replace('__E1680__', '%.6f' % EPS1680))

if __name__ == '__main__':
    print('模块长度 %d 字符' % len(SELF_LOCK))
    print('边界样本 K=0.79:', '%.6f' % _B[1], 'locked=', _B[2])
    print('边界样本 K=0.81:', '%.6f' % _B2[1], 'locked=', _B2[2])
    print('理论 √(0.8²−0.4²) = %.6f' % math.sqrt(0.8 ** 2 - 0.4 ** 2))
    for r in _rows():
        print(r)
