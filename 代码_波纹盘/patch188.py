# -*- coding: utf-8 -*-
"""补丁188：新增「22_ 外乘(椭圆)」「27_ 内化(椭圆)」两套算法。

师示：蛋形来自 m=1/n（ρ=1/Y 双曲锥）被 m=kn+b 斜切；把 m=1/n 改成 m=n
（ρ=Y·tanθ，取 θ=45° 即直锥 ρ=Y）斜切得到椭圆。对应波纹盘应不同。

实现口径（全部有源码依据）：
  蛋档：x=2sin t/(b+√(b²−4k cos t))，y=m·T1+T2（两极不对称）
  椭圆档：x=sin t / b，y=H_e·(1/2−m−cos t/2)，
          H_e=√(1+k²)(√(b²+4k)−√(b²−4k))/(2k)
  —— 由直锥 ρ=Y 与平面 z=kx+b 的斜切解析解归一化而来（两端与蛋档同高，
     横向在 t=π/2 同为 1/b），但 y(t)=y(π−t) 严格两极对称 ⇒ 真椭圆。

工程做法：视图仍只有 q/p22/p27 三态；新增按钮 data-v=p22e/p27e 只置
EGG_ELL=true 并把 EGG_VIEW 归一到 p22/p27，所有下游（amp、寻优、3D、
评估、存档）全部沿用。补丁写在产物层 rep，锚点取自最终 HTML。
"""
import io

GEN = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
HTML = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/AAA_双波纹盘_EGD蛋对偶相位场_实验台.html'

g = io.open(GEN, encoding='utf-8').read()
h = io.open(HTML, encoding='utf-8').read()

def one(old, tag):
    n = h.count(old)
    if n != 1:
        raise SystemExit('[锚点失败] %s 命中 %d 次' % (tag, n))
    return old

reps = []
def rep(old, new, tag):
    one(old, tag)
    reps.append((old, new, tag))

# ---- 1) 全局算法开关（放在 EGG_VIEW 之后，早于任何绘制/寻优） ----
old = "var EGG_VIEW = 'q';   /* 整蛋档已从界面移除（师示 2026-12-09）⇒ 默认 ¼ 弧对照 */"
new = old + """
/* ★ 补丁188：m=1/n（超双曲锥 ρ=1/Y → 蛋）改成 m=n（直圆锥 ρ=Y → 椭圆）。
   视图仍归一到 q/p22/p27；EGG_ELL 只切换底层 x(t),y(t) 骨架。 */
var EGG_ELL = false;"""
rep(old, new, 'p188-flag')

# ---- 2) 视图按钮：三档 → 五档 ----
old = '<span class="ebseg" id="eggView"><button type="button" data-v="q" class="on">¼弧对照</button><button type="button" data-v="p22">22_ 外乘</button><button type="button" data-v="p27">27_ 内化</button></span>'
new = '<span class="ebseg" id="eggView"><button type="button" data-v="q" class="on">¼弧对照</button><button type="button" data-v="p22">22_ 外乘</button><button type="button" data-v="p22e">22_ 外乘(椭圆)</button><button type="button" data-v="p27">27_ 内化</button><button type="button" data-v="p27e">27_ 内化(椭圆)</button></span>'
rep(old, new, 'p188-buttons')

# ---- 3) 点击：p22e/p27e 归一到 p22/p27，只改 EGG_ELL ----
old = "      EGG_VIEW = bv.getAttribute('data-v') || 'q';"
new = """      var _dv188 = bv.getAttribute('data-v') || 'q';
      /* ★ 补丁188：椭圆档不是第四/第五个视图，而是同一视图的第二套骨架 */
      EGG_ELL = (_dv188 === 'p22e' || _dv188 === 'p27e');
      EGG_VIEW = (_dv188 === 'p22e') ? 'p22' : ((_dv188 === 'p27e') ? 'p27' : _dv188);"""
rep(old, new, 'p188-click')

# ---- 4) 副标题随算法走（A13 连带：新增档位时所有 if/else 文案都要查） ----
old = """      if (sb) sb.textContent = (EGG_VIEW === 'q')
        ? '¼ 弧对照 · 锯齿在内 / sin×a 在外'
        : (EGG_VIEW === 'p22'
            ? ('22_ 外乘 amp · ' + p22Txt(P22_LO) + 'π → ' + p22Txt(P22_T) + 'π')
            : (EGG_VIEW === 'p27'
                ? ('27_ 内化 · ' + p22Txt(P27_LO) + 'π → ' + p22Txt(P27_T) + 'π')
                : 'x(t),y(t) · 上下盘各一组 b,k'));"""
