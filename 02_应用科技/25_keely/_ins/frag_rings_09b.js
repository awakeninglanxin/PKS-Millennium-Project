/* =====================================================================
   ★ 谐振管布置（SVP 复原）＋ pintograph 对应映射
   ---------------------------------------------------------------------
   史料（逐字，见本页 §1 引用块）：
     内环 —— "a ring which has seven tubes or graduating resonators, the ring
     being 2/3 the diameter of the globe (or 8" ID), the resonators three inches
     long and 3/4 in. diameter, each one to be set on the chord of B flat"
     ⇒ 7 根，环内径 = 球径 2/3，每根滑膜片调到 B♭（★ 七根同调，不是七个音）。
     外环 —— "The 24 resonators, tuned to musical thirds, placed in eight
     triplets around the Ring of Resonation are coincident to each of the
     three-sided corners of the cube"（Dale Pond 注）
     ⇒ 24 = 8 组 × 3 根，对应立方体 8 个"三面角"。

   ★ 必须说清的一件事：SVP 原文【没有任何角度数值】。
     7 管是否等分、8 组是否按 45° 等分，两处都查不到。所以本页把角分布
     做成可选，默认取"等分"（无依据时的最无偏假设），并明确标为假设。
   ===================================================================== */

/* 内环管（= 驱动源）的角位置，弧度数组，长度 = P.m */
function innerAngles(){
  var n=P.m, out=[], k, st=P.inStart*Math.PI/180;
  if(P.inMode==='diatonic'){
    /* 七声音阶按【音分】线性映射到 360°：1200 音分 = 一个八度 = 一圈。
       C 大调七音：0 / 203 / 408 / 498 / 702 / 905 / 1109 音分
       ⇒ 60.9° / 61.5° / 27.0° / 61.2° / 60.9° / 61.2° / 27.3°（不等分） */
    var cents=[0,203,408,498,702,905,1109];
    for(k=0;k<n;k++) out.push(st+2*Math.PI*cents[k%7]/1200);
  } else if(P.inMode==='custom'){
    /* 自定义：起始角 + 均匀间隔 × 展开倍率（>1 拉开、<1 挤紧） */
    var sp=P.inSpread*2*Math.PI/n;
    for(k=0;k<n;k++) out.push(st+k*sp);
  } else {
    for(k=0;k<n;k++) out.push(st+2*Math.PI*k/n);
  }
  return out;
}
/* 外环管（被动共振器）的角位置，弧度数组，长度 = outG × outK */
function outerAngles(){
  var G=P.outG, K=P.outK, out=[], g, k;
  var d=P.outD*Math.PI/180;                 /* 组内半张角 */
  for(g=0;g<G;g++){
    var c0=2*Math.PI*g/G;
    if(P.outMode==='even'){
      /* 整圈 G·K 等分：第 g 组占 [g·2π/G, (g+1)·2π/G) 内均分 K 根 */
      for(k=0;k<K;k++) out.push(c0+2*Math.PI*(k+0.5)/(G*K));
    } else {
      /* 三面簇：组内 K 根以组中心对称、跨 2d；组间留大空 */
      for(k=0;k<K;k++) out.push(c0+(K===1?0:(k-(K-1)/2)*2*d/(K-1)));
    }
  }
  return out;
}

/* ---- 外环被动共振器（Helmholtz 型二阶振子）----
   无量纲化：长度以 a 为单位、时间以 a/c 为单位 ⇒ 角频率 = ka。
     x'' + (ω/Q)x' + ω²x = G·p        x = 体积位移，p = 管口局部声压
   反作用（体积速度 ⇒ 压力源）：pn[cell] += −β·x'
   ★ 稳定性：显式半隐式积分要求 ω·dt < 2。当前 ω ≤ ka ≈ 12、dt ≈ 5.7e-3
     ⇒ ω·dt ≈ 0.07，余量两个量级。 */
