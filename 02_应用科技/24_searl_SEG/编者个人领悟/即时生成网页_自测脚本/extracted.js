
"use strict";
/* ==================================================================
   一、数学核心：全部是纯函数，不含任何预存数据
   ================================================================== */
function Tn(n){ return n*(n*n-1)/2; }
function canCarry(n,S){ var d=S-Tn(n); return d>=0 && d%n===0; }
function startNo(n,S){ var d=S-Tn(n); return (d>=0 && d%n===0) ? d/n : null; }
function incVal(n,S){ var a=startNo(n,S); return a===null?null:a+1; }
function v2(x){ var v=0; while(x>0 && x%2===0){ x/=2; v++; } return v; }
function oddPart(x){ while(x>0 && x%2===0) x/=2; return x; }
function ordersBrute(S,a,b){
  var out=[],n,t,d;
  for(n=a;n<=b;n++){ t=n*(n*n-1)/2; d=S-t; if(d>=0 && d%n===0) out.push(n); }
  return out;
}
/* 闭式解（定理 4），仅用于自查 */
function ordersClosed(S,a,b){
  var v=v2(S), u=oddPart(S), m0=Math.pow(2,v+1), out=[], n, t, q;
  for(n=a;n<=b;n++){
    t=n*(n*n-1)/2; if(S<t) continue;
    if(n%2===1){ if(S%n===0) out.push(n); }
    else if(n%m0===0){ q=n/m0; if(q%2===1 && u%q===0) out.push(n); }
  }
  return out;
}
/* 全表计数：counts[i] = |N(c+i)| */
function computeCounts(a,b,c,d){
  var rows=d-c+1, counts=new Int32Array(rows), max=0, nz=0, i, n, S, t, k;
  for(i=0;i<rows;i++){
    S=c+i; k=0;
    for(n=a;n<=b;n++){ t=n*(n*n-1)/2; if(S-t>=0 && (S-t)%n===0) k++; }
    counts[i]=k; if(k>max) max=k; if(k>0) nz++;
  }
  return {counts:counts, max:max, nonzero:nz, rows:rows};
}
/* ---- 中国剩余定理（BigInt 精确） ---- */
function gcdB(x,y){ x=x<0n?-x:x; y=y<0n?-y:y; var t; while(y){ t=x%y; x=y; y=t; } return x; }
function invB(a,m){
  a=((a%m)+m)%m;
  var r0=a, r1=m, s0=1n, s1=0n, q, t;
  while(r1!==0n){ q=r0/r1; t=r0-q*r1; r0=r1; r1=t; t=s0-q*s1; s0=s1; s1=t; }
  if(r0!==1n) return null;
  return ((s0%m)+m)%m;
}
function crt(rs,ms){
  var R=0n, M=1n, i, ri, mi, g, diff, m2, ai, t;
  for(i=0;i<ms.length;i++){
    ri=BigInt(rs[i]); mi=BigInt(ms[i]);
    g=gcdB(M,mi);
    diff=(((ri-R)%mi)+mi)%mi;
    if(diff%g!==0n) return null;
    m2=mi/g;
    if(m2===1n) continue;
    ai=invB(M/g,m2); if(ai===null) return null;
    t=(((diff/g)%m2)*ai)%m2;
    R=R+M*t; M=M*m2; R=((R%M)+M)%M;
  }
  return {r:R, M:M};
}
function residue(n){ return (n%2===1) ? 0 : n/2; }

/* ==================================================================
   二、全局状态
   ================================================================== */
var P = {a:3,b:55,c:12,d:80000,e:8,s:12,k:[3,4,5],mode:'eq'};
var TAB = null, ENS = [], AXIS = 'linear', SORT = 'sum', ONLY_SPEC = false;
function $(id){ return document.getElementById(id); }
function fmt(n){ return n.toLocaleString('en-US'); }

function parseParams(){
  function num(id,def,lo,hi){ var v=parseInt($(id).value,10); if(isNaN(v)) v=def;
    return Math.max(lo, Math.min(hi, v)); }
  P.a=num('pa',3,2,300); P.b=num('pb',55,2,400);
  if(P.b<P.a) P.b=P.a;
  P.c=num('pc',12,1,20000000); P.d=num('pd',80000,1,20000000);
  if(P.d<P.c) P.d=P.c;
  P.e=num('pe',8,1,60); P.s=num('ps',12,1,60);
  P.mode = ($('pmode') && $('pmode').value==='ge') ? 'ge' : 'eq';
  var ks=$('pk').value.split(/[,，\s]+/).map(function(x){return parseInt(x,10);})
    .filter(function(x){ return !isNaN(x) && x>=2; });
  ks.sort(function(x,y){return x-y;});
  P.k=ks.filter(function(v,i){ return ks.indexOf(v)===i; });
}
function bind(id,fn){ $(id).addEventListener('input',fn); $(id).addEventListener('change',fn); }

/* ==================================================================
   三、总计算
   ================================================================== */
function recompute(noRebuildEns){
  if(FALLBACK){ /* 降级模式下参数变化需要重绘 */ }
  var t0=performance.now();
  parseParams();
  TAB=computeCounts(P.a,P.b,P.c,P.d);
  buildEnsemble();
  buildHistogram();
  drawMini();
  renderEnsemble();
  updateStat(t0);
  layoutInvalidate();
  if($('foot')) $('foot').textContent='最近一次计算 '+new Date().toLocaleTimeString();
}
function updateStat(t0){
  var ms=(performance.now()-t0).toFixed(1);
  var cells=(P.d-P.c+1)*(P.b-P.a+1);
  $('stat').innerHTML='本次实时计算：<b>'+fmt(cells)+'</b> 个单元格判定 ⟶ 幻方团 <b>'+
    fmt(ENS.length)+'</b> 组 · 预存数据 <b>0 字节</b>（原 xlsm 三表 559,824 个非空单元格 ≈4 MB）· 耗时 <b>'+ms+' ms</b>';
}

/* ==================================================================
   四、① 布局表：WebGL2 片段着色器实时求值
   ================================================================== */
var gl=null, prog=null, uni={}, glOK=false, FALLBACK=false, fbCtx=null;
var view={x0:-0.6,x1:52.4,y0:0,y1:620};

var VS = '#version 300 es\n'+
 'in vec2 p; void main(){ gl_Position = vec4(p,0.0,1.0); }';

var FS = '#version 300 es\n'+
'precision highp float;\n'+
'uniform vec4  uView;\n'+
'uniform vec2  uCanvas;\n'+
'uniform float uSpanX;\n'+
'uniform float uSpanY;\n'+
'uniform vec4  uRange;\n'+
'uniform float uLogMode;\n'+
'uniform vec2  uCellPx;\n'+
'uniform int   uSS;\n'+
'out vec4 outColor;\n'+
'vec3 pal(float t){\n'+
'  t = clamp(t,0.0,1.0);\n'+
'  vec3 c0 = vec3(0.42,0.12,0.62);\n'+
'  vec3 c1 = vec3(0.72,0.15,0.66);\n'+
'  vec3 c2 = vec3(0.94,0.40,0.26);\n'+
'  vec3 c3 = vec3(0.98,0.78,0.24);\n'+
'  if(t < 0.34) return mix(c0,c1,t/0.34);\n'+
'  if(t < 0.67) return mix(c1,c2,(t-0.34)/0.33);\n'+
'  return mix(c2,c3,(t-0.67)/0.33);\n'+
'}\n'+
'float sumOf(float gy){\n'+
'  if(uLogMode > 0.5){\n'+
'    float lo = log(max(uRange.z,1.0));\n'+
'    float hi = log(max(uRange.w,2.0));\n'+
'    return exp(lo + (hi-lo)*(gy/uSpanY));\n'+
'  }\n'+
'  return uRange.z + gy;\n'+
'}\n'+
'void main(){\n'+
'  vec2 px = vec2(gl_FragCoord.x, uCanvas.y - gl_FragCoord.y);\n'+
'  float step = 1.0/float(uSS);\n'+
'  float hit = 0.0;\n'+
'  vec3  acc = vec3(0.0);\n'+
'  float gxa = 0.0, gya = 0.0;\n'+
'  for(int i=0;i<8;i++){\n'+
'    for(int j=0;j<8;j++){\n'+
'      if(i>=uSS || j>=uSS) continue;\n'+
'      vec2 off = (vec2(float(i),float(j)) + 0.5)*step;\n'+
'      float gx = uView.x + ((px.x+off.x)/uCanvas.x)*(uView.y-uView.x);\n'+
'      float gy = uView.z + ((px.y+off.y)/uCanvas.y)*(uView.w-uView.z);\n'+
'      if(i==0 && j==0){ gxa=gx; gya=gy; }\n'+
'      float idx = floor(gx);\n'+
'      if(idx < 0.0 || idx > uSpanX-1.0) continue;\n'+
'      float ord = uRange.x + idx;\n'+
'      float S   = floor(sumOf(gy) + 0.0001);\n'+
'      if(S < uRange.z-0.5 || S > uRange.w+0.5) continue;\n'+
'      float d = S - ord*(ord*ord-1.0)*0.5;\n'+
'      if(d < 0.0) continue;\n'+
'      float q = floor(d/ord + 0.5);\n'+
'      if(abs(d - q*ord) > 0.5) continue;\n'+
'      float t = (ord - uRange.x)/max(uSpanX-1.0,1.0);\n'+
'      acc += pal(t)*(0.62 + 0.38*(1.0 - exp(-q/260.0)));\n'+
'      hit += 1.0;\n'+
'    }\n'+
'  }\n'+
'  vec3 bg  = vec3(0.984,0.984,0.990);\n'+
'  vec3 col = bg;\n'+
'  if(hit > 0.0){\n'+
'    float w = clamp(hit/(float(uSS)*float(uSS)), 0.0, 1.0);\n'+
'    col = mix(bg, acc/hit, 0.22 + 0.78*sqrt(w));\n'+
'  }\n'+
'  if(uCellPx.x > 6.0 && fract(gxa) < 1.4/uCellPx.x) col = mix(col, vec3(0.70,0.70,0.78), 0.5);\n'+
'  if(uCellPx.y > 6.0 && fract(gya) < 1.4/uCellPx.y) col = mix(col, vec3(0.70,0.70,0.78), 0.5);\n'+
'  outColor = vec4(col,1.0);\n'+
'}';

