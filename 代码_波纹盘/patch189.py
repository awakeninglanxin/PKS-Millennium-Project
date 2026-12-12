# -*- coding: utf-8 -*-
"""补丁189：跨族混配 —— 22_ 外乘曲线 × 27_ 内化曲线组成一对上/下波纹盘。

师示：用 22_ 外乘的绿色曲线 + 27_ 内化的绿色曲线组成一对上/下波纹盘；
用 22_ 外乘的蓝色曲线 + 27_ 内化的蓝色曲线组成一对上/下波纹盘。
再叠蛋形(m=1/n)/椭圆(m=n)两套骨架 ⇒ 共 4 档新方案。

口径（全部取自源码，不另造公式）：
  绿绿 gg：上盘 = 22_ 绿线 y(t)·amp（22_ 的上盘母线）
           下盘 = 27_ 绿线 B(t)（27_ 的上表面）
  蓝蓝 bb：上盘 = 22_ 蓝线 x(t)·amp（22_ 的下盘母线）
           下盘 = 27_ 蓝线 A(t)（27_ 的下表面）
  两族各按自己的 t 行程在同一归一化半径 f∈[0,1] 处取样（与 profBuildP22/P27 同法）。
  比例尺沿用 profBuildP27 的「全程最大缝宽 → H」一把尺，整条 gap 曲线同乘一个 sc，
  故两族波形的相对形状与交叉位置都原样保留（交叉如实报，不遮掩）。

工程：产物层 rep，末尾把同样 rep 追加到生成器 OUT 写出前，保证幂等重生成。
"""
import io

GEN = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
HTML = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/AAA_双波纹盘_EGD蛋对偶相位场_实验台.html'

g = io.open(GEN, encoding='utf-8').read()
h = io.open(HTML, encoding='utf-8').read()

reps = []
def rep(old, new, tag):
    n = h.count(old)
    if n != 1:
        raise SystemExit('[锚点失败] %s 命中 %d 次' % (tag, n))
    reps.append((old, new, tag))

# ---- 1) 全局混配开关 ----
old = "var EGG_ELL = false;"
new = old + """
/* ★ 补丁189：跨族混配 —— '' 原档 | 'gg' 22_绿+27_绿 | 'bb' 22_蓝+27_蓝
   与 EGG_ELL（蛋/椭圆骨架）正交 ⇒ 2×2=4 档新方案。 */
var EGG_MIX = '';"""
rep(old, new, 'flag')

# ---- 2) 按钮：五档 → 九档 ----
old = '<span class="ebseg" id="eggView"><button type="button" data-v="q" class="on">¼弧对照</button><button type="button" data-v="p22">22_ 外乘</button><button type="button" data-v="p22e">22_ 外乘(椭圆)</button><button type="button" data-v="p27">27_ 内化</button><button type="button" data-v="p27e">27_ 内化(椭圆)</button></span>'
new = '<span class="ebseg" id="eggView"><button type="button" data-v="q" class="on">¼弧对照</button><button type="button" data-v="p22">22_ 外乘</button><button type="button" data-v="p22e">22_ 外乘(椭圆)</button><button type="button" data-v="p27">27_ 内化</button><button type="button" data-v="p27e">27_ 内化(椭圆)</button><button type="button" data-v="mxg" title="22_绿线(y·amp)作上盘 + 27_绿线(B)作下盘 · 蛋形">混绿·蛋</button><button type="button" data-v="mxge" title="22_绿线(y·amp)作上盘 + 27_绿线(B)作下盘 · 椭圆">混绿·椭</button><button type="button" data-v="mxb" title="22_蓝线(x·amp)作上盘 + 27_蓝线(A)作下盘 · 蛋形">混蓝·蛋</button><button type="button" data-v="mxbe" title="22_蓝线(x·amp)作上盘 + 27_蓝线(A)作下盘 · 椭圆">混蓝·椭</button></span>'
rep(old, new, 'buttons')

# ---- 3) 点击处理：归一 EGG_VIEW / EGG_ELL / EGG_MIX ----
old = """      var _dv188 = bv.getAttribute('data-v') || 'q';
      /* ★ 补丁188：椭圆档不是第四/第五个视图，而是同一视图的第二套骨架 */
      EGG_ELL = (_dv188 === 'p22e' || _dv188 === 'p27e');
      EGG_VIEW = (_dv188 === 'p22e') ? 'p22' : ((_dv188 === 'p27e') ? 'p27' : _dv188);"""
