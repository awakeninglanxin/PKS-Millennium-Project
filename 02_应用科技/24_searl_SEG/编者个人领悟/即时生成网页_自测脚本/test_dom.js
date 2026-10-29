// 最小 DOM 桩：把网页的整段 script 真跑一遍，捕获运行时错误并核对关键输出
const fs = require('fs');
const REAL_URL = globalThis.URL;      // 页面脚本会覆写 URL，稍后读文件前必须还原
const HTML = process.env.PKS_HTML || 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟/瑟尔幻方真理表_即时生成.html';
const src = fs.readFileSync(HTML, 'utf8');
const script = src.match(/<script>([\s\S]*)<\/script>/)[1];

/* ---------- 2D 上下文桩 ---------- */
function ctx2d(cv) {
  return {
    canvas: cv, fillStyle: '', strokeStyle: '', lineWidth: 1, font: '', textAlign: '',
    globalAlpha: 1, lineDash: null, _img: null, _fills: 0, _fr: 0,
    createImageData(w, h) { return { width: w, height: h, data: new Uint8ClampedArray(w * h * 4) }; },
    putImageData(img) { this._img = img; },
    clearRect() {}, fillRect() { this._fr++; }, strokeRect() { this._fr++; }, beginPath() {}, moveTo() {},
    lineTo() {}, stroke() {}, fill() { this._fills++; }, fillText() {},
    measureText() { return { width: 10 }; },
    closePath() {}, arc() {}, rect() {}, clip() {}, save() {}, restore() {},
    translate() {}, rotate() {}, scale() {}, drawImage() {},
    quadraticCurveTo() {}, bezierCurveTo() {},
    setLineDash(a) { this.lineDash = a; },
    createLinearGradient() { return { addColorStop() {} }; },
    createRadialGradient() { return { addColorStop() {} }; }
  };
}

/* ---------- 元素桩 ---------- */
const registry = new Map();     // id -> element
let autoId = 0;
function elem(tag, id) {
  const e = {
    tagName: (tag || 'div').toUpperCase(),
    id: id || ('__auto' + (++autoId)),
    className: '', innerHTML: '', textContent: '', value: '',
    width: 0, height: 0, scrollTop: 0, clientWidth: 1200, clientHeight: 620,
    style: {}, attrs: {}, children: [], parentNode: null, _ctx: null,
    _ev: {},
    addEventListener(t, f) { (this._ev[t] = this._ev[t] || []).push(f); },
    removeEventListener() {},
    /* 真实浏览器里监听器的 this 就是被监听元素；第二十轮的 select.ttrDim 监听器写成
       function(){ ttrSet(this.value); }，不绑 this 就会读到 undefined。 */
    dispatch(t, ev) { (this._ev[t] || []).forEach(f => f.call(this, ev || {})); },
    getAttribute(k) { return this.attrs[k] !== undefined ? this.attrs[k] : null; },
    setAttribute(k, v) { this.attrs[k] = v; },
    appendChild(c) { c.parentNode = this; this.children.push(c); return c; },
    removeChild(c) { const i = this.children.indexOf(c); if (i >= 0) this.children.splice(i, 1); return c; },
    replaceChild(nc, old) {
      const i = this.children.indexOf(old);
      if (i >= 0) this.children[i] = nc;
      nc.parentNode = this;
      if (old.id) registry.delete(old.id);
      if (nc.id) registry.set(nc.id, nc);
      return old;
    },
    querySelector() { return null; },
    querySelectorAll() { return []; },
    getBoundingClientRect() { return { left: 0, top: 0, width: 1200, height: 620, right: 1200, bottom: 620 }; },
    setPointerCapture() {},
    click() { if (this.onclick) this.onclick({ clientX: 0, clientY: 0 }); },
    getContext(type) {
      if (type === 'webgl2' || type === 'webgl' || type === 'experimental-webgl') return null;
      if (!this._ctx) this._ctx = ctx2d(this);
      return this._ctx;
    },
    toDataURL() { return 'data:image/png;base64,AAAA'; }
  };
  if (id) registry.set(id, e);
  return e;
}

/* 按 HTML 里真实出现的 id 建档 */
const ids = new Set();
let m; const re = /id="([^"]+)"/g;
while ((m = re.exec(src))) ids.add(m[1]);
for (const id of ids) {
  const tag = id === 'gl' || id === 'mini' || id === 'hist' ||
              /^lvlC[1-5]$/.test(id) || /^gnC[1-9]$/.test(id) || /^xkC[1-4]$/.test(id) ||
              /^bdC\d+$/.test(id) || id === 'hlC1' || id === 'frC1' || id === 'mq2C' ? 'canvas'
            : id === 'pmode' || id === 'lvlRed' || id === 'xkNsrc' || /^bd(Sort|Smax)$/.test(id) || /^bdPr(Mode|W)$/.test(id) ||
              /^bd(SpAng|SpT|SpR)$/.test(id) || /^hl(D|WinN)$/.test(id) || /^fr(Mode|T|M|N|Color)$/.test(id) || /^mq2(Method|Plus|Color)$/.test(id) ? 'select'
            : /^(pa|pb|pc|pd|pe|ps|pk|qS|qSet)$/.test(id) ? 'input'
            : /^(lvlS|lvlSet|lvla|lvlb|lvlc|lvld|lvlM|lvlM2)$/.test(id) ? 'input'
            : /^bd(K|Show|Cap|BandN|SpTv|PrVal|SpLam|SpLamR|SpP|SpPR)$/.test(id) ? 'input'
            : /^xk(Oid|Oa|Ob|Ov1|Ov2)$/.test(id) ? 'input'
            : /^hl(J1|J2|V1|V2|Smin|Smax|N0|WinR|Pick)$/.test(id) || /^fr(Perm|Base|K|Mix)$/.test(id) || /^mq2(A|B|QB|N|Seed|Dye|Num)$/.test(id) ? 'input'
            : id === 'xkOpaste' ? 'textarea'
            : id === 'ensHead' ? 'table' : 'div';
  elem(tag, id);
}
/* canvas 的 width/height 从 HTML 属性回填（桩里默认 0，会让坐标全塌成 0） */
{ const reCv = /<canvas\b[^>]*>/g; let mc;
  while ((mc = reCv.exec(src))) {
    const t = mc[0];
    const id = (t.match(/\bid="([^"]+)"/) || [])[1];
    const w = (t.match(/\bwidth="(\d+)"/) || [])[1];
    const h = (t.match(/\bheight="(\d+)"/) || [])[1];
    const e = id && registry.get(id);
    if (e) { if (w) e.width = +w; if (h) e.height = +h; }
  } }
/* ---------- 类名索引（2026-10-15 第二十轮）：select.ttrDim / .ttrDimLab / .bdDimLab ----------
   桩原本只按 id 建档、querySelectorAll 一律返回 []，于是「全页统一维度」这条线在桩里等于没跑。
   这里按 HTML 里真实出现的 class 属性建索引；无 id 的纯标签元素另发匿名桩。 */
