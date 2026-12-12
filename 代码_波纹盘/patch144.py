# -*- coding: utf-8 -*-
# 补丁144（师示 2026-12-11 19:31 前后）：把 8 个源脚本里「去重后不同」的 3 套波纹算法
#   做成小框视图可选新增档。老师已确认：素数两支不恢复（12-09 亲手删），三项全加。
#   p30 = 30_4种波纹最佳截面曲线.py（22 同族 + middle + 四组 90°旋转，z 阶梯）
#   p27q = 27_双曲线比切四象限.py 后半段（x(t),y(t) 参数曲线四象限旋转）
#   p31 = 31_蛋偏心旋转侧面波.py（偏心椭圆族 θ=ξ·A0+T/ξ + 侧面波 x→Y）
# 设计：三档自包含、固定参数（与源脚本默认一致），只画到 cvEgg；不动 3D（profSrcOf 回退 q），
#   隐藏 eggOnly；不碰已有 q/p22/p27。幂等标记 p144。
import io

P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(P, encoding='utf-8').read()

def rep(old, new, tag):
    global s
    n = s.count(old)
    assert n == 1, '%s anchor count=%d' % (tag, n)
    s = s.replace(old, new, 1)
    print('  + ' + tag)

if '补丁144' in s:
    print('patch144 already applied, skip')
    raise SystemExit(0)

