/* =====================================================================
   pk_stub_test.js —— 多面体内反射线页的桩测（无浏览器）
   分区：A 几何核闭式  B 相机/投影  C 画家排序  D DOM 绑定
         E 交互  F 绘制  G GIF 往返  H 状态同步
   ===================================================================== */
'use strict';
const fs = require('fs');
const path = require('path');
const HERE = __dirname;
const SHARED = path.join(HERE, '..', '_shared');

const DS = require(path.join(SHARED, 'domstub.js'));
const GIFD = require(path.join(SHARED, 'gifdecode.js'));

const appSrc = fs.readFileSync(path.join(HERE, 'app.js'), 'utf8');
const miniSrc = fs.readFileSync(path.join(SHARED, 'mini3d.js'), 'utf8');
const gifSrc = fs.readFileSync(path.join(SHARED, 'gifcodec.js'), 'utf8');
const polySrc = fs.readFileSync(path.join(HERE, 'polydata.js'), 'utf8');

let okN = 0; const bad = [];
function ok(name, cond, extra) {
  if (cond) { okN++; return; }
  bad.push(name); console.log('  ✗', name, extra === undefined ? '' : extra);
}
function near(name, a, b, tol) {
  const d = Math.abs(a - b);
  ok(name, d <= tol, 'got=' + a + ' want=' + b + ' Δ=' + d.toExponential(3));
}
function sec(s) { console.log('\n' + s); }

/* ------------------------------------------------------------- 组装环境 */
DS.patchBlob();

const ALL_IDS = ['transport', 'bGif', 'bPng', 'bPlay', 'bReset', 'bLoop', 'sSpd', 'bar', 'barfill',
  'tnum', 'gifNote', 'cardMain', 'polyTag', 'cvMain', 'mMain', 'cardSeq', 'cvQ0', 'cvQ1', 'cvQ2',
  'cvQ3', 'cvQ4', 'cardSpec', 'spTab', 'spNote', 'cardInfo', 'eqBox', 'eqNote', 'panel', 'pbadge',
  'cardPoly', 'bPoly', 'selFam', 'selPoly', 'bPrev', 'bNext', 'cardOpa', 'rowTp', 'sTp', 'vTp',
  'rowTl', 'sTl', 'vTl', 'cardCam', 'bCam', 'rowYaw', 'sYaw', 'vYaw', 'rowPit', 'sPit', 'vPit',
  'rowZom', 'sZom', 'vZom', 'bCamNb', 'cardShow', 'ckDots', 'ckDepth', 'ckFace', 'ckStroke',
  'cFace', 'cLine', 'ckOnlyEdge', 'ckLineTop', 'cardHow', 'cardNb', 'ptoggle'];
const CANVAS_IDS = ['cvMain', 'cvQ0', 'cvQ1', 'cvQ2', 'cvQ3', 'cvQ4'];

const ELS = {};
ALL_IDS.forEach(function (id) {
  ELS[id] = CANVAS_IDS.indexOf(id) >= 0 ? DS.mkCanvas(id) : DS.mkEl(id, 'div');
});
/* 滑块 / 复选框按真实语义给出 tag */
['sSpd'].forEach(function (id) { ELS[id] = DS.mkEl(id, 'input'); });
['sTp', 'vTp', 'sTl', 'vTl', 'sYaw', 'vYaw', 'sPit', 'vPit', 'sZom', 'vZom', 'cFace', 'cLine']
  .forEach(function (id) { ELS[id] = DS.mkEl(id, 'input'); });
['ckDots', 'ckDepth', 'ckFace', 'ckStroke', 'ckOnlyEdge', 'ckLineTop', 'selFam', 'selPoly']
  .forEach(function (id) { ELS[id] = DS.mkEl(id, id.indexOf('ck') === 0 ? 'input' : 'div'); });
ELS.bar._rect = { width: 400, height: 10, left: 0, top: 0 };
ELS.cvMain.clientWidth = 440;

/* 按钮组（与模板里的 data-* 一一对应） */
const CAMB = ['front', 'side', 'top', 'iso'].map(function (v, i) {
  const b = DS.mkEl('cambtn' + i, 'button'); b.setAttribute('data-cam', v); return b;
});
const PREB = ['Dodecahedron', 'Icosahedron', 'TruncatedIcosahedron', 'Cube',
  'RhombicTriacontahedron', 'SmallStellatedDodecahedron'].map(function (v, i) {
  const b = DS.mkEl('presetbtn' + i, 'button'); b.setAttribute('data-preset', v); return b;
});
const OPAB = ['0.5,1', '0,1', '1,1', '0.28,0.85', '1,0'].map(function (v, i) {
  const b = DS.mkEl('opabtn' + i, 'button'); b.setAttribute('data-opa', v); return b;
});
const HEADS = [];
for (let i = 0; i < 6; i++) {
  const h = DS.mkEl('head' + i, 'h2');
  const card = DS.mkEl('card' + i, 'div');
  card.appendChild(h);
  HEADS.push(h);
}
const selMap = { '[data-cam]': CAMB, '[data-preset]': PREB, '[data-opa]': OPAB, '.card h2': HEADS };
const doc = DS.makeDoc(ELS, selMap);
const win = DS.makeWin();
/* app.js 用了 window.setTimeout（doGif / ptoggle），桩里补一个立即执行的版本 */
win.setTimeout = function (f, ms) { f(); return 1; };
win.setInterval = function () { return 1; };
win.navigator = {};

/* 四个脚本在真实页面里同处一个 <script>，共享作用域 ⇒ 桩里必须拼成一个。
   ⚠ polydata.js 是顶层 `var POLYDATA`：真实页面里顶层 var 会挂到 window，
   但在 new Function 里只是局部变量，所以要显式补一行挂载。 */
