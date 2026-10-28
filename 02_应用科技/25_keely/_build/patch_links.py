# -*- coding: utf-8 -*-
"""
patch_links.py —— 把各页面里指向 .md 的链接改指同名 .html 阅读页

为什么：浏览器直开 .md 会拿到不带 charset 的 text/markdown ⇒ 中文整片乱码、
Markdown 也不渲染，看着就是"链接失效"。阅读页已由 md2html.py 编译好，
这里只做指向切换（.md 原件保留，阅读页右上角有「⬇ .md 源文件」可下载）。

用法：python _build/patch_links.py [--dry-run]
"""
import io
import os
import re
import sys
import shutil
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 需要改指向的 md → 其同名 html 必须已存在
MDS = [
    '勾股通项_任意直角三角形',
    '白银比四次方_数学证明',
    '四面体_文档与模型实测记录',
    '四面体_知识要点卡片',
    '宇宙魔方_笔记01_宇宙之心',
    '宇宙魔方_笔记02_宇宙DNA',
    '宇宙魔方_笔记03_规矩与洛书',
]

HOSTS = [
    'AAA四面体_主界面.html',
    'AAA_总入口_几何演示.html',
    'AAA勾股弦外之音_演示.html',
    '视频②_宇宙之心_一阶宇宙魔方.html',
    '视频③_宇宙DNA_二阶共振与三阶生命矩阵.html',
    '视频④_规矩河图洛书_高阶宇宙魔方.html',
]


def main(argv):
    dry = '--dry-run' in argv
    missing = [m for m in MDS if not os.path.exists(os.path.join(ROOT, m + '.html'))]
    if missing:
        print('✗ 以下阅读页还没编译：' + '、'.join(missing))
        print('  先跑 python _build/md2html.py')
        return 1

    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    bdir = os.path.join(ROOT, '_bak')
    os.makedirs(bdir, exist_ok=True)

    total = 0
    for host in HOSTS:
        p = os.path.join(ROOT, host)
        if not os.path.exists(p):
            print('  ✗ 缺文件 %s' % host)
            continue
        raw = io.open(p, 'rb').read()
        t = raw.decode('utf-8')
        n = 0
        for m in MDS:
            a = 'href="%s.md"' % m
            b = 'href="%s.html"' % m
            k = t.count(a)
            n += k
            t = t.replace(a, b)
        if not n:
            print('  · %-42s 无需改动' % host)
            continue
        print('  %s %-42s 改 %d 处' % ('→' if not dry else '(dry)', host, n))
        total += n
        if dry:
            continue
        shutil.copyfile(p, os.path.join(bdir, '%s.%s.html' % (os.path.splitext(host)[0], stamp)))
        with io.open(p, 'w', encoding='utf-8', newline='\r\n') as f:
            f.write(t)
        raw2 = io.open(p, 'rb').read()
        assert raw2[:3] != b'\xef\xbb\xbf', 'BOM 混进 %s' % host
        assert raw2.count(b'\n') == raw2.count(b'\r\n'), '%s 换行被破坏' % host

    print('\n合计改 %d 处%s' % (total, '' if not dry else '（dry-run，未落盘）'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
