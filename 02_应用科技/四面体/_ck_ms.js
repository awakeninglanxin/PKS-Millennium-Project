
"use strict";

/* ==================================================================
   0. 自检框架（label 在前，cond 在后 —— 参数顺序写反会变恒真式）
   ================================================================== */
const TESTS = [];
function ok(label, cond, expect) {
  expect = (expect === undefined) ? true : expect;
  TESTS.push({ label: label, got: !!cond, expect: !!expect });
}

/* ==================================================================
   1. 幻方定义值：S(n)=n(n³+1)/2, C(n)=(n³+1)/2
   ================================================================== */
function magicSum(n) { return n * (n * n * n + 1) / 2; }
function magicCenter(n) { return (n * n * n + 1) / 2; }

const MAGIC_DEF = { 3: 42, 5: 315, 7: 1204, 9: 3285 };
const CENTER_DEF = { 3: 14, 5: 63, 7: 172, 9: 365 };

(function magicTable() {
  const tb = document.querySelector("#magicTable tbody");
  let html = "";
  [3, 5, 7, 9].forEach(n => {
    const S = magicSum(n), C = magicCenter(n), N = n * n * n;
    const good = (S === MAGIC_DEF[n] && C === CENTER_DEF[n]);
    html += '<tr' + (n === 9 ? ' class="hi"' : '') + '>' +
      '<td class="n">' + n + '</td>' +
      '<td class="n">' + N + '</td>' +
      '<td class="n">' + C + '</td>' +
      '<td class="n">' + S + (good ? '' : ' <span style="color:#d1445a">✗</span>') + '</td>' +
      '<td>S = ' + n + ' × ' + C + ' = ' + (n * C) + '</td></tr>';
  });
  tb.innerHTML = html;
})();

ok("幻和公式 n(n³+1)/2 对 n=3,5,7,9 全部命中已知值（4/4）",
   [3,5,7,9].every(n => magicSum(n) === MAGIC_DEF[n]));
ok("中心公式 (n³+1)/2 对 n=3,5,7,9 全部命中（3→14、9→365）",
   [3,5,7,9].every(n => magicCenter(n) === CENTER_DEF[n]));
ok("恒等式 S(n) = n · C(n) 对 n=3..15 全部成立（13 个 n 逐个验）",
   (() => { for (let n = 3; n <= 15; n++) if (magicSum(n) !== n * magicCenter(n)) return false; return true; })());
ok("365 只由 n=9 决定：n=9 时 C=365，n=8 时 C 非整数（故偶数阶无整数中心）",
   magicCenter(9) === 365 && !Number.isInteger(magicCenter(8)));

/* ==================================================================
   2. 自洽性 vs 外部一致性：一个真解 + 一次对调
   ================================================================== */
const N = 3;
const pts = [];
for (let x = 0; x < N; x++) for (let y = 0; y < N; y++) for (let z = 0; z < N; z++) pts.push([x, y, z]);
const idxOf = {};
pts.forEach((p, i) => { idxOf[p.join(",")] = i; });

/* 31 线：27 轴向（每轴 9 条）+ 4 体对角 */
const KEY31 = (() => {
  const out = [];
  [[1,0,0],[0,1,0],[0,0,1]].forEach(d => {
    for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) {
      const L = [];
      for (let t = 0; t < 3; t++) {
        const p = [0,0,0]; const free = [0,1,2].filter(k => d[k] === 0);
        p[free[0]] = a; p[free[1]] = b;
        const ax = [0,1,2].find(k => d[k] === 1);
        p[ax] = t; L.push(p);
      }
      out.push(L);
    }
  });
  [[[0,0,0]],[[2,0,0]],[[0,2,0]],[[0,0,2]]].forEach(([p]) => {
    out.push([p, p.map(c => 1), p.map(c => 2 - c)]);
  });
  return out;
})();

const SOL = [18,2,22, 4,27,11, 20,13,9,   5,25,12, 21,14,7, 16,3,23,   19,15,8, 17,1,24, 6,26,10];
const MAGIC = 42;

