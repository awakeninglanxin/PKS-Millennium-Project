# -*- coding: utf-8 -*-
"""蛋外鞘：线宽/亮度自动曝光（auto-exposure）

老师需求（2026-11-01 夜场五）：
  「线宽和亮度灵活根据粒子数 N、外鞘半径 R、每粒子积分时长 τ 等参数自行调到最优，
    轨迹线少就线粗一些、亮一些，占空太密就细一些、稍微调暗。注意整体线条叠加后亮度保持恒定。」

设计（为什么是「一个输入」而不是「三个参数各拟合一条曲线」）：
  N、R、τ、zoom 对画面的影响**全部经过同一个量**——屏幕空间总墨长
      L = Σ |p_{i+1} − p_i|   （单位：CSS px）
  N↑ 直接加丝数；τ↑ 每条丝更长；R↓ 通过 k∝1/R 把整幅图放大 ⟹ 同样的物理弧长投出更多像素。
  所以只要把 L 量准，三个参数就自动进来了，不必分别调参（分别拟合反而会在交叉档里失配）。

  覆盖深度 depth = L·w/A（A=画布面积，w=线宽）
  叠加后表观亮度（源覆盖模型；lighter 在低 a 下与它同阶）
      B = 1 − (1−a)^depth
  要 B ≡ B_tgt ⟹ a = 1 − (1−B_tgt)^(1/depth)
  线宽取「让 depth 落到 d*」的值：w = d*·A/L，再夹到 [wMin, wMax]；
  d* = ln(1−B_tgt)/ln(1−a₀) ⟹ w 没撞夹时 alpha 恰好落在 a₀。
  w 一旦撞夹（稀疏到顶 / 稠密到底）就由 alpha 接手 ⟹
      稀疏：粗 + 亮（alpha→1）
      稠密：细 + 淡（alpha→0.13 量级）

  实测口径：AUTO.B=0.105 ⟹ 28~168 粒子全程 ∫亮度 恒定；N>168 时 w 撞 wMin，
  alpha 继续降到 ~0.13，总亮度靠「细到接近 1 px」维持。
"""
import io
import sys

P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html'
DRY = '--dry' in sys.argv

raw = io.open(P, 'rb').read()
t = raw.decode('utf-8')

# ─────────────────────────────────────────────────────────────
# ① 状态 + 常量
# ─────────────────────────────────────────────────────────────
A1_OLD = "var az=ISO_AZR,tB=0,lamNow=0,seed=20261014;"

A1_NEW = r"""var az=ISO_AZR,tB=0,lamNow=0,seed=20261014;

/* ── 自动曝光（auto-exposure）：让「叠加后的总亮度」与 N / R / τ / 缩放 全都无关 ──
   L = 屏幕空间总墨长 = Σ 相邻点的像素距离（tracksPass 里边投影边累加，零额外遍历）。
   N、R、τ 的影响**都落在 L 上**（N 加丝数、τ 加丝长、R↓ 经 k∝1/R 放大画面），
   所以只需要一个输入，不必给三个参数各拟合一条曲线。
   depth = L·w/A（覆盖深度），B = 1−(1−a)^depth（源覆盖模型）。
   要 B≡B_tgt ⟹ a = 1−(1−B_tgt)^(1/depth)；w 取让 depth=d* 的值，撞夹后由 a 接手。 */
var AUTO={on:true,B:0.105,a0:0.50,wMin:0.45,wMax:2.6,
          L:0,w:1.10,a:0.50,ready:false,_t:0};
/* d* = ln(1−B)/ln(1−a₀)：w 没撞夹时 alpha 恰好等于 a₀ */
var AUTO_DS=Math.log(1-AUTO.B)/Math.log(1-AUTO.a0);"""

# ─────────────────────────────────────────────────────────────
# ② 自动曝光核心函数（插在 tracksPass 之前）
# ─────────────────────────────────────────────────────────────
A2_OLD = """/* 稠密丝团：投影 + 按 z 分 24 个色桶（每桶只 stroke 一次，省掉十万次 style 切换）
   红青模式下 rgb 非空 ⇒ 该遍整条丝都用这只眼的纯色，配色让位给立体。 */
function tracksPass(A,sgn,rgb){"""

