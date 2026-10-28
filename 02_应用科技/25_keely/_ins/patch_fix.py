# -*- coding: utf-8 -*-
"""本轮补丁：① 音频总闸 g 从未赋值导致全程静音 ② 图 3 与时间无关/与图 3b 不联动
                ③ 图 4 倾角控件在径向模式下无效需置灰
纪律：每个替换都断言 count==1；CRLF 安全；只做精确串替换，不用正则改代码。"""
import io, sys, hashlib

P = '09_Dynasphere振动几何_康普顿波长与超导交互详解.html'
NL = '\r\n'
s = io.open(P, encoding='utf-8', newline='').read()
orig_len = len(s)
report = []

def rep(tag, a, b):
    global s
    a = a.replace('\n', NL); b = b.replace('\n', NL)
    n = s.count(a)
    assert n == 1, '[%s] 锚点命中 %d 次（应为 1）' % (tag, n)
    s = s.replace(a, b, 1)
    report.append((tag, len(b) - len(a)))

# ============ ① HTML：图 3 图注 + legend + 读数标签 ============
rep('H1 图3图注',
"""  <div class="vt">图 3 · 七音叠加：波形、球心幅度与 RMS 实测</div>
  <div class="vc">细线为七路分量，粗线为球心处的<b>线性叠加</b>。下方读数里的 RMS 是本页<b>真去采样实测</b>的
     （一个公共周期 24 内取 48000 个点），与理论 √(7/2) 并列显示 —— 对不上就说明哪里错了。</div>""",
"""  <div class="vt">图 3 · 七音叠加：波形、球心幅度与 RMS 实测</div>
  <div class="vc">细线为七路分量，粗线为球心处的<b>线性叠加</b>；<b style="color:#177245">绿竖线是慢放播放头</b>，
     绿点 = 该时刻的球心瞬时幅度，与下方读数 <b>w1</b> 同源。下方读数里的 RMS 是本页<b>真去采样实测</b>的
     （在<b>公共周期</b>内取 48000 个点，公共周期由七个比实时求 lcm 得到，不再写死 24），
     与理论 √(7/2) 并列显示 —— 对不上就说明哪里错了。
     <br>⚠ <b>横轴恒为 2.5 个基频周期</b>：所以单独改 f₀ 是把整幅图<b>等比压缩</b>（形状按定义不变；
     看得见的变化是<b>毫秒刻度</b>与右上角的<b>慢放倍率</b>）。真正改形状的只有<b>音程比</b> ——
     默认用 §3 的纯律七音；勾选浮窗「图 3（波形）也跟随这七个比」后，图 3 与图 3a / 图 3b 共用同一套七比。</div>""")

rep('H2 读数与 legend',
"""    <div class="r"><div class="n" id="w1">—</div><div class="l">球心瞬时幅度（七音异频）</div><div class="x" id="w1x">理论峰 6.658（t*≈0.17 周期）</div></div>
    <div class="r"><div class="n" id="w2">—</div><div class="l">实测时间平均 RMS</div><div class="x" id="w2x">理论 √(7/2)=1.870829</div></div>
    <div class="r"><div class="n" id="w3">—</div><div class="l">实测峰值 / 单路峰值</div><div class="x" id="w3x">理论完美对齐 7，实测约 6.3</div></div>
    <div class="r"><div class="n" id="w4">—</div><div class="l">距上次 24 周期同步</div><div class="x" id="w4x">公共周期由 gcd 决定</div></div>
  </div>
  <div class="legend"><span><i style="background:#9db4d6"></i>七路分量</span>
    <span><i style="background:#b3261e"></i>球心线性叠加</span>
    <span><i style="background:#1b4f9c"></i>24 周期同步线</span></div>""",
"""    <div class="r"><div class="n" id="w1">—</div><div class="l">球心瞬时幅度（播放头处）</div><div class="x" id="w1x">与画布绿点同源</div></div>
    <div class="r"><div class="n" id="w2">—</div><div class="l">实测时间平均 RMS</div><div class="x" id="w2x">理论 √(7/2)=1.870829</div></div>
    <div class="r"><div class="n" id="w3">—</div><div class="l">实测峰值 / 单路峰值</div><div class="x" id="w3x">理论完美对齐 7，实测约 6.3</div></div>
    <div class="r"><div class="n" id="w4">—</div><div class="l">已走过的公共周期数</div><div class="x" id="w4x">公共周期 = lcm(各音复位周期)/f₀</div></div>
  </div>
  <div class="legend"><span><i style="background:#9db4d6"></i>七路分量</span>
    <span><i style="background:#b3261e"></i>球心线性叠加</span>
    <span><i style="background:#177245"></i>慢放播放头</span>
    <span><i style="background:#1b4f9c"></i>窗口起点线</span></div>""")