new = """      if (sb) sb.textContent = (EGG_VIEW === 'q')
        ? '¼ 弧对照 · 锯齿在内 / sin×a 在外'
        : (EGG_VIEW === 'p22'
            ? ((EGG_ELL ? '22_ 外乘(椭圆) · m=n 直锥' : '22_ 外乘 amp') + ' · ' + p22Txt(P22_LO) + 'π → ' + p22Txt(P22_T) + 'π')
            : (EGG_VIEW === 'p27'
                ? ((EGG_ELL ? '27_ 内化(椭圆) · m=n 直锥' : '27_ 内化') + ' · ' + p22Txt(P27_LO) + 'π → ' + p22Txt(P27_T) + 'π')
                : 'x(t),y(t) · 上下盘各一组 b,k'));"""
rep(old, new, 'p188-sub')

# ---- 5) 3D 状态读数随算法走 ----
old = """    st.textContent = '3D＝' + (PROF_SRC === 'p27' ? '27_ 剖面'
                              : (PROF_SRC === 'p22' ? '22_ 剖面' : '¼ 弧剖面'));"""
new = """    st.textContent = '3D＝' + (PROF_SRC === 'p27' ? (EGG_ELL ? '27_椭圆 剖面' : '27_ 剖面')
                              : (PROF_SRC === 'p22' ? (EGG_ELL ? '22_椭圆 剖面' : '22_ 剖面') : '¼ 弧剖面'));"""
rep(old, new, 'p188-stat')

# ---- 6) p22x / p22y：椭圆骨架优先（eqana 是蛋档专用解析式，椭圆档不套用） ----
old = """function p22x(t, b, k, a, tm){
  if (P22_AMP === 'eqana'){ var e=p22xyE(t); return e?e.x:NaN; }  /* ★ 补丁164 */
  return a*(2*Math.sin(t)/(b + Math.sqrt(b*b - 4*k*Math.cos(t))) - tm);
}"""
new = """/* ★ 补丁188：直锥 ρ=Y（m=n）斜切的纵向半幅 H_e。
   由 (b,k) 解析解归一化到蛋档的首尾高度：k→0 时取极限，k 限幅避免除零。 */
function eggEllH(b, k){
  var kk = Math.min(0.98, Math.max(1e-6, k));
  var r1 = Math.sqrt(Math.max(1e-12, b*b - 4*kk)), r2 = Math.sqrt(Math.max(1e-12, b*b + 4*kk));
  return Math.sqrt(1 + kk*kk)*(r2 - r1)/(2*kk);
}
function p22x(t, b, k, a, tm){
  if (EGG_ELL) return a*(Math.sin(t)/b - tm);          /* 椭圆横轴：t=π/2 同为 1/b */
  if (P22_AMP === 'eqana'){ var e=p22xyE(t); return e?e.x:NaN; }  /* ★ 补丁164 */
  return a*(2*Math.sin(t)/(b + Math.sqrt(b*b - 4*k*Math.cos(t))) - tm);
}"""
rep(old, new, 'p188-p22x')

old = """function p22y(t, b, k, a, m, tm){
  if (P22_AMP === 'eqana'){ var e=p22xyE(t); return e?e.y:NaN; }  /* ★ 补丁164 */"""
new = """function p22y(t, b, k, a, m, tm){
  if (EGG_ELL) return a*(eggEllH(b,k)*(0.5 - m - 0.5*Math.cos(t)) + tm);  /* 两极严格对称 */
  if (P22_AMP === 'eqana'){ var e=p22xyE(t); return e?e.y:NaN; }  /* ★ 补丁164 */"""
rep(old, new, 'p188-p22y')

# ---- 7) 2D 画布标题 ----
old = "  g.fillStyle = '#1b2b40'; g.fillText('22_ 原式（祖先）', LX, ly); ly += 20;"
new = "  g.fillStyle = '#1b2b40'; g.fillText(EGG_ELL ? '22_ 外乘(椭圆) · m=n 直锥' : '22_ 原式（祖先）', LX, ly); ly += 20;"
rep(old, new, 'p188-canvas22')