function glInit(){
  var cv=$('gl');
  try{
    gl = cv.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true});
  }catch(e){ gl=null; }
  if(!gl){ enterFallback(); return; }
  try{
    function mk(type,src){
      var s=gl.createShader(type); gl.shaderSource(s,src); gl.compileShader(s);
      if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
      return s;
    }
    prog=gl.createProgram();
    gl.attachShader(prog,mk(gl.VERTEX_SHADER,VS));
    gl.attachShader(prog,mk(gl.FRAGMENT_SHADER,FS));
    gl.linkProgram(prog);
    if(!gl.getProgramParameter(prog,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));
    gl.useProgram(prog);
    var buf=gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER,buf);
    gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
    var loc=gl.getAttribLocation(prog,'p');
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
    ['uView','uCanvas','uSpanX','uSpanY','uRange','uLogMode','uCellPx','uSS']
      .forEach(function(k){ uni[k]=gl.getUniformLocation(prog,k); });
    glOK=true;
  }catch(err){
    console.error('WebGL 着色器编译失败：',err);
    enterFallback();
  }
}
function enterFallback(){
  FALLBACK=true; glOK=false;
  $('glmsg').style.display='block';
  if(gl){
    // 已经创建过 WebGL 上下文：同一张画布无法再取 2D 上下文，必须换一块画布
    var old=$('gl');
    var nc=document.createElement('canvas');
    nc.id='gl';   // 尺寸由 CSS #gl 接管
    old.parentNode.replaceChild(nc,old);
  }
  fbCtx=$('gl').getContext('2d');
}
function canvasPx(){
  var cv=$('gl');
  var dpr=Math.min(window.devicePixelRatio||1,2);
  var w=Math.max(64,Math.round((cv.clientWidth||900)*dpr));
  var h=Math.max(64,Math.round((cv.clientHeight||620)*dpr));
  if(cv.width!==w||cv.height!==h){ cv.width=w; cv.height=h; }
  return {w:w,h:h};
}
function layoutInvalidate(){
  if(glOK) requestAnimationFrame(glDraw);
  else if(FALLBACK) fallbackDraw();
}
function glDraw(){
  if(!glOK) return;
  var d=canvasPx();
  gl.viewport(0,0,d.w,d.h);
  gl.uniform4f(uni.uView, view.x0,view.x1,view.y0,view.y1);
  gl.uniform2f(uni.uCanvas, d.w, d.h);
  gl.uniform1f(uni.uSpanX, P.b-P.a+1);
  gl.uniform1f(uni.uSpanY, P.d-P.c+1);
  gl.uniform4f(uni.uRange, P.a, P.b, P.c, P.d);
  gl.uniform1f(uni.uLogMode, AXIS==='log'?1:0);
  // 单元格在屏幕上的像素尺寸（两轴分开算：列宽 vs 行高）
  var cellW=d.w/Math.max(view.x1-view.x0,1e-9);
  var cellH=d.h/Math.max(view.y1-view.y0,1e-9);
  gl.uniform2f(uni.uCellPx, cellW, cellH);
  // 抗混叠子采样数：按「每像素跨越的单元格数」的较大者决定
  var cppX=1/Math.max(cellW,1e-9), cppY=1/Math.max(cellH,1e-9);
  gl.uniform1i(uni.uSS, Math.max(1, Math.min(8, Math.ceil(Math.max(cppX,cppY)))));
  gl.drawArrays(gl.TRIANGLES,0,3);
}
function fallbackDraw(){
  var cv=$('gl'); if(!fbCtx) return;
  var W=cv.width||900, H=cv.height||620;
  var cols=P.b-P.a+1, rows=P.d-P.c+1;
  var cw=Math.max(1,Math.floor((W-2)/cols));
  var img=fbCtx.createImageData(W,H), d=img.data;
  for(var py=0;py<H;py++){
    var r0=Math.floor(py*rows/H), r1=Math.max(r0+1,Math.floor((py+1)*rows/H));
    for(var x=0;x<cols;x++){
      var n=P.a+x, t=n*(n*n-1)/2, hit=0, r, dd;
      for(r=r0;r<r1;r++){ dd=(P.c+r)-t; if(dd>=0 && dd%n===0) hit++; }
      if(!hit) continue;
      var v=hit/(r1-r0);
      for(var k=0;k<cw;k++){
        var px=x*cw+k+1; if(px>=W) break;
        var o=4*(py*W+px);
        d[o]=122; d[o+1]=40; d[o+2]=162;
        d[o+3]=Math.round(50+205*v);
      }
    }
  }
  fbCtx.putImageData(img,0,0);
}
/* --- 视图定位：横向始终铺满全部阶数列，纵向按线和区间 --- */
function fitSumRange(s0,s1){
  view.x0=-0.35; view.x1=(P.b-P.a+1)-0.15;
  view.y0=Math.max(-0.5,(s0-P.c)); view.y1=Math.min((P.d-P.c+1)+0.5,(s1-P.c));
  if(view.y1-view.y0 < 1) view.y1=view.y0+1;
  layoutInvalidate(); drawMini();
}
function fitAll(){
  view.x0=-0.35; view.x1=(P.b-P.a+1)-0.15;
  view.y0=-0.5;  view.y1=(P.d-P.c+1)+0.5;
  layoutInvalidate(); drawMini();
}
/* --- 交互 --- */
function bindGL(){
  var cv=$('gl');
  cv.addEventListener('wheel',function(e){
    e.preventDefault();
    var r=cv.getBoundingClientRect();
    var mx=(e.clientX-r.left)/r.width, my=(e.clientY-r.top)/r.height;
    var k=Math.exp(-e.deltaY*0.0016);
    var gx=view.x0+mx*(view.x1-view.x0), gy=view.y0+my*(view.y1-view.y0);
    view.x0=gx-(gx-view.x0)/k; view.x1=gx+(view.x1-gx)/k;
    view.y0=gy-(gy-view.y0)/k; view.y1=gy+(view.y1-gy)/k;
    layoutInvalidate(); drawMini();
  },{passive:false});
  var drag=null;
  cv.addEventListener('pointerdown',function(e){
    drag={x:e.clientX,y:e.clientY,vx0:view.x0,vx1:view.x1,vy0:view.y0,vy1:view.y1};
    if(cv.setPointerCapture) cv.setPointerCapture(e.pointerId);
    cv.style.cursor='grabbing';
  });
  cv.addEventListener('pointermove',function(e){
    var r=cv.getBoundingClientRect();
    if(drag){
      var dx=(e.clientX-drag.x)/r.width*(drag.vx1-drag.vx0);
      var dy=(e.clientY-drag.y)/r.height*(drag.vy1-drag.vy0);
      view.x0=drag.vx0-dx; view.x1=drag.vx1-dx;
      view.y0=drag.vy0-dy; view.y1=drag.vy1-dy;
      layoutInvalidate(); drawMini();
    }
    hoverRead(e,r);
  });
  cv.addEventListener('pointerup',function(){ drag=null; cv.style.cursor='crosshair'; });
  cv.addEventListener('pointerleave',function(){ drag=null; $('readout').style.display='none'; });
  cv.addEventListener('pointerenter',function(){ $('readout').style.display=''; });
}
function sumFromViewY(gy){
  if(AXIS==='log'){
    var lo=Math.log(Math.max(P.c,1)), hi=Math.log(Math.max(P.d,2));
    return Math.exp(lo+(hi-lo)*(gy/(P.d-P.c+1)));
  }
  return P.c+gy;
}
function hoverRead(e,r){
  var mx=(e.clientX-r.left)/r.width, my=(e.clientY-r.top)/r.height;
  var gx=view.x0+mx*(view.x1-view.x0), gy=view.y0+my*(view.y1-view.y0);
  var idx=Math.floor(gx);
  if(idx<0||idx>P.b-P.a){ $('readout').innerHTML='（超出阶数范围）'; return; }
  var n=P.a+idx, S=Math.floor(sumFromViewY(gy));
  if(S<P.c||S>P.d){ $('readout').innerHTML='（超出线和范围）'; return; }
  var st=startNo(n,S);
  var cnt=(TAB && S-P.c>=0 && S-P.c<TAB.rows) ? TAB.counts[S-P.c] : 0;
  $('readout').innerHTML='阶数 n = <b>'+n+'</b>　线和 S = <b>'+S+'</b><br>'+
    'T(n) = '+Tn(n)+'　起数 = '+(st===null?'—':st)+'　增量值 = '+(st===null?'—':st+1)+'<br>'+
    (st===null ? '<span style="color:#c0392b">✗ 不可承载</span>'
               : '<span style="color:#1e8449">✓ 可承载</span>')+
    '　该线和共享个数 |N(S)| = <b>'+cnt+'</b>';
}
/* --- 缩略图 --- */
function drawMini(){
  var cv=$('mini'), W=96, H=420, strip=14, gw=W-strip-2;
  cv.width=W; cv.height=H;
  var ctx=cv.getContext('2d');
  var cols=P.b-P.a+1, rows=P.d-P.c+1, rpp=rows/H;
  var img=ctx.createImageData(gw,H), d=img.data, py, x, r, r0, r1, n, t, hit, v, px, o, dd;
  for(py=0;py<H;py++){
    r0=Math.floor(py*rpp); r1=Math.max(r0+1,Math.floor((py+1)*rpp));
    for(x=0;x<cols;x++){
      n=P.a+x; t=n*(n*n-1)/2; hit=0;
      for(r=r0;r<r1;r++){ dd=(P.c+r)-t; if(dd>=0 && dd%n===0) hit++; }
      if(!hit) continue;
      v=hit/(r1-r0);
      px=Math.min(gw-1, Math.round(x*gw/cols));
      o=4*(py*gw+px);
      d[o]=122; d[o+1]=40; d[o+2]=162; d[o+3]=Math.round(40+215*v);
    }
  }
  ctx.putImageData(img,0,0);
  if(TAB){
    var mx=Math.max(TAB.max,1);
    for(py=0;py<H;py++){
      var i=Math.min(TAB.rows-1, Math.floor(py*rpp));
      v=TAB.counts[i]/mx; if(!v) continue;
      ctx.fillStyle='rgba(200,60,40,'+(0.15+0.85*v)+')';
      ctx.fillRect(gw+2, py, Math.max(1,Math.round((strip-3)*v)), 1);
    }
  }
  var x0=view.x0/cols*gw, x1=view.x1/cols*gw, y0, y1;
  if(AXIS==='log'){
    var lo=Math.log(Math.max(P.c,1)), hi=Math.log(Math.max(P.d,2));
    function f(vy){ var S=P.c+Math.max(0,vy); return (Math.log(Math.max(S,P.c))-lo)/(hi-lo)*H; }
    y0=f(view.y0); y1=f(view.y1);
  } else { y0=view.y0/rows*H; y1=view.y1/rows*H; }
  ctx.strokeStyle='#7a1fa2'; ctx.lineWidth=1.5;
  ctx.strokeRect(Math.max(0,x0), Math.max(0,y0),
                 Math.max(1,Math.min(gw,x1)-Math.max(0,x0)),
                 Math.max(1,Math.min(H,y1)-Math.max(0,y0)));
}
function miniJump(e){
  var cv=$('mini'), r=cv.getBoundingClientRect();
  var mx=(e.clientX-r.left)/r.width, my=(e.clientY-r.top)/r.height;
  var W=96, gw=W-16, rows=P.d-P.c+1;
  var gx=mx*W/gw*(P.b-P.a+1), gy;
  if(AXIS==='log'){
    var lo=Math.log(Math.max(P.c,1)), hi=Math.log(Math.max(P.d,2));
    gy=Math.exp(lo+my*(hi-lo))-P.c;
  } else gy=my*rows;
  var dx=(view.x1-view.x0)/2, dy=(view.y1-view.y0)/2;
  view.x0=gx-dx; view.x1=gx+dx; view.y0=gy-dy; view.y1=gy+dy;
  layoutInvalidate(); drawMini();
}

/* ==================================================================
   五、② 幻方团呈现
   ================================================================== */