# ---------- 144.1 三个绘制函数（插在唯一锚点前）----------
JS = r'''/* ================= 补丁144：三套「不同生成方法」的波纹算法（视图档 p30/p27q/p31）=================
   师示 2026-12-11：8 个源脚本去重后，除了已有的 22_外乘(p22)、27_内化(p27)、CGD 主档，
   还有三套真不同的算法没进视图 —— 素数两支是 12-09 亲手删的，不恢复；其余三项全加。
   三档共用 cvEgg(520×340)，参数固定为源脚本默认值，只画 2D，不动 3D 母线。 */

/* ---- p30：30_4种波纹最佳截面曲线.py ----
   k=2/3,b=5/3,a=2π,m=2/3,N=5；amp=1/((1+t/2π)ln(N+1))；
   x_add=(x−a·t_min)·amp，y_minus=(y+a·t_min)·amp，middle=(x_add+y_minus)/2；
   四组：0°/90°/180°/270° 旋转(x,y)→(y,−x)，源脚本按蓝/绿/红/黄画在 z=0/−12/−24/−36。
   这里画到同一张参数平面，四组用四色区分（z 阶梯用小白标）。 */
var P30_N = 5;
function p30amp(t,N){ return 1/((1 + t/(2*Math.PI))*Math.log(N + 1)); }
function p30sec(t,N,m){
  var b=5/3,k=2/3,a=2*Math.PI, tm=2*Math.PI/(N+1);
  if (b*b-4*k*Math.cos(t) < 0) return null;
  var A=1/((1+t/(2*Math.PI))*Math.log(N+1));
  var s1=Math.sqrt(b*b-4*k), s2=Math.sqrt(b*b-4*k*Math.cos(t)), sq=Math.sqrt(1+k*k);
  var T1=-(sq*(-s1+s2))/(2*k);
  var T2=(1/(2*sq))*(((k*k-1)/k)*b+((k*k+1)/k)*s2)-(b*(-1+k*k)+s1*(1+k*k))/(2*k*sq);
  var x=a*(2*Math.sin(t)/(b+s2)-tm), y=a*(m*T1+T2+tm);
  return {x:x*A, y:y*A, m:(x*A+y*A)/2};
}
function drawEggP30(){
  var cv=document.getElementById('cvEgg'); if(!cv||!cv.getContext) return;
  var W=cv.width,H=cv.height,g=cv.getContext('2d');
  g.setTransform(1,0,0,1,0,0); g.clearRect(0,0,W,H);
  var N=P30_N, tmin=2*Math.PI/(N+1), tmax=2*Math.PI+2*N*Math.PI;
  var NS=900,i,t,q,X=[],Y=[],mn=1e9,mx=-1e9;
  for(i=0;i<=NS;i++){ t=tmin+(tmax-tmin)*i/NS; q=p30sec(t,N,2/3);
    if(!q){X.push(NaN);Y.push(NaN);continue;} X.push(q.x);Y.push(q.y);
    if(q.x<mn)mn=q.x; if(q.y<mn)mn=q.y; if(q.x>mx)mx=q.x; if(q.y>mx)mx=q.y; }
  if(!(mx>mn))return; var pad=0.06*(mx-mn); mn-=pad;mx+=pad;
  var sc=Math.min((W-150)/(mx-mn),(H-60)/(mx-mn));
  var cx=W*0.40-(mn+mx)/2*sc, cy=H/2+(mn+mx)/2*sc;
  var PX=function(v){return cx+v*sc;}, PY=function(v){return cy-v*sc;};
  g.strokeStyle='#eef2f7';g.lineWidth=1;
  g.beginPath();g.moveTo(0,PY(0));g.lineTo(W-140,PY(0));g.stroke();
  g.beginPath();g.moveTo(PX(0),0);g.lineTo(PX(0),H);g.stroke();
  var cols=['#2f6fb5','#2e8b57','#c0392b','#b8860b'], labs=['0° z=0','90° z=−12','180° z=−24','270° z=−36'];
  function rot(xx,yy,r){ if(r===0)return[xx,yy]; if(r===1)return[yy,-xx]; if(r===2)return[-xx,-yy]; return[-yy,xx]; }
  for(var r=0;r<4;r++){
    g.beginPath();var started=false;
    for(i=0;i<=NS;i++){ if(!isFinite(X[i])){started=false;continue;}
      var p=rot(X[i],Y[i],r), xx=PX(p[0]), yy=PY(p[1]);
      if(started)g.lineTo(xx,yy); else{g.moveTo(xx,yy);started=true;} }
    g.strokeStyle=cols[r];g.lineWidth=1.7;g.stroke();
  }
  var LX=W-138,ly=22;
  g.textAlign='left';g.fillStyle='#1b2b40';g.font='600 13px ui-sans-serif,system-ui';
  g.fillText('30_ 四组旋转版',LX,ly);ly+=19;
  g.font='11px ui-monospace,Menlo,Consolas,monospace';g.fillStyle='#8794a4';
  g.fillText('k=2/3 b=5/3 m=2/3',LX,ly);ly+=14;
  g.fillText('N=5  amp=1/((1+t/2π)ln6)',LX,ly);ly+=14;
  g.fillText('t: π/3 → 12π',LX,ly);ly+=18;
  for(r=0;r<4;r++){ g.fillStyle=cols[r];g.fillText(labs[r],LX,ly);ly+=14; }
  g.fillStyle='#5a6b7f';g.fillText('同 22_ 原式 + middle',LX,ly+3);
}

/* ---- p27q：27_双曲线比切四象限.py 后半段（参数螺旋 x(t),y(t) 四象限旋转）----
   同 p27 的 b(t)=2√t/2π、k≡1/2π、无 amp；但画的是 (x(t),y(t)) 参数曲线，
   顺时针 90° 旋转四次，源脚本蓝/绿/红/黄四条螺旋。 */
function drawEggP27Q(){
  var cv=document.getElementById('cvEgg'); if(!cv||!cv.getContext) return;
  var W=cv.width,H=cv.height,g=cv.getContext('2d');
  g.setTransform(1,0,0,1,0,0); g.clearRect(0,0,W,H);
  var TA_=2*Math.PI,N=9,m=2/3,tlo=TA_/10,tmax=20*Math.PI;
  var NS=1400,i,t,X=[],Y=[],mn=1e9,mx=-1e9;
  for(i=0;i<=NS;i++){ t=tlo+(tmax-tlo)*i/NS;
    var bb=2*t/(TA_*Math.sqrt(t)),kk=1/TA_,s=bb*bb-4*kk*Math.cos(t);
    if(s<=0){X.push(NaN);Y.push(NaN);continue;}
    var r1=Math.sqrt(Math.max(0,bb*bb-4*kk)),r2=Math.sqrt(bb*bb+4*kk),r3=Math.sqrt(s),sq=Math.sqrt(1+kk*kk);
    var t1=-(sq*(r2-r1))/(2*kk);
    var t2=(1/(2*sq))*(((kk*kk-1)/kk)*bb+((kk*kk+1)/kk)*r3)-(bb*(-1+kk*kk)+r1*(1+kk*kk))/(2*kk*sq);
    var xx=TA_*(2*Math.sin(t)/(bb+r3)), yy=TA_*(m*t1+t2);
    X.push(xx);Y.push(yy);
    if(xx<mn)mn=xx; if(yy<mn)mn=yy; if(xx>mx)mx=xx; if(yy>mx)mx=yy; }
  if(!(mx>mn))return; var pad=0.06*(mx-mn);mn-=pad;mx+=pad;
  var sc=Math.min((W-150)/(mx-mn),(H-60)/(mx-mn));
  var cx=W*0.40-(mn+mx)/2*sc, cy=H/2+(mn+mx)/2*sc;
  var PX=function(v){return cx+v*sc;}, PY=function(v){return cy-v*sc;};
  g.strokeStyle='#eef2f7';g.lineWidth=1;
  g.beginPath();g.moveTo(0,PY(0));g.lineTo(W-140,PY(0));g.stroke();
  g.beginPath();g.moveTo(PX(0),0);g.lineTo(PX(0),H);g.stroke();
  var cols=['#2f6fb5','#2e8b57','#c0392b','#b8860b'],labs=['Ⅰ 蓝','Ⅱ 绿','Ⅲ 红','Ⅳ 黄'];
  function rot(xx,yy,r){ if(r===0)return[xx,yy]; if(r===1)return[yy,-xx]; if(r===2)return[-xx,-yy]; return[-yy,xx]; }
  for(var r=0;r<4;r++){
    g.beginPath();var started=false;
    for(i=0;i<=NS;i++){ if(!isFinite(X[i])){started=false;continue;}
      var p=rot(X[i],Y[i],r);
      if(started)g.lineTo(PX(p[0]),PY(p[1])); else{g.moveTo(PX(p[0]),PY(p[1]));started=true;} }
    g.strokeStyle=cols[r];g.lineWidth=1.6;g.stroke();
  }
  var LX=W-138,ly=22;g.textAlign='left';
  g.fillStyle='#1b2b40';g.font='600 13px ui-sans-serif,system-ui';g.fillText('27_ 四象限螺旋',LX,ly);ly+=19;
  g.font='11px ui-monospace,Menlo,Consolas,monospace';g.fillStyle='#8794a4';
  g.fillText('k(t)≡1/2π  b(t)=2√t/2π',LX,ly);ly+=14;
  g.fillText('n=9 m=2/3  无 amp',LX,ly);ly+=14;
  g.fillText('(x(t),y(t)) 参数曲线',LX,ly);ly+=18;
  for(r=0;r<4;r++){g.fillStyle=cols[r];g.fillText(labs[r]+' 顺时针 90°',LX,ly);ly+=14;}
  g.fillStyle='#5a6b7f';g.fillText('与 p27 包络同源',LX,ly+3);
}

/* ---- p31：31_蛋偏心旋转侧面波.py ----
   k=2,A0=0.5,T=6,b=5/3,f=atan(2/3)；ξ∈[−π/2,π/2]；
   Y_distance=±√(1/(b−ξ·sin f)²−(ξ·cos f)²)，交替正负；
   图1 (ξ·cos(T/ξ), Y_distance·sin(T/ξ)) 偏心椭圆族；图2 侧面波 x=ξ → Y=Y_distance。 */
function drawEggP31(){
  var cv=document.getElementById('cvEgg'); if(!cv||!cv.getContext) return;
  var W=cv.width,H=cv.height,g=cv.getContext('2d');
  g.setTransform(1,0,0,1,0,0); g.clearRect(0,0,W,H);
  var k=2,A0=0.5,T=6,b=5/3,f=Math.atan(2/3),NS=1200;
  var EX=[],EY=[],SX=[],SY=[],mn=1e9,mx=-1e9,smn=1e9,smx=-1e9;
  for(var i=0;i<=NS;i++){
    var xi=-Math.PI/2+Math.PI*i/NS; if(Math.abs(xi)<1e-6)xi=1e-6;
    var den=b-xi*Math.sin(f), inside=1/(den*den)-(xi*Math.cos(f))*(xi*Math.cos(f));
    var YD=(inside>0)?((i%2===0)?1:-1)*Math.sqrt(inside):NaN;
    var ang=T/xi+xi*A0;
    EX.push(xi*Math.cos(ang));EY.push(YD*Math.sin(ang));
    SX.push(xi);SY.push(YD);
    if(isFinite(EX[i])){if(EX[i]<mn)mn=EX[i];if(EY[i]<mn)mn=EY[i];if(EX[i]>mx)mx=EX[i];if(EY[i]>mx)mx=EY[i];}
    if(isFinite(SY[i])){if(SY[i]<smn)smn=SY[i];if(SY[i]>smx)smx=SY[i];}
  }
  var topH=Math.round(H*0.56);
  function drawPanel(X,Y,xmn,xmx,ymn,ymx,x0,y0,w,h,title){
    g.fillStyle='#fbfcfe';g.fillRect(x0,y0,w,h);
    g.strokeStyle='#e2e9f2';g.lineWidth=1;g.strokeRect(x0+.5,y0+.5,w-1,h-1);
    if(!(xmx>xmn)||!(ymx>ymn))return;
    var sc=Math.min((w-16)/(xmx-xmn),(h-20)/(ymx-ymn));
    var cx=x0+w/2-(xmn+xmx)/2*sc, cy=y0+h/2+(ymn+ymx)/2*sc;
    g.strokeStyle='#eef2f7';g.beginPath();g.moveTo(x0,cy);g.lineTo(x0+w,cy);g.stroke();
    g.beginPath();g.moveTo(cx,y0);g.lineTo(cx,y0+h);g.stroke();
    g.beginPath();var started=false;
    for(var j=0;j<X.length;j++){ if(!isFinite(X[j])||!isFinite(Y[j])){started=false;continue;}
      var xx=cx+X[j]*sc, yy=cy-Y[j]*sc;
      if(started)g.lineTo(xx,yy); else{g.moveTo(xx,yy);started=true;} }
    g.strokeStyle='#2f6fb5';g.lineWidth=1.5;g.stroke();
    g.fillStyle='#8794a4';g.font='11px ui-sans-serif,system-ui';g.textAlign='left';g.fillText(title,x0+6,y0+14);
  }
  drawPanel(EX,EY,mn,mx,mn,mx,8,24,W-156,topH-30,'图1 偏心椭圆族 (X,Y)');
  var smm=Math.max(Math.abs(smn),Math.abs(smx),1e-6);
  drawPanel(SX,SY,-Math.PI/2,Math.PI/2,-smm,smm,8,topH+8,W-156,H-topH-16,'图2 侧面波  ξ → Y');
  var LX=W-142,ly=24;g.textAlign='left';
  g.fillStyle='#1b2b40';g.font='600 13px ui-sans-serif,system-ui';g.fillText('31_ 偏心旋转侧面波',LX,ly);ly+=19;
  g.font='11px ui-monospace,Menlo,Consolas,monospace';g.fillStyle='#8794a4';
  g.fillText('k=2 A0=0.5 T=6',LX,ly);ly+=14;
  g.fillText('b=5/3 f=atan(2/3)',LX,ly);ly+=14;
  g.fillText('θ=ξ·A0+T/ξ',LX,ly);ly+=14;
  g.fillText('ξ: −π/2 → π/2',LX,ly);ly+=18;
  g.fillStyle='#2f6fb5';g.fillText('蓝 = 偏心椭圆 / 侧面波',LX,ly);
}

'''
rep('/* 当前视图 → 剖面源（三档一次说清，事件里不再各写一遍三元） */',
    JS + '/* 当前视图 → 剖面源（三档一次说清，事件里不再各写一遍三元） */', 'p144-js')