new = """      var _dv188 = bv.getAttribute('data-v') || 'q';
      /* ★ 补丁188：椭圆档不是第四/第五个视图，而是同一视图的第二套骨架
         ★ 补丁189：混配档是第四种视图 'mix'，EGG_MIX 记绿绿/蓝蓝，EGG_ELL 仍管骨架 */
      var _mx189 = (_dv188.indexOf('mx') === 0);
      EGG_MIX = _mx189 ? ((_dv188 === 'mxg' || _dv188 === 'mxge') ? 'gg' : 'bb') : '';
      EGG_ELL = (_dv188 === 'p22e' || _dv188 === 'p27e' || _dv188 === 'mxge' || _dv188 === 'mxbe');
      EGG_VIEW = (_dv188 === 'p22e') ? 'p22'
               : ((_dv188 === 'p27e') ? 'p27' : (_mx189 ? 'mix' : _dv188));"""
rep(old, new, 'click')

# ---- 4) 控制面板：混配同时吃 22_ 与 27_ 两套参数 ----
old = """      var qc = document.getElementById('eggQCtl');
      if (qc) qc.style.display = (EGG_VIEW === 'q') ? '' : 'none';
      var pc = document.getElementById('eggP22Ctl');
      if (pc) pc.style.display = (EGG_VIEW === 'p22') ? '' : 'none';
      var p7 = document.getElementById('eggP27Ctl');
      if (p7) p7.style.display = (EGG_VIEW === 'p27') ? '' : 'none';"""
new = """      var qc = document.getElementById('eggQCtl');
      if (qc) qc.style.display = (EGG_VIEW === 'q') ? '' : 'none';
      var pc = document.getElementById('eggP22Ctl');
      if (pc) pc.style.display = (EGG_VIEW === 'p22' || EGG_VIEW === 'mix') ? '' : 'none';   /* ★ 189 */
      var p7 = document.getElementById('eggP27Ctl');
      if (p7) p7.style.display = (EGG_VIEW === 'p27' || EGG_VIEW === 'mix') ? '' : 'none';   /* ★ 189 */"""
rep(old, new, 'panels')

old = """        eb.classList.toggle('p22on', EGG_VIEW === 'p22');
        eb.classList.toggle('p27on', EGG_VIEW === 'p27');"""
new = """        eb.classList.toggle('p22on', EGG_VIEW === 'p22' || EGG_VIEW === 'mix');   /* ★ 189：混配不吃 ¼ 弧的 c/锯齿 */
        eb.classList.toggle('p27on', EGG_VIEW === 'p27');"""
rep(old, new, 'ebclass')

# ---- 5) 副标题随档走（A13 连带：所有 if/else 文案都查） ----
old = """      if (sb) sb.textContent = (EGG_VIEW === 'q')
        ? '¼ 弧对照 · 锯齿在内 / sin×a 在外'
        : (EGG_VIEW === 'p22'
            ? ((EGG_ELL ? '22_ 外乘(椭圆) · m=n 直锥' : '22_ 外乘 amp') + ' · ' + p22Txt(P22_LO) + 'π → ' + p22Txt(P22_T) + 'π')
            : (EGG_VIEW === 'p27'
                ? ((EGG_ELL ? '27_ 内化(椭圆) · m=n 直锥' : '27_ 内化') + ' · ' + p22Txt(P27_LO) + 'π → ' + p22Txt(P27_T) + 'π')
                : 'x(t),y(t) · 上下盘各一组 b,k'));"""