var RZ={ n:0, x:null, v:null, idx:null, w:null };
var resDirty=true;
function buildRes(){
  var angs = outerAngles(), i, r=P.outR;
  var n=angs.length;
  RZ.n=n; RZ.x=new Float32Array(n); RZ.v=new Float32Array(n);
  RZ.idx=new Int32Array(n); RZ.w=new Float32Array(n);
  var ri=r*NR-0.5, i0=Math.floor(ri);
  if(i0<0) i0=0; if(i0>NR-1) i0=NR-1;
  var w=P.ringKa;
  for(i=0;i<n;i++){
    var j0=((Math.round(angs[i]/dth))%NT+NT)%NT;
    RZ.idx[i]=i0*NT+j0;
    RZ.w[i]=w;
  }
  resDirty=false;
}
function stepRes(){
  if(!P.outOn || RZ.n===0) return;
  var n=RZ.n, d=dt, Q=P.ringQ, G=P.ringC*8, beta=P.ringC;
  for(var i=0;i<n;i++){
    var idx=RZ.idx[i];
    var w=RZ.w[i], xx=RZ.x[i], vv=RZ.v[i];
    var pl=p[idx];
    vv += d*(-w*w*xx - (w/Q)*vv + G*pl);
    xx += d*vv;
    RZ.x[i]=xx; RZ.v[i]=vv;
    pn[idx] += -beta*d*vv;          /* 反作用：把体积速度折算成压力增量 */
  }
}

/* ---- 布置图：赤道截面 ---- */
var layCv=null, lx=null;
function initRingCanvas(){
  layCv=$('cvLay'); pinCv=$('cvPin');
  if(layCv){ layCv.width=320; layCv.height=320; lx=layCv.getContext('2d'); }
  if(pinCv){ pinCv.width=320; pinCv.height=320; px=pinCv.getContext('2d');
    pOff=document.createElement('canvas'); pOff.width=320; pOff.height=320;
    pox=pOff.getContext('2d'); clrPin(); }
}
function drawLay(){
  if(!lx) return;
  var W=320, cx=160, cy=160, R=138, i, k;
  lx.clearRect(0,0,W,W);
  lx.fillStyle='#fcfdff'; lx.fillRect(0,0,W,W);
  /* 球壁 */
  lx.beginPath(); lx.arc(cx,cy,R,0,6.2832);
  lx.fillStyle='rgba(27,79,156,.035)'; lx.fill();
  lx.strokeStyle='#1b4f9c'; lx.lineWidth=2; lx.stroke();
  /* 外环组界线（8 条 45°） */
  lx.save(); lx.setLineDash([2,4]); lx.strokeStyle='rgba(180,83,31,.35)'; lx.lineWidth=1;
  for(i=0;i<P.outG;i++){
    var a=2*Math.PI*i/P.outG;
    lx.beginPath(); lx.moveTo(cx,cy); lx.lineTo(cx+Math.cos(a)*R, cy+Math.sin(a)*R); lx.stroke();
  }
  lx.restore();
  /* 内环圆（半径 = 源半径） */
  var rIn=P.srcA*R;
  lx.save(); lx.setLineDash([5,4]); lx.strokeStyle='rgba(23,114,69,.55)'; lx.lineWidth=1.2;
  lx.beginPath(); lx.arc(cx,cy,rIn,0,6.2832); lx.stroke(); lx.restore();
  /* 外环管 24 根：8 组用 4 种深浅区分（每两组同色） */
  var ao=outerAngles(), rO=P.outR*R;
  for(i=0;i<ao.length;i++){
    var g=Math.floor(i/Math.max(1,P.outK));
    var col=['#b4531f','#d9822b','#8a5a2b','#6b3f13'][g%4];
    var x=cx+Math.cos(ao[i])*rO, y=cy+Math.sin(ao[i])*rO;
    lx.save(); lx.translate(x,y); lx.rotate(ao[i]+Math.PI/2);
    lx.fillStyle=P.outOn?col:'#c9ced4';
    lx.fillRect(-2.6,-5.2,5.2,10.4);
    lx.strokeStyle='rgba(0,0,0,.35)'; lx.lineWidth=.6; lx.strokeRect(-2.6,-5.2,5.2,10.4);
    lx.restore();
  }
  /* 内环 7 管：绿方块（= 驱动源所在） */
  var ai=innerAngles();
  for(i=0;i<ai.length;i++){
    var x2=cx+Math.cos(ai[i])*rIn, y2=cy+Math.sin(ai[i])*rIn;
    lx.save(); lx.translate(x2,y2); lx.rotate(ai[i]+Math.PI/2);
    lx.fillStyle='#177245'; lx.fillRect(-3.4,-8,6.8,16);
    lx.strokeStyle='#0d4a2c'; lx.lineWidth=.8; lx.strokeRect(-3.4,-8,6.8,16);
    lx.restore();
  }
  /* 球心 + 标注 */
  lx.fillStyle='#8a6508'; lx.beginPath(); lx.arc(cx,cy,2.4,0,6.2832); lx.fill();
  lx.font='11px ui-monospace,Consolas,monospace'; lx.fillStyle='#5d6873';
  lx.fillText('a = '+(P.D/2).toFixed(2)+' in', cx+6, cy-6);
  /* 两条半径标注放球心下方，避开 0° 的管与圆周 */
  lx.fillText('r_in  = '+P.srcA.toFixed(3)+'a', cx-44, cy+22);
  lx.fillText('r_out = '+P.outR.toFixed(3)+'a', cx-44, cy+37);
  /* 角度起点标记 */
  lx.strokeStyle='rgba(27,79,156,.5)'; lx.beginPath();
  lx.moveTo(cx,cy); lx.lineTo(cx+R*Math.cos(P.inStart*Math.PI/180), cy+R*Math.sin(P.inStart*Math.PI/180));
  lx.stroke();
  lx.fillStyle='#1b4f9c'; lx.font='10px ui-monospace,Consolas,monospace';
  lx.fillText('0°', cx+R*Math.cos(P.inStart*Math.PI/180)+3, cy+R*Math.sin(P.inStart*Math.PI/180)+3);
  /* 图例 */
  lx.fillStyle='#177245'; lx.fillRect(10,296,8,8);
  lx.fillStyle='#5d6873'; lx.font='10.5px sans-serif'; lx.fillText('内环 '+P.m+' 管（驱动）', 22, 304);
  lx.fillStyle='#b4531f'; lx.fillRect(120,296,8,8);
  lx.fillStyle='#5d6873'; lx.fillText('外环 '+(P.outG*P.outK)+' 管（被动）', 132, 304);
  /* 同步正文里的计数 */
  var e1=$('nIn'); if(e1 && e1.textContent!==String(P.m)) e1.textContent=String(P.m);
  var e2=$('nOut'); var no=String(P.outG*P.outK);
  if(e2 && e2.textContent!==no) e2.textContent=no;
}