function buildEnsemble(){
  var out=[], kSet=P.k, i, S, ords, odd, keep, j;
  for(i=0;i<TAB.rows;i++){
    var c=TAB.counts[i];
    if(P.mode==='eq' ? (c!==P.e) : (c<P.e)) continue;
    S=P.c+i;
    ords=ordersBrute(S,P.a,P.b);
    odd=0; for(j=0;j<ords.length;j++) if(ords[j]%2===1) odd++;
    if(ONLY_SPEC && kSet.length){
      keep=true;
      for(j=0;j<kSet.length;j++) if(ords.indexOf(kSet[j])<0){ keep=false; break; }
      if(!keep) continue;
    }
    out.push({S:S, orders:ords, cnt:TAB.counts[i], odd:odd, ratio:odd/ords.length});
  }
  out.sort(function(x,y){
    if(SORT==='count') return (y.cnt-x.cnt)||(x.S-y.S);
    if(SORT==='ratio') return (y.ratio-x.ratio)||(x.S-y.S);
    return x.S-y.S;
  });
  ENS=out;
}
function ensK(){ return Math.max(P.e,4); }
function ensColHtml(){
  var K=ensK(), w=[64,96], i;
  for(i=0;i<K;i++) w.push(56);
  w.push(76,72);
  return w.map(function(x){ return '<col style="width:'+x+'px">'; }).join('');
}
function renderEnsemble(){
  var K=ensK(), h='<th class="l">序数</th><th class="l">幻和 S</th>', i;
  for(i=1;i<=K;i++) h+='<th>阶数 '+i+'</th>';
  h+='<th>奇数阶个数</th><th>奇总比</th>';
  $('ensHeadRow').innerHTML=h;
  $('cgHead').innerHTML=ensColHtml();
  $('ensPhantom').style.height=(ENS.length*26)+'px';
  $('ensInfo').textContent='共 '+fmt(ENS.length)+' 组'+
    (ONLY_SPEC && P.k.length ? '（已限定包含 {'+P.k.join(',')+'}）' : '');
  paintRows();
}
function paintRows(){
  var sc=$('ensScroll'), host=$('ensRows'), K=ensK(), rowH=26;
  var first=Math.max(0,Math.floor(sc.scrollTop/rowH)-3);
  var vis=Math.ceil((sc.clientHeight||560)/rowH)+6;
  var last=Math.min(ENS.length, first+vis);
  var html='', i, j, e, cells;
  for(i=first;i<last;i++){
    e=ENS[i]; cells=[];
    for(j=0;j<K;j++) cells.push(e.orders[j]!==undefined ? e.orders[j] : '');
    html+='<tr><td class="l">'+(i+1)+'</td><td class="l"><b>'+e.S+'</b></td>'+
      cells.map(function(c){ return '<td>'+c+'</td>'; }).join('')+
      '<td>'+e.odd+'</td><td>'+e.ratio.toFixed(3)+'</td></tr>';
  }
  host.style.transform='translateY('+(first*rowH)+'px)';
  host.innerHTML='<table><colgroup>'+ensColHtml()+'</colgroup><tbody>'+html+'</tbody></table>';
}
function ensCsv(){
  var K=ensK(), lines=[], hd=['序数','幻和'], i, j;
  for(i=1;i<=K;i++) hd.push('阶数'+i);
  hd.push('奇数阶个数','奇总比');
  lines.push(hd.join(','));
  for(i=0;i<ENS.length;i++){
    var r=[i+1, ENS[i].S];
    for(j=0;j<K;j++) r.push(ENS[i].orders[j]||'');
    r.push(ENS[i].odd, ENS[i].ratio.toFixed(4));
    lines.push(r.join(','));
  }
  var blob=new Blob(['\ufeff'+lines.join('\r\n')],{type:'text/csv;charset=utf-8'});
  var a=document.createElement('a');
  a.href=URL.createObjectURL(blob);
  a.download='幻方团呈现_a'+P.a+'-'+P.b+'_c'+P.c+'-'+P.d+'_e'+P.e+'.csv';
  document.body.appendChild(a); a.click(); document.body.removeChild(a);
}

/* ==================================================================
   六、③ 筛选 / 统计
   ================================================================== */
function buildHistogram(){
  var cv=$('hist'), ctx=cv.getContext('2d');
  var W=1960, H=430;
  cv.width=W; cv.height=H;
  ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H);
  if(!TAB) return;
  var bins=new Array(TAB.max+1); bins[0]=TAB.rows-TAB.nonzero;
  var b;
  for(b=1;b<=TAB.max;b++) bins[b]=0;
  var i;
  for(i=0;i<TAB.rows;i++){ var c=TAB.counts[i]; if(c>0) bins[c]++; }
  var mx=1;
  for(b=1;b<bins.length;b++) if(bins[b]>mx) mx=bins[b];
  var padL=84, padR=30, padT=30, padB=72;
  var nB=bins.length-1;
  var bw=(W-padL-padR)/nB;
  ctx.strokeStyle='#e3e6ea'; ctx.lineWidth=1;
  var g;
  for(g=0;g<=5;g++){
    var y=padT+(H-padT-padB)*g/5;
    ctx.beginPath(); ctx.moveTo(padL,y); ctx.lineTo(W-padR,y); ctx.stroke();
    ctx.fillStyle='#5b6470'; ctx.textAlign='right'; ctx.font='12.5px Consolas,monospace';
    ctx.fillText(Math.round(mx*(1-g/5)).toLocaleString(), padL-8, y+4);
  }
  for(b=1;b<=nB;b++){
    var hgt=(H-padT-padB)*(bins[b]/mx);
    var x=padL+(b-1)*bw, yy=H-padB-hgt;
    ctx.fillStyle = (b===P.e) ? '#c0392b' : '#7a1fa2';
    ctx.fillRect(x+Math.max(1,bw*0.12), yy, Math.max(1,bw*0.76), hgt);
    if(bins[b]>0 && bw>17){
      ctx.fillStyle='#333'; ctx.textAlign='center'; ctx.font='11.5px Consolas,monospace';
      ctx.fillText(bins[b].toLocaleString(), x+bw/2, yy-5);
    }
  }
  ctx.fillStyle='#1c1f23'; ctx.textAlign='center'; ctx.font='13.5px sans-serif';
  ctx.fillText('共享个数 |N(S)|', (W+padL)/2, H-30);
  ctx.font='12px Consolas,monospace'; ctx.fillStyle='#5b6470';
  for(b=1;b<=nB;b++) ctx.fillText(b, padL+(b-0.5)*bw, H-padB+18);
  ctx.fillStyle='#c0392b'; ctx.textAlign='left'; ctx.font='12.5px sans-serif';
  ctx.fillText('红柱 = 当前门槛：|N(S)| '+((P.mode==='eq')?'= ':'≥ ')+P.e+
    '　(横轴从 1 开始；0 共享的线和有 '+fmt(TAB.rows-TAB.nonzero)+' 个)', padL, padT-10);

  var kv=$('filterKv');
  kv.innerHTML=
    '<div>线和区间'+P.c+' – '+P.d+'<b>'+fmt(TAB.rows)+'</b>个</div>'+
    '<div>至少共享 1 阶<b>'+fmt(TAB.nonzero)+'</b>个</div>'+
    '<div>门槛 '+(P.mode==='eq'?'|N(S)| = ':'|N(S)| ≥ ')+P.e+'<b>'+fmt(ENS.length)+'</b>组</div>'+
    '<div>最大共享个数<b>'+TAB.max+'</b></div>'+
    '<div>零共享的线和<b>'+fmt(TAB.rows-TAB.nonzero)+'</b>个</div>'+
    '<div>数据来源<b>实时计算</b></div>';

  cv._bins=bins; cv._padL=padL; cv._bw=bw; cv._H=H; cv._W=W;
  cv.onclick=function(ev){
    var r=cv.getBoundingClientRect();
    var x=(ev.clientX-r.left)/r.width*W;
    var bb=Math.floor((x-cv._padL)/cv._bw)+1;
    if(bb<1||bb>bins.length-1) return;
    for(var i2=0;i2<TAB.rows;i2++){
      if(TAB.counts[i2]===bb){ $('qS').value=P.c+i2; doQuery(); break; }
    }
  };
}
function doQuery(){
  var S=parseInt($('qS').value,10);
  if(isNaN(S)){ $('qOut').innerHTML='<div class="warnbox">请输入整数</div>'; return; }
  var brute=ordersBrute(S,P.a,P.b), closed=ordersClosed(S,P.a,P.b);
  var same=(brute.length===closed.length);
  if(same) for(var i=0;i<brute.length;i++) if(brute[i]!==closed[i]) same=false;
  var v=v2(S), u=oddPart(S), rows='', n;
  for(i=0;i<brute.length;i++){
    n=brute[i];
    rows+='<tr><td>'+n+'</td><td>'+(n%2?'奇':'偶')+'</td><td>'+Tn(n)+'</td><td>'+(S-Tn(n))+
      '</td><td><b>'+startNo(n,S)+'</b></td><td>'+(startNo(n,S)+1)+'</td><td>'+
      (n%2 ? ('S mod n = '+(S%n)) : ('(S−n/2) mod n = '+(((S-n/2)%n+n)%n)))+'</td></tr>';
  }
  var kHit2=false;
  if(P.k.length){ kHit2=true; for(i=0;i<P.k.length;i++) if(brute.indexOf(P.k[i])<0){ kHit2=false; break; } }
  $('qOut').innerHTML=
    '<div class="card"><b>S = '+S+'</b>　分解：'+S+' = 2^'+v+' × '+u+'　（v₂ = '+v+'）<br>'+
    'N(S) 共 <b>'+brute.length+'</b> 个阶数：'+
    (brute.length? brute.map(function(x){ return '<span class="chip">'+x+'</span>'; }).join('') : '<i>空集</i>')+
    '<br>闭式解自查：'+(same ? '<span style="color:#1e8449">✓ 与暴力枚举逐位一致</span>'
                            : '<span style="color:#c0392b">✗ 不一致</span>')+
    (P.k.length ? '<br>是否包含指定阶数 {'+P.k.join(',')+'}：'+
      (kHit2 ? '<b style="color:#1e8449">是</b>' : '<b style="color:#c0392b">否</b>') : '')+
    '</div>'+
    '<table><thead><tr><th>阶数 n</th><th>奇偶</th><th>T(n)</th><th>S−T(n)</th>'+
    '<th>起数 a</th><th>增量值 a+1</th><th>同余检验</th></tr></thead><tbody>'+
    (rows||'<tr><td colspan="7">该 S 不能被区间内任何阶数承载</td></tr>')+
    '</tbody></table>';
}
function doSet(){
  var arr=$('qSet').value.split(/[,，\s]+/).map(function(x){ return parseInt(x,10); })
    .filter(function(x){ return !isNaN(x) && x>=2; });
  var uniq=arr.filter(function(v,i){ return arr.indexOf(v)===i; });
  if(uniq.length<2){ $('setOut').innerHTML='<div class="warnbox">至少输入 2 个阶数</div>'; return; }
  uniq.sort(function(x,y){ return x-y; });
  var rs=uniq.map(residue), ms=uniq.slice(), sol=crt(rs,ms);
  var v2s=Array.from(new Set(uniq.filter(function(n){ return n%2===0; })
                .map(function(n){ return v2(n); })));
  var html='<div class="card">输入阶数：'+
    uniq.map(function(n){ return '<span class="chip">'+n+'</span>'; }).join('')+'<br>'+
    '每条同余式：'+uniq.map(function(n,i){ return 'S ≡ '+rs[i]+' (mod '+n+')'; }).join('　　')+'<br>'+
    '偶数阶的 v₂ 取值集合：'+(v2s.length? v2s.join(', ') : '（无偶数阶）')+
    '　⟶ 定理 3 判据：'+(v2s.length<=1
      ? '<b style="color:#1e8449">通过</b>' : '<b style="color:#c0392b">不通过</b>')+'</div>';
  if(!sol){
    html+='<div class="warnbox"><b>✗ 不能共享同一条线</b>　这组同余式<b>无解</b>。<br>'+
      (v2s.length>1 ? '偶数阶的 v₂ 有 '+v2s.length+' 种取值（'+v2s.join(' / ')+'），无法同时满足。'
                    : '奇数阶之间也出现了无法调和的整除冲突。')+'</div>';
  }else{
    var lo=BigInt(Math.max.apply(null, uniq.map(Tn)));
    var S=sol.r;
    if(S<lo){ S = S + ((lo-S+sol.M-1n)/sol.M)*sol.M; }
    var inRange='';
    var cntIn=0;
    if(sol.M<=BigInt(20000000)){
      // 统计 [c,d] 内的个数
      var cB=BigInt(P.c), dB=BigInt(P.d);
      var start=S; if(start<cB) start = start + ((cB-start+sol.M-1n)/sol.M)*sol.M;
      if(start<=dB) cntIn=Number((dB-start)/sol.M)+1;
      var sample=[];
      for(var k=0;k<3 && start+BigInt(k)*sol.M<=dB;k++){
        var sv=start+BigInt(k)*sol.M;
        if(sv<=BigInt(Number.MAX_SAFE_INTEGER)) sample.push(Number(sv));
      }
      inRange='<br>在当前区间 ['+P.c+', '+P.d+'] 内共有 <b>'+fmt(cntIn)+'</b> 个这样的线和';
      if(sample.length) inRange+='；最小几个：'+sample.map(function(x){ return '<span class="chip">'+x+'</span>'; }).join('');
    }
    html+='<div class="okbox"><b>✓ 可以共享同一条线</b><br>'+
      '同余组有解：<b>S ≡ '+sol.r+' (mod '+sol.M+')</b>'+
      (sol.M<1000000000n? '　（模数 = lcm('+uniq.join(',')+') = '+sol.M+'）' : '　（模数 = lcm 联合，值极大）')+'<br>'+
      '最小可行线和（≥ max T(n) = '+Math.max.apply(null,uniq.map(Tn))+'）：<b>S = '+S+'</b>'+inRange+'</div>';
    // 抽一个落在区间内的 S 做实证
    var probe=null, k2;
    for(k2=0;k2<400;k2++){
      var cand=S+BigInt(k2)*sol.M;
      if(cand>=BigInt(P.c) && cand<=BigInt(P.d) && cand<BigInt(Number.MAX_SAFE_INTEGER)){ probe=Number(cand); break; }
    }
    if(probe!==null){
      var got=ordersBrute(probe,P.a,P.b), miss=[];
      for(k2=0;k2<uniq.length;k2++) if(got.indexOf(uniq[k2])<0) miss.push(uniq[k2]);
      html+='<div class="card">实证：取 <b>S = '+probe+'</b> 实际枚举 —— '+
        'N(S) = '+(got.map(function(x){ return '<span class="chip">'+x+'</span>'; }).join('')||'<i>空</i>')+
        '<br>输入的 '+uniq.length+' 个阶数'+(miss.length? '<b style="color:#c0392b">缺 '+miss.join(',')+'</b>'
          : '<b style="color:#1e8449"> 全部命中</b>')+'</div>';
    }
  }
  $('setOut').innerHTML=html;
}
function doCross(){
  var t0=performance.now(), bad=0, firstBad=null, i;
  for(i=0;i<TAB.rows;i++){
    var S=P.c+i;
    var a=ordersBrute(S,P.a,P.b), b=ordersClosed(S,P.a,P.b);
    var ok=(a.length===b.length);
    if(ok) for(var j=0;j<a.length;j++) if(a[j]!==b[j]){ ok=false; break; }
    if(!ok){ bad++; if(!firstBad) firstBad=S; }
  }
  var ms=(performance.now()-t0).toFixed(0);
  $('crossOut').innerHTML='区间内 '+fmt(TAB.rows)+' 个幻和全量对撞：'+
    (bad===0 ? '<b style="color:#1e8449">0 处不一致 ✓</b>'
             : '<b style="color:#c0392b">'+bad+' 处不一致，首个 S='+firstBad+'</b>')+
    '　耗时 '+ms+' ms';
}