const polyFull = polySrc + '\nwindow.POLYDATA = POLYDATA;\n';
const PK = DS.loadApp(polyFull + miniSrc + '\n' + gifSrc + '\n' + appSrc, win, doc, '__PK__');
ok('app.js 载入并导出 window.__PK__', !!PK);
const S = PK.S;

/* =====================================================================
   A 区：几何核闭式
   ===================================================================== */
sec('[A1] 弦 = Subsets[V,{2}]（字典序）');
ok('chordsOf(4) = 6 条', PK.chordsOf(4).length === 6, PK.chordsOf(4).length);
ok('chordsOf(20) = 190 条（正十二面体）', PK.chordsOf(20).length === 190, PK.chordsOf(20).length);
ok('chordsOf 字典序 i<j', JSON.stringify(PK.chordsOf(3)) === '[[0,1],[0,2],[1,2]]',
  JSON.stringify(PK.chordsOf(3)));
ok('弦数 = C(n,2) 全部正确（n=3..60）', (function () {
  for (let n = 3; n <= 60; n++) if (PK.chordsOf(n).length !== n * (n - 1) / 2) return false;
  return true;
})());

sec('[A2] 弦长谱闭式');
(function () {
  const cu = PK.chordSpectrumOf('Cube', 1e-3);
  ok('立方体 3 档 [12,12,4]', cu.length === 3 && cu[0][1] === 12 && cu[1][1] === 12 && cu[2][1] === 4,
    JSON.stringify(cu.map(t => t[1])));
  near('立方体 次长/最短 = √2', cu[1][0] / cu[0][0], Math.SQRT2, 2e-4);
  near('立方体 最长/最短 = √3', cu[2][0] / cu[0][0], Math.sqrt(3), 2e-4);
  const d = PK.chordSpectrumOf('Dodecahedron', 1e-3);
  ok('正十二面体 5 档（5-distance set）[30,60,60,30,10]',
    d.length === 5 && JSON.stringify(d.map(t => t[1])) === '[30,60,60,30,10]',
    JSON.stringify(d.map(t => t[1])));
  const PHI = (1 + Math.sqrt(5)) / 2;
  const want = [1, PHI, PHI * Math.SQRT2, PHI * PHI, PHI * Math.sqrt(3)];
  let wr = 0;
  for (let i = 0; i < 5; i++) wr = Math.max(wr, Math.abs(d[i][0] / d[0][0] - want[i]));
  ok('正十二面体 5 档比值 = a·{1,φ,φ√2,φ²,φ√3}', wr <= 2e-4, 'maxΔ=' + wr.toExponential(3));
  const ic = PK.chordSpectrumOf('Icosahedron', 1e-3);
  ok('正二十面体 3 档 [30,30,6]', ic.length === 3 && ic[2][1] === 6, JSON.stringify(ic.map(t => t[1])));
  /* 最短一档 = 棱数（仅限等棱多面体；约翰逊族里 J84/J88 等棱长散布 ~5e-4，
     它们的最短档并不等于棱数，这是数据本身的性质，不是 bug） */
  let badN = 0, cnt = 0;
  PK.ALLKEYS.forEach(function (k) {
    const V2 = PK.ITEMS[k].v, E2 = PK.edgesOfF(PK.ITEMS[k].f);
    let mn = Infinity, mx = 0;
    E2.forEach(function (e) {
      const L = Math.hypot(V2[e[0]][0] - V2[e[1]][0], V2[e[0]][1] - V2[e[1]][1], V2[e[0]][2] - V2[e[1]][2]);
      if (L < mn) mn = L;
      if (L > mx) mx = L;
    });
    if (mx / mn < 1.001) {
      cnt++;
      if (PK.chordSpectrumOf(k, 1e-3)[0][1] !== E2.length) badN++;
    }
  });
  ok('等棱多面体（' + cnt + ' 个）：最短弦那一档的条数 = 棱数 E', badN === 0, badN + ' 个不符');
  ok('等棱多面体共 138 个', cnt === 138, cnt);
})();

sec('[A3] 拓扑统计');
(function () {
  const t = PK.statsOf('Tetrahedron');
  ok('正四面体 V/E/F = 4/6/4', t.V === 4 && t.E === 6 && t.F === 4, t.V + '/' + t.E + '/' + t.F);
  near('正四面体 欧拉 χ = 2', t.chi, 2, 1e-12);
  const d = PK.statsOf('Dodecahedron');
  ok('正十二面体 V/E/F = 20/30/12', d.V === 20 && d.E === 30 && d.F === 12, d.V + '/' + d.E + '/' + d.F);
  near('正十二面体 χ = 2', d.chi, 2, 1e-12);
  ok('正十二面体 面型 = 12 个五边形', JSON.stringify(PK.faceHist(PK.ITEMS.Dodecahedron.f)) === '{"5":12}');
  const f = PK.statsOf('TruncatedIcosahedron');
  ok('截角二十面体（足球）V/E/F = 60/90/32', f.V === 60 && f.E === 90 && f.F === 32,
    f.V + '/' + f.E + '/' + f.F);
  ok('足球面型 = 12 五边形 + 20 六边形',
    JSON.stringify(PK.faceHist(PK.ITEMS.TruncatedIcosahedron.f)) === '{"5":12,"6":20}',
    JSON.stringify(PK.faceHist(PK.ITEMS.TruncatedIcosahedron.f)));
  /* 开普勒-庞索 4 个立体：SSD / GD 是 {5,5/2} {5,5} 型 ⇒ χ = 12−30+12 = −6；
     GSD (V=20,F=12) 与 GI (V=12,F=20) ⇒ χ = 20−30+12 = 2 */
  let not2 = [], kpChi = {};
  PK.ALLKEYS.forEach(function (k) {
    const st = PK.statsOf(k);
    if (PK.ITEMS[k].fam === 'kepler') kpChi[k] = st.chi;
    else if (st.chi !== 2) not2.push(k);
  });
  ok('凸多面体 ' + (PK.ALLKEYS.length - Object.keys(kpChi).length) + ' 个欧拉 χ 均为 2（球面拓扑）',
    not2.length === 0, not2.slice(0, 6).join(' '));
  ok('开普勒-庞索 4 个：SSD/GD 的 χ = −6，GSD/GI 的 χ = 2',
    Object.keys(kpChi).length === 4 &&
    kpChi.SmallStellatedDodecahedron === -6 && kpChi.GreatDodecahedron === -6 &&
    kpChi.GreatStellatedDodecahedron === 2 && kpChi.GreatIcosahedron === 2,
    JSON.stringify(kpChi));
  /* 全库弦数 */
  let tot = 0;
  PK.ALLKEYS.forEach(function (k) { tot += PK.statsOf(k).chords; });
  ok('全库弦数合计 = 72339', tot === 72339, tot);
  ok('族序照 nb 菜单（Platonic 起、Johnson 末）',
    PK.FAMS[0].id === 'platonic' && PK.FAMS[8].id === 'johnson',
    PK.FAMS.map(f => f.id).join('>'));
  ok('金字塔族排在棱柱族之前（与 nb 菜单一致）',
    PK.FAMS.findIndex(f => f.id === 'pyramid') < PK.FAMS.findIndex(f => f.id === 'prism'));
})();