/* ---- pintograph 笔迹 ---- */
var pinCv=null, px=null, pOff=null, pox=null;
var pinPt=0, pinPrev=null, pinN1=3, pinN2=4, pinT=0, lastPredT=-1e9;
function clrPin(){
  if(!pox) return;
  pox.clearRect(0,0,320,320);
  pox.fillStyle='#fcfdff'; pox.fillRect(0,0,320,320);
  pinPt=0; pinPrev=null;
}
/* ★ pintograph 的真实运动学：双曲柄连杆，不是"两直线交点"。
   ------------------------------------------------------------------
   最初我按"两根无限长杆的交点"实现，结果图形【不闭合】—— 两杆接近平行时
   交点发散到无穷（实测笔迹甩出一条长尾），这不是机器画出来的样子。
   真实机构是：两个转盘各自带着一个销 A、B；两根【定长杆】(L1=L2=L) 的
   一端套在销上、另一端在笔尖 P 处铰接。于是 P 必须同时满足
       |P − A| = L1,  |P − B| = L2
   即两圆的两个交点之一；取"离上一帧更近"的那个分支保证轨迹连续。
   这样 P 恒被限制在 |P| ≤ D/2 + r + L 内，轨迹必然闭合。 */
function pinSolve(th1, th2, D, r, L, prev){
  var ax=-D/2+r*Math.cos(th1), ay=r*Math.sin(th1);
  var bx= D/2+r*Math.cos(th2), by=r*Math.sin(th2);
  var vx=bx-ax, vy=by-ay, dd=Math.hypot(vx,vy);
  if(dd<1e-6 || dd>2*L) return null;
  var a=(L*L-L*L+dd*dd)/(2*dd);      /* L1=L2 ⇒ a = d/2 */
  var h2=L*L-a*a; if(h2<0) h2=0;
  var h=Math.sqrt(h2);
  var ux=vx/dd, uy=vy/dd;
  var mx=ax+ux*a, my=ay+uy*a;
  var p1={x:mx-h*uy, y:my+h*ux}, p2={x:mx+h*uy, y:my-h*ux};
  if(prev){
    var d1=(p1.x-prev.x)*(p1.x-prev.x)+(p1.y-prev.y)*(p1.y-prev.y);
    var d2=(p2.x-prev.x)*(p2.x-prev.x)+(p2.y-prev.y)*(p2.y-prev.y);
    return d1<=d2?p1:p2;
  }
  return p1;
}
/* ★ 场实测主导角向阶数：对近壁环做角向 DFT，取 |A_n| 最大的 n（n≥1）。
   ------------------------------------------------------------------
   这里不能沿用 predictMode —— 那是"最近模态",
   实测 ka=1.30 时它返回 n=1，可场上明明是 7 个源压出的 7 重花纹
   （源数主导，ka 根本没命中任何 J_n′ 零点）。画面对比一眼就露馅。
   真正对得上的是【场里实际存在的那个 n】，所以直接对它做 DFT 量出来。 */