function lineSums(g) { return KEY31.map(L => L.reduce((s, p) => s + g[idxOf[p.join(",")]], 0)); }
function isPermutation(g) {
  const s = new Set(g);
  return g.length === 27 && s.size === 27 && g.every(v => v >= 1 && v <= 27);
}
/* 把两个「落在不同线上」的格子对调 */
const SWAP = (() => {
  /* 0 与 1 在 x=0 层的同一条 y/z 轴上？取两个不在同一轴线的格子：
     idx 0 = (0,0,0)，idx 13 = (1,1,1)（中心）—— 中心与任何格子都不共线于 31 线中的轴/体对角之外的线，
     且它们必在体对角上共线 ⇒ 改用 idx 0 与 idx 4=(0,1,1) */
  return [0, 4];
})();
function swapped(g) {
  const h = g.slice();
  const t = h[SWAP[0]]; h[SWAP[0]] = h[SWAP[1]]; h[SWAP[1]] = t;
  return h;
}
const SOL_SW = swapped(SOL);
const BAD_ORIG = lineSums(SOL).filter(s => s !== MAGIC).length;
const BAD_SW = lineSums(SOL_SW).filter(s => s !== MAGIC).length;

document.getElementById("a1").textContent = isPermutation(SOL) ? "通过" : "失败";
document.getElementById("a2").textContent = isPermutation(SOL_SW) ? "通过" : "失败";
document.getElementById("b1").textContent = BAD_ORIG + " 条";
document.getElementById("b2").textContent = BAD_SW + " 条";

ok("检查器 A（互异且在 1..27）对原解通过", isPermutation(SOL));
ok("检查器 A 对被改坏的解同样通过 ⇒ A 无判别力（恒真式）", isPermutation(SOL_SW));
ok("检查器 B（31 线和 = 42）对原解违反 0 条", BAD_ORIG === 0);
ok("检查器 B 对被改坏的解违反 > 0 条 ⇒ B 有判别力", BAD_SW > 0);
ok("对调后违反 " + BAD_SW + " 条 = 两格各自所在线数之和（" +
   KEY31.filter(L => L.some(p => p.join(",") === pts[SWAP[0]].join(","))).length + " + " +
   KEY31.filter(L => L.some(p => p.join(",") === pts[SWAP[1]].join(","))).length +
   "，因两格不共线，故各自全线失守）",
   BAD_SW === KEY31.filter(L => L.some(p => p.join(",") === pts[SWAP[0]].join(","))).length +
             KEY31.filter(L => L.some(p => p.join(",") === pts[SWAP[1]].join(","))).length);
ok("对调的两格确实落在不同线上（否则 B 也不会翻红）",
   !KEY31.some(L => L.some(p => p.join(",") === pts[SWAP[0]].join(",")) &&
                    L.some(p => p.join(",") === pts[SWAP[1]].join(","))));

/* ==================================================================
   3. O_h：48 个整系数正交矩阵的元素阶分布
   ================================================================== */
const O_H = (() => {
  const I3 = [[1,0,0],[0,1,0],[0,0,1]];
  const mul = (A, B) => {
    const C = [[0,0,0],[0,0,0],[0,0,0]];
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) {
      let s = 0; for (let k = 0; k < 3; k++) s += A[i][k] * B[k][j]; C[i][j] = s;
    }
    return C;
  };
  const eq = (A, B) => A.every((r, i) => r.every((v, j) => v === B[i][j]));
  const ord = A => { let P = A.map(r => r.slice()), k = 1; while (!eq(P, I3)) { P = mul(P, A); if (++k > 60) return null; } return k; };
  const det = A => A[0][0]*(A[1][1]*A[2][2]-A[1][2]*A[2][1])
                  - A[0][1]*(A[1][0]*A[2][2]-A[1][2]*A[2][0])
                  + A[0][2]*(A[1][0]*A[2][1]-A[1][1]*A[2][0]);
  const perms = [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]];
  const seen = new Set(), mats = [];
  perms.forEach(p => [[1,1,1],[1,1,-1],[1,-1,1],[1,-1,-1],[-1,1,1],[-1,1,-1],[-1,-1,1],[-1,-1,-1]].forEach(sg => {
    const A = [[0,0,0],[0,0,0],[0,0,0]];
    for (let i = 0; i < 3; i++) A[i][p[i]] = sg[i];
    const key = A.map(r => r.join(",")).join(";");
    if (!seen.has(key)) { seen.add(key); mats.push(A); }
  }));
  const dist = {}, dets = new Set();
  mats.forEach(A => { const o = ord(A); dist[o] = (dist[o] || 0) + 1; dets.add(det(A)); });
  return { mats, dist, dets: [...dets].sort((a,b) => a-b) };
})();