/* =====================================================================
   B 区：相机与投影
   ===================================================================== */
sec('[B1] nb 默认视角 = 沿 z 轴正交、up=+y、包围盒居中');
(function () {
  const c = PK.orthoCamAt('Dodecahedron', 550, 450, PK.PAD, 1.0);
  ok('正交标志', c.ortho === true);
  near('scale = 226.403702958', c.scale, 226.403702958, 1e-8);
  ok('右基 s = (+1,0,0)', Math.abs(c.s[0] - 1) < 1e-12 && Math.abs(c.s[1]) < 1e-12 && Math.abs(c.s[2]) < 1e-12);
  ok('上基 u = (0,+1,0)', Math.abs(c.u[0]) < 1e-12 && Math.abs(c.u[1] - 1) < 1e-12 && Math.abs(c.u[2]) < 1e-12);
  ok('前基 f = (0,0,−1)', Math.abs(c.f[0]) < 1e-12 && Math.abs(c.f[1]) < 1e-12 && Math.abs(c.f[2] + 1) < 1e-12);
  ok('eye 在 target 正上方', Math.abs(c.eye[0] - c.target[0]) < 1e-12 &&
    Math.abs(c.eye[1] - c.target[1]) < 1e-12 && c.eye[2] > c.target[2]);
  near('780×640 scale = 321.996377541', PK.orthoScaleOf('Dodecahedron', 780, 640, PK.PAD, 1), 321.996377541, 1e-8);
  /* 正交下屏幕坐标与深度 zv 的闭式 */
  const p = [0.3, -0.2, 0.5];
  const sp = PK.projOf(c, p);
  near('正交 sx = W/2 + (x−cx)·scale', sp[0], 550 / 2 + (p[0] - c.target[0]) * c.scale, 1e-9);
  near('正交 sy = H/2 − (y−cy)·scale', sp[1], 450 / 2 - (p[1] - c.target[1]) * c.scale, 1e-9);
  near('深度 zv = eye_z − z', sp[2], c.eye[2] - p[2], 1e-9);
})();

sec('[B2] currentCam：yaw=pit=0 走严格正交，否则走透视');
(function () {
  S.yaw = 0; S.pit = 0; S.zom = 1;
  ok('yaw=pit=0 ⇒ ortho', PK.currentCam(780, 640).ortho === true);
  S.yaw = -45; S.pit = 25;
  const c2 = PK.currentCam(780, 640);
  ok('自由视角 ⇒ 透视', c2.ortho === false);
  /* 透视焦距反解：与正交同大 ⇒ fovY = 2·atan((H/2)/focal) */
  normalFocal: {
    const ext = PK.maxExtent(S.poly), sc = PK.orthoScaleOf(S.poly, 780, 640, PK.PAD, 1);
    near('焦距 = scale × (2.9×跨度)', c2.focal, sc * (2.9 * ext), 1e-6,
      'ext=' + ext.toFixed(6));
  }
  near('fovY 与 focal 自洽', c2.focal, (640 / 2) / Math.tan(c2.fovY * Math.PI / 360), 1e-6);
  S.yaw = 0; S.pit = 0; S.zom = 1;
})();

/* =====================================================================
   C 区：画家排序
   ===================================================================== */