# ---- 8) p27sec：椭圆分支插在原式守卫之后、蛋公式之前（保留 p76 的 m(t)） ----
old = """function p27sec(t, N, m){
  var TA_ = 2*Math.PI;
  if (!(t > 1e-9)) return null;
  var bb = 2*t/(TA_*Math.sqrt(t)), kk = 1/TA_, off = p27off(N);"""
new = """function p27sec(t, N, m){
  var TA_ = 2*Math.PI;
  if (!(t > 1e-9)) return null;
  if (EGG_ELL){
    /* ★ 补丁188：27_ 内化照样让 b(t),k(t) 随 t 长，只是把骨架换成直锥椭圆。
       kk=1/2π<1 恒成立 ⇒ 不再有 t<2π 的实数域缺口。 */
    var bb = 2*t/(TA_*Math.sqrt(t)), kk = 1/TA_, off = p27off(N);
    var mU = m;
    if (P27_MAUTO){ var qm = kbMz(bb, kk); if (qm) mU = qm.m; }
    return { a: TA_*(Math.sin(t)/bb - off),
             b: TA_*(eggEllH(bb, kk)*(0.5 - mU - 0.5*Math.cos(t)) + off) };
  }
  var bb = 2*t/(TA_*Math.sqrt(t)), kk = 1/TA_, off = p27off(N);"""
rep(old, new, 'p188-p27sec')

# ---- 9) 改动清单：版本对齐 + 一条新增（保留 34 条原条目） ----
old = '版本对齐 184（2026-12-12）· 按主题重排，默认参数均经 CDP 实测核对'
new = '版本对齐 188（2026-12-12）· 新增两套椭圆骨架算法（m=n 直锥斜切）'
rep(old, new, 'p188-version')

old = "<i>基线</i><b>本页＝22 号蛋经线 × CGD 相位场；Rhino 同式见 33_双波纹盘_EGD蛋对偶相位场.py</b><br>"
new = old + "\n<i>新增</i><b>补丁188：22_/27_ 各加一套「椭圆」骨架 —— 蛋来自 m=1/n 双曲锥斜切，椭圆来自 m=n 直锥斜切；x=sin t/b、y=Hₑ(1/2−m−cos t/2)，两极严格对称，与蛋档同一 (b,k,m) 可直接对照。按钮 22_ 外乘(椭圆) / 27_ 内化(椭圆)。</b><br>"
rep(old, new, 'p188-kv3')

# ---- 10) 预设区加两条对照按钮（沿用 p186 的 view 路由，新增按钮 data-v 自动被点） ----
a = h.find('var PRESETS = [')
b = h.find('\n];', a)
if a < 0 or b < 0:
    raise SystemExit('[锚点失败] PRESETS 块')
old = h[a:b+3]
new = old[:-3].rstrip() + """
  {t:'对照 · 22_外乘(椭圆)', view:'p22e',
   v:{Dmm:180},
   p22:{N:5,B:5/3,K:2/3,AMP:'off'},
   n:'补丁188：m=n 直锥斜切椭圆骨架，与「★ 七轴最优 · 22_外乘」同一 (B,K,N,amp) 与 D=180，只换底层 x(t),y(t)：两极由尖/钝不对称变为严格对称。'},
  {t:'对照 · 27_内化(椭圆)', view:'p27e',
   v:{Dmm:180},
   p27:{N:7,AMP:'eqana'},
   n:'补丁188：m=n 直锥斜切椭圆骨架，与「★ 七轴最优 · 27_内化」同一 (N,amp) 与 D=180；b(t),k(t) 仍随 t 内化，只是骨架改为椭圆。'},
];"""
rep(old, new, 'p188-presets')

# ---- 把 rep 语句追加到生成器写 OUT 之前 ----
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if g.count(MARK) != 1:
    raise SystemExit('[锚点失败] OUT MARK %d' % g.count(MARK))
lines = ["\n# ===== 补丁188：22_/27_ 两套椭圆骨架算法（m=n 直锥斜切；锚点取产物层） =====\n"]
for old, new, tag in reps:
    lines.append("rep(%r, %r, 'p188-%s')\n" % (old, new, tag.replace('p188-', '')))
lines.append("_P188_MARK = True\nprint('  + 补丁188：新增 22_外乘(椭圆) / 27_内化(椭圆) 两套算法')\n\n")
g = g.replace(MARK, ''.join(lines) + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='\n').write(g)
print('p188 注入完成：%d 条 rep，生成器 %d B' % (len(reps), len(g.encode('utf-8'))))