# ============ ② HTML：浮窗 ②-b 加「图 3 联动」勾选 ============
rep('H3 联动勾选',
"""    <div class="ctl">
      <button id="bScToPinto">把这 7 个音送进图 3b 的振子</button>
    </div>""",
"""    <div class="ctl">
      <button id="bScToPinto">把这 7 个音送进图 3b 的振子</button>
      <label><input type="checkbox" id="cWavLink"> 图 3（波形）也跟随这七个比</label>
      <div class="note">不勾：图 3 固定用 §3 的纯律七音（B♭ C D E♭ F G A，公共周期 24），与本页表格口径一致。
        勾上：图 3 改读图 3b 的实时七比 ⇒ 换调律 / 送音阶 / 双击改单管，<b>波形形状立刻跟着变</b>。
        （点上面那颗按钮会自动勾上。）</div>
    </div>""")

# ============ ③ HTML：倾角标签加 id（供置灰） ============
rep('H4 倾角 id',
"""      <label>倾角抬升 <input type="range" id="sTilt" min="-90" max="90" step="1" value="0">
        <span class="val" id="vTilt">0°</span></label>""",
"""      <label id="lbTilt">倾角抬升 <input type="range" id="sTilt" min="-90" max="90" step="1" value="0">
        <span class="val" id="vTilt">0°</span></label>""")

# ============ ④ JS：wave 增加慢放相位与联动开关 ============
rep('J1 wave 变量',
"var wave={t:0,playing:true,same:false,rms:0,pk:0,rmsT:0};",
"var wave={t:0,playing:true,same:false,rms:0,pk:0,rmsT:0,u:0,link:false,per:0,cc:24,slow:1};")