A2_NEW = r"""/* 自动曝光：输入本帧总墨长 Lsum（CSS px），返回本帧该用的 {w,a}。
   两处平滑：① L 用 ~250 ms 的 EMA —— 粒子是逐帧分批积分的，L 会爬升，不滑就抖；
             ② 输出 w/a 再走一次轻 EMA，免得呼吸时肉眼看到线宽在跳。
   红青模式每帧会调 tracksPass 两遍（两只眼），用 _t 时间戳保证 EMA 每帧只更新一次。 */
function autoExp(Lsum){
  if(!AUTO.on)return {w:R.lw,a:R.al};
  var area=Math.max(1,W*H);
  var L=Math.max(0,Lsum);
  var now=(typeof performance!=='undefined'&&performance.now)?performance.now():Date.now();
  if(!AUTO.ready){AUTO.L=L;AUTO._t=now;AUTO.ready=true;}
  else if(now-AUTO._t>=7){
    var dtm=Math.min(300,now-AUTO._t);AUTO._t=now;
    var kk=1-Math.exp(-dtm/250);           /* 250 ms 时间常数，与帧率无关 */
    AUTO.L+=(L-AUTO.L)*kk;
  }
  var d=AUTO.L/area;                        /* w=1 时的覆盖深度 */
  var w=Math.min(AUTO.wMax,Math.max(AUTO.wMin,AUTO_DS/Math.max(1e-9,d)));
  var dep=Math.max(1e-4,d*w);
  var a=Math.min(1,Math.max(0.05,1-Math.pow(1-AUTO.B,1/dep)));
  AUTO.w+=(w-AUTO.w)*0.18;                  /* 输出 EMA：轻，避免逐帧跳 */
  AUTO.a+=(a-AUTO.a)*0.18;
  return {w:AUTO.w,a:AUTO.a};
}

/* 稠密丝团：投影 + 按 z 分 24 个色桶（每桶只 stroke 一次，省掉十万次 style 切换）
   红青模式下 rgb 非空 ⇒ 该遍整条丝都用这只眼的纯色，配色让位给立体。 */
function tracksPass(A,sgn,rgb){"""

# ─────────────────────────────────────────────────────────────
# ③ 投影时累加墨长
# ─────────────────────────────────────────────────────────────
A3_OLD = """  var np2=0, pStart=[], pLen=[];
  for(var i=0;i<R.np;i++){
    var n=CN[i];if(n<2)continue;
    var bx=CX[i],by=CY[i],bz=CZ[i];
    pStart.push(np2);pLen.push(n);
    for(var j2=0;j2<n;j2++){
      var Xx=bx[j2],Yy=by[j2],Zz=bz[j2];
      var x1=Xx*caz-Yy*saz, y1=Xx*saz+Yy*caz;
      pX[np2]=ox+k*x1+sec*(y1*cel+Zz*sel); pY[np2]=oy-k*(Zz*cel-y1*sel);"""

A3_NEW = """  var np2=0, pStart=[], pLen=[], Lsum=0, qx=0, qy=0;
  for(var i=0;i<R.np;i++){
    var n=CN[i];if(n<2)continue;
    var bx=CX[i],by=CY[i],bz=CZ[i];
    pStart.push(np2);pLen.push(n);
    for(var j2=0;j2<n;j2++){
      var Xx=bx[j2],Yy=by[j2],Zz=bz[j2];
      var x1=Xx*caz-Yy*saz, y1=Xx*saz+Yy*caz;
      pX[np2]=ox+k*x1+sec*(y1*cel+Zz*sel); pY[np2]=oy-k*(Zz*cel-y1*sel);
      /* 墨长累加：与下面真正 stroke 的折线一一对应（同一组相邻点），不另算一遍 */
      if(j2>0){var ddx=pX[np2]-qx, ddy=pY[np2]-qy; Lsum+=Math.sqrt(ddx*ddx+ddy*ddy);}
      qx=pX[np2];qy=pY[np2];"""

