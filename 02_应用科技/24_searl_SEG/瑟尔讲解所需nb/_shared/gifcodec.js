/* =====================================================================
   共用 GIF89a 编码核（自 ngon 页抽取，三页共用）
   ---------------------------------------------------------------------
   blobToBase64  用于把 Blob 转 base64（CDP 分片归档用）
   buildPalette  6bit 直方图 + 中位切分 256 色
   makeQuant     惰性最近色缓存量化器（避免逐像素暴力搜索）
   lzwEncode     GIF LZW（9→12 位码宽，与 gif.js 时序对齐）
   encodeGif     组装 GIF89a：GCT + NETSCAPE2.0 无限循环 + 255 字节子块
   ===================================================================== */
function blobToBase64(blob) {
  return new Promise(function (res, rej) {
    var fr = new FileReader();
    fr.onload = function () { res(String(fr.result).split(',')[1]); };
    fr.onerror = rej;
    fr.readAsDataURL(blob);
  });
}

function buildPalette(frames, maxColors) {
  var H = new Uint32Array(32768), SR = new Float64Array(32768),
      SG = new Float64Array(32768), SB = new Float64Array(32768);
  for (var fi = 0; fi < frames.length; fi++) {
    var d = frames[fi];
    for (var i = 0; i < d.length; i += 4) {
      var r = d[i], g = d[i + 1], b = d[i + 2];
      var k = ((r >> 3) << 10) | ((g >> 3) << 5) | (b >> 3);
      H[k]++; SR[k] += r; SG[k] += g; SB[k] += b;
    }
  }
  var items = [];
  for (var kk = 0; kk < 32768; kk++) {
    if (!H[kk]) continue;
    items.push({ c: H[kk], r: SR[kk] / H[kk], g: SG[kk] / H[kk], b: SB[kk] / H[kk] });
  }
  if (!items.length) return [[0, 0, 0]];

  function mkBox(from, to) {
    var rmin = 255, rmax = 0, gmin = 255, gmax = 0, bmin = 255, bmax = 0, n = 0;
    for (var i = from; i < to; i++) {
      var it = items[i];
      if (it.r < rmin) rmin = it.r; if (it.r > rmax) rmax = it.r;
      if (it.g < gmin) gmin = it.g; if (it.g > gmax) gmax = it.g;
      if (it.b < bmin) bmin = it.b; if (it.b > bmax) bmax = it.b;
      n += it.c;
    }
    var dr = rmax - rmin, dg = gmax - gmin, db = bmax - bmin;
    var axis = (dr >= dg && dr >= db) ? 'r' : (dg >= db ? 'g' : 'b');
    return { from: from, to: to, n: n, axis: axis, range: Math.max(dr, dg, db) };
  }

  var boxes = [mkBox(0, items.length)];
  while (boxes.length < maxColors) {
    var bi = -1, bs = 0;
    for (var i2 = 0; i2 < boxes.length; i2++) {
      var b2 = boxes[i2];
      if (b2.to - b2.from < 2 || b2.range <= 0) continue;
      var sc = b2.range * Math.log(b2.n + 1);
      if (sc > bs) { bs = sc; bi = i2; }
    }
    if (bi < 0) break;
    var bb = boxes[bi], ax = bb.axis;
    var sub = items.slice(bb.from, bb.to);
    sub.sort(function (A, B) { return A[ax] - B[ax]; });
    for (var i3 = 0; i3 < sub.length; i3++) items[bb.from + i3] = sub[i3];
    var half = bb.n / 2, acc = 0, cut = 0;
    for (var i4 = bb.from; i4 < bb.to; i4++) {
      acc += items[i4].c;
      if (acc >= half) { cut = i4 + 1; break; }
    }
    if (cut <= bb.from) cut = bb.from + 1;
    if (cut >= bb.to) cut = bb.to - 1;
    boxes.splice(bi, 1, mkBox(bb.from, cut), mkBox(cut, bb.to));
  }

  var pal = [];
  for (var i5 = 0; i5 < boxes.length; i5++) {
    var b5 = boxes[i5];
    var sr = 0, sg = 0, sb = 0, n5 = 0;
    for (var j5 = b5.from; j5 < b5.to; j5++) {
      var it5 = items[j5];
      sr += it5.r * it5.c; sg += it5.g * it5.c; sb += it5.b * it5.c; n5 += it5.c;
    }
    pal.push([Math.round(sr / n5), Math.round(sg / n5), Math.round(sb / n5)]);
  }
  return pal;
}

