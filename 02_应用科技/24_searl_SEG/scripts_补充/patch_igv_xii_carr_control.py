# -*- coding: utf-8 -*-
"""
patch_igv_xii_carr_control.py
在《IGV飞碟_三环启动与月球航线.html》里插入 Ⅻ —— 与卡尔 OTC-X1 的控制系统对比。
行尾一律 CRLF（该页是全 CRLF 文件）；写入走 r+b + seek(0) + truncate。
三个锚点各带幂等闸门：旧锚点 count==1、新标记 count==0。
"""
import hashlib
import os
import sys

SRC = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\IGV飞碟_三环启动与月球航线.html"
DRY = '--dry' in sys.argv

NAV_OLD = '  <button data-v="v11">Ⅺ 抽打陀螺</button>\r\n'
NAV_NEW = NAV_OLD + '  <button data-v="v12">Ⅻ 对比卡尔 OTC-X1</button>\r\n'

MAIN_OLD = '</main>\r\n'
MAIN_NEW = '<!--__XII__-->\r\n</main>\r\n'

JS_OLD = 'requestAnimationFrame(loop);\r\n\r\n})();\r\n</script>'
JS_NEW = 'requestAnimationFrame(loop);\r\n\r\n/*__XII_JS__*/\r\n})();\r\n</script>'