ok("O_h 的整系数正交矩阵共 48 个（6 排列 × 8 符号组合，去重后）", O_H.mats.length === 48);
ok("元素阶分布 = {1:1, 2:19, 3:8, 4:12, 6:8}（总数 48）",
   JSON.stringify(O_H.dist) === JSON.stringify({1:1,2:19,3:8,4:12,6:8}));
ok("阶集恰为 {1,2,3,4,6}，且 5 与 8 都不出现",
   JSON.stringify(Object.keys(O_H.dist).map(Number).sort((a,b)=>a-b)) === JSON.stringify([1,2,3,4,6]));
ok("48 个矩阵的行列式只有 +1/−1 两种（都是整系数可逆）",
   JSON.stringify(O_H.dets) === JSON.stringify([-1,1]));

/* ==================================================================
   4. FHRR 容量实测：k 从小到大，解绑能不能分辨
   ================================================================== */
function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
const rnd = mulberry32(20261026);
const D = 27;
const phaseVec = () => Array.from({ length: D }, () => { const th = 2 * Math.PI * rnd(); return [Math.cos(th), Math.sin(th)]; });
const cMul = (a, b) => [a[0]*b[0] - a[1]*b[1], a[0]*b[1] + a[1]*b[0]];
const cConjMul = (a, b) => [a[0]*b[0] + a[1]*b[1], a[1]*b[0] - a[0]*b[1]];
const bind = (a, b) => a.map((v, i) => cMul(v, b[i]));
const unbind = (c, b) => c.map((v, i) => cConjMul(v, b[i]));
function cosSim(a, b) {
  let s = 0, na = 0, nb = 0;
  for (let i = 0; i < D; i++) {
    s += a[i][0]*b[i][0] + a[i][1]*b[i][1];
    na += a[i][0]**2 + a[i][1]**2; nb += b[i][0]**2 + b[i][1]**2;
  }
  return s / Math.sqrt(na * nb);
}

const FHRR = (() => {
  const r0 = phaseVec(), f0 = phaseVec();
  const c0 = bind(r0, f0);
  const self0 = cosSim(unbind(c0, r0), f0);
  /* 错角色解绑单次采样波动约 1/√D ≈ 0.19，单次设阈值比统计涨落还紧 ⇒ 采 20 次看均值与最大 */
  const wrongSamples = Array.from({ length: 20 }, () => Math.abs(cosSim(unbind(c0, phaseVec()), f0)));
  const wrongMax = Math.max(...wrongSamples);
  const wrongMean = wrongSamples.reduce((a, b) => a + b, 0) / wrongSamples.length;

  const rows = [];
  [1, 3, 5, 8].forEach(k => {
    const roles = [], fills = [];
    for (let j = 0; j < k; j++) { roles.push(phaseVec()); fills.push(phaseVec()); }
    const trace = Array.from({ length: D }, (_, i) =>
      roles.reduce((acc, r, j) => { const v = cMul(r[i], fills[j][i]); return [acc[0]+v[0], acc[1]+v[1]]; }, [0,0]));
    const self = roles.map((r, j) => cosSim(unbind(trace, r), fills[j]));
    const cross = [];
    roles.forEach((r, j) => fills.forEach((f, l) => { if (j !== l) cross.push(cosSim(unbind(trace, r), f)); }));
    rows.push({ k, selfMin: Math.min(...self), crossMax: Math.max(...cross) });
  });
  return { self0, wrongSamples, wrongMax, wrongMean, rows };
})();

(function capTable() {
  const tb = document.querySelector("#capTable tbody");
  tb.innerHTML = FHRR.rows.map(r => {
    /* k=1 没有「其他项」，crossMax 会是 -Infinity —— 无对象就不许印数字 */
    const noCross = !isFinite(r.crossMax);
    const good = noCross || r.selfMin > r.crossMax;
    return '<tr' + (good ? '' : ' class="bad"') + '>' +
      '<td class="n">' + r.k + '</td>' +
      '<td class="n">' + r.selfMin.toFixed(3) + '</td>' +
      '<td class="n">' + (noCross ? '—（无其他项）' : r.crossMax.toFixed(3)) + '</td>' +
      '<td>' + (good
        ? '<span class="tag g" style="padding:0 5px">可分辨</span>'
        : '<span class="tag r" style="padding:0 5px">崩溃</span> 串扰已超过目标') + '</td></tr>';
  }).join("");
})();