sec('[C1] 画家排序（远→近，同深度弦在前）');
(function () {
  const rows = PK.painterOrderAt('Cube', 780, 640);
  const nCh = PK.chordsOf(8).length, nF = PK.ITEMS.Cube.f.length;
  ok('图元数 = 28 弦 + 6 面 = 34', rows.length === nCh + nF, rows.length);
  let mono = true;
  for (let i = 1; i < rows.length; i++) if (rows[i][0] > rows[i - 1][0] + 1e-12) { mono = false; break; }
  ok('深度非升（远的先画）', mono);
  /* 同深度时弦（kind=0）必须排在面（kind=1）之前 */
  let pairOK = true;
  for (let i = 1; i < rows.length; i++) {
    if (Math.abs(rows[i][0] - rows[i - 1][0]) < 1e-12 && rows[i - 1][1] === 1 && rows[i][1] === 0) pairOK = false;
  }
  ok('同深度时弦排在面之前', pairOK);
  /* 最深一项必是弦，且通往世界 z 最低的顶点 */
  const V = PK.ITEMS.Cube.v;
  let zmin = V[0][2], vmin = 0;
  for (let i = 1; i < V.length; i++) if (V[i][2] < zmin) { zmin = V[i][2]; vmin = i; }
  const cc = PK.chords('Cube');
  ok('最深一项是弦', rows[0][1] === 0);
  ok('最深项通往世界 z 最低的顶点 #' + vmin,
    cc[rows[0][2]][0] === vmin || cc[rows[0][2]][1] === vmin,
    JSON.stringify(cc[rows[0][2]]));
  /* 正十二面体：深度最大项必含最远顶点 */
  const rd = PK.painterOrderAt('Dodecahedron', 780, 640);
  const Vd = PK.ITEMS.Dodecahedron.v;
  let z2 = Vd[0][2], v2 = 0;
  for (let i = 1; i < Vd.length; i++) if (Vd[i][2] < z2) { z2 = Vd[i][2]; v2 = i; }
  const cd = PK.chords('Dodecahedron');
  ok('正十二面体最深弦通往 z 最低顶点 #' + v2,
    cd[rd[0][2]][0] === v2 || cd[rd[0][2]][1] === v2, JSON.stringify(cd[rd[0][2]]));
  ok('primsOf 弦在前、面在后',
    PK.primsOf('Cube', false)[0].kind === 'chord' && PK.primsOf('Cube', false)[28].kind === 'face');
  /* onlyEdge 只让「弦那一段」用棱替代（面仍照常加入）：12 棱 + 6 面 = 18 */
  const pe = PK.primsOf('Cube', true);
  ok('primsOf(onlyEdge=true) 弦段只用 12 条棱（12 棱 + 6 面 = 18）',
    pe.length === 18 && pe.slice(0, 12).every(p => p.kind === 'chord') &&
    pe.slice(12).every(p => p.kind === 'face'), pe.length);
  const edc = PK.edges('Cube'), V3 = PK.ITEMS.Cube.v;
  ok('primsOf(onlyEdge=true) 的弦段端点就是棱的端点',
    pe.slice(0, 12).every(function (p, i) {
      const e = edc[i];
      return Math.abs(p.pts[0][0] - V3[e[0]][0]) < 1e-12 &&
        Math.abs(p.pts[0][1] - V3[e[0]][1]) < 1e-12 &&
        Math.abs(p.pts[1][0] - V3[e[1]][0]) < 1e-12 &&
        Math.abs(p.pts[1][1] - V3[e[1]][1]) < 1e-12;
    }));
})();

/* =====================================================================
   D 区：DOM 绑定
   ===================================================================== */
sec('[D1] 控件全部绑定到桩元素');
(function () {
  const missing = ALL_IDS.filter(function (id) { return !ELS[id]; });
  ok('65 个 id 全部建出桩元素', missing.length === 0, missing.join(' '));
  ok('选择器组齐全（data-preset 6 / data-opa 5 / data-cam 4 / .card h2 6）',
    PREB.length === 6 && OPAB.length === 5 && CAMB.length === 4 && HEADS.length === 6);
})();

sec('[D2] 选择器填充 / setPoly 写读数');
(function () {
  ok('族下拉填充 = 9 项', ELS.selFam._kids.length === 9, ELS.selFam._kids.length);
  ok('默认多面体 = Dodecahedron', S.poly === 'Dodecahedron', S.poly);
  ok('polyTag 写入中文名', String(ELS.polyTag.textContent).length > 0, ELS.polyTag.textContent);
  ok('bPoly 写出 V 与弦数', /C\(20,2\)=190/.test(ELS.bPoly.textContent), ELS.bPoly.textContent);
  ok('mMain 读数非空', String(ELS.mMain.innerHTML).indexOf('欧拉') >= 0);
  ok('弦长谱表非空', String(ELS.spTab.innerHTML).indexOf('<tr>') >= 0);
  ok('谱注写「共 190 条弦」', /190/.test(ELS.spNote.innerHTML), ELS.spNote.innerHTML.slice(0, 60));
  ok('eqBox 含 nb 原文关键字 Subsets',
    String(ELS.eqBox.innerHTML).indexOf('Subsets') >= 0);
  ok('eqNote 含「正交投影」说明', String(ELS.eqNote.innerHTML).indexOf('正交投影') >= 0);
  /* 切到立方体 */
  PK.setPoly('Cube');
  ok('切到 Cube 后 polyTag 更新', ELS.polyTag.textContent !== '', ELS.polyTag.textContent);
  ok('切到 Cube 后 bPoly = C(8,2)=28', /C\(8,2\)=28/.test(ELS.bPoly.textContent), ELS.bPoly.textContent);
  ok('切到 Cube 后 selFam 值同步', ELS.selFam.value === PK.ITEMS.Cube.fam, ELS.selFam.value);
  ok('切到 Cube 后 selPoly 值同步', ELS.selPoly.value === 'Cube', ELS.selPoly.value);
  /* 桩元素的 innerHTML 是普通属性，不会清 _kids ⇒ 用「增量」判断。
     change handler 内部会调两次 fillPolySelect（自身一次 + setPoly 一次），
     所以增量应是该族键数的整数倍。 */
  ok('切族后下拉子项数 = 该族键数的整数倍', (function () {
    const n0 = ELS.selPoly._kids.length;
    ELS.selFam.value = 'johnson';
    ELS.selFam._fire('change');
    const jh = PK.FAMS.find(f => f.id === 'johnson');
    const d = ELS.selPoly._kids.length - n0;
    return d > 0 && d % jh.keys.length === 0;
  })(), 'johnson 每批 92 项');
  ok('切族后 selPoly 首批值 = 该族首键', ELS.selPoly._kids.some(function (o) {
    return o.value === PK.FAMS.find(f => f.id === 'johnson').keys[0];
  }), PK.FAMS.find(f => f.id === 'johnson').keys[0]);
  PK.setPoly('Dodecahedron');
})();

/* =====================================================================
   E 区：交互
   ===================================================================== */