# ══════════════════════════════════════════════════════════════════
SECTION = r'''<!-- ══════════════════ Ⅻ 与卡尔 OTC-X1 的控制系统对比 ══════════════════ -->
<section class="view" id="v12">
  <div class="card">
    <h2>Ⅻ 与卡尔 OTC-X1 的控制系统对比 —— <span class="hl">同一句「减功率」，两次独立到达</span></h2>
    <p class="desc">
      前十一节讲的是<b>这台机器怎么开</b>。这一节换一个坐标系：把 IGV 放到
      <b>1958 年俄克拉何马州的卡尔（O. T. Carr）OTC-X1</b> 旁边，只看一件事 —— <b>「怎么转向」</b>。
      两边相隔十年、隔一个大洋、彼此<b>没有任何引用关系</b>，但描述转向的那句话几乎是同一个模子：
      <b>在环上挑一个点，把这个点的功率减掉</b>。
      <br>本节把这句话写成一个 <b>6×N 控制分配矩阵</b>，于是「像不像」不再靠感觉，
      而变成一个<b>可以算出来的秩</b>。<span class="ev c">C 本项目推演</span>
    </p>

    <div class="gapbox">
      <div class="big">🔴 一句话结论：两机的控制秩都是 3，而且缺的是同一维</div>
      <p class="note" style="margin-top:8px">
        Carr 单环 12 块、Searl 单圈 64 格 —— <b>控制分配矩阵的秩都恒为 3，与执行器数无关</b>。
        更强的结果：把 IGV 的 cell（原文 §50 口径「该扇区升力归零 + 向下 drag」）写成矩阵，
        它和 Carr「<b>12 块全部纯轴向（β = 0）</b>」<b>张成同一个三维子空间</b>（脚本实算 <code>same_span = True</code>，
        残差 &lt; 1e-7）。<br>
        ⇒ <b>IGV 正好落在 Carr 那张设计表的 β = 0 那一格里。</b>
        而那张表是去年为 Carr 一个人算的 —— 它无意中已经把 Searl 的机器包含在内了。<br>
        差别因此不在「能不能转」，而在三件工程实现：<b>① 12 格 vs 64 格；② 模拟量 vs 开关量；③ 三环是推力环还是转子。</b>
      </p>
    </div>
  </div>

  <div class="card">
    <h3 class="h3s">A · 两份原始描述，同一句控制律</h3>
    <div class="row">
      <div class="col">
        <blockquote class="q">
          <span class="ev a">A</span> <b>卡尔 · 1958 年专利（US2912244A「Amusement Device」）</b><br>
          「with the flick of a switch … alter our course in any desired direction by
          <b>interposing artificial variable resistances</b> among the natural forces of pressure in
          <b>differential relationships</b>」
          <span class="zi">拨一下开关……在自然压力之间<b>插入可变的人造阻抗</b>，靠<b>差分关系</b>改变航向。</span>
          <span class="en">Tim Ventura 转述同一件事时用的是工程师语言：
          「<b>Reducing power to one magnet while maintaining the others</b>」——「把一块磁铁的功率降下来，其余维持不动」。</span>
        </blockquote>
        <p class="note">
          关键词是 <b>reducing</b>：一个可以连续调的<b>量</b>。12 块磁铁各有一路可调阻抗，
          所以卡尔的控制量是<b>模拟量</b>。
        </p>
      </div>
      <div class="col">
        <blockquote class="q">
          <span class="ev a">A</span> <b>瑟尔 · 授权传记 p38 / 四卷 f4 §50</b><br>
          「you are just <b>denying power to a certain point</b>」
          <span class="zi">你只是<b>在某个点位上把功率扣掉</b>。</span>
          <span class="en">「Under power it acts at both an <b>electrical and magnetic switch</b>.
          <b>It cuts the electric power</b> from underneath grid at the same time revise the magnetic field of
          that segment area. The magnetic field then acts in a <b>downward thrust termed drag</b>
          acting upon that segment area.」</span>
        </blockquote>
        <p class="note">
          关键词是 <b>cuts / switch</b>：一个<b>开关</b>。64 格各有一根液压顶杆把它从水平扳到垂直，
          断能是二态的，所以瑟尔的控制量是<b>开关量</b>。<br>
          ⇒ <b>这一句措辞差异（reducing vs denying）是本节后面所有差异的根。</b>
        </p>
      </div>
    </div>

    <table class="spec">
      <thead><tr><th style="width:12%">要素</th><th style="width:26%">Carr · OTC-X1</th><th style="width:26%">Searl · IGV</th><th style="width:36%">判定</th></tr></thead>
      <tbody>
        <tr><td><b>控制原语</b></td>
            <td>环上挑一块，降它的功率</td>
            <td>环上挑一格，扣它的功率</td>
            <td class="ok"><b>同一句</b>：单点减能 ⟹ 差分升力 ⟹ 倾斜</td></tr>
        <tr><td><b>控制量性质</b></td>
            <td>模拟量（variable resistance）</td>
            <td>开关量（switch / cuts）</td>
            <td class="warn"><b>这里不一样</b>，见 G 节：方向与幅度能否分开调</td></tr>
        <tr><td><b>几何</b></td>
            <td>12 块 / 环，三层同心环</td>
            <td>64 格 / 圈，只有最外一圈</td>
            <td class="warn">差 5.33 倍分辨率，且环数不同，见 E · H</td></tr>
      </tbody>
    </table>
  </div>

  <div class="card">
    <h3 class="h3s">B · 把 IGV 也写成一个 6×N 矩阵</h3>
    <p class="note">
      每个执行器在位置 <code>r</code>、沿单位方向 <code>u</code> 出力，对整机贡献一个六维 wrench
      <code>[ u ; r × u ]</code>。N 个拼起来就是控制分配矩阵 A，<b>rank(A) 就是这台几何能独立产生的运动维数</b>。
      与电压、磁体、功率<b>全部无关</b>。
    </p>
    <div class="fml">w_k = [ u_k ; r_k × u_k ]                        6×1 列
IGV cell（§50 逐字口径）:  u_k = (0, 0, −1)      该扇区升力归零 + 向下 drag
                 ⟹  w_k = [ 0, 0, −(L0+D) ; +(L0+D)·R·e_φ(φ_k) ]
A = [ w_0  w_1  …  w_(N−1) ]                     6×N
rank(A) = 3                                      任何 N 都是 3</div>
    <table class="spec">
      <thead><tr><th class="num">N（单元数）</th><th class="num">12</th><th class="num">16</th><th class="num">22</th><th class="num">32</th><th class="num">64</th><th class="num">96</th></tr></thead>
      <tbody>
        <tr><td><b>rank</b></td><td class="num">3</td><td class="num">3</td><td class="num">3</td><td class="num">3</td><td class="num"><b>3</b></td><td class="num">3</td></tr>
        <tr><td>每列的力</td><td class="num" colspan="6">全部为 (0, 0, −1) —— 只有竖直分量，横向恒为 0</td></tr>
        <tr><td>每列的力矩</td><td class="num" colspan="6">全部落在 xy 平面内 —— Mz 恒为 0</td></tr>
      </tbody>
    </table>
    <p class="srcnote">
      ★ <b>64 个开关不是 64 个自由度</b>，而是同一个三维子空间上的 64 种取法。
      这一点最容易误读：中文资料把「64」当成能力，其实它是<b>分辨率</b>。
      <br>脚本：<code>scripts_补充/seg_igv_carr_control_compare.py</code> 第 A 节（纯 Python，两遍修正 Gram-Schmidt）。
    </p>
  </div>

  <div class="card">
    <h3 class="h3s">★ C · 同构证明：IGV 64 格 ≡ Carr 单环 β = 0</h3>
    <p class="note">
      Carr 那套几何的一般形式是「每块沿自身轴出力，轴相对竖直倾 β」，其列向量为
      <code>[ sinβ·e_r + cosβ·e_z ; R·cosβ·e_φ ]</code>。
      把 <b>β = 0</b> 代进去 —— 后面那一项恰好退化成<b>纯 −e_z 的力 + 纯 e_φ 的力矩</b>，
      这正是 IGV 的 cell 在原文里被描述的效果。
    </p>
    <div class="fml">Carr  β = 0 :   u_k = e_z        ⟹ w_k = [ 0,0,1 ; −R·e_φ(φ_k) ]
IGV   cell :   u_k = −e_z      ⟹ w_k = [ 0,0,−1 ; +R·e_φ(φ_k) ]
                                ↑ 只差一个整体符号，列空间完全相同</div>
    <table class="spec">
      <thead><tr><th style="width:30%">检查项</th><th style="width:22%">结果</th><th style="width:48%">含义</th></tr></thead>
      <tbody>
        <tr><td>IGV 64 格 rank</td><td class="num">3</td><td>—</td></tr>
        <tr><td>Carr 12 块 β=0 rank</td><td class="num">3</td><td>—</td></tr>
        <tr><td><b>两个列空间是否相同</b></td><td class="num ok"><b>True</b></td>
            <td>互相投影残差 &lt; 1e-7 ⟹ <b>可达的 wrench 集合形状完全相同</b></td></tr>
        <tr><td>共用子空间</td><td class="num">Fx=Fy=Mz=0</td>
            <td>只剩 Fz、Mx、My 三个自由量</td></tr>
      </tbody>
    </table>
    <p class="srcnote">
      🔑 <b>这条结论为什么值得单列一节</b>：<code>AAA_SEG是聚变推进器吗…</code> 的 §7.5.14 第二节那张斜表里，
      β = 0 那一行原本只写着一句「<b>Fx、Fy、Mz 全为 0，只剩 Fz、Mx、My</b>」——
      那是为 Carr 推的极限情形，当时当作「一种退化」。
      现在看，<b>瑟尔的整台飞行器就活在这一格里</b>：他不是没做到倾斜，而是根本不需要倾斜。
      两页在此对接。
    </p>
  </div>

  <div class="card">
    <h3 class="h3s">★ D · 一条可推导的结论：打 φ_k 的那一格 ⟹ 朝 φ_k 的那个方向倾</h3>
    <p class="note">
      Ⅺ B 里那句「<b>打 φ_addr 就折向 φ_addr</b>」当时只敢标
      <span class="ev c">C 几何读法</span>，因为它是我从图上读出来的，原文只说了「改变该扇区磁场 / 产生向下 drag」。
      有了矩阵以后，它可以<b>被推出来</b>，而且只占三行：
    </p>
    <div class="fml">① 该格动作的净 wrench： M = (L0+D) · R · e_φ(φ_k)       —— 力矩轴 = 该处的切向
② M 与 e_z 垂直  ⟹ 机体只绕<b>水平轴</b>转，不会自转（Mz = 0，见 I 节）
③ d(e_z)/dt ∝ M × e_z ∝ e_φ × e_z = e_r(φ_k)          —— 顶轴朝该格方位偏</div>
    <table class="spec">
      <thead><tr><th class="num">k</th><th class="num">φ_k</th><th class="num">M/|M| · e_φ</th><th class="num">(e_φ × e_z) · e_r</th><th class="num">倾的方向 · e_r</th></tr></thead>
      <tbody>
        <tr><td class="num">0</td><td class="num">0°</td><td class="num">+1.000000</td><td class="num">+1.000000</td><td class="num">+1.000000</td></tr>
        <tr><td class="num">16</td><td class="num">90°</td><td class="num">+1.000000</td><td class="num">+1.000000</td><td class="num">+1.000000</td></tr>
        <tr><td class="num">32</td><td class="num">180°</td><td class="num">+1.000000</td><td class="num">+1.000000</td><td class="num">+1.000000</td></tr>
        <tr><td class="num">48</td><td class="num">270°</td><td class="num">+1.000000</td><td class="num">+1.000000</td><td class="num">+1.000000</td></tr>
        <tr><td class="num">63</td><td class="num">354.375°</td><td class="num">+1.000000</td><td class="num">+1.000000</td><td class="num">+1.000000</td></tr>
      </tbody>
    </table>
    <p class="note">
      🔑 <b>两件附带的事</b>：<br>
      ① 结论对原文的歧义<b>是稳健的</b> —— 「升力归零」与「额外向下 drag」两种读法的<b>符号一致</b>，
      因为两者的净效果都是「该方位多了一个向下的力」，只是 L0+D 里 D 那一项在不在。
      <br>② 它与常识一致：<b>右边掉升力 ⟹ 向右滚 ⟹ 推力矢量偏右 ⟹ 向右加速</b>。
      这一步虽然是中学力学，但原先缺的就是「右边掉升力」这一环 —— 现在它是 §50 的原文。
      <span class="ev b">B 原文 + 本项目推导</span>
    </p>
  </div>

  <div class="card">
    <h3 class="h3s">E · 逐项差异表（十二项）</h3>
    <table class="spec">
      <thead><tr><th style="width:14%">项</th><th style="width:34%">Carr · OTC-X1（1958）</th><th style="width:34%">Searl · IGV（1968–）</th><th style="width:18%">差在哪</th></tr></thead>
      <tbody>
        <tr><td><b>① 原始控制语</b></td><td>reducing power to one magnet</td><td>denying power to a certain point</td><td class="ok">同一句</td></tr>
        <tr><td><b>② 执行器</b></td><td>周缘电磁铁 12 块 / 环，共三环</td><td>flight cell 64 格，只有一圈</td><td>数量 5.33×</td></tr>
        <tr><td><b>③ 单体的力</b></td><td>沿自身轴：法向 cosβ + 径向 sinβ</td><td>该扇区净力沿 −z（升力归零 + drag）</td><td class="bad">本表最要紧的一行</td></tr>
        <tr><td><b>④ 控制量</b></td><td>模拟量，可连续调</td><td>开关量，全有 / 全无</td><td class="bad">决定航迹形状</td></tr>
        <tr><td><b>⑤ 方位分辨率</b></td><td>360° / 12 = <b>30°</b></td><td>360° / 64 = <b>5.625°</b></td><td>细 5.33×</td></tr>
        <tr><td><b>⑥ 单次力矩</b></td><td>R·sinβ/12 = <b>0.404 m</b>（β=45°）</td><td>R/64 = <b>0.086 m</b></td><td>大 4.70×</td></tr>
        <tr><td><b>⑦ 控制分配秩</b></td><td>3（单环）/ 5（±交替）/ <b>6</b>（三环带切向）</td><td><b>3</b>（任何 N；加切向仍 3）</td><td class="bad">结构性差异</td></tr>
        <tr><td><b>⑧ 横向力</b></td><td>有，但与力矩<b>刚性耦合</b> κ = R cotβ = 6.86 m</td><td><b>恒为 0</b>（κ → ∞）</td><td>一个「捆着给」，一个「不给」</td></tr>
        <tr><td><b>⑨ 偏航 Mz</b></td><td>单环恒 0；第三环切向补到 6</td><td>恒 0，也不需要（先倾后移）</td><td>见 I 节</td></tr>
        <tr><td><b>⑩ 第二条通道</b></td><td>无 —— 只有稳态调功</td><td>有 —— plunger 脉冲打滚筒（陀螺效应）</td><td class="warn">IGV 多一条<b>瞬态</b>通道</td></tr>
        <tr><td><b>⑪ 转向手段</b></td><td>功率差分 ⟹ 力矩 ⟹ 倾转</td><td>打一格 / 切环 ⟹ 升力缺口 ⟹ 倾 14°</td><td class="ok">同一物理：先倾后移</td></tr>
        <tr><td><b>⑫ 航迹</b></td><td>理论上可连续（模拟量）</td><td><b>必然是折线</b>（离散 + 开关）</td><td>见 G 节</td></tr>
      </tbody>
    </table>
    <p class="srcnote">
      ⚠️ 第 ⑫ 行只说「理论上」：<b>没有任何 OTC-X1 的飞行记录</b>（Carr 那条线连一台独立验证的样机都没有，
      Naing 的五个原型升力一律为零）。所以「Carr 能飞圆弧」不是结论，只是<b>模型允许</b>。
    </p>
  </div>

  <div class="card">
    <h3 class="h3s">F · 量化：方位分辨率 × 单次力矩粒度，两头是反向的</h3>
    <table class="spec">
      <thead><tr><th style="width:26%">量</th><th class="num">Carr（R = 6.86 m，12 块）</th><th class="num">IGV（R = 5.50 m，64 格）</th></tr></thead>
      <tbody>
        <tr><td><b>可打到的最细方位</b></td><td class="num">30.000°</td><td class="num"><b>5.6250°</b></td></tr>
        <tr><td><b>单次动作的力矩 / 总推力</b></td><td class="num">0.404 m（β=45°）</td><td class="num">0.0859 m</td></tr>
        <tr><td>同上（β=30° / 60°）</td><td class="num">0.286 / 0.495 m</td><td class="num">0.0859 m（与 N 无关）</td></tr>
        <tr><td><b>两者之比</b></td><td class="num" colspan="2"><b>4.70 倍</b> —— 粗的那台每次给的力矩反而大</td></tr>
      </tbody>
    </table>
    <p class="note">
      🔑 这一格有个反直觉的味道：<b>格数多 5.33 倍，单次力矩就小 4.70 倍</b>。
      因为力矩臂是同一量级的半径，而每格分摊的推力是 F/N。
      <br>⇒ <b>细粒度 × 小力矩 ⟹ 只能靠「连续小打」逼近目标 ⟹ 航迹必然由许多小折段拼成。</b>
      这正好是 Ⅵ 那张 Z 字图的数值底子：不是他想走折线，是<b>他的执行器只能一格一格地打</b>。
      <span class="ev c">C 本项目推演</span>
    </p>
  </div>

  <div class="card">
    <h3 class="h3s">★ G · 开关量的代价：方向与幅度绑死，不能各调各的</h3>
    <p class="note">
      模拟量可以「转角同时保幅度」；开关量不行。只断一格 ⟹ 方向 = 该格方位（64 档），<b>幅度固定为 1 个单位</b>。
      想转到两格中间，就必须同时断两格 —— 而这时幅度一定会变：
    </p>
    <table class="spec">
      <thead><tr><th class="num">两格相隔</th><th class="num">1 格</th><th class="num">2 格</th><th class="num">4 格</th><th class="num">8 格</th><th class="num">16 格</th><th class="num">32 格</th></tr></thead>
      <tbody>
        <tr><td>合力矩幅度（单位）</td><td class="num">1.9976</td><td class="num">1.9904</td><td class="num">1.9616</td><td class="num">1.8478</td><td class="num">1.4142</td><td class="num"><b>0</b></td></tr>
        <tr><td>方向可转（相对第 1 格）</td><td class="num">+2.812°</td><td class="num">+5.625°</td><td class="num">+11.25°</td><td class="num">+22.5°</td><td class="num">+45.0°</td><td class="num">+90.0°</td></tr>
      </tbody>
    </table>
    <p class="note">
      🔑 想转<b>半档</b>（+2.8125°）⟹ 幅度必须掉到 1.9988；想保住幅度 1 ⟹ 只能整档走 5.625°。
      <b>方向与幅度共用一个自由度</b>，这正是开关量相对模拟量的代价。<br>
      ⚠️ 注意最后一列：<b>对径两格同时断 ⟹ 力矩完全抵消</b>（幅度 0、方向无定义）。
      这个「死点」在模拟量里不存在（可以一边 0.5 一边 0.4），在开关量里是硬约束。
      <br>⇒ 若 IGV 真要做小信号配平（把倾角稳在 13.9° 而不是 14.1°），<b>唯一的出路是占空比</b>
      （让单元以某个频率开合、取时间平均）。<b>而原文通篇没有提到任何调制 / 占空比 / 频率控制。</b>
      <span class="ev c">C 本项目推演</span>
    </p>
  </div>

  <div class="card">
    <h3 class="h3s">H · 同一个「三环」，两种身份 —— 这才是两机最本质的差别</h3>
    <p class="note">
      两台机器都有「三环」，所以很容易被当成同一件事。但在这套语言里，三环的身份完全不同：
    </p>
    <table class="spec">
      <thead><tr><th style="width:20%">三环是什么</th><th style="width:34%">Carr：<b>推力环</b></th><th style="width:34%">Searl：<b>转子</b></th><th style="width:12%">后果</th></tr></thead>
      <tbody>
        <tr><td>每环装什么</td><td>12 块电磁铁（每环都是推力）</td><td>12 / 22 / 32 套滚筒（磁路与角动量）</td><td>—</td></tr>
        <tr><td>半径</td><td>三环异径 ⟹ κ 三个值</td><td>推力单元只在最外一圈 ⟹ κ 一个值</td><td>—</td></tr>
        <tr><td><b>对 rank 的贡献</b></td><td>3 ⟹ 5 ⟹ <b>6</b></td><td><b>0</b>（三环根本不进控制分配矩阵）</td><td class="bad">决定性</td></tr>
        <tr><td>在本书里的角色</td><td>转向机构</td><td>发电 + 角动量 + 陀螺通道（plunger 打的就是它）</td><td>—</td></tr>
      </tbody>
    </table>
    <p class="note">
      ★ 一个<b>反事实</b>算一下就知道这条差别有多硬：假定把 flight cell 也装到三个滚筒环上
      （半径取 2.2 / 3.8 / 5.5 m，比例照 12 / 22 / 32），控制分配矩阵会变成：
    </p>
    <table class="spec">
      <thead><tr><th style="width:44%">假设配置</th><th class="num">执行器</th><th class="num">rank</th></tr></thead>
      <tbody>
        <tr><td>三环全装 cell，纯轴向（β=0）</td><td class="num">66</td><td class="num">3</td></tr>
        <tr><td>三环全装 cell，同倾 45°</td><td class="num">66</td><td class="num"><b>5</b></td></tr>
        <tr><td>三环全装 cell，倾 45° + 切向 30°</td><td class="num">66</td><td class="num"><b>6</b></td></tr>
        <tr><td><b>实际：只有最外圈 32 格</b></td><td class="num">32</td><td class="num"><b>3</b></td></tr>
      </tbody>
    </table>
    <p class="note">
      🔑 所以 <b>IGV 的 rank 3 不是设计失误，是「只做一圈推力单元 + 用倾转转向」这个选择的必然结果</b>。
      他把三环的力气花在磁路上，就没打算用三环转向 —— 这与他那句
      「<b>切掉一块 ⟹ 那里就没有推进力</b>」是同一个思路的两个说法：<b>转向靠打破对称，不靠多自由度。</b>
      <br>⚠️ 上表是<b>假想配置</b>（半径 2.2 / 3.8 / 5.5 为假定值），Searl 从未这样设计。<span class="ev c">C</span>
    </p>
  </div>

  <div class="card">
    <h3 class="h3s">I · 偏航：同一条 Mz ≡ 0，一边是稳定，一边是隐患</h3>
    <p class="note">
      两机在这条上完全一样：<b>单环、单元力无切向分量 ⟹ Mz ≡ 0</b>（脚本对两边各随 400 组随机出力，
      |Mz|/|M| 最大 8.7e-16）。但同一条结论，落到两台机器上含义正相反：
    </p>
    <div class="row">
      <div class="col">
        <p class="note" style="margin-top:0">
          <b>① 对 IGV：这是好事。</b>机体<b>不会自发自转</b>，倾角方向一旦定住就稳在那儿
          —— 这与原文 p37「the bow ring … <b>keeps it there level and constant</b>」对得上。
          而且<b>它不需要偏航</b>：这是一台「先倾后移」的机器，航向由倾的方向决定，
          机体「头朝哪」不影响往哪飞（和四旋翼一样）。<b>缺一个偏航通道，在这里不是缺陷。</b>
        </p>
        <p class="note">
          顺带给出一条<b>可证伪</b>：如果 cell 真带切向分量，Mz 就不再恒 0，这台机就能产生偏航力矩；
          而<b>原著通篇没有「悬停自转 / 原地调头」的任何描述</b>。⟹ 反证：cell 的力基本无切向分量。
        </p>
      </div>
      <div class="col">
        <p class="note" style="margin-top:0">
          <b>② 对 OTC-X1：这是隐患。</b>Carr 的三环是<b>对转滚筒</b>，携带巨大角动量
          （§7.5.14 六：总角动量 <code>L = I₁ω₁ − I₂ω₂</code> 只由转速决定，<b>内力矩改不动 L</b>）。
          一台<b>携带大角动量、却拿不出偏航力矩</b>的机器，姿态在偏航方向上等于没有闭环
          —— 这才是三环必须存在的真正理由之一，而<b>不是</b>「三环才能转向」
          （那句已被 §7.5.14 三推翻：单环 ±45° 交替就是 5）。<br>
          ⇒ 一句话：<b>同一条 Mz ≡ 0，在 IGV 是「用不着」，在 OTC-X1 是「躲不开」。</b>
        </p>
      </div>
    </div>
  </div>

  <div class="card">
    <h3 class="h3s">J · 交互：两个环并排，点一格看它给出什么力矩</h3>
    <div class="row">
      <div class="col">
        <canvas class="sim" id="cCtl" width="660" height="430" style="max-width:660px"></canvas>
        <div class="ctrl">
          <label>卡尔倾角 <span class="kv">β</span>
            <input type="range" id="sCtlBeta" min="0" max="90" step="5" value="45">
            <span class="val" id="sCtlBetav">45°</span></label>
          <label>IGV 单元数 <span class="kv">N</span>
            <input type="range" id="sCtlN" min="8" max="64" step="8" value="64">
            <span class="val" id="sCtlNv">64</span></label>
        </div>
        <div class="legend">
          <span><span class="chip" style="background:#8b000e"></span>被选中的单元</span>
          <span><span class="chip" style="background:#00568f"></span>其余单元</span>
          <span><span class="chip" style="background:#1b6a50"></span>倾的方向（e_r）</span>
          <span><span class="chip" style="background:#875f00"></span>力矩轴（e_φ）</span>
        </div>
        <p class="note" id="ctlVerdict">—</p>
      </div>
      <div class="col">
        <p class="note" style="margin-top:0">
          <b>怎么看</b>：左右两个环各代表一台机器，环上每一格是一个执行器。
          <b>点任意一格</b>，图上会从圆心画出两支箭头 ——
          <span class="kv">绿色 = 该格被扣掉后碟体倾的方向</span>，
          <span class="kv">橙色虚线 = 力矩轴</span>。两者永远<b>互相垂直</b>，且都在水平面内
          （这就是 Mz ≡ 0 的图形含义）。
        </p>
        <p class="note">
          <b>拖 β</b>：左边卡尔的环会跟着倾，右上角 <code>rank</code> 实时重算。
          你会看到它在 15°–75° 之间一直是 3，只有到 90° 掉到 2 —— 与 §7.5.14 那张表逐格一致。
          <br><b>拖 N</b>：右边瑟尔的格数变，<code>rank</code> 永远是 3。
        </p>
        <p class="srcnote">
          本图是<b>纯几何演示</b>：只画方向与秩，<b>不画力的大小</b>、不画时间过程。
          空心方块的位置是示意，不代表真实半径比例（卡尔 6.86 m / IGV 5.50 m 画成了等大）。
          <span class="ev c">C 本项目推演</span>
        </p>
      </div>
    </div>
  </div>

  <div class="card">
    <h3 class="h3s">K · 三条可证伪预判 + 与 §7.5.14 的对接</h3>
    <table class="spec">
      <thead><tr><th style="width:8%">编号</th><th style="width:46%">预判</th><th style="width:46%">怎么推翻它</th></tr></thead>
      <tbody>
        <tr><td class="num"><b>P1</b></td>
            <td>cell 的力<b>没有切向分量</b> ⟹ 该机拿不出偏航力矩 ⟹ 不应有「悬停自转 / 原地调头」的记载</td>
            <td>找到任何一条「IGV 悬停时自转」的原始记录（访谈、照片序列、目击）</td></tr>
        <tr><td class="num"><b>P2</b></td>
            <td>控制量是开关量 ⟹ 小信号配平只能靠占空比 ⟹ 若用占空比，则「柱塞脉动 / 单元开合」应该有可听的<b>拍频</b>或振动</td>
            <td>若日后有 IGV 运行的录音 / 振动记录<b>完全没有周期性</b>，说明另有模拟调节手段（原文未写）</td></tr>
        <tr><td class="num"><b>P3</b></td>
            <td>卡尔的 12 块是模拟量差分 ⟹ 模型允许「带横移的悬停」，但<b>必伴滚转</b>（κ = 6.86 m 把力矩锁在横移上）</td>
            <td>若真出现 OTC-X1 悬停影像，<b>纯平移而无任何滚转摆动</b> ⟹ 该模型被推翻</td></tr>
      </tbody>
    </table>
    <p class="note">
      🔗 <b>两页对接点（四处）</b>：<br>
      ① <b>§7.5.14 二</b> 的斜表 β = 0 行 ⟹ 就是本节的 IGV（C 节）；<br>
      ② <b>§7.5.14 五</b> 的倾转表 ⟹ 本页原文的 <b>14°</b> 代进去是 <b>0.2493 g = 2.445 m/s²、推力 +3.1%</b>，
         正好夹在该表 10°（0.176 g）与 15°（0.268 g）两行之间 —— 两张表是同一族曲线；<br>
      ③ <b>§7.5.14 六</b> 的偏航守恒 ⟹ 本节的 I 节（同一条 Mz ≡ 0 的两面）；<br>
      ④ <b>§7.5.14 三</b> 的「三环才能转向」被推翻 ⟹ 本节 H 节给出另一半原因：<b>三环在 Searl 那边根本不是推力环</b>。
    </p>
    <p class="srcnote">
      ⚠️ <b>本节口径</b>：A 节引文为原文（<span class="ev a">A</span>）；B–F 的矩阵计算为<b>精确线性代数</b>
      （模型给定即可复算，非拟合）；G–I 的推论为 <span class="ev c">C</span>。
      本页<b>不主张</b> IGV 的推力机制成立 —— 与全文一致：这是文献考据 + 几何演示。
    </p>
  </div>
</section>
'''

