# -*- coding: utf-8 -*-
"""补丁190：九算法横向对比 —— 七把尺子 + 算法形态四轴（双雷达）。
   改的是评估源 _egd_eval.js / _egd_eval.html，生成器只在末尾做版本与清单 rep。
   幂等：每个 rep 要求 old 命中恰好 1 次。"""
import io, os

BASE = os.path.dirname(os.path.abspath(__file__))

def rep(path, old, new, tag):
    s = io.open(path, encoding='utf-8').read()
    c = s.count(old)
    if c == 1:
        s = s.replace(old, new)
        io.open(path, 'w', encoding='utf-8', newline='\n').write(s)
        print('  [rep] %s OK' % tag)
        return True
    if c == 0 and new in s:
        print('  [rep] %s SKIP (already applied)' % tag)
        return False
    raise SystemExit('[锚点失败] %s 命中 %d 次' % (tag, c))

# ---------------------------------------------------------------- HTML
H = os.path.join(BASE, '_egd_eval.html')
HTML_OLD = '正说明这张表没有在讨好「最安全的那个」—— 安全是一票否决项，不是加分项。</p>'
# 修正锚点：原文用的是中文右引号 + 破折号，下面用更稳妥的尾部片段
HTML_OLD = '正说明这张表没有在讨好「最安全的那个」—— 安全是一票否决项，不是加分项。</p>'
HTML_NEW = HTML_OLD + r'''

<h2>四·B · 九算法横向对比：七把尺子 × 算法形态</h2>
<div class="okbox"><b>9 种曲线算法放在同一工况下横比</b>：
¼弧 / 22_外乘 / 22_外乘(椭) / 27_内化 / 27_内化(椭) / 混绿·蛋 / 混绿·椭 / 混蓝·蛋 / 混蓝·椭。<br>
<b>左图＝四·组合评估的七把尺子</b>（通量 / 径向速度 / 出口速度 / 电荷 / 界面更新 / 通道安全 / 泵效；
min-max → 20~100，几何平均，短板拉低）。<b>必须说清</b>：①③④⑤⑦ 五根由 <i>eggUV</i>
（全局 P.b0/k0 相位场）驱动，<b>不吃剖面表</b>，所以同工况下九条线在这五轴上逐位重合；
真正区分算法的是 <b>④电荷功率</b>（板面积来自剖面表 profZ）与 <b>⑥通道安全</b>（clearanceAt 吃剖面表）。
这是模型的物理结构，不是绘图 bug。<br>
<b>右图＝算法形态四轴</b>：两极对称（1−镜像残差，椭＝m=n 直锥更高）/ 收敛率 en÷ex /
出口缝 ex（mm，越大越通畅；＜0.8 有堵塞风险）/ 无交叉度（交叉越少越高）。
四轴都取自剖面表 PROF_UP−PROF_DN，等权 min-max 后几何平均。<br>
<span style="color:#7d8a98">工况锁定：D=180&nbsp;mm（控制变量）、r₀=0.18、arm=4、N<sub>R</sub>=5、H=0.10、
µ<sub>B</sub>=µ<sub>A</sub>=0.6、1200&nbsp;rpm、开算子 C。跑完自动恢复你原来的视图与参数；
绝对值只作模型内排序，不是实验结果。</span></div>
<div class="radar2">
  <div class="card"><h5>七尺 · 九算法同工况<span>5 轴重合如实画 · 2 轴区分</span></h5>
    <canvas id="cvRadarAlgo7" width="600" height="440"></canvas>
    <div class="rlg" id="lgAlgo7"></div></div>
  <div class="card"><h5>算法形态 · 四轴<span>对称 / 收敛 / 出口缝 / 无交叉</span></h5>
    <canvas id="cvRadarAlgo4" width="600" height="440"></canvas>
    <div class="rlg" id="lgAlgo4"></div></div>
</div>
<div class="btnrow">
  <button id="btnAlgRadar" type="button">▶ 重跑九算法对比</button>
  <span id="algRadarNote">首屏自动跑一次；固定工况，跑完恢复原视图与参数。</span>
</div>
<div class="card"><h5>九算法分数明细<span>按七尺综合降序 · 缝 ≤ 0 红底（互穿否决）· 形态四轴等权</span></h5>
  <div id="tblAlgo9"></div></div>
<p class="note">读法：<b>七尺榜</b>看的是「哪一种甩水/发电链条最完整」，但同工况下 5 根轴重合，
冠军其实由电荷与缝宽决定；<b>形态榜</b>才把 9 种曲线骨架本身的差别摊开——
椭圆档对称度最高、混配档收敛率最高但交叉最多、22_ 两档无交叉且出口缝达标。
两榜名次不一致是正常的：一个量「泵得多好」，一个量「曲线长什么样」，不是同一件事。</p>'''
rep(H, HTML_OLD, HTML_NEW, 'p190-html')