function dominantN(){
  var ri=Math.round(0.82*(NR-1)), base=ri*NT, best=1, bv=-1, n, j;
  var nmax=Math.min(12, Math.floor(NT/2));
  for(n=1;n<=nmax;n++){
    var re=0, im=0;
    for(j=0;j<NT;j++){
      var th=2*Math.PI*j/NT, v=avg[base+j];
      re+=v*Math.cos(n*th); im+=v*Math.sin(n*th);
    }
    var a=re*re+im*im;
    if(a>bv){ bv=a; best=n; }
  }
  return best;
}

/* 场的角向剖面：r = 0.82a 的整圈压力 → 极坐标曲线（淡橙）。振幅归一化后
   基圆 62px、起伏 ±22px，画在销距之外，不挡住笔迹。 */
function drawPinField(cx,cy){
  var ri=Math.round(0.82*(NR-1)), base=ri*NT, j, mx=1e-9;
  for(j=0;j<NT;j++){ var a=avg[base+j]; if(a>mx)mx=a; }
  if(mx<1e-6) return;
  px.beginPath();
  for(j=0;j<=NT;j++){
    var th=2*Math.PI*j/NT, v=avg[base+(j%NT)]/mx;
    var rr=62+v*22;
    var xx=cx+Math.cos(th)*rr, yy=cy+Math.sin(th)*rr;
    if(j===0) px.moveTo(xx,yy); else px.lineTo(xx,yy);
  }
  px.save(); px.setLineDash([4,3]);
  px.strokeStyle='rgba(180,83,31,.55)'; px.lineWidth=1.4; px.stroke();
  px.restore();
  px.fillStyle='rgba(180,83,31,.04)'; px.fill();
  px.font='10px sans-serif'; px.fillStyle='rgba(180,83,31,.65)';
  px.fillText('场地形 r=0.82a', 10, 300);
}

function pinHud(){
  px.font='11px ui-monospace,Consolas,monospace'; px.fillStyle='#5d6873';
  px.fillText('n₁(场实测)='+pinN1+'  模式 '+(P.pinMode==='vector'?'矢量':'连杆'), 10, 18);
  px.fillStyle='#177245';
  px.fillText(P.pinMode==='vector'?('瓣数 = n₁ = '+pinN1):('速比 '+pinN1+':'+pinN2), 10, 32);
}

