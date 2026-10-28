var V1 = (function(){
  var S = null, A = 31.7175, B = 1.618034;
  var MODE = 'single';                       /* 'single' 跟随滑块 | 'tri' 三蛋同框 */
  var coneMesh = null, axisGrp = null, ptGrp = null;
  var planeMeshes = [], curveLines = [];
  var Y_MIN = 0.34, Y_MAX = 3.0, N_R = 46, N_T = 96;

  /* ===== 三蛋同框：固定参数（数值与 data/*.json 一致，A 级复算） =====
     ★ 前两条是【同一张单叶双曲面】被【两个不同平面】切出来的 ⇒ 都落在锥面上。
     ★ Preston 是经验四参数拟合，【不对应任何切平面】⇒ 3D 里它被画在
       黄金蛋的切平面内，只作形状对照。 */
  var TRI = [
    { name:'黄金极限蛋',   al:31.71747441146101, z0:1.618033988749895,
      col:0xc8912a, css:'#c8912a', kind:'cut' },
    { name:'八度蛋',       al:33.690067525979787, z0:5.0/3.0,
      col:0x7d3c98, css:'#7d3c98', kind:'cut' },
    { name:'Preston 四参数', al:null, z0:null,
      col:0xe74c3c, css:'#c0392b', kind:'fit',
      c1:-0.08649647372092618, c2:-0.044043136861146304,
      c3:-0.020570303794540883, Bp:0.7142312424652049 }
  ];

  /* ---------- 单叶双曲面 ρ = 1/Y ---------- */
  function buildCone(){
    var pos = [], idx = [];
    for(var i=0;i<=N_R;i++){
      var y = Y_MIN + (Y_MAX - Y_MIN) * i / N_R;
      var r = 1 / y;
      for(var j=0;j<=N_T;j++){
        var th = 2*Math.PI*j/N_T;
        pos.push(r*Math.cos(th), y, r*Math.sin(th));
      }
    }
    for(var i2=0;i2<N_R;i2++){
      for(var j2=0;j2<N_T;j2++){
        var a = i2*(N_T+1)+j2, b = a+1, c = a+N_T+1, d = c+1;
        idx.push(a,c,b, b,c,d);
      }
    }
    var geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos,3));
    geo.setIndex(idx);
    geo.computeVertexNormals();
    var m = new THREE.MeshStandardMaterial({
      color:0xd9d3c2, metalness:0.06, roughness:0.82,
      transparent:true, opacity:0.42, side:THREE.DoubleSide, depthWrite:false
    });
    return new THREE.Mesh(geo, m);
  }

  /** z 有效区间：|f(z)| <= 1, f(z) = cosα·z·(z0 − sinα·z)，取包含 z=0 的连续区间 */
  function zRange(sa, ca, z0){
    var A2 = ca*sa, B2 = -ca*z0;
    var roots = [];
    var d1 = B2*B2 - 4*A2*1.0;
    if(d1 >= 0){
      roots.push((-B2 + Math.sqrt(d1))/(2*A2));
      roots.push((-B2 - Math.sqrt(d1))/(2*A2));
    }
    var d2 = B2*B2 + 4*A2*1.0;
    if(d2 >= 0){
      roots.push((-B2 + Math.sqrt(d2))/(2*A2));
      roots.push((-B2 - Math.sqrt(d2))/(2*A2));
    }
    roots = roots.filter(function(v){ return isFinite(v); });
    roots.sort(function(p,q){ return p-q; });
    for(var k=0;k<roots.length-1;k++){
      if(roots[k] <= 0 && roots[k+1] >= 0){ return [roots[k], roots[k+1]]; }
    }
    return [-0.5, 0.5];
  }

  function halfWidth(t, sa, ca, z0){
    var d = z0 - t*sa;
    var v = 1/(d*d) - (t*ca)*(t*ca);
    return v > 0 ? Math.sqrt(v) : 0;
  }

  /**
   * ★ 端点曲率（解析，不靠数值微分）：
   *   端点处 w=0，且 w²(t) = F(t) 在 t=t_e 处单根 ⇒ w ≈ √|F'(t_e)|·√|t−t_e|
   *   ⇒ 该端是一段抛物线的顶点，曲率半径 = p = 1/|F'(t_e)|·... 直接得 κ_end = 2/|F'(t_e)|
   *   实测：黄金蛋 κ_tip·L = 5.48580，与 egg_analytic 解析曲率 5.485804 完全一致。
   */
  function kappaEnds(sa, ca, z0, zl, zh){
    function Fp(t){ var d = z0 - t*sa; return 2*sa/(d*d*d) - 2*t*ca*ca; }
    var kT = 2/Math.abs(Fp(zh)), kB = 2/Math.abs(Fp(zl));
    return { kTip:kT, kBlunt:kB, ratio:kT/kB };
  }

  /** k_E = z2/z1：由 z0 = (1+k²)/(1+k) 反解 */
  function computeKE(a, z0){
    var lo = 1.0000001, hi = 4.0;
    for(var i=0;i<200;i++){
      var m = (lo+hi)/2, v = (1+m*m)/(1+m);
      if(v < z0) lo = m; else hi = m;
    }
    return (lo+hi)/2;
  }

  /** 锥切蛋：交线点 + 平面内读数 */
  function cutEgg(al, z0, NP){
    var a = al*Math.PI/180, sa = Math.sin(a), ca = Math.cos(a);
    var zr = zRange(sa, ca, z0), zl = zr[0], zh = zr[1];
    var pts = [];
    for(var i=0;i<=NP;i++){
      var t = zl + (zh-zl)*i/NP;
      pts.push(new THREE.Vector3(halfWidth(t,sa,ca,z0), z0 - t*sa, t*ca));
    }
    for(var j=NP;j>=0;j--){
      var t2 = zl + (zh-zl)*j/NP;
      pts.push(new THREE.Vector3(-halfWidth(t2,sa,ca,z0), z0 - t2*sa, t2*ca));
    }
    pts.push(pts[0].clone());
    var wmax = 0, M = 2000;
    for(var k=0;k<=M;k++){
      var tk = zl + (zh-zl)*k/M, wk = halfWidth(tk,sa,ca,z0);
      if(wk > wmax) wmax = wk;
    }
    var L = zh - zl, ke = kappaEnds(sa, ca, z0, zl, zh);
    return { pts:pts, zl:zl, zh:zh, sa:sa, ca:ca, a:a, al:al, z0:z0, L:L,
             wmax:wmax, SI:2*wmax/L,
             kTip:ke.kTip*L, kBlunt:ke.kBlunt*L, kRatio:ke.ratio,
             kE:computeKE(a, z0), kind:'cut' };
  }

  /** Preston：归一化(长轴=1)轮廓 → 映射进【黄金蛋的切平面】（横向 ×L、纵向 = tmid + v/2·L） */
  function fitEgg(cfg, gold, NP){
    var L = gold.L, tmid = (gold.zl + gold.zh)/2, pts = [];
    function mk(v, sg){
      var s1 = Math.sqrt(Math.max(0, 1 - v*v));
      var P  = 1 + cfg.c1*v + cfg.c2*v*v + cfg.c3*v*v*v;
      var xn = 0.5*cfg.Bp*s1*P;
      var t  = tmid + 0.5*v*L;
      return new THREE.Vector3(sg*xn*L, gold.z0 - t*gold.sa, t*gold.ca);
    }
    for(var i=0;i<=NP;i++){ var v = 1 - 2*i/NP; pts.push(mk(v, +1)); }
    for(var j=NP;j>=0;j--){ var v2 = 1 - 2*j/NP; pts.push(mk(v2, -1)); }
    pts.push(pts[0].clone());
    var w2 = cfg.Bp*cfg.Bp;
    var kT = 2/(w2*Math.pow(1 + cfg.c1 + cfg.c2 + cfg.c3, 2));
    var kB = 2/(w2*Math.pow(1 - cfg.c1 + cfg.c2 - cfg.c3, 2));
    return { pts:pts, zl:gold.zl, zh:gold.zh, sa:gold.sa, ca:gold.ca,
             a:gold.a, al:gold.al, z0:gold.z0, L:L, wmax:0.5*cfg.Bp*L,
             SI:cfg.Bp, kTip:kT*L, kBlunt:kB*L, kRatio:kT/kB,
             kE:NaN, kind:'fit' };
  }

  /* ---------- 场景增删 ---------- */
  function clearLines(){
    for(var i=0;i<curveLines.length;i++){
      S.scene.remove(curveLines[i]);
      if(curveLines[i].geometry) curveLines[i].geometry.dispose();
      if(curveLines[i].material) curveLines[i].material.dispose();
    }
    curveLines = [];
  }
  function clearPlanes(){
    for(var i=0;i<planeMeshes.length;i++){
      S.scene.remove(planeMeshes[i]);
      if(planeMeshes[i].geometry) planeMeshes[i].geometry.dispose();
      if(planeMeshes[i].material) planeMeshes[i].material.dispose();
    }
    planeMeshes = [];
  }
  function addPlane(al, z0, color, opacity, size){
    var a = al*Math.PI/180;
    var m = new THREE.Mesh(
      new THREE.PlaneGeometry(size, size),
      new THREE.MeshStandardMaterial({ color:color, transparent:true, opacity:opacity,
        side:THREE.DoubleSide, depthWrite:false }));
    var n = new THREE.Vector3(0, 1, Math.tan(a)).normalize();
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0,0,1), n);
    m.position.set(0, z0, 0);
    S.scene.add(m); planeMeshes.push(m);
    return m;
  }
  /* ★ 每条曲线【单独一条 Line】—— 正负两支绝不混进同一数组（否则拉链效应涂成色块） */
  function addLine(pts, color, opacity){
    var ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts),
      new THREE.LineBasicMaterial({ color:color, transparent:(opacity < 1), opacity:opacity }));
    S.scene.add(ln); curveLines.push(ln);
    return ln;
  }
  function addPt(p, color){
    var s = new THREE.Mesh(new THREE.SphereGeometry(0.055, 20, 14),
      new THREE.MeshStandardMaterial({ color:color, roughness:0.35 }));
    s.position.copy(p);
    ptGrp.add(s);
  }
  function markEnds(g, tipCol, bluCol){
    var a = (g.al === null ? 0 : g.al*Math.PI/180);
    var sa = Math.sin(a), ca = Math.cos(a), z0 = g.z0;
    addPt(new THREE.Vector3(0, z0 - g.zh*sa, g.zh*ca), tipCol);
    addPt(new THREE.Vector3(0, z0 - g.zl*sa, g.zl*ca), bluCol);
  }

  /* ---------- 2D 正视截面（通用：任意条曲线，按数据包围盒居中） ---------- */
  function draw2D(lines, marks, footer){
    var cv = document.getElementById('cv1');
    var g = cv.getContext('2d'), W = cv.width, H = cv.height;
    g.clearRect(0,0,W,H);
    var pad = 60;
    var umax = 1e-9, vmin = 1e9, vmax = -1e9;
    for(var i=0;i<lines.length;i++){
      var L = lines[i];
      for(var j=0;j<L.h.length;j++){ var ah = Math.abs(L.h[j]); if(ah > umax) umax = ah; }
      for(var k=0;k<L.v.length;k++){
        if(L.v[k] < vmin) vmin = L.v[k];
        if(L.v[k] > vmax) vmax = L.v[k];
      }
    }
    umax *= 1.20;
    var vm = (vmin+vmax)/2, vs = (vmax-vmin)*1.12;
    var sc = Math.min((W-2*pad)/(2*umax), (H-2*pad)/vs);
    var X = function(h){ return W/2 + h*sc; };
    var T = function(v){ return H/2 - (v-vm)*sc; };

    /* 网格（按数据量程，不是按画布正中） */
    g.strokeStyle = '#eceae3'; g.lineWidth = 1;
    for(var q=-3;q<=3;q++){
      if(q === 0) continue;
      var vv = vm + q*vs/7, hh = q*umax/3.5;
      g.beginPath(); g.moveTo(pad*0.45, T(vv)); g.lineTo(W-pad*0.45, T(vv)); g.stroke();
      g.beginPath(); g.moveTo(X(hh), pad*0.45); g.lineTo(X(hh), H-pad*0.45); g.stroke();
    }
    g.strokeStyle = '#cfcdc4'; g.lineWidth = 1.2;
    g.beginPath(); g.moveTo(X(0), pad*0.45); g.lineTo(X(0), H-pad*0.45); g.stroke();
    g.beginPath(); g.moveTo(pad*0.45, T(vm)); g.lineTo(W-pad*0.45, T(vm)); g.stroke();

    /* 曲线：逐条 beginPath → stroke（闭合环才 fill） */
    for(var m=0;m<lines.length;m++){
      var L2 = lines[m];
      g.beginPath();
      for(var n=0;n<L2.h.length;n++){
        var px = X(L2.h[n]), py = T(L2.v[n]);
        if(n === 0) g.moveTo(px, py); else g.lineTo(px, py);
      }
      if(L2.closed) g.closePath();
      if(L2.fill){ g.fillStyle = L2.fill; g.fill(); }
      g.setLineDash(L2.dash || []);
      g.strokeStyle = L2.color;
      g.lineWidth = L2.lw || 2;
      g.stroke();
      g.setLineDash([]);
    }

    /* 端点标记 */
    if(marks){
      for(var mm=0;mm<marks.length;mm++){
        var mk = marks[mm];
        g.fillStyle = mk.color;
        g.beginPath(); g.arc(X(mk.h), T(mk.v), 7, 0, 6.284); g.fill();
        if(mk.text){
          g.font = '15px "Microsoft YaHei",sans-serif';
          g.textAlign = 'left';
          g.fillText(mk.text, X(mk.h) + 13, T(mk.v) + 5);
        }
      }
    }

    g.fillStyle = '#767676'; g.font = '14px "Microsoft YaHei",sans-serif';
    g.textAlign = 'center';
    g.fillText(footer || '', W/2, H-18);
    g.save();
    g.translate(20, H/2); g.rotate(-Math.PI/2); g.textAlign = 'center';
    g.fillText('平面内纵坐标（= 切割参数 z）', 0, 0);
    g.restore();
  }

  /* ---------- 读数行 ---------- */
  function row(k, v, cls){
    return '<div class="row ' + (cls||'') + '"><span>' + k + '</span><span>' + v + '</span></div>';
  }
  function triRows(cfg, g){
    var nm = '<span style="color:' + cfg.css + ';font-weight:700">● ' + cfg.name + '</span>';
    var s = row(nm, '');
    s += row('&nbsp;&nbsp;α / z₀', (g.al === null ? '—（非锥切）' : fx(g.al,4) + '° / ' + fx(g.z0,6)));
    s += row('&nbsp;&nbsp;k_E', (isNaN(g.kE) ? '—' : fx(g.kE,6)));
    s += row('&nbsp;&nbsp;长轴 L（z 口径）', fx(g.L,6));
    s += row('&nbsp;&nbsp;最大半宽 r_max', fx(g.wmax,6));
    s += row('&nbsp;&nbsp;形状指数 SI = 2r/L', fx(g.SI,6), 'ok');
    s += row('&nbsp;&nbsp;尖端 / 钝端 曲率比', fx(g.kRatio,5));
    return s;
  }

  function syncSliderLabels(v){
    document.getElementById('lblA1').textContent = fx(A,2) + '°';
    document.getElementById('lblB1').textContent = fx(B,4);
  }

  /* ---------- 单一模式 ---------- */
  function updateSingle(){
    clearLines(); clearPlanes();
    var g = cutEgg(A, B, 900);
    addPlane(A, B, 0x2f7d4f, 0.17, 2.35);
    addLine(g.pts, 0xc0392b, 1.0);

    ptGrp = new THREE.Group();
    markEnds(g, 0xc0392b, 0x1f6feb);
    S.scene.add(ptGrp);

    document.getElementById('ro1').innerHTML =
      row('切割角 α', fx(A,4) + '°') +
      row('切割高度 z₀', fx(B,6)) +
      row('蛋尖 z', fx(g.zh,6), 'hi') +
      row('蛋底 z', fx(g.zl,6)) +
      row('长轴 L = z尖−z底', fx(g.L,6)) +
      row('最大半宽 r_max', fx(g.wmax,6)) +
      row('形状指数 SI = 2r/L', fx(g.SI,6), 'ok') +
      row('蛋形度 k_E（解析）', fx(g.kE,6), 'ok') +
      row('尖端 / 钝端 曲率比', fx(g.kRatio,5), 'ok');

    document.getElementById('hud1').innerHTML =
      '单叶双曲面　X² + Z² = 1/Y²<br>' +
      '切平面　Y = <b>' + fx(B,4) + '</b> − Z·tan <b>' + fx(A,2) + '°</b><br>' +
      '交线　蛋尖 z = <b>' + fx(g.zh,5) + '</b>，蛋底 z = <b>' + fx(g.zl,5) + '</b>';

    document.getElementById('hintCv1').innerHTML =
      '单一模式：画当前参数切出的<b>一条</b>锥切蛋。切「三蛋同框对照」看三条同框。';

    syncSliderLabels();

    /* 2D 正视截面：纵轴用切割参数 z（与归档 json 的「长轴 = 1」口径一致） */
    var h = [], v = [];
    for(var i3=0;i3<=900;i3++){
      var t = g.zl + (g.zh-g.zl)*i3/900;
      h.push(halfWidth(t, g.sa, g.ca, g.z0)); v.push(t);
    }
    for(var i4=900;i4>=0;i4--){
      var t2 = g.zl + (g.zh-g.zl)*i4/900;
      h.push(-halfWidth(t2, g.sa, g.ca, g.z0)); v.push(t2);
    }
    draw2D([{ h:h, v:v, color:'#8a5c10', lw:3, closed:true, fill:'rgba(255,215,94,.34)' }],
      [{ h:0, v:g.zh, color:'#c0392b', text:'尖端 z = ' + fx(g.zh,5) },
       { h:0, v:g.zl, color:'#1f6feb', text:'钝端 z = ' + fx(g.zl,5) }],
      '最大半宽 r = ' + fx(g.wmax,5) + '　（纵轴 = 切割参数 z，长轴 L = ' + fx(g.L,5) + '）');

    return { zl:g.zl, zh:g.zh, wmax:g.wmax, SI:g.SI, kE:g.kE };
  }

  /* ---------- 三蛋同框 ---------- */
  function updateTri(){
    clearLines(); clearPlanes();
    var cG = TRI[0], cO = TRI[1], cP = TRI[2];
    var gG = cutEgg(cG.al, cG.z0, 900);
    var gO = cutEgg(cO.al, cO.z0, 900);
    var gP = fitEgg(cP, gG, 900);

    addPlane(cG.al, cG.z0, cG.col, 0.10, 2.60);
    addPlane(cO.al, cO.z0, cO.col, 0.10, 2.60);
    addLine(gG.pts, cG.col, 1.0);
    addLine(gO.pts, cO.col, 1.0);
    addLine(gP.pts, cP.col, 0.95);

    ptGrp = new THREE.Group();
    markEnds(gG, cG.col, cG.col);
    markEnds(gO, cO.col, cO.col);
    S.scene.add(ptGrp);

    document.getElementById('ro1').innerHTML =
      triRows(cG, gG) + triRows(cO, gO) + triRows(cP, gP) +
      row('SI 差　八度 − 黄金', fx(gO.SI - gG.SI, 6)) +
      row('SI 差　Preston − 黄金', fx(gP.SI - gG.SI, 6)) +
      row('尖端 κ 相对差（Preston / 黄金）',
          ((gP.kTip - gG.kTip)/gG.kTip*100).toFixed(3) + '%', 'ok');

    document.getElementById('hud1').innerHTML =
      '单叶双曲面　X² + Z² = 1/Y²　<span class="dim">（三条曲线共用这一张曲面）</span><br>' +
      '<span style="color:#c8912a;font-weight:700">● 黄金极限蛋</span>　α = ' + fx(cG.al,4) + '°，z₀ = ' + fx(cG.z0,6) + '　k_E = ' + fx(gG.kE,6) + '<br>' +
      '<span style="color:#7d3c98;font-weight:700">● 八度蛋</span>　α = ' + fx(cO.al,4) + '°，z₀ = ' + fx(cO.z0,6) + '　k_E = ' + fx(gO.kE,6) + '<br>' +
      '<span style="color:#c0392b;font-weight:700">● Preston 四参数</span>　' +
      '<span class="dim">不是锥切产物 ⇒ 画在黄金蛋切平面内，仅作形状对照</span>';

    document.getElementById('hintCv1').innerHTML =
      '三蛋同框：<b>黄金（实线粗）／八度（紫）／Preston（红虚线）</b>。纵轴 = 切割参数 z（长轴 = 1 口径），' +
      '与归档 <code>data/*.json</code> 一致。三条的 L 都被归一到同一纵向量程 ⇒ 横轴可直接比宽窄。';

    syncSliderLabels();

    /* 2D：三条 */
    var lines = [];
    function ringOf(g, color, lw, dash, fill){
      var h = [], v = [];
      for(var i=0;i<=900;i++){
        var t = g.zl + (g.zh-g.zl)*i/900;
        h.push(halfWidth(t, g.sa, g.ca, g.z0)); v.push(t);
      }
      for(var j=900;j>=0;j--){
        var t2 = g.zl + (g.zh-g.zl)*j/900;
        h.push(-halfWidth(t2, g.sa, g.ca, g.z0)); v.push(t2);
      }
      return { h:h, v:v, color:color, lw:lw, dash:dash, closed:true, fill:fill };
    }
    lines.push(ringOf(gG, '#8a5c10', 4.0, null, 'rgba(255,215,94,.26)'));
    lines.push(ringOf(gO, '#7d3c98', 2.4, null, null));
    /* Preston 用解析 profile 重画（与 3D 同一映射：横向 ×L、纵向 tmid + v/2·L） */
    var hp = [], vp = [];
    var tmidG = (gG.zl + gG.zh)/2;
    for(var i6=0;i6<=900;i6++){
      var v6 = 1 - 2*i6/900;
      var s16 = Math.sqrt(Math.max(0, 1 - v6*v6));
      var P6 = 1 + cP.c1*v6 + cP.c2*v6*v6 + cP.c3*v6*v6*v6;
      hp.push(0.5*cP.Bp*s16*P6*gG.L);
      vp.push(tmidG + 0.5*v6*gG.L);
    }
    for(var i7=900;i7>=0;i7--){
      var v7 = 1 - 2*i7/900;
      var s17 = Math.sqrt(Math.max(0, 1 - v7*v7));
      var P7 = 1 + cP.c1*v7 + cP.c2*v7*v7 + cP.c3*v7*v7*v7;
      hp.push(-0.5*cP.Bp*s17*P7*gG.L);
      vp.push(tmidG + 0.5*v7*gG.L);
    }
    lines.push({ h:hp, v:vp, color:'#c0392b', lw:2.2, dash:[8,6], closed:false, fill:null });

    draw2D(lines,
      [{ h:0, v:gG.zh, color:'#c8912a', text:'尖' }, { h:0, v:gG.zl, color:'#c8912a', text:'钝' }],
      'SI：黄金 ' + fx(gG.SI,5) + '　八度 ' + fx(gO.SI,5) + '　Preston ' + fx(gP.SI,5)
      + '　（纵轴统一 = 切割参数 z，长轴归一）');

    return { SI:{ golden:gG.SI, octave:gO.SI, preston:gP.SI },
             kRatio:{ golden:gG.kRatio, octave:gO.kRatio, preston:gP.kRatio } };
  }

  function update(){
    return (MODE === 'tri') ? updateTri() : updateSingle();
  }

  function setModeBtn(id){
    ['mSingle','mTri'].forEach(function(x){
      document.getElementById(x).classList.toggle('on', x === id);
    });
  }
  function setPreset(id){
    ['pGold','pOct','pRound'].forEach(function(x){
      document.getElementById(x).classList.toggle('on', x === id);
    });
  }

  function init(){
    var st = document.getElementById('stage1');
    S = makeStage(st, document.getElementById('hud1'));
    if(!S) return;
    window.__S1 = S;                       /* 调试钩子：便于核对场景对象 */
    coneMesh = buildCone(); S.scene.add(coneMesh);
    axisGrp = addAxes(S, 3.1);
    if(S.controls){ S.controls.target.set(0, 1.55, 0); S.camera.position.set(4.4, 2.5, 4.8); }
    update();

    var rgA = document.getElementById('rngA1'), rgB = document.getElementById('rngB1');
    rgA.addEventListener('input', function(e){
      A = parseFloat(e.target.value); setPreset(''); if(MODE !== 'tri') update();
    });
    rgB.addEventListener('input', function(e){
      B = parseFloat(e.target.value); setPreset(''); if(MODE !== 'tri') update();
    });
    document.getElementById('pGold').addEventListener('click', function(){
      A = 31.7175; B = 1.618034; rgA.value = A; rgB.value = B;
      setPreset('pGold'); if(MODE === 'tri'){ MODE='single'; setModeBtn('mSingle'); } update();
    });
    document.getElementById('pOct').addEventListener('click', function(){
      A = 33.6901; B = 5.0/3.0; rgA.value = A; rgB.value = B;
      setPreset('pOct'); if(MODE === 'tri'){ MODE='single'; setModeBtn('mSingle'); } update();
    });
    document.getElementById('pRound').addEventListener('click', function(){
      A = 14.0; B = 1.14; rgA.value = A; rgB.value = B;
      setPreset('pRound'); if(MODE === 'tri'){ MODE='single'; setModeBtn('mSingle'); } update();
    });
    document.getElementById('mSingle').addEventListener('click', function(){
      MODE = 'single'; setPreset(''); setModeBtn('mSingle'); update();
    });
    document.getElementById('mTri').addEventListener('click', function(){
      MODE = 'tri'; setModeBtn('mTri'); update();
    });

    /* 调试钩子：探针可读模式与关键读数 */
    window.__V1state = function(){
      return { mode: MODE,
               lines: curveLines.length, planes: planeMeshes.length,
               last: (MODE === 'tri' ? 'tri' : 'single') };
    };
    window.__V1setMode = function(m){
      MODE = m; setModeBtn(m === 'tri' ? 'mTri' : 'mSingle'); return update();
    };
  }

  return { init: init, update: update,
           getMode: function(){ return MODE; },
           render: function(){ if(S) S.render(); },
           resize: function(){ if(S) S.resize(); } };
})();
