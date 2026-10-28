/* =====================================================================
   gifdecode.js —— 自写的 GIF89a 解码器（桩测用，可与 encodeGif 做逐像素往返）
   lzwDecode(bytes, minCodeSize)  +  gifDecode(buf)
   ===================================================================== */
function lzwDecode(bytes, minCodeSize) {
  const CLEAR = 1 << minCodeSize, EOI = CLEAR + 1;
  let codeSize = minCodeSize + 1, next = EOI + 1;
  let dict = [];
  function reset() {
    dict = new Array(4096);
    for (let i = 0; i < CLEAR; i++) dict[i] = [i];
    dict[CLEAR] = null; dict[EOI] = null;
    codeSize = minCodeSize + 1; next = EOI + 1;
  }
  reset();
  const out = [];
  let bitPos = 0, prev = null;
  function readCode() {
    let v = 0;
    for (let i = 0; i < codeSize; i++) {
      const byteIdx = (bitPos + i) >> 3;
      if (byteIdx >= bytes.length) return -1;
      const bit = (bytes[byteIdx] >> ((bitPos + i) & 7)) & 1;
      v |= bit << i;
    }
    bitPos += codeSize;
    return v;
  }
  while (true) {
    const code = readCode();
    if (code < 0 || code === EOI) break;
    if (code === CLEAR) { reset(); prev = null; continue; }
    let entry;
    if (code < next && dict[code]) entry = dict[code];
    else if (prev) entry = prev.concat([prev[0]]);
    else break;
    for (const b of entry) out.push(b);
    if (prev && next < 4096) { dict[next++] = prev.concat([entry[0]]); }
    prev = entry;
    if (next > (1 << codeSize) - 1 && codeSize < 12) codeSize++;
  }
  return out;
}
function gifDecode(buf) {
  let p = 0;
  const sig = String.fromCharCode(buf[0], buf[1], buf[2], buf[3], buf[4], buf[5]);
  p = 6;
  const W = buf[p] | (buf[p + 1] << 8), H = buf[p + 2] | (buf[p + 3] << 8);
  p += 4;
  const packed = buf[p++];
  const gctFlag = (packed & 0x80) >> 7;
  const gctSize = 1 << ((packed & 7) + 1);
  const bg = buf[p++];
  p++; /* 像素宽高比 */
  let gct = null;
  if (gctFlag) {
    gct = [];
    for (let i = 0; i < gctSize; i++) { gct.push([buf[p], buf[p + 1], buf[p + 2]]); p += 3; }
  }
  const frames = [];
  let loop = null, trans = null;
  while (p < buf.length) {
    const b = buf[p];
    if (b === 0x3B) break;                        /* trailer */
    if (b === 0x21) {                             /* extension */
      const label = buf[p + 1];
      p += 2;
      const sub = [];
      while (buf[p] !== 0) { const len = buf[p]; sub.push(buf.subarray(p + 1, p + 1 + len)); p += 1 + len; }
      p++;
      if (label === 0xF9) {
        trans = (sub[0][0] & 1) ? sub[0][3] : null;
      } else if (label === 0xFF) {
        let s = '';
        for (const chunk of sub) for (const c of chunk) s += String.fromCharCode(c);
        if (s.indexOf('NETSCAPE2.0') >= 0) loop = 1;
      }
      continue;
    }
    if (b === 0x2C) {                             /* image descriptor */
      p++;
      const ix = buf[p] | (buf[p + 1] << 8), iy = buf[p + 2] | (buf[p + 3] << 8);
      const iw = buf[p + 4] | (buf[p + 5] << 8), ih = buf[p + 6] | (buf[p + 7] << 8);
      p += 8;
      const lp = buf[p++];
      const lctFlag = (lp & 0x80) >> 7;
      const lctSize = 1 << ((lp & 7) + 1);
      let lct = null;
      if (lctFlag) {
        lct = [];
        for (let i = 0; i < lctSize; i++) { lct.push([buf[p], buf[p + 1], buf[p + 2]]); p += 3; }
      }
      const mcs = buf[p++];
      const data = [];
      while (buf[p] !== 0) { const len = buf[p]; for (let i = 0; i < len; i++) data.push(buf[p + 1 + i]); p += 1 + len; }
      p++;
      const idx = lzwDecode(Uint8Array.from(data), mcs);
      frames.push({ x: ix, y: iy, w: iw, h: ih, idx: idx, pal: lct || gct });
      continue;
    }
    break;
  }
  return { sig: sig, W: W, H: H, bg: bg, gct: gct, gctSize: gctSize, frames: frames, loop: loop, trans: trans };
}

module.exports = { lzwDecode: lzwDecode, gifDecode: gifDecode };
