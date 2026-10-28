
(function(){
  "use strict";
  var h=6.62607015e-34, kB=1.380649e-23, SIG=5.670374419e-8, F=5e9;
  var hf_k = h*F/kB;                 /* 0.2400 K */

  function nPhot(T){
    var x=hf_k/T;
    if(x>700) return 0;
    return 1/(Math.exp(x)-1);
  }
  function sci(v){
    if(v===0) return "0";
    if(v>=1e-2 && v<1e4) return v.toFixed(v>=1?0:3);
    var e=Math.floor(Math.log10(Math.abs(v)));
    var m=v/Math.pow(10,e);
    return m.toFixed(1)+"e"+e;
  }
  /* 上标形式：5.0×10⁷ 比 5.0e7 好读，且不长 */
  var SUP={"0":"⁰","1":"¹","2":"²","3":"³","4":"⁴","5":"⁵","6":"⁶","7":"⁷","8":"⁸","9":"⁹","-":"⁻"};
  function pow10(v){
    if(v===0) return "0";
    if(v>=1e-2 && v<1e4) return v>=1 ? v.toFixed(0) : v.toFixed(3);
    var e=Math.floor(Math.log10(Math.abs(v)));
    var m=v/Math.pow(10,e);
    return m.toFixed(1)+"×10"+String(e).split("").map(function(c){return SUP[c]||c;}).join("");
  }
  function nf(v,d){ return (v==null||!isFinite(v))?"—":v.toFixed(d); }

  /* ---------- 表格 ---------- */
  var rows=[
    [300,  "1.25×10³", "室温。5 GHz 模式<b>完全经典化</b>，量子比特无法存在"],
    [227,  "945",      "SEG 自冷后（−46 °C）。<b>仍有近千个热光子</b> —— 离能用差得远"],
    [77,   "320",      "液氮。高温超导（YBCO）演示的典型温度"],
    [4,    "16.2",     "液氦。仍有 16 个热光子 ⇒ 超导比特在这一级也不能工作"],
    [1,    "3.69",     "硅自旋「热比特」区间，热光子已降到个位数"],
    [0.3,  "0.816",    "约等于 1 个光子在线上 —— 业内所说「接近抛硬币」"],
    [0.1,  "0.0998",   "100 mK 冷板。开始接近可用，但仍不够"],
    [0.02, "6.2×10⁻⁶", "20 mK。超导比特的最低工作点之一"],
    [0.01, "3.8×10⁻¹¹","10 mK。真正的超导比特工作点"],
    [0.015,"1.1×10⁻⁷", "15 mK。IBM 系统的工作温度"]
  ];
  var tb=document.querySelector('#nTab tbody');
  rows.forEach(function(r){
    var tr=document.createElement('tr');
    if(r[0]===227||r[0]===0.01) tr.className='mid';
    tr.innerHTML='<td class="mono"><b>'+(r[0]<1?r[0]+' K':r[0]+' K')+'</b></td>'+
                 '<td class="mono">'+r[1]+'</td><td>'+r[2]+'</td>';
    tb.appendChild(tr);
  });

  /* ---------- 静态数字 ---------- */
  document.getElementById('nAtSeg').textContent = Math.round(nPhot(227));
  document.getElementById('rEarth').textContent = (0.05/50e-6).toFixed(0);
  document.getElementById('rQ').textContent = pow10(0.05/1e-9);
  var q300=SIG*(Math.pow(300,4)-Math.pow(50,4));
  var q227=SIG*(Math.pow(227,4)-Math.pow(50,4));
  document.getElementById('radCut').textContent = ((1-q227/q300)*100).toFixed(1);

  /* ---------- 滑块 ---------- */
  var LO=Math.log10(0.008), HI=Math.log10(350);
  var s=document.getElementById('tS'), oT=document.getElementById('oT'),
      oC=document.getElementById('oC'), oN=document.getElementById('oN'),
      oR=document.getElementById('oR'), oV=document.getElementById('oV');
  var cur=300;

  function verdict(T){
    if(T<0.025) return ['ok','<b>超导 transmon / fluxonium 能工作</b>。热光子已压到 10⁻⁵ 以下 —— '+
      '这就是稀释制冷机存在的全部理由：它买的是「干净」，不是「超导」。'];
    if(T<1.5) return ['part','<b>硅自旋「热比特」区间</b>。热光子个位到十分位，'+
      '容错还有余量但已不宽裕；这一带也是行业「往上走温度」的着力点。'];
    if(T<10) return ['part','<b>SNSPD 单光子探测器可用区间（2–4 K）</b>。'+
      '光量子的比特本身在室温，只有探测器要下到这个温度。'];
    if(T<90) return ['no','<b>高温超导 / 液氮区间</b>。够做 YBCO 超导演示，'+
      '<b>但热光子还有几百个，任何量子比特都立不住</b>。'];
    if(T<250) return ['no','<b>常规制冷区间</b>。冷冻、冷链、工业冷却用的温度。'+
      '<b>SEG 的 227 K 就落在这一带</b> —— 对量子比特毫无用处。'];
    /* 这里的数字必须现算：写死「1250」的话，拖到 350 K（实际 1458）就成了假话 */
    return ['no','<b>普通环境</b>。5 GHz 模式此刻有 <b>'+pow10(nPhot(T))+'</b> 个热光子，'+
      '量子态瞬间退相干。这一行就是「为什么量子计算机需要制冷」的第一性答案。'];
  }

  function draw(){
    var cv=document.getElementById('cv'), c=cv.getContext('2d');
    var W=cv.width, H=cv.height;
    var dark=document.body.classList.contains('dark');
    var INK=dark?'#9dabc0':'#6b7683', GRID=dark?'#243040':'#e8edf4',
        CUR=dark?'#5a6d85':'#b9c3d2', TXT=dark?'#b8c5d8':'#46506a';
    c.clearRect(0,0,W,H);
    var L=64,R=18,T=26,B=42;
    var ylo=-13, yhi=4;
    function X(T){ return L+(Math.log10(T)-LO)/(HI-LO)*(W-L-R); }
    function Y(v){ var lv=Math.max(ylo,Math.min(yhi,Math.log10(Math.max(v,1e-13))));
                   return T+(yhi-lv)/(yhi-ylo)*(H-T-B); }

    /* 网格 */
    c.strokeStyle=GRID; c.lineWidth=1; c.font='10.5px Consolas, monospace';
    c.fillStyle=INK; c.textAlign='right'; c.textBaseline='middle';
    for(var e=ylo;e<=yhi;e+=4){
      var y=Y(Math.pow(10,e));
      c.beginPath(); c.moveTo(L,y); c.lineTo(W-R,y); c.stroke();
      c.fillText('1e'+e, L-7, y);
    }
    c.textAlign='center'; c.textBaseline='top';
    [0.01,0.1,1,10,100].forEach(function(t){
      var x=X(t);
      c.beginPath(); c.moveTo(x,T); c.lineTo(x,H-B); c.stroke();
      c.fillText(t+' K', x, H-B+6);
    });
    c.textAlign='right'; c.fillText('350 K', W-R, H-B+6);
    /* 轴标题 */
    c.textAlign='left'; c.fillStyle=TXT; c.font='11px Consolas, monospace';
    c.fillText('n (5 GHz)', 8, T-9);
    c.textAlign='center'; c.fillText('温度 T（对数）', L+(W-L-R)/2, H-B+24);

    /* 曲线 */
    c.beginPath(); c.strokeStyle=CUR; c.lineWidth=2.2;
    var first=true;
    for(var i=0;i<=480;i++){
      var lv=LO+(HI-LO)*i/480; var t=Math.pow(10,lv);
      var v=nPhot(t); if(v<=0) continue;
      var x=X(t), y=Y(v);
      if(first){c.moveTo(x,y);first=false;}else c.lineTo(x,y);
    }
    c.stroke();

    /* 当前滑块：先画虚线 + **空心环**（不填色），否则会盖住参考标记点 */
    var cx=X(cur), cy=Y(nPhot(cur));
    c.strokeStyle=dark?'#b49bf2':'#5b3fa8'; c.lineWidth=1.4; c.setLineDash([4,5]);
    c.beginPath(); c.moveTo(cx,T); c.lineTo(cx,H-B); c.stroke(); c.setLineDash([]);
    c.beginPath(); c.arc(cx,cy,11,0,Math.PI*2);
    c.lineWidth=2; c.stroke();

    /* 两个参考标记点（画在最后，压在最上层） */
    function mark(t, col, lab, dy){
      var x=X(t), y=Y(nPhot(t));
      c.beginPath(); c.arc(x,y,5.5,0,Math.PI*2); c.fillStyle=col; c.fill();
      c.beginPath(); c.arc(x,y,8.4,0,Math.PI*2); c.strokeStyle=col; c.lineWidth=1.2; c.stroke();
      /* 靠右边缘时标签往左画，否则会被画布裁掉（上一版就裁掉了「SEG 227 K」） */
      var flip = x > W*0.72;
      c.fillStyle=col; c.font='bold 11.5px Consolas, monospace';
      c.textAlign = flip?'right':'left'; c.textBaseline='middle';
      c.fillText(lab, x + (flip?-14:14), y+dy);
    }
    mark(227, dark?'#f0c060':'#9a6b12', 'SEG 227 K · n=945', -20);
    mark(0.01, dark?'#ff8f85':'#b3261e', '10 mK · n=3.8e-11', 18);
  }

  function upd(){
    var t=LO+(HI-LO)*(+s.value)/1000;
    cur=Math.pow(10,t);
    oT.textContent = cur<1 ? cur.toPrecision(3)+' K' : Math.round(cur)+' K';
    oC.textContent = (cur-273.15<-100 ? Math.round(cur-273.15) : (cur-273.15).toFixed(1))+' °C';
    var nv=nPhot(cur);
    oN.textContent = pow10(nv);
    oR.textContent = pow10(hf_k/cur);
    var v=verdict(cur);
    var col=v[0]==='ok'?'var(--green)':v[0]==='part'?'var(--gold)':'var(--red)';
    oV.innerHTML='<span style="color:'+col+';font-weight:700">■</span> '+v[1];
    draw();
  }
  s.addEventListener('input', upd);

  /* ---------- 主题 ---------- */
  var btn=document.getElementById('themeBtn');
  function setTheme(d){
    document.body.classList.toggle('dark', d);
    btn.setAttribute('aria-pressed', d?'true':'false');
    btn.textContent = d?'☀️ 亮色底':'🌙 暗色底';
    try{ localStorage.setItem('segahcs_theme', d?'dark':'light'); }catch(e){}
    upd();
  }
  try{ if(localStorage.getItem('segahcs_theme')==='dark') setTheme(true); }catch(e){}
  btn.onclick=function(){ setTheme(!document.body.classList.contains('dark')); };
  document.addEventListener('keydown', function(e){
    if(e.key==='d'||e.key==='D'){ if(!/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) setTheme(!document.body.classList.contains('dark')); }
  });

  /* ---------- 自检 ---------- */
  var chk=[];
  function pin(name, got, want, tol){
    var ok=Math.abs(got-want)<=tol;
    chk.push((ok?'✓ ':'✗ ')+name+' '+got.toPrecision(4));
    return ok;
  }
  var all=true;
  all = pin('hf/k = 0.240 K', hf_k, 0.2400, 5e-4) && all;
  all = pin('n(300K) = 1250', nPhot(300), 1250.0, 1) && all;
  all = pin('n(227K) = 945', nPhot(227), 945.5, 2) && all;
  all = pin('n(0.010K) = 3.789e-11', nPhot(0.010), 3.789e-11, 1e-13) && all;
  all = pin('227/0.010 = 22700', 227/0.010, 22700, 1) && all;
  all = pin('0.05T/1nT = 5e7', 0.05/1e-9, 5e7, 1) && all;
  all = pin('辐射降幅 = 67.3%', (1-q227/q300)*100, 67.3, 0.2) && all;
  var el=document.getElementById('selfChk');
  el.innerHTML = (all?'<span style="color:var(--green);font-weight:700">全部通过</span>':'<span style="color:var(--red);font-weight:700">有失败</span>')+
    ' · '+chk.length+' 项<br><span class="sm" style="font-family:Consolas,monospace">'+chk.join('　')+'</span>';
  window.__segAhcs={ nPhot:nPhot, hf_k:hf_k, radCut:(1-q227/q300)*100, rows:rows.length, chk:chk };

  upd();
})();