function makeQuant(pal) {
  var cache = new Int16Array(262144).fill(-1), n = pal.length;
  return function (r, g, b) {
    var key = ((r >> 2) << 12) | ((g >> 2) << 6) | (b >> 2);
    var hit = cache[key];
    if (hit >= 0) return hit;
    var best = 0, bd = 1e18;
    for (var i = 0; i < n; i++) {
      var p = pal[i];
      var dr = r - p[0], dg = g - p[1], db = b - p[2];
      var d = dr * dr * 3 + dg * dg * 6 + db * db;
      if (d < bd) { bd = d; best = i; }
    }
    cache[key] = best;
    return best;
  };
}

function lzwEncode(px, minCodeSize) {
  var CLEAR = 1 << minCodeSize, EOI = CLEAR + 1;
  var dict = new Int32Array(4096 * 256);
  var out = new Uint8Array(1 << 16), olen = 0, cur = 0, bits = 0;
  var codeSize = minCodeSize + 1, next = EOI + 1;

  function putByte(b) {
    if (olen === out.length) { var nb = new Uint8Array(out.length << 1); nb.set(out); out = nb; }
    out[olen++] = b;
  }
  function emit(code) {
    cur |= code << bits; bits += codeSize;
    while (bits >= 8) { putByte(cur & 255); cur >>= 8; bits -= 8; }
    if (next > (1 << codeSize) - 1 && codeSize < 12) codeSize++;
  }

  dict.fill(-1);
  emit(CLEAR);
  var n = px.length;
  if (n <= 1) {
    if (n === 1) emit(px[0]);
    emit(EOI);
  } else {
    var prefix = px[0];
    for (var i = 1; i < n; i++) {
      var k = px[i], key = (prefix << 8) | k, v = dict[key];
      if (v >= 0) { prefix = v; continue; }
      emit(prefix);
      if (next < 4096) { dict[key] = next++; }
      else { emit(CLEAR); dict.fill(-1); codeSize = minCodeSize + 1; next = EOI + 1; }
      prefix = k;
    }
    emit(prefix);
    emit(EOI);
  }
  if (bits > 0) putByte(cur & 255);
  return out.subarray(0, olen);
}

function encodeGif(frames, W, H, delayCs) {
  var pal = buildPalette(frames, 256);
  var quant = makeQuant(pal);
  var bits = 2;
  while ((1 << bits) < pal.length) bits++;
  var gctSize = 1 << bits;
  var mcs = Math.max(2, bits);

  var chunks = [], push = function (a) { chunks.push(a); };
  function b1(v) { push(new Uint8Array([v & 255])); }
  function u16(v) { push(new Uint8Array([v & 255, (v >> 8) & 255])); }
  function asc(s) {
    var a = new Uint8Array(s.length);
    for (var i = 0; i < s.length; i++) a[i] = s.charCodeAt(i);
    push(a);
  }

  asc('GIF89a');
  u16(W); u16(H);
  b1(0x80 | 0x70 | (bits - 1));
  var bg = 0, bd = 1e18;
  for (var i2 = 0; i2 < pal.length; i2++) {
    var dr = 255 - pal[i2][0], dg = 255 - pal[i2][1], db = 255 - pal[i2][2];
    var d2 = dr * dr + dg * dg + db * db;
    if (d2 < bd) { bd = d2; bg = i2; }
  }
  b1(bg); b1(0);
  var gct = new Uint8Array(gctSize * 3);
  for (var i3 = 0; i3 < gctSize; i3++) {
    var c = pal[i3] || pal[pal.length - 1];
    gct[i3 * 3] = c[0]; gct[i3 * 3 + 1] = c[1]; gct[i3 * 3 + 2] = c[2];
  }
  push(gct);
  b1(0x21); b1(0xFF); b1(0x0B); asc('NETSCAPE2.0');
  b1(0x03); b1(0x01); u16(0); b1(0x00);

  var idx = new Uint8Array(W * H);
  for (var f = 0; f < frames.length; f++) {
    var df = frames[f];
    for (var p = 0, i4 = 0; p < idx.length; p++, i4 += 4) {
      idx[p] = quant(df[i4], df[i4 + 1], df[i4 + 2]);
    }
    b1(0x21); b1(0xF9); b1(0x04); b1(0x04); u16(delayCs); b1(bg); b1(0x00);
    b1(0x2C); u16(0); u16(0); u16(W); u16(H); b1(0x00);
    b1(mcs);
    var raw = lzwEncode(idx, mcs);
    for (var i5 = 0; i5 < raw.length; i5 += 255) {
      var len = Math.min(255, raw.length - i5);
      b1(len); push(raw.subarray(i5, i5 + len));
    }
    b1(0x00);
  }
  b1(0x3B);
  return new Blob(chunks, { type: 'image/gif' });
}

