#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_gif.py —— 独立 GIF 复核（纯 stdlib，不用 PIL，也完全不复用 gifcodec.js 的代码）

做四件事：
  1. 自己解析 GIF89a 块结构（不信任写入方自报的帧数）
  2. 自己写 GIF-LZW 解码器，把每帧解成「颜色索引矩阵」
  3. 逐帧 md5 → 判断有没有重复帧 / 有没有某一帧是空白
  4. 统计每帧的「非背景像素占比」，看 tilt 成型过程中画面确实在变

用法：
  python check_gif.py "圆环灯罩_动态图归档" [...]
"""
import io
import os
import sys
import hashlib
import collections

TRAILER = 0x3B
EXT = 0x21
IMAGE = 0x2C


# ------------------------------------------------------------------ LZW
def lzw_decode(data, min_code_size):
    """GIF 变长 LZW 解码，返回 bytes（每字节 = 调色板索引）"""
    clear = 1 << min_code_size
    eoi = clear + 1
    code_size = min_code_size + 1
    table = [bytes([i]) for i in range(clear)] + [b'', b'']
    out = bytearray()
    bitpos = 0
    total = len(data) * 8
    prev = None
    while bitpos + code_size <= total:
        byte_i = bitpos >> 3
        chunk = int.from_bytes(data[byte_i:byte_i + 3].ljust(3, b'\x00'), 'little')
        code = (chunk >> (bitpos & 7)) & ((1 << code_size) - 1)
        bitpos += code_size
        if code == clear:
            table = [bytes([i]) for i in range(clear)] + [b'', b'']
            code_size = min_code_size + 1
            prev = None
            continue
        if code == eoi:
            break
        if prev is None:
            entry = table[code]
        elif code < len(table):
            entry = table[code]
            table.append(prev + entry[:1])
        else:
            entry = prev + prev[:1]
            table.append(entry)
        out += entry
        prev = entry
        if len(table) >= (1 << code_size) and code_size < 12:
            code_size += 1
    return bytes(out)


# ------------------------------------------------------------------ 块解析
def read_sub_blocks(buf, p):
    """读一串子块，返回 (拼接后的 data, 新位置)"""
    chunks = []
    while True:
        n = buf[p]
        p += 1
        if n == 0:
            return b''.join(chunks), p
        chunks.append(buf[p:p + n])
        p += n


def parse_gif(buf):
    """返回 dict(frames=[(indices, w, h, transparent, local_pal)], gpal, w, h, loops)"""
    assert buf[:6] in (b'GIF89a', b'GIF87a'), '不是 GIF：%r' % buf[:6]
    w = int.from_bytes(buf[6:8], 'little')
    h = int.from_bytes(buf[8:10], 'little')
    packed = buf[10]
    p = 13
    gpal = None
    if packed & 0x80:
        n = 3 * (1 << ((packed & 7) + 1))
        gpal = buf[p:p + n]
        p += n
    frames = []
    gce = None
    loops = None
    while p < len(buf):
        b = buf[p]
        if b == TRAILER:
            break
        if b == EXT:
            label = buf[p + 1]
            p += 2
            if label == 0xF9:                      # Graphic Control Extension
                size = buf[p]
                blk = buf[p + 1:p + 1 + size]
                gce = {'transparent': blk[3] if len(blk) > 3 else None,
                       'disposal': (blk[0] >> 2) & 7,
                       'delay': int.from_bytes(blk[1:3], 'little')}
                p += 1 + size
                assert buf[p] == 0, 'GCE 未正常终止'
                p += 1
            elif label == 0xFF:                    # Application Extension
                size = buf[p]
                appid = buf[p + 1:p + 1 + size]
                p += 1 + size
                sub, p = read_sub_blocks(buf, p)
                if appid.startswith(b'NETSCAPE2.0'):
                    loops = int.from_bytes(sub[1:3], 'little') if len(sub) >= 3 else None
            else:
                size = buf[p]
                p += 1 + size
                _, p = read_sub_blocks(buf, p)
            continue
        if b == IMAGE:
            left = int.from_bytes(buf[p + 1:p + 3], 'little')
            top = int.from_bytes(buf[p + 3:p + 5], 'little')
            iw = int.from_bytes(buf[p + 5:p + 7], 'little')
            ih = int.from_bytes(buf[p + 7:p + 9], 'little')
            ipk = buf[p + 9]
            p += 10
            lpal = None
            if ipk & 0x80:
                n = 3 * (1 << ((ipk & 7) + 1))
                lpal = buf[p:p + n]
                p += n
            mcs = buf[p]
            p += 1
            data, p = read_sub_blocks(buf, p)
            idx = lzw_decode(data, mcs)
            frames.append({'idx': idx, 'x': left, 'y': top, 'w': iw, 'h': ih,
                           'interlace': bool(ipk & 0x40),
                           'pal': lpal, 'gce': gce})
            gce = None
            continue
        raise ValueError('未知块 0x%02X @ %d' % (b, p))
    return {'w': w, 'h': h, 'gpal': gpal, 'frames': frames, 'loops': loops}


# ------------------------------------------------------------------ 复核
def check(path):
    buf = open(path, 'rb').read()
    g = parse_gif(buf)
    frames = g['frames']
    w, h = g['w'], g['h']
    print('  %s' % os.path.basename(path))
    print('    画布 %d×%d  帧数=%d  循环=%s  文件 %.2f MB'
          % (w, h, len(frames), g['loops'], len(buf) / 1048576))

    hashes = []
    bgfracs = []
    for i, f in enumerate(frames):
        need = f['w'] * f['h']
        got = len(f['idx'])
        if got < need:
            print('    ✗ 第 %d 帧解出的像素不足：%d < %d' % (i, got, need))
            return False
        px = f['idx'][:need]
        hashes.append(hashlib.md5(px).hexdigest())
        pal = f['pal'] or g['gpal']
        cnt = collections.Counter(px)
        # 背景 = 出现最多的索引（页面用 #0b0912 铺底，一定占大头）
        bg = cnt.most_common(1)[0][0]
        bgfracs.append(1.0 - cnt[bg] / need)
        # 统计一下该帧里有多少种颜色（防止整帧单色 = 空画布）
        if pal is not None:
            f['ncolors'] = sum(1 for k in cnt if k * 3 + 2 < len(pal))

    dup = [i for i in range(1, len(hashes)) if hashes[i] in hashes[:i]]
    uniq = len(set(hashes))
    print('    唯一帧 %d / %d' % (uniq, len(hashes)))
    if dup:
        print('    ✗ 存在重复帧（首现位置）：%s' % dup[:12])
    else:
        print('    ✓ 0 重复帧（每帧都不同）')

    empty = [i for i, f in enumerate(frames) if f.get('ncolors', 99) <= 1]
    if empty:
        print('    ✗ 有整帧单色（疑似空画布）：%s' % empty[:12])
    else:
        print('    ✓ 没有空帧')

    print('    非背景像素占比：首帧 %.1f%%  末帧 %.1f%%  最小 %.1f%%  最大 %.1f%%'
          % (bgfracs[0] * 100, bgfracs[-1] * 100,
             min(bgfracs) * 100, max(bgfracs) * 100))
    # tilt=0 时红黄两组完全重合 ⇒ 覆盖面积最小；tilt 增大后散开 ⇒ 占比应上升
    rising = bgfracs[-1] > bgfracs[0] + 0.02
    print('    %s 末帧覆盖 > 首帧覆盖（tilt 增大、月牙散开）'
          % ('✓' if rising else '✗'))
    ok = (not dup) and (not empty) and rising and uniq == len(hashes)
    print('    => %s' % ('通过 ✓' if ok else '失败 ✗'))
    return ok


def main():
    d = sys.argv[1]
    names = sys.argv[2:]
    files = ([os.path.join(d, n) for n in names] if names else
             [os.path.join(d, n) for n in sorted(os.listdir(d)) if n.lower().endswith('.gif')])
    allok = True
    for f in files:
        if not check(f):
            allok = False
    print()
    print('复核 %d 个 GIF：%s' % (len(files), '全部通过 ✓' if allok else '存在失败 ✗'))
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(main())