function drawPin(){
  if(!px) return;
  /* 主导模态 n₁（每 0.25 秒更新一次，避免每帧跑 Bessel） */
  if(t-lastPredT>0.25){
    pinN1=dominantN();               /* ★ 场里实测的角向阶数 */
    pinN2=pinN1+P.pinK;
    lastPredT=t;
  }
  /* 0.90 rad / 时间单位：一个闭合周期（θA 走满 π，直线方向模 π）约 3.5 s */
  var thA=pinN1*0.90*t;
  var thB=pinN2*0.90*t+P.pinPhi*Math.PI/180;
  var D=P.pinD, rp=0.42, LL=0.95;
  var W=320, cx=160, cy=160, K, S;
  if(P.pinMode==='vector'){
    /* ★ 矢量和模型：两臂角速度 n₁ : 1，笔 = 两臂端点之和
         x = R cos(t) + a cos(n₁t+φ),  y = R sin(t) + a sin(n₁t+φ)
       这就是 pintograph 的核心（两个旋转的合成），瓣数 = n₁，与场的 n 重对称
       一一对应。它比连杆模型干净，因为它没有"装配分支"问题。 */
    var wv=0.90*t, Rv=1.0, av=0.45;
    var X=Rv*Math.cos(wv)+av*Math.cos(pinN1*wv+P.pinPhi*Math.PI/180);
    var Y=Rv*Math.sin(wv)+av*Math.sin(pinN1*wv+P.pinPhi*Math.PI/180);
    K=118; S={x:X/1.55, y:Y/1.55};
  } else {
    K=74;
    S=pinSolve(thA,thB,D,rp,LL,pinPrev);
  }
  /* 底图：先画【场的角向剖面】—— 近壁环 r=0.82a 上的瞬时压力，画成极坐标闭合曲线。
     它的瓣数就是场的 n，笔迹的瓣数就是 2n₁：两个数字肉眼可比。 */
  px.clearRect(0,0,W,W);
  px.drawImage(pOff,0,0);
  drawPinField(cx,cy);
  /* 机构只在连杆模式下画（矢量模式画杆会失真） */
  if(P.pinMode==='vector'){
    px.strokeStyle='rgba(27,79,156,.16)'; px.lineWidth=1;
    px.beginPath(); px.arc(cx,cy,1.0*126*0.72,0,6.2832); px.stroke();
    px.fillStyle='#177245'; px.beginPath(); px.arc(cx,cy,2.6,0,6.2832); px.fill();
    if(!S) return;
    var x0=cx+S.x*K, y0=cy+S.y*K;
    if(!isFinite(x0)||!isFinite(y0)){ pinPrev=null; return; }
    if(pinPrev){
      pox.strokeStyle='rgba(23,114,69,.55)'; pox.lineWidth=1.0;
      pox.beginPath(); pox.moveTo(pinPrev.x,pinPrev.y); pox.lineTo(x0,y0); pox.stroke();
      pinPt++;
    }
    pinPrev={x:x0,y:y0};
    px.fillStyle='#177245'; px.beginPath(); px.arc(x0,y0,2.4,0,6.2832); px.fill();
    if(pinPt>6000){ pox.fillStyle='rgba(252,253,255,.30)'; pox.fillRect(0,0,W,W); pinPt=3000; }
    pinHud();
    return;
  }
  /* 转盘中心 + 销（销在半径 r=0.42 的圆上转） */
  var c1x=cx-D/2*K, c2x=cx+D/2*K;
  var sax=cx+(-D/2+rp*Math.cos(thA))*K, say=cy+rp*Math.sin(thA)*K;
  var sbx=cx+( D/2+rp*Math.cos(thB))*K, sby=cy+rp*Math.sin(thB)*K;
  px.strokeStyle='rgba(27,79,156,.15)'; px.lineWidth=1;
  px.beginPath(); px.arc(c1x,cy,rp*K,0,6.2832); px.stroke();
  px.strokeStyle='rgba(180,83,31,.15)';
  px.beginPath(); px.arc(c2x,cy,rp*K,0,6.2832); px.stroke();
  /* 两根定长杆 */
  if(S){
    px.strokeStyle='rgba(27,79,156,.32)'; px.lineWidth=1.3;
    px.beginPath(); px.moveTo(sax,say); px.lineTo(cx+S.x*K,cy+S.y*K); px.stroke();
    px.strokeStyle='rgba(180,83,31,.32)';
    px.beginPath(); px.moveTo(sbx,sby); px.lineTo(cx+S.x*K,cy+S.y*K); px.stroke();
  }
  px.fillStyle='#1b4f9c'; px.beginPath(); px.arc(c1x,cy,2.6,0,6.2832); px.fill();
  px.fillStyle='#b4531f'; px.beginPath(); px.arc(c2x,cy,2.6,0,6.2832); px.fill();
  px.fillStyle='#2f6bb5'; px.beginPath(); px.arc(sax,say,3.4,0,6.2832); px.fill();
  px.fillStyle='#d0602a'; px.beginPath(); px.arc(sbx,sby,3.4,0,6.2832); px.fill();
  if(!S) return;
  var x=cx+S.x*K, y=cy+S.y*K;
  if(!isFinite(x)||!isFinite(y)||x<-20||x>W+20||y<-20||y>W+20){ pinPrev=null; return; }
  /* 增量落笔到离屏 */
  if(pinPrev){
    pox.strokeStyle='rgba(23,114,69,.75)'; pox.lineWidth=1.1;
    pox.beginPath(); pox.moveTo(pinPrev.x,pinPrev.y); pox.lineTo(x,y); pox.stroke();
    pinPt++;
  }
  pinPrev={x:x,y:y};
  /* 笔尖 */
  px.fillStyle='#177245'; px.beginPath(); px.arc(x,y,2.6,0,6.2832); px.fill();
  /* 读数 */
  px.font='11px ui-monospace,Consolas,monospace'; px.fillStyle='#5d6873';
  pinHud();
  /* 轨迹过长则淡出重画（有理速比 ⇒ 图形自闭合，不需要永久累积） */
  if(pinPt>6000){ pox.fillStyle='rgba(252,253,255,.30)'; pox.fillRect(0,0,W,W); pinPt=3000; }
}

