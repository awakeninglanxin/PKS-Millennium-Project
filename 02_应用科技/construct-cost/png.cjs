'use strict';
/*
 * png.cjs —— 最小 PNG 解码器（8 bit，非交错，colorType 0/2/3/4/6）
 *
 * 为什么自己解而不用现成库：本机没有 sharp / canvas / PIL，而把 3 MB 的
 * dataURL 塞回页面用 canvas 采样，要过一遍 CDP 的 expression 序列化，慢且脆。
 * 在 Node 端解完，采样就是纯本地数组下标。
 *
 * 只做「读」，不做「写」。写 PNG 另有编码器（曾因 LZW 扩位早一格出过花屏，
 * 所以写入路径一律往返比对，不信单程）。
 */
const zlib = require('zlib');

const SIG = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);

function decodePNG(buf) {
  if (!buf.subarray(0, 8).equals(SIG)) throw new Error('png: 不是 PNG（签名不符）');
  let p = 8, ihdr = null;
  const idat = [];
  while (p < buf.length) {
    const len = buf.readUInt32BE(p);
    const type = buf.toString('ascii', p + 4, p + 8);
    const data = buf.subarray(p + 8, p + 8 + len);
    if (type === 'IHDR') {
      ihdr = {
        w: data.readUInt32BE(0), h: data.readUInt32BE(4),
        depth: data[8], color: data[9], interlace: data[12],
      };
    } else if (type === 'IDAT') {
      idat.push(data);
    } else if (type === 'IEND') break;
    p += 12 + len;                      /* len + type + data + crc */
  }
  if (!ihdr) throw new Error('png: 缺 IHDR');
  if (ihdr.depth !== 8) throw new Error('png: 只支持 8 bit，实际 ' + ihdr.depth);
  if (ihdr.interlace !== 0) throw new Error('png: 不支持交错');
  if (ihdr.color === 3) throw new Error('png: 不支持调色板（Chrome 截图不会产生）');

  const CH = { 0: 1, 2: 3, 4: 2, 6: 4 }[ihdr.color];
  if (!CH) throw new Error('png: 未知 colorType ' + ihdr.color);

  const raw = zlib.inflateSync(Buffer.concat(idat));
  const { w, h } = ihdr;
  const bpp = CH;
  const stride = w * bpp;
  if (raw.length < h * (stride + 1)) {
    throw new Error('png: 解压后长度不足（' + raw.length + ' < ' + h * (stride + 1) + '）');
  }
  const out = Buffer.alloc(h * stride);
  let q = 0;
  for (let y = 0; y < h; y++) {
    const ft = raw[q++];
    const row = raw.subarray(q, q + stride); q += stride;
    const off = y * stride;
    const prev = y > 0 ? off - stride : -1;
    for (let x = 0; x < stride; x++) {
      const a = x >= bpp ? out[off + x - bpp] : 0;
      const b = prev >= 0 ? out[prev + x] : 0;
      const c = (prev >= 0 && x >= bpp) ? out[prev + x - bpp] : 0;
      let v = row[x];
      if (ft === 1) v = (v + a) & 255;
      else if (ft === 2) v = (v + b) & 255;
      else if (ft === 3) v = (v + ((a + b) >> 1)) & 255;
      else if (ft === 4) {
        const pa = Math.abs(b - c), pb = Math.abs(a - c), pc = Math.abs(a + b - 2 * c);
        v = (v + (pa <= pb && pa <= pc ? a : pb <= pc ? b : c)) & 255;
      } else if (ft !== 0) throw new Error('png: 未知 filter ' + ft + '（行 ' + y + '）');
      out[off + x] = v;
    }
  }
  return { width: w, height: h, channels: CH, data: out };
}

/* 取 (x,y) 处的颜色。按 3×3 取中位数：截图边缘常有抗锯齿与半透明描边，
   单点采样会被一个像素的过渡色骗到。 */
function pxAt(img, x, y) {
  const s = 1;
  const xs = [], ys = [];
  for (let dy = -s; dy <= s; dy++) for (let dx = -s; dx <= s; dx++) { xs.push(dx); ys.push(dy); }
  const R = [], G = [], B = [];
  for (let k = 0; k < xs.length; k++) {
    const xx = Math.max(0, Math.min(img.width - 1, Math.round(x) + xs[k]));
    const yy = Math.max(0, Math.min(img.height - 1, Math.round(y) + ys[k]));
    const o = (yy * img.width + xx) * img.channels;
    R.push(img.data[o]); G.push(img.data[o + 1] || img.data[o]); B.push(img.data[o + 2] || img.data[o]);
  }
  const med = (a) => a.slice().sort((p, q) => p - q)[a.length >> 1];
  return { r: med(R), g: med(G), b: med(B), a: 255 };
}

module.exports = { decodePNG, pxAt };