# ---------------------------------------------------------------- JS
J = os.path.join(BASE, '_egd_eval.js')
JS_OLD = """if (document.getElementById('btnEval')){
  document.getElementById('btnEval').onclick = evaGo;
  /* 首屏延后一拍：三维 / 剖面先把首帧画完，别跟 WebGL 抢主线程 */
  setTimeout(function(){ try { evaGo(); } catch (e) {} }, 1200);
}"""
JS_NEW = JS_OLD + r'''

/* ===== 补丁190：九算法横向对比（七尺 + 形态四轴） ===== */
var ALGO9 = [
  {k:'q',    n:'¼弧对照'},
  {k:'p22',  n:'22_外乘'},
  {k:'p22e', n:'22_外乘(椭)'},
  {k:'p27',  n:'27_内化'},
  {k:'p27e', n:'27_内化(椭)'},
  {k:'mxg',  n:'混绿·蛋'},
  {k:'mxge', n:'混绿·椭'},
  {k:'mxb',  n:'混蓝·蛋'},
  {k:'mxbe', n:'混蓝·椭'}
];
var ALGO9_COL = ['#123a6b','#b03021','#1c7a3e','#b8860b','#6a3d9a','#0e8a8a','#c2185b','#2f6fb5','#7d3c98'];
/* 控制变量：D=180 锁定，非退化工况让七把尺子都有信号 */
var ALGO9_BASE = {opC:1, mid:0, r0:0.18, arm:4, NR:5, H:0.10,
                  muB:0.6, muA:0.6, taper:0.18, Dmm:180, rpm:1200};
var ALGO9_AX4 = [
  {k:'sym',   t:'两极对称', u:'1−镜像残差'},
  {k:'convS', t:'收敛率',   u:'入口缝÷出口缝'},
  {k:'exmm',  t:'出口缝',   u:'mm · 0.8 红线'},
  {k:'clean', t:'无交叉',   u:'交叉越少越高'}
];

/* 保存/恢复全部会被横比改动的状态 —— 绝不污染老师当前面板 */
function algo9Grab(){
  var ks=['EGG_VIEW','EGG_ELL','EGG_MIX','EQQ_BT','EQQ_KT','EQQ_BS','EQQ_KS','EQQ_A','EQQ_D','EQQ_SHIFT',
          'P22_N','P22_LO','P22_T','P22_B','P22_K','P22_M','P22_AMP','P22_P','P22_EQ0','P22_EK','P22_ENVS','P22_MAUTO',
          'P27_N','P27_LO','P27_T','P27_M','P27_AMP','P27_P','P27_SH','P27_EK','P27_EQ0','P27_ENVS','P27_MAUTO','P27_Z'];
  var o={},i,k;
  for(i=0;i<ks.length;i++){ k=ks[i]; o[k]=(typeof window[k]!=='undefined')?window[k]:undefined; }
  o._P={}; for(k in P) o._P[k]=P[k];
  var bb=document.querySelector('#eggView button.on'); o._v=bb?bb.getAttribute('data-v'):'q';
  return o;
}
function algo9Put(o){
  var k;
  for(k in o._P) P[k]=o._P[k];
  ['EGG_VIEW','EGG_ELL','EGG_MIX','EQQ_BT','EQQ_KT','EQQ_BS','EQQ_KS','EQQ_A','EQQ_D','EQQ_SHIFT',
   'P22_N','P22_LO','P22_T','P22_B','P22_K','P22_M','P22_AMP','P22_P','P22_EQ0','P22_EK','P22_ENVS','P22_MAUTO',
   'P27_N','P27_LO','P27_T','P27_M','P27_AMP','P27_P','P27_SH','P27_EK','P27_EQ0','P27_ENVS','P27_MAUTO','P27_Z'].forEach(function(k){
    if(typeof o[k]!=='undefined'){ try{ window[k]=o[k]; }catch(e){} }
  });
  try{
    var b=document.querySelector('#eggView button[data-v="'+o._v+'"]');
    if(b) b.click(); else profSync();
  }catch(e){}
}

function algo9Measure(){
  var sv=algo9Grab(), rows=[], i, a, k;
  try{
    for(i=0;i<ALGO9.length;i++){
      a=ALGO9[i];
      try{ document.querySelector('#eggView button[data-v="'+a.k+'"]').click(); }catch(e){}
      for(k in ALGO9_BASE) P[k]=ALGO9_BASE[k];
      try{ profSync(); }catch(e){}
      var c=null,m=null;
      try{ c=cellPerf(false); m=evaMetrics(c); }catch(e){}
      var mor={sym:0,conv:NaN,convS:-12,exmm:0,clean:0};
      try{
        var n=PROF_N,U=PROF_UP,DN=PROF_DN,g=[],j,v,en,ex,cross=0;
        for(j=0;j<n;j++){ v=U[j]-DN[j]; g.push(isFinite(v)?v:NaN); }
        en=g[0]; ex=g[n-1];
        for(j=1;j<n;j++) if(isFinite(g[j])&&isFinite(g[j-1])&&((g[j]<0)!==(g[j-1]<0))) cross++;
        var lo=1e9,hi=-1e9;
        for(j=0;j<n;j++){ if(isFinite(U[j])){ if(U[j]<lo)lo=U[j]; if(U[j]>hi)hi=U[j]; } }
        var rng=hi-lo,dev=0,cnt=0,cc;
        for(j=0;j<n;j++){ var q2=n-1-j; if(isFinite(U[j])&&isFinite(U[q2])){
          cc=(U[j]+U[q2])/2; dev+=Math.abs(U[j]-cc)+Math.abs(U[q2]-cc); cnt++; } }
        mor.sym  = rng>1e-9 ? 1-(dev/Math.max(1,cnt))/rng : 0;
        mor.conv = (isFinite(en)&&isFinite(ex)&&Math.abs(ex)>1e-9) ? en/ex : NaN;
        mor.convS= isFinite(mor.conv) ? Math.max(-12,Math.min(32,mor.conv)) : -12;
        mor.exmm = isFinite(ex) ? ex*(P.Dmm/2) : 0;
        mor.clean= 20-cross;                       /* 交叉 0..18 → 20..2 */
      }catch(e){}
      var mm = m ? JSON.parse(JSON.stringify(m)) : null;
      if(mm) mm.clr = c ? c.clr : 0;               /* evaNormalize 的否决口径要它 */
      rows.push({n:a.n, k:a.k, m:mm, mor:mor, s:{}, s4:{}, score:0, score4:0});
    }
  } finally { algo9Put(sv); }
  return rows;
}

/* 形态四轴等权 min-max，几何平均；交叉/对称已转成「越大越好」 */
function algo9Norm4(list){
  ALGO9_AX4.forEach(function(ax){
    var vals=list.map(function(r){return r.mor[ax.k];});
    var lo=Math.min.apply(null,vals), hi=Math.max.apply(null,vals), sp=hi-lo, i;
    for(i=0;i<list.length;i++)
      list[i].s4[ax.k]=20+80*(sp>1e-12 ? (list[i].mor[ax.k]-lo)/sp : 0.5);
  });
  list.forEach(function(r){
    var pr=1;
    ALGO9_AX4.forEach(function(ax){ pr*=Math.max(1e-3, r.s4[ax.k]); });
    r.score4=Math.pow(pr,1/ALGO9_AX4.length);
  });
}

/* 通用雷达：axes=[{k,t,u}]，getS(r) 返回轴→分数的函数 */
function algo9Radar(cvId, axes, list, cols, getS){
  var cv=document.getElementById(cvId); if(!cv) return;
  var ctx=cv.getContext('2d'), W=cv.width, Hh=cv.height;
  ctx.clearRect(0,0,W,Hh); ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,Hh);
  var cx=W/2, cy=Hh/2-4, rad=Math.min(W,Hh)*0.325, n=axes.length, i,j;
  function pt(i2,rr){ var a=-Math.PI/2+TAU*(i2%n)/n; return [cx+rr*Math.cos(a),cy+rr*Math.sin(a)]; }
  for(j=1;j<=5;j++){
    ctx.beginPath();
    for(i=0;i<=n;i++){ var q=pt(i,rad*j/5); if(i)ctx.lineTo(q[0],q[1]);else ctx.moveTo(q[0],q[1]); }
    ctx.strokeStyle=(j===5)?'#b9c4d2':'#e9eef5'; ctx.lineWidth=1; ctx.stroke();
  }
  for(i=0;i<n;i++){
    var e=pt(i,rad); ctx.beginPath(); ctx.moveTo(cx,cy); ctx.lineTo(e[0],e[1]);
    ctx.strokeStyle='#e9eef5'; ctx.stroke();
    var a2=-Math.PI/2+TAU*i/n, off=(n===4?52:34);
    var lx=cx+(rad+off)*Math.cos(a2), ly=cy+(rad+off)*Math.sin(a2);
    ctx.textAlign=(Math.abs(lx-cx)<14)?'center':(lx>cx?'left':'right'); ctx.textBaseline='middle';
    ctx.fillStyle='#33465e'; ctx.font='600 13px "Segoe UI",system-ui,sans-serif'; ctx.fillText(axes[i].t,lx,ly-8);
    ctx.fillStyle='#93a0ae'; ctx.font='11px Consolas,monospace'; ctx.fillText(axes[i].u,lx,ly+8);
  }
  list.forEach(function(r,ri){
    var sc=getS(r), col=cols[ri%cols.length], i2, p;
    function poly(){
      ctx.beginPath();
      for(i2=0;i2<=n;i2++){
        p=pt(i2,rad*Math.max(0.02,sc(axes[i2%n].k)/100));
        if(i2)ctx.lineTo(p[0],p[1]);else ctx.moveTo(p[0],p[1]);
      }
    }
    if(ri===0){ poly(); ctx.closePath(); ctx.fillStyle='rgba(18,58,107,.10)'; ctx.fill(); }
    poly(); ctx.strokeStyle=col; ctx.lineWidth=(ri===0?2.2:1.4); ctx.stroke();
  });
}
function algo9Legend(id, list, cols, key){
  var el=document.getElementById(id); if(!el)return;
  el.innerHTML=list.slice().sort(function(a,b){return b[key]-a[key];}).map(function(r){
    var i=list.indexOf(r);
    return '<span><i style="background:'+cols[i%cols.length]+'"></i>'+r.n+' <b>'+r[key].toFixed(1)+'</b></span>';
  }).join('');
}
function algo9Table(list){
  var host=document.getElementById('tblAlgo9'); if(!host)return;
  var s=list.slice().sort(function(a,b){return b.score-a.score;});
  var h='<table class="evt"><tr><th>算法</th><th>七尺综合</th><th>电荷 P (mW)</th><th>安全缝 (mm)</th>'+
        '<th>对称</th><th>收敛 en/ex</th><th>出口缝 (mm)</th><th>无交叉</th><th>形态综合</th></tr>';
  s.forEach(function(r){
    var bad=r.m && r.m.clr<=0, warn=r.m && r.m.clr>0 && r.m.clr<0.8;
    h+='<tr'+(bad?' class="bad"':'')+'><td>'+r.n+'</td>'+
       '<td><b>'+r.score.toFixed(1)+'</b></td>'+
       '<td>'+(r.m?r.m.Pc.toFixed(2):'—')+'</td>'+
       '<td>'+(r.m?r.m.saf.toFixed(2):'—')+(warn?' <span style="color:#b03021">⚠</span>':'')+'</td>'+
       '<td>'+r.mor.sym.toFixed(3)+'</td>'+
       '<td>'+(isFinite(r.mor.conv)?r.mor.conv.toFixed(2):'—')+'</td>'+
       '<td>'+r.mor.exmm.toFixed(3)+'</td>'+
       '<td>'+r.mor.clean+'</td>'+
       '<td><b>'+r.score4.toFixed(1)+'</b></td></tr>';
  });
  host.innerHTML=h+'</table>';
}
function algo9Go(){
  var btn=document.getElementById('btnAlgRadar'); if(!btn)return;
  btn.disabled=true; btn.textContent='跑 9 组剖面…';
  var note=document.getElementById('algRadarNote');
  if(note) note.textContent='跑模型中：9 视图 × 固定非退化工况（D=180），跑完自动恢复你当前的视图与参数';
  setTimeout(function(){
    try{
      var rows=algo9Measure();
      evaNormalize(rows);                 /* 七尺：与四·组合评估同一套 min-max + 几何平均 + 互穿否决 */
      algo9Norm4(rows);                   /* 形态：四轴等权 */
      algo9Radar('cvRadarAlgo7', EVA_AX,     rows, ALGO9_COL, function(r){return r.s;});
      algo9Radar('cvRadarAlgo4', ALGO9_AX4,  rows, ALGO9_COL, function(r){return r.s4;});
      algo9Legend('lgAlgo7', rows, ALGO9_COL, 'score');
      algo9Legend('lgAlgo4', rows, ALGO9_COL, 'score4');
      algo9Table(rows);
      if(note) note.innerHTML='九算法横比完成 · 工况锁定 D=180 / r₀=0.18 / arm=4 / opC=1（已恢复你的原视图与参数）';
    }catch(e){
      if(note) note.innerHTML='<span style="color:#b03021">九算法对比失败：'+e.message+'</span>';
    }
    btn.disabled=false; btn.textContent='▶ 重跑九算法对比';
  },20);
}
if(document.getElementById('btnAlgRadar')){
  document.getElementById('btnAlgRadar').onclick=algo9Go;
  /* 首屏延后：避开 evaGo(1200) 与 WebGL 首帧，统一恢复现场 */
  setTimeout(function(){ try{ algo9Go(); }catch(e){} },2600);
}'''
rep(J, JS_OLD, JS_NEW, 'p190-js')

