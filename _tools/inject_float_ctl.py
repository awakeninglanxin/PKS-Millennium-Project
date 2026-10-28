# -*- coding: utf-8 -*-
"""
把 _fx/float_ctl.css + _fx/float_ctl.js 内联进指定 HTML（幂等：重复跑只替换，不叠加）。
用法：
    python _tools/inject_float_ctl.py <file1.html> [file2.html ...]
    python _tools/inject_float_ctl.py --list list.txt
备份：同名 .bak_fx_YYYYMMDD_HHMM（只在首次注入时生成）。
"""
import io, os, sys, shutil, datetime, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CSS = os.path.join(ROOT, '_fx', 'float_ctl.css')
JS = os.path.join(ROOT, '_fx', 'float_ctl.js')

MC0 = '<!--FXCTL:CSS-->'
MC1 = '<!--/FXCTL:CSS-->'
MJ0 = '<!--FXCTL:JS-->'
MJ1 = '<!--/FXCTL:JS-->'


def read(p):
    return io.open(p, encoding='utf-8').read()


def inject(path, css, js, backup=True):
    s = read(path)
    if 'charset' not in s[:600].lower():
        pass
    if '<head' not in s or '</head>' not in s:
        return 'skip:no-head'
    if '</body>' not in s:
        return 'skip:no-body'

    css_block = MC0 + '<style id="fxctl-css">\n' + css + '\n</style>' + MC1
    js_block = MJ0 + '<script id="fxctl-js">\n' + js + '\n</script>' + MJ1

    had = (MC0 in s) and (MJ0 in s)
    if not had and backup:
        stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M')
        bak = path + '.bak_fx_' + stamp
        if not os.path.exists(bak):
            shutil.copy2(path, bak)

    if MC0 in s:
        s = re.sub(re.escape(MC0) + r'.*?' + re.escape(MC1), lambda m: css_block, s, flags=re.S)
    else:
        s = s.replace('</head>', css_block + '\n</head>', 1)

    if MJ0 in s:
        s = re.sub(re.escape(MJ0) + r'.*?' + re.escape(MJ1), lambda m: js_block, s, flags=re.S)
    else:
        s = s.replace('</body>', js_block + '\n</body>', 1)

    io.open(path, 'w', encoding='utf-8').write(s)
    return 'ok' if not had else 'updated'


def main():
    args = sys.argv[1:]
    if not args:
        print('usage: inject_float_ctl.py <html...> | --list list.txt'); return
    if args[0] == '--list':
        files = [l.strip() for l in io.open(args[1], encoding='utf-8') if l.strip()]
    else:
        files = args
    css, js = read(CSS), read(JS)
    for f in files:
        if not os.path.exists(f):
            print('MISS', f); continue
        print(inject(f, css, js).ljust(9), os.path.basename(f))


if __name__ == '__main__':
    main()
