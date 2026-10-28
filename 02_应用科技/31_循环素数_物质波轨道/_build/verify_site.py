# -*- coding: utf-8 -*-
"""站点体检：31_循环素数_物质波轨道 目录。

查四件事：
  1) 每个 html 里的 href/src 目标是否存在（相对本文件解析，忽略锚点/外链）
  2) 有没有把 .md 当 href 目标（SOUL 铁律 205）
  3) 每个 html 的 <img> 是否都能落到真实文件
  4) 四个 html 是否都带 charset（防乱码）
"""
import os, io, re, sys
from urllib.parse import unquote

ROOT = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/31_循环素数_物质波轨道'
OK = 0; BAD = 0; WARN = 0
def ok(m):  global OK;  OK += 1;  print('  [OK]  ' + m)
def bad(m): global BAD; BAD += 1; print('  [X ]  ' + m)
def wn(m):  global WARN; WARN += 1; print('  [ ! ] ' + m)

SKIP = ('_raw/', '_katex/', 'assets/', '_shots/')      # 下载来的原件不查内部链接

def pages():
    out = []
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            if not f.lower().endswith(('.html', '.htm')): continue
            p = os.path.join(d, f)
            rel = os.path.relpath(p, ROOT).replace('\\', '/')
            out.append((p, rel))
    return sorted(out, key=lambda x: x[1])

FILES = pages()
print('共 %d 个 html\n' % len(FILES))

LINK_RE = re.compile(r'(?:href|src)\s*=\s*"([^"]+)"', re.I)

for path, rel in FILES:
    inner = any(rel.startswith(s) for s in SKIP)
    s = io.open(path, encoding='utf-8', errors='replace').read()
    print('== %s  (%.1f KB)' % (rel, len(s.encode('utf-8')) / 1024))

    # charset
    if re.search(r'<meta[^>]+charset\s*=\s*["\']?utf-8', s[:2000], re.I):
        ok('charset=utf-8')
    else:
        bad('缺 charset=utf-8（会乱码）')

    if inner:
        print('  （原件/资源目录，跳过内链检查）')
        continue

    refs = LINK_RE.findall(s)
    mdviol, missing, external = [], [], 0
    for r in refs:
        r0 = r.strip()
        if not r0 or r0.startswith(('#', 'data:', 'javascript:', 'mailto:')):
            continue
        if r0.startswith(('http://', 'https://', '//')):
            external += 1
            continue
        tgt = unquote(r0.split('#')[0].split('?')[0])
        if not tgt: continue
        if tgt.lower().endswith('.md'):
            mdviol.append(r0); continue
        abs_t = os.path.normpath(os.path.join(os.path.dirname(path), tgt.replace('/', os.sep)))
        if not os.path.exists(abs_t):
            missing.append(r0)

    if mdviol:
        bad('有 %d 处 .md 当 href 目标（铁律 205）：%s' % (len(mdviol), mdviol[:4]))
    else:
        ok('无 .md 链接')

    if missing:
        bad('有 %d 个链接目标不存在：%s' % (len(missing), missing[:5]))
    else:
        ok('全部相对链接可达（共 %d 个引用，其中外链 %d）' % (len(refs), external))

    # 表达式体检：未闭合的 {{ }} / 明显模板残留
    for tok in ('{{', '}}', '%BACK%', '%KATEX%', '{backurl}', '{mdurl}'):
        if tok in s:
            bad('模板占位符残留：%s' % tok)
            break

print('\n--- 汇总 ---')
print('  通过 %d　失败 %d　警告 %d' % (OK, BAD, WARN))
sys.exit(1 if BAD else 0)