# ══════════════════════════════════════════════════════════════════
JS = r'''
/* ═══════════════════════════════════════════════════════════════
   Ⅻ · 两机控制分配并排（卡尔 12 块 vs IGV N 格）
   口径：只画方向与秩；不画力的大小、不画时间过程。
   ═══════════════════════════════════════════════════════════════ */
const cvCtl = $('cCtl'), gCtl = cvCtl ? cvCtl.getContext('2d') : null;
const CTW = cvCtl ? cvCtl.width : 0, CTH = cvCtl ? cvCtl.height : 0;
let ctlSel = { side: 'igv', k: 0 };

/* 6xN 控制分配矩阵的秩（两遍修正 Gram-Schmidt） */
function ctlRank(cols){
  const basis = [];
  for(let ci = 0; ci < cols.length; ci++){
    const c = cols[ci];
    let n0 = 0; for(let i = 0; i < 6; i++) n0 += c[i]*c[i];
    n0 = Math.sqrt(n0); if(n0 < 1e-12) continue;
    const v = c.slice();
    for(let pass = 0; pass < 2; pass++){
      for(let bi = 0; bi < basis.length; bi++){
        const b = basis[bi];
        let d = 0; for(let i = 0; i < 6; i++) d += v[i]*b[i];
        for(let i = 0; i < 6; i++) v[i] -= d*b[i];
      }
    }
    let n1 = 0; for(let i = 0; i < 6; i++) n1 += v[i]*v[i];
    n1 = Math.sqrt(n1);
    if(n1 / n0 > 1e-8) basis.push(v.map(x => x/n1));
  }
  return basis.length;
}

/* 卡尔：每块沿自身轴出力（β 相对竖直），半径归一化为 1 */
function ctlCarrCols(N, betaDeg){
  const b = betaDeg*D2R, cols = [];
  for(let k = 0; k < N; k++){
    const ph = 2*Math.PI*k/N, sb = Math.sin(b), cb = Math.cos(b);
    const u = [sb*Math.cos(ph), sb*Math.sin(ph), cb];
    const r = [Math.cos(ph), Math.sin(ph), 0];
    cols.push([u[0], u[1], u[2],
               r[1]*u[2]-r[2]*u[1], r[2]*u[0]-r[0]*u[2], r[0]*u[1]-r[1]*u[0]]);
  }
  return cols;
}
/* IGV：该格净力沿 −z（升力归零 + 向下 drag） */
function ctlIgvCols(N){
  const cols = [];
  for(let k = 0; k < N; k++){
    const ph = 2*Math.PI*k/N, u = [0, 0, -1], r = [Math.cos(ph), Math.sin(ph), 0];
    cols.push([u[0], u[1], u[2],
               r[1]*u[2]-r[2]*u[1], r[2]*u[0]-r[0]*u[2], r[0]*u[1]-r[1]*u[0]]);
  }
  return cols;
}

function ctlDraw(){
  if(!gCtl) return;
  const Nc = 12, beta = +$('sCtlBeta').value, Ni = +$('sCtlN').value;
  const rkC = ctlRank(ctlCarrCols(Nc, beta)), rkI = ctlRank(ctlIgvCols(Ni));
  gCtl.clearRect(0, 0, CTW, CTH);

  const panels = [
    { side:'carr', cx:168, cy:250, Rp:118, N:Nc, rk:rkC,
      title:'卡尔 OTC-X1', sub:'12 块 / 环 · 倾角 β = ' + beta + '°' },
    { side:'igv',  cx:492, cy:250, Rp:118, N:Ni, rk:rkI,
      title:'瑟尔 IGV', sub:Ni + ' 格 / 圈 · 单元力 = −z' }
  ];

  for(let pi = 0; pi < panels.length; pi++){
    const P = panels[pi];
    /* 标题 */
    gCtl.fillStyle = '#00568f';
    gCtl.font = 'bold 13px "Microsoft YaHei",sans-serif';
    gCtl.textAlign = 'center';
    gCtl.fillText(P.title, P.cx, 28);
    gCtl.fillStyle = '#32425b';
    gCtl.font = '11.5px Consolas,monospace';
    gCtl.fillText(P.sub, P.cx, 46);
    /* rank 徽标 */
    gCtl.fillStyle = P.rk === 3 ? '#e5f7f0' : '#f0e6f7';
    gCtl.strokeStyle = P.rk === 3 ? '#146b45' : '#4f0076';
    const bw = 92, bh = 26, bx = P.cx - bw/2, by = 56;
    gCtl.beginPath();
    if(gCtl.roundRect) gCtl.roundRect(bx, by, bw, bh, 8); else gCtl.rect(bx, by, bw, bh);
    gCtl.fill(); gCtl.stroke();
    gCtl.fillStyle = P.rk === 3 ? '#146b45' : '#4f0076';
    gCtl.font = 'bold 13px Consolas,monospace';
    gCtl.fillText('rank = ' + P.rk, P.cx, by + 18);

    /* 碟体 */
    gCtl.beginPath();
    gCtl.arc(P.cx, P.cy, P.Rp*0.46, 0, 2*Math.PI);
    gCtl.fillStyle = '#dfe6f2'; gCtl.fill();
    gCtl.strokeStyle = '#bfcce3'; gCtl.lineWidth = 1; gCtl.stroke();
    /* 单元环 */
    gCtl.beginPath();
    gCtl.arc(P.cx, P.cy, P.Rp, 0, 2*Math.PI);
    gCtl.setLineDash([3, 4]); gCtl.strokeStyle = '#bfcce3'; gCtl.stroke();
    gCtl.setLineDash([]);

    /* 每个执行器 */
    for(let k = 0; k < P.N; k++){
      const ph = 2*Math.PI*k/P.N;
      const x = P.cx + P.Rp*Math.cos(ph), y = P.cy - P.Rp*Math.sin(ph);
      const on = (ctlSel.side === P.side && ctlSel.k === k);
      const sz = Math.max(4.2, 13 - P.N*0.11);
      gCtl.save();
      gCtl.translate(x, y);
      gCtl.rotate(-ph);
      gCtl.beginPath();
      gCtl.rect(-sz/2, -sz/2, sz, sz);
      gCtl.fillStyle = on ? '#8b000e' : '#00568f';
      gCtl.fill();
      if(on){ gCtl.strokeStyle = '#5a0009'; gCtl.lineWidth = 2; gCtl.stroke(); }
      gCtl.restore();
    }

    /* 选中格的箭头：e_r（倾的方向，实线）/ e_φ（力矩轴，虚线） */
    if(ctlSel.side === P.side && ctlSel.k < P.N){
      const ph = 2*Math.PI*ctlSel.k/P.N;
      const er = [Math.cos(ph), Math.sin(ph)], et = [-Math.sin(ph), Math.cos(ph)];
      const L = P.Rp*0.85;
      const ax = (d, col, dash, label) => {
        gCtl.beginPath();
        gCtl.setLineDash(dash);
        gCtl.moveTo(P.cx, P.cy);
        const X = P.cx + d[0]*L, Y = P.cy - d[1]*L;
        gCtl.lineTo(X, Y);
        gCtl.strokeStyle = col; gCtl.lineWidth = 2.4; gCtl.stroke();
        gCtl.setLineDash([]);
        gCtl.beginPath();
        const ang = Math.atan2(-(d[1]*L), d[0]*L);
        gCtl.moveTo(X, Y);
        gCtl.lineTo(X - 9*Math.cos(ang - 0.4), Y - 9*Math.sin(ang - 0.4));
        gCtl.lineTo(X - 9*Math.cos(ang + 0.4), Y - 9*Math.sin(ang + 0.4));
        gCtl.closePath(); gCtl.fillStyle = col; gCtl.fill();
        gCtl.fillStyle = col;
        gCtl.font = 'bold 11px Consolas,monospace';
        gCtl.textAlign = 'left';
        gCtl.fillText(label, X + (d[0] >= 0 ? 5 : -30), Y + (d[1] >= 0 ? -6 : 14));
      };
      ax(er, '#1b6a50', [], 'e_r 倾');
      ax(et, '#875f00', [5, 4], 'e_phi 力矩轴');
      /* 选中格引出线 */
      gCtl.beginPath();
      gCtl.arc(P.cx + P.Rp*er[0], P.cy - P.Rp*er[1], 9, 0, 2*Math.PI);
      gCtl.strokeStyle = '#8b000e'; gCtl.lineWidth = 1.6; gCtl.stroke();
    }
  }

  /* 中央分隔线与脚注 */
  gCtl.beginPath();
  gCtl.moveTo(330, 90); gCtl.lineTo(330, 400);
  gCtl.setLineDash([4, 5]); gCtl.strokeStyle = '#bfcce3'; gCtl.lineWidth = 1; gCtl.stroke();
  gCtl.setLineDash([]);
  gCtl.fillStyle = '#32425b'; gCtl.font = '11.5px Consolas,monospace';
  gCtl.textAlign = 'center';
  gCtl.fillText('点环上任一格 ⟹ 看它给出的力矩轴与倾的方向', CTW/2, 418);

  /* 读数 */
  const P = (ctlSel.side === 'igv') ? panels[1] : panels[0];
  const phd = (360*ctlSel.k/Math.max(1, P.N));
  const v = $('ctlVerdict');
  if(v){
    if(ctlSel.side === 'igv'){
      v.innerHTML = '选中 <b>IGV 第 ' + ctlSel.k + ' 格</b>（方位 ' + phd.toFixed(3) + '°）：' +
        '力矩轴 = 切向 e_phi（橙虚线），倾的方向 = 该格方位（绿实线）⟹ ' +
        '碟体<b>朝 ' + phd.toFixed(3) + '° 方向压下并加速</b>；' +
        '本次动作只动 <span class="kv">Fz / Mx / My</span>，<b>不产生偏航</b>。' +
        ' <span class="ev c">C</span>';
    }else{
      v.innerHTML = '选中 <b>卡尔第 ' + ctlSel.k + ' 块</b>（方位 ' + phd.toFixed(3) + '°，β = ' + beta + '°）：' +
        '该块的力含径向分量 ⟹ 力矩与横向力<b>按 κ = R·cotβ 刚性绑定</b>；' +
        '当前 rank = <b>' + rkC + '</b>（' + (rkC === 2 ? '纯径向，连升力都没有' : rkC === 3 ? 'Fx/Fy 与 Mx/My 分不开' : '约束被破开') + '）。' +
        ' <span class="ev c">C</span>';
    }
  }
}

if(cvCtl){
  cvCtl.addEventListener('click', function(ev){
    const rect = cvCtl.getBoundingClientRect();
    const x = (ev.clientX - rect.left) * (CTW / rect.width);
    const y = (ev.clientY - rect.top) * (CTH / rect.height);
    const side = x < 330 ? 'carr' : 'igv';
    const cx = side === 'carr' ? 168 : 492, cy = 250;
    const N = side === 'carr' ? 12 : (+$('sCtlN').value);
    let ph = Math.atan2(cy - y, x - cx);
    if(ph < 0) ph += 2*Math.PI;
    let k = Math.round(ph / (2*Math.PI/N)) % N;
    ctlSel = { side: side, k: k };
    ctlDraw();
  });
  bind('sCtlBeta', v => v + '\u00b0', () => ctlDraw());
  bind('sCtlN',    v => v,             () => ctlDraw());
  ctlDraw();
}
'''