# ---------- 144.2 按钮组：三档 ----------
_OLD_BTN = '<span class="ebseg" id="eggView"><button type="button" data-v="q" class="on">¼弧对照</button><button type="button" data-v="p22">22_ 外乘</button><button type="button" data-v="p27">27_ 内化</button></span>'
_NEW_BTN = '<span class="ebseg" id="eggView"><button type="button" data-v="q" class="on">¼弧对照</button><button type="button" data-v="p22">22_ 外乘</button><button type="button" data-v="p27">27_ 内化</button><button type="button" data-v="p30">30_ 四组</button><button type="button" data-v="p27q">27_ 螺旋</button><button type="button" data-v="p31">31_ 偏心波</button></span>'
rep(_OLD_BTN, _NEW_BTN, 'p144-btn')

# ---------- 144.3 dispatch ----------
_OLD_DISP = "  if (EGG_VIEW === 'p27'){ drawEggP27(); return; }  /* 27_ 内化 k(t),b(t) */"
_NEW_DISP = """  if (EGG_VIEW === 'p27'){ drawEggP27(); return; }  /* 27_ 内化 k(t),b(t) */
  if (EGG_VIEW === 'p30'){ drawEggP30(); return; }  /* 30_ 四组旋转（补丁144）*/
  if (EGG_VIEW === 'p27q'){ drawEggP27Q(); return; }  /* 27_ 四象限螺旋（补丁144）*/
  if (EGG_VIEW === 'p31'){ drawEggP31(); return; }  /* 31_ 偏心旋转侧面波（补丁144）*/"""
