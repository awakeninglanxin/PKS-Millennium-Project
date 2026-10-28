# -*- coding: utf-8 -*-
"""下载元宝对话归档资源：8 张生成图 + keely_声场分析图集.zip
   图 URL 来自 _yb_raw_media.json；zip 按同目录构造（若 404 则改走页面点击下载）。"""
import json, os, urllib.request, urllib.parse, ssl

BASE = os.path.dirname(os.path.abspath(__file__))
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/140.0 Safari/537.36'}

def fname_from_url(u):
    p = urllib.parse.urlsplit(u).path
    last = p.rstrip('/').split('/')[-1]
    return urllib.parse.unquote(last)

def dl(url, out):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
        data = r.read()
    with open(out, 'wb') as f:
        f.write(data)
    return len(data)

media = json.load(open(os.path.join(BASE, '_yb_raw_media.json'), encoding='utf-8'))
imgs = [m for m in media if m['type'] == 'img' and 'userassets.yuanbao.tencent.com' in m['src']]
print('图片候选:', len(imgs))
ok = 0
for i, m in enumerate(imgs, 1):
    fn = fname_from_url(m['src'])
    out = os.path.join(BASE, 'yb_%02d_%s' % (i, fn))
    try:
        n = dl(m['src'], out)
        print('  ✓ %s  (%d B)' % (os.path.basename(out), n))
        ok += 1
    except Exception as e:
        print('  ✗ %s  %s' % (fn, e))

# zip：与图同目录（outputs/1345/.../0RFzSDCpI6z/）
if imgs:
    diru = imgs[0]['src'].rsplit('/', 1)[0]
    zipu = diru + '/keely_' + urllib.parse.quote('声场分析图集') + '.zip'
    out = os.path.join(BASE, 'keely_声场分析图集.zip')
    try:
        n = dl(zipu, out)
        print('✓ zip 直接构造成功: %d B' % n)
    except Exception as e:
        print('zip 直接构造失败: %s → 需走页面点击下载' % str(e)[:80])
print('图片下载完成: %d/%d' % (ok, len(imgs)))