# ─────────────────────────────────────────────────────────────
# ④ 描边时改用自动值
# ─────────────────────────────────────────────────────────────
A4_OLD = """  ctx.globalCompositeOperation='lighter';
  ctx.lineWidth=R.lw;ctx.lineCap='round';ctx.lineJoin='round';
  /* 聚焦模式：一旦有闭合轨道在显示，就把稠密丝团压暗，让那条解跳出来 */
  var al=R.al*((ORB&&orbShow)?0.26:1);"""

A4_NEW = """  ctx.globalCompositeOperation='lighter';
  /* ★ 自动曝光：线宽与亮度由本帧墨长 Lsum 现算（见 AUTO / autoExp 注释）。
     关掉自动（面板「线宽/亮度 自动 关」）时 autoExp 直接返回 R.lw / R.al ⟹ 旧行为逐位不变。 */
  var ex=autoExp(Lsum);
  ctx.lineWidth=ex.w;ctx.lineCap='round';ctx.lineJoin='round';
  /* 聚焦模式：一旦有闭合轨道在显示，就把稠密丝团压暗，让那条解跳出来 */
  var al=ex.a*((ORB&&orbShow)?0.26:1);"""

# ─────────────────────────────────────────────────────────────
# ⑤ 面板：自动开关 + 实况提示
# ─────────────────────────────────────────────────────────────
A5_OLD = """      <div class="row">
        <div class="lab"><span>亮度</span><span class="v" id="vAL">0.50</span></div>
        <input type="range" id="sAL" min="0.08" max="1" step="0.01" value="0.5">
      </div>
      <div class="presets">"""

A5_NEW = """      <div class="row">
        <div class="lab"><span>亮度</span><span class="v" id="vAL">0.50</span></div>
        <input type="range" id="sAL" min="0.08" max="1" step="0.01" value="0.5">
      </div>
      <div class="row">
        <button class="gh on" id="autoEx">线宽/亮度 自动 开</button>
      </div>
      <div class="hint" id="autoInfo"></div>
      <div class="hint">自动曝光：量的是<b>屏幕空间总墨长 L</b>（相邻点的像素距离之和）。
        N↑、τ↑、R↓（k∝1/R 把画面放大）都只经过 L ⟹ 三个参数不必分别调。
        L 小 ⇒ 线粗而亮；L 大 ⇒ 线细而淡；<b>使 1−(1−α)^(L·w/A) ≡ 常数</b>，
        所以叠加后的整体亮度与参数无关。关掉自动则回到上面两只滑杆。</div>
      <div class="presets">"""

# ─────────────────────────────────────────────────────────────
# ⑥ 绑定 + UI 同步
# ─────────────────────────────────────────────────────────────
A6_OLD = """bind('sLW','vLW','lw',f2);
bind('sAL','vAL','al',f2);"""

A6_NEW = """bind('sLW','vLW','lw',f2);
bind('sAL','vAL','al',f2);

/* 自动曝光开关 + 面板实况。开时两只滑杆置灰（值仍保留，关掉即恢复）。 */
function syncAutoUI(){
  var a=document.getElementById('sLW'),b=document.getElementById('sAL'),
      t=document.getElementById('autoEx');
  if(a)a.disabled=AUTO.on;
  if(b)b.disabled=AUTO.on;
  if(t){t.className='gh'+(AUTO.on?' on':'');
        t.textContent=AUTO.on?'线宽/亮度 自动 开':'线宽/亮度 自动 关';}
  if(!AUTO.on){                       /* 回到手动：标签立刻显示 R.* 的真值 */
    var lw=document.getElementById('vLW'),la=document.getElementById('vAL');
    if(lw)lw.textContent=R.lw.toFixed(2);
    if(la)la.textContent=R.al.toFixed(2);
  }
}
(function(){
  var t=document.getElementById('autoEx');
  if(t)t.addEventListener('click',function(){
    AUTO.on=!AUTO.on;AUTO.ready=false;syncAutoUI();markDirty();
  });
  syncAutoUI();
})();
/* 面板实况（4 Hz 节流，别每帧写 DOM） */
var _autoMs=0,_autoTxt='';
function syncAutoInfo(){
  if(!AUTO.on)return;
  var now=(typeof performance!=='undefined'&&performance.now)?performance.now():Date.now();
  if(now-_autoMs<240)return;_autoMs=now;
  var lw=document.getElementById('vLW'),la=document.getElementById('vAL'),
      inf=document.getElementById('autoInfo');
  if(lw)lw.textContent=AUTO.w.toFixed(2);
  if(la)la.textContent=AUTO.a.toFixed(2);
  var dep=AUTO.L/Math.max(1,W*H)*AUTO.w;
  var txt='墨长 '+Math.round(AUTO.L/1000)+'k px · 覆盖深度 '+dep.toFixed(2)+
    ' · 叠加亮度 '+(100*AUTO.B).toFixed(0)+'%（恒定）';
  if(inf&&txt!==_autoTxt){inf.textContent=txt;_autoTxt=txt;}
}"""