sec('[E1] 滑块 / 复选框回写状态');
(function () {
  ELS.sTp.value = '0.85'; ELS.sTp._fire('input');
  near('拖面透明度滑块 ⇒ S.tpoly', S.tpoly, 0.85, 1e-12);
  near('vTp 联动显示', Number(ELS.vTp.value), 0.85, 1e-12);
  ELS.sTl.value = '0.3'; ELS.sTl._fire('input');
  near('拖线透明度滑块 ⇒ S.tlines', S.tlines, 0.3, 1e-12);
  ELS.sYaw.value = '35'; ELS.sYaw._fire('input');
  near('拖 yaw 滑块 ⇒ S.yaw', S.yaw, 35, 1e-12);
  ELS.sYaw.value = '999'; ELS.sYaw._fire('input');
  near('yaw 超范围被夹到 180', S.yaw, 180, 1e-12);
  ELS.sPit.value = '-40'; ELS.sPit._fire('input');
  near('拖 pit 滑块 ⇒ S.pit', S.pit, -40, 1e-12);
  ELS.sZom.value = '1.6'; ELS.sZom._fire('input');
  near('拖 zoom 滑块 ⇒ S.zom', S.zom, 1.6, 1e-12);
  ELS.sSpd.value = '2.5'; ELS.sSpd._fire('input');
  near('拖速度滑块 ⇒ S.spd', S.spd, 2.5, 1e-12);
  /* 数字框 change 路径 */
  ELS.vTp.value = '0.25'; ELS.vTp._fire('change');
  near('数字框 change ⇒ S.tpoly', S.tpoly, 0.25, 1e-12);
  /* 复选框 */
  ELS.ckDots.checked = true; ELS.ckDots._fire('change');
  ok('勾选顶点 ⇒ S.dots', S.dots === true);
  ELS.ckDepth.checked = false; ELS.ckDepth._fire('change');
  ok('取消按深度着色 ⇒ S.depthCol = false', S.depthCol === false);
  ELS.ckOnlyEdge.checked = true; ELS.ckOnlyEdge._fire('change');
  ok('勾选「只画棱」⇒ S.onlyEdge', S.onlyEdge === true);
  ELS.ckOnlyEdge.checked = false; ELS.ckOnlyEdge._fire('change');
  ELS.ckFace.checked = false; ELS.ckFace._fire('change');
  ok('取消画面 ⇒ S.showFace = false', S.showFace === false);
  ELS.ckFace.checked = true; ELS.ckFace._fire('change');
  /* 取色器 */
  ELS.cFace.value = '#ff0000'; ELS.cFace._fire('input');
  ok('面颜色写入', S.faceCol === '#ff0000', S.faceCol);
  ELS.cLine.value = '#00ff00'; ELS.cLine._fire('input');
  ok('线颜色写入', S.lineCol === '#00ff00', S.lineCol);
  PK.resetAll();
})();

sec('[E2] 鼠标拖拽 / 滚轮 / 双击');
(function () {
  const cv = ELS.cvMain;
  S.yaw = 0; S.pit = 0;
  cv._fire('pointerdown', { clientX: 100, clientY: 100, pointerId: 1, preventDefault() { } });
  cv._fire('pointermove', { clientX: 200, clientY: 130, preventDefault() { } });
  near('横拖 100px ⇒ yaw = −42（0.42°/px）', S.yaw, -42, 1e-9);
  near('纵拖 30px ⇒ pit = +10.8（0.36°/px）', S.pit, 10.8, 1e-9);
  ok('拖拽时 bCam 显示「自由旋转」', ELS.bCam.textContent === '自由旋转', ELS.bCam.textContent);
  near('yaw 滑块联动', Number(ELS.sYaw.value), -42, 1e-9);
  cv._fire('pointerup', {});
  cv._fire('pointermove', { clientX: 300, clientY: 300, preventDefault() { } });
  near('抬起后再移动不再改视角', S.yaw, -42, 1e-9);
  /* 滚轮 */
  const z0 = S.zom;
  cv._fire('wheel', { deltaY: -100, preventDefault() { } });
  ok('上滚放大 8%', Math.abs(S.zom - z0 * 1.08) < 1e-9, S.zom);
  cv._fire('wheel', { deltaY: 100, preventDefault() { } });
  ok('下滚回到原比例', Math.abs(S.zom - z0) < 1e-9, S.zom);
  for (let i = 0; i < 40; i++) cv._fire('wheel', { deltaY: -100, preventDefault() { } });
  near('放大上限夹到 2.4', S.zom, 2.4, 1e-12);
  for (let i = 0; i < 60; i++) cv._fire('wheel', { deltaY: 100, preventDefault() { } });
  near('缩小下限夹到 0.4', S.zom, 0.4, 1e-12);
  cv._fire('dblclick', {});
  ok('双击复位到 nb 视角', S.yaw === 0 && S.pit === 0 && S.zom === 1, S.yaw + '/' + S.pit + '/' + S.zom);
})();

sec('[E3] 预设按钮 / 视角按钮 / 透明度按钮');
(function () {
  CAMB.forEach(function (b) { b._fire('click'); });
  ok('data-cam 四个按钮都能点（last=iso）', Math.abs(S.yaw + 45) < 1e-9 && Math.abs(S.pit - 25) < 1e-9,
    S.yaw + '/' + S.pit);
  ELS.bCamNb._fire('click');
  ok('「nb 默认」按钮 ⇒ 严格正交', S.yaw === 0 && S.pit === 0 && S.zom === 1);
  PREB.forEach(function (b) { b._fire('click'); });
  ok('data-preset 六个按钮都能切（last=SmallStellatedDodecahedron）',
    S.poly === 'SmallStellatedDodecahedron', S.poly);
  OPAB.forEach(function (b) { b._fire('click'); });
  ok('data-opa 五个按钮都能设（last=1,0）', S.tpoly === 1 && S.tlines === 0,
    S.tpoly + '/' + S.tlines);
  OPAB[0]._fire('click');
  ok('「半透明」预设 = 0.5/1', S.tpoly === 0.5 && S.tlines === 1);
  PK.resetAll();
})();

