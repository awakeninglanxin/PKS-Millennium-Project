/* gif_verify.js —— 真把归档出来的 GIF 解回来核验：
   尺寸 / 帧数 / 色表 / 是否有透明 / 帧间是否真的在动 / 是否有实际内容（不是白屏）
   用法：node gif_verify.js <归档目录> */
const fs = require('fs');
const path = require('path');

function lzwDecode(raw, mcs, need) {
  const CLEAR = 1 << mcs, EOI = CLEAR + 1;
  let codeSize, next, dict;
  function resetDict() {
    dict = [];
    for (let i = 0; i < CLEAR; i++) dict.push([i]);
    dict.push(null); dict.push(null);
    codeSize = mcs + 1; next = EOI + 1;
  }
  resetDict();
  const out = [];
  let bitPos = 0, prev = null;
  function readCode() {
    let v = 0;
    for (let i = 0; i < codeSize; i++) {
      const byte = raw[bitPos >> 3];
      if (byte === undefined) return -1;
      v |= ((byte >> (bitPos & 7)) & 1) << i;
      bitPos++;
    }
    return v;
  }
  while (out.length < need) {
    const code = readCode();
    if (code < 0 || code === EOI) break;
    if (code === CLEAR) { resetDict(); prev = null; continue; }
    let entry;
    if (code < dict.length && dict[code]) entry = dict[code];
    else if (prev) entry = prev.concat([prev[0]]);
    else return out;
    for (let i = 0; i < entry.length; i++) out.push(entry[i]);
    if (prev && next < 4096) dict[next++] = prev.concat([entry[0]]);
    prev = entry;
    if (next > (1 << codeSize) - 1 && codeSize < 12) codeSize++;
  }
  return out;
}

function decode(buf) {
  let p = 0;
  const u8 = () => buf[p++];
  const u16 = () => { const v = buf[p] | (buf[p + 1] << 8); p += 2; return v; };
  const asc = (n) => { let s = ''; for (let i = 0; i < n; i++) s += String.fromCharCode(buf[p++]); return s; };
  const sig = asc(6);
  const W = u16(), H = u16(), pk = u8();
  const bg = u8(); u8();
  const gctSize = 1 << ((pk & 7) + 1);
  const gct = [];
  for (let i = 0; i < gctSize; i++) gct.push([u8(), u8(), u8()]);
  const frames = [];
  let gce = null, loop = null, err = null, lct = 0, transp = 0;
  while (p < buf.length) {
    const b = u8();
    if (b === 0x3B) break;
    if (b === 0x21) {
      const lb = u8();
      if (lb === 0xF9) {
        const sz = u8(), q = u8(), d = u16(), ti = u8();
        u8();
        if (sz !== 4) err = 'GCE 长度异常';
        if (q & 1) transp++;
        gce = { disposal: (q >> 2) & 7, delay: d };
      } else if (lb === 0xFF) {
        const app = asc(u8());
        let sub = u8(); const data = [];
        while (sub !== 0) { for (let i = 0; i < sub; i++) data.push(u8()); sub = u8(); }
        if (app === 'NETSCAPE2.0') loop = data[1] | (data[2] << 8);
      } else {
        let sub = u8();
        while (sub !== 0) { p += sub; sub = u8(); }
      }
      continue;
    }
    if (b === 0x2C) {
      const x = u16(), y = u16(), w = u16(), h = u16(), ip = u8();
      const pal = gct;
      if (ip & 0x80) {
        const ls = 1 << ((ip & 7) + 1);
        for (let i = 0; i < ls; i++) { u8(); u8(); u8(); }
        lct++;
      }
      const mcs = u8();
      const raw = [];
      let sub = u8();
      while (sub !== 0) { for (let i = 0; i < sub; i++) raw.push(u8()); sub = u8(); }
      frames.push({ x, y, w, h, idx: lzwDecode(raw, mcs, w * h), mcs, gce, pal });
      gce = null;
      continue;
    }
    err = '未知块 0x' + b.toString(16);
    break;
  }
  return { sig, W, H, bg, gctSize, gct, frames, loop, err, lct, transp };
}