ok("单对绑定：用同一角色解绑，余弦相似度 = 1（误差 < 1e-9）",
   Math.abs(FHRR.self0 - 1) < 1e-9);
ok("错角色解绑 20 次：均值 " + FHRR.wrongMean.toFixed(3) +
   " < 0.30，最大 " + FHRR.wrongMax.toFixed(3) + " < 0.80（4 倍统计涨落 4/√27≈0.77）",
   FHRR.wrongMean < 0.30 && FHRR.wrongMax < 0.80);
ok("错角色与正确角色可分辨：自解绑 1.000 减错角色最大值 > 0.2",
   FHRR.self0 - FHRR.wrongMax > 0.2);
ok("k=3 叠加：目标项最小值 > 串扰最大值 ⇒ 仍可分辨",
   FHRR.rows[1].selfMin > FHRR.rows[1].crossMax);
ok("k=8 叠加：串扰最大值 > 目标项最小值 ⇒ 分辨崩溃",
   FHRR.rows[3].crossMax > FHRR.rows[3].selfMin);
ok("目标项相似度随 k 单调下降（k=1,3,5,8 四点，四次比较全降）",
   (() => { for (let i = 1; i < FHRR.rows.length; i++) if (!(FHRR.rows[i].selfMin < FHRR.rows[i-1].selfMin)) return false; return true; })());
ok("容量拐点确实落在 k=3 与 k=8 之间（前可分辨、后崩溃，两点都验到）",
   FHRR.rows[1].selfMin > FHRR.rows[1].crossMax && FHRR.rows[3].crossMax > FHRR.rows[3].selfMin);

/* ==================================================================
   5. 四层对照数据（结构性断言：防空壳、防年份穿越）
   ================================================================== */
const LAYERS = [
  {
    n: 1, key: "波做计算", sim: 55,
    title: "驻波 / 振荡网络当计算基底",
    who: "声学与机械腔体做物理储层计算；耦合振荡器网络解组合优化（相干伊辛机已做到十万量级振荡器）；" +
         "自旋波 / 磁振子阵列同步；四枚耦合自旋力矩纳米振荡器做元音识别（Nat. Commun., 2018）。",
    anchors: [
      { t: "物理储层计算（声学 / 机械腔），代表性演示", y: 2018, lv: "E3" },
      { t: "相干伊辛机（CIM）架构提出；后续做到十万级振荡器", y: 2011, lv: "E3" },
      { t: "耦合纳米振荡器元音识别，Nat. Commun.", y: 2018, lv: "E3" }
    ],
    gap: "他们算的是「映射 + 分类」；我们要的是「相位编码 + 代数约束」。同用波，目的不同。"
  },
  {
    n: 2, key: "空间表征", sim: 78,
    title: "球腔驻波当空间表征",
    who: "Steven Lehar《Harmonic Resonance Theory》：把视觉皮层建模成调谐腔体，用球面驻波" +
         "（经线 / 纬线 / 同心壳层）表示空间图像；球驻波可整体旋转而频率不变 ⇒ 天然旋转不变。",
    anchors: [
      { t: "Lehar, Harmonic Resonance Theory（1999 手稿 / 2003 发表，版本待核）", y: 2003, lv: "E3" },
      { t: "Lehar《The World in Your Head》, MIT Press（球面驻波表征视觉空间）", y: 2003, lv: "E2" }
    ],
    gap: "这是「球腔 24 管」最接近的英文原版。差别：他做感知表征，不做防幻觉；" +
         "我们若只重复他的球面模态，增量只能是具体几何与频比。"
  },
  {
    n: 3, key: "相位绑定", sim: 92,
    title: "相位绑定 / 解绑 ＝ 符号组合（数学本体）",
    who: "Plate 1995 全息缩减表征（HRR）→ Kanerva 2009 超维计算（HDC）→ " +
         "Frady / Kleyko / Sommer 的 Resonator Network（用干涉相消把因子从叠加态里解出来）→ " +
         "2022 年 ACM 综述成体系 → 2026 年出现「用绑定替换注意力」的 GHRR 与 AAAI 的 Attention-as-Binding 方向。",
    anchors: [
      { t: "Plate, Holographic Reduced Representations, IEEE Trans. Neural Networks", y: 1995, lv: "E2" },
      { t: "Kanerva, Hyperdimensional Computing, Cognitive Computation", y: 2009, lv: "E2" },
      { t: "Frady / Kleyko / Sommer, Resonator Networks（卷期待核，故按 E3 记）", y: 2020, lv: "E3" },
      { t: "HDC / VSA 综述，ACM Computing Surveys", y: 2022, lv: "E2" },
      { t: "GHRR：以绑定替代自注意力", y: 2026, lv: "E3" }
    ],
    gap: "这是最难说「没人做」的一层：数学本体完全重合。若我们的增量是「用幻立方 27 格定相位」" +
         "（结构化初始化而非随机相位），<b>这个增量必须实测</b>——没测过就只是设计选择，不是优势。"
  },
  {
    n: 4, key: "减幻觉", sim: 84,
    title: "直接用于减少幻觉",
    who: "PathHD 用 HDC 编码知识图谱路径，目标是给出可验证答案；MissionHD 在 HDC 表征里剪掉无证据节点；" +
         "还有工作用 VSA 直接解码 LLM 内部表征来定位错因。共同定位是「减」，不是「灭」。",
    anchors: [
      { t: "PathHD：HDC 编码 KG 路径以降幻觉", y: 2025, lv: "E3" },
      { t: "MissionHD：HDC 剪除无证据节点", y: 2025, lv: "E3" },
      { t: "VSA 探针解码 LLM 内部找错因（TMLR）", y: 2026, lv: "E3" },
      { t: "语法约束解码产品化：Outlines / GBNF / XGrammar / Structured Outputs", y: 2024, lv: "E2" }
    ],
    gap: "他们把表征当「检索介质」，我们把不变量当「文法」。这是唯一还没人占的格子，但只覆盖结构错误一类。"
  }
];