sec('[E4] 播放 / 循环 / 进度条 / 键盘 / 折叠');
(function () {
  ok('初始未播放', S.spin === false);
  ELS.bPlay._fire('click');
  ok('点播放 ⇒ S.spin = true', S.spin === true);
  ok('按钮文案变为暂停', /暂停/.test(ELS.bPlay.textContent), ELS.bPlay.textContent);
  ELS.bPlay._fire('click');
  ok('再点 ⇒ 停', S.spin === false);
  /* 循环开关：DEF.loop 的初值是 true，所以先读初值再翻转 */
  const loop0 = S.loop;
  ELS.bLoop._fire('click');
  ok('循环开关翻转一次', S.loop === !loop0, S.loop);
  ELS.bLoop._fire('click');
  ok('再翻回来', S.loop === loop0, S.loop);
  /* 进度条点击：clientX=200 / width=400 ⇒ phase=0.5 ⇒ yaw=0 */
  ELS.bar._fire('click', { clientX: 200 });
  near('进度条 50% ⇒ phase = 0.5', S.phase, 0.5, 1e-9);
  near('⇒ yaw = 0', S.yaw, 0, 1e-9);
  ok('⇒ pit 抬到 18（避免正对）', Math.abs(S.pit - 18) < 1e-9, S.pit);
  /* 键盘 */
  S.poly = 'Cube';
  win._fire('keydown', { key: 'ArrowRight', target: { tagName: 'BODY' }, preventDefault() { } });
  ok('→ 键切下一个多面体', S.poly !== 'Cube', S.poly);
  win._fire('keydown', { key: 'ArrowLeft', target: { tagName: 'BODY' }, preventDefault() { } });
  ok('← 键切回', S.poly === 'Cube', S.poly);
  S.poly = PK.ALLKEYS[0];
  win._fire('keydown', { key: 'ArrowLeft', target: { tagName: 'BODY' }, preventDefault() { } });
  ok('← 在首项回环到末项', S.poly === PK.ALLKEYS[PK.ALLKEYS.length - 1], S.poly);
  win._fire('keydown', { key: 'r', target: { tagName: 'BODY' }, preventDefault() { } });
  ok('r 键复位', S.poly === PK.DEF.poly, S.poly);
  /* 输入框内的按键不触发 */
  const before = S.poly;
  win._fire('keydown', { key: 'ArrowRight', target: { tagName: 'INPUT' }, preventDefault() { } });
  ok('焦点在 INPUT 时方向键不切多面体', S.poly === before, S.poly);
  /* 折叠 */
  HEADS[0]._fire('click');
  ok('点卡头 ⇒ 父卡折叠', HEADS[0].parentNode.classList.contains('fold'));
  HEADS[0]._fire('click');
  ok('再点 ⇒ 展开', !HEADS[0].parentNode.classList.contains('fold'));
  /* 面板收起 */
  const off0 = doc.body.classList.contains('off');
  ELS.ptoggle._fire('click');
  ok('面板收起开关翻转', doc.body.classList.contains('off') !== off0);
  ELS.ptoggle._fire('click');
  /* 窗口缩放不抛 */
  let threw = null;
  try { win._fire('resize', {}); } catch (e) { threw = e.message; }
  ok('resize 事件不抛异常', threw === null, threw);
  PK.resetAll();
})();

sec('[E5] 帧步进 step()');
(function () {
  S.poly = 'Cube';
  PK.step(1);
  ok('step(1) 前进一个', S.poly === PK.ALLKEYS[PK.ALLKEYS.indexOf('Cube') + 1], S.poly);
  PK.step(-1);
  ok('step(-1) 退回', S.poly === 'Cube', S.poly);
  S.poly = PK.ALLKEYS[0];
  PK.step(-1);
  ok('首项 step(-1) 环绕到末项', S.poly === PK.ALLKEYS[PK.ALLKEYS.length - 1], S.poly);
  PK.resetAll();
})();

/* =====================================================================
   F 区：绘制
   ===================================================================== */
sec('[F1] 主图 / 缩略图确实产生绘制调用');
(function () {
  const ctx = ELS.cvMain._ctx;
  const n0 = ctx._calls.length;
  S.dots = true;                 /* 顶点小球默认开，但前面的用例可能改过状态 */
  PK.drawMain();
  const n1 = ctx._calls.length;
  ok('drawMain 产生绘制调用（' + (n1 - n0) + ' 次）', n1 > n0 + 50, n1 - n0);
  ok('画布已被定尺寸（550:450 比例）',
    ELS.cvMain.width > 0 && Math.abs(ELS.cvMain.width / ELS.cvMain.height - 550 / 450) < 0.02,
    ELS.cvMain.width + '×' + ELS.cvMain.height);
  ok('有 fill/closePath（画了多边形）',
    ctx._calls.some(c => c[0] === 'fill') && ctx._calls.some(c => c[0] === 'closePath'));
  /* 桩里 beginPath 走的是 noop 分支（记 'noop'），所以按 moveTo/lineTo 数弦 */
  const nMove = ctx._calls.filter(c => c[0] === 'moveTo').length;
  const nLine = ctx._calls.filter(c => c[0] === 'lineTo').length;
  ok('有 moveTo + lineTo（画了弦，moveTo=' + nMove + ' lineTo=' + nLine + '）',
    nMove > 100 && nLine > 100, nMove + '/' + nLine);
  ok('有 createRadialGradient（画了顶点小球）',
    ctx._calls.some(c => c[0] === 'createRadialGradient') || !S.dots);
  /* 五张缩略图 */
  let drew = 0;
  for (let i = 0; i < 5; i++) {
    const c2 = ELS['cvQ' + i]._ctx, m0 = c2._calls.length;
    PK.drawSeq();
    if (c2._calls.length > m0 || c2._calls.length > 50) drew++;
  }
  ok('drawSeq 覆盖 5 张缩略图', drew === 5, drew);
  ok('缩略图内容 = 5 个不同多面体', PK.SEQKEYS.length === 5, PK.SEQKEYS.join(','));
  /* 换到弦最密的足球，绘制调用应显著增多 */
  S.poly = 'Cube'; PK.drawMain();
  const a = ctx._calls.length;
  S.poly = 'TruncatedIcosahedron'; PK.drawMain();
  const b = ctx._calls.length;
  ok('足球（1770 条弦）的绘制调用多于立方体（28 条）', b - a > 1500, (b - a) + ' 次');
  PK.resetAll();
})();