/* ==================================================================
   七、⑤ 等差 k 项（SEG / IGV）—— 即时枚举，零预存
   ------------------------------------------------------------------
   规则（由原 xls 的「等差数列列举 / 8万以内 / 3与4阶设计seg / 3和6阶设计igv」
        四张表逐位反推并全量核验）：
     候选池 = { S ∈ [c,d] : |N(S)| = k 且 N(S) ⊇ 必含阶数集 }
     等差链 = x, x+d, x+2d, …, x+(t−1)d，链上每一项都落在池内
              （t = 用户设定的「项数」，默认 3；t=3 即原表口径）
     行序   = 第 2 项升序 → 第 1 项降序（与 igv.csv / seg.csv 100% 一致；
              该规则对任意 t 均按同一语义推广）
   实测（t=3）：a=3,b=55,c=12,d=80000,k=8
     · 必含 {3,6} → 池 719 个（= 原表「共719」）；公差限 [4000,4500] → 243 组
     · 必含 {3,4} → 池 465 个（= 原表「最大数 465」）            → 5439 组
   项数 t 只是把「检查 1 个后继点」换成「检查 t−1 个后继点」，
   池的定义、行序的定义都不动 —— 故 t=3 的输出与改造前逐位相同。
   ================================================================== */
/* AP-CORE-BEGIN */
var AP = {a:3,b:55,c:12,d:80000,k:8,terms:3,need:[3,6],dlo:4000,dhi:4500};
var APMAXROWS = 200000;              /* 结果行数保护上限 */
var apOrdCache = new Map();
function gcdN(x,y){ while(y){ var t=x%y; x=y; y=t; } return x; }
function gcdArr(v){ var g=v[0], i; for(i=1;i<v.length;i++) g=gcdN(g,v[i]); return g; }
function apOrders(S){
  var v=apOrdCache.get(S); if(v) return v;
  var r=[],n,t;
  for(n=AP.a;n<=AP.b;n++){ t=n*(n*n-1)/2; if(S>=t && (S-t)%n===0) r.push(n); }
  apOrdCache.set(S,r); return r;
}
function apBuildPool(){
  var A=AP.a,B=AP.b,C=AP.c,D=AP.d,K=AP.k,need={},i;
  for(i=0;i<AP.need.length;i++) need[AP.need[i]]=1;
  var needN=AP.need.length, pool=[], S,n,t,cnt,hit;
  for(S=C;S<=D;S++){
    cnt=0; hit=0;
    for(n=A;n<=B;n++){ t=n*(n*n-1)/2; if(S>=t && (S-t)%n===0){ cnt++; if(need[n]===1) hit++; } }
    if(hit!==needN) continue;
    if(K>0 && cnt!==K) continue;
    pool.push(S);
  }
  apOrdCache = new Map();
  return pool;
}
/* 枚举 t 项等差链。返回 [t1, t2, …, tt, d]，d 压在最后一位 */
function apEnumerate(pool){
  var set=new Set(pool), out=[], i, j, m, k=AP.terms,
      dlo=AP.dlo, dhi=AP.dhi, second, first, d, cur, chain, ok;
  if(k<2) k=2;
  for(i=0;i<pool.length;i++){
    second=pool[i];                       /* 第 2 项升序 = 原表行序 */
    for(j=i-1;j>=0;j--){                  /* 第 1 项降序 = 原表行序 */
      first=pool[j]; d=second-first;
      if(dlo!==null && d<dlo) continue;   /* j 递减 ⇒ d 递增，故可 continue / break */
      if(dhi!==null && d>dhi) break;
      chain=[first,second]; cur=second; ok=true;
      for(m=2;m<k;m++){                   /* t=3 时此循环正好跑 1 次，与旧版等价 */
        cur+=d;
        if(!set.has(cur)){ ok=false; break; }
        chain.push(cur);
      }
      if(ok){ chain.push(d); out.push(chain); }
      if(out.length>=APMAXROWS) return out;
    }
  }
  return out;
}
/* AP-CORE-END */

var APOOL=[], APROWS=[], APSORT='orig', APREFCNT=0, APMINW=1118;