# ============ ⑤ JS：initWave 整体重写 ============
OLD_IW = """var wave={t:0,playing:true,same:false,rms:0,pk:0,rmsT:0,u:0,link:false,per:0,cc:24,slow:1};
function initWave(){
  var cv=$('cvWave'); hidpi(cv);
  function comp(){
    var f0=parseFloat($('sF0').value);
    $('vF0').textContent=f0.toFixed(0)+' Hz (B♭4)';
    var c=cv.getContext('2d'),W=cv._w,H=cv._h;
    c.clearRect(0,0,W,H); c.fillStyle='#fff'; c.fillRect(0,0,W,H);
    var pl=54,pr=16,pt=26,pb=44, w=W-pl-pr, h=H-pt-pb, mid=pt+h/2;
    /* 网格 + 中线 */
    c.strokeStyle='#eef2f8'; c.lineWidth=1;
    for(var g=0;g<=8;g++){ var y=pt+h*g/8; c.beginPath(); c.moveTo(pl,y); c.lineTo(pl+w,y); c.stroke(); }
    c.strokeStyle='#cfd6e0';
    c.beginPath(); c.moveTo(pl,mid); c.lineTo(pl+w,mid); c.stroke();
    /* 横轴：显示 2.5 个基频周期 */
    var T0=1/f0, spanT=2.5*T0;
    function X(t){ return pl+(t/spanT)*w; }
    c.strokeStyle='#e2e6ec';
    for(var k=0;k<=5;k++){
      var t=k*T0/2, x=X(t);
      c.beginPath(); c.moveTo(x,pt); c.lineTo(x,pt+h); c.stroke();
    }
    c.fillStyle='#6b7683'; c.font='11px Consolas,monospace';
    for(var k2=0;k2<=5;k2++){
      c.textAlign='center';
      c.fillText((k2*T0/2).toFixed(3)+'s',X(k2*T0/2),pt+h+16);
    }
    c.textAlign='left'; c.fillStyle='#3b4552'; c.font='12.5px "PingFang SC",sans-serif';
    c.fillText('球心幅度（单路峰值 = 1）',pl,16);
    /* 七路分量 + 叠加 */
    var N=1400, pts=[];
    for(var i=0;i<=N;i++){
      var t=i/N*spanT, sum=0;
      for(var k3=0;k3<7;k3++){
        var f=wave.same?f0:f0*F0S[k3].r;
        var v=Math.sin(2*Math.PI*f*t);
        sum+=v;
        if(i%7===0)pts.push({x:X(t),y:mid-v*(h*0.10),c:k3});
      }
      pts.push({x:X(t),y:mid-sum*(h*0.10),s:1});
    }
    /* 分量（先画淡线） */
    c.lineWidth=1;
    for(var i2=0;i2<pts.length;i2++){
      var p=pts[i2];
      if(p.s===1)continue;
      c.strokeStyle='rgba(157,180,214,.55)';
      c.beginPath(); c.moveTo(p.x,p.y); c.lineTo(p.x,mid); c.stroke();
    }
    /* 叠加主线 */
    c.strokeStyle='#b3261e'; c.lineWidth=2;
    c.beginPath(); var first=true;
    for(var i3=0;i3<pts.length;i3++){
      var q=pts[i3];
      if(q.s!==1)continue;
      if(first){c.moveTo(q.x,q.y);first=false;}else c.lineTo(q.x,q.y);
    }
    c.stroke();
    /* 24 周期同步线（仅异频有意义） */
    if(!wave.same){
      c.strokeStyle='#1b4f9c'; c.lineWidth=1.4; c.setLineDash([5,4]);
      c.beginPath(); c.moveTo(X(0),pt); c.lineTo(X(0),pt+h); c.stroke(); c.setLineDash([]);
      c.fillStyle='#1b4f9c'; c.font='11px Consolas,monospace'; c.textAlign='left';
      c.fillText('24 周期才复位一次（这里显示第 0 周期）',X(0)+6,pt+14);
    }
    /* 实测：公共周期内采样 */
    var per=24*T0, S=48000, sum2=0, mx=0;
    for(var i4=0;i4<=S;i4++){
      var t4=i4/S*per, s=0;
      for(var k4=0;k4<7;k4++){
        var f4=wave.same?f0:f0*F0S[k4].r;
        s+=Math.sin(2*Math.PI*f4*t4);
      }
      sum2+=s*s; if(Math.abs(s)>mx)mx=Math.abs(s);
    }
    var rms=Math.sqrt(sum2/(S+1));
    wave.rms=rms; wave.pk=mx;
    $('w2').textContent=rms.toFixed(4);
    $('w2x').textContent='理论 √(7/2) = 1.870829 · 偏差 '+
        (Math.abs(rms-Math.sqrt(3.5))/Math.sqrt(3.5)*100).toFixed(3)+'%';
    $('w3').textContent=mx.toFixed(3)+' ×';
    $('w3x').textContent=(wave.same?'同频：理论 7.000（完美对齐）':'异频：理论完美对齐 7，实测低于 7');
    var ph=((wave.t%per)+per)%per;
    $('w4').textContent=(per-ph).toFixed(3)+' s';
    $('w4x').textContent='公共周期 24/f₀ = '+(per).toFixed(4)+' s';
  }
  var last=performance.now();
  function loop(now){
    var dt=(now-last)/1000; last=now;
    if(wave.playing)wave.t+=dt;
    comp();
    requestAnimationFrame(loop);
  }
  $('sF0').addEventListener('input',function(){ comp(); });
  $('bPlay').onclick=function(){
    wave.playing=!wave.playing;
    this.textContent=wave.playing?'⏸ 暂停':'▶ 播放';
  };
  $('bSyn').onclick=function(){ wave.same=false; this.classList.add('on'); $('bSame').classList.remove('on'); comp(); };
  $('bSame').onclick=function(){ wave.same=true; this.classList.add('on'); $('bSyn').classList.remove('on'); comp(); };
  /* 球心瞬时幅度读数：跟着播放头走 */
  setInterval(function(){
    var f0=parseFloat($('sF0').value), s=0;
    for(var k=0;k<7;k++){
      var f=wave.same?f0:f0*F0S[k].r;
      s+=Math.sin(2*Math.PI*f*wave.t);
    }
    $('w1').textContent=s.toFixed(3);
    $('w1x').textContent=wave.same?'同频：持续 7.000（相位锁定）':'异频：理论峰 6.658（t*≈0.17 周期）';
  },120);
  requestAnimationFrame(loop);
}"""

