# -*- coding: utf-8 -*-
"""自动把新页回填总览页（NB_PAGES / XKW / verify_links / e2e_hub），再跑三关。"""
import os, re, sys, json, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HUB = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(ROOT)))),
                   'harmonograph', '_总览页_dev')
PY = 'C:/Users/ThinkPad/.workbuddy/binaries/python/versions/3.13.12/python.exe'
HUB_URL = 'http://127.0.0.1:8793/%EF%BC%88%E6%80%BB%E5%85%A5%E5%8F%A3%EF%BC%89%E5%85%A8%E9%83%A8%E7%BD%91%E9%A1%B5%E6%80%BB%E8%A7%88.html'


def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)


def add(pid, spec, stats):
    bp = os.path.join(HUB, 'build_hub.py')
    s = rd(bp)
    if spec['file'] in s:
        print('HUB already has', spec['file'])
        return
    card = (
        '    dict(\n'
        '        zh=' + json.dumps(spec['zh'], ensure_ascii=False) + ', en=' + json.dumps(spec['en'], ensure_ascii=False) + ',\n'
        '        f=' + json.dumps(spec['file'], ensure_ascii=False) + ',\n'
        '        desc=' + json.dumps(spec.get('desc') or spec.get('tips') or spec.get('sub', ''), ensure_ascii=False) + ',\n'
        '        src=' + json.dumps(spec['nb'], ensure_ascii=False) + ', origin=' + json.dumps(spec.get('origin', '自建 nb · 瑟尔讲解系列'), ensure_ascii=False) + ',\n'
        '        tech=' + json.dumps(spec.get('tech', '纯 2D Canvas'), ensure_ascii=False) + ', '
        'check=' + json.dumps(stats['check'], ensure_ascii=False) + ',\n'
        '        arch=' + json.dumps(stats['arch'], ensure_ascii=False) + ', kind="交互",\n'
        '    ),\n'
    )
    # 插在 NB_PAGES 列表结尾（HG_PAGES 之前）
    idx = s.index('\n]\n\nHG_PAGES')
    s = s[:idx] + '\n' + card.rstrip('\n') + s[idx:]
    # XKW
    xkw = '    ' + json.dumps(spec['file'], ensure_ascii=False) + ': ' + json.dumps(spec['keys'], ensure_ascii=False) + ',\n'
    ix = s.index('\n}', s.index('XKW = {'))
    s = s[:ix] + '\n' + xkw.rstrip('\n') + s[ix:]
    wr(bp, s)

    # verify_links 卡片数
    vp = os.path.join(HUB, 'verify_links.py')
    v = rd(vp)
    m = re.search(r'(\d+) nb 网页版 \+ 2 harmonograph \+ 2 pintograph \+ 3 延伸 = (\d+)', v)
    if m:
        n0, total = int(m.group(1)), int(m.group(2))
        v = v.replace('%d nb 网页版 + 2 harmonograph + 2 pintograph + 3 延伸 = %d' % (n0, total),
                      '%d nb 网页版 + 2 harmonograph + 2 pintograph + 3 延伸 = %d' % (n0 + 1, total + 1))
        v = v.replace('("卡片数 = %d", s.count("class=\\"card\\"") == %d)' % (total, total),
                      '("卡片数 = %d", s.count("class=\\"card\\"") == %d)' % (total + 1, total + 1))
        wr(vp, v)

    # e2e_hub
    ep = os.path.join(HUB, 'e2e_hub.js')
    e = rd(ep)
    e = e.replace("  '浑天仪探索器', '按住',", "  " + json.dumps(spec['title'], ensure_ascii=False) + ",\n  '浑天仪探索器', '按住',", 1)
    m = re.search(r"'nb 网页版 → (\d+) 张 / 1 组', await evalJs\(countVisible\) === (\d+)", e)
    if m:
        n = int(m.group(1)) + 1
        e = re.sub(r"'nb 网页版 → \d+ 张 / 1 组', await evalJs\(countVisible\) === \d+",
                   "'nb 网页版 → %d 张 / 1 组', await evalJs(countVisible) === %d" % (n, n), e, count=1)
    m = re.search(r"'可交互 → (\d+) 张', await evalJs\(countVisible\) === (\d+)", e)
    if m:
        n = int(m.group(1)) + 1
        e = re.sub(r"'可交互 → \d+ 张', await evalJs\(countVisible\) === \d+",
                   "'可交互 → %d 张', await evalJs(countVisible) === %d" % (n, n), e, count=1)
    used = set(re.findall(r"搜「([^」]+)」", e))
    kw = next((k for k in spec['keys'].split() if k not in used and len(k) >= 2), spec['zh'][:3])
    ins = "  ok('搜「" + kw + "」→ 1 张（" + spec['zh'] + "）', await search('" + kw + "') === 1, (await search('" + kw + "')) + ' 张');\n"
    e = e.replace("  ok('搜「zzzz」→ 0 张'", ins + "  ok('搜「zzzz」→ 0 张'", 1)
    wr(ep, e)


def gates():
    for cmd in [
        [PY, os.path.join(HUB, 'build_hub.py')],
        [PY, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sync_e2e_counts.py')],
        [PY, os.path.join(HUB, 'verify_links.py')],
        ['node', os.path.join(HUB, 'e2e_hub.js'), '9361', HUB_URL],
    ]:
        r = subprocess.run(cmd, cwd=HUB, capture_output=True, text=True, encoding='utf-8', errors='replace')
        print('GATE', os.path.basename(cmd[1]), 'rc=', r.returncode)
        print((r.stdout + r.stderr).strip()[-600:])
        if r.returncode:
            raise RuntimeError('hub gate failed: ' + os.path.basename(cmd[1]))


if __name__ == '__main__':
    pid = sys.argv[1]
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pages', pid)
    spec = json.load(open(os.path.join(d, 'spec.json'), encoding='utf-8'))
    stats = json.load(open(os.path.join(d, 'stats.json'), encoding='utf-8'))
    add(pid, spec, stats)
    gates()