new = """      if (sb) sb.textContent = (EGG_VIEW === 'q')
        ? '¼ 弧对照 · 锯齿在内 / sin×a 在外'
        : (EGG_VIEW === 'p22'
            ? ((EGG_ELL ? '22_ 外乘(椭圆) · m=n 直锥' : '22_ 外乘 amp') + ' · ' + p22Txt(P22_LO) + 'π → ' + p22Txt(P22_T) + 'π')
            : (EGG_VIEW === 'p27'
                ? ((EGG_ELL ? '27_ 内化(椭圆) · m=n 直锥' : '27_ 内化') + ' · ' + p22Txt(P27_LO) + 'π → ' + p22Txt(P27_T) + 'π')
                : (EGG_VIEW === 'mix'                                            /* ★ 补丁189 */
                    ? ((EGG_MIX === 'gg' ? '混绿 · 22_y 上 / 27_B 下' : '混蓝 · 22_x 上 / 27_A 下')
                       + ' · ' + (EGG_ELL ? '椭圆 m=n' : '蛋形 m=1/n'))
                    : 'x(t),y(t) · 上下盘各一组 b,k')));"""
rep(old, new, 'subtitle')

# ---- 6) 2D 绘图分派 ----
old = """  if (EGG_VIEW === 'q'){ drawEggQ(); return; }     /* ¼ 弧对照：另走一套画法 */
  if (EGG_VIEW === 'p22'){ drawEggP22(); return; }  /* 22_ 外乘 amp */
  if (EGG_VIEW === 'p27'){ drawEggP27(); return; }  /* 27_ 内化 k(t),b(t) */"""
new = """  if (EGG_VIEW === 'q'){ drawEggQ(); return; }     /* ¼ 弧对照：另走一套画法 */
  if (EGG_VIEW === 'p22'){ drawEggP22(); return; }  /* 22_ 外乘 amp */
  if (EGG_VIEW === 'p27'){ drawEggP27(); return; }  /* 27_ 内化 k(t),b(t) */
  if (EGG_VIEW === 'mix'){ drawEggMix(); return; }  /* ★ 补丁189：跨族混配 */"""
rep(old, new, 'drawdispatch')

# ---- 7) 剖面源 ----
old = "  var src = (EGG_VIEW === 'p27') ? 'p27' : ((EGG_VIEW === 'p22') ? 'p22' : 'q');"
new = "  var src = (EGG_VIEW === 'mix') ? 'mix' : ((EGG_VIEW === 'p27') ? 'p27' : ((EGG_VIEW === 'p22') ? 'p22' : 'q'));   /* ★ 189 */"
rep(old, new, 'profSrc')

# ---- 8) 剖面构建分派 ----
old = """  if (PROF_SRC === 'p22') profBuildP22();
  else if (PROF_SRC === 'p27') profBuildP27();
  else profBuildQ();"""
new = """  if (PROF_SRC === 'p22') profBuildP22();
  else if (PROF_SRC === 'p27') profBuildP27();
  else if (PROF_SRC === 'mix') profBuildMix();   /* ★ 189 */
  else profBuildQ();"""
rep(old, new, 'profBuildDispatch')

# ---- 9) 3D 剖面标签 ----
old = """    st.textContent = '3D＝' + (PROF_SRC === 'p27' ? (EGG_ELL ? '27_椭圆 剖面' : '27_ 剖面')
                              : (PROF_SRC === 'p22' ? (EGG_ELL ? '22_椭圆 剖面' : '22_ 剖面') : '¼ 弧剖面'));"""
new = """    st.textContent = '3D＝' + (PROF_SRC === 'mix'                                                /* ★ 189 */
        ? ('混' + (EGG_MIX === 'gg' ? '绿' : '蓝') + (EGG_ELL ? '·椭' : '·蛋') + ' 剖面')
        : (PROF_SRC === 'p27' ? (EGG_ELL ? '27_椭圆 剖面' : '27_ 剖面')
          : (PROF_SRC === 'p22' ? (EGG_ELL ? '22_椭圆 剖面' : '22_ 剖面') : '¼ 弧剖面')));"""
rep(old, new, 'labs')

# ---- 10) 交叉警示：混配档也说清楚是方案固有性质 ----
old = """  if (mm < 0 && PROF_ON && PROF_SRC === 'p27'){
    el.hidden = false;
    tt.textContent = '⚠ 27 号两表面交叉';
    tx.textContent = num + (P27_AMP === 'off' || P27_AMP === 'eqvol'   /* ★ 补丁153 */
      ? '　原式不外乘 amp ⇒ 缝宽不随半径收窄，两表面必然交叉（不是参数没调好）；拉「间距 SH」或点「⚙ 一键寻优」可全段拉开'
      : '　amp 已在衰减、间距还差一点 ⇒ 继续拉「间距 SH」或再点「⚙ 一键寻优」');"""