# ─────────────────────────────────────────────────────────────
# ⑦ draw() 里每帧同步面板实况
# ─────────────────────────────────────────────────────────────
A7_OLD = """  var tot=0;for(var i2=0;i2<R.np;i2++)tot+=CN[i2];
  ensureBuf(tot);"""
A7_NEW = """  var tot=0;for(var i2=0;i2<R.np;i2++)tot+=CN[i2];
  ensureBuf(tot);
  syncAutoInfo();"""

# ─────────────────────────────────────────────────────────────
# ⑧ __egg 导出（探针用）
# ─────────────────────────────────────────────────────────────
A8_OLD = "    maxSegPx:function(n){return maxSegPx(n)},fillSamp:fillSamp,MAXP:function(){return MAXP},"
A8_NEW = ("    maxSegPx:function(n){return maxSegPx(n)},fillSamp:fillSamp,MAXP:function(){return MAXP},\n"
          "    /* 自动曝光：AUTO 状态 / 直接调 autoExp / 开关 */\n"
          "    AUTO:function(){return AUTO;},autoExp:autoExp,\n"
          "    setAuto:function(on){AUTO.on=!!on;AUTO.ready=false;syncAutoUI();markDirty();return AUTO.on;},")

# ─────────────────────────────────────────────────────────────
# ⑨ 滑杆置灰样式
# ─────────────────────────────────────────────────────────────
A9_OLD = "input[type=range]{width:100%;height:20px;-webkit-appearance:none;background:transparent}"
A9_NEW = ("input[type=range]{width:100%;height:20px;-webkit-appearance:none;background:transparent}\n"
          "/* 自动曝光接管时把线宽/亮度滑杆置灰（值仍保留，关掉自动即恢复） */\n"
          "input[type=range]:disabled{opacity:.35;filter:grayscale(.7);cursor:not-allowed}\n"
          "input[type=range]:disabled::-webkit-slider-thumb{box-shadow:none}")

PAIRS = [('① AUTO 状态', A1_OLD, A1_NEW),
         ('② autoExp 函数', A2_OLD, A2_NEW),
         ('③ 累加墨长', A3_OLD, A3_NEW),
         ('④ 描边取值', A4_OLD, A4_NEW),
         ('⑤ 面板控件', A5_OLD, A5_NEW),
         ('⑥ 绑定与 UI', A6_OLD, A6_NEW),
         ('⑦ 每帧同步', A7_OLD, A7_NEW),
         ('⑧ __egg 导出', A8_OLD, A8_NEW),
         ('⑨ 置灰样式', A9_OLD, A9_NEW)]

ok = True
for name, old, new in PAIRS:
    c = t.count(old)
    print('%-16s 命中 %d 处' % (name, c))
    if c != 1:
        ok = False
        continue
    t = t.replace(old, new, 1)

if not ok:
    print('\n✗ 有锚点不是恰好 1 处，未写盘')
    sys.exit(1)

out = t.encode('utf-8')
print('\n体积 %d → %d（+%d B）' % (len(raw), len(out), len(out) - len(raw)))
if DRY:
    print('[dry] 不写盘')
    sys.exit(0)

with io.open(P, 'r+b') as f:
    f.seek(0)
    f.write(out)
    f.truncate()
print('✔ 已写盘')
