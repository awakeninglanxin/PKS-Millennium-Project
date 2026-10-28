# -*- coding: utf-8 -*-
"""中文健全性扫描：查叠字异常 / 关键术语缺失 / 替换字符"""
import io, re, sys, os

BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = {
    'IGV': 'IGV飞碟_三环启动与月球航线.html',
    'SEG': 'SEG充磁三明治_三种磁场仿真.html',
}

# 允许的叠字（正常中文叠词/术语）
ALLOW = set('人个天年月日时分秒点条种样次方些多大小高低长短多少好慢快轻重明暗黑白'
            '渐层叠圈环片块段组层散星星点点滴答啰嗦婆娑蜿蜒曲曲折折往往常常渐渐'
            '各个种种样样件件条条处处时时面面层层叠叠滔滔滚滚纷纷徐徐缓缓轻轻'
            '重重深深浅浅密密稀稀虚虚实实真真假假是是非非进进出出上上下下'
            '左右右前前后后里里外外横横竖竖斜斜正正反反顺顺逆逆')
DOUBLE_OK = set(ALLOW)

KEY_TERMS = [
    '陀螺', '抽打', '电磁锤', '液压顶杆', '滚筒', '柱塞', 'flight cell',
    '方位角', '折线', 'Z 字', '无线电', '液压', '幻方',
]

for tag, fn in PAGES.items():
    p = os.path.join(BASE, fn)
    t = io.open(p, encoding='utf-8').read()
    print('=' * 72)
    print(tag, fn, 'chars=%d' % len(t))

    # 1) 替换字符
    print('  U+FFFD =', t.count('\ufffd'))

    # 2) 叠字扫描（同字连出 2 次）
    hits = []
    for m in re.finditer(r'([\u4e00-\u9fff])\1', t):
        ch = m.group(1)
        if ch in DOUBLE_OK:
            continue
        a = max(0, m.start() - 22)
        b = min(len(t), m.end() + 22)
        hits.append((m.start(), ch, t[a:b].replace('\n', ' ')))
    print('  可疑叠字 x%d' % len(hits))
    for off, ch, ctx in hits[60:]:
        print('    @%-7d [%s] %s' % (off, ch, ctx))

    # 3) 关键术语
    print('  术语:', ' '.join('%s=%d' % (k, t.count(k)) for k in KEY_TERMS))

    # 4) 半角标点混入中文（粗筛）
    bad = len(re.findall(r'[\u4e00-\u9fff][,;:!?]\s', t))
    print('  中文后半角标点 =', bad)