NEW_IW = """var wave={t:0,playing:true,same:false,rms:0,pk:0,rmsT:0,u:0,link:false,per:0,cc:24,slow:1};
function initWave(){
  var cv=$('cvWave'); hidpi(cv);
  /* ★ 慢放：466 Hz 下整个窗口只有 5.4 ms，实时画播放头只会闪成一片。
     让播放头用 SWEEP_SEC 秒扫完一个窗口，倍率实时打在画布右上角。 */
  var SWEEP_SEC=2.4;

  /* ★ 七路频率比：默认固定用 §3 的纯律七音（与本节表格/结论一一对应，公共周期 24）；
     勾选浮窗「图 3（波形）也跟随这七个比」后改读图 3b 的实时 PIN7
     ⇒ 换调律 / 送音阶 / 双击改单管，这里的形状立刻跟着变。 */
  function ratioAt(k){ return wave.same?1:(wave.link?PIN7[k].r:F0S[k].r); }
  function f0Now(){ return parseFloat($('sF0').value)||466; }
  /* 公共周期 = 七个比各自「最小整数复位周期」的最小公倍数（改比值随之改变，不再写死 24） */
  function commonCycles(){
    if(wave.same)return 1;
    var d=1;
    for(var k=0;k<7;k++){ var q=resetPeriod(ratioAt(k)); d=d/gcd(d,q)*q; }
    return d;
  }
  /* ---------- 实测（昂贵：48000 点）—— ★ 只在参数变化时算，绝不放进每帧 ---------- */
  function measure(){
    var f0=f0Now(), cc=commonCycles(), per=cc/f0, S=48000, sum2=0, mx=0;
    var rs=[]; for(var k=0;k<7;k++) rs.push(f0*ratioAt(k));
    for(var i=0;i<=S;i++){
      var t=i/S*per, s=0;
      for(var k2=0;k2<7;k2++) s+=Math.sin(2*Math.PI*rs[k2]*t);
      sum2+=s*s; if(Math.abs(s)>mx)mx=Math.abs(s);
    }
    wave.rms=Math.sqrt(sum2/(S+1)); wave.pk=mx; wave.per=per; wave.cc=cc;
    $('w2').textContent=wave.rms.toFixed(4);
    $('w2x').textContent=wave.same
      ? '同频：七路完全同相 ⇒ 理论 RMS = 7/√2 = 4.949747'
      : '正交七音理论 √(7/2) = 1.870829 · 偏差 '+
        (Math.abs(wave.rms-Math.sqrt(3.5))/Math.sqrt(3.5)*100).toFixed(3)+'%';
    $('w3').textContent=mx.toFixed(3)+' ×';
    $('w3x').textContent=wave.same
      ? '同频：理论 7.000（七路完美对齐）'
      : '在 '+(wave.link?'图 3b 的实时七比':'§3 纯律七音')+' 下，公共周期 '+cc+' 个基频周期内取样';
    $('w4x').textContent='公共周期 = '+cc+'/f₀ = '+per.toFixed(4)+' s（七路同时复位）';
  }
  /* ---------- 绘制（每帧，便宜：1400 点）---------- */
  function drawWave(){
    var f0=f0Now();
    $('vF0').textContent=f0.toFixed(1)+' Hz';
    var c=cv.getContext('2d'),W=cv._w,H=cv._h;
    c.clearRect(0,0,W,H); c.fillStyle='#fff'; c.fillRect(0,0,W,H);
    var pl=54,pr=16,pt=26,pb=44, w=W-pl-pr, h=H-pt-pb, mid=pt+h/2;
    /* 网格 + 中线 */
    c.strokeStyle='#eef2f8'; c.lineWidth=1;
    for(var g=0;g<=8;g++){ var y=pt+h*g/8; c.beginPath(); c.moveTo(pl,y); c.lineTo(pl+w,y); c.stroke(); }
    c.strokeStyle='#cfd6e0';
    c.beginPath(); c.moveTo(pl,mid); c.lineTo(pl+w,mid); c.stroke();
    /* 横轴：恒 2.5 个基频周期（改 f₀ ⇒ 整幅图等比压缩，只有毫秒刻度会变） */
    var T0=1/f0, spanT=2.5*T0;
    function X(t){ return pl+(t/spanT)*w; }
    c.strokeStyle='#e2e6ec';
    for(var k=0;k<=5;k++){
      var x=X(k*T0/2);
      c.beginPath(); c.moveTo(x,pt); c.lineTo(x,pt+h); c.stroke();
    }
    c.fillStyle='#6b7683'; c.font='11px Consolas,monospace'; c.textAlign='center';
    for(var k2=0;k2<=5;k2++) c.fillText((k2*T0/2*1000).toFixed(2)+' ms',X(k2*T0/2),pt+h+16);
    c.textAlign='left'; c.fillStyle='#3b4552'; c.font='12.5px "PingFang SC",sans-serif';
    c.fillText('球心幅度（单路峰值 = 1）· 横轴 = 2.5 个基频周期 = '+(spanT*1000).toFixed(2)+' ms',pl,16);
    /* 七路分量 + 叠加 */
    var N=1400, pts=[], rs=[];
    for(var kr=0;kr<7;kr++) rs.push(f0*ratioAt(kr));
    for(var i=0;i<=N;i++){
      var t=i/N*spanT, sum=0;
      for(var k3=0;k3<7;k3++){
        var v=Math.sin(2*Math.PI*rs[k3]*t);
        sum+=v;
        if(i%7===0)pts.push({x:X(t),y:mid-v*(h*0.10),c:k3});
      }
      pts.push({x:X(t),y:mid-sum*(h*0.10),s:1});
    }
    /* 分量（先画淡线） */
    c.lineWidth=1;
    for(var i2=0;i2<pts.length;i2++){
      var p=pts[i2];
      if(p.s===1)continue;
      c.strokeStyle='rgba(157,180,214,.55)';
      c.beginPath(); c.moveTo(p.x,p.y); c.lineTo(p.x,mid); c.stroke();
    }
    /* 叠加主线 */
    c.strokeStyle='#b3261e'; c.lineWidth=2;
    c.beginPath(); var first=true;
    for(var i3=0;i3<pts.length;i3++){
      var q=pts[i3];
      if(q.s!==1)continue;
      if(first){c.moveTo(q.x,q.y);first=false;}else c.lineTo(q.x,q.y);
    }
    c.stroke();
    /* 窗口起点线（七路同相起振） */
    c.strokeStyle='#1b4f9c'; c.lineWidth=1.4; c.setLineDash([5,4]);
    c.beginPath(); c.moveTo(X(0),pt); c.lineTo(X(0),pt+h); c.stroke(); c.setLineDash([]);
    c.fillStyle='#1b4f9c'; c.font='11px Consolas,monospace'; c.textAlign='left';
    c.fillText('窗口起点 t = 0（七路同相起振）',X(0)+6,pt+14);
    /* ★ 慢放播放头：位置 = wave.u × 窗口宽 ⇒ 画布"活着" */
    var tt=wave.u*spanT, xh=X(tt), sInst=0;
    for(var k5=0;k5<7;k5++) sInst+=Math.sin(2*Math.PI*rs[k5]*tt);
    c.strokeStyle='#177245'; c.lineWidth=1.6;
    c.beginPath(); c.moveTo(xh,pt); c.lineTo(xh,pt+h); c.stroke();
    var yInst=mid-sInst*(h*0.10);
    c.fillStyle='#177245';
    c.beginPath(); c.arc(xh,yInst,4.6,0,6.2832); c.fill();
    c.fillStyle='#fff'; c.beginPath(); c.arc(xh,yInst,1.7,0,6.2832); c.fill();
    /* 读数气泡（与 w1 同源） */
    c.font='12px Consolas,monospace';
    var lbl='Σ = '+sInst.toFixed(3);
    var bw=c.measureText(lbl).width+12;
    var bx=Math.min(Math.max(xh-bw/2,pl+2),pl+w-bw-2);
    var by=(yInst>mid)?(yInst-26):(yInst+9);
    by=Math.min(Math.max(by,pt+18),pt+h-21);
    c.fillStyle='rgba(23,114,69,.92)'; c.fillRect(bx,by,bw,17);
    c.fillStyle='#fff'; c.textAlign='left'; c.fillText(lbl,bx+6,by+13);
    /* 慢放倍率 */
    wave.slow=Math.round(SWEEP_SEC/spanT);
    c.fillStyle='#177245'; c.font='11px Consolas,monospace'; c.textAlign='right';
    c.fillText('播放头 · 慢放 ×'+wave.slow+(wave.playing?'':'（已暂停）'),pl+w,pt-8);
    /* 右下读数：与播放头同源 */
    $('w1').textContent=sInst.toFixed(3);
    $('w1x').textContent=wave.same
      ? '同频：七路同相 ⇒ 峰值 7.000（任意时刻 = 7·sin2πf₀t）'
      : '播放头处瞬时值（与画布绿点同源·慢放显示）';
    $('w4').textContent=Math.floor(wave.t/Math.max(wave.per,1e-9))+' 个';
  }
  var last=performance.now();
  function loop(now){
    var dt=Math.min((now-last)/1000,0.1); last=now;
    if(wave.playing){
      wave.t+=dt;                        /* 真实物理时间（只用于 w4 这类读数） */
      wave.u=(wave.u+dt/SWEEP_SEC)%1;    /* 慢放显示相位（播放头位置） */
    }
    drawWave();
    requestAnimationFrame(loop);
  }
  function refreshAll(){ measure(); drawWave(); }
  $('sF0').addEventListener('input',refreshAll);
  $('bPlay').onclick=function(){
    wave.playing=!wave.playing;
    this.textContent=wave.playing?'⏸ 暂停':'▶ 播放';
    this.classList.toggle('on',wave.playing);
    drawWave();
  };
  $('bSyn').onclick=function(){ wave.same=false; this.classList.add('on'); $('bSame').classList.remove('on'); refreshAll(); };
  $('bSame').onclick=function(){ wave.same=true; this.classList.add('on'); $('bSyn').classList.remove('on'); refreshAll(); };
  /* 浮窗：图 3 是否跟随图 3b 的七比 */
  var cl=$('cWavLink');
  if(cl)cl.addEventListener('change',function(){ wave.link=this.checked; refreshAll(); });
  /* ★ 暴露给图 3b / 图 3a：七比一变就重算（否则就是老师看到的"调了参数图 3 不动"） */
  window.__waveRefresh=refreshAll;
  wave.cc=commonCycles(); wave.per=wave.cc/f0Now();
  $('bPlay').classList.add('on');
  measure();
  requestAnimationFrame(loop);
}"""
rep('J2 initWave 重写', OLD_IW, NEW_IW)