function apNum(id,def,lo,hi){
  var v=parseInt($(id).value,10); if(isNaN(v)) v=def; return Math.max(lo,Math.min(hi,v));
}
function apRead(){
  AP.a=apNum('aa',3,2,300);   AP.b=apNum('ab',55,2,400); if(AP.b<AP.a) AP.b=AP.a;
  AP.c=apNum('ac',12,1,20000000); AP.d=apNum('ad',80000,1,20000000); if(AP.d<AP.c) AP.d=AP.c;
  AP.k=apNum('ak',8,0,80);
  AP.terms=apNum('aterms',3,2,12);
  AP.need=$('aneed').value.split(/[,，\s]+/).map(function(x){ return parseInt(x,10); })
        .filter(function(x){ return !isNaN(x) && x>=2; });
  var lo=parseInt($('adlo').value,10), hi=parseInt($('adhi').value,10);
  AP.dlo=isNaN(lo)?null:lo; AP.dhi=isNaN(hi)?null:hi;
  if(AP.dlo!==null && AP.dhi!==null && AP.dhi<AP.dlo){ var t=AP.dlo; AP.dlo=AP.dhi; AP.dhi=t; }
}
/* t 项的 N() 交集 */
function apShare(v){
  var o=apOrders(v[0]), out=[], i, j, ok;
  for(i=0;i<o.length;i++){
    ok=true;
    for(j=1;j<v.length;j++){ if(apOrders(v[j]).indexOf(o[i])<0){ ok=false; break; } }
    if(ok) out.push(o[i]);
  }
  return out;
}
function apRun(){
  apRead();
  var t0=performance.now(), warn='';
  APOOL=apBuildPool();
  if(APOOL.length>6000){
    APROWS=[];
    warn='<div class="warnbox inline">候选池 <b>'+fmt(APOOL.length)+'</b> 个，枚举量约 '+
      fmt(Math.round(APOOL.length*APOOL.length/2))+' 次，已跳过以免卡死。请收紧「幻方团规模 k」或「线和范围」。</div>';
  }else{
    var raw=apEnumerate(APOOL), i, j, r, v, d, g;
    APROWS=[];
    for(i=0;i<raw.length;i++){
      r=raw[i]; d=r[r.length-1]; v=r.slice(0,r.length-1);
      g=gcdArr(v);
      APROWS.push({v:v, d:d, g:g,
        deg:v.map(function(q){ return q/g; }),
        m9:v.map(function(q){ return q%9; }),
        dm9:d%9, dm12:d%12, share:apShare(v)});
    }
    if(raw.length>=APMAXROWS){
      warn='<div class="warnbox inline">结果已达上限 <b>'+fmt(APMAXROWS)+'</b> 组，仅保留前 '+fmt(APMAXROWS)+
        ' 组显示。请加「公差下限/上限」或收紧「线和范围」（当前 t = '+AP.terms+'，t 越小结果越多）。</div>';
    }
  }
  apSortRows();
  apShowKv(t0,warn);
  apRender();
}
function apSortRows(){
  if(APSORT==='d')      APROWS.sort(function(p,q){ return (p.d-q.d)||(p.v[0]-q.v[0]); });
  else if(APSORT==='g') APROWS.sort(function(p,q){ return (q.g-p.g)||(p.v[0]-q.v[0]); });
}
function apShowKv(t0,warn){
  var ms=(performance.now()-t0).toFixed(1), i, ds={}, maxShare=0, maxRow=null, t=AP.terms;
  for(i=0;i<APROWS.length;i++){
    ds[APROWS[i].d]=1;
    if(APROWS[i].share.length>maxShare){ maxShare=APROWS[i].share.length; maxRow=APROWS[i]; }
  }
  var dk=Object.keys(ds).map(Number), oddOnly=true, evenOnly=true;
  for(i=0;i<APROWS.length;i++){
    if(APROWS[i].v[0]%2===0) oddOnly=false; else evenOnly=false;
  }
  function card(t2,v){ return '<div>'+t2+'<b>'+v+'</b></div>'; }
  $('apKv').innerHTML=
    card('候选池 |L|', fmt(APOOL.length))+
    card('项数 t', fmt(t))+
    card('等差组数', fmt(APROWS.length))+
    card('公差种类', fmt(dk.length))+
    card('公差范围', dk.length? (Math.min.apply(null,dk)+' ~ '+Math.max.apply(null,dk)) : '—')+
    card('最大共享阶数', maxRow? (maxShare+' 个') : '—')+
    card('首项奇偶性', APROWS.length? (oddOnly?'全为奇数（含6阶的必然）':(evenOnly?'全为偶数（含4阶的必然）':'混合')) : '—')+
    card('实时计算', fmt((AP.d-AP.c+1)*(AP.b-AP.a+1))+' 次判定 / '+ms+' ms');
  $('apInfo').textContent='池 '+fmt(APOOL.length)+' 个 · '+t+' 项命中 '+fmt(APROWS.length)+' 组';
  if(warn) $('apCmp').innerHTML=warn;
  else if(APREFCNT===0) $('apCmp').innerHTML='';
}
/* 列定义随项数 t 动态生成 */
function apCols(){
  var t=AP.terms, C=[['序号',58]], i;
  var w = t<=4 ? 100 : (t<=6 ? 88 : 78);
  for(i=1;i<=t;i++) C.push(['第'+i+'环质量', w]);
  C.push(['公差',78],['最大公约数',92],
         ['最简比 (÷g)', Math.max(152, t*38)],
         ['各项 mod 9', Math.max(122, t*28)],
         ['公差 mod 9/12',106],
         ['共享阶数 ∩N',210]);
  return C;
}
function apRender(){
  var C=apCols(), i, h='', tot=0;
  for(i=0;i<C.length;i++){ h+='<th'+(i===0?' class="l"':'')+'>'+C[i][0]+'</th>'; tot+=C[i][1]; }
  $('apHeadRow').innerHTML=h;
  $('apCg').innerHTML=C.map(function(c){ return '<col style="width:'+c[1]+'px">'; }).join('');
  APMINW=tot;                              /* 表头与表体取同一最小宽度，保证列对齐 */
  $('apHead').style.minWidth=tot+'px';
  $('apPhantom').style.height=(APROWS.length*26)+'px';
  apPaintRows();
}
function apPaintRows(){
  var sc=$('apScroll'), host=$('apRows'), rowH=26;
  if(!sc||!host) return;
  var first=Math.max(0,Math.floor(sc.scrollTop/rowH)-3);
  var vis=Math.ceil((sc.clientHeight||520)/rowH)+6;
  var last=Math.min(APROWS.length, first+vis);
  var html='', i, j, e, cells;
  for(i=first;i<last;i++){
    e=APROWS[i]; cells='';
    for(j=0;j<e.v.length;j++) cells+='<td><b>'+e.v[j]+'</b></td>';
    html+='<tr><td class="l">'+(i+1)+'</td>'+cells+
      '<td>'+e.d+'</td><td>'+e.g+'</td>'+
      '<td>'+e.deg.join(' : ')+'</td>'+
      '<td>'+e.m9.join(' · ')+'</td>'+
      '<td>'+e.dm9+' / '+e.dm12+'</td>'+
      '<td class="l share">'+e.share.join(' · ')+'</td></tr>';
  }
  host.style.transform='translateY('+(first*rowH)+'px)';
  host.innerHTML='<table style="min-width:'+APMINW+'px"><colgroup>'+$('apCg').innerHTML+
    '</colgroup><tbody>'+html+'</tbody></table>';
}
function apCsv(){
  if(!APROWS.length){ alert('先生成结果'); return; }
  var t=AP.terms, hd=[], i, j, e, row;
  for(i=1;i<=t;i++) hd.push('第'+i+'环质量');
  hd.push('公差','最大公约数');
  for(i=1;i<=t;i++) hd.push('最简比'+i);
  for(i=1;i<=t;i++) hd.push('mod9_'+i);
  hd.push('公差mod9','公差mod12','共享阶数','序数');
  var lines=[hd.join(',')];
  for(i=0;i<APROWS.length;i++){
    e=APROWS[i];
    row=e.v.slice();
    row.push(e.d, e.g);
    for(j=0;j<e.deg.length;j++) row.push(e.deg[j]);
    for(j=0;j<e.m9.length;j++)  row.push(e.m9[j]);
    row.push(e.dm9, e.dm12, '"'+e.share.join(' ')+'"', i+1);
    lines.push(row.join(','));
  }
  var blob=new Blob(['\ufeff'+lines.join('\r\n')],{type:'text/csv;charset=utf-8'});
  var a=document.createElement('a');
  a.href=URL.createObjectURL(blob);
  a.download='等差'+t+'项_需含'+AP.need.join('-')+'_k'+AP.k+'_S'+AP.c+'-'+AP.d+
    (AP.dlo!==null||AP.dhi!==null?('_d'+(AP.dlo===null?'0':AP.dlo)+'-'+(AP.dhi===null?'∞':AP.dhi)):'')+'.csv';
  document.body.appendChild(a); a.click(); document.body.removeChild(a);
}
function apCompare(rows){
  if(AP.terms!==3){
    $('apCmp').innerHTML='<div class="warnbox inline">原表 <span class="mono">igv.csv</span> / '+
      '<span class="mono">seg.csv</span> 都是<b>三项</b>等差数列；当前项数 <b>t = '+AP.terms+
      '</b>，组数与行结构都不同，无法逐行对照。把「项数 t」改回 3 即可核对覆盖率。</div>';
    APREFCNT=rows.length;
    return;
  }
  var key=function(x,y,z){ return x+'|'+y+'|'+z; };
  var mine={}, i, hit=0, miss=[];
  for(i=0;i<APROWS.length;i++) mine[key(APROWS[i].v[0],APROWS[i].v[1],APROWS[i].v[2])]=1;
  for(i=0;i<rows.length;i++){
    if(mine[key(rows[i][0],rows[i][1],rows[i][2])]) hit++;
    else if(miss.length<15) miss.push(rows[i]);
  }
  APREFCNT=rows.length;
  var cov=rows.length? (100*hit/rows.length).toFixed(2) : '0';
  var ok = hit===rows.length;
  $('apCmp').innerHTML='<div class="'+(ok?'okbox':'warnbox')+'" style="margin-top:10px">'+
    '<b>与原表对照</b>：载入 <b>'+fmt(rows.length)+'</b> 行；其中 <b>'+fmt(hit)+
    '</b> 行落在本页产出内（覆盖率 <b>'+cov+'%</b>）；本页产出共 <b>'+fmt(APROWS.length)+
    '</b> 组'+(ok?' —— <b>原表每一行都能被本页算出来</b>，本页多出的部分是对该枚举的补全。':
    ('；有 '+fmt(rows.length-hit)+' 行本页未产出，前几个：'+
      miss.map(function(t){ return t[0]+'/'+t[1]+'/'+t[2]; }).join('、')))+
    '. 注意：原表 <span class="mono">igv.csv</span> 的公差被限制在 4000–4500，且第 1 项只做到 ≈3 万，'+
    '故只留下 86 组；<span class="mono">seg.csv</span> 则是 5319 / 5439。</div>';
}
function apLoadCsv(file){
  var fr=new FileReader();
  fr.onload=function(){
    var buf=fr.result, txt, e='';
    try{ txt=new TextDecoder('gbk').decode(buf); }catch(err){ txt=new TextDecoder('utf-8').decode(buf); }
    var lines=txt.split(/\r?\n/), out=[], i, p;
    for(i=0;i<lines.length;i++){
      if(!lines[i].trim()) continue;
      p=lines[i].split(',');
      if(p.length<3) continue;
      var x=parseInt(p[0],10), y=parseInt(p[1],10), z=parseInt(p[2],10);
      if(isNaN(x)||isNaN(y)||isNaN(z)){ e=lines[i]; continue; }   /* 跳过表头 */
      out.push([x,y,z,isNaN(parseInt(p[3],10))?y-x:parseInt(p[3],10)]);
    }
    if(!out.length){ $('apCmp').innerHTML='<div class="warnbox inline">没有解析到任何数据行。</div>'; return; }
    apCompare(out);
    $('apInfo').textContent='池 '+fmt(APOOL.length)+' 个 · 命中 '+fmt(APROWS.length)+
      ' 组 · 已对照 '+fmt(out.length)+' 行';
  };
  fr.readAsArrayBuffer(file);
}
function apPreset(kind){
  $('aa').value=3; $('ab').value=55; $('ac').value=12; $('ad').value=80000; $('ak').value=8;
  $('aterms').value=3;
  if(kind==='igv'){ $('aneed').value='3,6'; $('adlo').value=4000; $('adhi').value=4500; }
  if(kind==='seg'){ $('aneed').value='3,4'; $('adlo').value='';   $('adhi').value='';   }
  if(kind==='free'){ $('adlo').value='';    $('adhi').value=''; }
  APREFCNT=0; $('apCmp').innerHTML='';
  apRun();
}

/* ==================================================================
   八、⑥ 始点总和 / 子幻方（原表第 4·5 页）—— 即时复现，零预存
   ------------------------------------------------------------------
   与 xlsm 的对应关系（每一步都能点回原按钮）：
     真理表 + Main            →  N(S) = { n ∈ [a,b] : n | (S − T(n)) 且 ≥0 }
     GetsubSquareMatch/统计    →  |N(S)| 与「定位」（本页 ③ 页已有直方图 + 幻方团表）
     GetValuesofSubSquares 明细 →  恰好等于指定阶数组合的全部 S     → lvlDetail()
     RefreshLevalSum 始点总和   →  增量值行 / 能量sum行 / 两个百分比行 / 奇偶 + 余数分组 → lvlT1Html() + lvlRowHtml()
     ValueMod9 子幻方          →  明细所有 S 按 S mod 9 分列（列序 5 7 8 6 9 3 1 2 4） → lvlT4Html()
     LouDouChart1/2 chart2/3   →  2 漏斗 + 2 饼图；chart1 在 xlsm 里无数据源 → 本页真算
   ================================================================== */
var LVL = {x:4410, set:[3,4,5,7,9,12,15,20], a:3, b:55, c:12, d:80000,
           m:12, m2:9, red:'xlsm'};
var LVC = {rows:[], detail:[], sumL:0, sumE:0, ms:0, skip:''};
var LVLMAXCELLS = 20000000;      /* 判定量保护阈值 */
var LVLPAL = ['#6b1e9e','#8f1f9e','#b8268f','#d43a72','#e85a53','#f0783a',
              '#f0a02b','#f5c542','#8bc34a','#4caf7d','#3f9ec4','#5b6abf',
              '#a45ad6','#c94a9b','#8d6e63','#607d8b'];