sec('[F2] renderAt 离屏渲染');
(function () {
  const cv = PK.renderAt(0.25, 200, 160);
  ok('返回画布且尺寸 = 200×160', cv && cv.width === 200 && cv.height === 160,
    cv && cv.width + '×' + cv.height);
  const c1 = cv.getContext('2d')._calls.length;
  ok('离屏画布有绘制调用（' + c1 + '）', c1 > 30, c1);
  const a = PK.renderAt(0.0, 200, 160).getContext('2d')._calls.length;
  const b = PK.renderAt(0.5, 200, 160).getContext('2d')._calls.length;
  ok('不同相位都画得出来', a > 30 && b > 30, a + '/' + b);
})();

sec('[F3] 「线穿透面」开关（弦是否排在面之后画）');
(function () {
  const cv = DS.mkCanvas('_probe_' + Date.now());
  const ctx = cv._ctx;
  const cam = PK.orthoCamAt('Dodecahedron', 400, 328, PK.PAD, 1);
  function strokesAfterLastFill() {
    ctx._calls.length = 0;
    PK.paintInto(ctx, 'Dodecahedron', cam, 400, 328, true);
    const names = ctx._calls.map(c => c[0]);
    const lf = names.lastIndexOf('fill');
    return lf < 0 ? -1 : names.slice(lf + 1).filter(n => n === 'stroke').length;
  }
  S.lineTop = true;
  const on = strokesAfterLastFill();
  ok('开：190 条弦全部排到所有面之后画（末个面之后 ' + on + ' 次 stroke）', on >= 190, on);
  S.lineTop = false;
  const off = strokesAfterLastFill();
  ok('关：按画家算法混排，末个面之后只剩少数弦（' + off + ' < 190）', off >= 0 && off < 190, off);
  S.lineTop = true;
  const ckb = ELS.ckLineTop;
  ckb.checked = false; ckb._fire('change');
  ok('复选框能关掉「线穿透面」', S.lineTop === false);
  ckb.checked = true; ckb._fire('change');
  ok('复选框能打开', S.lineTop === true);
  ok('DEF 默认「线穿透面」为开', PK.DEF.lineTop === true);
  /* 缩略图不能污染这两个开关 */
  S.onlyEdge = true; S.lineTop = true;
  PK.drawSeq();
  ok('drawSeq 不污染 S.onlyEdge', S.onlyEdge === true);
  ok('drawSeq 不污染 S.lineTop', S.lineTop === true);
  S.onlyEdge = false; S.lineTop = true;
})();

/* =====================================================================
   H 区：状态同步（G 区 GIF 在末尾异步跑）
   ===================================================================== */
sec('[H1] syncAll / refreshReadouts / resetAll');
(function () {
  S.yaw = -90; S.pit = 40; S.zom = 2; S.tpoly = 0.2; S.tlines = 0.7; S.spd = 1.5;
  PK.syncAll();
  near('syncAll 把 yaw 推回滑块', Number(ELS.sYaw.value), -90, 1e-12);
  near('syncAll 把 pit 推回滑块', Number(ELS.vPit.value), 40, 1e-12);
  near('syncAll 把 zoom 推回滑块', Number(ELS.vZom.value), 2, 1e-12);
  near('syncAll 把 spd 推回滑块', Number(ELS.sSpd.value), 1.5, 1e-12);
  ok('syncAll 让 bCam 显示「自由旋转」', ELS.bCam.textContent === '自由旋转');
  S.tpoly = 0.9; PK.refreshReadouts();
  ok('refreshReadouts 不抛异常且写了 mMain', String(ELS.mMain.innerHTML).length > 30);
  PK.resetAll();
  ok('resetAll 回到默认多面体 Dodecahedron', S.poly === 'Dodecahedron', S.poly);
  near('resetAll 复位 yaw', S.yaw, 0, 1e-12);
  near('resetAll 复位 tpoly = 0.5', S.tpoly, 0.5, 1e-12);
  near('resetAll 复位 tlines = 1', S.tlines, 1, 1e-12);
  ok('resetAll 让 bCam 显示 nb 默认（正交）', ELS.bCam.textContent === 'nb 默认（正交）', ELS.bCam.textContent);
  /* DEF 与 nb 原文一致 */
  ok('默认多面体 = nb 的 "Dodecahedron"', PK.DEF.poly === 'Dodecahedron');
  near('默认面透明度 = nb 的 tpoly = 0.5', PK.DEF.tpoly, 0.5, 1e-12);
  near('默认线透明度 = nb 的 tlines = 1', PK.DEF.tlines, 1, 1e-12);
})();

/* =====================================================================
   G 区：GIF（异步）
   ===================================================================== */