new = """  if (mm < 0 && PROF_ON && (PROF_SRC === 'p27' || PROF_SRC === 'mix')){
    el.hidden = false;
    tt.textContent = PROF_SRC === 'mix' ? '⚠ 混配两表面交叉' : '⚠ 27 号两表面交叉';   /* ★ 189 */
    tx.textContent = num + (PROF_SRC === 'mix'
      ? '　跨族混配：22_ 与 27_ 的波形不同步、量程也不同 ⇒ 交叉是这套创意方案的固有性质，不是参数没调好'
      : (P27_AMP === 'off' || P27_AMP === 'eqvol'   /* ★ 补丁153 */
        ? '　原式不外乘 amp ⇒ 缝宽不随半径收窄，两表面必然交叉（不是参数没调好）；拉「间距 SH」或点「⚙ 一键寻优」可全段拉开'
        : '　amp 已在衰减、间距还差一点 ⇒ 继续拉「间距 SH」或再点「⚙ 一键寻优」'));"""
rep(old, new, 'crossNote')

# ---- 11) 混配核心函数：插在 profBuildP22 之前 ----
old = "function profBuildP22(){"
new = r"""/* ===== ★ 补丁189：跨族混配（22_ 曲线 × 27_ 曲线 → 一对上/下波纹盘） =====
   取 22_ 外乘与 27_ 内化在同一归一化半径 f∈[0,1] 处的读数：
     绿绿 gg：上=22_绿 y(t)·amp、下=27_绿 B(t)
     蓝蓝 bb：上=22_蓝 x(t)·amp、下=27_蓝 A(t)
   两族各自的 t 行程与 profBuildP22 / profBuildP27 逐字一致，不新造量程。
   比例尺沿用 p27：全程最大缝宽 → H；同一 sc 乘两条曲线 ⇒ 波形与交叉位置原样保留。 */
function mixPairAt(f){
  var tlo2 = P22_LO*Math.PI, thi2 = P22_T*Math.PI;
  if (!(thi2 > tlo2 + 1e-6)) thi2 = tlo2 + Math.PI/2;
  var b = P22_B, k = p22Keff(), a = 2*Math.PI, m = P22_M, N = P22_N;
  var tm = 2*Math.PI/(N + 1);
  var t2 = tlo2 + (thi2 - tlo2)*f, A2 = p22amp(t2, N);
  var x2 = p22x(t2, b, k, a, tm)*A2, y2 = p22y(t2, b, k, a, m, tm)*A2;
  var tlo7 = P27_LO*Math.PI, thi7 = P27_T*Math.PI;
  if (P27_AMP !== 'eqana' && tlo7 < 2*Math.PI*(1 + 1e-6)) tlo7 = 2*Math.PI*(1 + 1e-6);
  if (P27_AMP === 'eqana' && tlo7 < 0) tlo7 = 0;
  if (!(thi7 > tlo7 + 0.2)) thi7 = tlo7 + 0.2;
  var t7 = tlo7 + (thi7 - tlo7)*f, q7 = p27secT(t7);
  return {t2:t2, t7:t7, x2:x2, y2:y2, a7:q7?q7.a:NaN, b7:q7?q7.b:NaN};
}
function mixRaw(f){
  var q = mixPairAt(f), up, dn;
  if (EGG_MIX === 'bb'){ up = q.x2; dn = q.a7; }   /* 蓝 + 蓝 */
  else                { up = q.y2; dn = q.b7; }   /* 绿 + 绿 */
  return {up:up, dn:dn, t2:q.t2, t7:q.t7};
}
function mixScale(){
  var Huse = (P.H > 1e-4) ? P.H : 0.12, mx = 0, q, gf, i, M = 385;
  for (i = 0; i < M; i++){
    q = mixRaw(i/(M - 1));
    if (!isFinite(q.up) || !isFinite(q.dn)) continue;
    gf = q.up - q.dn; if (gf > mx) mx = gf;
  }
  return Huse/Math.max(1e-9, mx);
}
function mixArrays(n){
  var U = new Float64Array(n), D = new Float64Array(n), sc = mixScale(), i, q;
  for (i = 0; i < n; i++){
    q = mixRaw(i/(n - 1));
    U[i] = sc*(isFinite(q.up) ? q.up : 0);
    D[i] = sc*(isFinite(q.dn) ? q.dn : 0);
  }
  return {u:U, d:D, sc:sc};
}
function profBuildMix(){
  var n = PROF_N, A = mixArrays(n), i;
  for (i = 0; i < n; i++){
    PROF_UP[i] = A.u[i]; PROF_DN[i] = A.d[i];
    PROF_RU[i] = PROF_RD[i] = i/(n - 1);
  }
}
function drawEggMix(){
  var cv = document.getElementById('cvEgg');
  if (!cv || !cv.getContext) return;
  var W = cv.width, H = cv.height, g = cv.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H);
  var NS = 900, i, q, U = [], D = [], M = [], mn = 1e9, mx = -1e9, sc = mixScale();
  for (i = 0; i <= NS; i++){
    q = mixRaw(i/NS);
    U.push(sc*(isFinite(q.up) ? q.up : 0));
    D.push(sc*(isFinite(q.dn) ? q.dn : 0));
    M.push((U[i] + D[i])/2);
    if (U[i] < mn) mn = U[i]; if (D[i] < mn) mn = D[i];
    if (U[i] > mx) mx = U[i]; if (D[i] > mx) mx = D[i];
  }
  if (!(mx > mn)) return;
  var pd = 0.10*(mx - mn); mn -= pd; mx += pd;
  var PADL = 50, PADT = 34, PADR = 196, PADB = 42;
  var IW = W - PADL - PADR, IH = H - PADT - PADB;
  var PX = function(f){ return PADL + f*IW; };
  var PY = function(v){ return PADT + (mx - v)/(mx - mn)*IH; };
  g.strokeStyle = '#f0f4f9'; g.lineWidth = 1;
  for (i = 0; i <= 4; i++){
    var yy = PADT + IH*i/4;
    g.beginPath(); g.moveTo(PADL, yy); g.lineTo(PADL + IW, yy); g.stroke();
  }
  g.strokeStyle = '#dde5ef'; g.beginPath();
  g.moveTo(PADL, PY(0)); g.lineTo(PADL + IW, PY(0)); g.stroke();
  g.fillStyle = '#9aa7b6'; g.font = '12px ui-monospace, Menlo, Consolas, monospace';
  g.textAlign = 'center';
  for (i = 0; i <= 8; i += 2){
    var tv = i/8;
    g.beginPath(); g.moveTo(PX(tv), PADT + IH); g.lineTo(PX(tv), PADT + IH + 4);
    g.strokeStyle = '#cbd5e2'; g.stroke();
    g.fillText(tv.toFixed(2), PX(tv), PADT + IH + 18);
  }
  g.fillStyle = '#8794a4'; g.font = '12px ui-sans-serif, system-ui';
  g.fillText('ρ（归一化半径 · 两族各按自己的 t 行程取样）', PADL + IW/2, H - 6);
  function poly(V, col, w2, dash){
    g.beginPath();
    for (var j = 0; j < V.length; j++){
      var xx = PX(j/NS), yy2 = PY(V[j]);
      if (j) g.lineTo(xx, yy2); else g.moveTo(xx, yy2);
    }
    g.strokeStyle = col; g.lineWidth = w2; g.setLineDash(dash || []);
    g.stroke(); g.setLineDash([]);
  }
  var colUp = (EGG_MIX === 'bb') ? '#2f6fb5' : '#2e8b57';
  var colDn = (EGG_MIX === 'bb') ? '#6b9bc9' : '#63a980';
  poly(D, colDn, 1.6, [6, 4]);   /* 下盘：虚线 */
  poly(U, colUp, 2.0, []);       /* 上盘：实线 */
  poly(M, '#c2700a', 1.4, [3, 3]);
  var LX = W - PADR + 6, ly = 40, gMin = 1e9, cross = 0;
  for (i = 0; i <= NS; i++){
    var gg = U[i] - D[i];
    if (gg < gMin) gMin = gg;
    if (i && (U[i]-D[i])*(U[i-1]-D[i-1]) < 0) cross++;
  }
  g.textAlign = 'left';
  g.font = '600 13px ui-sans-serif, system-ui'; g.fillStyle = '#1b2b40';
  g.fillText(EGG_MIX === 'bb' ? '跨族混配 · 蓝 + 蓝' : '跨族混配 · 绿 + 绿', LX, ly); ly += 20;
  g.font = '12px ui-monospace, Menlo, Consolas, monospace'; g.fillStyle = '#8794a4';
  g.fillText(EGG_ELL ? '椭圆骨架 m=n 直锥' : '蛋形骨架 m=1/n 双曲锥', LX, ly); ly += 17;
  g.fillStyle = colUp; g.fillText(EGG_MIX === 'bb' ? '实线 上 = 22_x·amp' : '实线 上 = 22_y·amp', LX, ly); ly += 16;
  g.fillStyle = colDn; g.fillText(EGG_MIX === 'bb' ? '虚线 下 = 27_A(t)' : '虚线 下 = 27_B(t)', LX, ly); ly += 16;
  g.fillStyle = '#c2700a'; g.fillText('橙虚 = 中线 (上+下)/2', LX, ly); ly += 22;
  g.fillStyle = '#5a6b7f'; g.font = '600 12px ui-sans-serif, system-ui';
  g.fillText('缝宽（同一把尺）', LX, ly); ly += 18;
  g.font = '12px ui-monospace, Menlo, Consolas, monospace'; g.fillStyle = '#3d5a80';
  g.fillText('ρ=0   ' + (U[0]-D[0]).toFixed(3), LX, ly); ly += 16;
  g.fillText('ρ=1   ' + (U[NS]-D[NS]).toFixed(3), LX, ly); ly += 16;
  g.fillStyle = (gMin < 0) ? '#c0392b' : '#1c7a3e';
  g.fillText('全程最小 ' + gMin.toFixed(3), LX, ly); ly += 16;
  g.fillStyle = '#a3aebc'; g.font = '11px ui-sans-serif, system-ui';
  g.fillText('交叉 ' + cross + ' 次 · sc=' + sc.toFixed(4), LX, ly); ly += 16;
  g.fillText(gMin < 0 ? '交叉是跨族固有性质' : '全段不相交', LX, ly);
}
function profBuildP22(){"""
rep(old, new, 'mixCore')

