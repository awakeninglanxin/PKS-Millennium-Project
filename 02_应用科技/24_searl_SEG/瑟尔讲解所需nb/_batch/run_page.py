# -*- coding: utf-8 -*-
"""单页全流程：构建 → 桩测 → 真机在线对拍 → 实拍 → GIF+独立解码 → Hub 三关"""
import os, sys, json, subprocess, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH = os.path.join(ROOT, '_batch')
PY = 'C:/Users/ThinkPad/.workbuddy/binaries/python/versions/3.13.12/python.exe'
NODE = 'node'


def run(cmd, cwd, label, check=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = (r.stdout + r.stderr).strip()
    print('[%s] rc=%d  %s' % (label, r.returncode, out.splitlines()[-1][:160] if out else ''))
    if check and r.returncode:
        print(out[-2500:])
        raise RuntimeError(label + ' failed')
    return out


def main():
    pid = sys.argv[1]
    skip_hub = '--no-hub' in sys.argv
    d = os.path.join(BATCH, 'pages', pid)
    spec = json.load(open(os.path.join(d, 'spec.json'), encoding='utf-8'))
    run([PY, os.path.join(BATCH, 'build_page.py'), pid], ROOT, 'BUILD')
    o = run([NODE, os.path.join(d, 'stub_test.js')], d, 'STUB')
    import re
    m = re.search(r'通过 (\d+) 项，失败 (\d+) 项', o)
    if not m or int(m.group(2)) != 0:
        raise RuntimeError('stub failed')

    has_expect = os.path.exists(os.path.join(d, 'expect.json'))
    n_live = 0
    if has_expect:
        o = run([NODE, os.path.join(BATCH, 'live_check.js'), '9361', spec['file'],
                 os.path.join(d, 'verify_core.js')], d, 'LIVE')
        m = re.search(r'通过 (\d+) 项，失败 (\d+) 项', o)
        if not m or int(m.group(2)) != 0:
            raise RuntimeError('live failed')
        n_live = int(m.group(1))

    run([NODE, os.path.join(d, '_p_shot.js'), '9361'], d, 'SHOT')
    run([NODE, os.path.join(d, 'gif_archive.js'), '9361'], d, 'GIF')
    n_gif = len([f for f in os.listdir(os.path.join(d, '动态图归档')) if f.endswith('.gif')])
    shutil.copyfile(os.path.join(BATCH, 'check_gif.py') if os.path.exists(os.path.join(BATCH, 'check_gif.py'))
                    else os.path.join(ROOT, '_cc_web_dev', 'check_gif.py'),
                    os.path.join(d, 'check_gif.py'))
    o = run([PY, os.path.join(d, 'check_gif.py'), '动态图归档'], d, 'GIF_DECODE')
    if 'FAIL' in o:
        raise RuntimeError('gif decode failed')

    stats = {
        'check': '%d 桩测 + %d 在线对拍 = %d 项' % (int(m.group(1)) if False else 0, n_live, 0),
        'arch': '%d 张 900×600 · 30 帧 GIF' % n_gif,
    }
    # 从 stub 输出取真实桩测数
    o2 = run([NODE, os.path.join(d, 'stub_test.js')], d, 'STUB_COUNT')
    n_stub = int(re.search(r'通过 (\d+) 项', o2).group(1))
    stats['check'] = '%d 桩测 + %d 在线对拍 = %d 项' % (n_stub, n_live, n_stub + n_live)
    json.dump(stats, open(os.path.join(d, 'stats.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if not skip_hub:
        run([PY, os.path.join(BATCH, 'hub_add.py'), pid], BATCH, 'HUB')
    print('PAGE DONE:', pid, stats)


if __name__ == '__main__':
    main()