# ============ ⑥ JS：buildTubes 末尾挂联动 ============
rep('J3 buildTubes 联动',
"""    $('pino24box').innerHTML=h24;
    bindTubeEdit();
  }""",
"""    $('pino24box').innerHTML=h24;
    bindTubeEdit();
    /* ★ 七音比一变就让图 3 重算（图 3 处于「跟随」状态时形状会立刻改） */
    if(window.__waveRefresh)window.__waveRefresh();
  }""")

# ============ ⑦ JS：bScToPinto 自动勾上联动 ============
rep('J4 bScToPinto',
"""  $('bScToPinto').onclick=function(){
    var R=scCalc();""",
"""  $('bScToPinto').onclick=function(){
    var R=scCalc();
    /* ★ 送进图 3b 的同时把图 3 的联动勾上：这样"图 3a 选的七音"在波形图上马上看得见 */
    var _cl=$('cWavLink');
    if(_cl&&!_cl.checked){ _cl.checked=true; wave.link=true; }""")

# ============ ⑧ JS：音频总闸与电平预算 ============
rep('J5 master 增益',
"    AUD.master.gain.setTargetAtTime(EAR.playing?EAR.vol*0.42:0, t, 0.06);",
"    AUD.master.gain.setTargetAtTime(EAR.playing?EAR.vol:0, t, 0.06);")

