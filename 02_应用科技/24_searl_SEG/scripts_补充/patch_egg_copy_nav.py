# -*- coding: utf-8 -*-
"""
patch_egg_copy_nav.py
把「黄金极限蛋外鞘」副本的 4 条关联站点链接，从「本地 _关联站点 镜像 / 仓库 ../ 同层」
改成「与副本同目录」——因为副本被放在 02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/，
原来的两套相对位置都不再成立。

只动 4 个 <a class="nl"> 的 href 与 data-gh，共 8 处；每处先量再写，幂等。

用法：
  py -3.12 scripts_补充/patch_egg_copy_nav.py --dry
  py -3.12 scripts_补充/patch_egg_copy_nav.py
"""
import io, os, sys, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TARGET = os.path.join(ROOT, 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

PAIRS = [
    # (旧片段, 新片段)
    ('href="_关联站点/Anu七级螺旋/aizawa.html" data-gh="../aizawa.html"',
     'href="aizawa.html" data-gh="aizawa.html"'),
    ('href="_关联站点/Anu七级螺旋/AAA_Anu七级螺旋主界面.html" data-gh="../AAA_Anu七级螺旋主界面.html"',
     'href="AAA_Anu七级螺旋主界面.html" data-gh="AAA_Anu七级螺旋主界面.html"'),
    ('href="_关联站点/时空弯曲/index.html" data-gh="../../../../02_应用科技/时空弯曲不同模型表达/index.html"',
     'href="../时空弯曲不同模型表达/index.html" data-gh="../时空弯曲不同模型表达/index.html"'),
    ('href="_关联站点/Anu七级螺旋/AAA_Milnor28主界面.html" data-gh="../AAA_Milnor28主界面.html"',
     'href="AAA_Milnor28主界面.html" data-gh="AAA_Milnor28主界面.html"'),
]


def main():
    with open(TARGET, 'rb') as f:
        raw = f.read()
    s = raw.decode('utf-8')
    dry = '--dry' in sys.argv

    plan = []
    for old, new in PAIRS:
        n_old = s.count(old)
        n_new = s.count(new)
        if n_old == 0 and n_new == 1:
            plan.append(('已改过', old, new))
            continue
        assert n_old == 1, '锚点计数 %d ≠ 1：%s' % (n_old, old[:60])
        plan.append(('待改', old, new))

    todo = [p for p in plan if p[0] == '待改']
    print('待改 %d 处 / 共 %d 条' % (len(todo), len(PAIRS)))
    if not todo:
        print('无需改动（幂等）。%d B md5=%s' % (len(raw), hashlib.md5(raw).hexdigest()[:10]))
        return
    if dry:
        for _, old, new in todo:
            print('  - %s\n    + %s' % (old, new))
        return

    for _, old, new in todo:
        s = s.replace(old, new)
    data = s.encode('utf-8')
    # 注意：只能用「字节长度」算增量。new 里把「时空弯曲不同模型表达」写了两遍、
    # 老串里只一遍，按字符数算会差 20 字节，踩过一次。
    delta = sum(len(o.encode('utf-8')) - len(n.encode('utf-8')) for _, o, n in todo)
    assert len(data) == len(raw) - delta, '长度变化不符：期望 %d 实得 %d' % (len(raw) - delta, len(data))
    with open(TARGET, 'r+b') as f:
        f.seek(0)
        f.write(data)
        f.truncate()
    with open(TARGET, 'rb') as f:
        chk = f.read()
    print('写入完成：%d B（原 %d）LF=%d CR=%d md5=%s'
          % (len(chk), len(raw), chk.count(b'\n'), chk.count(b'\r'),
             hashlib.md5(chk).hexdigest()[:10]))


if __name__ == '__main__':
    main()
