# -*- coding: utf-8 -*-
"""把已落盘的 <figure class="fig">…</figure> 换成重排后的版本（幂等）。"""
import sys, importlib.util, hashlib
P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html'
spec = importlib.util.spec_from_file_location(
    'pdf', r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/scripts_补充/patch_diff_figure.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

b = open(P, 'rb').read()
s = b.decode('utf-8')
NEWMARK = '把蓝框那四格抽出来'
i = s.index('<figure class="fig">')
j = s.index('</figure>') + len('</figure>')
old = s[i:j]
if NEWMARK in old and '--force' not in sys.argv:
    print('已是新版插图，跳过'); sys.exit(0)
new = '<figure class="fig">\n' + m.fig_svg() + '\n</figure>'
assert new.count('<svg') == 1
s = s[:i] + new + s[j:]
nb = s.encode('utf-8')
print('图 %d → %d 字符；整页 %d → %d B' % (len(old), len(new), len(b), len(nb)))
nb_cr = nb.count(b'\r')
assert nb_cr == 0, 'CR 泄漏 %d' % nb_cr
if '--dry' in sys.argv:
    print('DRY 未写盘'); sys.exit(0)
f = open(P, 'r+b'); f.seek(0); f.write(nb); f.truncate(); f.close()
print('已写盘 md5', hashlib.md5(open(P,'rb').read()).hexdigest()[:10])