OLD_AUD = """    var lv=EAR.mono;
    for(var k=0;k<AUD.voices.length;k++){
      var v=AUD.voices[k], rw=m.rows[k];
      if(!rw){ v.gl.gain.setTargetAtTime(0,t,0.05); v.gr.gain.setTargetAtTime(0,t,0.05); continue; }
      v.osc.frequency.setTargetAtTime(rw.f,t,0.02);
      /* 空气吸收：距离越远高频掉得越多 */
      v.lpL.frequency.setTargetAtTime(Math.max(600,14000/Math.max(1,rw.dL*5)),t,0.1);
      v.lpR.frequency.setTargetAtTime(Math.max(600,14000/Math.max(1,rw.dR*5)),t,0.1);

      /* ★ 电平结构（本轮修的真故障）：
         之前把 1/r 的绝对值直接当增益（d≈0.127 m ⇒ 1/d≈7.9），31 路叠加峰值到 7.19，
         远超 ±1.0 ⇒ 压缩器被推爆 / 直接削波 ⇒ 听起来"没声音"。
         现在 1/r 只用来算「左右耳的相对差」，绝对电平改用按最近声源归一化的电平。 */
      var near=1/Math.max(m.tauMax,1e-3);        /* 以最远声源为参考，量纲一致 */
      var relL=(1/Math.max(rw.dL,1e-3))/near;   /* 归一化后的左耳相对电平 */
      var relR=(1/Math.max(rw.dR,1e-3))/near;
      var base=(relL+relR)/2;
      /* 总电平预算：让 N 路叠加后峰值不超过 0.8 */
      var budget=0.42/Math.max(1,Math.sqrt(m.rows.length));   /* 实测峰值 1.0~1.2 会削波 ⇒ 留足余量 */
      var kL,kR;
      if(lv){
        kL=base*budget; kR=base*budget;
      }else{
        var d=rw.dL-rw.dR;
        var ph=2*Math.PI*rw.f*d/C_AIR;
        var lowF=rw.f<700;
        if(lowF){
          /* 低频定位靠 ITD ⇒ 用相位差转成等效幅度差（上限 ±45%） */
          var dd=0.45*Math.cos(ph);
          kL=base*budget*(1+dd); kR=base*budget*(1-dd);
        }else{
          /* 高频定位靠头影 ILD ⇒ 直接用归一化后的 1/r 差 */
          kL=relL*budget; kR=relR*budget;
        }
      }
      /* 安全钳位：任何情况下不超过 1.0 */
      v.gl.gain.setTargetAtTime(Math.min(1,kL),t,0.05);
      v.gr.gain.setTargetAtTime(Math.min(1,kR),t,0.05);
    }"""