function lvlInt(id,def,lo,hi){
  var v=parseInt($(id).value,10); if(isNaN(v)) v=def;
  return Math.max(lo, Math.min(hi, v));
}
function lvlRead(){
  LVL.x = lvlInt('lvlS',4410,1,20000000);
  LVL.a = lvlInt('lvla',3,2,300); LVL.b = lvlInt('lvlb',55,2,400);
  if(LVL.b<LVL.a) LVL.b=LVL.a;
  LVL.c = lvlInt('lvlc',12,1,20000000); LVL.d = lvlInt('lvld',80000,1,20000000);
  if(LVL.d<LVL.c) LVL.d=LVL.c;
  LVL.m = lvlInt('lvlM',12,2,120); LVL.m2 = lvlInt('lvlM2',9,2,120);
  LVL.red = ($('lvlRed') && $('lvlRed').value==='hit') ? 'hit' : 'xlsm';
  var raw = $('lvlSet').value.split(/[,，\s]+/).map(function(t){ return parseInt(t,10); })
    .filter(function(t){ return !isNaN(t) && t>=2 && t>=LVL.a && t<=LVL.b; });
  var uniq = raw.filter(function(v,i){ return raw.indexOf(v)===i; });
  uniq.sort(function(p,q){ return p-q; });
  LVL.set = uniq;
}
/* 明细：N(S) 恰好 == SET 的全部 S（等价于 GetValuesofSubSquares 的字符串全等比较） */
function lvlDetail(set,a,b,c,d){
  var out=[], S, o, ok, j;
  for(S=c;S<=d;S++){
    o = ordersBrute(S,a,b);
    if(o.length !== set.length) continue;
    ok=true;
    for(j=0;j<o.length;j++){ if(o[j]!==set[j]){ ok=false; break; } }
    if(ok) out.push(S);
  }
  return out;
}
/* 增量值（原表「初始level」行）= (x − T(n))/n + 1；不可承载则返回 null */
function lvlLevel(n,x){
  var d = x - Tn(n);
  if(d<0 || d%n!==0) return null;
  return d/n + 1;
}
/* 余数分组：k = (n·x) mod m（余 0 记作 m） */
function lvlBuckets(m){
  var b={}, i, n, r, k, maxc=0;
  for(i=0;i<LVC.rows.length;i++){
    n=LVC.rows[i].n; r=(n*LVL.x)%m; k=(r===0?m:r);
    if(!b[k]) b[k]=[];
    b[k].push(n);
    if(b[k].length>maxc) maxc=b[k].length;
  }
  return {b:b, maxc:maxc};
}
function lvlIsRed(k, buckets, m){
  if(LVL.red==='hit') return !!buckets[k];
  if(LVL.x % 3 === 0) return (k % 3 === 0);
  return !!buckets[k];
}
/* ---------- ① 始点总和行 ---------- */
function lvlT1Html(){
  var R=LVC.rows, i, r, lv, h='';
  h+='<table class="lvl"><tbody>';
  h+='<tr><td class="rl">阶数 n</td>';
  for(i=0;i<R.length;i++) h+='<th>'+R[i].n+'</th>';
  h+='<th>求和</th></tr>';
  h+='<tr><td class="rl">初始level</td>';
  for(i=0;i<R.length;i++){
    r=R[i]; lv=r.lv;
    h+='<td>'+(lv===null
        ? '<span style="color:#c0392b">✗ 承载不了</span>'
        : '<b>'+fmt(lv)+'</b>')+'</td>';
  }
  h+='<td><b>'+fmt(LVC.sumL)+'</b></td></tr>';
  h+='<tr><td class="rl">Level百分比%</td>';
  for(i=0;i<R.length;i++){
    h+='<td>'+(R[i].lv===null?'—':(R[i].lv/LVC.sumL*100).toFixed(4)+'%')+'</td>';
  }
  h+='<td>100%</td></tr>';
  h+='<tr><td class="rl">能量sum</td>';
  for(i=0;i<R.length;i++) h+='<td><b>'+fmt(R[i].en)+'</b></td>';
  h+='<td><b>'+fmt(LVC.sumE)+'</b></td></tr>';
  h+='<tr><td class="rl">百分比</td>';
  for(i=0;i<R.length;i++) h+='<td>'+(R[i].en/LVC.sumE*100).toFixed(4)+'%</td>';
  h+='<td>100%</td></tr>';
  h+='<tr><td class="rl">(n·x) mod m</td>';
  for(i=0;i<R.length;i++) h+='<td>'+((R[i].n*LVL.x)%LVL.m)+'</td>';
  h+='<td></td></tr>';
  h+='</tbody></table>';
  return h;
}
/* ---------- ③④ 余数分组表（原表 C19:N999 的等价物，模数可变） ---------- */
function lvlRowHtml(m){
  var bk=lvlBuckets(m), b=bk.b, maxc=bk.maxc, i, k, h='';
  h+='<table class="lvl"><thead><tr><th class="rl">定位 k</th>';
  for(k=1;k<=m;k++) h+='<th>'+(b[k] ? (k+'-'+b[k].length) : String(k))+'</th>';
  h+='</tr></thead><tbody><tr><td class="rl">n</td>';
  for(k=1;k<=m;k++){
    h+='<td class="'+(lvlIsRed(k,b,m)?'red':'')+(b[k]?' hit':'')+'">'+k+'</td>';
  }
  h+='</tr>';
  if(maxc===0) maxc=1;
  for(i=0;i<maxc;i++){
    h+='<tr><td class="rl">'+(i===0?'阶数 n':'')+'</td>';
    for(k=1;k<=m;k++){
      var v=(b[k] && b[k][i]!==undefined) ? b[k][i] : '';
      h+='<td>'+(v==='' ? '' : '<b>'+v+'</b>')+'</td>';
    }
    h+='</tr>';
  }
  h+='</tbody></table>';
  return h;
}
/* ---------- ⑤ 子幻方余数表（原表第 5 页） ---------- */
var LVLORD9 = [5,7,8,6,9,3,1,2,4];      /* 列 → 余数：VBA InStr("578693124", m) */
function lvlMod9Cols(){
  var cols={}, i, S, r, j, maxc=0;
  for(i=0;i<LVC.detail.length;i++){
    S=LVC.detail[i]; r=S%9; if(r===0) r=9;
    j=LVLORD9.indexOf(r);
    if(j<0) continue;
    if(!cols[j]) cols[j]=[];
    cols[j].push(S);
    if(cols[j].length>maxc) maxc=cols[j].length;
  }
  return {cols:cols, maxc:maxc};
}
function lvlT4Html(){
  var M=lvlMod9Cols(), cols=M.cols, maxc=M.maxc, i, j, h='';
  h+='<table class="lvl"><thead><tr><th class="rl">列序号</th>';
  for(j=0;j<9;j++) h+='<th>'+String.fromCharCode(66+j)+' 列</th>';
  h+='</tr><tr><th class="rl">余数 S mod 9</th>';
  for(j=0;j<9;j++) h+='<th>'+(cols[j]? (LVLORD9[j]+'-'+cols[j].length) : String(LVLORD9[j]))+'</th>';
  h+='</tr></thead><tbody>';
  if(maxc===0){
    h+='<tr><td class="rl">线和value</td><td colspan="9">（明细为空：当前阶数组合在 ['+
       LVL.c+', '+LVL.d+'] 内没有任何线和）</td></tr>';
  }else{
    for(i=0;i<maxc;i++){
      h+='<tr><td class="rl">'+(i===0?'线和value':'')+'</td>';
      for(j=0;j<9;j++){
        var v=(cols[j] && cols[j][i]!==undefined) ? cols[j][i] : '';
        h+='<td>'+(v==='' ? '' : '<b>'+fmt(v)+'</b>')+'</td>';
      }
      h+='</tr>';
    }
  }
  h+='</tbody></table>';
  return h;
}
/* ---------- ⑥ 明细 ---------- */
function lvlT5Html(cap){
  var R=LVC.rows, D=LVC.detail, cap2=cap||300, h='', i, j, n, S;
  h+='<table class="lvl"><thead><tr><th class="rl">序数</th><th class="rl">线和value</th>';
  for(j=0;j<R.length;j++) h+='<th>增量值 '+R[j].n+' 阶</th>';
  h+='</tr></thead><tbody>';
  if(!D.length){
    h+='<tr><td colspan="'+(R.length+2)+'">（空）</td></tr>';
  }
  for(i=0;i<Math.min(D.length,cap2);i++){
    S=D[i];
    h+='<tr><td class="rl">'+(i+1)+'</td><td class="rl"><b>'+fmt(S)+'</b></td>';
    for(j=0;j<R.length;j++){
      n=R[j].n;
      h+='<td>'+fmt((S-Tn(n))/n + 1)+'</td>';
    }
    h+='</tr>';
  }
  h+='</tbody></table>';
  if(D.length>cap2) h+='<div style="padding:8px 12px;color:#5b6470;font-size:12.3px">仅显示前 '+
    fmt(cap2)+' 行（共 '+fmt(D.length)+' 行），完整数据请用「导出明细 CSV」。</div>';
  return h;
}
/* ---------- ② 图表：2 漏斗 + 2 饼 + 1 定位分布 ---------- */
function lvlFunnel(cv, vals, labels, title){
  if(!cv) return;
  var ctx=cv.getContext('2d'), W=cv.width, H=cv.height, i;
  ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H);
  ctx.textAlign='left'; ctx.font='13px "Microsoft YaHei",sans-serif';
  ctx.fillStyle='#c0392b'; ctx.fillText(title, 8, 18);
  if(!vals.length){ ctx.fillStyle='#999'; ctx.fillText('（无数据）', 8, 40); return; }
  var mLbl=104, mVal=94, T=28, B=8, n=vals.length, gap=6;
  var bh=Math.max(10, Math.floor((H-T-B-n*gap)/n));
  var mx=0; for(i=0;i<vals.length;i++) if(vals[i]>mx) mx=vals[i];
  if(mx<=0) mx=1;
  var areaX=mLbl, areaW=W-mLbl-mVal;
  ctx.font='12.4px Consolas,monospace';
  for(i=0;i<n;i++){
    var w=Math.max(8, areaW*vals[i]/mx), x=areaX+(areaW-w)/2, y=T+i*(bh+gap);
    ctx.fillStyle=LVLPAL[i%LVLPAL.length];
    ctx.fillRect(x, y, w, bh);
    ctx.fillStyle='#333'; ctx.textAlign='right';
    ctx.fillText('n='+labels[i], mLbl-8, y+bh/2+4);
    ctx.textAlign='left';
    ctx.fillText(fmt(vals[i]), areaX+areaW+8, y+bh/2+4);
  }
}
function lvlPie(cv, vals, labels, title){
  if(!cv) return;
  var ctx=cv.getContext('2d'), W=cv.width, H=cv.height, i, k;
  ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H);
  ctx.textAlign='left'; ctx.font='13px "Microsoft YaHei",sans-serif';
  ctx.fillStyle='#c0392b'; ctx.fillText(title, 8, 18);
  var tot=0; for(i=0;i<vals.length;i++) tot+=vals[i];
  if(tot<=0){ ctx.fillStyle='#999'; ctx.fillText('（无数据）', 8, 40); return; }
  var cx=W*0.30, cy=H/2+10, R=Math.min(W*0.26, (H-46)/2), a0=-Math.PI/2;
  for(i=0;i<vals.length;i++){
    var a1=a0+2*Math.PI*vals[i]/tot;
    ctx.fillStyle=LVLPAL[i%LVLPAL.length];
    ctx.beginPath(); ctx.moveTo(cx,cy);
    var seg=Math.max(2, Math.round((a1-a0)/(Math.PI/90)));
    for(k=0;k<=seg;k++){
      var a=a0+(a1-a0)*k/seg;
      ctx.lineTo(cx+Math.cos(a)*R, cy+Math.sin(a)*R);
    }
    ctx.lineTo(cx,cy); ctx.fill();
    var share=vals[i]/tot;
    if(share>0.05){
      var am=(a0+a1)/2;
      ctx.fillStyle='#fff'; ctx.textAlign='center';
      ctx.font='bold 12px Consolas,monospace';
      ctx.fillText((share*100).toFixed(1)+'%',
        cx+Math.cos(am)*R*0.66, cy+Math.sin(am)*R*0.66+4);
      ctx.textAlign='left';
    }
    a0=a1;
  }
  var lx=W*0.58, ly=36, lh=Math.min(19,(H-44)/Math.max(vals.length,1));
  ctx.font='12px Consolas,monospace';
  for(i=0;i<vals.length;i++){
    var yy=ly+i*lh;
    ctx.fillStyle=LVLPAL[i%LVLPAL.length]; ctx.fillRect(lx, yy-9, 10, 10);
    ctx.fillStyle='#333';
    ctx.fillText('n='+labels[i]+'  '+fmt(vals[i])+'  '+
      (vals[i]/tot*100).toFixed(2)+'%', lx+15, yy);
  }
}
function lvlPos(cv){
  if(!cv) return;
  var ctx=cv.getContext('2d'), W=cv.width, H=cv.height, i, k;
  ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H);
  ctx.textAlign='left'; ctx.font='13px "Microsoft YaHei",sans-serif';
  ctx.fillStyle='#c0392b'; ctx.fillText(
    '「定位」分布：每个模数列里各落几个阶数（左 m，右 m′）', 8, 18);
  function block(m, x0, w, tag, colr){
    var bk=lvlBuckets(m), b=bk.b, T=40, B=44;
    var mx=bk.maxc; if(mx<=0) mx=1;
    var bw=Math.max(3, (w-24)/m*0.72), step=(w-24)/m;
    ctx.font='12px Consolas,monospace'; ctx.textAlign='center';
    for(k=1;k<=m;k++){
      var cnt=(b[k]||[]).length;
      var hgt=Math.max(cnt?3:0, (H-T-B)*cnt/mx);
      var xx=x0+12+(k-0.5)*step;
      ctx.fillStyle = lvlIsRed(k,b,m) ? '#c0392b' : colr;
      if(cnt===0) ctx.fillStyle='#eee';
      ctx.fillRect(xx-bw/2, H-B-hgt, bw, Math.max(hgt,2));
      ctx.fillStyle='#333';
      ctx.fillText(String(k), xx, H-B+16);
      if(cnt) ctx.fillText(String(cnt), xx, H-B-hgt-5);
    }
    ctx.fillStyle='#5b6470';
    ctx.fillText(tag, x0+w/2, H-8);
  }
  block(LVL.m, 0, W/2-6, '模数 m = '+LVL.m+'（原表 12）', '#7a1fa2');
  block(LVL.m2, W/2+6, W/2-6, '模数 m′ = '+LVL.m2+'（新增 9）', '#2f7fb5');
  ctx.fillStyle='#5b6470'; ctx.textAlign='left';
  ctx.fillText('红柱 = 按「3 的倍数」判定的红色列', 8, H-8);
}
/* ---------- 统计卡 / 说明 ---------- */
function lvlKvHtml(){
  var R=LVC.rows, odd=0, se=0, so=0, dbl=0, i;
  for(i=0;i<R.length;i++){
    var n=R[i].n;
    if(n%2===1) odd++; else if(n%4===0) dbl++; else se++;
  }
  function c(t,v){ return '<div>'+t+'<b>'+v+'</b></div>'; }
  return c('始点 x（初始level）', fmt(LVL.x))+
    c('阶数组合', LVL.set.join(','))+
    c('明细行数（同阶数组合的 S）', fmt(LVC.detail.length))+
    c('奇数阶 / 单偶阶 / 双偶阶', odd+' / '+se+' / '+dbl)+
    c('奇总比', odd+'/'+(odd+se+dbl))+
    c('能量sum 合计', fmt(LVC.sumE))+
    c('实时计算', LVC.ms+' ms');
}
function lvlMsgHtml(){
  var msg='';
  if(!LVL.set.length){
    msg+='<div class="warnbox inline">阶数组合为空——请填「阶数组合」，或点「自动 = N(x)」。</div>';
  }
  if(LVC.skip){
    msg+='<div class="warnbox inline">'+LVC.skip+'</div>';
  }
  if(LVL.set.length && LVC.detail.length && LVC.detail.indexOf(LVL.x)<0){
    msg+='<div class="warnbox inline">始点 x = <b>'+fmt(LVL.x)+
      '</b> 不在「明细」里（该组合在区间内的 S 为 '+
      LVC.detail.slice(0,6).map(function(v){ return fmt(v); }).join('、')+
      (LVC.detail.length>6?' …':'')+'）。原表 B3 只能填明细里的「线和value」。</div>';
  }
  if(LVL.set.length && LVC.detail.length && LVC.detail.indexOf(LVL.x)>=0){
    msg+='<div class="okbox inline">始点 x = <b>'+fmt(LVL.x)+
      '</b> 与明细第 '+(LVC.detail.indexOf(LVL.x)+1)+' 行吻合（原表就是靠 B3 去明细里查这一行）。</div>';
  }
  $('lvlMsg').innerHTML=msg;
}
function lvlMini9Html(){
  var bk=lvlBuckets(LVL.m2), b=bk.b, k, used=[], empty=[];
  for(k=1;k<=LVL.m2;k++){ if(b[k]) used.push(k+' 列（'+b[k].length+' 个：'+b[k].join(',')+'）');
                           else empty.push(k); }
  var line='模数 m′ = ' + LVL.m2 + ' 下：' + (used.length ? used.join('；') : '（没有阶数落进任何列）');
  if(used.length===1){
    line+=' —— <b>该模数下 8 个阶数全部落在同一列</b>。原因是 LVL.x = '+fmt(LVL.x)+
      ' 满足 '+LVL.x+' ≡ '+ (LVL.x % LVL.m2) +' (mod '+LVL.m2+')，'+
      '于是 (n·x) mod '+LVL.m2+' 对所有 n 同值。换一个 9 ∤ x 的始点就能铺开。';
  }
  return line+'　未落数的列：'+(empty.length?empty.join(','):'无')+'。';
}
function lvlNoteHtml(){
  return '<b>几个必须说清的点（都是对着 xlsm 逐单元格核过的）</b><br>'+
   '1. <b>原表 C19:N999 的分组依据是「阶数 n」，不是增量值</b>：VBA 里 <span class="mono">For Each s In ar</span>，'+
   '而 <span class="mono">ar = 明细!C3:J3</span> 就是 3,4,5,7,9,12,15,20。用 x = 4410 代入 '+
   '<span class="mono">k = (n·x−1) mod 12 + 1</span>，得到 k=6 列装 3,5,7,9,15、k=12 列装 4,12,20，'+
   '与原文件 <span class="mono">H21:H25 = 3,5,7,9,15</span>、<span class="mono">N21:N23 = 4,12,20</span> 完全一致，'+
   '表头 <span class="mono">H19="6-5"</span>、<span class="mono">N19="12-3"</span> 也逐字对上。<br>'+
   '2. <b>红色规则是我从成品表反推的</b>：原表 n 行里 3、6、9、12 是红色粗体（样式 s13 → font3 = b + FFFF0000），'+
   '而 xlsm 里<b>没有任何条件格式</b>，所以这条规则读不到源；能对上的解释是「与 3 同余的列」'+
   '（因为 3 | x ⟹ k ≡ n·x ≡ 0 (mod 3)，只有 3/6/9/12 可能落数）。'+
   '真正落数的列只有 6 与 12（= gcd(x,12) 的倍数），本页用浅底色把这两者区分开；'+
   '也可以把上面的「红色列规则」切到「只标真正落数的列」。<br>'+
   '3. <b>原表第 5 行与第 7 行是两个口径</b>：第 7 行 <span class="mono">=2*C6/SUM(6:6)</span> 即 能量sum 占比'+
   '（4410 时 n=3 → 4.0000%，与文件里 C7=0.04 吻合）；第 5 行在现行 VBA 里是把第 7 行复制过去，'+
   '但文件里存的是 <b>1467/4994 = 29.3753%</b>——即「初始level 占比」，是这套公式改造前的旧口径。'+
   '本页两个口径都列出来了（第 5 行按文件里的数值算）。<br>'+
   '4. <b>第 5 页（子幻方）的列序 5 7 8 6 9 3 1 2 4 直接来自 VBA 的查找串</b> '+
   '<span class="mono">InStr("578693124", m)</span>：余数 5→第 1 列、7→第 2 列 …… 9→第 5 列、4→第 9 列。'+
   '文件里 <span class="mono">F4=4410</span>（F 列对应余数 9）正好对上 4410 mod 9 = 0 → 记作 9。'+
   '注意同一组合的所有 S 相差 lcm(阶数) = 1260，而 1260 ≡ 0 (mod 9)，'+
   '所以这一栏必然全挤在同一列——这是结构性的，不是巧合。<br>'+
   '5. <b>第 2 页「统计」的「定位」</b>在原表里是 <span class="mono">GetsubSquareMatch</span> 算出来的：'+
   '对每个 S 数它有几个阶数可承载（= |N(S)|，本页 ③ 页的直方图就是它的分布），'+
   '再按 |N(S)| = e 的先后编号成「定位」。本页 ③ 页的幻方团表就是这张表。<br>'+
   '6. <b>m′ = 9 这张表是本次新增</b>：算法与 m = 12 那张完全一样，只把 12 换成 9，'+
   '列数、红色规则、表头「k-个数」写法都不变。';
}
/* ---------- 主流程 ---------- */
function lvlRun(){
  var t0=performance.now();
  lvlRead();
  LVC.skip='';
  var cells=(LVL.d-LVL.c+1)*(LVL.b-LVL.a+1);
  LVC.rows=[];
  var i, n, lv, sumL=0, sumE=0, bad=false;
  for(i=0;i<LVL.set.length;i++){
    n=LVL.set[i]; lv=lvlLevel(n,LVL.x);
    if(lv===null) bad=true; else sumL+=lv;
    sumE+=n*LVL.x;
    LVC.rows.push({n:n, lv:lv, en:n*LVL.x});
  }
  LVC.sumL=sumL; LVC.sumE=sumE;
  if(cells>LVLMAXCELLS){
    LVC.detail=[];
    LVC.skip='判定量 '+fmt(cells)+' 超过保护阈值 '+fmt(LVLMAXCELLS)+
      '，已跳过「明细」枚举（其余各表不受影响）。请缩小线和范围 c–d。';
  }else{
    LVC.detail = LVL.set.length ? lvlDetail(LVL.set, LVL.a, LVL.b, LVL.c, LVL.d) : [];
  }
  LVC.ms=(performance.now()-t0).toFixed(1);
  lvlPaint();
}
function lvlPaint(){
  if(!$('lvlT1')) return;
  $('lvlKv').innerHTML=lvlKvHtml();
  $('lvlT1').innerHTML=lvlT1Html();
  $('lvlT2').innerHTML=lvlRowHtml(LVL.m);
  $('lvlT3').innerHTML=lvlRowHtml(LVL.m2);
  $('lvlMini9').innerHTML=lvlMini9Html();
  $('lvlT4').innerHTML=lvlT4Html();
  $('lvlT5').innerHTML=lvlT5Html(300);
  $('lvlDinfo').textContent = LVC.detail.length
    ? ('共 '+fmt(LVC.detail.length)+' 行（'+
       (LVC.detail.length>300 ? '页面只渲染前 300 行' : '已全部渲染')+'）')
    : '';
  var R=LVC.rows, labels=[], lvA=[], enA=[];
  for(var i=0;i<R.length;i++){ labels.push(R[i].n); lvA.push(R[i].lv===null?0:R[i].lv); enA.push(R[i].en); }
  lvlFunnel($('lvlC1'), lvA, labels, 'LEVEL 漏斗图（原表 LouDouChart1）');
  lvlFunnel($('lvlC2'), enA, labels, '子阶幻方能量塔图 KIDS_SUM%（原表 LouDouChart2）');
  lvlPie($('lvlC3'), lvA, labels, 'LEVEL% 饼图（原表 chart2）');
  lvlPie($('lvlC4'), enA, labels, 'KIDS_SUM% 饼图（原表 chart3）');
  lvlPos($('lvlC5'));
  lvlMsgHtml();
  $('lvlNote').innerHTML=lvlNoteHtml();
}
/* ---------- 导出 ---------- */
function lvlCsv(){
  if(!LVC.detail.length){ alert('明细为空，先检查「始点 x」与「阶数组合」'); return; }
  var R=LVC.rows, hd=['序数','线和value'], i, j;
  for(j=0;j<R.length;j++) hd.push('增量值_'+R[j].n+'阶');
  var lines=[hd.join(',')];
  for(i=0;i<LVC.detail.length;i++){
    var S=LVC.detail[i], row=[i+1, S];
    for(j=0;j<R.length;j++) row.push((S-Tn(R[j].n))/R[j].n + 1);
    lines.push(row.join(','));
  }
  var blob=new Blob(['\ufeff'+lines.join('\r\n')],{type:'text/csv;charset=utf-8'});
  var a=document.createElement('a');
  a.href=URL.createObjectURL(blob);
  a.download='明细_合阶'+LVL.set.join('-')+'_'+LVL.c+'-'+LVL.d+'.csv';
  document.body.appendChild(a); a.click(); document.body.removeChild(a);
}
function lvlPng(){
  var ids=['lvlC1','lvlC2','lvlC3','lvlC4','lvlC5'], i;
  for(i=0;i<ids.length;i++){
    var cv=$(ids[i]); if(!cv) continue;
    try{
      var a=document.createElement('a');
      a.href=cv.toDataURL('image/png');
      a.download='始点总和_'+ids[i]+'_x'+LVL.x+'.png';
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
    }catch(e){ alert('导出失败：'+e.message); return; }
  }
}
function lvlAutoSet(){
  var o=ordersBrute(LVL.x, LVL.a, LVL.b);
  if(!o.length){ alert('始点 x = '+LVL.x+' 在 ['+LVL.a+','+LVL.b+'] 内没有任何阶数可承载'); return; }
  $('lvlSet').value=o.join(',');
  lvlRun();
}