sec('[G1] 调色板 / LZW / GIF89a 往返');
(async function () {
  ok('buildPalette 返回 ≤256 色', (function () {
    const d = new Uint8ClampedArray(4 * 4);
    [[255, 0, 0], [255, 0, 0], [0, 255, 0], [0, 0, 255]].forEach(function (c, i) {
      d[i * 4] = c[0]; d[i * 4 + 1] = c[1]; d[i * 4 + 2] = c[2]; d[i * 4 + 3] = 255;
    });
    const p = PK.buildPalette([d], 256);
    return p.length >= 1 && p.length <= 256 && p.some(c => c[0] > 200 && c[1] < 60);
  })());

  /* LZW 往返 */
  (function () {
    const cases = [Uint8Array.from([0, 1, 2, 3, 4, 5, 6, 7, 7, 6, 5]),
      Uint8Array.from(new Array(300).fill(3)),
      Uint8Array.from(Array.from({ length: 200 }, (_, i) => i & 15))];
    cases.forEach(function (px, ci) {
      const dec = GIFD.lzwDecode(new Uint8Array(PK.lzwEncode(px, 4)), 4);
      let same = dec.length === px.length;
      if (same) for (let i = 0; i < px.length; i++) if (dec[i] !== px[i]) { same = false; break; }
      ok('LZW 往返一致（第 ' + (ci + 1) + ' 组，' + px.length + ' 字节）', same);
    });
  })();

  /* encodeGif → gifDecode 逐像素 */
  (function () {
    const W = 24, H = 16, N = 4, frames = [];
    for (let f = 0; f < N; f++) {
      const d = new Uint8ClampedArray(W * H * 4);
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
        const i = (y * W + x) * 4;
        if (y === f * 3) { d[i] = 255; d[i + 1] = 0; d[i + 2] = 0; }
        else if (x < 8) { d[i] = 0; d[i + 1] = 0; d[i + 2] = 200; }
        else { d[i] = 255; d[i + 1] = 255; d[i + 2] = 255; }
        d[i + 3] = 255;
      }
      frames.push(d);
    }
    const blob = PK.encodeGif(frames, W, H, 8);
    ok('产出 image/gif 且非空', blob.size > 100 && blob.type === 'image/gif', blob.type + ' ' + blob.size);
    const g = GIFD.gifDecode(Buffer.from(blob._bytes));
    ok('签名 = GIF89a', g.sig === 'GIF89a', g.sig);
    ok('逻辑屏幕 = ' + W + '×' + H, g.W === W && g.H === H, g.W + '×' + g.H);
    ok('帧数 = ' + N, g.frames.length === N, g.frames.length);
    ok('NETSCAPE2.0 无限循环', g.loop === 1);
    let worst = 0;
    for (let f = 0; f < N; f++) {
      const fr = g.frames[f];
      for (let k = 0; k < W * H; k++) {
        const c = fr.pal[fr.idx[k]], i = k * 4;
        worst = Math.max(worst, Math.abs(c[0] - frames[f][i]), Math.abs(c[1] - frames[f][i + 1]),
          Math.abs(c[2] - frames[f][i + 2]));
      }
    }
    ok('解码回像素误差 ≤ 12', worst <= 12, 'worst=' + worst);
  })();

  /* gifFramesOf 的形状 */
  (function () {
    const fr = PK.gifFramesOf(60, 45, 3);
    ok('gifFramesOf 返回 3 帧', fr.length === 3, fr.length);
    ok('每帧是长度 W*H*4 的像素数组（不是 ImageData）',
      fr[0] && fr[0].length === 60 * 45 * 4 && fr[0].data === undefined,
      fr[0] && fr[0].constructor && fr[0].constructor.name + ' len=' + (fr[0] && fr[0].length));
    ok('像素数组是定长整型', fr[0] instanceof Uint8ClampedArray || fr[0] instanceof Uint8Array);
  })();

  /* 完整 gifPrepOne（880×720×30）—— 顺带守住「必须是 await 过的字符串」这个坑 */
  try {
    const t0 = Date.now();
    const meta = await PK.gifPrepOne();
    const ms = Date.now() - t0;
    ok('gifPrepOne 返回结构含 name/w/h/frames/bytes/b64len',
      typeof meta.name === 'string' && meta.w === PK.GIFW && meta.h === PK.GIGH &&
      meta.frames === PK.GIFF && meta.bytes > 100 && meta.b64len > 0, JSON.stringify(meta));
    ok('b64len 与 bytes 自洽（ceil(bytes/3)×4）',
      meta.b64len === Math.ceil(meta.bytes / 3) * 4, meta.b64len + ' vs ' + (Math.ceil(meta.bytes / 3) * 4));
    const head = PK.gifChunk(0, 6);
    ok('gifChunk 返回字符串且首 6 位 = R0lGOD', head === 'R0lGOD', head);
    const whole = PK.gifChunk(0, meta.b64len);
    ok('分片重组长度 = b64len', whole.length === meta.b64len, whole.length + ' vs ' + meta.b64len);
    const buf = Buffer.from(whole, 'base64');
    ok('base64 解出完整 GIF（字节数 = bytes）', buf.length === meta.bytes, buf.length + ' vs ' + meta.bytes);
    const g = GIFD.gifDecode(buf);
    ok('重组产物是合法 GIF89a 且有 ' + meta.frames + ' 帧',
      g.sig === 'GIF89a' && g.frames.length === meta.frames, g.sig + ' ' + g.frames.length);
    ok('尺寸 = ' + PK.GIFW + '×' + PK.GIGH, g.W === PK.GIFW && g.H === PK.GIGH, g.W + '×' + g.H);
    ok('体积 < 6 MB', meta.bytes < 6 * 1024 * 1024, (meta.bytes / 1048576).toFixed(2) + ' MB');
    console.log('   （' + PK.GIFF + ' 帧 ' + PK.GIFW + '×' + PK.GIGH + ' GIF 用时 ' + ms +
      ' ms，' + (meta.bytes / 1048576).toFixed(2) + ' MB）');
    PK.gifClear();
    ok('gifClear 后分片为空', PK.gifChunk(0, 8) === '', PK.gifChunk(0, 8));
  } catch (e) {
    ok('gifPrepOne 未抛异常', false, e.message);
  }

  console.log('\n' + '='.repeat(70));
  console.log('通过 ' + okN + ' 项，失败 ' + bad.length + ' 项');
  if (bad.length) { bad.forEach(b => console.log('  ✗', b)); process.exit(1); }
  console.log('全部通过 ✓');
})();