NEW_AUD = """    var lv=EAR.mono;
    /* ★★ 本轮修的第二处真故障（老师报"点了播放一点声音都没有"）：
       每个 voice 上其实有【两级】增益：g（总闸）与 gl/gr（左右耳分电平）。
       g 建好之后从来没有被赋过值 ⇒ 恒为 0 ⇒ 振荡器在跑、频率对、gl/gr 也对，
       但信号在 g 这一级就被掐断了。逐节实测：osc 输出 rms 0.707，g 之后 rms 0.000。
       同时把归一化口径重做：原来的 near（以最远声源为参考）会把绝对电平又抬回约 3 倍，
       31 路叠加直接推爆压缩器；现在改成【先求全场平方和，再统一缩放到目标 RMS】，
       无论 7 路还是 31 路，混音 RMS 都稳定在 TARGET 附近。 */
    var nAct=m.rows.length, wts=[], sumQ=0;
    for(var q0=0;q0<nAct;q0++){
      var r0=m.rows[q0];
      var w0=(m.tauMax/Math.max(r0.dL,1e-3)+m.tauMax/Math.max(r0.dR,1e-3))/2;
      wts.push(w0); sumQ+=2*w0*w0;         /* 单声道时 L=R=w ⇒ Σ(L²+R²) = Σ2w² */
    }
    var TARGET=0.30;                        /* 混音目标 RMS（≈ −10.5 dBFS @音量 100%） */
    var norm=nAct?TARGET/Math.sqrt(Math.max(sumQ,1e-12)):0;
    for(var k=0;k<AUD.voices.length;k++){
      var v=AUD.voices[k], rw=m.rows[k];
      if(!rw){
        v.g.gain.setTargetAtTime(0,t,0.05);       /* 总闸：这一路不发声 */
        v.gl.gain.setTargetAtTime(0,t,0.05);
        v.gr.gain.setTargetAtTime(0,t,0.05);
        continue;
      }
      v.osc.frequency.setTargetAtTime(rw.f,t,0.02);
      /* 空气吸收：距离越远高频掉得越多 */
      v.lpL.frequency.setTargetAtTime(Math.max(600,14000/Math.max(1,rw.dL*5)),t,0.1);
      v.lpR.frequency.setTargetAtTime(Math.max(600,14000/Math.max(1,rw.dR*5)),t,0.1);

      var w=wts[k], kL,kR;
      if(lv){
        kL=w*norm; kR=w*norm;
      }else{
        var d=rw.dL-rw.dR;
        var ph=2*Math.PI*rw.f*d/C_AIR;
        if(rw.f<700){
          /* 低频定位靠 ITD ⇒ 用相位差转成等效幅度差（上限 ±45%） */
          var dd=0.45*Math.cos(ph);
          kL=w*norm*(1+dd); kR=w*norm*(1-dd);
        }else{
          /* 高频定位靠头影 ILD ⇒ 直接用 1/r 差（与 w 同一 tauMax 口径） */
          kL=(m.tauMax/Math.max(rw.dL,1e-3))*norm;
          kR=(m.tauMax/Math.max(rw.dR,1e-3))*norm;
        }
      }
      v.g.gain.setTargetAtTime(1,t,0.03);   /* ★★ 总闸：这句以前漏了 ⇒ 全程静音 */
      /* 安全钳位：任何情况下不超过 1.0 */
      v.gl.gain.setTargetAtTime(Math.min(1,kL),t,0.05);
      v.gr.gain.setTargetAtTime(Math.min(1,kR),t,0.05);
    }"""