/* ==================================================================
   九、界面装配
   ================================================================== */
function switchTab(name){
  var btns=document.querySelectorAll('nav.tabs button');
  for(var i=0;i<btns.length;i++){
    btns[i].className = (btns[i].getAttribute('data-tab')===name) ? 'on' : '';
  }
  var secs=document.querySelectorAll('section.tab');
  for(i=0;i<secs.length;i++){
    secs[i].className = (secs[i].id==='tab-'+name) ? 'tab on' : 'tab';
  }
  if(name==='layout') { layoutInvalidate(); drawMini(); }
  if(name==='ens') paintRows();
  if(name==='ap') apPaintRows();
  if(name==='lvl') lvlPaint();
}
function bindAll(){
  var navs=document.querySelectorAll('nav.tabs button');
  for(var i=0;i<navs.length;i++){
    navs[i].addEventListener('click',function(){ switchTab(this.getAttribute('data-tab')); });
  }
  var ax=document.querySelectorAll('[data-axis]');
  for(i=0;i<ax.length;i++){
    ax[i].addEventListener('click',function(){
      AXIS=this.getAttribute('data-axis');
      for(var k=0;k<ax.length;k++) ax[k].className=(ax[k]===this)?'on':'';
      if(AXIS==='log') fitAll(); else fitSumRange(P.c, P.c+1800);
    });
  }
  var ps=document.querySelectorAll('[data-preset]');
  for(i=0;i<ps.length;i++){
    ps[i].addEventListener('click',function(){
      var p=this.getAttribute('data-preset');
      if(AXIS==='log'){ AXIS='linear'; for(var k=0;k<ax.length;k++) ax[k].className=(ax[k].getAttribute('data-axis')==='linear')?'on':''; }
      if(p==='top')  fitSumRange(P.c, P.c+104);
      if(p==='mid')  fitSumRange(P.c, P.c+1488);
      if(p==='deep') fitSumRange(P.d-44000, P.d);
      if(p==='all')  fitAll();
    });
  }
  var srt=document.querySelectorAll('[data-sort]');
  for(i=0;i<srt.length;i++){
    srt[i].addEventListener('click',function(){
      SORT=this.getAttribute('data-sort');
      for(var k=0;k<srt.length;k++) srt[k].className=(srt[k]===this)?'on':'';
      buildEnsemble(); renderEnsemble();
    });
  }
  $('ensScroll').addEventListener('scroll',paintRows);
  $('btnOnlySpec').addEventListener('click',function(){
    ONLY_SPEC=!ONLY_SPEC;
    this.className=ONLY_SPEC?'on':'';
    buildEnsemble(); renderEnsemble();
  });
  $('btnCsv').addEventListener('click',ensCsv);
  $('btnQ').addEventListener('click',doQuery);
  $('btnSet').addEventListener('click',doSet);
  $('btnCross').addEventListener('click',doCross);
  $('btnPng').addEventListener('click',function(){
    var cv=$('gl');
    try{
      var a=document.createElement('a');
      a.href=cv.toDataURL('image/png');
      a.download='布局表_S'+Math.round(view.y0+P.c)+'-'+Math.round(view.y1+P.c)+'.png';
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
    }catch(e){ alert('导出失败：'+e.message); }
  });
  $('mini').addEventListener('pointerdown',miniJump);
  $('mini').addEventListener('pointermove',function(e){ if(e.buttons===1) miniJump(e); });

  /* ---- ⑤ 等差三项 ---- */
  $('apRun').addEventListener('click',function(){ APREFCNT=0; apRun(); });
  $('apIgv').addEventListener('click',function(){ apPreset('igv'); });
  $('apSeg').addEventListener('click',function(){ apPreset('seg'); });
  $('apFree').addEventListener('click',function(){ apPreset('free'); });
  $('apCsvBtn').addEventListener('click',apCsv);
  $('apScroll').addEventListener('scroll',apPaintRows);
  $('apFile').addEventListener('change',function(){
    if(this.files && this.files[0]) apLoadCsv(this.files[0]);
    this.value='';
  });
  var aps=document.querySelectorAll('[data-apsort]');
  for(i=0;i<aps.length;i++){
    aps[i].addEventListener('click',function(){
      APSORT=this.getAttribute('data-apsort');
      for(var k=0;k<aps.length;k++) aps[k].className=(aps[k]===this)?'on':'';
      apSortRows(); apRender();
    });
  }
  var apIn=['aa','ab','ac','ad','ak','aterms','aneed','adlo','adhi'];
  for(i=0;i<apIn.length;i++){
    (function(id){
      var t=null;
      $(id).addEventListener('input',function(){
        if(t) clearTimeout(t);
        t=setTimeout(function(){ APREFCNT=0; apRun(); },260);
      });
      $(id).addEventListener('change',function(){ APREFCNT=0; apRun(); });
    })(apIn[i]);
  }

  /* ---- ⑥ 始点总和 / 子幻方 ---- */
  $('lvlRun').addEventListener('click',lvlRun);
  $('lvlAuto').addEventListener('click',lvlAutoSet);
  $('lvlCsvBtn').addEventListener('click',lvlCsv);
  $('lvlPngBtn').addEventListener('click',lvlPng);
  var lvlIn=['lvlS','lvlSet','lvla','lvlb','lvlc','lvld','lvlM','lvlM2','lvlRed'];
  for(i=0;i<lvlIn.length;i++){
    (function(id){
      var t=null;
      $(id).addEventListener('input',function(){
        if(t) clearTimeout(t);
        t=setTimeout(function(){ lvlRun(); },260);
      });
      $(id).addEventListener('change',function(){ lvlRun(); });
    })(lvlIn[i]);
  }

  var inputs=['pa','pb','pc','pd','pe','ps','pk','pmode'];
  for(i=0;i<inputs.length;i++){
    (function(id){
      var t=null;
      $(id).addEventListener('input',function(){
        if(t) clearTimeout(t);
        t=setTimeout(function(){ recompute(); }, 220);
      });
      $(id).addEventListener('change',function(){ recompute(); });
    })(inputs[i]);
  }
  $('btnCalc').addEventListener('click',function(){ recompute(); });
  $('btnReset').addEventListener('click',function(){
    $('pa').value=3; $('pb').value=55; $('pc').value=12; $('pd').value=80000;
    $('pe').value=8; $('ps').value=12; $('pk').value='3,4,5';
    if($('pmode')) $('pmode').value='eq';
    ONLY_SPEC=false; $('btnOnlySpec').className=''; SORT='sum';
    AXIS='linear';
    var b=document.querySelectorAll('[data-axis]');
    for(var k=0;k<b.length;k++) b[k].className=(b[k].getAttribute('data-axis')==='linear')?'on':'';
    var s2=document.querySelectorAll('[data-sort]');
    for(k=0;k<s2.length;k++) s2[k].className=(s2[k].getAttribute('data-sort')==='sum')?'on':'';
    recompute();
    fitSumRange(12, 1812);
  });
  var rz=null;
  window.addEventListener('resize',function(){
    if(rz) clearTimeout(rz);
    rz=setTimeout(function(){ layoutInvalidate(); drawMini(); }, 180);
  });
}

