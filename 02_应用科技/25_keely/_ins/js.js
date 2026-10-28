/* =====================================================================
   ③-a 音阶乘法闭合探索器（图 3a）
   ---------------------------------------------------------------------
   ★ Keely 铁律：只用三个数学素数 2、3、5 ⇒ 每个音程比 r = 2^p·3^q·5^s。
     七个比连乘 = 2^(Σp)·3^(Σq)·5^(Σs)，要落回纯八度 2^n 的【充要条件】是
       Σq = 0 且 Σs = 0，此时 n = Σp（必须为整数）。
   ⇒ 闭合【只取决于七个比怎么计数】，与排列顺序无关（乘法交换律）——
     这就是「同一计数的所有排列全都同样精确闭合」的来源。
   口径：7 个音 + 1 个闭合音 ⇒ 8 个音点、7 个比（前 6 相邻 + 第 7 闭合）。
   ===================================================================== */
var SC_LIST=[
  [256,243,'毕氏半音'], [25,24,'增一度'], [16,15,'纯律半音'],
  [10,9,'小全音'], [9,8,'大全音'], [6,5,'小三度'], [5,4,'大三度'],
  [4,3,'纯四度'], [45,32,'增四度'], [64,45,'减五度'], [3,2,'纯五度'],
  [8,5,'小六度'], [5,3,'大六度'], [9,5,'小七度'], [15,8,'大七度'], [2,1,'纯八度']
];
/* 分数 → [p, q, s]（2、3、5 的指数）；含其它素数（如 7/6、8/7）返回 null */
function scExp(n0,d0){
  var pr=[2,3,5], e=[0,0,0], n=n0, d=d0, i;
  for(i=0;i<3;i++){
    while(n>1 && n%pr[i]===0){ n/=pr[i]; e[i]++; }
    while(d>1 && d%pr[i]===0){ d/=pr[i]; e[i]--; }
  }
  return (n===1 && d===1)? e : null;
}
function scComb(n,k){ var r=1,i; for(i=1;i<=k;i++) r=r*(n-k+i)/i; return Math.round(r); }
function scFact(n){ var r=1,i; for(i=2;i<=n;i++) r*=i; return r; }
function scSup(n){
  var S='⁰¹²³⁴⁵⁶⁷⁸⁹', s='', t=String(Math.abs(n)), i;
  for(i=0;i<t.length;i++) s+=S.charAt(t.charCodeAt(i)-48);
  return (n<0?'⁻':'')+s;
}
var SC_NAMES=['C','C♯','D','E♭','E','F','F♯','G','A♭','A','B♭','B'];
function scNoteName(r){
  var ct=1200*Math.log2(r), k=Math.round(ct/100), dev=ct-k*100;
  var oct=Math.floor(k/12), s=SC_NAMES[((k%12)+12)%12], i;
  for(i=0;i<oct;i++) s+='′';
  return {n:s, dev:dev};
}
/* 七比预设。n 不写死 —— 由指数账户自动求（scAutoN）。 */
var SC_PRE={
  maj :{t:'纯律大调 Ionian', s:[[9,8],[10,9],[16,15],[9,8],[10,9],[9,8],[16,15]]},
  aeo :{t:'自然小调 Aeolian', s:[[9,8],[16,15],[10,9],[9,8],[16,15],[9,8],[10,9]]},
  dor :{t:'Dorian 调式', s:[[10,9],[16,15],[9,8],[10,9],[9,8],[16,15],[9,8]]},
  phr :{t:'Phrygian 调式', s:[[16,15],[9,8],[10,9],[9,8],[16,15],[9,8],[10,9]]},
  lyd :{t:'Lydian 调式', s:[[9,8],[10,9],[9,8],[16,15],[9,8],[10,9],[16,15]]},
  mix :{t:'Mixolydian 调式', s:[[10,9],[9,8],[16,15],[9,8],[10,9],[16,15],[9,8]]},
  loc :{t:'Locrian 调式', s:[[16,15],[9,8],[10,9],[9,8],[10,9],[16,15],[9,8]]},
  pyth:{t:'毕达哥拉斯大调（只含 3-限）', s:[[9,8],[9,8],[256,243],[9,8],[9,8],[9,8],[256,243]]},
  keely:{t:'Keely 内环 7 管（B♭ 大三和弦三音循环）', s:[[5,4],[6,5],[4,3],[5,4],[6,5],[4,3],[2,1]]},
  harm:{t:'谐波 1:2:…:8（含素数 7，越出 2:3:5）', s:[[2,1],[3,2],[4,3],[5,4],[6,5],[7,6],[8,7]]},
  tone:{t:'反例 · 全音阶七步（不闭合）', s:[[9,8],[9,8],[9,8],[9,8],[9,8],[9,8],[9,8]]}
};
var SC={steps:SC_PRE.maj.s.map(function(a){return a.slice();}), n:1, key:'maj'};
function scCalc(){
  var P=1,Q=1,E=[0,0,0],ok=true,cum=[1],steps=[],i;
  for(i=0;i<7;i++){
    var s=SC.steps[i], n=s[0], d=s[1], ex=scExp(n,d);
    if(ex){ E[0]+=ex[0]; E[1]+=ex[1]; E[2]+=ex[2]; } else ok=false;
    P=P*n; Q=Q*d;
    var g=gcd(P,Q); P/=g; Q/=g;
    cum.push(cum[i]*n/d);
    steps.push({n:n,d:d,ex:ex});
  }
  var prod=P/Q, target=Math.pow(2,SC.n);
  return {P:P,Q:Q,prod:prod,E:E,ok:ok,cum:cum,steps:steps,target:target,
          cents:1200*Math.log2(prod/target), totalCents:1200*Math.log2(prod)};
}
function scArrange(steps){
  var m={},i,k;
  for(i=0;i<7;i++){ k=steps[i].n+'/'+steps[i].d; m[k]=(m[k]||0)+1; }
  var t=5040;
  for(k in m) t/=scFact(m[k]);
  return Math.round(t);
}
/* 该套七比"自然"落在哪个 2^n 上（用于预设一键对齐目标） */
function scAutoN(R){
  if(R.ok && R.E[1]===0 && R.E[2]===0) return R.E[0];
  var q=Math.round(Math.log2(R.prod));
  if(Math.abs(R.prod/Math.pow(2,q)-1)<1e-9) return q;
  return 1;
}
function initScale(){
  var cv=$('cvScale'); hidpi(cv); var c=cv.getContext('2d');
  var preBtns={bScMaj:'maj',bScAeo:'aeo',bScDor:'dor',bScPhr:'phr',
               bScLyd:'lyd',bScMix:'mix',bScLoc:'loc',bScPyth:'pyth',
               bScKeely:'keely',bScHarm:'harm',bScTone:'tone'};
  var enumLast={list:[],hits:[]};

  function markOn(id){ for(var q in preBtns) $(q).classList.toggle('on',q===id); }

  function buildSteps(){
    var h='',i,j;
    for(i=0;i<7;i++){
      var s=SC.steps[i];
      h+='<div class="u"><div class="nm">'+(i===6?'⑦ 闭合步':'第 '+(i+1)+' 步')+'</div>'+
         '<select class="scsel" data-i="'+i+'" style="font:inherit;font-family:var(--mono);'+
         'font-size:10.5px;width:100%;padding:1px 0">';
      for(j=0;j<SC_LIST.length;j++){
        var L=SC_LIST[j];
        h+='<option value="'+j+'"'+((L[0]===s[0]&&L[1]===s[1])?' selected':'')+'>'+
           L[0]+'/'+L[1]+' '+L[2]+'</option>';
      }
      h+='</select><div class="rt" id="scR'+i+'">—</div></div>';
    }
    $('scSteps').innerHTML=h;
    var sels=$('scSteps').querySelectorAll('select');
    for(j=0;j<sels.length;j++){
      sels[j].addEventListener('change',function(){
        var i2=parseInt(this.getAttribute('data-i'),10), L=SC_LIST[parseInt(this.value,10)];
        SC.steps[i2]=[L[0],L[1]]; SC.key='custom';
        for(var q in preBtns) $(q).classList.remove('on');
        refresh();
      });
    }
  }

  function syncUI(){
    var R=scCalc(), i;
    $('vScN').textContent=R.target.toFixed(6);
    $('sc1').textContent=R.prod.toFixed(6);
    $('sc1x').textContent='精确分数 '+R.P+' / '+R.Q;
    $('sc2').textContent='2'+scSup(SC.n)+' = '+R.target.toFixed(6);
    $('sc2x').textContent='n = '+SC.n+'（浮窗可改）';
    $('sc3').textContent='('+R.E[0]+', '+R.E[1]+', '+R.E[2]+')';
    $('sc3x').textContent=(R.E[1]===0&&R.E[2]===0)?
      'Σq = Σs = 0 ⇒ 落点是纯 2 的幂 2'+scSup(R.E[0]):
      'Σq 或 Σs 未归零 ⇒ 落不到纯八度';
    $('sc4').textContent=(R.cents>=0?'+':'−')+Math.abs(R.cents).toFixed(4)+' ¢';
    $('sc4x').textContent=(Math.abs(R.cents)<1e-9)?
      '与 2ⁿ 完全重合（算术恒等式，不是拟合）':'与 2ⁿ 的偏差';
    $('sc5').textContent=scArrange(R.steps)+' 种';
    $('sc5x').textContent='7!/(∏cᵢ!)：同一计数的排列全都同样闭合';
    for(i=0;i<7;i++){
      var e=$('scR'+i);
      if(e) e.textContent=(1200*Math.log2(SC.steps[i][0]/SC.steps[i][1])).toFixed(1)+'¢';
    }
    var bad=[], msg;
    if(!R.ok) bad.push('含 2:3:5 之外的素数');
    if(R.E[1]!==0) bad.push('Σq = '+R.E[1]+' ≠ 0');
    if(R.E[2]!==0) bad.push('Σs = '+R.E[2]+' ≠ 0');
    if(!bad.length && R.E[0]===SC.n){
      msg='<b style="color:#177245">✅ 精确闭合</b>：七比连乘 = 2'+scSup(R.E[0])+
          ' = '+R.prod.toFixed(6)+'（Σp = '+R.E[0]+'，Σq = Σs = 0）。当前：'+
          (SC_PRE[SC.key]? SC_PRE[SC.key].t : '自定义组合')+
          '；本计数的排列共 '+scArrange(R.steps)+' 种，全都同样闭合。';
    }else if(!bad.length){
      msg='<b style="color:#b4531f">◐ 可闭合，但目标对不上</b>：3、5 的账已归零，'+
          '落点确实是纯 2 的幂 2'+scSup(R.E[0])+'，而你把目标设成了 2'+scSup(SC.n)+
          '。把 n 改成 '+R.E[0]+' 就精确命中。';
    }else{
      msg='<b style="color:#b3261e">❌ 不闭合</b>：'+bad.join('、')+'；连乘 = '+
          R.P+' / '+R.Q+' = '+R.prod.toFixed(6)+'，与 2'+scSup(SC.n)+' 差 '+
          (R.cents>=0?'+':'−')+Math.abs(R.cents).toFixed(2)+' 音分。'+
          '（七步全音阶、十二平均律那类组合必然落到这里。）';
    }
    $('scNote').innerHTML=msg;
    return R;
  }

  function draw(){
    var W=cv._w,H=cv._h, i,j,k;
    c.clearRect(0,0,W,H); c.fillStyle='#fff'; c.fillRect(0,0,W,H);
    var R=scCalc();
    var maxc=Math.max(1200*Math.abs(SC.n||1), Math.abs(R.totalCents), 1200)*1.08;
    var x0=66,x1=628,yT=58,yB=350;
    function X(ct){ return x0+(ct/maxc)*(x1-x0); }
    function Y(idx){ return yB-(idx/7)*(yB-yT); }
    /* 八度网格 */
    c.textAlign='center';
    var octs=Math.ceil(maxc/1200)+1;
    for(k=1;k<=octs;k++){
      var xx=X(k*1200); if(xx>x1+2)break;
      c.strokeStyle='#eef2f8'; c.lineWidth=1;
      c.beginPath(); c.moveTo(xx,yT-18); c.lineTo(xx,yB+10); c.stroke();
      c.fillStyle='#9aa5b1'; c.font='11px Consolas,monospace';
      c.fillText('2'+scSup(k), xx, yB+26);
    }
    c.textAlign='left'; c.fillStyle='#3b4552';
    c.font='13.5px "PingFang SC","Microsoft YaHei",sans-serif';
    c.fillText('七步台阶：每段长度 = 该音程的音分', x0, 34);
    /* 目标线 */
    var xt=X(1200*SC.n);
    if(xt>=x0-1&&xt<=x1+1){
      c.strokeStyle='#177245'; c.lineWidth=1.6; c.setLineDash([5,4]);
      c.beginPath(); c.moveTo(xt,yT-18); c.lineTo(xt,yB+10); c.stroke(); c.setLineDash([]);
      c.fillStyle='#177245'; c.font='11.5px Consolas,monospace'; c.textAlign='center';
      c.fillText('目标 2'+scSup(SC.n), Math.min(Math.max(xt,x0+34),x1-34), yT-24);
    }
    /* 阶梯：8 个音点（点 i 在高度 Y(i)），7 段（段 j 从点 j 到点 j+1，画在高度 Y(j)）
       ⚠ 段的索引到 6 为止 —— steps 只有 7 个（6 相邻 + 1 闭合），别让 i 跑到 7。 */
    for(j=0;j<7;j++){
      var yj=Y(j);
      var xa=X(1200*Math.log2(R.cum[j])), xb=X(1200*Math.log2(R.cum[j+1]));
      var isC=(j===6);
      c.strokeStyle='#dfe4ec'; c.lineWidth=1; c.setLineDash([3,3]);
      c.beginPath(); c.moveTo(xb,yj); c.lineTo(xb,Y(j+1)); c.stroke(); c.setLineDash([]);
      c.strokeStyle=isC?'#b4531f':'#1b4f9c'; c.lineWidth=2.8;
      c.beginPath(); c.moveTo(xa,yj); c.lineTo(xb,yj); c.stroke();
      c.fillStyle='#7b8695'; c.font='10.5px Consolas,monospace'; c.textAlign='center';
      if((xb-xa)>38) c.fillText(R.steps[j].n+'/'+R.steps[j].d,(xa+xb)/2,yj-9);
    }
    /* 8 个音点 + 音名 */
    for(i=0;i<8;i++){
      var yi=Y(i), xi=X(1200*Math.log2(R.cum[i]));
      c.fillStyle=(i===7)?'#177245':'#1b4f9c';
      c.beginPath(); c.arc(xi,yi,4.4,0,6.2832); c.fill();
      var nm=scNoteName(R.cum[i]);
      c.textAlign='left'; c.fillStyle='#3b4552'; c.font='12px Consolas,monospace';
      c.fillText(nm.n,Math.min(xi+7,x1-26),yi+4);
      if(Math.abs(nm.dev)>5){
        c.fillStyle='#b4531f'; c.font='9.5px Consolas,monospace';
        c.fillText((nm.dev>0?'+':'−')+Math.abs(nm.dev).toFixed(1),
                   Math.min(xi+7,x1-34),yi+15);
      }
    }
    /* ---------- 右：三个素数的指数账户 ---------- */
    var rx0=686,rx1=1086;
    c.textAlign='left'; c.fillStyle='#3b4552';
    c.font='13.5px "PingFang SC","Microsoft YaHei",sans-serif';
    c.fillText('三个素数的指数账户：连乘 = 指数相加',rx0,34);
    var rows=[
      {t:'Σp    2 的', v:R.E[0], g:SC.n},
      {t:'Σq    3 的', v:R.E[1], g:0},
      {t:'Σs    5 的', v:R.E[2], g:0}
    ];
    var mx=1;
    for(k=0;k<3;k++) mx=Math.max(mx,Math.abs(rows[k].v),Math.abs(rows[k].g));
    var base=rx0+124, scA=176/mx, yv=0;
    for(k=0;k<3;k++){
      var rw=rows[k]; yv=72+k*54;
      c.fillStyle='#3b4552'; c.font='12px Consolas,monospace'; c.textAlign='left';
      c.fillText(rw.t,rx0,yv+5);
      c.strokeStyle='#e6eaf0'; c.lineWidth=1;
      c.beginPath(); c.moveTo(base,yv-13); c.lineTo(base,yv+13); c.stroke();
      var wv=rw.v*scA;
      var okr=(Math.abs(rw.v-rw.g)<1e-9);
      c.fillStyle=okr?'#177245':'#b3261e';
      if(Math.abs(wv)<2) c.fillRect(base-2,yv-10,4,20);
      else c.fillRect(base+Math.min(0,wv),yv-10,Math.abs(wv),20);
      var xg=base+rw.g*scA;
      c.strokeStyle='#9aa5b1'; c.lineWidth=1.4; c.setLineDash([3,3]);
      c.beginPath(); c.moveTo(xg,yv-16); c.lineTo(xg,yv+16); c.stroke(); c.setLineDash([]);
      c.fillStyle=okr?'#177245':'#b3261e'; c.font='12px Consolas,monospace';
      c.textAlign='right';
      c.fillText('Σ = '+rw.v+'   目标 '+rw.g, rx1, yv+5);
    }
    /* 底部长条 */
    var by=214, bh=172;
    c.fillStyle='#f7f9fc'; c.fillRect(rx0,by,rx1-rx0,bh);
    c.strokeStyle='#e2e6ec'; c.lineWidth=1; c.strokeRect(rx0+.5,by+.5,rx1-rx0-1,bh-1);
    c.textAlign='left'; c.font='12px Consolas,monospace';
    var ty=by+22;
    c.fillStyle='#3b4552';
    c.fillText('七比连乘 = '+R.P+' / '+R.Q, rx0+12, ty);
    c.fillText('         = '+R.prod.toFixed(6), rx0+12, ty+18);
    c.fillStyle='#177245';
    c.fillText('目标 2'+scSup(SC.n)+' = '+R.target.toFixed(6), rx0+12, ty+40);
    var okAll=(Math.abs(R.cents)<1e-9);
    c.fillStyle=okAll?'#177245':'#b3261e';
    c.fillText((R.cents>=0?'误差 +':'误差 −')+Math.abs(R.cents).toFixed(4)+' 音分',
               rx0+12, ty+62);
    c.fillStyle='#3b4552';
    c.fillText('指数账户：Σp = '+R.E[0]+'   Σq = '+R.E[1]+'   Σs = '+R.E[2],
               rx0+12, ty+84);
    var verdict;
    if(!okAll) verdict='❌ 不闭合（3 或 5 的账没归零）';
    else if(!R.ok) verdict='闭合到 2 的幂，但含 2:3:5 之外的素数';
    else if(R.E[0]===SC.n) verdict='✅ 精确闭合到 2'+scSup(SC.n);
    else verdict='◐ 落点是 2'+scSup(R.E[0])+'，与设定目标不符';
    c.fillStyle=(okAll&&R.ok&&R.E[0]===SC.n)?'#177245':'#b3261e';
    c.font='12.5px "PingFang SC","Microsoft YaHei",sans-serif';
    c.fillText(verdict, rx0+12, ty+112);
    c.fillStyle='#6b7683'; c.font='11px Consolas,monospace';
    c.fillText('同一计数的排列数：'+scArrange(R.steps)+' 种', rx0+12, ty+134);
  }

  function refresh(){ syncUI(); draw(); }

  /* ---------- 穷举（在"计数"层面枚举，快） ---------- */
  function enumRun(which){
    var list,nm;
    if(which==='A'){ list=[[9,8],[10,9],[16,15]]; nm='{9/8, 10/9, 16/15}'; }
    else if(which==='B'){ list=[[9,8],[256,243]]; nm='{9/8, 256/243}（3-限）'; }
    else{ list=[[9,8],[10,9],[16,15],[5,4],[6,5],[4,3],[3,2]];
          nm='{9/8, 10/9, 16/15, 5/4, 6/5, 4/3, 3/2}'; }
    var K=list.length, ex=[], i,k;
    for(i=0;i<K;i++) ex.push(scExp(list[i][0],list[i][1]));
    var cnt=new Array(K), hits=[], catAll=0, permAll=0, catHit=0, permHit=0;
    function rec(i,left){
      if(i===K-1){
        cnt[i]=left;
        var E=[0,0,0], rem=7, perm=1;
        for(k=0;k<K;k++){
          E[0]+=cnt[k]*ex[k][0]; E[1]+=cnt[k]*ex[k][1]; E[2]+=cnt[k]*ex[k][2];
          perm*=scComb(rem,cnt[k]); rem-=cnt[k];
        }
        catAll++; permAll+=perm;
        if(E[1]===0&&E[2]===0){
          hits.push({c:cnt.slice(),n:E[0],p:perm}); catHit++; permHit+=perm;
        }
        return;
      }
      for(var v=0;v<=left;v++){ cnt[i]=v; rec(i+1,left-v); }
    }
    rec(0,7);
    hits.sort(function(a,b){ return a.n-b.n || b.p-a.p; });
    enumLast={list:list,hits:hits};
    var show=Math.min(hits.length,40);
    var h='<table><thead><tr><th>计数方案（各音程用几步）</th><th>Σp = n</th><th>Σq</th><th>Σs</th>'+
          '<th>该计数下的音阶数</th><th>载入</th></tr></thead><tbody>';
    for(i=0;i<show;i++){
      var H=hits[i], parts=[];
      for(k=0;k<K;k++) if(H.c[k]>0) parts.push(list[k][0]+'/'+list[k][1]+' × '+H.c[k]);
      h+='<tr><td class="cnt">'+parts.join(' &nbsp;+&nbsp; ')+'</td>'+
         '<td class="cnt">'+H.n+'</td><td class="cnt">0</td><td class="cnt">0</td>'+
         '<td class="cnt">'+H.p.toLocaleString('en-US')+'</td>'+
         '<td><button data-hi="'+i+'">载入</button></td></tr>';
    }
    h+='</tbody></table>';
    h+='<div class="note" style="margin-top:10px">候选集合 '+nm+' 下，7 步的<b>计数方案</b>共 '+catAll+
       ' 种；其中满足 <b>Σq = Σs = 0</b> 的有 <b>'+catHit+'</b> 种'+
       (hits.length>show?('（表里按 n 升序显示前 '+show+' 种）'):'')+
       '。把这 '+catHit+' 种的排列数加起来 = <b>'+permHit.toLocaleString('en-US')+
       '</b> 个能精确闭合的七音音阶（全部七音音阶 '+permAll.toLocaleString('en-US')+
       ' 个，占 '+(100*permHit/permAll).toFixed(4)+'%）。'+
       '<br>注意 n 只由计数决定：同一天里出现好几个 n，说明"目标 2 的几次幂"是可选的 —— '+
       '把某一步换成跨八度的复合音程（如把 16/15 换成 32/15），n 就整体平移。</div>';
    $('scEnumOut').innerHTML=h;
  }

  /* ---------- 事件 ---------- */
  $('scN').addEventListener('input',function(){
    var v=parseInt(this.value,10);
    if(!isFinite(v)) return;
    SC.n=Math.max(-3,Math.min(6,v));
    refresh();
  });
  for(var kk in preBtns){
    (function(btn,key){
      btn.onclick=function(){
        SC.key=key;
        SC.steps=SC_PRE[key].s.map(function(a){return a.slice();});
        SC.n=scAutoN(scCalc());
        $('scN').value=String(SC.n);
        markOn(btn.id); buildSteps(); refresh();
      };
    })($(kk),preBtns[kk]);
  }
  $('bScStepsTog').onclick=function(){
    var w=$('scStepsWrap'), show=(w.style.display==='none');
    w.style.display=show?'':'none';
    this.textContent=show?'▾ 收起七步编辑':'▸ 单独编辑七个音程比';
  };
  $('bScRand').onclick=function(){
    var base=[[9,8],[10,9],[16,15]], cn=[3,2,2], pool=[], i,j;
    for(i=0;i<3;i++) for(j=0;j<cn[i];j++) pool.push(base[i].slice());
    for(i=pool.length-1;i>0;i--){
      var r=Math.floor(Math.random()*(i+1)), t=pool[i]; pool[i]=pool[r]; pool[r]=t;
    }
    SC.steps=pool; SC.key='rand';
    SC.n=scAutoN(scCalc()); $('scN').value=String(SC.n);
    markOn(''); buildSteps(); refresh();
  };
  $('bScEnumA').onclick=function(){ enumRun('A'); };
  $('bScEnumB').onclick=function(){ enumRun('B'); };
  $('bScEnumC').onclick=function(){ enumRun('C'); };
  $('scEnumOut').addEventListener('click',function(ev){
    var t=ev.target;
    if(t.tagName!=='BUTTON'||!t.getAttribute('data-hi')) return;
    var H=enumLast.hits[parseInt(t.getAttribute('data-hi'),10)];
    if(!H) return;
    var pool=[], k,q;
    for(k=0;k<enumLast.list.length;k++)
      for(q=0;q<H.c[k];q++) pool.push(enumLast.list[k].slice());
    for(k=pool.length-1;k>0;k--){
      var r=Math.floor(Math.random()*(k+1)), tt=pool[k]; pool[k]=pool[r]; pool[r]=tt;
    }
    SC.steps=pool; SC.key='enum'; SC.n=H.n;
    $('scN').value=String(H.n);
    markOn(''); buildSteps(); refresh();
  });
  $('bScToPinto').onclick=function(){
    var R=scCalc();
    for(var i=0;i<7;i++){
      PIN7[i].r=R.cum[i];
      PIN7[i].n=(i===0)?'1':scNoteName(R.cum[i]).n;
      PIN7[i].d=resetPeriod(R.cum[i]);
    }
    ['bTuneKeely','bTunePure','bTuneHarm'].forEach(function(id){
      if($(id)) $(id).classList.remove('on');
    });
    if($('sPF0')){
      var ev2=document.createEvent('Event');
      ev2.initEvent('input',true,true);
      $('sPF0').dispatchEvent(ev2);
    }
    $('scNote').innerHTML='<b style="color:#1b4f9c">已送到图 3b</b>：七个振子的频率比换成 '+
      SC.steps.map(function(s){return s[0]+'/'+s[1];}).join(' × ')+
      ' 的七个累积音（'+R.cum.slice(0,7).map(function(v){return scNoteName(v).n;}).join(' ')+
      '），形状由这些比决定，改 f₀ 只改每周期的时间长度。';
  };

  buildSteps();
  refresh();
}