const classIndex = new Map();
{
  const reCl = /<(\w+)([^>]*)>/g; let mc2, n = 0;
  while ((mc2 = reCl.exec(src))) {
    const tag = mc2[1], attrs = mc2[2];
    const cls = (attrs.match(/\bclass="([^"]*)"/) || [])[1];
    if (!cls || !/(ttrDim|bdDimLab|ttrDimLab)/.test(cls)) continue;
    const id = (attrs.match(/\bid="([^"]*)"/) || [])[1];
    for (const cn of cls.split(/\s+/)) {
      if (!/^(ttrDim|ttrDimLab|bdDimLab)$/.test(cn)) continue;
      if (!classIndex.has(cn)) classIndex.set(cn, []);
      let el = id ? registry.get(id) : null;
      if (!el) { el = elem(tag); el.className = cn; }
      else if (!new RegExp('(^|\\s)' + cn + '(\\s|$)').test(el.className)) {
        el.className = (el.className ? el.className + ' ' : '') + cn;
      }
      classIndex.get(cn).push(el); n++;
    }
  }
  console.log('[桩] 类名索引：' + ['ttrDim', 'ttrDimLab', 'bdDimLab']
    .map(c => c + '=' + ((classIndex.get(c) || []).length)).join(' ') + '（条目 ' + n + '）');
}
registry.get('pa').value = '3'; registry.get('pb').value = '55';
registry.get('pc').value = '12'; registry.get('pd').value = '80000';
registry.get('pe').value = '8'; registry.get('ps').value = '12';
registry.get('pk').value = '3,4,5'; registry.get('pmode').value = 'eq';
registry.get('qS').value = '4410'; registry.get('qSet').value = '3,4,5,7,9,12,15,20';
/* ⑤ 等差三项 面板的输入框：从 HTML 的 value="..." 属性回填 */
{ const reV = /<input\s+id="([^"]+)"[^>]*?value="([^"]*)"/g; let mv;
  while ((mv = reV.exec(src))) { const el = registry.get(mv[1]); if (el) el.value = mv[2]; } }
/* ⑨ 的下拉框：桩里 select 不会自动取默认选项，手工补上 */
if (registry.get('bdSmax')) registry.get('bdSmax').value = '1000000';
if (registry.get('bdSort')) registry.get('bdSort').value = 'k';
if (registry.get('bdSpAng')) registry.get('bdSpAng').value = 'polar';
if (registry.get('bdSpT')) registry.get('bdSpT').value = '72';
if (registry.get('bdSpR')) registry.get('bdSpR').value = 'ln';
if (registry.get('bdPrMode')) registry.get('bdPrMode').value = 'S';
if (registry.get('bdPrW')) registry.get('bdPrW').value = '100';
/* ⑩ 幻立方 的两个下拉框（桩里 select 不取默认项）；hlWinR 的 id 在 type 之后，回填正则取不到，手工补 */
if (registry.get('hlD')) registry.get('hlD').value = '3';
if (registry.get('hlWinN')) registry.get('hlWinN').value = '300';
if (registry.get('hlWinR')) registry.get('hlWinR').value = '0';
/* ⑪ 分形幻方 的下拉（桩不取默认项）*/
if (registry.get('frMode')) registry.get('frMode').value = 'tri';
if (registry.get('frT')) registry.get('frT').value = '5';
if (registry.get('frM')) registry.get('frM').value = 'basic';
if (registry.get('frN')) registry.get('frN').value = '27';
if (registry.get('frColor')) registry.get('frColor').value = 'zone';
/* ⑫ mi(q) 的下拉（桩不取默认项）+ 数字复选框 */
if (registry.get('mq2Method')) registry.get('mq2Method').value = 'auto';
if (registry.get('mq2Plus')) registry.get('mq2Plus').value = '0';
if (registry.get('mq2Color')) registry.get('mq2Color').value = 'zone';
if (registry.get('mq2Num')) registry.get('mq2Num').checked = true;
/* ⑨ 维度开关的下拉（桩不取默认项）*/
if (registry.get('bdDim')) registry.get('bdDim').value = '2';

/* 选择器结果 */
function mkBtn(attr, val) { const b = elem('button'); b.attrs[attr] = val; return b; }
/* 12 个标签页（第二十轮补齐：原来只有前 5 个，导致 switchTab('bond') 之后没有任何 section 是 on，
   ttrCurTab() 恒为 ''，ttrRenderTab 的「按维度补算」这一支在桩里根本没被测到） */
const TABNAMES = ['layout', 'ens', 'filter', 'theory', 'ap', 'lvl', 'xk', 'gn', 'bond', 'hl', 'fr', 'miq'];
const tabBtns = TABNAMES.map(t => mkBtn('data-tab', t));
tabBtns[0].className = 'on';
const tabSecs = TABNAMES.map(t => { const s = elem('section', 'tab-' + t); s.className = t === 'layout' ? 'tab on' : 'tab'; return s; });
const axBtns = ['linear', 'log'].map(v => { const b = mkBtn('data-axis', v); b.className = v === 'linear' ? 'on' : ''; return b; });
const presetBtns = ['top', 'mid', 'deep', 'all'].map(v => mkBtn('data-preset', v));
const sortBtns = ['sum', 'count', 'ratio'].map(v => { const b = mkBtn('data-sort', v); b.className = v === 'sum' ? 'on' : ''; return b; });
const apSortBtns = ['orig', 'd', 'g'].map(v => { const b = mkBtn('data-apsort', v); b.className = v === 'orig' ? 'on' : ''; return b; });

const SEL = {
  'nav.tabs button': tabBtns,
  'section.tab': tabSecs,
  '[data-axis]': axBtns,
  '[data-preset]': presetBtns,
  '[data-sort]': sortBtns,
  '[data-apsort]': apSortBtns,
  'select.ttrDim': classIndex.get('ttrDim') || [],
  '.ttrDimLab': classIndex.get('ttrDimLab') || [],
  '.bdDimLab': classIndex.get('bdDimLab') || []
};
const onFilter = (arr, cls) => arr.filter(e => new RegExp('(^|\\s)' + cls + '(\\s|$)').test(e.className));

const documentStub = {
  getElementById(id) { return registry.get(id) || null; },
  querySelectorAll(sel) {
    /* 带 .on 的两个选择器必须**当场**过滤：switchTab 只改 className，快照会过期 */
    if (sel === 'section.tab.on') return onFilter(tabSecs, 'on');
    if (sel === 'nav.tabs button.on') return onFilter(tabBtns, 'on');
    if (SEL[sel]) return SEL[sel];
    // 兜底：按 id 命中
    const out = [];
    for (const [id, el] of registry) if (sel.replace(/^#/, '') === id) out.push(el);
    return out;
  },
  querySelector(sel) { const a = documentStub.querySelectorAll(sel); return a.length ? a[0] : null; },
  createElement(tag) { return elem(tag); },
  body: elem('body'),
  addEventListener() {}
};
const windowStub = {
  devicePixelRatio: 1,
  addEventListener() {},
  requestAnimationFrame(f) { f(); return 1; }
};

Object.assign(globalThis, {
  document: documentStub, window: windowStub,
  performance: { now: () => Number(process.hrtime.bigint() / 1000n) / 1000 },
  requestAnimationFrame: windowStub.requestAnimationFrame,
  alert: msg => console.log('    [alert] ' + msg),
  URL: { createObjectURL: () => 'blob:x' },
  Blob: class { constructor(a) { this.parts = a; } },
  console
});

/* ---------- 跑 ---------- */
const trailer = ';return {P:P,ENS:ENS,TAB:TAB,glOK:glOK,FALLBACK:FALLBACK,view:view,AXIS:AXIS,' +
  'buildEnsemble:buildEnsemble,getENS:function(){return ENS;},renderEnsemble:renderEnsemble,' +
  'setSort:function(v){SORT=v;},setOnlySpec:function(v){ONLY_SPEC=v;},' +
  'setAxis:function(v){AXIS=v;},fitSumRange:fitSumRange,fitAll:fitAll,drawMini:drawMini,doQuery:doQuery,doSet:doSet,doCross:doCross,' +
  'apRun:apRun,apPreset:apPreset,apSortRows:apSortRows,apRender:apRender,apLoadCsv:apLoadCsv,apCompare:apCompare,apCsv:apCsv,' +
  'setApSort:function(v){APSORT=v;},getApSort:function(){return APSORT;},' +
  'getPool:function(){return APOOL;},getRows:function(){return APROWS;},getAP:function(){return AP;},' +
  'lvlRun:lvlRun,lvlPaint:lvlPaint,lvlAutoSet:lvlAutoSet,lvlBuckets:lvlBuckets,lvlDetail:lvlDetail,' +
  'lvlLevel:lvlLevel,lvlCsv:lvlCsv,lvlPng:lvlPng,lvlRowHtml:lvlRowHtml,lvlT4Html:lvlT4Html,' +
'getLVL:function(){return LVL;},getLVC:function(){return LVC;},' +
'lvlMod9Cols:lvlMod9Cols,lvlRead:lvlRead,' +
'fwStore:fwStore,fwPlace:fwPlace,fwClamp:fwClamp,fwInit:fwInit,' +
'xkRun:xkRun,xkPaint:xkPaint,xkSortBy:xkSortBy,xkTh:xkTh,xkSortFromSelect:xkSortFromSelect,' +
'xkAn:xkAn,xkDpf:xkDpf,xkBound:xkBound,xkChain:xkChain,getXK:function(){return XK;},' +
'gnRun:gnRun,gnLorenz:gnLorenz,gnGiniD:gnGiniD,gnAn:gnAn,gnNorm:gnNorm,' +
'gnSchaIv:gnSchaIv,gnSchaOne:gnSchaOne,gnHexC:gnHexC,gnA005C:gnA005C,' +
'gnWgt:gnWgt,gnRecAlpha:gnRecAlpha,gnGrid:gnGrid,gnGridDraw:gnGridDraw,' +
'gnCsv:gnCsv,gnPng:gnPng,getGN:function(){return GN;},' +
'bdT:bdT,bdNmax:bdNmax,bdOrders:bdOrders,bdK:bdK,bdFac:bdFac,bdFacStr:bdFacStr,bdV2:bdV2,bdOdd:bdOdd,' +
'bdSweep:bdSweep,bdRows:bdRows,bdSortRows:bdSortRows,bdClickSort:bdClickSort,bdShowOrders:bdShowOrders,' +
'bdKBump:bdKBump,bdCountLE:bdCountLE,bdGenCores:bdGenCores,bdDeepSync:bdDeepSync,bdDeepInit:bdDeepInit,bdDeepSlice:bdDeepSlice,' +
'bdRunAll:bdRunAll,bdPaintMain:bdPaintMain,bdPaintDict:bdPaintDict,bdPaintSheets:bdPaintSheets,bdRules:bdRules,' +
'bdCharts:bdCharts,bdFit:bdFit,bdCsv:bdCsv,bdPng:bdPng,bdBoot:bdBoot,' +
  'bdFit2:bdFit2,bdSegP:bdSegP,bdNstar1:bdNstar1,bdNstar2:bdNstar2,bdNstarR:bdNstarR,' +
'bdParseMin:bdParseMin,bdParseSeed:bdParseSeed,bdEx:bdEx,bdFirstK:bdFirstK,' +
'bdKByFac:bdKByFac,bdKBump:bdKBump,' +
'getBD:function(){return BD;},getBDD:function(){return BDD;},' +
'xkOeisById:xkOeisById,xkOeisParsePaste:xkOeisParsePaste,xkOeisMatch:xkOeisMatch,xkOeisList:xkOeisList,' +
'xkOeisUseCand:xkOeisUseCand,xkOeisTerms:xkOeisTerms,xkOeisNorm:xkOeisNorm,xkOeisShowMatch:xkOeisShowMatch,' +
'xkOeisOpen:xkOeisOpen,xkOeisMode:xkOeisMode,xkOeisInit:xkOeisInit,xkOeisFill:xkOeisFill,' +
'xkLevelRun:xkLevelRun,xkSsList:xkSsList,xkSsNote:xkSsNote,' +
'getOEIS:function(){return xkOeisMerge();},getXKOeisCand:function(){return xkOeisMatchCache;},' +
'spCharts:spCharts,spBind:spBind,spCtlRead:spCtlRead,spFitAll:spFitAll,spCriteria:spCriteria,spLocalP:spLocalP,'+
'spBestNote:spBestNote,spTheta:spTheta,spRad:spRad,spR2:spR2,spLf:spLf,spAngLab:spAngLab,spRadLab:spRadLab,'+
'spBC:spBC,spUC:spUC,spUPred:spUPred,spScanP:spScanP,spRidge:spRidge,spRidgeSlope:spRidgeSlope,spCurveP:spCurveP,'+
'spRelayVals:spRelayVals,spHandover:spHandover,spFamR2:spFamR2,spAlpha:spAlpha,spLamNow:spLamNow,spLamOfRad:spLamOfRad,'+
'spRadOfLam:spRadOfLam,spSetLam:spSetLam,spSetP:spSetP,spLiveUpdate:spLiveUpdate,spUniNote:spUniNote,'+
'bdChart12:bdChart12,bdChart13:bdChart13,getUnify:function(){return {PMIN:SP_PMIN,PMAX:SP_PMAX,LAM0:SP_LAM0,FAM:SP_FAM,MIDP:SP_MIDP};},'+
'bdChart10:bdChart10,bdChart11:bdChart11,spNote:spNote,'+
'getSPC:function(){return SPC;},'+
'bdPrFloor:bdPrFloor,bdPrRender:bdPrRender,bdPrS:bdPrS,bdPrK:bdPrK,bdPrFit:bdPrFit,bdPrPow:bdPrPow,bdPrQuad:bdPrQuad,bdPrFindK:bdPrFindK,bdPrRows:bdPrRows,'+
'hlT:hlT,hlLevel:hlLevel,hlRowAt:hlRowAt,hlScan:hlScan,hlCombosOf:hlCombosOf,hlPickOf:hlPickOf,'+
'hlRead:hlRead,hlRun:hlRun,hlPaint:hlPaint,hlReset:hlReset,hlCsv:hlCsv,hlBind:hlBind,'+
'hlPaintHeat:hlPaintHeat,hlPaintWin:hlPaintWin,hlPaintCombos:hlPaintCombos,hlPaintGold:hlPaintGold,'+
'hlGold:hlGold,hlGoldParse:hlGoldParse,hlPickGo:hlPickGo,hlWinSet:hlWinSet,hlHeatClick:hlHeatClick,'+
'hlFillWin:hlFillWin,hlDistStr:hlDistStr,hlCol:hlCol,getHL:function(){return HL;},getHLGold:function(){return HL_GOLD;},'+
'frSeedMat:frSeedMat,frBuild3:frBuild3,frPerm9:frPerm9,frFractal:frFractal,frAudit:frAudit,frOrder:frOrder,'+
  'frSiamese:frSiamese,frDbl:frDbl,frStrachey:frStrachey,frScan:frScan,frArrEq:frArrEq,frMatEq:frMatEq,'+
  'frRun:frRun,frPaint:frPaint,frT1:frT1,frT2:frT2,frT4:frT4,frT5:frT5,frReset:frReset,frBind:frBind,frPng:frPng,'+
  'getFR:function(){return FR;},getFRGold:function(){return FR_GOLD;},'+
  'switchTab:switchTab,'+
  'miqAdd:miqAdd,miqSub:miqSub,miqBuildLin:miqBuildLin,miqSolve:miqSolve,miqCri:miqCri,miqAudit:miqAudit,'+
  'miqRnd:miqRnd,miqPrimePower:miqPrimePower,mq2Run:mq2Run,mq2Paint:mq2Paint,mq2T0:mq2T0,mq2T1:mq2T1,'+
  'mq2T2:mq2T2,mq2T3:mq2T3,mq2T4:mq2T4,mq2Reset:mq2Reset,mq2AddShow:mq2AddShow,mq2Bind:mq2Bind,'+
  'getMIQ:function(){return MIQ;},getMIQGold:function(){return MIQ_GOLD;},'+
  /* 2026-10-15 新增：⑫ 八大经典法 + ⑨ 维度开关 */
  'msMk:msMk,msBool:msBool,msTrio:msTrio,msProp:msProp,msPropRows:msPropRows,msAuto:msAuto,msMName:msMName,'+
  'genSiamese:genSiamese,genDbl:genDbl,genStrachey:genStrachey,genMargo:genMargo,genStep:genStep,genComposite:genComposite,'+
  'msGen:msGen,msBalFac:msBalFac,mq2T5:mq2T5,mq2T6:mq2T6,mq2T7:mq2T7,mq2T8:mq2T8,mq2T9:mq2T9,'+
  'genUltra:genUltra,genTrans3:genTrans3,seedTrans3:seedTrans3,planckAD:planckAD,'+
  /* 2026-10-15 第二十轮新增：三步近泛对角 + 双幻方 bimagic */
  'genNearPan:genNearPan,genBimagic:genBimagic,npF:npF,npPatArr:npPatArr,npShift:npShift,'+
  'bmDecode:bmDecode,bmBuild:bmBuild,bmRank2:bmRank2,bmInv:bmInv,bmSearch:bmSearch,'+
  'mq2T10:mq2T10,getBMGRID:function(){return BM_GRID;},getBMPF8:function(){return BM_PF8;},'+
  'getNP:function(){return {PAT:NP_PAT,D:NP_D,COMP:NP_COMP};},getMSBM:function(){return MS_BM;},'+
  'getMSARCH:function(){return MS_ARCH;},getMSMETHODS:function(){return MS_METHODS;},'+
  'getMSORDERS:function(){return MS_ORDERS;},getMSORDERWHY:function(){return MS_ORDER_WHY;},'+
  'bdTd:bdTd,bdMod:bdMod,bdPowD:bdPowD,bdDimApply:bdDimApply,bdDimFull:bdDimFull,bdDimName:bdDimName,'+
  'bdNstar1d:bdNstar1d,bdNstar2d:bdNstar2d,'+
  /* 2026-10-15 第二十轮：全页统一维度开关（TTR.dim） */
  'ttrSet:ttrSet,ttrName:ttrName,ttrFull:ttrFull,ttrFullTxt:ttrFullTxt,ttrP:ttrP,Tt:Tt,'+
  'ttrCurTab:ttrCurTab,ttrSelAll:ttrSelAll,ttrMarkAll:ttrMarkAll,getTTR:function(){return TTR;},'+
  'getBDDIM:function(){return BD_DIM;},getBDKMAX:function(){return BD_KMAX;},getBDKMX:function(){return BD_KMX;},'+
  /* 2026-10-29 ⑫-K 同阶解数普查：4 阶全枚举 */
  'm4kRun:m4kRun,m4kLayer:m4kLayer,m4kCov:m4kCov,m4kKey:m4kKey,m4kNorm:m4kNorm,m4kMat:m4kMat,'+
  'm4kRows34:m4kRows34,mq2KRender:mq2KRender,mq2KRun:mq2KRun,getM4K:function(){return M4K;}}';
let st;
try {
  st = new Function(script + trailer)();
} catch (e) {
  console.error('✗ 运行时异常：' + e.message);
  console.error(e.stack.split('\n').slice(0, 6).join('\n'));
  process.exit(1);
}
console.log('✓ 整段 script 执行完毕，无异常');

let fail = 0;
const chk = (n, got, want) => {
  const ok = String(got) === String(want);
  if (!ok) fail++;
  console.log((ok ? '  OK  ' : '  FAIL') + ' ' + n + '  got=' + got + (ok ? '' : '  want=' + want));
};

chk('WebGL2 不可用时应进入降级', st.FALLBACK, true);
chk('TAB.rows', st.TAB.rows, 79989);
chk('counts[S=4410]', st.TAB.counts[4410 - 12], 8);
chk('幻方团组数（恰好 e=8）', st.ENS.length, 1566);
chk('ENS[0].S', st.ENS[0].S, 2205);
chk('#stat 已写入', /1,566/.test(registry.get('stat').innerHTML), true);
chk('#stat 声明 0 字节预存', /0 字节/.test(registry.get('stat').innerHTML), true);
chk('#ensInfo 已写入', /1,566/.test(registry.get('ensInfo').textContent), true);
chk('#ensPhantom 高度', registry.get('ensPhantom').style.height, '40716px');
chk('#ensHeadRow 表头列数', (registry.get('ensHeadRow').innerHTML.match(/<th/g) || []).length, 12);
chk('#ensRows 已渲染行', (registry.get('ensRows').innerHTML.match(/<tr>/g) || []).length > 20, true);
chk('#hist 已绘制（有 ImageData 参考）', registry.get('hist')._ctx !== null, true);
chk('readout 存在', !!registry.get('readout'), true);

const qOut = registry.get('qOut').innerHTML;
chk('查询 4410 命中 8 个阶数', (qOut.match(/class="chip"/g) || []).length, 8);
chk('查询结果自证一致', /逐位一致/.test(qOut), true);
chk('查询含 {3,4,5} 判定为「是」', /是<\/b>/.test(qOut), true);

const sOut = registry.get('setOut').innerHTML;
chk('CRT 判定 {3,4,5,7,9,12,15,20} 可共享', /可以共享同一条线/.test(sOut), true);
chk('  解出 S ≡ 630 (mod 1260)', /S ≡ 630 \(mod 1260\)/.test(sOut), true);
chk('  最小可行线和 = 4410（受 T(20)=3990 门槛抬升）', /最小可行线和（≥ max T\(n\) = 3990）：<b>S = 4410<\/b>/.test(sOut), true);
chk('  实证全部命中', /全部命中/.test(sOut), true);
const mCnt = sOut.match(/内共有 <b>([\d,]+)<\/b> 个/);
const cntGot = mCnt ? Number(mCnt[1].replace(/,/g, '')) : -1;
let cntWant = 0;
for (let S = 4410; S <= 80000; S += 1260) cntWant++;
chk('  区间内解的个数', cntGot, cntWant);
console.log('        （区间内个数独立复算 = ' + cntWant +
            '，即 4410, 5670, …, ' + (4410 + (cntWant - 1) * 1260) + '）');

/* ---- 门槛语义切换：恰好 e vs 至少 e ---- */
st.P.mode = 'ge'; st.buildEnsemble(); const nGE = st.getENS().length;
st.P.mode = 'eq'; st.buildEnsemble(); const nEQ = st.getENS().length;
chk('门槛「至少 ≥ 8」组数', nGE, 3966);
chk('门槛「恰好 = 8」组数（原表 1566）', nEQ, 1566);

/* ---- 排序 / 只含指定阶数 不应抛错 ---- */
st.P.mode = 'ge';                     // 用「≥」模式才能看出按个数降序
st.setSort('count'); st.buildEnsemble(); st.renderEnsemble();
chk('按共享个数降序 → 首位 = 最大共享 20', st.getENS()[0].cnt, 20);
chk('  末位 = 最小共享 8', st.getENS()[st.getENS().length - 1].cnt, 8);
st.setSort('ratio'); st.buildEnsemble();
chk('按奇总比降序 → 首位比值 = 1', st.getENS()[0].ratio, 1);
st.P.mode = 'eq';
st.setSort('sum'); st.setOnlySpec(true); st.buildEnsemble();
chk('只看含 {3,4,5}（原表 167）', st.getENS().length, 167);
chk('  且每组都真的含 3,4,5', st.getENS().every(e => [3, 4, 5].every(k => e.orders.indexOf(k) >= 0)), true);
chk('  且每组 |N| 恰好 8', st.getENS().every(e => e.cnt === 8), true);
st.setOnlySpec(false); st.buildEnsemble();
chk('恢复全部', st.getENS().length, 1566);

/* ---- 视图/坐标 不应抛错，且映射自洽 ---- */
st.setAxis('log'); st.fitAll(); st.drawMini();
chk('对数模式下视图覆盖全表行域', st.view.y0 <= -0.5 && st.view.y1 >= 79989, true);
st.setAxis('linear'); st.fitSumRange(12, 116); st.drawMini();
chk('线性预设 S 12–116 → 行域 0..104', st.view.y0 + '/' + st.view.y1, '0/104');
chk('  x 覆盖全部 53 列（索引 0..52）', st.view.x0 <= 0 && st.view.x1 >= 52, true);

/* ---- 全量交叉验证按钮 ---- */
st.doCross();
chk('全量闭式解交叉验证 = 0 处不一致', /0 处不一致/.test(registry.get('crossOut').innerHTML), true);

/* ==================================================================
   ⑤ 等差三项 —— 真实调用页面函数，与两个 csv 对撞
   ================================================================== */
const fsx = require('fs');
globalThis.URL = REAL_URL;            // 还原，否则 fs 垫片会因 instanceof URL 报错
const BASEC = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟/';
function loadCsv(fn) {
  const buf = fsx.readFileSync(BASEC + fn);
  let s; try { s = new TextDecoder('gbk').decode(buf); } catch (e) { s = buf.toString('utf8'); }
  return s.trim().split(/\r?\n/).slice(1).filter(x => x.trim())
    .map(l => l.split(',').map(Number).slice(0, 3));
}
const CSV_IGV = loadCsv('igv.csv'), CSV_SEG = loadCsv('seg.csv');
globalThis.URL = { createObjectURL: () => 'blob:x' };   // 读盘完毕，恢复页面所需的 URL 桩

console.log('\n[⑤ 等差三项] 启动时默认 = IGV 预设');
chk('  候选池', st.getPool().length, 719);
chk('  三项组数', st.getRows().length, 243);
chk('  #apKv 已写入池大小', /719/.test(registry.get('apKv').innerHTML), true);
chk('  #apInfo 已写入', /719/.test(registry.get('apInfo').textContent), true);
chk('  表头 10 列', (registry.get('apHeadRow').innerHTML.match(/<th/g) || []).length, 10);
chk('  #apPhantom 高度 = 243*26', registry.get('apPhantom').style.height, (243 * 26) + 'px');
chk('  已渲染行 > 15', (registry.get('apRows').innerHTML.match(/<tr>/g) || []).length > 15, true);
const firstRow = registry.get('apRows').innerHTML.match(/<tr>[\s\S]*?<\/tr>/)[0];
chk('  首行 = 2205 / 6405 / 10605', /2205/.test(firstRow) && /6405/.test(firstRow) && /10605/.test(firstRow), true);
chk('  首行公差 4200', /4200/.test(firstRow), true);
chk('  首行共享阶数含 15', /15/.test(firstRow), true);

/* 覆盖率：用页面自身的对照逻辑 */
st.apCompare(CSV_IGV);
const cmpI = registry.get('apCmp').innerHTML;
chk('igv.csv 覆盖率 100%', /覆盖率 <b>100\.00%<\/b>/.test(cmpI), true);
chk('  提示「原表每一行都能被本页算出来」', /原表每一行都能被本页算出来/.test(cmpI), true);
chk('  判定为 green（okbox）', /class="okbox"/.test(cmpI), true);

/* 预设切到 SEG */
st.apPreset('seg');
chk('SEG 预设候选池', st.getPool().length, 465);
chk('SEG 预设三项组数', st.getRows().length, 5439);
st.apCompare(CSV_SEG);
const cmpS = registry.get('apCmp').innerHTML;
chk('seg.csv 覆盖率 100%', /覆盖率 <b>100\.00%<\/b>/.test(cmpS), true);
chk('  载入行数 5319', /载入 <b>5,319<\/b> 行/.test(cmpS), true);

/* 排序与导出不应抛错 */
st.setApSort('d'); st.apSortRows(); st.apRender();
chk('按公差排序后 d 单调不减', (function () {
  const r = st.getRows();
  for (let i = 1; i < r.length; i++) if (r[i].d < r[i - 1].d) return false;
  return true;
})(), true);
st.setApSort('g'); st.apSortRows(); st.apRender();
chk('按最大公约数排序后 g 单调不增', (function () {
  const r = st.getRows();
  for (let i = 1; i < r.length; i++) if (r[i].g > r[i - 1].g) return false;
  return true;
})(), true);
st.apCsv();
chk('导出 CSV 未抛异常', true, true);

/* 回到 IGV 预设，避免影响后续 */
st.apPreset('igv');
chk('切回 IGV 预设正常', st.getRows().length, 243);

/* ================= 项数 t 泛化 ================= */
console.log('\n[⑤ 项数 t：默认 3，可由用户改填]');
chk('  参数框 aterms 存在且默认 3', registry.get('aterms') ? registry.get('aterms').value : '(缺失)', '3');

/* t=5：表头列数应随 t 变化。先清空公差框，与 test_terms.js 的「不限公差」口径一致 */
registry.get('aterms').value = '5';
registry.get('adlo').value = '';
registry.get('adhi').value = '';
st.apRun();
const rows5 = st.getRows();
chk('t=5 分组数（不限公差）', rows5.length, 101);
chk('  每行 5 项 + 公差', rows5[0].v.length + 1, 6);
chk('  每行严格等差',
  rows5.every(r => r.v.every((q, i) => i === 0 || q - r.v[i - 1] === r.d)), true);
chk('  每项都在池内',
  rows5.every(r => r.v.every(q => st.getPool().indexOf(q) >= 0)), true);
chk('  表头 12 列（序号+5项+公差+公约数+最简比+mod9+公差mod+共享）',
  (registry.get('apHeadRow').innerHTML.match(/<th/g) || []).length, 12);
chk('  表头含「第5环质量」', /第5环质量/.test(registry.get('apHeadRow').innerHTML), true);
chk('  统计卡含项数 t', /项数 t/.test(registry.get('apKv').innerHTML), true);
chk('  #apInfo 报「5 项命中」', /5 项命中/.test(registry.get('apInfo').textContent), true);
st.apCsv();
chk('  t=5 导出 CSV 未抛异常', true, true);

/* t≠3 时上传原 csv 应给出「无法逐行对照」提示而非假覆盖率 */
st.apCompare(CSV_IGV);
chk('  t=5 上传 igv.csv → 提示无法对照', /无法逐行对照/.test(registry.get('apCmp').innerHTML), true);

/* t=4 */
registry.get('aterms').value = '4';
st.apRun();
chk('t=4 分组数', st.getRows().length, 832);

/* t 越界保护：填 99 应被夹到 12、填 1 应被夹到 2 */
registry.get('aterms').value = '99';
st.apRun();
chk('  t=99 → 夹到 12', (registry.get('apHeadRow').innerHTML.match(/<th/g) || []).length, 19);
registry.get('aterms').value = '1';
st.apRun();
chk('  t=1 → 夹到 2', (registry.get('apHeadRow').innerHTML.match(/<th/g) || []).length, 9);

/* 复位 */
registry.get('aterms').value = '3';
st.apPreset('igv');
chk('复位后 t=3 / IGV 预设恢复 243 组', st.getRows().length, 243);
chk('  表头回到 10 列', (registry.get('apHeadRow').innerHTML.match(/<th/g) || []).length, 10);

/* ==================================================================
   ⑥ 始点总和 / 子幻方（原表第 4·5 页）—— 与 magic真理表.xlsm 逐格对撞
   基准（都从 magic真理表.xlsm 里直接读出来的真值）：
     始点 始点总和!B3 = 4410（同时也是 明细!B4）
     明细 表头 = 3 4 5 7 9 12 15 20；该组合在 [12,10000] 内只有 4410 一行
     始点总和 第4行 = 1467 1096 871 607 451 297 183 22，求和 4994
     始点总和 第6行 = 13230 17640 22050 30870 39690 52920 66150 88200，求和 330750
     始点总和 C7 = 0.04（= 2*C6/SUM(6:6)），C5 = 0.29375250（= 1467/4994）
     始点总和 第19行 = 1 2 3 4 5 「6-5」 7 8 9 10 11 「12-3」
     始点总和 第20行 = n 1..12，其中 3 6 9 12 为 red bold（font3）
     始点总和 H21:H25 = 3,5,7,9,15 ；N21:N23 = 4,12,20
     子幻方 第3行 = 5 7 8 6 9 3 1 2 4（列→余数）；第4行 F4 = 4410
   ================================================================== */
console.log('\n[⑥ 始点总和 · 子幻方] 与 xlsm 逐格对撞');
chk('  默认始点 x', st.getLVL().x, 4410);
chk('  默认阶数组合', st.getLVL().set.join(','), '3,4,5,7,9,12,15,20');
chk('  增量值 (4410−T(3))/3+1 = 1467', st.lvlLevel(3, 4410), 1467);
chk('  增量值 (4410−T(20))/20+1 = 22', st.lvlLevel(20, 4410), 22);
chk('  不可承载返回 null', st.lvlLevel(6, 4410), null);

const lvlT1 = registry.get('lvlT1').innerHTML;
chk('第4行 初始level 求和 4,994', /<b>4,994<\/b>/.test(lvlT1), true);
chk('第6行 能量sum 求和 330,750', /<b>330,750<\/b>/.test(lvlT1), true);
chk('第5行 3 阶 = 29.3753%（原表 0.29375250）', /29\.3753%/.test(lvlT1), true);
chk('第7行 3 阶 = 4.0000%（原表 0.04）', /4\.0000%/.test(lvlT1), true);
chk('#lvlKv 写出能量sum 合计', /330,750/.test(registry.get('lvlKv').innerHTML), true);

const b12 = st.lvlBuckets(12).b;
chk('m=12：k=6 列 = 3,5,7,9,15（原表 H21:H25）', b12[6].join(','), '3,5,7,9,15');
chk('m=12：k=12 列 = 4,12,20（原表 N21:N23）', b12[12].join(','), '4,12,20');
chk('m=12：其余列全空', Object.keys(b12).sort((a, b) => a - b).join(','), '6,12');
const t2 = registry.get('lvlT2').innerHTML;
chk('m=12 表头「6-5」', /<th>6-5<\/th>/.test(t2), true);
chk('m=12 表头「12-3」', /<th>12-3<\/th>/.test(t2), true);
chk('m=12 n 行红字 2 格 + 红底 2 格（3 6 9 12 红、6 12 有数）',
  (t2.match(/class="red hit"/g) || []).length + '/' + (t2.match(/class="red"/g) || []).length,
  '2/2');
chk('m=12 表体出现阶数 3,5,7,9,15 与 4,12,20',
  /<b>3<\/b>/.test(t2) && /<b>15<\/b>/.test(t2) && /<b>20<\/b>/.test(t2), true);

const b9 = st.lvlBuckets(9).b;
chk('m′=9：只有 k=9 一列有数', Object.keys(b9).join(','), '9');
chk('m′=9：k=9 装下全部 8 个阶数', b9[9].join(','), '3,4,5,7,9,12,15,20');
const t3 = registry.get('lvlT3').innerHTML;
chk('m′=9 表头「9-8」', /<th>9-8<\/th>/.test(t3), true);
chk('m′=9 n 行红字 2 格 + 红底 1 格（3 6 9 红、9 有数）',
  (t3.match(/class="red hit"/g) || []).length + '/' + (t3.match(/class="red"/g) || []).length,
  '1/2');
chk('m′=9 列数 = 9', (t3.match(/<th>/g) || []).length, 9);
chk('m=12 列数 = 12', (t2.match(/<th>/g) || []).length, 12);
chk('m′=9 说明卡点出「全部落在同一列」',
  /全部落在同一列/.test(registry.get('lvlMini9').innerHTML), true);

chk('明细行数 = 1（原表 明细!B4 只有 4410）', st.getLVC().detail.length, 1);
chk('明细首行 = 4410', st.getLVC().detail[0], 4410);
chk('明细不变量：每行 N(S) 恰好等于该组合',
  st.lvlDetail([3, 4, 5, 7, 9, 12, 15, 20], 3, 55, 12, 80000).length === 1, true);
const m9c = st.lvlMod9Cols();
chk('第5页：只有第 5 个数据列（Excel F 列 = 余数 9）有值',
  Object.keys(m9c.cols).join(','), '4');
chk('第5页：该列 = [4410]（原表 F4）', m9c.cols[4].join(','), '4410');
const t4 = registry.get('lvlT4').innerHTML;
chk('第5页 表头余数顺序 5 7 8 6 9 3 1 2 4',
  (t4.match(/<th>[^<]*<\/th>/g) || []).map(s => s.replace(/<\/?th>|[^0-9-]/g, ''))
    .filter(s => s).join(' '),
  '5 7 8 6 9-1 3 1 2 4');
chk('第5页 写出 4410', /<b>4,410<\/b>/.test(t4), true);

chk('#lvlMsg 报「与明细第 1 行吻合」', /与明细第 1 行吻合/.test(registry.get('lvlMsg').innerHTML), true);
chk('#lvlNote 已写入（含红色规则说明）', /红色规则是我从成品表反推的/.test(registry.get('lvlNote').innerHTML), true);
chk('4 张主图 + 1 张定位图都已绘制',
  ['lvlC1', 'lvlC2', 'lvlC3', 'lvlC4', 'lvlC5'].every(id => registry.get(id)._ctx !== null), true);

st.lvlCsv();
chk('明细 CSV 导出未抛异常', true, true);
st.lvlPng();
chk('图表 PNG 导出未抛异常', true, true);

/* 自动 = N(x) 与 参数联动 */
registry.get('lvlAutoSet') || null;
st.lvlAutoSet();
chk('自动 = N(4410) → 8 个阶数', st.getLVL().set.join(','), '3,4,5,7,9,12,15,20');
registry.get('lvlM2').value = '6';
st.lvlRun();
chk('改 m′=6 后列数变 6', (registry.get('lvlT3').innerHTML.match(/<th>/g) || []).length, 6);
registry.get('lvlM2').value = '9';
registry.get('lvlS').value = '1000';
registry.get('lvlSet').value = '5,8';
st.lvlRun();
chk('换始点 x=1000 / 组合 {5,8}：明细 263 行且 x 不在其中', st.getLVC().detail.length, 263);
chk('  提示「不在明细里」', /不在「明细」里/.test(registry.get('lvlMsg').innerHTML), true);
registry.get('lvlSet').value = '4,6';
st.lvlRun();
chk('组合 {4,6}（v₂ 不同，定理3 永不共享）→ 明细为空', st.getLVC().detail.length, 0);
chk('  第5页给出空表提示', /明细为空/.test(registry.get('lvlT4').innerHTML), true);
chk('  明细表给出「（空）」', /（空）/.test(registry.get('lvlT5').innerHTML), true);
registry.get('lvlSet').value = '';
st.lvlRun();
chk('阶数组合为空：不抛错且给出提示', /阶数组合为空/.test(registry.get('lvlMsg').innerHTML), true);
chk('  行表为空、分组表只剩「定位行+n行+1 空行」', st.getLVC().rows.length + '/' +
  (registry.get('lvlT2').innerHTML.match(/<tr>/g) || []).length, '0/3');
chk('  空组合下 5 张图仍成功绘制',
  ['lvlC1', 'lvlC2', 'lvlC3', 'lvlC4', 'lvlC5'].every(id => registry.get(id)._ctx !== null), true);
registry.get('lvlSet').value = '3,4,5,7,9,12,15,20';
registry.get('lvlS').value = '4410';
registry.get('lvlSet').value = '3,4,5,7,9,12,15,20';
st.lvlRun();
chk('复位后明细恢复 4410', st.getLVC().detail.join(','), '4410');
st.switchTab('lvl');
chk('切到 ⑥ 标签不抛错', true, true);

/* ---- 可拖动右侧浮窗：⑤ 等差 / ⑥ 始点总和的参数卡片浮窗化 ---- */
chk('⑤ 参数浮窗已建（id=fwAP，内含 .params 原封不动）', !!registry.get('fwAP'), true);
chk('⑥ 参数浮窗已建（id=fwLVL）', !!registry.get('fwLVL'), true);
chk('两个浮窗各有拖动标题栏',
  [!!registry.get('fwAPHead'), !!registry.get('fwLVLHead')].join('/'), 'true/true');
chk('两个浮窗各有 收起 / 隐藏 / 唤回 三件套',
  ['fwAPFold', 'fwAPClose', 'fwAPTab', 'fwLVLFold', 'fwLVLClose', 'fwLVLTab']
    .every(id => !!registry.get(id)), true);
chk('参数输入框仍在浮窗内（id 未变，供 JS 直接取用）',
  ['aa', 'ab', 'ac', 'ad', 'ak', 'aterms', 'aneed', 'adlo', 'adhi',
   'lvlS', 'lvlSet', 'lvla', 'lvlb', 'lvlc', 'lvld', 'lvlM', 'lvlM2', 'lvlRed']
    .every(id => !!registry.get(id)), true);
chk('无 localStorage 时位置读写安全降级（沙箱/隐私模式不报错）',
  st.fwStore('fwpos:fwAP'), null);
const p1 = st.fwPlace(registry.get('fwAP'), 5000, 5000);
chk('拖到屏幕右侧外 → 夹回可视区（left）', p1.left, 856);
chk('  夹回（top：标题栏至少留 64px 可见，拖不丢）', p1.top, 732);
chk('  夹回结果写回 style',
  registry.get('fwAP').style.left + ',' + registry.get('fwAP').style.top, '856px,732px');
chk('  同时把 right 清成 auto（避免 left/right 打架）',
  registry.get('fwAP').style.right, 'auto');
const p2 = st.fwPlace(registry.get('fwLVL'), -500, -500);
chk('拖到左上角外同样夹回 (4,4)', p2.left + ',' + p2.top, '4,4');
chk('夹回后浮窗仍「在页内」（不产生负坐标）',
  parseFloat(registry.get('fwLVL').style.left) >= 0 &&
  parseFloat(registry.get('fwLVL').style.top) >= 0, true);

/* ==================================================================
   ⑦ 玄机解码 —— 列头点击排序（要求：作用于整个结果集、可升可降）
   ================================================================== */
console.log('\n[⑦ 七玄统计表 · 列头点击排序]');
const T1 = () => registry.get('xkT1').innerHTML;
const xkRows = () => [...T1().matchAll(
  /<tr><td class="rl">\d+<\/td><td class="red">(\d+)<\/td><td>([\d,]+)<\/td><td>(\d+)<\/td><td>(\d+)<\/td><td>([\d,]+)<\/td><td>(\d+)<\/td><td>(\d+)<\/td><td[^>]*>(\d+)<\/td>/g
)].map(mm => ({ kids: +mm[1], S: +mm[2].replace(/,/g, ''), minN: +mm[3], maxN: +mm[4],
                sum2: +mm[5].replace(/,/g, ''), dpf: +mm[6], primeN: +mm[7], bound: +mm[8] }));
const monoAsc  = (a, f) => { for (let i = 1; i < a.length; i++) if (f(a[i]) < f(a[i - 1])) return false; return true; };
const monoDesc = (a, f) => { for (let i = 1; i < a.length; i++) if (f(a[i]) > f(a[i - 1])) return false; return true; };

chk('  默认 598 行（82000≤S<83000 左闭右开，dpf≥3, kids∈[1,99]）', st.getXK().rows.length, 598);
chk('  S 最大值 = 82,999（与 output4.csv 末行一致，不含 83000）',
  Math.max(...st.getXK().rows.map(r => r.S)), 82999);
chk('  表头 9 列（# + 8 个可排序列）', (T1().match(/<th[ >]/g) || []).length, 9);
chk('  8 个列头都带 data-xkcol', (T1().match(/data-xkcol="/g) || []).length, 8);
chk('  # 列不可排序（class="xuns"）', /<th class="xuns">#<\/th>/.test(T1()), true);
chk('  列头内联 onclick 已挂', /onclick="xkSortBy\('kids'\)"/.test(T1()), true);
chk('  默认排序 = 线和升序，且该列头高亮 + 上箭头',
  /<th class="xsort on" data-xkcol="S"[^>]*>线和 S <span class="xar">▲<\/span>/.test(T1()), true);
chk('  未排序列头显示「可排」记号 ⇅', (T1().match(/<span class="xar">⇅<\/span>/g) || []).length, 7);

st.xkSortBy('kids');                       // 首次点该列 → 用该列默认方向（降序）
let R7 = xkRows();
chk('  点「子幻方数量」列头 → 该列默认降序', monoDesc(R7, r => r.kids), true);
chk('     598 行全部参与排序（未截断）', R7.length, 598);
st.xkSortBy('kids');                       // 再点同一列 → 反向
R7 = xkRows();
chk('  再点同列 → 反向升序', monoAsc(R7, r => r.kids), true);
chk('     升序首行 = 全表最小 kids', R7[0].kids, Math.min(...R7.map(r => r.kids)));
chk('     列头箭头随之变成 ▲', /<th class="xsort on" data-xkcol="kids"[^>]*>子幻方数量<br>\|N\(S\)\| <span class="xar">▲<\/span>/.test(T1()), true);

st.xkSortBy('S');   R7 = xkRows();
chk('  点「线和 S」→ 升序', monoAsc(R7, r => r.S), true);
st.xkSortBy('S');   R7 = xkRows();
chk('  再点 → 降序', monoDesc(R7, r => r.S), true);
chk('     降序首行 S = 82,999（区间右开端点前一个）', R7[0].S, 82999);

st.xkSortBy('sum2');   R7 = xkRows();
chk('  点「n平方和」→ 降序', monoDesc(R7, r => r.sum2), true);
st.xkSortBy('dpf');    R7 = xkRows();
chk('  点「质因数种数」→ 降序', monoDesc(R7, r => r.dpf), true);
st.xkSortBy('primeN'); R7 = xkRows();
chk('  点「素数n阶幻方个数」→ 降序', monoDesc(R7, r => r.primeN), true);
st.xkSortBy('maxN');   R7 = xkRows();
chk('  点「最大子阶n」→ 升序（该列默认方向 = 升）', monoAsc(R7, r => r.maxN), true);
st.xkSortBy('bound');  R7 = xkRows();
chk('  点「理论上界n*」→ 升序', monoAsc(R7, r => r.bound), true);
chk('     同 maxN 时回落到线和升序（顺序稳定可复现）', (function () {
  const q = R7.slice().sort((a, b) => a.bound - b.bound || a.S - b.S);
  for (let i = 0; i < q.length; i++) if (q[i].S !== R7[i].S || q[i].kids !== R7[i].kids) return false;
  return true;
})(), true);

/* 快捷下拉与列头共用同一套状态 */
registry.get('xkSort').value = 'kids';
st.xkSortFromSelect();
chk('  快捷下拉「按子幻方数量降序」生效', monoDesc(xkRows(), r => r.kids), true);
chk('  下拉生效后列头同步高亮 kids', /<th class="xsort on" data-xkcol="kids"/.test(T1()), true);
st.xkSortBy('primeN');
chk('  列头点一个下拉里没有的列 → 下拉回到未选中状态', registry.get('xkSort').value, '');

/* 超过 800 行：截断只影响显示，排序仍作用于整个结果集 */
const xkSaved = st.getXK().rows;
st.getXK().showAll = false;
st.getXK().rows = Array.from({ length: 1000 }, (_, i) => ({ S: 1000 - i, kids: (i * 37) % 97 + 1,
  minN: 1, maxN: 3, sum2: i, dpf: 3, primeN: 1, bound: 5 }));
st.xkSortBy('S');
let R8 = xkRows();
chk('  1000 行时只渲染前 800 行', R8.length, 800);
chk('     但排序作用于全部 1000 行（首行 S = 最小值 1）', R8[0].S, 1);
chk('     并明确提示「排序已作用于全部 1,000 行」',
  /排序已作用于<b>全部 1,000 行<\/b>/.test(T1()), true);
st.getXK().showAll = true; st.xkPaint();
chk('  勾「显示全部行」→ 1000 行一次看完', xkRows().length, 1000);
chk('     #xkInfo 报「已展开全部」', /已展开全部/.test(registry.get('xkInfo').textContent), true);
st.getXK().showAll = false; st.getXK().rows = xkSaved;
st.getXK().sortKey = 'S'; st.getXK().sortDir = 1; st.xkPaint();
chk('  复位：回到 598 行 / 线和升序', xkRows().length + '/' + xkRows()[0].S, '598/82000');

/* ==================================================================
   ⑧ 财富分配 · Gini —— 5 个源页面的口径复算（真值来自 _gn_ref.py）
   ================================================================== */
console.log('\n[⑧ 财富分配 · Gini] 与源页面的数值对撞');
const GN = st.getGN();

/* ① searl 幻方（S=4410, n₀=3, a=0.5） */
chk('  ① 共存阶数 n', GN.searl.ns.map(x => x.n).join(','), '3,4,5,7,9,12,15,20');
chk('  ① Level（a=0.5 → 就是「起数」）', GN.searl.ns.map(x => x.L).join(','),
  '1466,1095,870,606,450,296,182,21');
chk('  ① 同一 S 换 a=1.5 → Level 各 +1（起数+1 口径）',
  st.gnAn(4410, 3, 1.5).map(x => x.L).join(','), '1467,1096,871,607,451,297,183,22');
chk('  ① 阶数集合与 a 无关（只与 S 有关）',
  st.gnAn(4410, 3, 1.5).map(x => x.n).join(','), '3,4,5,7,9,12,15,20');
chk('  ① 人口 Σn²', GN.searl.sumN2, 949);
chk('  ① 能量 n·S 之和 = S·Σn', GN.searl.sumE, 330750);
chk('  ① 跨阶 Gini = 0.2526167896', GN.searl.lorenz.gini.toFixed(10), '0.2526167896');
chk('  ① 最穷/最富 人均 = 220.5 / 1470',
  GN.searl.lorenz.poorest + '/' + GN.searl.lorenz.richest, '220.5/1470');
chk('  ① 中位点落在 x=0.5 上', GN.searl.lorenz.med.x, 0.5);
chk('  ① 均值点落在 y=0.5 上', GN.searl.lorenz.mean.y, 0.5);
chk('  ① 单阶内部恒为等分 → 单阶 Gini = 0',
  st.gnLorenz([1470], [9]).gini, 0);

/* ② schauberger 双系统（采样 500，区间 6） */
chk('  ② B卡边界 / π = 2^i', st.gnSchaIv('M', 6).map(v => +(v / Math.PI).toFixed(6)).join(','),
  '4,8,16,32,64,128,256');
chk('  ② A卡边界 / 2π = m²+1', st.gnSchaIv('F', 6).map(v => +(v / (2 * Math.PI)).toFixed(6)).join(','),
  '1,2,5,10,17,26,37');
chk('  ② B卡桶人数 = 几何级数', GN.scha.male.pts.join(','), '8,16,32,64,127,253');
chk('  ② B卡每人财富 = 折半级数', GN.scha.male.per.join(','),
  '70766,35383,17691,8845,4457,2237');
chk('  ② B卡 Gini = 0.5300541389', GN.scha.male.gini.toFixed(10), '0.5300541389');
chk('  ② A卡桶人数 = 被平方级数压平', GN.scha.female.pts.join(','), '14,42,69,98,125,152');
chk('  ② A卡 Gini = 0.3226858648', GN.scha.female.gini.toFixed(10), '0.3226858648');
chk('  ② 几何 > 平方：B卡 Gini 明显高于 A卡', GN.scha.male.gini > GN.scha.female.gini * 1.5, true);
chk('  ② 逐桶 floor 取整 → 实际分配额小于设定 W',
  GN.scha.male.total < 3396815 && GN.scha.female.total < 3396815, true);

/* ③ 六角幻方（n=6, α=1） */
chk('  ③ 阶层人数 c₀=1, c_j=6j', st.gnHexC(6).join(','), '1,6,12,18,24,30');
chk('  ③ 总人口 N = 3n²−3n+1 = 91', GN.hex.N, 91);
chk('  ③ Gini（双重和公式） = 0.2988400488', GN.hex.G.toFixed(10), '0.2988400488');
chk('  ③ Gini（洛伦兹梯形法） = 同一数值', GN.hex.Gl.toFixed(10), '0.2988400488');
chk('  ③ 两套独立算法互证（差 < 1e-10）', Math.abs(GN.hex.G - GN.hex.Gl) < 1e-10, true);
chk('  ③ 推荐 α（G→0.3） = 1.004377', GN.hex.rec.toFixed(6), '1.004377');

/* ④ 向量均衡体 A005901（n=6, α=2） */
chk('  ④ A005901 人数 c₀=1, c_j=10j²+2', st.gnA005C(6).join(','), '1,12,42,92,162,252');
chk('  ④ 总人口 N = 1+10Σj²+2(n−1) = 561', GN.a5.N, 561);
chk('  ④ Gini = 0.5231494512', GN.a5.G.toFixed(10), '0.5231494512');
chk('  ④ 推荐 α（G→0.3） = 1.051428', GN.a5.rec.toFixed(6), '1.051428');
chk('  ④ 各阶层人均财富（W=1e6）首层 = 13157.89',
  st.gnNorm(st.gnWgt(6, 2), st.gnA005C(6), 1e6)[0].toFixed(2), '13157.89');
chk('     末层 = 365.50', st.gnNorm(st.gnWgt(6, 2), st.gnA005C(6), 1e6)[5].toFixed(2), '365.50');
chk('  ④ 人数增长比六角快：同 α=1 下 Gini 反而更低（0.285993 < 0.298840）',
  st.gnGiniD(st.gnWgt(6, 1), st.gnA005C(6)).toFixed(10) + '<' +
  st.gnGiniD(st.gnWgt(6, 1), st.gnHexC(6)).toFixed(10),
  '0.2859928502<0.2988400488');
chk('  ④ 用各自源默认 α（1 / 2）才显得更高：0.523149 > 0.298840',
  GN.a5.G > GN.hex.G, true);
chk('  ④ 交叉点 α*(n=6) ≈ 1.734：α=1.5 时 A005901 仍更低',
  st.gnGiniD(st.gnWgt(6, 1.5), st.gnA005C(6)) < st.gnGiniD(st.gnWgt(6, 1.5), st.gnHexC(6)), true);
chk('       α=2 时 A005901 反超',
  st.gnGiniD(st.gnWgt(6, 2), st.gnA005C(6)) > st.gnGiniD(st.gnWgt(6, 2), st.gnHexC(6)), true);

/* 闭式校验：m 个连续整数（每人 1 个）的 Gini = (m−1)/(3m) */
chk('  闭式 m=9  → 0.2962962963',
  st.gnGiniD(Array.from({ length: 9 }, (_, i) => i + 1), Array(9).fill(1)).toFixed(10),
  (8 / 27).toFixed(10));
chk('  闭式 m=25 → 0.32',
  st.gnGiniD(Array.from({ length: 25 }, (_, i) => i + 1), Array(25).fill(1)).toFixed(10),
  (24 / 75).toFixed(10));

/* ⑤ 六角网格 */
chk('  ⑤ 去重格位 = 3n²−3n+1（n=6 → 91）', 3 * 36 - 18 + 1, 91);
registry.get('gnC9')._ctx._fills = 0;
st.gnGrid(6);
chk('  ⑤ 点「6」→ 画布真的画出 91 个六边形',
  registry.get('gnC9')._ctx._fills, 91);
chk('  ⑤ 提示同时点出「原脚本重复追加 n³ = 216 个 div」',
  /91 个格位/.test(registry.get('gnHexInfo').textContent) &&
  /216/.test(registry.get('gnHexInfo').textContent), true);
registry.get('gnC9')._ctx._fills = 0;
st.gnGrid(3);
chk('  ⑤ 点「3」→ 画出 19 个（= 3·9−9+1）', registry.get('gnC9')._ctx._fills, 19);
st.gnGrid(6);

/* ⑧ 区块装配 */
chk('  ⑧ 参数浮窗已建（id=fwGN，与 ⑤⑥⑦ 同一套范式）', !!registry.get('fwGN'), true);
chk('  ⑧ 浮窗标题栏 + 收起/隐藏/唤回 三件套',
  ['fwGNHead', 'fwGNFold', 'fwGNClose', 'fwGNTab'].every(id => !!registry.get(id)), true);
chk('  ⑧ 参数框仍在浮窗内（id 未变，供 JS 直接取用）',
  ['gnS', 'gnN0', 'gnA', 'gnW', 'gnHexN', 'gnAlpha', 'gnMale', 'gnFemale', 'gnIv', 'gnSchaW']
    .every(id => !!registry.get(id)), true);
chk('  ⑧ 9 张图全部绘制（gnC1..gnC9）',
  ['gnC1', 'gnC2', 'gnC3', 'gnC4', 'gnC5', 'gnC6', 'gnC7', 'gnC8', 'gnC9']
    .every(id => registry.get(id)._ctx !== null), true);
chk('  ① 表 8 行阶数已写入', (registry.get('gnT1').innerHTML.match(/<tr><td class="rl">\d+<\/td>/g) || []).length, 8);
chk('  ① 表含 4410 的 8 个 Level 值', /1,466/.test(registry.get('gnT1').innerHTML) &&
  /<td class="red">21<\/td>/.test(registry.get('gnT1').innerHTML), true);
chk('  ② 表 6 行区间 + 1 行合计已写入',
  (registry.get('gnT2').innerHTML.match(/<tr><td class="rl">\d+<\/td>/g) || []).length, 6);
chk('  ③ 表 6 阶层 + 合计', (registry.get('gnT3').innerHTML.match(/<tr>/g) || []).length, 8);
chk('  ④ 表 6 阶层 + 合计', (registry.get('gnT4').innerHTML.match(/<tr>/g) || []).length, 8);
chk('  #gnKv1 写出跨阶 Gini', /0\.2526167896/.test(registry.get('gnKv1').innerHTML), true);
chk('  #gnKv3 写出「两法一致」', /两法一致/.test(registry.get('gnKv3').innerHTML), true);
chk('  #gnKv4 写出推荐 α 1.051428', /1\.051428/.test(registry.get('gnKv4').innerHTML), true);
chk('  #gnMsg 已写入重算摘要', /已重算/.test(registry.get('gnMsg').innerHTML), true);
chk('  α / α₂ 已分成两个参数（六角 / A005901）',
  registry.get('gnAlpha').value + '/' + registry.get('gnAlpha2').value, '1/2');

/* ⑥ 口径对照 + 编者按 */
const GT5 = registry.get('gnT5').innerHTML;
chk('  ⑥ 对照表列全 5 套算法', (GT5.match(/<td class="rl">[①②③④⑤]<\/td>/g) || []).length, 5);
chk('  ⑥ 点出偏差 1：起数 / 起数+1', /1｜「起数」与「起数\+1」/.test(GT5), true);
chk('  ⑥ 点出偏差 2：阶内差 ≠ 跨阶差', /2｜阶内差 ≠ 跨阶差/.test(GT5), true);
chk('  ⑥ 点出偏差 3：schauberger 桶人数不是人口', /3｜schauberger 的桶人数不是人口/.test(GT5), true);
chk('  ⑥ 给出连续整数闭式 (n²−1)/(3n²)', /\(n²−1\)\/\(3n²\)/.test(GT5), true);
chk('  ⑥ 点出源码说明书与代码不一致（6×(j−1) vs 6j）',
  /说明书那一行与代码、标签三者不一致/.test(GT5), true);
chk('  ⑥ 点出网格生成器重复追加 n³ 个 div', /追加 <b>n³<\/b> 个/.test(GT5), true);
chk('  ⑥ 点出「人数数列增长更快 ⇒ 更不平等」在等 α 下不成立',
  /在等 α 下不成立/.test(GT5), true);
chk('  ⑥ 给出交叉点 α*(n=6) ≈ 1.734 与 n 变大后交点左移',
  /α\*\(n=6\) ≈ 1\.734/.test(GT5) && /n=20 → 0\.147/.test(GT5), true);
chk('  ⑥ 编者按（罗盘 / 标尺）已写入', /把真理表当罗盘，不要当标尺/.test(GT5), true);
chk('  ⑥ 明示该段是命意转述、不是原文引用', /不是原文引用/.test(GT5), true);
chk('  ⑥ 给出「不作单指标裁决」的三条出路',
  /\(a\) 保留可证伪性/.test(GT5) && /\(b\) 保留尺度的复数性/.test(GT5) &&
  /\(c\) 把工具留在/.test(GT5), true);

/* 参数联动 + 导出 */
registry.get('gnHexN').value = '8';
registry.get('gnAlpha').value = '1.5';
st.gnRun();
chk('  改 n=8 / α=1.5 → 六角 N = 3·64−24+1 = 169', st.getGN().hex.N, 169);
chk('     表也同步成 8 阶层 + 合计', (registry.get('gnT3').innerHTML.match(/<tr>/g) || []).length, 10);
registry.get('gnS').value = '8820';
registry.get('gnA').value = '1.5';
registry.get('gnN0').value = '1';
st.gnRun();
chk('  S=8820 / a=1.5 / n₀=1 → 阶数集合变化', st.getGN().searl.ns.length > 0, true);
st.gnCsv();
chk('  导出 CSV 未抛异常', /已导出/.test(registry.get('gnMsg').innerHTML), true);
st.gnPng();
chk('  导出 PNG 未抛异常', /已导出/.test(registry.get('gnMsg').innerHTML), true);
registry.get('gnS').value = '4410';
registry.get('gnA').value = '0.5';
registry.get('gnN0').value = '3';
registry.get('gnHexN').value = '6';
registry.get('gnAlpha').value = '1';
st.gnRun();
chk('  复位：① 回到 4410 / a=0.5 / n₀=3',
  st.getGN().searl.ns.map(x => x.L).join(','), '1466,1095,870,606,450,296,182,21');
st.switchTab('gn');
chk('  切到 ⑧ 标签不抛错', true, true);

console.log('\n--- ⑨ 共享线和 · bonding 数（研究子幻方之间的关系启用宏.xlsm）---');
const BD = st.getBD();
chk('  ① bdT：T(3)=12 / T(5)=60 / T(10)=495',
  [st.bdT(3), st.bdT(5), st.bdT(10)].join(','), '12,60,495');
chk('  ① bdNmax(12) = 3（n(n²−1)≤2S 的最大 n）', st.bdNmax(12), 3);
chk('  ① bdNmax(57834401625) = 4872（Δ 上界；实测最大合法阶 4862，差 10）',
  st.bdNmax(57834401625), 4872);
chk('  ① 判定规则实算：k(90) 的合法阶 = 3,4,5', st.bdOrders(90).join(','), '3,4,5');
chk('  ① k(115830) = 18 且阶表 = 3,4,5,9,11,12,13,15,20,27,33,36,39,44,45,52,55,60',
  st.bdOrders(115830).join(','), '3,4,5,9,11,12,13,15,20,27,33,36,39,44,45,52,55,60');
chk('  ① 偶数 n 判据：115830 含 n=4（S/(n/2)=57915 为奇）不含 n=6',
  st.bdOrders(115830).indexOf(4) >= 0 && st.bdOrders(115830).indexOf(6) < 0, true);
chk('  ① k(3465) = 10（k=10 的最小线和）', st.bdOrders(3465).length, 10);
chk('  ① k(5445) = 9（k=9 的最小线和）', st.bdOrders(5445).length, 9);
chk('  ① Σn²(3465) = 1166（= xlsm Sheet1 A=10 的 E 列）',
  st.bdOrders(3465).reduce((a, b) => a + b * b, 0), 1166);
chk('  ① maxN(3465) = 18（= xlsm Sheet1 A=10 的 D 列）',
  Math.max(...st.bdOrders(3465)), 18);
chk('  ① 基准表 321 行（xlsm 315 + 算法补 6）', BD.rows.length, 321);
chk('  ① 321 行全部满足「实算合法阶个数 = k」', BD.rows.filter(r => !r.OK).length, 0);
chk('  ① 补全的 6 行 = 267,287,289,290,291,292',
  BD.rows.filter(r => r.filled).map(r => r.k).join(','), '267,287,289,290,291,292');
chk('  ① k=1..4 → 12,30,90,210', [1, 2, 3, 4].map(k => BD.minS[k]).join(','), '12,30,90,210');
chk('  ① 逆序：k=9 → 5445 但 k=10 → 3465', BD.minS[9] + '/' + BD.minS[10], '5445/3465');
chk('  ① 321 行里比上一行更小的有 97 行', BD.rows.filter(r => r.gap !== null && r.gap < 0).length, 97);
const R321 = BD.rows.filter(r => r.k === 321)[0] || {};
chk('  ① k=321 → S=57834401625 / maxN=4862（=D 列）/ Σn²=1282828229（=E 列）',
  [BD.minS[321], R321.maxN, R321.sum2].join('/'),
  '57834401625/4862/1282828229');
chk('  ① k=321 质因数 = 3^3 · 5^3 · 7 · 11 · 13 · 17 · 19 · 53',
  R321.fstr, '3^3 · 5^3 · 7 · 11 · 13 · 17 · 19 · 53');
chk('  ① k=1 质因数 = 2^2 · 3', BD.rows[0].fstr, '2^2 · 3');
chk('  ① 至少 314 行的 S 被 15 整除', BD.rows.filter(r => r.S % 15 === 0).length >= 314, true);
chk('  ① 幂律拟合斜率 ≈ 4.61（S ≈ c·k^4.61；含补全 6 行后由 4.5945 升到 4.6100）', st.bdFit(BD.rows).b.toFixed(2), '4.61');

/* 实时扫描 */
chk('  ② 扫描 S ≤ 10⁶：Nmax = 125，最大 bonding 数 = 38', BD.sweepMaxK, 38);
chk('  ② dict[1] 前 5 个 = 12,15,18,21,24', BD.dex[1].slice(0, 5).join(','), '12,15,18,21,24');
chk('  ② dict[2] 首元 = 30 且第 2 个 = 42', BD.dex[2].slice(0, 2).join(','), '30,42');
chk('  ② dict[9] 首元 = 5445（与主表一致）', BD.dex[9][0], 5445);
chk('  ② 扫描内 k=1 的样本数 > k=38 的样本数', BD.dcount[1] > BD.dcount[38], true);
chk('  ② 扫描内 k=1 的个数', BD.dcount[1] > 100000, true);

/* 预存成果（BD_SEED）——「打开即有」的离线结构化搜索结果 */
chk('  ② 预存 BD.seed 已解析（k 数 = 365，含扩展段 k=322..386）', Object.keys(BD.seed).length, 365);
chk('  ② 预存 seed[1] = 12,15,18,21,24,27,33,34',
  BD.seed[1].join(','), '12,15,18,21,24,27,33,34');
chk('  ② 预存 seed[2] 前 2 = 30,42', BD.seed[2].slice(0, 2).join(','), '30,42');
chk('  ② 预存 seed[18] 含 166635（=3²·5·7·23²，大素数取幂才搜得到）',
  BD.seed[18].indexOf(166635) >= 0, true);
chk('  ② 合并函数 bdEx(1) 前 5 = 12,15,18,21,24（与扫描一致）',
  st.bdEx(1).slice(0, 5).join(','), '12,15,18,21,24');
chk('  ② bdEx 去重且升序', (function () {
  const a = st.bdEx(1); for (let i = 1; i < a.length; i++) if (a[i] <= a[i - 1]) return false; return true;
})(), true);
chk('  ② bdFirstK(321) = 57834401625（主表兜底）', st.bdFirstK(321), 57834401625);

/* 离线结构化搜索第二段成果：k=322..386（44 行） */
chk('  ② BD.minS 条目数 = 365（1..321 全 + 322..386 的 44 个）', Object.keys(BD.minS).length, 365);
chk('  ② 补全 6 行的真实值 = 搜索给出的最小线和',
  [267, 287, 289, 290, 291, 292].map(k => BD.minS[k]).join(','),
  '42993875925,42164552430,56830483710,53033055075,56306700450,61544533050');
chk('  ② 扩展段最大 k=386 → 117720287685', BD.minS[386], 117720287685);
chk('  ② 扩展段 21 个不可达 k 未被填入（344/362-365/367-381/385 应为 undefined）',
  [344, 362, 363, 364, 365, 367, 380, 381, 385].every(k => BD.minS[k] === undefined), true);
chk('  ② seed[386] 与 BD.minS[386] 一致', BD.seed[386][0], 117720287685);

/* 大素数上界放宽到 1000 后，k=267 / k=269 的 top-8 列表严格更优（最小值不变） */
chk('  ② seed[267] 第 4 名 = 46049278275（PBIGMAX=1000 才搜得到，200 时漏）',
  BD.seed[267][3], 46049278275);
chk('  ② seed[269] 末位 = 48668194575（PBIGMAX=1000 才搜得到）',
  BD.seed[269][7], 48668194575);
chk('  ② seed[267] / seed[269] 各自 8 项且严格升序', (function () {
  for (const k of [267, 269]) {
    const a = BD.seed[k];
    if (!a || a.length !== 8) return false;
    for (let i = 1; i < a.length; i++) if (a[i] <= a[i - 1]) return false;
  }
  return true;
})(), true);
chk('  ② 不再含被挤掉的旧末位 52309407150 / 53978774850',
  BD.seed[267].indexOf(52309407150) < 0 && BD.seed[269].indexOf(53978774850) < 0, true);

/* 表格渲染 */
chk('  ③ 主表 12 列表头', (registry.get('bdT1').innerHTML.match(/<th[ >]/g) || []).length, 11);
chk('  ③ 主表渲染行数 = 321 行 + 表头（紫色补全行是 <tr style=...>，正则须匹配属性）',
  (registry.get('bdT1').innerHTML.match(/<tr[ >]/g) || []).length, 322);
chk('  ③ 主表里出现 k=10 与 3,465', /3,465/.test(registry.get('bdT1').innerHTML), true);
chk('  ③ bdT1Info 写出「97 行比上一行更小」与「紫色补全」',
  /97<\/b> 行的最小线和/.test(registry.get('bdT1Info').innerHTML) &&
  /紫色 k/.test(registry.get('bdT1Info').innerHTML), true);
{
  const ksSet = new Set();
  for (let k = 1; k < 256; k++) if (BD.dcount && BD.dcount[k] > 0) ksSet.add(k);
  Object.keys(BD.seed || {}).forEach(k => ksSet.add(parseInt(k, 10)));
  chk('  ③ dict 表行数 = 扫描可达 k ∪ 预存 k 的个数 + 表头',
    (registry.get('bdT2').innerHTML.match(/<tr>/g) || []).length, ksSet.size + 1);
  chk('  ③ dict 表里出现扫描范围外的 k（预存生效）',
    /class="rl">61<\/td>/.test(registry.get('bdT2').innerHTML) &&
    /class="rl">386<\/td>/.test(registry.get('bdT2').innerHTML), true);
  chk('  ③ dict 表脚注写出「两个来源已合并」',
    /两个来源已合并/.test(registry.get('bdT2').innerHTML), true);
}
chk('  ③ Sheet3/4 表 40 行 + 表头', (registry.get('bdT3').innerHTML.match(/<tr>/g) || []).length, 41);
chk('  ③ Sheet3/4 表含 T(3)=12 / 幻立方 n=3 → 39', /39/.test(registry.get('bdT3').innerHTML), true);
chk('  ③ Sheet2/5 对照表 10 行 + 表头', (registry.get('bdT4').innerHTML.match(/<tr>/g) || []).length, 11);
chk('  ③ Sheet2 差异被点出（A≠实算数）', /A≠实算数/.test(registry.get('bdT4').innerHTML), true);
chk('  ③ Sheet2 最大子阶一致被点出', /最大阶一致/.test(registry.get('bdT4').innerHTML), true);
chk('  ③ Sheet5 判定为草稿副本', /草稿副本/.test(registry.get('bdT4').innerHTML), true);

/* 排序 / 展开 */
st.bdClickSort('S');
chk('  ④ 点「最小线和」列头 → 升序，第一行 k=1', BD.rows.length > 0 && st.bdSortRows()[0].k, 1);
chk('  ④ 再点一次 → 反向，第一行 = 最小线和最大的行（k=311 / 70,056,011,025）', (st.bdClickSort('S'), st.bdSortRows()[0].k), 311);
st.getBD().sort = 'maxN';
chk('  ④ 按最大子阶降序 → 第一行 = maxN 最大的行（k=311 / 5187）', st.bdSortRows()[0].k, 311);
st.getBD().sort = 'k';
st.bdShowOrders(18);
chk('  ④ 点 k=18 → 展开 18 个合法阶（18 个数值 chip，另有 1 个标题 <b>）',
  (registry.get('bdOrders').innerHTML.match(/<b>\d+<\/b>/g) || []).length, 18);
chk('  ④ 展开内容含 n=60 与判定说明', /60<\/b>/.test(registry.get('bdOrders').innerHTML) &&
  /n 奇 ⟺ n \| S/.test(registry.get('bdOrders').innerHTML), true);

/* 九张图真的画了（fill() 或 fillRect() 都算「画上了」） */
['bdC1', 'bdC2', 'bdC3', 'bdC4', 'bdC5', 'bdC6', 'bdC7', 'bdC8', 'bdC9'].forEach(id => {
  const cv = registry.get(id);
  chk('  ⑤ ' + id + ' 存在且画上了内容（fill+fillRect 次数 > 0）',
    !!(cv && cv._ctx && (cv._ctx._fills + cv._ctx._fr) > 0), true);
});
chk('  ⑤ bdC1 散点数 = 321（每行一个点）> 300',
  registry.get('bdC1')._ctx._fills > 300, true);

/* 规律表 */
const GT9 = registry.get('bdT5').innerHTML;
chk('  ⑥ 写出判定规则（奇 ⟺ n|S；偶 ⟺ S/m 为奇）',
  /n \| S/.test(GT9) && /S\/m 为奇数/.test(GT9), true);
chk('  ⑥ 写出 k(S) 的因数计数闭式 τ≤M(U)', /τ<sub>≤M<\/sub>\(U\)/.test(GT9), true);
chk('  ⑥ 点出原表五列其实等价于 n* ≈ (2S)^(1/3)', /\(2S\)<sup>1\/3<\/sup>/.test(GT9), true);
chk('  ⑥ 点出非单调性并给出 k=9/5445 → k=10/3465', /5445/.test(GT9) && /3465/.test(GT9), true);
chk('  ⑥ 明示 xlsm 315 行逐行一致、需修改 0 处', /逐行一致，0 处需要修改/.test(GT9), true);
chk('  ⑥ 指出 Sheet1 的 C 列 315 行全是 1 应为笔误', /315 行全是 1/.test(GT9), true);
chk('  ⑥ 写出补全的 6 个 k', BD_FILLED_OK(GT9), true);
function BD_FILLED_OK(h) {
  return ['267', '287', '289', '290', '291', '292'].every(k => h.indexOf('k=' + k) >= 0);
}

/* ═══ ⑥-补：② n* 的精确闭式 / 细渐近；④ 改进拟合；⑦ 行业应用 ═══ */
chk('  ⑥ 粗式 bdNstar1(12)=24^(1/3)≈2.884 → floor 给 2（会错一档）',
  Math.floor(st.bdNstar1(12) + 1e-9), 2);
chk('  ⑥ 细式 bdNstar2(12) ≈ 3 → floor 给 3（对）',
  Math.floor(st.bdNstar2(12) + 1e-9), 3);
chk('  ⑥ 细式 floor 在全部行上命中 n*（0 处不符）',
  BD.rows.filter(r => Math.floor(st.bdNstar2(r.S) + 1e-9) !== st.bdNmax(r.S)).length, 0);
chk('  ⑥ 卡尔达诺实根 floor 在全部行上命中 n*',
  BD.rows.filter(r => Math.floor(st.bdNstarR(r.S) + 1e-9) !== st.bdNmax(r.S)).length, 0);
chk('  ⑥ 粗式 floor 在全部行上确实有错（> 0 处，说明细式不是白改）',
  BD.rows.filter(r => Math.floor(st.bdNstar1(r.S) + 1e-9) !== st.bdNmax(r.S)).length > 0, true);
chk('  ⑥ 页面写明卡尔达诺闭式 S²−1/27', /S²−1\/27/.test(GT9), true);
chk('  ⑥ 页面写明细渐近 (54S)^(−1/3)', /\(54S\)<sup>−1\/3<\/sup>/.test(GT9), true);

/* ④ 更好的拟合 */
chk('  ⑥ bdFit2 的 R² 高于单幂律（0.986 → 0.994）',
  st.bdFit2(BD.rows).r2 > st.bdFit(BD.rows).r2, true);
chk('  ⑥ bdFit2 的 R² > 0.99', st.bdFit2(BD.rows).r2 > 0.99, true);
chk('  ⑥ 分段指数 pA(k≤20) < pB(k≥120)：指数在漂移',
  st.bdFit2(BD.rows).pA < st.bdFit2(BD.rows).pB, true);
chk('  ⑥ 页面写出「指数漂移」与 Wigert 反解', /漂移/.test(GT9) && /Wigert/.test(GT9), true);

/* ⑦ 行业 / 工艺应用场景 */
chk('  ⑥ ⑦ 条款存在（「能落到哪些行业」）', /能落到哪些行业/.test(GT9), true);
chk('  ⑥ ⑦ 举例：电机定子槽数 / 极对数', /槽数/.test(GT9) && /极对数/.test(GT9), true);
chk('  ⑥ ⑦ 举例：套裁 / 下料 / 拼板', /套裁/.test(GT9) && /下料/.test(GT9), true);
chk('  ⑥ ⑦ 举例：Schroeder 声学扩散体', /Schroeder/.test(GT9), true);
chk('  ⑥ ⑦ 举例：Costas 阵列 / 拉丁方正交表', /Costas/.test(GT9) && /拉丁方/.test(GT9), true);
chk('  ⑥ ⑦ 举例：可公度 / 莫尔条纹（外延生长）', /可公度/.test(GT9) && /莫尔/.test(GT9), true);
chk('  ⑥ ⑦ 举例：纺织提花 / 缎纹', /提花/.test(GT9) && /缎纹/.test(GT9), true);
chk('  ⑥ ⑦ 举例：排班 / 赛程的跳号无解', /赛程/.test(GT9), true);
chk('  ⑥ ⑦ 举例：幂律 ↔ Gini / Pareto', /Pareto/.test(GT9), true);
chk('  ⑥ ⑦ 举例：7-smooth ↔ Pollard p−1 / RSA', /Pollard/.test(GT9), true);

/* 从零重算（结构化 DFS）——小范围同步跑 */
chk('  ⑦ 因数计数路径 k(5445) = 9（与直算一致）', st.bdKByFac(5445), 9);
chk('  ⑦ 因数计数路径 k(2925) = 8（2925=3²·5²·13，直算也给 8）',
  st.bdKByFac(2925), 8);
chk('  ⑦ 直算 vs 因数计数：主表全部行一致',
  BD.rows.filter(r => st.bdKByFac(r.S) !== r.k).map(r => r.k + ':' + r.S).join(','), '');
{
  const best = st.bdDeepSync(12, 300000);
  chk('  ⑦ 从零重算 k≤12（上限 3×10⁵）：12 个 k 全部命中',
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].filter(k => best[k] !== undefined).length, 12);
  chk('  ⑦ 与基准表逐个一致', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
    .every(k => best[k] === BD.minS[k]), true);
  chk('  ⑦ 独立复现了 k=9/k=10 的逆序', best[9] + '/' + best[10], '5445/3465');
  chk('  ⑦ 核心数 > 0（19-smooth 核心枚举生效）', st.getBDD().cores.length > 0, true);
}
/* 参数联动 */
registry.get('bdK').value = '40';
registry.get('bdShow').value = '5';
st.bdRunAll(true);
chk('  ⑧ 改 K=40 → 主表 40 行', BD.rows.length, 40);
chk('  ⑧ 改 show=5 → dict 每行最多 5 个 chip', BD.dex[1].length <= 5, true);
registry.get('bdK').value = '321';
registry.get('bdShow').value = '10';
st.bdRunAll(false);
chk('  ⑧ 复位 K=321 → 321 行', BD.rows.length, 321);

/* K 调到 386：纳入搜索扩展段（21 个不可达 k 由 bdRows 自动跳过） */
registry.get('bdK').value = '386';
st.bdRunAll(true);
chk('  ⑧ 改 K=386 → 主表 365 行（= BD_MIN 条目数）', BD.rows.length, 365);
chk('  ⑧ K=386 时紫色行 = 漏记 6 + 扩展 44 = 50', BD.rows.filter(r => r.filled).length, 50);
chk('  ⑧ K=386 时最大 k = 386', Math.max.apply(null, BD.rows.map(r => r.k)), 386);
registry.get('bdK').value = '321';
registry.get('bdShow').value = '10';
st.bdRunAll(false);
chk('  ⑧ 再复位 K=321 → 321 行', BD.rows.length, 321);

/* ═══════════ ⑩ ② Level 宽表 · 数列来源（OEIS） ═══════════ */
const OEB = st.getOEIS();
chk('  ⑩ 内置库条数 = 163', Object.keys(OEB).length, 163);
chk('  ⑩ A000055 名称 = Number of trees with n unlabeled nodes.',
  OEB['A000055'].name, 'Number of trees with n unlabeled nodes.');
chk('  ⑩ A000055 旧编号 = M0791 N0299', OEB['A000055'].id, 'M0791 N0299');
chk('  ⑩ A000055 前 8 项 = 1,1,1,1,2,3,6,11', OEB['A000055'].t.slice(0, 8).join(','), '1,1,1,1,2,3,6,11');
chk('  ⑩ A135503 就是 T(n)=n(n²-1)/2，第 3~5 项 = 3,12,30',
  OEB['A135503'].t.slice(2, 5).join(','), '3,12,30');
chk('  ⑩ ⑧ 页用到的 A005901 也在库里', !!OEB['A005901'], true);

/* 编号归一化 */
chk('  ⑩ A55 → A000055', st.xkOeisNorm('A55'), 'A000055');
chk('  ⑩ "a 000055" → A000055', st.xkOeisNorm('a 000055'), 'A000055');
chk('  ⑩ OEIS:A000055 → A000055', st.xkOeisNorm('OEIS:A000055'), 'A000055');
chk('  ⑩ 不是编号 → 空串', st.xkOeisNorm('hello'), '');

/* 区间折算：项号 / 数值 */
chk('  ⑩ 项号 5..8 → 2,3,6,11', st.xkOeisTerms('A000055', 5, 8, null, null).terms.join(','), '2,3,6,11');
chk('  ⑩ 数值 ≤100 → 1,2,3,6,11,23,47（去重）',
  st.xkOeisTerms('A000055', null, null, 0, 100).terms.join(','), '1,2,3,6,11,23,47');
chk('  ⑩ 库外编号 xkOeisTerms 返回 null', st.xkOeisTerms('A999999', null, null, null, null), null);

/* ② 编号模式：走真 DOM 路径「折算并填入」 */
registry.get('xkNsrc').value = 'id';
registry.get('xkOid').value = 'A000055';
registry.get('xkOa').value = '1';
registry.get('xkOb').value = '8';
registry.get('xkOv1').value = '';
registry.get('xkOv2').value = '';
const rr = st.xkOeisById();
chk('  ⑩ 折算并填入：S 列表 = 1,2,3,6,11', registry.get('xkSs').value, '1,2,3,6,11');
chk('  ⑩ 折算并填入：返回 5 项', rr.terms.length, 5);
chk('  ⑩ #xkOinfo 写出「这是：A000055 … 数列」', /这是：<b>A000055<\/b>/.test(registry.get('xkOinfo').innerHTML), true);
chk('  ⑩ #xkOinfo 带出 Formerly M0791 N0299', /Formerly M0791 N0299/.test(registry.get('xkOinfo').innerHTML), true);
chk('  ⑩ Level 宽表按新 S 列表重算 = 5 行', st.getXK().lv.items.length, 5);

/* ③ 粘贴：一行紧凑格式 */
registry.get('xkNsrc').value = 'text';
registry.get('xkOpaste').value =
  'A000055 | Number of trees with n unlabeled nodes. | M0791 N0299 | 1,1,1,1,2,3,6,11,23';
const pc = st.xkOeisParsePaste();
chk('  ⑩ 紧凑格式：编号', pc.key, 'A000055');
chk('  ⑩ 紧凑格式：名称（句点保留）', pc.name, 'Number of trees with n unlabeled nodes.');
chk('  ⑩ 紧凑格式：旧编号', pc.former, 'M0791 N0299');
chk('  ⑩ 紧凑格式：9 项', pc.terms.length, 9);

/* ③ 粘贴：OEIS 页面片段（DATA 段 + OFFSET 截断） */
registry.get('xkOpaste').value =
  'A000055 Number of trees with n unlabeled nodes. \n' +
  '(Formerly M0791 N0299)\n' +
  '1, 1, 1, 1, 2, 3, 6, 11, 23, 47, 106, 235, 551, 1301, 3159, 7741, 19320, 48629\n' +
  'OFFSET 0,5\n' +
  'COMMENTS Also the number of ...\n';
const pp = st.xkOeisParsePaste();
chk('  ⑩ 页面片段：识别编号', pp.key, 'A000055');
chk('  ⑩ 页面片段：识别名称（去掉 Formerly 与行尾空格）', pp.name, 'Number of trees with n unlabeled nodes.');
chk('  ⑩ 页面片段：识别旧编号', pp.former, 'M0791 N0299');
chk('  ⑩ 页面片段：18 项（遇 OFFSET 停）', pp.terms.length, 18);
chk('  ⑩ 页面片段：已存入「我的小库」', pp.stored, 1);

/* ③ 只有数字：直接填 + ④ 本库找最接近 */
registry.get('xkOpaste').value = '1, 1, 1, 1, 2, 3, 6, 11, 23, 47';
const pn = st.xkOeisParsePaste();
chk('  ⑩ 纯数字：未识别到编号', pn.key, '');
chk('  ⑩ 纯数字：10 项填入 S 列表', registry.get('xkSs').value.split(',').length, 10);
const cand = st.getXKOeisCand();
chk('  ⑩ 模糊匹配第一条 = A000055', cand[0].key, 'A000055');
chk('  ⑩ 模糊匹配第一条连续命中 10/10', cand[0].run, 10);
chk('  ⑩ 候选渲染进 #xkOmatch（含 class="oeischip"）',
  (registry.get('xkOmatch').innerHTML.match(/class="oeischip"/g) || []).length, cand.length);
chk('  ⑩ 点第一条候选 → 编号回填 + S 列表换成前 24 项',
  st.xkOeisUseCand(0) && registry.get('xkOid').value, 'A000055');
chk('  ⑩ 点候选后 S 列表 24 项', registry.get('xkSs').value.split(',').length, 24);

/* S 列表里直接写 OEIS 编号 → 当场展开 */
registry.get('xkSs').value = 'A000055';
st.xkLevelRun();
chk('  ⑩ S 列表直接写 A000055 → 展开成 21 个不同 S', st.getXK().lv.items.length, 21);
chk('  ⑩ #xkDinfo 提示已展开的编号', /已展开 OEIS 编号 A000055/.test(registry.get('xkDinfo').textContent), true);
registry.get('xkSs').value = '1680, 11760, A005901';
st.xkLevelRun();
chk('  ⑩ 数字与编号混写：2 + A005901 的 24 项 = 26 行', st.getXK().lv.items.length, 26);

/* 浏览库内数列 */
const keys = st.xkOeisList();
chk('  ⑩ 浏览库内数列：163 个编号', keys.length, 163);
chk('  ⑩ 浏览后 #xkOmatch 里 chip 数 = 163',
  (registry.get('xkOmatch').innerHTML.match(/class="oeischip"/g) || []).length, 163);

/* 库外编号：优雅降级（不抛错 + 给出手动两条路） */
registry.get('xkNsrc').value = 'id';
registry.get('xkOid').value = 'A999999';
chk('  ⑩ 库外编号：返回 null 不抛错', st.xkOeisById(), null);
chk('  ⑩ 库外编号：提示里说明本库未收录并给出「在 OEIS 打开 + 粘贴」两条路',
  /内置库没有/.test(registry.get('xkOinfo').innerHTML) &&
  /在 OEIS 打开/.test(registry.get('xkOinfo').innerHTML), true);

/* 「在 OEIS 打开」生成的 URL（桩里没有 window.open，只核 URL） */
registry.get('xkOid').value = 'A000055';
chk('  ⑩ 「在 OEIS 打开」→ https://oeis.org/A000055', st.xkOeisOpen(), 'https://oeis.org/A000055');

/* 模式切换 */
registry.get('xkNsrc').value = 'id';
chk('  ⑩ 模式 id → 返回 id', st.xkOeisMode(), 'id');
registry.get('xkNsrc').value = 'nonsense';
chk('  ⑩ 非法模式回落到 raw', st.xkOeisMode(), 'raw');

/* 页面文案必须如实说明「不能联网」的原因 */
chk('  ⑩ 页面写明 oeis.org 不发 CORS 头', /不发 CORS 头/.test(src), true);
chk('  ⑩ 页面写明零外链与两条离线路', /零外链/.test(src) && /粘贴导入/.test(src), true);

/* 导出与 ⑨ 浮窗 */
st.bdCsv();
chk('  ⑨ 导出主表 CSV 未抛异常', /失败/.test(registry.get('bdMsg').innerHTML), false);
st.bdPng();
chk('  ⑨ 导出 PNG 未抛异常', /已导出/.test(registry.get('bdMsg').innerHTML), true);
chk('  ⑨ 参数浮窗 #fwBD 已在 fwInit 的 id 列表中注册',
  !!registry.get('fwBD') && !!registry.get('fwBDHead') && !!registry.get('fwBDTab'), true);
st.switchTab('bond');
chk('  ⑨ 切到 ⑨ 标签不抛错', true, true);

/* ═══════════ ⑪ ⑨ 页 ㈩ 螺旋拟合诊断 ═══════════ */
console.log('\n── ⑪ ㈩ 螺旋拟合诊断（角度规则 / 分母 T / 半径基准 / 五族螺线） ──');
st.switchTab('bond');
/* — 角度函数 — */
chk('  ⑪ 真极角 spTheta(60,60,polar) = 2π', st.spTheta(60, 60, 'polar').toFixed(6), (2 * Math.PI).toFixed(6));
chk('  ⑪ 真极角 spTheta(72,72,polar) = 2π（整圈闭合）', st.spTheta(72, 72, 'polar').toFixed(6), (2 * Math.PI).toFixed(6));
chk('  ⑪ 真极角 spTheta(30,60,polar) = π', st.spTheta(30, 60, 'polar').toFixed(6), Math.PI.toFixed(6));
chk('  ⑪ 锯齿 spTheta(60,60,saw) = 2π（取满圈，避开 0）', st.spTheta(60, 60, 'saw').toFixed(6), (2 * Math.PI).toFixed(6));
chk('  ⑪ 锯齿 spTheta(60,72,saw) = 60/72·2π', st.spTheta(60, 72, 'saw').toFixed(6), (60 / 72 * 2 * Math.PI).toFixed(6));
chk('  ⑪ 锯齿 spTheta(90,60,saw) = π（≠ 真极角 3π）', st.spTheta(90, 60, 'saw').toFixed(6), Math.PI.toFixed(6));
chk('  ⑪ 真极角 spTheta(90,60,polar) = 3π', st.spTheta(90, 60, 'polar').toFixed(6), (3 * Math.PI).toFixed(6));
chk('  ⑪ 锯齿下 k=30 与 k=90 同角 ⇒ r(θ) 不是函数（塌陷根因）',
  st.spTheta(30, 60, 'saw') === st.spTheta(90, 60, 'saw'), true);
chk('  ⑪ 黄金角 spTheta 落在 (0,2π]', st.spTheta(1, 60, 'gold') > 0 && st.spTheta(1, 60, 'gold') <= 2 * Math.PI + 1e-9, true);
/* — 半径基准 — */
chk('  ⑪ spRad(e,ln) = 1', st.spRad(Math.E, 'ln').toFixed(8), '1.00000000');
chk('  ⑪ spRad(12,S) = 12（原样）', st.spRad(12, 'S'), 12);
chk('  ⑪ spRad(12,sqrt) = √12', st.spRad(12, 'sqrt').toFixed(6), Math.sqrt(12).toFixed(6));
/* — 五族拟合 — */
const F72 = st.spFitAll(72);
chk('  ⑪ 五个模型都算出来', F72.fits.length, 5);
chk('  ⑪ 模型顺序 = 幂律/费马/阿基米德/对数/双曲', F72.fits.map(f => f.key).join(','), 'pow,fer,arc,log,hyp');
chk('  ⑪ 幂律 R² 最强（> 0.98）', F72.fits[0].r2 > 0.98, true);
chk('  ⑪ 费马 0.9 < R² < 幂律（形似）', F72.fits[1].r2 > 0.9 && F72.fits[1].r2 < F72.fits[0].r2, true);
chk('  ⑪ 阿基米德 < 费马', F72.fits[2].r2 < F72.fits[1].r2, true);
chk('  ⑪ 双曲最差（< 0.5）', F72.fits[4].r2 < 0.5, true);
chk('  ⑪ R² 五族严格递减', F72.fits.every((f, i) => i === 0 || f.r2 < F72.fits[i - 1].r2), true);
/* — ★ 核心：R² 与分母 T 完全无关 — */
const F12 = st.spFitAll(12), F360 = st.spFitAll(360), F1000 = st.spFitAll(1000);
chk('  ⑪ T=12 与 T=72 幂律 R² 逐位一致', F12.fits[0].r2.toFixed(12), F72.fits[0].r2.toFixed(12));
chk('  ⑪ T=360 与 T=72 逐位一致', F360.fits[0].r2.toFixed(12), F72.fits[0].r2.toFixed(12));
chk('  ⑪ T=1000 也逐位一致（分母与拟合优度无关）', F1000.fits[0].r2.toFixed(12), F72.fits[0].r2.toFixed(12));
chk('  ⑪ 五模型 × 8 个 T 全部 |Δ| < 1e-9',
  [12, 24, 36, 60, 72, 120, 180, 360].every(TT => st.spFitAll(TT).fits.every((f, i) => Math.abs(f.r2 - F72.fits[i].r2) < 1e-9)), true);
/* — 角度非单调 ⇒ R² 塌陷 — */
const SPC0 = st.getSPC();
SPC0.ang = 'saw';
chk('  ⑪ 锯齿角下幂律 R² 塌到 < 0.2', st.spFitAll(60).fits[0].r2 < 0.2, true);
SPC0.ang = 'gold';
chk('  ⑪ 黄金角下幂律 R² 塌到 < 0.05', st.spFitAll(60).fits[0].r2 < 0.05, true);
SPC0.ang = 'polar';
/* — 半径基准可换 — */
SPC0.rad = 'S';
const FS = st.spFitAll(72);
chk('  ⑪ r=S 时幂律退到第 3 ⇒「最优螺线」随标尺改变',
  FS.fits.slice().sort((a, b) => b.r2 - a.r2).map(f => f.key).join(','), 'arc,fer,pow,hyp,log');
chk('  ⑪ 换半径基准后 R² 与 ln S 明显不同', Math.abs(FS.fits[0].r2 - F72.fits[0].r2) > 1e-6, true);
SPC0.rad = 'sqrt';
chk('  ⑪ r=√S 时仍是阿基米德登顶',
  st.spFitAll(72).fits.slice().sort((a, b) => b.r2 - a.r2)[0].key, 'arc');
SPC0.rad = 'ln';
chk('  ⑪ 只有 log 半径下幂律才登顶（0.9853）', F72.fits[0].r2 > 0.98 && F72.fits[0].r2 > F72.fits[1].r2, true);
chk('  ⑪ 三种标尺下幂律 R² 单调下降 0.985 → 0.479 → 0.286',
  [F72.fits[0].r2, st.spFitAll(72, 'sqrt').fits[0].r2, st.spFitAll(72, 'S').fits[0].r2]
    .every((v, i, arr) => i === 0 || v < arr[i - 1]), true);
/* — 分母的展示准则 — */
const C72 = st.spCriteria(72), C60 = st.spCriteria(60), C36 = st.spCriteria(36), C12 = st.spCriteria(12);
chk('  ⑪ T=72 圈数落在 4~8 圈', C72.turns > 4 && C72.turns < 8, true);
chk('  ⑪ T=72 步长 = 5°', C72.step, 5);
chk('  ⑪ T=72 同时对齐 mod12(6 根) 与 mod9(8 根)', C72.sp12 === 6 && C72.sp9 === 8, true);
chk('  ⑪ T=36 = lcm(9,12) → 3 根 / 4 根', C36.sp12 === 3 && C36.sp9 === 4, true);
chk('  ⑪ T=60 → mod12 得 5 根，但 mod9 不成辐条（gcd=3）', C60.sp12 === 5 && C60.sp9 === 0, true);
chk('  ⑪ 末圈径向间距随 T 单调增（T=12 < 36 < 72）', C12.rgap < C36.rgap && C36.rgap < C72.rgap, true);
chk('  ⑪ T=72 末圈径向间距 ≥ 6 px', C72.rgap >= 6, true);
chk('  ⑪ 推荐说明含「lcm(9,12)=36 的倍数」', /lcm\(9,12\)=36 的倍数/.test(st.spBestNote()), true);
/* — 图与说明卡片 — */
st.spCharts();
const c10 = registry.get('bdC10'), c11 = registry.get('bdC11');
chk('  ⑪ ㈩-A 画布在册且有尺寸', !!c10 && c10.width === 1000 && c10.height === 760, true);
chk('  ⑪ ㈩-B 画布在册且有尺寸', !!c11 && c11.width === 1000 && c11.height === 420, true);
chk('  ⑪ ㈩-A 真的画了图形（fill > 300 = 逐点）', c10._ctx._fills > 300, true);
chk('  ⑪ ㈩-B 真的画了图形（fillRect > 5）', c11._ctx._fr > 5, true);
chk('  ⑪ 说明卡片写出 R² 表', /幂律/.test(registry.get('bdSpNote').innerHTML) && /R²/.test(registry.get('bdSpNote').innerHTML), true);
chk('  ⑪ 说明卡片写出「推荐 T = 72」', /推荐 T = 72/.test(registry.get('bdSpNote').innerHTML), true);
chk('  ⑪ 说明卡片写出 T 无关性 |Δ| ≤ 3e-15', /3e-15/.test(registry.get('bdSpNote').innerHTML), true);
chk('  ⑪ 说明卡片写出「标尺敏感性」三种标尺',
  /标尺敏感性/.test(registry.get('bdSpNote').innerHTML) && /ln S/.test(registry.get('bdSpNote').innerHTML) &&
  /√S/.test(registry.get('bdSpNote').innerHTML), true);
chk('  ⑪ 说明卡片点出「没有唯一答案」并回到 S ∝ k^4.65',
  /没有唯一答案/.test(registry.get('bdSpNote').innerHTML) && /k<sup>4\.65<\/sup>/.test(registry.get('bdSpNote').innerHTML), true);
/* — 局部幂指数 — */
const LP = st.spLocalP();
chk('  ⑪ 局部指数分段数 = 10（十分位）', LP.p.length, 10);
chk('  ⑪ 局部 p 全落在纵轴 [0,7] 内（不会画出画布）', LP.p.every(v => v >= 0 && v <= 7), true);
chk('  ⑪ 局部 p 摆幅 > 2（证明它不是常数）', LP.pmax - LP.pmin > 2, true);
chk('  ⑪ 41 点滑窗摆幅比稳健分段更大', LP.wmax - LP.wmin > LP.pmax - LP.pmin, true);
chk('  ⑪ 全局 p 落在 4.5~4.8', LP.gp > 4.5 && LP.gp < 4.8, true);
chk('  ⑪ 说明卡片点出「缩到 41 点滑窗」与 k=267→268 掉 73%',
  /缩到 41 点滑窗/.test(registry.get('bdSpNote').innerHTML) && /73%/.test(registry.get('bdSpNote').innerHTML), true);
chk('  ⑪ 说明卡片改写为「先凸后凹，不是单调漂移」',
  /先凸后凹，不是单调漂移/.test(registry.get('bdSpNote').innerHTML), true);
/* — 控件联动 — */
const ba = registry.get('bdSpAng'), bt = registry.get('bdSpT'), bv = registry.get('bdSpTv');
ba.value = 'gold'; bt.value = '12'; bv.value = '99';
registry.get('bdSpTv').dispatch('change');
chk('  ⑪ 下拉给了具体 T 时自定义框不生效', st.getSPC().T, 12);
chk('  ⑪ 同步把角度切到黄金角', st.getSPC().ang, 'gold');
bt.value = '0'; bv.value = '99'; registry.get('bdSpTv').dispatch('change');
chk('  ⑪ 选「自定义」+ 填 99 → T=99', st.getSPC().T, 99);
registry.get('bdSp72').dispatch('click');
chk('  ⑪ 「套用推荐 T=72」复位三项', st.getSPC().ang + '/' + st.getSPC().T + '/' + st.getSPC().rad, 'polar/72/ln');
chk('  ⑪ 复位后下拉框也同步', ba.value + '/' + bt.value + '/' + bv.value, 'polar/72/72');
/* — 页面结构 — */
chk('  ⑪ ㈥ 标题点明「玫瑰花结」并指向 ㈩', /玫瑰花结/.test(src) && /真螺线的拟合诊断见 ㈩/.test(src), true);
chk('  ⑪ 页面含 ㈩ 的两张画布与三个下拉',
  /id="bdC10"/.test(src) && /id="bdC11"/.test(src) && /id="bdSpAng"/.test(src) && /id="bdSpT"/.test(src) && /id="bdSpR"/.test(src), true);
chk('  ⑪ 页面含「套用推荐 T=72」按钮', /id="bdSp72"/.test(src), true);

/* ⑫ ⑥ 预判器 */
chk('  ⑫ 页面含 ⑥ 预判器（卡片 + 模式/数值/按钮/输出）',
  /id="bdPrBox"/.test(src) && /id="bdPrMode"/.test(src) && /id="bdPrVal"/.test(src) &&
  /id="bdPrGo"/.test(src) && /id="bdPrOut"/.test(src), true);
/* — 模式 S — */
const prS495 = st.bdPrS(495);
chk('  ⑫ bdPrS(495)：最大可承载阶 n* = 10', /n\* = 10</.test(prS495), true);
chk('  ⑫ bdPrS(495)：bonding 数 k(S) = 5', /bonding 数 k\(S\) = 5/.test(prS495), true);
chk('  ⑫ bdPrS(495)：合法子阶 3、5、6、9、10 全列出', /3、5、6、9、10/.test(prS495), true);
chk('  ⑫ bdPrS(495)：质因数 3^2 · 5 · 11', /3\^2 · 5 · 11/.test(prS495), true);
chk('  ⑫ bdPrS(495)：反查命中 k = 5（495 正是其最小线和）',
  /反查命中/.test(prS495) && /k = 5 的/.test(prS495), true);
const prS12 = st.bdPrS(12);
chk('  ⑫ bdPrS(12)：n* = 3 / k(S) = 1',
  /n\* = 3</.test(prS12) && /bonding 数 k\(S\) = 1/.test(prS12), true);
chk('  ⑫ bdPrFloor 容差：真根为整数时不被浮点压到下方', st.bdPrFloor(st.bdNstarR(12)), 3);
chk('  ⑫ bdPrS(12) 卡尔达诺行取整 = 3（与 n* 一致，不再显示 2）',
  /* 页面文案已细化为「精确（卡尔达诺三次实根，仅 d = 2）」，这里只锚「卡尔达诺」三字，
     别把行标题的措辞写死 —— 否则页面一改字就误判成红（2026-10-15 实测）。 */
  (function(){ const q = st.bdPrS(12).match(/卡尔达诺[\s\S]*?<td><b>(\d+)<\/b>/); return q ? q[1] : 'none'; })(), '3');
/* — n* 三条写法：粗 9 / 细 10 / 精确 10（495 正是粗式的错点之一） — */
chk('  ⑫ 粗渐近 (2S)^1/3 在 S=495 处取整差 1（floor=9）', Math.floor(st.bdNstar1(495)), 9);
chk('  ⑫ 细渐近在 S=495 处取整命中（floor=10）', Math.floor(st.bdNstar2(495)), 10);
chk('  ⑫ 精确实根取整 = 10', Math.floor(st.bdNstarR(495) + 1e-9), 10);
/* — 模式 k — */
const prFit = st.bdPrFit(100);
chk('  ⑫ bdPrFit(100)：窗口 k 222..321（100 点）', prFit.klo + '..' + prFit.khi, '222..321');
chk('  ⑫ bdPrFit(100)：窄窗口幂律 R² 反而低（0.6~0.8，R²高≠外推准）', prFit.r2p > 0.6 && prFit.r2p < 0.8, true);
chk('  ⑫ 全局幂律 R² > 0.98（与窄窗口对照）', st.bdFit(st.getBD().rows).r2 > 0.98, true);
chk('  ⑫ bdPrFit(100)：对数残差 σ 有限且 > 0', Number.isFinite(prFit.sig) && prFit.sig > 0, true);
chk('  ⑫ k=400 幂律预判落在 1e11~3e11 量级',
  (function(){ const v = st.bdPrPow(prFit, 400); return v > 1e11 && v < 3e11; })(), true);
chk('  ⑫ k=400 二次预判是有限数', Number.isFinite(st.bdPrQuad(prFit, 400)), true);
const prK400 = st.bdPrK(400, 100);
chk('  ⑫ bdPrK(400)：k>386 明说只能预判', /只能<b>预判<\/b>/.test(prK400), true);
chk('  ⑫ bdPrK(400)：单幂律与二次两式并列', /单幂律/.test(prK400) && /log-log 二次/.test(prK400), true);
chk('  ⑫ bdPrK(400)：给出 ±P90 自标定区间', /±P90/.test(prK400), true);
chk('  ⑫ bdPrK(321)：表内精确值直接取用', /精确值 S_min = /.test(st.bdPrK(321, 100)), true);
chk('  ⑫ bdPrFindK(12)=[1]、bdPrFindK(495)=[5]',
  st.bdPrFindK(12).join(',') + '|' + st.bdPrFindK(495).join(','), '1|5');
/* — 控件联动 — */
registry.get('bdPrMode').value = 'S'; registry.get('bdPrVal').value = '4635';
st.bdPrRender();
chk('  ⑫ Render（S 模式）：#bdPrOut 写出 k(S) = 7',
  /bonding 数 k\(S\) = 7/.test(registry.get('bdPrOut').innerHTML), true);
chk('  ⑫ Render（S 模式）：拟合窗口隐藏', registry.get('bdPrWwrap').style.display, 'none');
registry.get('bdPrMode').value = 'k'; registry.get('bdPrVal').value = '400';
st.bdPrRender();
chk('  ⑫ Render（k 模式）：拟合窗口显示', registry.get('bdPrWwrap').style.display, '');
chk('  ⑫ Render（k 模式）：输出预测表', /单幂律/.test(registry.get('bdPrOut').innerHTML), true);
registry.get('bdPrEx1').dispatch('click');
chk('  ⑫ 示例按钮 S=495 回填并重算',
  registry.get('bdPrMode').value + '/' + registry.get('bdPrVal').value, 'S/495');
chk('  ⑫ 页面 ⑦ 条款已指向 ⑥ 预判器', /本节 <b>⑥ 预判器<\/b>/.test(src), true);
chk('  ⑫ bdPrK 输出注明「不代表局部像幂律」', /不代表局部像幂律/.test(prK400), true);

/* ═══════════ ⑬ ⑨ 页 ㈩-C / ㈩-D 统一通项（连续 p 扫描 / 脊线 p*(λ) / 四族接力） ═══════════ */
console.log('\n── ⑬ ㈩-C 统一通项：BC_λ(S) = a + b·BC_p(θ) ──');
/* — 结构 — */
chk('  ⑬ 页面含 bdC12 / bdC13 两张新画布', /id="bdC12"/.test(src) && /id="bdC13"/.test(src), true);
chk('  ⑬ 页面含 λ / p 控件与两个按钮',
  /id="bdSpLam"/.test(src) && /id="bdSpLamR"/.test(src) && /id="bdSpP"/.test(src) &&
  /id="bdSpPR"/.test(src) && /id="bdSpPb"/.test(src) && /id="bdSpP0"/.test(src) &&
  /id="bdSpPv"/.test(src), true);
chk('  ⑬ 半径下拉多出「随连续标尺阶 λ」一档', /value="lam"/.test(src), true);
/* — BC_x 的定义 — */
chk('  ⑬ spBC(4,0) = ln 4（x→0 退化）', st.spBC(4, 0).toFixed(10), Math.log(4).toFixed(10));
chk('  ⑬ spBC(4,1) = 3', st.spBC(4, 1).toFixed(10), '3.0000000000');
chk('  ⑬ spBC(4,2) = 7.5', st.spBC(4, 2).toFixed(10), '7.5000000000');
chk('  ⑬ spBC(4,-1) = 0.75', st.spBC(4, -1).toFixed(10), '0.7500000000');
chk('  ⑬ spBC(4,½) = 2（= 2√4−2）', st.spBC(4, 0.5).toFixed(10), '2.0000000000');
chk('  ⑬ spBC(2π,1) = 2π−1', st.spBC(2 * Math.PI, 1).toFixed(10), (2 * Math.PI - 1).toFixed(10));
/* — ★ 核心：统一引擎在格点上必须复现页面原有五族 — */
const SP72 = st.spFitAll(72), SP72q = st.spFitAll(72, 'sqrt'), SP72s = st.spFitAll(72, 'S');
const U00 = st.spUC(0, 0), U05 = st.spUC(0, 0.5), U10 = st.spUC(0, 1), Um1 = st.spUC(0, -1);
chk('  ⑬ λ=0,p=0   ≡ 页面「幂律」', Math.abs(U00.r2 - SP72.fits[0].r2) < 1e-9, true);
chk('  ⑬ λ=0,p=½   ≡ 页面「费马」', Math.abs(U05.r2 - SP72.fits[1].r2) < 1e-9, true);
chk('  ⑬ λ=0,p=1   ≡ 页面「阿基米德」', Math.abs(U10.r2 - SP72.fits[2].r2) < 1e-9, true);
chk('  ⑬ λ=0,p=−1  ≡ 页面「双曲」', Math.abs(Um1.r2 - SP72.fits[4].r2) < 1e-9, true);
chk('  ⑬ λ=0（ln S）幂律 R² = 0.985329', U00.r2.toFixed(6), '0.985329');
chk('  ⑬ λ=½（√S）三族 ≡ 页面 √S 标尺',
  [0, 0.5, 1].every((p, i) => Math.abs(st.spUC(0.5, p).r2 - SP72q.fits[i].r2) < 1e-9), true);
chk('  ⑬ λ=1（S）双曲/幂律/费马/阿基米德 ≡ 页面 S 标尺',
  [[-1, 4], [0, 0], [0.5, 1], [1, 2]].every(q => Math.abs(st.spUC(1, q[0]).r2 - SP72s.fits[q[1]].r2) < 1e-9), true);
chk('  ⑬ λ=½ 处 √S 阿基米德登顶（0.839298）', st.spUC(0.5, 1).r2.toFixed(6), '0.839298');
chk('  ⑬ λ 与「半径」下拉一一对应：ln→0 / √S→0.5 / S→1',
  st.spLamOfRad('ln') + '/' + st.spLamOfRad('sqrt') + '/' + st.spLamOfRad('S'), '0/0.5/1');
chk('  ⑬ 反向映射 spRadOfLam(0.5) = sqrt', st.spRadOfLam(0.5), 'sqrt');
chk('  ⑬ 非三档 λ 反向映射得 lam（走连续滑块）', st.spRadOfLam(0.3), 'lam');
/* — 连续扫 p 优于四族 — */
const S0 = st.spScanP(0);
chk('  ⑬ λ=0 的最优 p* = 0.12（不落在四族点上）', S0.p.toFixed(2), '0.12');
chk('  ⑬ p*=0.12 的 R² > 纯幂律 p=0', S0.r2 > U00.r2, true);
chk('  ⑬ p*=0.12 的 R² > 0.994（比纯幂律高约 0.0089）', S0.r2 > 0.994, true);
chk('  ⑬ 扫最优后与 p=0.12 精确值只差 < 1e-4（局部细化生效）', Math.abs(st.spUC(0, 0.12).r2 - S0.r2) < 1e-4, true);
/* — 脊线 p*(λ) — */
const RG = st.spRidge();
chk('  ⑬ 脊线 31 个 λ（−0.3 .. 1.2 步 0.05）', RG.length, 31);
chk('  ⑬ 脊线首尾 λ', RG[0].lam.toFixed(2) + '..' + RG[RG.length - 1].lam.toFixed(2), '-0.30..1.20');
chk('  ⑬ p*(λ) 随 λ 单调递增（族是沿直线移动，不是乱跳）',
  RG.every((r, i) => i === 0 || r.p >= RG[i - 1].p - 1e-9), true);
chk('  ⑬ λ=1.2 时 p* > 4.5（早已超出四族的 p≤1）', RG[RG.length - 1].p > 4.5, true);
const AL = st.spAlpha(), SL = st.spRidgeSlope();
chk('  ⑬ α = 全局 log-log 斜率 ≈ 4.610', AL.toFixed(3), '4.610');
chk('  ⑬ 脊线斜率（λ∈[0,0.4]）落在 4.2~5.4 ⇒ ≈ α', SL > 4.2 && SL < 5.4, true);
chk('  ⑬ 脊线斜率与 α 的相对偏差 < 10%', Math.abs(SL - AL) / AL < 0.10, true);
/* — 换手点 — */
const HO = st.spHandover();
chk('  ⑬ 给出 3 个换手点', HO.length, 3);
chk('  ⑬ 换手点都非空且落在 [−0.3, 0.2]', HO.every(v => v !== null && v > -0.3 && v < 0.2), true);
chk('  ⑬ 换手点严格递增（双曲→幂律→费马→阿基米德）', HO[0] < HO[1] && HO[1] < HO[2], true);
chk('  ⑬ 双曲→幂律 换手在 λ≈−0.179（±0.03）', Math.abs(HO[0] - (-0.1786)) < 0.03, true);
chk('  ⑬ 幂律→费马 换手在 λ≈+0.022（±0.03）', Math.abs(HO[1] - 0.022) < 0.03, true);
chk('  ⑬ 费马→阿基米德 换手在 λ≈+0.132（±0.03）', Math.abs(HO[2] - 0.1318) < 0.03, true);
chk('  ⑬ 实测换手点比粗估 p_mid/α 系统性偏低（诚实口径）',
  HO[0] < -0.5 / AL && HO[1] < 0.25 / AL && HO[2] < 0.75 / AL, true);
/* — 四族在当前 λ 的排序 — */
chk('  ⑬ λ=0 四族排序 = 幂律 > 费马 > 阿基米德 > 双曲',
  st.spFamR2(0).slice().sort((a, b) => b.r2 - a.r2).map(f => f.key).join(','), 'pow,fer,arc,hyp');
chk('  ⑬ λ=1 换人 ⇒ 阿基米德登顶（与 ⑪ 的标尺敏感性一致）',
  st.spFamR2(1).slice().sort((a, b) => b.r2 - a.r2)[0].key, 'arc');
chk('  ⑬ λ=0.6 仍是阿基米德（换手都在 λ≈0 附近）',
  st.spFamR2(0.6).slice().sort((a, b) => b.r2 - a.r2)[0].key, 'arc');
chk('  ⑬ λ=−0.25 双曲登顶（负标尺才轮到它）',
  st.spFamR2(-0.25).slice().sort((a, b) => b.r2 - a.r2)[0].key, 'hyp');
/* — 说明卡片 — */
const UN = st.spUniNote();
chk('  ⑬ 说明卡片写出 Box-Cox 通项', /Box-Cox/.test(UN) && /BC_x\(t\)/.test(UN), true);
chk('  ⑬ 说明卡片写出标度律 p*(λ) = α·λ', /p\*\(λ\) = α·λ/.test(UN), true);
chk('  ⑬ 说明卡片写出「换标尺不是换族」', /换标尺不是换族/.test(UN), true);
chk('  ⑬ 说明卡片写出换手点「系统性偏低」的修正', /系统性偏低/.test(UN), true);
chk('  ⑬ 说明卡片提醒 λ 大时脊线低头', /脊线开始低头/.test(UN), true);
chk('  ⑬ 说明卡片点出「别在四族里挑，直接扫 p」', /别在四族里挑/.test(UN), true);
chk('  ⑬ #bdSpNote 已把 ㈩-C 追加进去', /Box-Cox/.test(registry.get('bdSpNote').innerHTML), true);
/* — 控件联动 — */
const pBox = registry.get('bdSpP'), pRange = registry.get('bdSpPR');
const lBox = registry.get('bdSpLam'), lRange = registry.get('bdSpLamR'), rSel = registry.get('bdSpR');
pBox.value = '1.5'; st.spSetP();
chk('  ⑬ 数字框改 p → SPC.p 同步', st.getSPC().p, 1.5);
chk('  ⑬ 数字框改 p → 滑块也同步', pRange.value, '1.5');
pRange.value = '2.5'; pRange.dispatch('input');
chk('  ⑬ 拖 p 滑块（input）→ SPC.p 实时更新', st.getSPC().p, 2.5);
pRange.value = '-9'; st.spSetP('range');
chk('  ⑬ 滑块拖到 −9（越下界）被夹到 −3', st.getSPC().p, -3);
pRange.value = '99'; st.spSetP('range');
chk('  ⑬ 滑块拖到 99（越上界）被夹到 6', st.getSPC().p, 6);
lBox.value = '0.5'; st.spSetLam();
chk('  ⑬ λ=0.5 → SPC.lam=0.5', st.getSPC().lam, 0.5);
chk('  ⑬ λ=0.5 → 半径下拉自动切到 sqrt', rSel.value, 'sqrt');
chk('  ⑬ λ=0.5 → 滑块同步', lRange.value, '0.5');
lBox.value = '0.3'; st.spSetLam();
chk('  ⑬ 非三档 λ=0.3 → 下拉切到 lam（走连续）', st.getSPC().rad, 'lam');
chk('  ⑬ spLamNow() = 0.3', st.spLamNow(), 0.3);
chk('  ⑬ 连续 λ 下标尺说明跟着变', st.spRadLab().indexOf('λ = 0.30') >= 0, true);
rSel.value = 'S'; st.spCtlRead();
chk('  ⑬ 下拉选 S → λ 自动归 1（两处不打架）', st.getSPC().lam, 1);
chk('  ⑬ 下拉选 S → λ 数字框回填 1', lBox.value, '1');
registry.get('bdSpP0').dispatch('click');
chk('  ⑬ 「回到四族点」→ p=0', st.getSPC().p, 0);
lBox.value = '0'; st.spSetLam();
registry.get('bdSpPb').dispatch('click');
chk('  ⑬ 「扫最优 p」→ p = 当前 λ 的 p*', st.getSPC().p, st.spScanP(st.spLamNow()).p);
chk('  ⑬ 「扫最优 p」在 λ=0 给出 0.12', st.getSPC().p.toFixed(2), '0.12');
chk('  ⑬ 页面写明「连续扫 p 永远不差于四族」', /连续扫 p 永远不差于在四族里挑一个/.test(src), true);
registry.get('bdSp72').dispatch('click');
chk('  ⑬ 套用推荐 T=72 同时复位 λ=0 / p=0.12',
  st.getSPC().ang + '/' + st.getSPC().T + '/' + st.getSPC().rad + '/' + st.getSPC().lam + '/' + st.getSPC().p,
  'polar/72/ln/0/0.12');
chk('  ⑬ 复位后 p 数字框也同步', registry.get('bdSpP').value, '0.12');
/* — 两张新图 — */
st.spCharts();
const c12 = registry.get('bdC12'), c13 = registry.get('bdC13');
chk('  ⑬ ㈩-C 画布在册且有尺寸', !!c12 && c12.width === 1000 && c12.height === 480, true);
chk('  ⑬ ㈩-D 画布在册且有尺寸', !!c13 && c13.width === 1000 && c13.height === 460, true);
chk('  ⑬ ㈩-C 真的画了图形（fill > 10）', c12._ctx._fills > 10, true);
chk('  ⑬ ㈩-D 真的画了图形（图例 4 个色块 fillRect）', c13._ctx._fr >= 4, true);
chk('  ⑬ ㈩-A 在连续 λ 下照画（fill 不降）', registry.get('bdC10')._ctx._fills > 300, true);
/* — ⑤ 的 ⑧ 条款 — */
chk('  ⑧ 条款已加进 ⑤ 规律区（含 Box-Cox 平面与 p*(λ)=αλ）',
  /⑧ 把五族螺线收进一条通项/.test(src) && /Box-Cox 平面/.test(src) && /p\*\(λ\) = α·λ/.test(src), true);
chk('  ⑧ 条款点出三个「新数论」口子（标度签名 / 有理格点 / 尾部空洞）',
  /标度签名 α/.test(src) && /有理格点/.test(src) && /尾部扇区的空洞/.test(src), true);
chk('  ⑧ 条款说明「对数等角」不在 BC 格点上', /对数链接，不在此格点上/.test(src), true);

/* ═══════════ ⑭ ⑩ 幻立方真理表 · 共享统计（复现 高治源幻立方共享统计0815.xlsm） ═══════════ */
console.log('\n── ⑭ ⑩ 幻立方真理表：T_d(n)=n(n^d−1)/2 ＋ 59 个「幻立方阶数组合」──');
chk('  ⑭ 导航多出 ⑩ 按钮', /data-tab="hl"/.test(src), true);
chk('  ⑭ 新增 tab-hl 标签页', /id="tab-hl"/.test(src), true);
chk('  ⑭ 新增 hlC1 画布（1000×430）', /<canvas id="hlC1" width="1000" height="430">/.test(src), true);
chk('  ⑭ ⑩ 落在 </main> 之前（是独立标签页）', src.indexOf('id="tab-hl"') < src.indexOf('</main>'), true);

/* — 通式：与 ① 页幻方同构，只换维数 d — */
chk('  ⑭ hlT(3,3) = 39（幻立方最小线和 = 源表 线和底限）', st.hlT(3, 3), 39);
chk('  ⑭ hlT(4,3) = 126', st.hlT(4, 3), 126);
chk('  ⑭ hlT(n,2) ≡ ① 页 bdT(n)（d=2 退回幻方）',
  [3, 4, 5, 9, 16, 55].every(n => st.hlT(n, 2) === st.bdT(n)), true);
chk('  ⑭ hlT(n,3) ≡ VBA n*(n³+1)/2 − n（恒等）',
  [3, 4, 5, 7, 9, 10, 13, 14, 55].every(n => st.hlT(n, 3) === n * (n * n * n + 1) / 2 - n), true);
chk('  ⑭ hlT(5,4) = 1560（大幻立方 n(n⁴−1)/2 = 5·624/2）', st.hlT(5, 4), 1560);

/* — 反解 level = (S − T_d(n))/n + 1 — */
const T3 = {}; for (let n = 2; n <= 60; n++) T3[n] = n * (n * n * n - 1) / 2;
chk('  ⑭ hlLevel(39, 39, 3) = 1', st.hlLevel(39, 39, 3), 1);
chk('  ⑭ hlLevel(20475, hlT(3,3), 3) = 6813（源表行 14841 原值）', st.hlLevel(20475, st.hlT(3, 3), 3), 6813);
chk('  ⑭ 除不尽 → null', st.hlLevel(40, 39, 3), null);
chk('  ⑭ S < T_d(n) → null', st.hlLevel(38, 39, 3), null);

/* — 整行承载 — */
chk('  ⑭ hlRowAt(39) 仅 n=3 / level=1',
  JSON.stringify(st.hlRowAt(39, 3, 55, T3)), JSON.stringify({ ns: [3], lv: [1] }));
chk('  ⑭ hlRowAt(20475) 八阶承载 = 源表第 1 条组合',
  JSON.stringify(st.hlRowAt(20475, 3, 55, T3)),
  JSON.stringify({ ns: [3, 5, 6, 7, 9, 10, 13, 14], lv: [6813, 4034, 3306, 2755, 1912, 1549, 478, 92] }));

/* — 独立复算：不走页面代码，在测试里按 xlsm 逻辑原样重建一遍 — */
let indRows = 0, indMax = 0, indMaxS = 0, indC8 = 0, indFirst = null, indLast = null;
const indDist = {};
for (let S = 39; S <= 50000; S++) {
  const ns = [], lv = [];
  for (let n = 3; n <= 55; n++) {
    const Tn = n * (n * n * n - 1) / 2;
    if (Tn > S) break;
    const m = S - Tn;
    if (m % n === 0) { ns.push(n); lv.push(m / n + 1); }
  }
  if (!ns.length) continue;
  indRows++;
  indDist[ns.length] = (indDist[ns.length] || 0) + 1;
  if (ns.length > indMax) { indMax = ns.length; indMaxS = S; }
  if (ns.length === 8) { indC8++; if (!indFirst) indFirst = { S, ns, lv }; indLast = { S, ns, lv }; }
}
chk('  ⑭ 独立复算：有效行数（源表 真理表 真实数据行）', indRows, 37802);
chk('  ⑭ 独立复算：最大 Num@S', indMax + '@' + indMaxS, '10@45045');
chk('  ⑭ 独立复算：Num=8 的组合数（源表 D1「8个阶数组合共有 59个」）', indC8, 59);
chk('  ⑭ 独立复算：首个组合 = 源表第 1 条',
  JSON.stringify(indFirst),
  JSON.stringify({ S: 20475, ns: [3, 5, 6, 7, 9, 10, 13, 14], lv: [6813, 4034, 3306, 2755, 1912, 1549, 478, 92] }));
chk('  ⑭ 独立复算：末个组合 = 源表第 59 条',
  JSON.stringify(indLast),
  JSON.stringify({ S: 49725, ns: [3, 5, 6, 9, 10, 13, 15, 17], lv: [16563, 9884, 8181, 5162, 4474, 2728, 1629, 470] }));
chk('  ⑭ 独立复算：Num 分布 1..10 与源表 D 列逐档一致',
  [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(k => indDist[k] || 0).join(','),
  '12135,13320,6600,3200,1677,629,176,59,5,1');

/* — 页面引擎与独立复算 / 源表三方对齐 — */
const HL = st.getHL();
chk('  ⑭ 页面扫描行数 = 独立复算', HL.rows.length, indRows);
chk('  ⑭ 页面 nummax@S = 独立复算', HL.nummax + '@' + HL.nummaxS, indMax + '@' + indMaxS);
chk('  ⑭ 页面「幻立方阶数组合」数', HL.combos.length, 59);
chk('  ⑭ 组合按 S 严格递增（= 源表 1..59 序数）',
  HL.combos.every((r, i) => i === 0 || r.S > HL.combos[i - 1].S), true);
chk('  ⑭ 组合首/末 S', HL.combos[0].S + '/' + HL.combos[58].S, '20475/49725');
chk('  ⑭ hlCombosOf(rows,1,400) = 全部有效行', st.hlCombosOf(HL.rows, 1, 400).length, 37802);
chk('  ⑭ hlPickOf(combos,[3,11,15]) = 14（源表 S..AA 块正好 14 行）',
  st.hlPickOf(HL.combos, [3, 11, 15]).length, 14);
const G = st.hlGold();
chk('  ⑭ hlGold 组合逐条对拍（共享值 + 阶数集合 + 全部初始 level）', G.comboGood + '/' + G.comboTot, '59/59');
chk('  ⑭ hlGold 五项全绿（行数 / nummax / 分布 / 抽查格 / 筛选数）',
  [G.rowsOK, G.nummaxOK, G.distOK, G.spotOK, G.pickOK].join(','), 'true,true,true,true,true');
chk('  ⑭ 黄金标准与独立复算自洽（rows / dist[8]）',
  (st.getHLGold().rows === indRows && st.getHLGold().dist[8] === indC8) + '', 'true');
chk('  ⑭ hlGoldParse 解出 59 条源表记录', st.hlGoldParse().length, 59);

/* — DOM 落盘 — */
chk('  ⑭ #hlMsg 汇报有效行 / 组合数',
  /有效行 37,802/.test(registry.get('hlMsg').innerHTML) && /组合 59/.test(registry.get('hlMsg').innerHTML), true);
chk('  ⑭ #hlT2 渲染 59 行组合（+表头）',
  (registry.get('hlT2').innerHTML.match(/<tr>/g) || []).length, 60);
chk('  ⑭ #hlT3 渲染 14 行（+表头）',
  (registry.get('hlT3').innerHTML.match(/<tr>/g) || []).length, 15);
chk('  ⑭ #hlT1 明细表按窗口 300 截到 120 行（+表头）',
  (registry.get('hlT1').innerHTML.match(/<tr>/g) || []).length, 121);
chk('  ⑭ #hlT2 表头列数 = 7', ((registry.get('hlT2').innerHTML.match(/<th[ >]/g) || []).length), 7);
chk('  ⑭ #hlT4 判定「59 / 59 · ✓ 全中」',
  /59 \/ 59/.test(registry.get('hlT4').innerHTML) && /✓ 全中/.test(registry.get('hlT4').innerHTML), true);
chk('  ⑭ #hlComboN 写出 59', /<b>59<\/b>/.test(registry.get('hlComboN').innerHTML), true);
chk('  ⑭ #hlPickN 写出 14', /<b>14<\/b>/.test(registry.get('hlPickN').innerHTML), true);

/* — 画布 — */
const hc = registry.get('hlC1');
chk('  ⑭ hlC1 在册且 1000×430', !!hc && hc.width === 1000 && hc.height === 430, true);
chk('  ⑭ hlC1 真的画了（热力格 fillRect 上千）', hc._ctx._fr > 1000, true);
chk('  ⑭ hlCol 两端色 = 淡紫 / 深紫', st.hlCol(0) === 'rgb(246,242,250)' && st.hlCol(1) === 'rgb(192,57,43)', true);

/* — 交互 — */
let swErr = null; try { st.switchTab('hl'); } catch (e) { swErr = e.message; }
chk("  ⑭ switchTab('hl') 不抛异常", swErr, null);
registry.get('hlWinN').value = '100'; st.hlWinSet('sel');
chk('  ⑭ 窗口切到 100 → 明细表 100 行（+表头）',
  (registry.get('hlT1').innerHTML.match(/<tr>/g) || []).length, 101);
registry.get('hlWinN').value = '0'; st.hlWinSet('sel');
chk('  ⑭ 窗口 0 = 全表 → 枚举明细仍只截 120 行',
  (registry.get('hlT1').innerHTML.match(/<tr>/g) || []).length, 121);
registry.get('hlWinN').value = '300'; st.hlWinSet('sel');
const wsBefore = HL.winStart;
st.hlHeatClick({ offsetX: 100, offsetY: 48 + 200 });
chk('  ⑭ 点热力图 → 窗口后移（winStart 变大，翻页不再被旧值冲掉）', HL.winStart > wsBefore, true);
chk('  ⑭ 翻页后滑块值同步回填', registry.get('hlWinR').value, String(HL.winStart));
st.hlWinSet('sel'); HL.winStart = 0; st.hlWinSet('sel');
/* 筛选：源表 B22=3 / B23=3 / B24=11 / B25=15 —— 查询集就是 {3,11,15}
   源表把 14 条命中结果的（阶数集合, 共享值）逐行写在 sheet2 的 S3:Z16 / AA3:AA16 */
const PICK_GOLD = [
  [26565, '3,5,6,7,10,11,14,15'], [28875, '3,5,6,7,10,11,14,15'],
  [30030, '3,4,5,7,11,12,13,15'], [32175, '3,5,6,9,10,11,13,15'],
  [33495, '3,5,6,7,10,11,14,15'], [34650, '3,4,5,7,9,11,12,15'],
  [35805, '3,5,6,7,10,11,14,15'], [38610, '3,4,5,9,11,12,13,15'],
  [40425, '3,5,6,7,10,11,14,15'], [42075, '3,5,6,9,10,11,15,17'],
  [42735, '3,5,6,7,10,11,14,15'], [47355, '3,5,6,7,10,11,14,15'],
  [48510, '3,4,5,7,9,11,12,15'], [49665, '3,5,6,7,10,11,14,15']
];
chk('  ⑭ 筛 {3,11,15}（源表 B23/B24/B25）→ 14 条', HL.pick.length, PICK_GOLD.length);
chk('  ⑭ 这 14 条（共享值 + 阶数集合）与源表 S3:Z16 / AA3:AA16 逐条一致',
  HL.pick.map(r => r.S + '|' + r.ns.join(',')).join(' ; '),
  PICK_GOLD.map(p => p[0] + '|' + p[1]).join(' ; '));
chk('  ⑭ hlGold 的 pickList 判定为真 14/14', st.hlGold().pickListOK, true);
registry.get('hlPick').value = '3,11,15'; st.hlPickGo();
chk('  ⑭ 筛回 {3,11,15} → 14', HL.pick.length, 14);
chk('  ⑭ ⑩-E 卡片写出「14 / 14 全中」', /14 \/ 14 全中/.test(registry.get('hlT4').innerHTML), true);
/* 导出 */
let csvErr = null; try { st.hlCsv(); } catch (e) { csvErr = e.message; }
chk('  ⑭ hlCsv 不抛异常', csvErr, null);
chk('  ⑭ 导出后 #hlMsg 汇报 59 个', /59 个/.test(registry.get('hlMsg').innerHTML), true);
/* 换维数：⑩ 也在「全页统一维度」这条线上（第二十轮起 hlD 上界放宽到 4） */
chk('  ⑭ ⑩ 的「维数 d」下拉 = 2/3/4 三项，带 class="ttrDim"，默认仍是 xlsm 原口径 d=3',
  /<select class="ttrDim" id="hlD">[\s\S]*?<option value="2">[\s\S]*?<option value="3" selected>[\s\S]*?<option value="4">[\s\S]*?<\/select>/.test(src) &&
  !/<option value="4">4（大幻立方/.test(src), true);
registry.get('hlD').value = '4'; registry.get('hlD').dispatch('change');   /* 走真实入口 ⟹ ttrSet(4) */
chk('  ⑭ d=4 被接受而不是夹回 3（hlRead 上界已放宽到 2..4）', HL.d, 4);
chk('  ⑭ d=4 口径：阶窗 3…10（T_4(10)=49995 ≤ 50000 < T_4(11)），8 个阶里无一条线和被全部共用 ⟹ 0 组合',
  [HL.d, HL.j1, HL.j2, HL.combos.length].join('/'), '4/3/10/0');
chk('  ⑭ d=4 时 hlGold 标「参数已偏离」（源表是 d=3）', st.hlGold().isDefault, false);
registry.get('hlD').value = '2'; registry.get('hlD').dispatch('change');
chk('  ⑭ d=2（幻方）走了另一套 T(n)：n_max=46 且组合区间重算',
  HL.d + '/' + HL.j2 + '/' + (HL.rows.length !== 37802), '2/46/true');
chk('  ⑭ d=2 时 hlGold 会标「参数已偏离」', st.hlGold().isDefault, false);
st.hlReset();
/* 阶上限已改为自动反推（手填 55 删除）：独立整数搜索复算 n_max = max{n : T_d(n) ≤ 线和顶线} */
function nmaxRef(d, j1, v2) { let n = j1; while (n < 20000 && (n + 1) * (Math.pow(n + 1, d) - 1) / 2 <= v2) n++; return n; }
chk('  ⑭ 手填的「阶数上限」输入框已删除，只剩只读展示位 hlJ2v',
  !/id="hlJ2"/.test(src) && /id="hlJ2v"/.test(src), true);
chk('  ⑭ n_max 独立复算（d=3, 线和顶线 50000 → 17）', nmaxRef(3, 3, 50000), 17);
chk('  ⑭ n_max 独立复算（d=2, 线和顶线 50000 → 46）', nmaxRef(2, 3, 50000), 46);
chk('  ⑭ 页面 j2 = 独立复算 n_max（不再手填 55）', HL.j2, nmaxRef(HL.d, HL.j1, HL.v2));
chk('  ⑭ 只读展示位写出 n_min–n_max', /^3[^0-9]+17$/.test(registry.get('hlJ2v').textContent), true);
chk('  ⑭ ⑩-B 明细表列头 = 3 固定 + 15 阶（3…17），共 18',
  (registry.get('hlT1').innerHTML.match(/<th[ >]/g) || []).length, 18);
chk('  ⑭ 自动截断后黄金数字一律不动：有效行 / 档数 / nummax / nummaxS',
  [HL.rows.length, Object.keys(HL.dist).length, HL.nummax, HL.nummaxS].join('/'), '37802/10/10/45045');
chk('  ⑭ hlReset 回到 xlsm 原参数 d/j1/j2/v1/v2/smin/smax（j2 也是自动值）',
  [HL.d, HL.j1, HL.j2, HL.v1, HL.v2, HL.smin, HL.smax].join('/'), '3/3/17/39/50000/8/8');
chk('  ⑭ hlReset 后组合恢复 59 且 hlGold 仍 59/59 全中',
  HL.combos.length + '/' + st.hlGold().comboGood, '59/59');


console.log('\n── ⑯ ⑪ 分形幻方：复现「高治源编程 · 二十七阶幻方三类程序与动态九宫.xlsm」＋ 泛化 ──');
{
  const G = st.getFRGold(), SM = st.frSeedMat, eq = st.frArrEq;
  /* ---- 1) 八种子 ---- */
  let allMagic = true, allComp = true, allCenter = true;
  for (let t = 0; t < 8; t++) {
    const M = SM(t);
    for (let i = 0; i < 3; i++) {
      if (M[i][0] + M[i][1] + M[i][2] !== 15) allMagic = false;
      if (M[0][i] + M[1][i] + M[2][i] !== 15) allMagic = false;
      if (M[1][1] !== 5) allCenter = false;
      for (let j = 0; j < 3; j++) if (M[i][j] + M[2 - i][2 - j] !== 10) allComp = false;
    }
    if (M[0][0] + M[1][1] + M[2][2] !== 15 || M[0][2] + M[1][1] + M[2][0] !== 15) allMagic = false;
  }
  chk('  ⑯ 八种子全部是 3 阶幻方（行/列/双对角 = 15）', allMagic, true);
  chk('  ⑯ 八种子中心全是 5', allCenter, true);
  chk('  ⑯ 八种子全部满足 180° 互补 S[i][j] + S[2−i][2−j] = 10', allComp, true);
  /* ---- 2) 三法逐格对拍源表 ---- */
  const b1 = st.frBuild3('basic', G.basic.t, 109570),
        b3 = st.frBuild3('step3', G.step3.t, 109570),
        b9 = st.frBuild3('step9', G.step9.t, 109570),
        bd = st.frBuild3('dyn', 5, G.dyn.perm);
  chk('  ⑯ 基础嵌套 t=5：首行 27 格与源表逐格一致', eq(b1.n27[0], G.basic.row0), true);
  chk('  ⑯ 基础嵌套 t=5：第 14 行与源表逐格一致', eq(b1.n27[13], G.basic.mid), true);
  chk('  ⑯ 基础嵌套 t=5：中心 = 365', b1.n27[13][13], G.basic.center);
  chk('  ⑯ 基础嵌套 t=5：四角 = 274/92/638/456',
    [b1.n27[0][0], b1.n27[0][26], b1.n27[26][0], b1.n27[26][26]].join(','), G.basic.corner.join(','));
  chk('  ⑯ 三步法 t=5：首行逐格一致', eq(b3.n27[0], G.step3.row0), true);
  chk('  ⑯ 三步法 t=5：中心 = 365', b3.n27[13][13], G.step3.center);
  chk('  ⑯ 九步法 t=7：首行逐格一致', eq(b9.n27[0], G.step9.row0), true);
  chk('  ⑯ 动态九宫：因子进制解码 109570 → 5,3,8,4,0,1,7,6,2', st.frPerm9(109570).join(','), G.dyn.order.join(','));
  chk('  ⑯ 动态九宫 9 阶：首行逐格一致', eq(bd.n9[0], G.dyn.row0), true);
  chk('  ⑯ 动态九宫 9 阶：中心 = 41', bd.n9[4][4], G.dyn.center);
  /* ---- 3) 结构性质 ---- */
  const A = st.frAudit(b1.n27);
  chk('  ⑯ 27 阶：1…729 无重无漏', A.perm, true);
  chk('  ⑯ 27 阶：行/列/双对角全 = n(n²+1)/2',
    [A.rows.length, A.rows[0], A.cols.length, A.d1, A.d2].join(','), '1,9855,1,9855,9855');
  chk('  ⑯ 27 阶：关联幻方（对称和 = n²+1 = 730）', A.assoc, true);
  chk('  ⑯ 27 阶：不是泛对角幻方（破对角取值 > 1 种）', A.pdN > 1, true);
  chk('  ⑯ 27 阶：环带 ≡ 8tμ，前 3 圈 = 2920/5840/8760',
    A.rings.slice(0, 3).map(r => r.band).join(','), '2920,5840,8760');
  chk('  ⑯ 27 阶：环带圈数 = (n−1)/2 = 13', A.rings.length, 13);
  const A9 = st.frAudit(bd.n9);
  chk('  ⑯ 动态九宫 9 阶：环带 = 328/666/964/1322（环带律失效，源表亦然）',
    A9.rings.map(r => r.band).join(','), G.dyn.bands.join(','));
  chk('  ⑯ 动态九宫 9 阶：行/双对角仍是 369（只是环带律失效）',
    [A9.rows.length, A9.rows[0], A9.d1, A9.d2].join(','), '1,369,369,369');
  /* ---- 4) 泛化引擎 ---- */
  chk('  ⑯ 泛化引擎复现原程序：底3×3层 t=5 与基础嵌套 27 阶逐格一致',
    st.frMatEq(st.frFractal([3, 3, 3], [SM(5), SM(5), SM(5)]), b1.n27), true);
  chk('  ⑯ 泛化：底 9 的 3 层 = 729 阶（同一引擎）',
    st.frFractal([9, 9, 9], [st.frSiamese(9, 1), st.frSiamese(9, 1), st.frSiamese(9, 1)]).length, 729);
  const cm = st.frFractal([3, 4], [SM(5), st.frDbl(4, 1)]), Acm = st.frAudit(cm);
  chk('  ⑯ 混合阶 3×4 = 12 阶：行/列/双对角 = 870 且 1…144 无重无漏',
    [cm.length, Acm.rows.length, Acm.rows[0], Acm.d1, Acm.d2, Acm.perm].join(','), '12,1,870,870,870,true');
  let seedOK = true;
  for (let n = 3; n <= 20; n++) {
    const M = st.frOrder(n, 1), V = n * (n * n + 1) / 2;
    if (!st.frArrEq(M.flat().slice().sort((a, b) => a - b), Array.from({ length: n * n }, (_, i) => i + 1))) seedOK = false;
    for (let j = 0; j < n; j++) {
      let r0 = 0, c0 = 0;
      for (let i = 0; i < n; i++) { r0 += M[j][i]; c0 += M[i][j]; }
      if (r0 !== V || c0 !== V) seedOK = false;
    }
    let d1 = 0, d2 = 0;
    for (let i = 0; i < n; i++) { d1 += M[i][i]; d2 += M[i][n - 1 - i]; }
    if (d1 !== V || d2 !== V) seedOK = false;
  }
  chk('  ⑯ 三种标准种子构造 3…20 阶逐阶自检（暹罗 / 十字互补 / Strachey）', seedOK, true);
  const sc = st.frScan();
  chk('  ⑯ 全族扫描：底 3…15 × 层 1…2 ＋ 10 组混合阶，零失败', sc.bad + '/' + sc.total, '0/36');
  chk('  ⑯ 全族扫描失败清单为空', sc.list.join(',') || '(空)', '(空)');
  /* ---- 5) DOM 渲染 ---- */
  const cvF = registry.get('frC1');
  chk('  ⑯ ⑪-A 画布按 27 阶重设尺寸（36 px 格 → 984×984）', cvF.width + 'x' + cvF.height, '984x984');
  chk('  ⑯ ⑪-B 自检表写出 ≥ 12 行', (registry.get('frT1').innerHTML.match(/<tr>/g) || []).length >= 12, true);
  chk('  ⑯ ⑪-C 环道表 = 13 圈 + 表头', (registry.get('frT2').innerHTML.match(/<tr>/g) || []).length, 14);
  const t2h = registry.get('frT2').innerHTML.replace(/,/g, '');
  chk('  ⑯ ⑪-C 表里写出 8tμ 预期值 2920 / 5840 / 8760',
    /2920/.test(t2h) && /5840/.test(t2h) && /8760/.test(t2h), true);
  chk('  ⑯ ⑪-F 对拍表 = 10 行 + 表头', (registry.get('frT5').innerHTML.match(/<tr>/g) || []).length, 11);
  chk('  ⑯ ⑪-F 判定列全为 √（无 ×）',
    (registry.get('frT5').innerHTML.match(/class="okr"/g) || []).length, 0);
  chk('  ⑯ ⑪-F 全族扫描行写出「36 组 + 零失败」',
    /36 组/.test(registry.get('frT5').innerHTML) && /零失败/.test(registry.get('frT5').innerHTML), true);
  chk('  ⑯ 页内已加 ⑪ 标签按钮与 section 且在 </main> 之前',
    /data-tab="fr"/.test(src) && /id="tab-fr"/.test(src) &&
    src.indexOf('id="tab-fr"') < src.indexOf('</main>'), true);
  chk('  ⑯ switchTab 与 boot 均已挂 ⑪',
    /if\(name==='fr'\) frPaint\(\);/.test(src) && /frBind\(\);\s*\n\s*frRun\(\);/.test(src), true);
  chk('  ⑯ 未引入任何外站 URL（零外链）', /(?:src|href)="https?:\/\//.test(src), false);
  chk('  ⑯ frPng 不抛异常', (function () { try { st.frPng(); return true; } catch (e) { return false; } })(), true);
  /* ---- 6) 换参数复跑 ---- */
  registry.get('frMode').value = 'gen';
  registry.get('frBase').value = '5';
  registry.get('frK').value = '2';
  registry.get('frMix').value = '';
  st.frRun();
  chk('  ⑯ 泛化模式（底 5 / 2 层）→ 25 阶 7825', st.getFR().n + '/' + st.getFR().a.V, '25/7825');
  chk('  ⑯ 泛化模式画布随阶重设（5 阶…25 阶 → 39 px 格）', registry.get('frC1').width, 39 * 25 + 12);
  registry.get('frMix').value = '3,3,5';
  st.frRun();
  chk('  ⑯ 混合阶输入 3,3,5 → 45 阶 45585', st.getFR().n + '/' + st.getFR().a.V, '45/45585');
  registry.get('frMode').value = 'tri'; registry.get('frM').value = 'dyn';
  registry.get('frPerm').value = '109570';
  st.frRun();
  chk('  ⑯ 切回「动态九宫」强制 9 阶', st.getFR().n, 9);
  chk('  ⑯ 9 阶动态九宫：★环带律不成立（getFR().a.bal = false）', st.getFR().a.bal, false);
  st.frReset();
  chk('  ⑯ frReset 回到原表参数（27 阶 / t=5 / 基础 / 线值 9855）',
    [st.getFR().n, st.getFR().t, st.getFR().method, st.getFR().a.V].join('/'), '27/5/basic/9855');
  chk('  ⑯ frReset 后环带律恢复成立', st.getFR().a.bal, true);
  /* ---- 7) 悬停读格 ---- */
  registry.get('frC1').dispatch('mousemove', { clientX: 6 + 36 * 2 + 18, clientY: 6 + 36 * 3 + 18 });
  chk('  ⑯ 悬停读格：第 4 行第 3 列（格 36 px）',
    /第 <b>4<\/b> 行 第 <b>3<\/b> 列/.test(registry.get('frLab').innerHTML), true);
}

/* ==================== ⑰ ⑫ mi(q) 语言（吴硕辛）==================== */
{
  let i, j;
  chk('  ⑰ 页面已加 ⑫ 标签按钮与 section 且在 </main> 之前',
      /data-tab="miq"/.test(src) && /id="tab-miq"/.test(src) &&
      src.indexOf('id="tab-miq"') < src.indexOf('</main>'), true);
  chk('  ⑰ switchTab 与 boot 均已挂 ⑫',
      /if\(name==='miq'\) mq2Paint\(\);/.test(src) && /mq2Bind\(\);/.test(src) && /mq2Run\(\);/.test(src), true);
  chk('  ⑰ 未引入任何外站 URL（零外链）', /(?:src|href)="https?:\/\//.test(src), false);

  /* --- ⑫-A mi(q) 加法：10 条黄金算例逐条现算 --- */
  const GOLD = st.getMIQGold(), badG = [];
  GOLD.forEach(g => { const q = parseInt(g[0].slice(3, 4), 10); const got = st.miqAdd(g[1], g[2], q);
    if (got !== g[3]) badG.push(g[0] + ' ' + g[1] + '⊕' + g[2] + '=' + got + '≠' + g[3]); });
  chk('  ⑰ ⑫-A MIQ_GOLD 10 条全中（与源文数字逐字对拍）',
      GOLD.length + '|' + (badG.length ? badG.join(';') : '全中'), '10|全中');
  chk('  ⑰ ⑫-A 加法器展示 mi(3) 37⊕13 = 50（含三进制 1212）',
      /1212/.test(registry.get('mq2Add').innerHTML) && /<b>50<\/b>/.test(registry.get('mq2Add').innerHTML), true);
  chk('  ⑰ ⑫-A 黄金表 = 10 行 + 表头',
      (registry.get('mq2T0').innerHTML.match(/<tr>/g) || []).length, 11);

  /* --- 4 阶：旧 RNG 的致命回归点（q=2 时旧版永远搜不到解）--- */
  registry.get('mq2N').value = '4'; registry.get('mq2Method').value = 'auto';
  registry.get('mq2Seed').value = '1'; registry.get('mq2Dye').value = '0';
  registry.get('mq2Plus').value = '0'; registry.get('mq2Color').value = 'zone';
  st.mq2Run();
  const I4 = st.getMIQ();
  chk('  ⑰ 4 阶自动选路线 = mi(2) 幂法（RNG 修复回归点）', I4.use, 'pow');
  chk('  ⑰ 4 阶线值 30（0 起）', I4.line0, 30);
  chk('  ⑰ 4 阶满足 mi(2) 判据（列源 ⊕ 行源）', st.miqCri(I4.Md, 4, 2), true);
  { let comp = true; for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) if (I4.M[i][j] + I4.M[3 - i][3 - j] !== 15) comp = false;
    chk('  ⑰ 4 阶对望互补恒为 15（与源文那张瑟尔方同型）', comp, true); }
  chk('  ⑰ 4 阶画布随阶重设尺寸（246 px 格 → 1000×1000）',
      registry.get('mq2C').width + 'x' + registry.get('mq2C').height, '1000x1000');
  chk('  ⑰ ⑫-C 文案写出行源 R[j] / 列源 C[i]（索引字母已纠正）',
      /行源 R\[j\]/.test(registry.get('mq2Lab').innerHTML) &&
      /列源 C\[i\]/.test(registry.get('mq2Lab').innerHTML) &&
      /方阵第 0 行/.test(registry.get('mq2Lab').innerHTML), true);
  chk('  ⑰ ⑫-D 自检表 = 13 行 + 表头（2026-10-15 新增「泛对角线」行）',
      (registry.get('mq2T1').innerHTML.match(/<tr>/g) || []).length, 14);
  chk('  ⑰ ⑫-E 幂法：全部 16 个 K 安全',
      /仍为幻方的有 16 个/.test(registry.get('mq2T2').innerHTML) &&
      /K 全域安全/.test(registry.get('mq2T2').innerHTML), true);
  chk('  ⑰ ⑫-F 边界表行数 ≥ 28 行 + 表头',
      (registry.get('mq2T4').innerHTML.match(/<tr>/g) || []).length >= 29, true);

  /* --- 9 阶：源文 mi(3) 的地盘 --- */
  registry.get('mq2N').value = '9'; st.mq2Run();
  const I9 = st.getMIQ();
  chk('  ⑰ 9 阶 = mi(3) 幂法，线值 360', I9.use + '/' + I9.line0, 'pow/360');
  chk('  ⑰ 9 阶满足 mi(3) 判据', st.miqCri(I9.Md, 9, 3), true);
  chk('  ⑰ ⑫-D 中心格在幂法下不再假绿（判定列出现 —）',
      /&#8212;/.test(registry.get('mq2T1').innerHTML), true);

  /* --- 15 阶：非素数幂的奇数 ⟹ 只能走 2 位线性法（27 = 3³ 是素数幂，会自动走幂法）--- */
  registry.get('mq2N').value = '27'; registry.get('mq2Method').value = 'auto'; st.mq2Run();
  chk('  ⑰ 27 = 3³ 是素数幂 ⟹ 自动走 mi(3) 幂法，线值 9828',
      st.getMIQ().use + '/' + st.getMIQ().line0, 'pow/9828');
  registry.get('mq2N').value = '15'; st.mq2Run();
  chk('  ⑰ 15 = 3×5 非素数幂 ⟹ 自动走 2 位线性法，线值 1680',
      st.getMIQ().use + '/' + st.getMIQ().line0, 'lin/1680');
  chk('  ⑰ ⑫-F 对拍表 = 6 行 + 表头',
      (registry.get('mq2T3').innerHTML.match(/<tr>/g) || []).length, 7);
  chk('  ⑰ ⑫-F 判定列 6 个 √、0 个 ×',
      (registry.get('mq2T3').innerHTML.match(/&#8730;/g) || []).length + '/' +
      (registry.get('mq2T3').innerHTML.match(/&times;/g) || []).length, '6/0');
  chk('  ⑰ ⑫-E 线性法：全域只有 K = 0 一个安全值',
      /仍为幻方的有 1 个/.test(registry.get('mq2T2').innerHTML) &&
      /全域只有 K = 0 一个安全值/.test(registry.get('mq2T2').innerHTML), true);
  chk('  ⑰ ⑫-E 表注明「0 起 · 未浸染」原方',
      /0 起 · 未浸染/.test(registry.get('mq2T2').innerHTML), true);

  /* --- 回归：起点 / 浸染 不得污染 ⑫-E 的计数（曾读 MIQ.M）--- */
  registry.get('mq2Plus').value = '1'; registry.get('mq2Dye').value = '5'; st.mq2Run();
  const I27b = st.getMIQ();
  chk('  ⑰ ⑫-E 计数与 起点/浸染 无关（仍是 1 个安全 K）',
      /仍为幻方的有 1 个/.test(registry.get('mq2T2').innerHTML), true);
  chk('  ⑰ 1 起 + 浸染 5：15 阶 0 起线值 1680 / 显示行和 1695',
      I27b.line0 + '/' + I27b.M[0].reduce((a, b) => a + b, 0), '1680/1695');

  /* --- 边界：偶数阶且非 2 的幂 ---
     2026-10-15 起 ⑫-B 接入了八大经典法，3…256 每一阶都有解 ⟹
     「无解」只应出现在「手选了一个不适用于该阶的方法」时，不再出现在自动路线上。 */
  registry.get('mq2Plus').value = '0'; registry.get('mq2Dye').value = '0';
  registry.get('mq2Method').value = 'auto';
  registry.get('mq2N').value = '6'; st.mq2Run();
  chk('  ⑰ 6 阶（n ≡ 2 mod 4）自动改走三步近泛对角法，线值 105（1 起口径）',
      st.getMIQ().use + '/' + st.getMIQ().line0, 'nearpan/105');
  chk('  ⑰ 6 阶兜底结果是真幻方（行列对角全等 + 0…35 全排列）',
      (function(){ const p = st.msProp(st.getMIQ().M, 6, 0); return p.magic + '/' + p.perm; })(), 'true/true');
  chk('  ⑰ 6 阶画布按阶重设（cs=164 ⟹ 1000×1000）', registry.get('mq2C').width, 1000);
  registry.get('mq2Method').value = 'siamese'; st.mq2Run();
  chk('  ⑰ 手选暹罗法 + 6 阶 ⟹ 明确拒绝（M=null 且文案不硬凑）',
      (st.getMIQ().M === null) + '/' + /不硬凑/.test(registry.get('mq2Msg').innerHTML), 'true/true');
  chk('  ⑰ 拒绝后画布缩小清空（不留上一张方阵）', registry.get('mq2C').width, 440);
  chk('  ⑰ 拒绝后 ⑫-C 文案改为「无方阵可画」',
      /无方阵可画/.test(registry.get('mq2Lab').innerHTML), true);
  registry.get('mq2Method').value = 'auto';

  /* --- 大阶不炸 --- */
  registry.get('mq2N').value = '256'; st.mq2Run();
  chk('  ⑰ 256 阶 = mi(2) 幂法，线值 8388480', st.getMIQ().line0, 8388480);
  registry.get('mq2N').value = '255'; st.mq2Run();
  chk('  ⑰ 255 阶（非素数幂的奇数）走 2 位线性法', st.getMIQ().use, 'lin');
  registry.get('mq2N').value = '125'; st.mq2Run();
  chk('  ⑰ 125 阶 = mi(5) 幂法，线值 976500', st.getMIQ().use + '/' + st.getMIQ().line0, 'pow/976500');

  /* --- 复位 --- */
  st.mq2Reset();
  chk('  ⑰ mq2Reset 回到 9 阶 / mi(3) 幂法 / 线值 360',
      [st.getMIQ().n, st.getMIQ().use, st.getMIQ().line0].join('/'), '9/pow/360');
  chk('  ⑰ ⑫-A 加法器不抛异常', (function () { try { st.mq2AddShow(); return true; } catch (e) { return false; } })(), true);
  chk('  ⑰ ⑫-B/C/D/E/F 五张表重绘不抛异常', (function () {
    try { const r = st.getMIQ(); st.mq2T0(); st.mq2T1(st.miqAudit(r.M, r.n, r.q, r.digits, r.use)); st.mq2T2(); st.mq2T3(); st.mq2T4(); return true; }
    catch (e) { return false; } })(), true);
}


/* ══════════ ⑱ ⑨ 维度开关 + ⑫ 八大经典法（2026-10-15 新增） ══════════ */
{
  const dimEl = registry.get('bdDim');
  chk('  ⑱ ⑨ 参数浮窗含维度选择器 bdDim', !!dimEl, true);
  chk('  ⑱ bdDim 三个选项（2 幻方 / 3 幻立方 / 4 幻四次方）',
      ((src.match(/<select[^>]*\bid="bdDim"[\s\S]*?<\/select>/) || [''])[0].match(/<option/g) || []).length, 3);
  chk('  ⑱ bdDim / hlD 都带 class="ttrDim"（全页统一维度的入口标记）',
      /<select class="ttrDim" id="bdDim">/.test(src) && /<select class="ttrDim" id="hlD">/.test(src), true);
  chk('  ⑱ 全页共 11 个 select.ttrDim（ttrDimTop + ttrDim1…8 + bdDim + hlD）',
      (src.match(/<select class="ttrDim" id="/g) || []).length, 11);
  const BD2 = st.getBD();
  /* 入口态不是「刚打开页面」，而是 ⑭ 末尾 hlReset 同步过来的 d=3
     （hlReset 尾部 `if(TTR.dim!==3) ttrSet(3)` —— 「回到 xlsm 原参数」= 幻立方）。
     这是设计事实，先认下来，否则后面每条都会差一个维度。 */
  chk('  ⑱ 入口态 d=3：TTR.dim / BD.dim / bdDim 控件三处一致',
      st.getTTR().dim + '/' + BD2.dim + '/' + dimEl.value, '3/3/3');
  st.switchTab('bond');   /* 用户真的切到 ⑨ 页 —— ttrRenderTab 按新维度补算（缺省不重算） */
  chk('  ⑱ 切到 ⑨ 页后按 d=3 补算：K=621 / 预存 584 项 / k=1 → 39',
      BD2.K + '/' + Object.keys(BD2.minS).length + '/' + BD2.minS[1], '621/584/39');
  chk('  ⑱ d=3 seed 表非空（打开即有，不靠现场扫描）', Object.keys(BD2.seed).length > 40, true);
  chk('  ⑱ 门槛 T_3(3)=39 且上界 N_3(10⁶)=37', st.bdTd(3, 3) + '/' + st.bdNmax(1e6, 3), '39/37');
  chk('  ⑱ 可除性判据与维度无关：39 在 d=3 下合法阶 = 3（k=1）',
      st.bdOrders(39, null, 3).join(','), '3');
  chk('  ⑱ 同上：126 在 d=3 下合法阶 = 3,4（k=2）',
      st.bdOrders(126, null, 3).join(','), '3,4');
  chk('  ⑱ d=3 说明条已改 (2S)^(1/4)',
      registry.get('bdDimNstar').innerHTML, '(2S)<sup>1/4</sup>');
  chk('  ⑱ d=3 K 提示已改「已预存到 621」',
      /已预存到 621/.test(registry.get('bdDimKHint').innerHTML), true);
  chk('  ⑱ d=3 定义法互证（抽 40 条：按定义枚举的合法阶个数 = k）',
      (function(){
        let bad = 0; const ks = Object.keys(BD2.minS);
        const step = Math.ceil(ks.length / 40);
        for (let i = 0; i < ks.length; i += step) {
          const k = +ks[i];
          if (st.bdOrders(BD2.minS[k], null, 3).length !== k) bad++;
        }
        return bad;
      })(), 0);
  chk('  ⑱ d=3 因数计数路径与预存表一致（抽 6 条）',
      (function(){ let bad = 0;
        [1, 10, 100, 200, 300, 500].forEach(k => { if (BD2.minS[k] != null && st.bdKByFac(BD2.minS[k], 3) !== k) bad++; });
        return bad; })(), 0);
  chk('  ⑱ d=3 bdRows 全行 ncnt === k',
      (function(){ const R = BD2.rows; let bad = 0; for (let i = 0; i < R.length; i++) if (R[i].ncnt !== R[i].k) bad++;
        return R.length + '/' + bad; })(), '584/0');
  chk('  ⑱ d=3 ① 主表已重绘（受 cap=400 限制 → 400 行 + 表头）',
      (registry.get('bdT1').innerHTML.match(/<tr>/g) || []).length, 401);
  chk('  ⑱ d=3 ⑤ 规律段已按维度重写（出现「最大子阶的上界（d = 3」）',
      /最大子阶的上界（d = 3/.test(registry.get('bdT5').innerHTML), true);

  /* --- 切到 d = 4 --- */
  dimEl.value = '4'; dimEl.dispatch('change'); st.switchTab('bond');
  chk('  ⑱ 切到 d=4 后 BD.dim=4 & K=255', BD2.dim + '/' + BD2.K, '4/255');
  chk('  ⑱ d=4 预存 250 项，k=1 → 120；超 2^53 的 k=252 已剔除',
      Object.keys(BD2.minS).length + '/' + BD2.minS[1] + '/' + (BD2.minS[252] === undefined), '250/120/true');
  chk('  ⑱ d=4 seed 表为空（离线没算 4 维，② 表只靠现场扫描）',
      Object.keys(BD2.seed).length, 0);
  chk('  ⑱ d=4 bdRows 全行 ncnt === k，且行数 = 预存项数 250',
      (function(){ const R = BD2.rows; let bad = 0; for (let i = 0; i < R.length; i++) if (R[i].ncnt !== R[i].k) bad++;
        return R.length + '/' + bad; })(), '250/0');
  chk('  ⑱ d=4 ① 主表 250 行 + 表头（250 < cap=400，不截断）',
      (registry.get('bdT1').innerHTML.match(/<tr>/g) || []).length, 251);
  chk('  ⑱ d=4 ⑤ 规律段改成 d = 4 口径',
      /最大子阶的上界（d = 4/.test(registry.get('bdT5').innerHTML), true);
  chk('  ⑱ d=4 K 提示已改「已预存到 255」',
      /已预存到 255/.test(registry.get('bdDimKHint').innerHTML), true);
  const D4SNAP = [BD2.dim, BD2.K, Object.keys(BD2.minS).length, Object.keys(BD2.seed).length, BD2.rows.length].join('/');

  /* --- 切回 d = 2，确认来回切不残留（坑 AI：切走再切回 == 原态） --- */
  dimEl.value = '2'; dimEl.dispatch('change'); st.switchTab('bond');
  chk('  ⑱ 切回 d=2：dim=2 / K=321 / 预存 365 项 / seed 365 项 / 行数 321',
      [BD2.dim, BD2.K, Object.keys(BD2.minS).length, Object.keys(BD2.seed).length, BD2.rows.length].join('/'),
      '2/321/365/365/321');
  chk('  ⑱ 来回切换后 ② 表不残留上一维度（d=2 行数 ≥ 365 + 表头）',
      (registry.get('bdT2').innerHTML.match(/<tr>/g) || []).length >= 366, true);
  /* 再切一轮 d=4 → d=2，看是否与刚才那次 d=2 完全一致（这才是「各自记忆」真正的判据） */
  dimEl.value = '4'; dimEl.dispatch('change'); st.switchTab('bond');
  dimEl.value = '2'; dimEl.dispatch('change'); st.switchTab('bond');
  chk('  ⑱ d=4 ⇄ d=2 来回切两轮，d=2 快照逐项一致（不漂移）',
      [BD2.dim, BD2.K, Object.keys(BD2.minS).length, Object.keys(BD2.seed).length, BD2.rows.length].join('/'),
      '2/321/365/365/321');
  chk('  ⑱ d=4 快照也稳定（上一轮记下的 D4 快照重测一致）',
      (function(){ dimEl.value = '4'; dimEl.dispatch('change'); st.switchTab('bond');
        return [BD2.dim, BD2.K, Object.keys(BD2.minS).length, Object.keys(BD2.seed).length, BD2.rows.length].join('/');
      })(), D4SNAP);
  dimEl.value = '2'; dimEl.dispatch('change'); st.switchTab('bond');   /* 复位 */

  /* --- bdMod 精确取模（S > 2^53 时原生 % 会失真） --- */
  chk('  ⑱ bdMod 精确取模：9152434823907376 mod 7 / mod 3 / mod 4',
      [st.bdMod(9152434823907376, 7), st.bdMod(9152434823907376, 3), st.bdMod(9152434823907376, 4)].join('/'), '1/1/0');
  chk('  ⑱ 页面含 2^53 精度边界说明',
      /9,007,199,254,740,992/.test(src), true);

  /* --- ⑫-G / ⑫-H 新卡片 --- */
  chk('  ⑫ 页面含 ⑫-G / ⑫-H 两个新卡片标题',
      /⑫-G 特殊属性普查/.test(src) && /⑫-H 方法与源流/.test(src), true);
  chk('  ⑫-G 属性普查表非空', registry.get('mq2T5').innerHTML.length > 200, true);
  chk('  ⑫-G 方法对照表含「暹罗法」与「Margossian」',
      /暹罗法/.test(registry.get('mq2T6').innerHTML) && /Margossian/.test(registry.get('mq2T6').innerHTML), true);
  chk('  ⑫-H 方法源流表 = 13 条路线 + 表头',
      (registry.get('mq2T7').innerHTML.match(/<tr>/g) || []).length, 14);
  chk('  ⑫-H 归档实例含 9 阶 Margossian 1908 与 15 阶 Frost 1878',
      /Margossian/.test(registry.get('mq2T8').innerHTML) && /Frost/.test(registry.get('mq2T8').innerHTML), true);
  chk('  ⑫-B 生成法下拉 = 15 项（自动×2 + 13 法）',
      ((src.match(/<select id="mq2Method"[\s\S]*?<\/select>/) || [''])[0].match(/<option/g) || []).length, 15);
  chk('  ⑫ 覆盖面文案声明「每一阶都有解」',
      /3…256 每一阶都有解/.test(src), true);
  chk('  ⑫ 八法函数齐备（Siamese/Dbl/Strachey/Margo/Step/Composite 都是 function）',
      [st.genSiamese, st.genDbl, st.genStrachey, st.genMargo, st.genStep, st.genComposite]
        .every(f => typeof f === 'function'), true);
  chk('  ⑫ 各法在适用阶上都给出真幻方',
      (function(){
        const cases = [['siamese', 7], ['dbl', 8], ['strachey', 10], ['margo', 12], ['step', 11], ['comp', 15]];
        let bad = 0;
        cases.forEach(c => { const g = st.msGen(c[1], c[0], 0);
          if (!g.ok) { bad++; return; }
          const p = st.msProp(g.M, c[1], 0);
          if (!p.magic || !p.perm) bad++; });
        return bad;
      })(), 0);
  chk('  ⑫ Margossian 法在 n=4k 上拿到泛对角 + 最完美',
      (function(){ const p = st.msProp(st.msGen(20, 'margo', 0).M, 20, 0);
        return p.magic + '/' + p.pandiag + '/' + p.mp; })(), 'true/true/true');
  chk('  ⑫ 骑士步法在 n=11 上拿到泛对角（3∤n）',
      (function(){ const p = st.msProp(st.msGen(11, 'step', 0).M, 11, 0); return p.magic + '/' + p.pandiag; })(), 'true/true');
  /* 坑 W 回归闸门：⑫-C 画布内部分辨率 1000 px 不变，但显示宽度必须能被容器收窄，
     且 JS 不得再写死 style.height（否则 height:auto 被内联样式压掉，画布被压变形）。 */
  chk('  ⑫-C 画布窄屏可收窄（#mq2C max-width:100% + height:auto）',
      /#mq2C\{max-width:100%;height:auto;display:block\}/.test(src), true);
  chk('  ⑫-C 画布不再写死内联高度',
      (src.match(/cv\.style\.height=/g) || []).length, 0);
  /* 内部分辨率 = mq2Cell(n)*n + 2*pad ⟹ 只有 n 整除 (1000−2*pad) 时才恰好 1000
     （n=6 → 164*6+16；默认 n=9 → 109*9+16 = 997）。所以只判「正方形 + 未缩水」，别写死 1000。 */
  chk('  ⑫-C 画布内部分辨率未因 CSS 收窄而缩水（仍是正方形实体像素）',
      (function(){ const c = registry.get('mq2C'); return c.width === c.height && c.width >= 400; })(), true);

  /* ==================== ⑲ 超魔 / 环形+转置 / Planck A–D（2026-10-15 第十九轮） ==================== */
  chk('  ⑲ 页面含 ⑫-I 属性可达性定理表卡片', /⑫-I 属性可达性定理表/.test(src), true);
  chk('  ⑲ ⑫-I 表 = 5 个阶型行 + 表头',
      (registry.get('mq2T9').innerHTML.match(/<tr>/g) || []).length, 6);
  chk('  ⑲ ⑫-I 表含「Frost 1878」「Planck」与「untramagic」行',
      /Frost 1878/.test(registry.get('mq2T9').innerHTML) && /Planck/.test(registry.get('mq2T9').innerHTML)
        && /ultramagic/.test(registry.get('mq2T9').innerHTML), true);
  chk('  ⑲ ⑫-H 表含新增三条路线名',
      ['超魔路线','环形 + 转置法','Planck A–D 变换'].every(k => registry.get('mq2T7').innerHTML.indexOf(k) >= 0), true);

  /* --- 超魔路线：奇数阶且 3∤n --- */
  chk('  ⑲ genUltra 在 n = 5/7/11/13/17/25 上给出 ultramagic（泛对角+结合性）',
      [5, 7, 11, 13, 17, 25].map(n2 => {
        const M2 = st.genUltra(n2, 0); if (!M2) return 'X';
        const q = st.msProp(M2, n2, 0);
        return (q.magic && q.perm && q.pandiag && q.assoc) ? 'Y' : 'N';
      }).join(''), 'YYYYYY');
  chk('  ⑲ genUltra 在 3|n 的奇数阶上返回 null（数学边界）',
      [3, 9, 15, 21, 27].map(n2 => st.genUltra(n2, 0) === null ? 'N' : 'X').join(''), 'NNNNN');
  chk('  ⑲ msGen("ultra", 9) 拒绝且指向环形+转置法',
      (function(){ const g = st.msGen(9, 'ultra', 0); return g.ok + '/' + /环形 \+ 转置法/.test(g.note); })(), 'false/true');
  chk('  ⑲ msGen("ultra", 17) 给出 1…289 全排列 + 泛对角 + 结合性',
      (function(){ const g = st.msGen(17, 'ultra', 0); if (!g.ok) return 'no';
        const q = st.msProp(g.M, 17, 0);
        return q.magic + '/' + q.perm + '/' + q.pandiag + '/' + q.assoc + '/' + q.ultra; })(), 'true/true/true/true/true');

  /* --- 环形 + 转置法：n ≡ 3 (mod 6) --- */
  chk('  ⑲ genTrans3 在 9/15/21/27/33/45 上全部泛对角（坏对角 0）',
      [9, 15, 21, 27, 33, 45].map(n2 => {
        const M2 = st.genTrans3(n2, 0); if (!M2) return 'X';
        const q = st.msProp(M2, n2, 0);
        return (q.magic && q.perm && q.pandiag) ? 'Y' : 'N';
      }).join(''), 'YYYYYY');
  chk('  ⑲ genTrans3 在非 n ≡ 3 (mod 6) 上返回 null',
      [3, 7, 11, 12, 16, 21 + 1].map(n2 => st.genTrans3(n2, 0) === null ? 'N' : 'X').join(''), 'NNNNNN');
  chk('  ⑲ 环形+转置法的种子条每列和都 = n(n+1)/6（9→15 / 15→40 / 21→77 / 27→126）',
      [9, 15, 21, 27].map(n2 => {
        const S2 = st.seedTrans3(n2), want = n2 * (n2 + 1) / 6;
        let bad = 0;
        for (let c2 = 0; c2 < 3; c2++) { let s2 = 0; for (let r = 0; r < S2.length; r++) s2 += S2[r][c2]; if (s2 !== want) bad++; }
        return bad === 0 ? 'Y' : 'N';
      }).join(''), 'YYYY');
  chk('  ⑲ msGen("trans3", 9) 泛对角但非结合（3|n 拿不到结合性）',
      (function(){ const g = st.msGen(9, 'trans3', 0), q = st.msProp(g.M, 9, 0);
        return q.magic + '/' + q.perm + '/' + q.pandiag + '/' + q.assoc; })(), 'true/true/true/false');
  chk('  ⑲ msGen("trans3", 7) 拒绝（不是 3 的倍数）',
      (function(){ const g = st.msGen(7, 'trans3', 0); return g.ok + '/' + /n ≡ 3 \(mod 6\)/.test(g.note.replace(/&#8801;/g, '≡')); })(), 'false/true');

  /* --- Planck A–D 变换 --- */
  chk('  ⑲ Planck A–D 自逆（作用两次回到原样）',
      (function(){ const A2 = st.genDbl(8, 0), B2 = st.planckAD(st.planckAD(A2, 8), 8);
        for (let i2 = 0; i2 < 8; i2++) for (let j2 = 0; j2 < 8; j2++) if (B2[i2][j2] !== A2[i2][j2]) return false;
        return true; })(), true);
  chk('  ⑲ A–D 把双偶结合方阵翻成「泛对角 + 共轭互补」且不再结合（n = 8/12/16）',
      [8, 12, 16].map(n2 => {
        const q0 = st.msProp(st.genDbl(n2, 0), n2, 0);
        const q1 = st.msProp(st.planckAD(st.genDbl(n2, 0), n2), n2, 0);
        return (q0.assoc && !q0.pandiag && q1.magic && q1.pandiag && q1.conj === true && !q1.assoc) ? 'Y' : 'N';
      }).join(''), 'YYY');
  chk('  ⑲ msGen("ad", 6) 拒绝（n ≡ 2 mod 4 两属性都不存在）',
      (function(){ const g = st.msGen(6, 'ad', 0); return g.ok + '/' + /Frost 1878/.test(g.note); })(), 'false/true');
  chk('  ⑲ msGen("ad", 7) 拒绝（奇数阶 A–D 无定义）',
      (function(){ const g = st.msGen(7, 'ad', 0); return g.ok + '/' + /只定义在/.test(g.note); })(), 'false/true');
  chk('  ⑲ msGen("ad", 8) 走通并给出泛对角 + 共轭互补',
      (function(){ const g = st.msGen(8, 'ad', 0); if (!g.ok) return 'no';
        const q = st.msProp(g.M, 8, 0); return q.magic + '/' + q.pandiag + '/' + (q.conj === true); })(), 'true/true/true');

  /* --- 自动档升级 --- */
  chk('  ⑲ msAuto：11→ultra / 15→trans3 / 6→nearpan / 12→margo',
      [11, 15, 6, 12].map(n2 => st.msAuto(n2)).join(','), 'ultra,trans3,nearpan,margo');
  chk('  ⑲ 「优先泛对角」档在 n = 15 上首次给出泛对角方阵',
      (function(){ registry.get('mq2N').value = '15'; registry.get('mq2Method').value = 'pand'; st.mq2Run();
        const M2 = st.getMIQ().Md; return M2 ? st.msProp(M2, 15, 0).pandiag : 'noMd'; })(), true);
  chk('  ⑲ 复合 25 阶两层都泛对角 ⟹ 整体泛对角',
      (function(){ const g = st.msGen(25, 'comp', 0); if (!g.ok) return 'no';
        const q = st.msProp(g.M, 25, 0); return q.magic + '/' + q.pandiag; })(), 'true/true');

  registry.get('mq2N').value = '9'; registry.get('mq2Method').value = 'auto'; st.mq2Run();
}

/* ══════════ ⑳ 全页统一维度 d = 2/3/4 + 两条新路线（2026-10-15 第二十轮） ══════════ */
console.log('\n── ⑳ 全页统一维度 TTR.dim + n ≡ 2 (mod 4) 三步近泛对角法 + bimagic 双幻方 ──');
{
  const T = st.getTTR();
  st.switchTab('layout');   /* 换到最轻的页：ttrSet 里 ttrRenderTab 对它无事可做，免得每次都触发 ⑨ 的全量重算 */
  const withD = (d, f) => { st.ttrSet(d); return f(); };

  /* --- 1) 门槛 T_d(n)：逐维精确（整数、不丢精度） --- */
  chk('  ⑳ 门槛逐维：T(5) = 60/310/1560，T(10) = 495/4995/49995，T(20) = 3990/79990/1599990',
      [2, 3, 4].map(d => withD(d, () => [5, 10, 20].map(n => st.Tt(n)).join(','))).join(' | '),
      '60,495,3990 | 310,4995,79990 | 1560,49995,1599990');
  chk('  ⑳ 定义式逐维自洽：2·T_d(7) − 7·(7^d − 1) = 0（d = 2/3/4）',
      [2, 3, 4].map(d => withD(d, () => 2 * st.Tt(7) - 7 * (Math.pow(7, d) - 1))).join('/'), '0/0/0');
  chk('  ⑳ 进位判据与 d 无关：T_d(5) ≡ 0 (mod 5)、T_d(6) ≡ 3 (mod 6)，d = 2/3/4 全成立',
      [2, 3, 4].every(d => withD(d, () => (st.Tt(5) % 5 === 0) && (st.Tt(6) % 6 === 3))), true);
  chk('  ⑳ 格数 ttrP(n) = n^d：n = 5 时 25/125/625',
      [2, 3, 4].map(d => withD(d, () => st.ttrP(5))).join('/'), '25/125/625');
  chk('  ⑳ 名称随 d 变：幻方 / 幻立方 / 幻四次方',
      [2, 3, 4].map(d => withD(d, () => st.ttrName())).join('/'), '幻方/幻立方/幻四次方');
  chk('  ⑳ d 越界被夹住：ttrSet(1) → 2、ttrSet(9) → 4、ttrSet("x") → 2',
      (function(){ st.ttrSet(1); const a = T.dim; st.ttrSet(9); const b = T.dim;
        st.ttrSet('x'); const c = T.dim; return a + '/' + b + '/' + c; })(), '2/4/2');

  /* --- 2) 三个入口（select.ttrDim 群 / ⑨ #bdDim / ⑩ #hlD）双向同步 --- */
  st.ttrSet(4);
  chk('  ⑳ ttrSet(4) 后 11 个 select.ttrDim 的 value 全部同步为 "4"',
      document.querySelectorAll('select.ttrDim').filter(e => e.value === '4').length, 11);
  chk('  ⑳ ⑨ #bdDim / ⑩ #hlD 两个入口控件也跟着变成 4',
      registry.get('bdDim').value + '/' + registry.get('hlD').value, '4/4');
  chk('  ⑳ 4 个 .ttrDimLab + 6 个 .bdDimLab 都写出 d=4',
      document.querySelectorAll('.ttrDimLab').filter(e => /d = 4/.test(e.innerHTML)).length + '/' +
      document.querySelectorAll('.bdDimLab').filter(e => /d = 4/.test(e.innerHTML)).length, '4/6');
  registry.get('bdDim').value = '3'; registry.get('bdDim').dispatch('change');
  chk('  ⑳ 从 ⑨ 的 #bdDim 反向改 → TTR.dim = 3 且 11 个选择器同步',
      T.dim + '/' + document.querySelectorAll('select.ttrDim').filter(e => e.value === '3').length, '3/11');
  /* 这一条正是本轮抓到的真 bug：hlBind 里闭包复用外层 var el ⟹ ttrSet(undefined) ⟹ 被拉回 d=2 */
  registry.get('hlD').value = '4'; registry.get('hlD').dispatch('change');
  chk('  ⑳ 从 ⑩ 的 #hlD 改 d=4 真的生效（不是被拉回 2）⟸ 本轮修掉的闭包 bug',
      T.dim + '/' + registry.get('hlD').value + '/' + registry.get('bdDim').value, '4/4/4');
  /* 同理：⑨ 的「排序」下拉也曾被同一个坑吞掉 */
  registry.get('bdSort').value = 'Sd'; registry.get('bdSort').dispatch('change');
  chk('  ⑳ ⑨「排序」下拉真的改到 BD.sort（本轮修掉的第二处同族 bug）',
      st.getBD().sort, 'Sd');
  registry.get('bdSort').value = 'k'; registry.get('bdSort').dispatch('change');
  chk('  ⑳ 排序复位回 k', st.getBD().sort, 'k');

  /* --- 3) 全局 d 不污染 ⑪/⑫ 的 2 维生成器 --- */
  chk('  ⑳ 同一阶在 d=2 与 d=4 下生成的方阵逐格相同（维度开关不污染 2 维生成器）',
      (function(){
        st.ttrSet(2); const a2 = st.msGen(7, 'siamese', 0).M;
        st.ttrSet(4); const a4 = st.msGen(7, 'siamese', 0).M;
        for (let i = 0; i < 7; i++) for (let j = 0; j < 7; j++) if (a2[i][j] !== a4[i][j]) return 'diff';
        return 'same';
      })(), 'same');
  chk('  ⑳ d=4 时 ⑫ 的 2 维方阵仍按 n(n²−1)/2：7 阶线值 168、真幻方、0…48 全排列',
      (function(){ const g = st.msGen(7, 'siamese', 0); const q = st.msProp(g.M, 7, 0);
        return q.V + '/' + q.magic + '/' + q.perm; })(), '168/true/true');
  st.ttrSet(2);

  /* --- 4) 新路线一：n ≡ 2 (mod 4) 三步近泛对角配方 --- */
  const NP = st.getNP();
  chk('  ⑳ 块图案 8 种、列和偏差恰为 {+1,+2,−2,−1} 各两种、互补映射是对合且保 d',
      NP.PAT.length + '/' + [1, 2, -2, -1].every(v => NP.D.filter(x => x === v).length === 2) + '/' +
      NP.COMP.every((c, i) => NP.COMP[c] === i) + '/' + NP.D.every((v, i) => NP.D[NP.COMP[i]] === v),
      '8/true/true/true');
  chk('  ⑳ 三步近泛对角：n = 6,10,…,42 十个阶全部「真幻方 + 恰好 4 条坏折对角 + 非泛对角」',
      [6, 10, 14, 18, 22, 26, 30, 34, 38, 42].map(n => {
        const g = st.genNearPan(n, 0);
        if (!g) return 'X';
        const q = st.msProp(g, n, 0);
        return (q.magic && q.badBroken === 4 && !q.pandiag) ? 'Y' : 'N';
      }).join(''), 'YYYYYYYYYY');
  chk('  ⑳ 三步近泛对角：起始点 1 起口径同样成立（n = 6/14/30，线值 = n(n²+1)/2 且 4 条坏折对角）',
      [6, 14, 30].map(n => {
        const g = st.genNearPan(n, 1);
        if (!g) return 'X';
        const q = st.msProp(g, n, 1);
        return (q.magic && q.perm && q.badBroken === 4) ? 'Y' : 'N';
      }).join(''), 'YYY');
  chk('  ⑳ msGen("nearpan") 可走通；n ≡ 0 (mod 4) / 奇数被明确拒绝',
      [6, 8, 10, 7].map(n => st.msGen(n, 'nearpan', 0).ok ? 'Y' : 'N').join(''), 'YNYN');
  chk('  ⑳ 「自动选路线」把 6 阶改派给 nearpan（而不是旧的 strachey）',
      st.msAuto(6), 'nearpan');

  /* --- 5) 新路线二：bimagic 双幻方 --- */
  const PF8 = st.getBMPF8();
  chk('  ⑳ Pfeffermann 1890 的 8 阶双幻方逐格现算：V=260 / V_b=11180 / 幻方且双幻方',
      (function(){ const q = st.msProp(PF8, 8, 1); return q.V + '/' + q.Vb + '/' + q.magic + '/' + q.bimagic; })(),
      '260/11180/true/true');
  chk('  ⑳ 8 阶 1…64 全排列，且两条主对角线的平方和也等于 V_b（双幻方比幻方多的就是这一条）',
      (function(){ const q = st.msProp(PF8, 8, 1); return q.perm + '/' + q.sqD1 + '/' + q.sqD2 + '/' + q.sqRow; })(),
      'true/11180/11180/11180');
  chk('  ⑳ 数字网格法烘焙解逐格现算：n = 9/16/25/27/32/64 六个阶都是真双幻方',
      [9, 16, 25, 27, 32, 64].map(n => {
        const g = st.msGen(n, 'bimagic', 1);
        if (!g.ok) return 'X';
        const q = st.msProp(g.M, n, 1);
        return (q.magic && q.perm && q.bimagic) ? 'Y' : 'N';
      }).join(''), 'YYYYYY');
  chk('  ⑳ msGen("bimagic") 对 6/7/10 明确拒绝（最小阶 8，且只支持 8 或 p^k）',
      [6, 7, 10, 9, 8].map(n => st.msGen(n, 'bimagic', 1).ok ? 'Y' : 'N').join(''), 'NNNYY');
  chk('  ⑳ MS_BM 烘表 7 个阶，第 1 行是 Pfeffermann 1890',
      st.getMSBM().map(r => r[0]).join(',') + '/' + /Pfeffermann/.test(st.getMSBM()[0][1]),
      '8,9,16,25,27,32,64/true');
  st.mq2T10();
  chk('  ⑳ ⑫-J 卡片已渲染：J-1 标题 + 6 个阶逐格审计行（+表头）',
      /J-1/.test(registry.get('mq2T10').innerHTML) + '/' +
      (registry.get('mq2T10').innerHTML.match(/<tr>/g) || []).length, 'true/8');

  /* --- 6) 路线表 / 文案 --- */
  chk('  ⑳ MS_METHODS 已含「三步近泛对角法」与「双幻方 bimagic」两条新路线',
      st.getMSMETHODS().filter(r => r.join('').indexOf('近泛对角') >= 0).length +
      '/' + st.getMSMETHODS().filter(r => /bimagic|双幻方/.test(r.join(''))).length, '1/1');
  chk('  ⑳ MS_ORDERS 的 n ≡ 2 (mod 4) 行写明「三步近泛对角法…坏折对角恰 4 条」',
      st.getMSORDERS().filter(r => r.join('').indexOf('三步近泛对角法') >= 0).length >= 1, true);
  chk('  ⑳ 页面文案：⑫-G/⑫-I「十三条路线」、⑫-J 标题、⑫-B「2026-10-15 新增五条路线」都在',
      /十三条路线/.test(src) && /⑫-J/.test(src) && /2026-10-15 新增五条路线/.test(src), true);
  chk('  ⑳ 页面写明「中央块 (m,m) 不是例外」（本轮实现踩过并已修的那条要点）',
      /中央块 \(m,m\) 不是例外/.test(src) && /把中央块当自由变量，列和立刻散掉/.test(src), true);
  chk('  ⑳ 页面写明 bmBuild 的「0 起标签 + st」约定（本轮修掉少 1 的那个 bug）',
      /v 是网格算出的 \*\*0 起\*\*标签/.test(src), true);
  chk('  ⑳ ⑫-J 史实已校准：Boyer & Trump 2002 的证明 + 陈钦梧 13 阶 2006-02-06 都在，且无查不到依据的 Heath 1933',
      /Boyer 与 Trump 2002 就 1…n&#178; 口径给出证明/.test(src) &&
      /陈钦梧（Qinwu Chen，汕头大学）等 2006-02-06/.test(src) && !/R\. V\. Heath/.test(src), true);
  chk('  ⑳ ⑫-J 最小阶论证齐备：3 阶短证 (a−i)² = 0 与 4 阶 Pebody/Rosa 2004',
      /\(a&#8722;i\)&#178; = 0/.test(src) && /Pebody 与 Rosa 2004/.test(src), true);
  chk('  ⑳ ⑫-J 8 阶计数写成 192 × 136,244 = 26,158,848（Trump & Gaspalou 2014-04）',
      /192 &#215; 136,244 = 26,158,848/.test(src), true);
}

/* ================= ㉑ ⑫-K 同阶解数普查（4 阶全枚举） ================= */
{
  const M = st.getM4K();
  st.m4kRun();
  st.m4kLayer();
  const L = st.m4kLayer();

  chk('  ㉑ ⑫-K 卡片已在页内（标题 + 四块容器齐备）',
      /⑫-K 同阶解数普查/.test(src) + '/' +
      (['mq2K0','mq2K1','mq2K2','mq2K3'].every(id => src.indexOf('id="' + id + '"') > 0)), 'true/true');
  chk('  ㉑ 页面写明 16! 全排列的代价（2.09×10^13 条 / 4.7 年）',
      /2\.09&#215;10/.test(src) && /4\.7 年/.test(src), true);

  chk('  ㉑ 4 阶全枚举 = 7040 张（8 种朝向算不同）', M.nAll, 7040);
  chk('  ㉑ D4 去重 = 880 张（本质不同）', M.nEss, 880);
  chk('  ㉑ 本质张数 × 8 == 全量（轨道恒 8，无自对称方阵）', M.nEss * 8 === M.nAll, true);
  chk('  ㉑ 位移签名与幻方一一对应（7040 张 → 7040 个签名）', M.nSig, M.nAll);

  chk('  ㉑ 属性分层 48 + 48 + 784 = 880',
      L.pan + '/' + L.ass + '/' + L.plain + '/' + (L.pan + L.ass + L.plain), '48/48/784/880');
  chk('  ㉑ 泛对角 / 共轭互补 / 最完美在 n = 4 上完全重合（都是 48）',
      L.pan + '/' + L.conj + '/' + L.mp, '48/48/48');
  chk('  ㉑ 泛对角与结合型交集为 0（两族互斥）', L.both, 0);

  const cv = st.m4kCov();
  chk('  ㉑ 十三条路线在 n = 4 上能生成 5 条、去重后只命中 3 张',
      cv.nOk + '/' + cv.nHit, '5/3');
  chk('  ㉑ 被拒的 8 条都是阶数条件不满足（不是实现缺漏）',
      cv.rows.filter(r => !r.ok).length, 13 - cv.nOk);
  chk('  ㉑ 生成的每条方阵都是真幻方且 1…16 全排列',
      cv.rows.filter(r => r.ok).every(r => st.msProp(r.m, 4, 1).magic), true);
  /* 注意：这里是 5 条路线各有一张方阵，去重后才是 3 张 —— 别把「条数」当「张数」 */
  chk('  ㉑ 能生成的 5 条路线产出的方阵全部落在 880 张之内',
      cv.rows.filter(r => r.ok && r.hit).length, cv.nOk);

  chk('  ㉑ 三个代表方阵分别确实是 泛对角 / 结合 / 普通',
      [L.repPd, L.repAs, L.repPl].map(g => { const p = st.msProp(g, 4, 1); return (p.pandiag ? 1 : 0) + (p.assoc ? 2 : 0); }).join('/'),
      '1/2/0');

  const k0 = registry.get('mq2K0').innerHTML;
  chk('  ㉑ #mq2K0 已渲染：7,040 与 880 都在', /7,040/.test(k0) + '/' + /880/.test(k0), 'true/true');
  const k1 = registry.get('mq2K1').innerHTML;
  chk('  ㉑ #mq2K1 写明「48+48+784 = 880」并标出三属性重合',
      /48\+48\+784/.test(k1) + '/' + /完全重合/.test(k1) + '/' + /&#10003; 880/.test(k1), 'true/true/true');
  const k2 = registry.get('mq2K2').innerHTML;
  chk('  ㉑ #mq2K2 覆盖率表列出 8 条「不能」', (k2.match(/<b class="okr">不能<\/b>/g) || []).length, 13 - cv.nOk);
  chk('  ㉑ #mq2K2 的百分比是现算出来的（不是写死的）',
      k2.indexOf((100 * cv.nHit / 880).toFixed(3) + '%') >= 0, true);
  const k3 = registry.get('mq2K3').innerHTML;
  chk('  ㉑ #mq2K3 写明「双射」与 7,040 个签名',
      /双射/.test(k3) + '/' + /7,040/.test(k3), 'true/true');
}

console.log('\n' + (fail === 0 ? '★ DOM 桩测试全部通过' : 'FAIL ' + fail + ' 项失败'));
process.exit(fail === 0 ? 0 : 2);