rep(_OLD_DISP, _NEW_DISP, 'p144-dispatch')

# ---------- 144.4 控件显隐（三新档无专属控件，q/p22/p27 全隐藏，靠 eggOnly 类）----------
_OLD_CLS = "        eb.classList.toggle('p27on', EGG_VIEW === 'p27');"
_NEW_CLS = """        eb.classList.toggle('p27on', EGG_VIEW === 'p27');
        /* 补丁144：三新档是固定参数的参数曲线，藏掉所有专属控件与 eggOnly */
        var new3 = (EGG_VIEW === 'p30' || EGG_VIEW === 'p27q' || EGG_VIEW === 'p31');
        eb.classList.toggle('p30on', new3);"""
rep(_OLD_CLS, _NEW_CLS, 'p144-ctlvis')

# ---------- 144.5 CSS：新档也藏 eggOnly ----------
_OLD_CSS = '.eggbox.p22on .eggOnly,.eggbox.p27on .eggOnly{display:none}'
_NEW_CSS = '.eggbox.p22on .eggOnly,.eggbox.p27on .eggOnly,.eggbox.p30on .eggOnly{display:none}'
rep(_OLD_CSS, _NEW_CSS, 'p144-css')

# ---------- 144.6 副标题 ----------
# 不碰原三元（避免括号地狱），在其后追加 if 链覆盖新档文案。
_OLD_SUB = "                : 'x(t),y(t) · 上下盘各一组 b,k'));"
_NEW_SUB = """                : 'x(t),y(t) · 上下盘各一组 b,k'));
      /* 补丁144：三新档副标题（用 if 链覆盖，避免深层三元括号） */
      if (EGG_VIEW === 'p30') sb.textContent = '30_ 四组旋转 · middle + 90°×4';
      else if (EGG_VIEW === 'p27q') sb.textContent = '27_ 四象限螺旋 · (x(t),y(t))';
      else if (EGG_VIEW === 'p31') sb.textContent = '31_ 偏心旋转侧面波 · 椭圆族 + 侧面波';"""
rep(_OLD_SUB, _NEW_SUB, 'p144-sub')

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('patch144 applied, chars=', len(s))