/* ---- 新控件的绑定 ---- */
function bindRings(){
  function on(id,ev,fn){ var e=$(id); if(e) e.addEventListener(ev,fn); }
  on('sInMode','change',function(){ P.inMode=this.value; srcDirty=true; refreshReadouts(); });
  on('sInStart','input',function(){ P.inStart=parseFloat(this.value);
    $('vInStart').textContent=P.inStart.toFixed(0)+'°'; srcDirty=true; });
  on('sInSpr','input',function(){ P.inSpread=parseFloat(this.value);
    $('vInSpr').textContent=P.inSpread.toFixed(2); srcDirty=true; refreshReadouts(); });

  on('sOutG','change',function(){ P.outG=parseInt(this.value,10); resDirty=true; });
  on('sOutK','change',function(){ P.outK=parseInt(this.value,10); resDirty=true; });
  on('sOutMode','change',function(){ P.outMode=this.value; resDirty=true; });
  on('sOutD','input',function(){ P.outD=parseFloat(this.value);
    $('vOutD').textContent=P.outD.toFixed(1)+'°'; resDirty=true; });
  on('sOutR','input',function(){ P.outR=parseFloat(this.value);
    $('vOutR').textContent=P.outR.toFixed(3)+' a'; resDirty=true; });
  on('sRingF','input',function(){ P.ringKa=parseFloat(this.value);
    $('vRingF').textContent=P.ringKa.toFixed(2); resDirty=true; });
  on('sRingQ','input',function(){ P.ringQ=parseFloat(this.value);
    $('vRingQ').textContent=P.ringQ.toFixed(0); });
  on('sRingC','input',function(){ P.ringC=parseFloat(this.value);
    $('vRingC').textContent=P.ringC.toFixed(3); });
  on('bOutOn','click',function(){ P.outOn=!P.outOn; this.classList.toggle('on',P.outOn);
    this.textContent=P.outOn?('外环 '+(P.outG*P.outK)+' 管 开'):'外环 关';
    var k; for(k=0;k<RZ.n;k++){ RZ.x[k]=0; RZ.v[k]=0; } });
  on('bPinClr','click',function(){ clrPin(); });
  on('bPinTr','click',function(){ clrPin(); pinT=0; });

  on('sPinMode','change',function(){ P.pinMode=this.value; clrPin(); });
  on('sPinK','input',function(){ P.pinK=parseInt(this.value,10);
    $('vPinK').textContent='n₂ = n₁+'+P.pinK; clrPin(); });
  on('sPinPhi','input',function(){ P.pinPhi=parseFloat(this.value);
    $('vPinPhi').textContent=P.pinPhi.toFixed(0)+'°'; clrPin(); });
  on('sPinD','input',function(){ P.pinD=parseFloat(this.value);
    $('vPinD').textContent=P.pinD.toFixed(2); clrPin(); });
}