def md5(b):
    return hashlib.md5(b).hexdigest()[:10]


def main():
    raw = open(SRC, 'rb').read()
    s = raw.decode('utf-8')

    # 幂等闸门
    if 'id="v12"' in s:
        print('!! 已经存在 id="v12"，中止（未写入）')
        return 1
    for name, old in (('NAV', NAV_OLD), ('MAIN', MAIN_OLD), ('JS', JS_OLD)):
        c = s.count(old)
        print('  锚点 %-4s count=%d' % (name, c))
        if c != 1:
            print('!! 锚点不唯一，中止'); return 1
    if s.count('__XII__') or s.count('__XII_JS__'):
        print('!! 占位符已存在，中止'); return 1

    sec = SECTION.replace('\n', '\r\n')
    js = JS.replace('\n', '\r\n')

    s2 = s.replace(NAV_OLD, NAV_NEW, 1)
    s2 = s2.replace(MAIN_OLD, MAIN_NEW, 1)
    s2 = s2.replace('<!--__XII__-->', sec, 1)
    s2 = s2.replace(JS_OLD, JS_NEW, 1)
    s2 = s2.replace('/*__XII_JS__*/', js, 1)

    # 完整性
    assert s2.count('id="v12"') == 1
    assert s2.count('data-v="v12"') == 1
    assert s2.count('ctlDraw') >= 4

    out = s2.encode('utf-8')
    print('  旧 %d B md5 %s  nlink=%d' % (len(raw), md5(raw), os.stat(SRC).st_nlink))
    print('  新 %d B md5 %s  (+%d B)' % (len(out), md5(out), len(out) - len(raw)))
    print('  LF=%d  CR=%d   （应相等）' % (out.count(b'\n'), out.count(b'\r')))
    if DRY:
        print('  --dry：未写入')
        return 0
    with open(SRC, 'r+b') as f:
        f.seek(0); f.write(out); f.truncate()
    chk = open(SRC, 'rb').read()
    assert chk == out, '落盘校验失败'
    print('  ✅ 已写入并校验：%d B' % len(chk))
    return 0


if __name__ == '__main__':
    sys.exit(main())