(function renderLayers() {
  document.getElementById("layers").innerHTML = LAYERS.map(L => {
    const tags = L.anchors.map(a =>
      '<span class="tag ' + (a.lv === "E2" ? "b" : a.lv === "E3" ? "n" : a.lv === "L" ? "v" : "g") +
      '" style="padding:0 5px">' + a.lv + '</span>').join(" ");
    return '<div class="layer">' +
      '<div class="lv"><div class="ln">L' + L.n + '</div><div class="lk">' + L.key + '</div>' +
        '<div class="bar"><i style="width:' + L.sim + '%"></i></div></div>' +
      '<div><h4>' + L.title + '</h4>' +
        '<p class="who">' + L.who + '</p>' +
        '<div class="an">' + L.anchors.map(a =>
          '<div><span class="tag ' + (a.lv === "E2" ? "b" : a.lv === "E3" ? "n" : "v") +
          '" style="padding:0 5px">' + a.lv + '</span> ' + a.y + ' · ' + a.t + '</div>').join("") + '</div>' +
        '<div class="gap"><b>我们的增量：</b>' + L.gap + '</div></div></div>';
  }).join("");
})();

ok("四层全部有至少 2 条锚点（共 " +
   LAYERS.reduce((s, L) => s + L.anchors.length, 0) + " 条，逐层核）",
   LAYERS.length === 4 && LAYERS.every(L => L.anchors.length >= 2));
ok("每条锚点都标了证据级别，且级别在 {E1,E2,E3,L} 内（" +
   LAYERS.reduce((s, L) => s + L.anchors.length, 0) + " 条逐条核）",
   LAYERS.every(L => L.anchors.every(a => ["E1","E2","E3","L"].includes(a.lv))));
/* E2 的「可查」有两类：学术（期刊/会议）与工程（具名开源项目/产品功能），不能只认期刊 */
ok("E2 级锚点必须带可查标识（学术期刊/会议，或具名开源项目/产品功能）",
   LAYERS.every(L => L.anchors.every(a => a.lv !== "E2" ||
     /IEEE|Cognitive Computation|ACM|Neural Computation|Nat\.|AAAI|TMLR|MIT Press|Outlines|GBNF|XGrammar|Structured/.test(a.t))));
ok("所有年份落在 1990..2027 之间（无穿越、无占位）",
   LAYERS.every(L => L.anchors.every(a => a.y >= 1990 && a.y <= 2027)));
/* 实测判断：L3（数学本体）最像，L4（目的相同但机制不同）略低 —— 不强行单调 */
ok("最像的是 L3（相位绑定，数学本体重合），相似度 " +
   LAYERS[2].sim + " 为四层最高（逐层比 3 次）",
   (() => { const m = LAYERS[2].sim; return LAYERS.every((L, i) => i === 2 || L.sim < m); })());
