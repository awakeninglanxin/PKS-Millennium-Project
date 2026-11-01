# -*- coding: utf-8 -*-
"""给 koilon_energy.py 插入六-6 / 六-7 / 六-8 三节（2026-11-01 傍晚场 II）。

三条用户命题：
  ① koilon 内部振动频率是无限 ⟹ 看似闭合不动的能量丝实际是无限速度
  ② 静止就是无限，和 koilon 同频同模式就会功能与它一致
  ③ 养生三句：现象在于运动 / 本质在于平衡 / 源泉在于静止

全部数字为当场实测（RK4 / 闭式解），落盘前逐条核过。
"""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, 'koilon_energy.py')

ANCHOR = """      <p class="note">
        <b>裁决</b>：本节结论【<b>否定 · 账本封闭 · 不是「未测出」</b>】。"""

ADD = r'''      <h4 class="en-h4">六-6　如果 koilon 内部的振动频率是无限的</h4>
      <p>
        老师的第二个版本更具体，因此<b>更好判</b>：
        <b>「koilon 内部的振动频率是无限，所以看似闭合不动的能量丝实际是无限的速度。」</b>
        它给出了一个可代入的数（ω）。一进方程，<b>「看起来不动」和「速度无限」就分家了</b> —— 只能留一个。
      </p>
      <p>
        取一根最简单的「能量丝」：质量 m 的振子，x(t) = A·sin ωt。
      </p>
      <div class="enfml">⟨x⟩ = 0（恒定 → 「看起来不动」）　｜　⟨x²⟩<sup>1/2</sup> = A/√2（涨落）　｜　E = ½mω²A²　｜　v<sub>max</sub> = ωA</div>
      <p>于是「频率无限」有三种落法，<b>互斥且穷尽</b>，算出来的东西完全不同：</p>
      <table class="spec">
        <thead><tr><th>前提</th><th>算出来</th><th>裁决</th></tr></thead>
        <tbody>
          <tr><td><b>①</b> 振幅 A 有限、ω → ∞</td>
            <td>E = ½mω²A² → ∞，v<sub>max</sub> = ωA → ∞。<b>「无限速度」只在这里能成立</b></td>
            <td class="num" style="color:#b3541e;font-weight:700">能量密度无限<br><span style="font-weight:400">与 ρ<sub>Λ</sub> 冲突（六-5 ④）</span></td></tr>
          <tr><td><b>②</b> 能量 E₀ 有限、ω → ∞</td>
            <td>A = √(2E₀/mω²) → 0；<b>v<sub>max</sub> = √(2E₀/m)，与 ω 完全无关</b></td>
            <td class="num" style="color:#b3541e;font-weight:700">速度是有限数<br><span style="font-weight:400">而振幅 → 0 ⟹ 丝缩成一点</span></td></tr>
          <tr><td><b>③</b> 振幅、能量都有限</td>
            <td>ω = √(2E₀/(mA²))，<b>有限</b></td>
            <td class="num" style="color:#0a7f6b;font-weight:700">普通振动<br><span style="font-weight:400">根本没有「无限」</span></td></tr>
        </tbody>
      </table>
      <p class="note warn">
        ⚠️ <b>② 才是这一节的重点，而且它反直觉</b>：能量固定时，把频率调到无限
        <b>并不能把速度调到无限</b> —— 速度幅值被锁死在 √(2E₀/m)，一个常数。
        频率提高只是让<b>同一个速度在更小的范围里往复</b>。实测（m = 1、E₀ = 1）：
      </p>
      <table class="spec">
        <thead><tr><th>ω</th><th>A = √(2E₀/mω²)</th><th>v<sub>max</sub> = ωA</th><th>E</th></tr></thead>
        <tbody>
          <tr><td class="num">1</td><td class="num">1.414214</td><td class="num">1.414213562373</td><td class="num">1.000000</td></tr>
          <tr><td class="num">10³</td><td class="num">1.414214×10⁻³</td><td class="num">1.414213562373</td><td class="num">1.000000</td></tr>
          <tr><td class="num">10⁶</td><td class="num">1.414214×10⁻⁶</td><td class="num">1.414213562373</td><td class="num">1.000000</td></tr>
          <tr><td class="num">10¹²</td><td class="num">1.414214×10⁻¹²</td><td class="num"><b>1.414213562373</b></td><td class="num">1.000000</td></tr>
        </tbody>
      </table>
      <p>
        四行里第三列<b>一位都没变</b>。所以「频率无限 ⟹ 速度无限」这条推论，
        <b>在能量守恒的约束下推不出来</b>；推出来的是「振幅为零」。
        走 ① 确实能推出无限速度，但代价是无限能量 —— 而那一条已被 ρ<sub>Λ</sub> 钉死。
      </p>
      <p>
        <b>量子版更硬，而且这里老师说对了一半</b>：谐振子的最低能量是零点能
        <b>E₀ = ħω/2 ≠ 0</b> —— 所以「静止的东西里确实有能量」<b>完全成立</b>。
        但同一个式子也说明 ω → ∞ ⟹ 零点能 → ∞：
      </p>
      <table class="spec">
        <thead><tr><th>ω</th><th>零点能 ħω/2</th><th>折算 eV</th></tr></thead>
        <tbody>
          <tr><td class="num">1 Hz</td><td class="num">5.275×10⁻³⁵ J</td><td class="num">3.29×10⁻¹⁶ eV</td></tr>
          <tr><td class="num">1 kHz</td><td class="num">5.275×10⁻³² J</td><td class="num">3.29×10⁻¹³ eV</td></tr>
          <tr><td class="num">5×10¹⁴ Hz（可见光）</td><td class="num">2.637×10⁻²⁰ J</td><td class="num">0.165 eV</td></tr>
          <tr><td class="num">1.86×10⁴³ Hz（Planck）</td><td class="num">9.785×10⁸ J</td><td class="num">6.11×10²⁷ eV</td></tr>
        </tbody>
      </table>
      <p class="note">
        🔬 <b>零点能不是玄想，它被实验钉住了：Casimir 效应。</b>
        理想导体板相距 d 时板间零点能密度为 −π²ħc/(720d³)，我当场核了三行：
        d = 1 μm 的理论压强 π²ħc/(240d⁴) = <b>1.3007 mPa</b>（实测约 1.3 mPa）；
        板从 1 μm 拉到 2 μm，能量差 ΔE/A = <b>3.793669×10⁻¹⁰ J/m²</b>；
        把力从 1 μm 积到 2 μm，∫F dx 算出 <b>3.793669×10⁻¹⁰ J/m²</b> ——
        <b>两者之差 0.000e+00</b>。
        ⟹ 零点能确实能被「借」出来做功（板靠近时真有能量释放），
        <b>但要循环就得把板拉回去，而付的功与借的严格相等</b>。
        这不是「还没测准」，是公式决定的。
      </p>

      <h4 class="en-h4">六-7　「和 koilon 同频同模式」，传递的是频率，不是能量</h4>
      <p>
        老师的第三句：<b>「静止就是无限，和 koilon 同频同模式就会功能与它一致。」</b>
        这一条<b>说出了真机制</b> —— 共振锁定确实是这么工作的，而且正是本页 Ⅵ 页第十一节在算的东西。
        但有三处必须算清：
      </p>
      <p>
        <b>（一）无限频率根本锁不上。</b> Ⅵ 页的锁定判据是 |Δ| ≤ K，Δ = N·ε 是<b>频率失配</b>。
        对方频率无限 ⟹ Δ 无限 ⟹ 任何有限 K 都锁不住。换成 Arnold 舌的说法就是
        <b>ε &lt; K/N</b>，ε → ∞ 必然落在舌外。所以「与 koilon 同频」这个操作，
        <b>前提本身在数学上不可达</b> —— 不是难，是那个极限不在解集里。
      </p>
      <p>
        <b>（二）就算锁上了，锁相只统一相位，不传递振幅。</b>
        锁定后 δ = 常数，两个振子<b>频率完全相同、相位差固定</b> —— 这就是「同频同模式」，成立。
        但各自的振幅 A₁、A₂ 一点没变；能传过去的功率是 K·sin δ，<b>被 K 卡住，是个常数</b>。
        所以「同频」给的是<b>节律一致</b>（这正是它有效、能带动东西的原因），不是「能量共享」。
      </p>
      <p>
        <b>（三）高频确实能造出「有效力」—— 这一点老师说对了，而且有经典样本。</b>
        悬点竖直振动的单摆（Kapitza 摆），高频驱动会造出一个<b>有效势</b>，能把倒立的摆稳住。
        我用 RK4 跑了 12 秒（θ₀ = 0.05 rad，g = 9.8，l = 1 m）：
      </p>
      <table class="spec">
        <thead><tr><th>驱动</th><th>a²ω² vs 2gl = 19.6</th><th>12 秒内最大 |θ|</th></tr></thead>
        <tbody>
          <tr><td>无驱动</td><td class="num">0</td><td class="num">3.10 rad —— <b>1.61 s 倒掉</b></td></tr>
          <tr><td>a = 0.1, ω = 20</td><td class="num">4 &lt; 19.6（不达标）</td><td class="num">3.10 rad —— <b>1.80 s 倒掉</b></td></tr>
          <tr><td>a = 0.1, ω = 50</td><td class="num">25 &gt; 19.6</td><td class="num">0.0500 rad —— <b>保持有界</b></td></tr>
          <tr><td>a = 0.1, ω = 200</td><td class="num">400 &gt; 19.6</td><td class="num">0.0500 rad —— <b>保持有界</b></td></tr>
        </tbody>
      </table>
      <p>
        ⟹ <b>「高频产生有效力」是真的</b>：阈值 a²ω² &gt; 2gl 精确预言了哪一组能稳、哪一组倒。
        但接着算上限，就到此为止了 ——
      </p>
      <div class="enfml">U<sub>eff</sub> = ¼·m·a²ω²　｜　E<sub>drive</sub> = ½·m·a²ω²　⟹　U<sub>eff</sub> / E<sub>drive</sub> = <b>1/2</b>（五组参数全是 0.500000）</div>
      <p class="note warn">
        ⚠️ <b>有效势永远只是驱动能量的一半，一分不多。</b>所以「高频 ⟹ 有效力」成立，
        <b>「有效力 ⟹ 能量放大」不成立</b>。而且阈值 a²ω² &gt; 2gl 可以改写成
        <b>(aω)² &gt; 2gl</b> —— 起作用的是<b>速度幅值 aω</b>，
        <b>频率 ω 在阈值里根本没出现</b>。这与六-6 那张表是同一件事：
        定局的是速度幅值（也就是能量），不是频率。
      </p>

      <h4 class="en-h4">六-8　那三句养生名言，在力学里各落在一个量上</h4>
      <p>
        老师给的：<b>「生命的现象在于运动，生命的本质在于平衡，生命的源泉在于静止。」</b>
        我不会说「古人早就懂热力学」——那是硬套。但把三个词换成力学量之后，
        <b>它们各自落在本页不同的位置，连起来正好是一条完整的链</b>：
      </p>
      <table class="spec">
        <thead><tr><th>那句话</th><th>力学的对应物</th><th>本页算出来的数</th></tr></thead>
        <tbody>
          <tr><td><b>现象在于运动</b></td>
            <td>可观测的永远是<b>变化率</b>，不是位置本身。⟨x⟩ = 0 什么都看不见；
              看得见的是涨落 ⟨x²⟩<sup>1/2</sup> = A/√2</td>
            <td class="num">⟨x⟩ 恒 0；⟨x²⟩<sup>1/2</sup> 六个频率档全是 0.707107</td></tr>
          <tr><td><b>本质在于平衡</b></td>
            <td>稳态 / 定态。<b>平衡不是「没有流」，是流入 = 流出</b> —— 这正是闸门 ④</td>
            <td class="num">⟨P<sub>in</sub>⟩ = ⟨P<sub>out</sub>⟩ = 1/(2R)：R = 0.1 时两边都 4.9992，<b>净输出 0</b>，而环流 49.9999</td></tr>
          <tr><td><b>源泉在于静止</b></td>
            <td>基态 / 零点能：<b>静止的东西里确实有能量，ħω/2 ≠ 0</b>；
              但它是<b>不可提取</b>的</td>
            <td class="num">1 μm 处 Casimir 压强 1.3007 mPa 全部来自这里；拉回去付的功与借出的差 <b>0.000e+00</b></td></tr>
        </tbody>
      </table>
      <p>
        ⟹ 三句合起来是一条链，而<b>本页四个环节正好是它的展开</b>：
        源泉（基态：有能量、不可提取）→ <b>破缺</b>（要提取，必须打破均匀、造出梯度）
        → 平衡（稳态账本：流入 = 流出）→ 现象（可观测的涨落）。
        <b>缺的是第二环</b>：不是「源泉」，是「破缺」。本页第 ④ 环的不对称、Ⅵ 页的 μ，干的就是这件事。
      </p>
      <p class="note warn">
        ⚠️ <b>界限必须说清</b>：「源泉」是<b>能量库</b>，不是<b>能源</b>。
        一库不可提取的能量，在账本上与零没有区别 —— 这就是 0 = ∞ 写不成等式的物理原因，
        也是闸门 ④ 的判据。若认为它应当可提取，需要给出的正是那一行：
        <b>流入是什么、从哪来、多大</b>。
      </p>
      <p class="note">
        <b>裁决</b>：六-6 ～ 六-8 结论【<b>规范冗余 · 有能量 · 无可用功</b>】。
        「频率无限、看似不动」的正规身份是<b>表象选择</b>（见六-5 附注）：两个表象给出同一组可观测值，
        实验分辨不了，<b>因此也不会多出一分可提取的功</b>。
        三句名言作为<b>修炼体感</b>的描述我不判 —— 它完全成立；
        只是当它被转写成<b>能量账</b>时，「源泉」必须降为「库」，否则那一行写不出来。
      </p>

'''


def main(dry=False):
    s = io.open(P, encoding='utf-8').read()
    n = s.count(ANCHOR)
    assert n == 1, '锚点计数 %d（应为 1）' % n
    if 'en-h4">六-6' in s:
        print('已存在六-6，跳过（幂等）')
        return
    s2 = s.replace(ANCHOR, ADD + ANCHOR)
    if dry:
        print('[dry] 将插入 %d 字符' % len(ADD))
        return
    io.open(P, 'w', encoding='utf-8', newline='\n').write(s2)
    b = io.open(P, 'rb').read()
    print('koilon_energy.py bytes', len(b), 'crlf', b.count(b'\r\n'))
    for k in ('六-6', '六-7', '六-8', 'Kapitza', '1.414213562373', '0.500000', '1.3007 mPa'):
        print(' ', k, s2.count(k))


if __name__ == '__main__':
    import sys
    main(dry='--dry' in sys.argv)