/* ==================================================================
   十、可拖动右侧浮窗（⑤ 等差 / ⑥ 始点总和的参数卡片）
   —— 原先内嵌在子页面里的 .params 就地浮窗化：
      拖标题栏移动、— 收起 / 展开、× 隐藏（隐藏后右侧出现竖排「参数」小页签唤回）。
      浮窗写在各自标签页（section.tab）内部，标签页 display:none 时整棵子树连同浮窗一起隐藏，
      因此同一时刻最多只有一个参数浮窗可见（SOUL 铁律 69：浮窗不重叠）。
   ================================================================== */
function fwStore(k,v){
  try{
    if(typeof localStorage==='undefined' || !localStorage) return null;
    if(v===undefined) return localStorage.getItem(k);
    localStorage.setItem(k,v); return v;
  }catch(e){ return null; }        // 隐私模式 / 沙箱桩：静默降级，不影响功能
}
function fwClamp(el,left,top){
  var w=el.offsetWidth||340, h=el.offsetHeight||200;
  var vw=window.innerWidth||1200, vh=window.innerHeight||800;
  return { left:Math.max(4, Math.min(left, vw-w-4)),
           top :Math.max(4, Math.min(top,  vh-Math.min(h,64)-4)) };
}
function fwPlace(el,left,top){
  var p=fwClamp(el,left,top);
  el.style.left=p.left+'px'; el.style.top=p.top+'px'; el.style.right='auto';
  return p;
}
function fwDrag(el,head){
  var sx=0, sy=0, ox=0, oy=0, on=false;
  function down(e){
    if(e.target && e.target.tagName==='BUTTON') return;   // 别抢折叠/关闭按钮
    var r=el.getBoundingClientRect();
    ox=r.left; oy=r.top; sx=e.clientX; sy=e.clientY; on=true;
    fwPlace(el,ox,oy);
    if(e.preventDefault) e.preventDefault();
  }
  function move(e){
    if(!on) return;
    fwPlace(el, ox+(e.clientX-sx), oy+(e.clientY-sy));
    if(e.cancelable && e.preventDefault) e.preventDefault();
  }
  function up(){
    if(!on) return;
    on=false;
    fwStore('fwpos:'+el.id, el.style.left+','+el.style.top);
  }
  head.addEventListener('mousedown',down);
  head.addEventListener('touchstart',down,{passive:false});
  window.addEventListener('mousemove',move);
  window.addEventListener('touchmove',move,{passive:false});
  window.addEventListener('mouseup',up);
  window.addEventListener('touchend',up);
}
function fwInit(){
  var ids=['fwAP','fwLVL'];
  for(var i=0;i<ids.length;i++){
    (function(id){
      var el=$(id); if(!el) return;
      fwDrag(el, $(id+'Head') || el);
      var saved=fwStore('fwpos:'+id);
      if(saved){
        var a=saved.split(',');
        var x=parseFloat(a[0]), y=parseFloat(a[1]);
        if(!isNaN(x) && !isNaN(y)) fwPlace(el,x,y);
      }
      if(fwStore('fwfold:'+id)==='1') el.className=el.className+' fold';
      var fold=$(id+'Fold');
      if(fold) fold.addEventListener('click',function(){
        var folded=/(^|\s)fold(\s|$)/.test(el.className);
        el.className = folded ? el.className.replace(/\s*fold/,'') : el.className+' fold';
        fwStore('fwfold:'+id, folded?'0':'1');
      });
      var close=$(id+'Close'), tab=$(id+'Tab');
      if(close) close.addEventListener('click',function(){
        el.style.display='none';
        if(tab) tab.className='fwtab show';
      });
      if(tab) tab.addEventListener('click',function(){
        el.style.display='';
        this.className='fwtab';
      });
    })(ids[i]);
  }
}

/* ---------------- 启动 ---------------- */
(function boot(){
  glInit();
  bindGL();
  bindAll();
  fwInit();
  recompute();
  fitSumRange(12, 1812);
  buildHistogram();
  doQuery();
  doSet();
  apRun();
  lvlRun();
})();