# ---- 12) 改动清单 + 版本号 ----
old = '按钮 22_ 外乘(椭圆) / 27_ 内化(椭圆)。</b><br>'
new = old + """
<li><b>补丁189 · 跨族混配（新增 4 档）</b>：混绿(蛋/椭)＝上盘 22_绿线 y(t)·amp ＋ 下盘 27_绿线 B(t)；混蓝(蛋/椭)＝上盘 22_蓝线 x(t)·amp ＋ 下盘 27_蓝线 A(t)。两族各按自己的 t 行程在同一 ρ 取样，比例尺沿用 p27「全程最大缝宽→H」，波形与交叉位置原样保留；2D 实线=上盘、虚线=下盘，交叉如实标注为方案固有性质。</li>"""
rep(old, new, 'changelog')

old = '版本对齐 188'
new = '版本对齐 189'
rep(old, new, 'version')

# ---- 落地：先改产物 ----
for old, new, tag in reps:
    h = h.replace(old, new, 1)
io.open(HTML, 'w', encoding='utf-8', newline='\n').write(h)

# ---- 再把同样的 rep 追加到生成器（幂等重生成） ----
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if MARK not in g:
    raise SystemExit('[锚点失败] 生成器 OUT 写出锚点未找到')
lines = []
for old, new, tag in reps:
    lines.append("rep(%r, %r, 'p189-%s')\n" % (old, new, tag))
lines.append("_P189_MARK = True\nprint('  + 补丁189：跨族混配 4 档（混绿/混蓝 × 蛋/椭圆）')\n\n")
g = g.replace(MARK, ''.join(lines) + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='\n').write(g)
print('p189 注入完成：%d 条 rep，产物 %d B，生成器 %d B' %
      (len(reps), len(h.encode('utf-8')), len(g.encode('utf-8'))))