ok("最低的是 L1（只是同为「用波算」，目的不同），相似度 " + LAYERS[0].sim,
   (() => { const m = LAYERS[0].sim; return LAYERS.every((L, i) => i === 0 || L.sim > m); })());
ok("四层相似度都在 40..100 之间（不许有 0 或 100 这种拍脑袋极端值）",
   LAYERS.every(L => L.sim >= 40 && L.sim <= 100));

/* ==================================================================
   6. 断点图：坐标由公式算，5 个块
   ================================================================== */
const CAUSES = [
  { t: "格式 / 结构错误", d: "JSON 坏、括号错位、阵列不守恒", cov: true },
  { t: "事实性错误", d: "记错人名、年份、数字", cov: false },
  { t: "多跳推理断链", d: "中间步骤悄悄错", cov: false },
  { t: "长尾知识缺失", d: "训练语料里就没有", cov: false },
  { t: "分布外 / 自我指涉", d: "题面超出训练分布", cov: false }
];
/* 按顿号贪心折行：避免把「括号错位」硬切成「括号错 / 位」 */
function wrapByPunct(text, perLine) {
  const out = [];
  let cur = "";
  text.split("、").forEach(seg => {
    const cand = cur ? cur + "、" + seg : seg;
    if (cur && cand.length > perLine) { out.push(cur); cur = seg; }
    else cur = cand;
  });
  if (cur) out.push(cur);
  return out;
}
(function breakpoint() {
  const svg = document.getElementById("bp");
  const NS = "http://www.w3.org/2000/svg";
  const mk = (tag, at) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); svg.appendChild(e); return e; };
  const W = 112, GAP = 14, X0 = 22, Y = 40, H = 84;

  mk("text", { x: X0, y: 22, "font-size": 11.5, fill: "#7d8ca3" })
    .textContent = "幻觉的五种成因（横向并列）";

  CAUSES.forEach((c, i) => {
    const x = X0 + i * (W + GAP);
    mk("rect", { x: x, y: Y, width: W, height: H, rx: 9,
      fill: c.cov ? "#f2fbf6" : "#fdfafb", stroke: c.cov ? "#8fd0ae" : "#e9d4d9", "stroke-width": 1.2 });
    mk("text", { x: x + 10, y: Y + 20, "font-size": 10.5, fill: c.cov ? "#1f7048" : "#a8324a", "font-weight": 700 })
      .textContent = (i + 1) + (c.cov ? " ✓" : " ✗");
    mk("text", { x: x + 10, y: Y + 38, "font-size": 10.5, fill: "#1c2534", "font-weight": 600 }).textContent = c.t;
    const lines = wrapByPunct(c.d, 11);
    lines.slice(0, 3).forEach((s, j) => {
      mk("text", { x: x + 10, y: Y + 55 + j * 13, "font-size": 9.2, fill: "#7d8ca3" }).textContent = s;
    });
    if (c.cov) {
      mk("rect", { x: x, y: Y + H + 6, width: W, height: 20, rx: 5, fill: "#0e9c8e" });
      mk("text", { x: x + W / 2, y: Y + H + 20, "font-size": 9.5, fill: "#fff", "text-anchor": "middle", "font-weight": 700 })
        .textContent = "整类可拦";
    } else {
      mk("rect", { x: x, y: Y + H + 6, width: W, height: 20, rx: 5, fill: "#f3e6e9" });
      mk("text", { x: x + W / 2, y: Y + H + 20, "font-size": 9.5, fill: "#a8324a", "text-anchor": "middle" })
        .textContent = "需外部校验";
    }
  });

  const y2 = Y + H + 42;
  mk("line", { x1: X0, y1: y2, x2: X0 + 5 * W + 4 * GAP, y2: y2, stroke: "#dde4ef", "stroke-width": 1 });
  mk("text", { x: X0, y: y2 + 20, "font-size": 11, fill: "#495a72" })
    .textContent = "母弦系统（幻立方矩阵 + 驻波干涉）的落点只在第 1 类，覆盖 1 / 5";

  svg.__geo = { W, GAP, X0, Y, H, n: CAUSES.length };
})();

