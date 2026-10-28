# -*- coding: utf-8 -*-
"""
为「相关图片」目录生成缩略图（图集页用）。
- 输出到 相关图片/_thumb/iNNN.jpg（ASCII 索引名，避免中文路径在 HTML 里出问题）
- GIF 取首帧生成静态缩略图；原 GIF 保留动画
- 同时产出 _thumb/index.json：索引 -> 原文件名 / 原始尺寸 / 缩略尺寸 / 体积
"""
import os, io, json, sys

try:
    from PIL import Image
except ImportError:
    print('NOPIL')
    sys.exit(2)

SRC = r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\相关图片'
DST = os.path.join(SRC, '_thumb')
os.makedirs(DST, exist_ok=True)

MAXW = 1100          # 缩略图最长边
Q = 82

EXTS = ('.jpg', '.jpeg', '.png', '.gif')
names = sorted([n for n in os.listdir(SRC)
                if os.path.isfile(os.path.join(SRC, n)) and os.path.splitext(n)[1].lower() in EXTS])

rows = []
fail = []
for i, n in enumerate(names, 1):
    p = os.path.join(SRC, n)
    ext = os.path.splitext(n)[1].lower()
    tag = 'i%03d' % i
    dst_name = tag + '.jpg'
    outp = os.path.join(DST, dst_name)
    try:
        im = Image.open(p)
        if ext == '.gif':
            im.seek(0)
        ow, oh = im.size
        im = im.convert('RGB')
        w, h = im.size
        sc = min(1.0, MAXW / float(max(w, h)))
        nw, nh = max(1, int(round(w * sc))), max(1, int(round(h * sc)))
        if (nw, nh) != (w, h):
            im = im.resize((nw, nh), Image.LANCZOS)
        im.save(outp, 'JPEG', quality=Q, optimize=True)
        rows.append({
            'i': i, 'tag': tag, 'orig': n, 'thumb': dst_name,
            'ow': ow, 'oh': oh, 'tw': nw, 'th': nh,
            'orig_bytes': os.path.getsize(p), 'thumb_bytes': os.path.getsize(outp),
            'kind': ('gif' if ext == '.gif' else ('png' if ext == '.png' else 'jpeg')),
        })
    except Exception as e:
        fail.append((n, repr(e)))

with io.open(os.path.join(DST, 'index.json'), 'w', encoding='utf-8') as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)

tot_o = sum(r['orig_bytes'] for r in rows)
tot_t = sum(r['thumb_bytes'] for r in rows)
print('done: %d thumbs' % len(rows))
print('orig  total: %.2f MB' % (tot_o / 1048576.0))
print('thumb total: %.2f MB' % (tot_t / 1048576.0))
print('ratio: %.1f%%' % (100.0 * tot_t / max(1, tot_o)))
if fail:
    print('--- FAILED %d ---' % len(fail))
    for n, e in fail:
        print('   ', n.encode('unicode_escape').decode('ascii'), e)

print('--- index (tag | orig | ow x oh -> tw x th) ---')
for r in rows:
    print('%s | %-46s | %5dx%-5d -> %4dx%-4d' % (
        r['tag'], r['orig'], r['ow'], r['oh'], r['tw'], r['th']))
