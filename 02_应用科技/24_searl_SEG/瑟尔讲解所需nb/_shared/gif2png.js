/* =====================================================================
   gif2png.js —— 把 GIF 的若干帧导成 PNG（无第三方依赖：gifdecode + zlib 手写 PNG）
   用法：node gif2png.js <gif> <输出前缀> [帧号,帧号,...]
        不给帧号时默认抽 0 / 25% / 50% / 75% / 末帧
   ===================================================================== */
'use strict';
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');
const { gifDecode } = require(path.join(__dirname, 'gifdecode.js'));

/* ---- CRC32 ---- */
const CRC_T = (function () {
  const t = new Int32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
    t[n] = c;
  }
  return t;
})();
function crc32(buf) {
  let c = -1;
  for (let i = 0; i < buf.length; i++) c = CRC_T[(c ^ buf[i]) & 0xFF] ^ (c >>> 8);
  return (c ^ -1) >>> 0;
}
function chunk(type, data) {
  const len = Buffer.alloc(4); len.writeUInt32BE(data.length, 0);
  const t = Buffer.from(type, 'latin1');
  const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(Buffer.concat([t, data])), 0);
  return Buffer.concat([len, t, data, crc]);
}
/* rgba: Buffer/Uint8Array，长度 w*h*4 */
function pngFromRGBA(w, h, rgba) {
  const raw = Buffer.alloc((w * 4 + 1) * h);
  for (let y = 0; y < h; y++) {
    raw[y * (w * 4 + 1)] = 0;                       /* filter type 0 */
    for (let x = 0; x < w * 4; x++) raw[y * (w * 4 + 1) + 1 + x] = rgba[y * w * 4 + x];
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4);
  ihdr[8] = 8; ihdr[9] = 6; ihdr[10] = 0; ihdr[11] = 0; ihdr[12] = 0;
  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]),
    chunk('IHDR', ihdr),
    chunk('IDAT', zlib.deflateSync(raw, { level: 6 })),
    chunk('IEND', Buffer.alloc(0))
  ]);
}

const gifPath = process.argv[2];
const prefix = process.argv[3] || path.join(path.dirname(gifPath), '_frame');
if (!gifPath) { console.error('用法: node gif2png.js <gif> <输出前缀> [帧号,...]'); process.exit(1); }

const g = gifDecode(fs.readFileSync(gifPath));
const n = g.frames.length;
let picks;
if (process.argv[4]) {
  picks = process.argv[4].split(',').map(v => Math.max(0, Math.min(n - 1, parseInt(v, 10))));
} else {
  picks = [0, Math.round((n - 1) * 0.25), Math.round((n - 1) * 0.5),
           Math.round((n - 1) * 0.75), n - 1];
}
console.log('GIF ' + g.W + '×' + g.H + '  ' + n + ' 帧  循环=' + g.loop + '  抽帧 ' + picks.join(','));

for (const f of picks) {
  const fr = g.frames[f];
  const rgba = Buffer.alloc(g.W * g.H * 4, 255);
  for (let k = 0; k < g.W * g.H; k++) {
    const c = fr.pal[fr.idx[k]] || [0, 0, 0];
    rgba[k * 4] = c[0]; rgba[k * 4 + 1] = c[1]; rgba[k * 4 + 2] = c[2]; rgba[k * 4 + 3] = 255;
  }
  const out = prefix + '_' + String(f).padStart(2, '0') + '.png';
  fs.writeFileSync(out, pngFromRGBA(g.W, g.H, rgba));
  /* 报告该帧的「非背景像素」比例：背景取四角众数 */
  let dark = 0;
  for (let k = 0; k < g.W * g.H; k++) {
    const c = fr.pal[fr.idx[k]] || [0, 0, 0];
    if (c[0] + c[1] + c[2] > 40) dark++;
  }
  console.log('  → ' + out + '   亮像素占比 ' + (dark / (g.W * g.H) * 100).toFixed(1) + '%');
}