rep('J6 音频总闸+归一化', OLD_AUD, NEW_AUD)

rep('J7 电平表文字',
"""    $('a0x').textContent='ctx='+AUD.ctx.state+' · 峰值 '+pk.toFixed(3)+
      (pk>0.99?' ⚠ 削波':'')+(EAR.playing&&window.__audDb<-60?' ⚠ 无输出':'');""",
"""    $('a0x').textContent='ctx='+AUD.ctx.state+' · 峰值 '+pk.toFixed(3)+
      ' · '+m.rows.length+' 路'+
      (pk>0.99?' ⚠ 削波':'')+(EAR.playing&&window.__audDb<-60?' ⚠ 无输出（检查总闸/音量）':'');""")

# ============ ⑨ JS：图 4 倾角无效果时置灰 ============
rep('J8 倾角置灰',
"""  $('sTilt').addEventListener('input',function(){
    dyn.tilt=parseFloat(this.value)*Math.PI/180;
    $('vTilt').textContent=parseFloat(this.value).toFixed(0)+'°';
    draw();
  });
  $('bRadial').onclick=function(){
    dyn.mount='rad';
    this.classList.add('on'); $('bTangent').classList.remove('on');
    tubeNote(); draw();
  };
  $('bTangent').onclick=function(){
    dyn.mount='tan';
    this.classList.add('on'); $('bRadial').classList.remove('on');
    tubeNote(); draw();
  };""",
"""  $('sTilt').addEventListener('input',function(){
    dyn.tilt=parseFloat(this.value)*Math.PI/180;
    $('vTilt').textContent=parseFloat(this.value).toFixed(0)+'°';
    draw();
  });
  /* ★ 倾角只在「切向贴面」下有意义：径向模式下 tubeDirTilt 直接原样返回 ⇒ 拖它不会有任何变化。
     置灰 + 说明，免得老师以为控件坏了（"调了参数图不动"的其中一处）。 */
  function tiltEnable(){
    var on=(dyn.mount==='tan');
    var lb=$('lbTilt');
    if(lb){
      lb.style.opacity=on?'1':'.42';
      lb.title=on
        ? '把切向管绕半径轴抬起/压下 φ°（0 = 严格与中轴平行）'
        : '倾角只对「切向贴面」有效：径向向外时管子本来就沿半径，没有可抬的角';
    }
    var st=$('sTilt'); if(st){ st.disabled=!on; st.title=on?'':'倾角只对「切向贴面」有效'; }
  }
  $('bRadial').onclick=function(){
    dyn.mount='rad';
    this.classList.add('on'); $('bTangent').classList.remove('on');
    tiltEnable(); tubeNote(); draw();
  };
  $('bTangent').onclick=function(){
    dyn.mount='tan';
    this.classList.add('on'); $('bRadial').classList.remove('on');
    tiltEnable(); tubeNote(); draw();
  };""")

rep('J9 初始调用 tiltEnable',
"""  tubeNote();
  $('bResetV').onclick=function(){ dyn.az=0.6; dyn.el=1.05; draw(); };
  draw();
}""",
"""  tubeNote();
  tiltEnable();
  $('bResetV').onclick=function(){ dyn.az=0.6; dyn.el=1.05; draw(); };
  draw();
}""")

# ============ 落盘 ============
assert '\r\n' in s
out = io.open(P, 'w', encoding='utf-8', newline='')
out.write(s); out.close()

print('原 %d 码点 → 新 %d 码点（+%d）' % (orig_len, len(s), len(s)-orig_len))
for tag, d in report:
    print('  ✓ %-22s Δ%+d' % (tag, d))
print('md5 =', hashlib.md5(s.encode('utf-8')).hexdigest())