const DIR = process.argv[2];
const files = fs.readdirSync(DIR).filter(f => /\.gif$/i.test(f)).sort();
let bad = 0;
console.log('核验 ' + files.length + ' 个 GIF：\n');
for (const f of files) {
  const buf = fs.readFileSync(path.join(DIR, f));
  const g = decode(buf);
  if (g.err || g.sig !== 'GIF89a' || g.frames.length < 2) { bad++; console.log('✗ ' + f + '  ' + (g.err || '基本结构不对')); continue; }

  /* 逐帧统计：非白像素比例（有没有画东西）、与首帧的差异（有没有在动） */
  let nonWhite = [], diff = [];
  const f0 = g.frames[0];
  for (const fr of g.frames) {
    let nw = 0, df = 0;
    for (let i = 0; i < fr.idx.length; i++) {
      const c = fr.pal[fr.idx[i]];
      if (c && (c[0] < 245 || c[1] < 245 || c[2] < 245)) nw++;
      if (fr.idx[i] !== f0.idx[i]) df++;
    }
    nonWhite.push(nw / fr.idx.length);
    diff.push(df / fr.idx.length);
  }
  const mid = (g.frames.length >> 1);
  const maxDiff = Math.max.apply(null, diff);
  const minDiff = Math.min.apply(null, diff);
  const nwMin = Math.min.apply(null, nonWhite), nwMax = Math.max.apply(null, nonWhite);
  const okStruct = g.lct === 0 && g.transp === 0 && g.loop === 0 && g.gctSize <= 256;
  const okContent = nwMin > 0.005 && nwMax < 0.98;
  /* 「有没有在动」用**绝对像素数**判：帧间差异 ≥ 500 px（约 0.06% of 900×900）。
     ★ 2026-12-29：默认 n 改 12 后，③面板C 的视窗随 (n+4)r 放大到 ±8，
       运动的动圆（半径 2r=1）只占画面 ~0.4%，按旧的「比例 > 1%」会误判成没在动，
       但 3240 px 实际在变（动圆在转）—— 比例阈值跟视窗缩放耦合，是坏判据。 */
  const changedPx = Math.round(maxDiff * g.W * g.H);
  const okMove = changedPx >= 500;
  const okSize = buf.length < 5 * 1024 * 1024;
  const ok = okStruct && okContent && okMove && okSize;
  if (!ok) bad++;
  console.log((ok ? '✔ ' : '✗ ') + f.padEnd(30) +
    ' ' + g.W + '×' + g.H + ' ×' + g.frames.length + '帧' +
    '  帧延时 ' + g.frames[0].gce.delay + 'cs' +
    '  色表 ' + g.gctSize + (g.lct ? '(局部表 ' + g.lct + ')' : '无局部表') +
    (g.transp ? '  ⚠透明 ' + g.transp : '') +
    (g.loop === 0 ? '  循环∞' : '  ⚠loop=' + g.loop) + '\n' +
    '    ' + (buf.length / 1048576).toFixed(2) + ' MB   ' +
    '非白像素 ' + (nwMin * 100).toFixed(1) + '%~' + (nwMax * 100).toFixed(1) + '%   ' +
    '与首帧差异 ' + (minDiff * 100).toFixed(1) + '%~' + (maxDiff * 100).toFixed(1) + '%' +
    ' (' + changedPx + ' px 在变)' +
    '   首帧色数 ' + (function () { const s = new Set(); for (let i = 0; i < f0.idx.length; i++) s.add(f0.idx[i]); return s.size; })());
}
console.log('\n' + (bad ? '✗ ' + bad + ' 个不合格' : '全部 ' + files.length + ' 个通过 ✓'));
process.exit(bad ? 1 : 0);