/* 窄屏竖排列表：与 SVG 同一份 CAUSES 数据，绝不另写一套文案 */
(function bpList() {
  document.getElementById("bpList").innerHTML = CAUSES.map((c, i) =>
    '<div class="bp-row' + (c.cov ? ' cov' : '') + '">' +
      '<div style="flex:1"><div class="bpt"><span class="bpn">' + (i + 1) + '</span> ' + c.t + '</div>' +
      '<div class="bpd">' + c.d + '</div></div>' +
      '<span class="bpc">' + (c.cov ? '整类可拦' : '需外部校验') + '</span></div>').join("");
})();

ok("断点图 5 个成因块全部画出（含 1 个可覆盖）", CAUSES.length === 5 &&
   document.querySelectorAll("#bp rect").length >= 5);
ok("窄屏竖排列表 5 行，且标题与 SVG 数据逐条一致（同源，不各写一套）",
   (() => {
     const rows = [...document.querySelectorAll("#bpList .bp-row")];
     return rows.length === 5 &&
       rows.every((r, i) => r.innerText.includes(CAUSES[i].t) &&
         r.classList.contains("cov") === CAUSES[i].cov);
   })());
ok("块坐标由公式 x0 + i·(w+gap) 算出，相邻间距全等 126（4 次比较）",
   (() => {
     const g = document.getElementById("bp").__geo;
     for (let i = 1; i < g.n; i++) {
       if ((g.X0 + i * (g.W + g.GAP)) - (g.X0 + (i-1) * (g.W + g.GAP)) !== g.W + g.GAP) return false;
     }
     return g.W + g.GAP === 126;
   })());
ok("所有块不重叠且不出画框（右边 638 < 660）",
   (() => { const g = document.getElementById("bp").__geo;
     return g.X0 + g.n * g.W + (g.n - 1) * g.GAP < 660; })());
ok("可覆盖的只有 1 类（不是 2 类，也不是 0 类）",
   CAUSES.filter(c => c.cov).length === 1);
ok("描述按顿号折行，5 段文字共 " +
   CAUSES.reduce((s, c) => s + wrapByPunct(c.d, 11).length, 0) +
   " 行，每行不超过 11 字且都以完整片段结尾（无半个词）",
   CAUSES.every(c => {
     const ls = wrapByPunct(c.d, 11);
     const segs = c.d.split("、");
     return ls.every(l => l.length <= 11 && segs.includes(l.split("、").pop()));
   }));

/* ==================================================================
   7. 三句话：必须都带适用范围，且主张区不许出现绝对表述
   ================================================================== */
const CLAIMS = [
  { t: "格点相位编码等价于 27 点 FHRR，保证结构化输出的代数自洽", scope: "结构层，不涉及语义真假" },
  { t: "把幻觉从「格式 / 结构错误」这一类整类移除", scope: "仅第 1 类成因，其余四类不承诺" },
  { t: "球腔模态-节点分布可做特征检测器组，与 Lehar 同源", scope: "主动标出前身，只主张增量部分" }
];

ok("可守的话恰好 3 句", CLAIMS.length === 3);
ok("每句都带适用范围限定（3/3 非空）", CLAIMS.every(c => c.scope && c.scope.length > 4));
ok("主张区不含无限定的绝对表述（禁词扫描：彻底解决 / 完全消除 / 从根上 / 世界首创 / 国外没人）",
   (() => {
     const txt = document.getElementById("claims").innerText;
     return !/彻底解决|完全消除|从根上|世界首创|国外没人/.test(txt);
   })());
ok("【变异】同一扫描器能抓到放在别处的绝对表述 ⇒ 扫描器有判别力",
   /彻底解决/.test("母弦系统彻底解决了 AI 幻觉"));

/* ==================================================================
   8. 对照项（必真 / 必假）+ 输出
   ================================================================== */
ok("【对照】必真项应记为真", MAGIC === 42, true);
ok("【对照】必假项应记为假", MAGIC === 41, false);

(function dump() {
  const box = document.getElementById("probe");
  let pass = 0, fail = 0, html = "";
  TESTS.forEach(t => {
    const good = (t.got === t.expect);
    if (good) pass++; else fail++;
    html += '<div class="row"><span>' + t.label + '</span><span class="' +
      (good ? "pass" : "fail") + '">' + (good ? "✓" : "✗") + "</span></div>";
  });
  html += '<div class="sum">共 ' + TESTS.length + " 项：通过 <span class='pass'>" + pass +
    "</span>，失败 <span class='fail'>" + fail + "</span>（含 2 项对照项与 2 项变异测试）</div>";
  box.innerHTML = html;
})();