# ---------------------------------------------------------------- 生成器：版本 + 清单
G = os.path.join(BASE, '_gen_egd_page.py')
rep(G,
    "print('  + 补丁189：跨族混配 4 档（混绿/混蓝 × 蛋/椭圆）')",
    "print('  + 补丁189：跨族混配 4 档（混绿/混蓝 × 蛋/椭圆）')\n"
    "rep('版本对齐 189', '版本对齐 190', 'p190-version')\n"
    "rep('波形与交叉位置原样保留；2D 实线=上盘、虚线=下盘，交叉如实标注为方案固有性质。</li>',\n"
    "    '波形与交叉位置原样保留；2D 实线=上盘、虚线=下盘，交叉如实标注为方案固有性质。</li>\\n'\n"
    "    '<li><b>补丁190 · 九算法横向对比（双雷达）</b>：固定同工况 D=180 / r₀=0.18 / arm=4 / opC=1 横比 9 档。'\n"
    "    '左图＝四·组合评估七把尺子（实测 5 轴由 eggUV 全局相位场驱动、同工况逐位重合，'\n"
    "    '仅电荷功率与通道安全随算法变）；右图＝算法形态四轴（两极对称 / 收敛率 en÷ex / 出口缝 / 无交叉度，'\n"
    "    '全取自剖面表）。两张雷达 + 明细表，跑完恢复原视图与参数。</li>', 'p190-changelog')\n"
    "print('  + 补丁190：九算法横向对比（七尺 + 算法形态四轴 双雷达）')",
    'p190-gen')
print('OK p190')
