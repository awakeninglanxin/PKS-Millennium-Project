# -*- coding: utf-8 -*-
"""patch_egg_syminfo_20261101.py —— 给「⇅ 上下等密」补一个真的状态行

背景（2026-11-01 实测发现）：JS 里三处都在写 `document.getElementById('symInfo')`，
但 **HTML 里从来没有这个元素** ⟹ 三条提示（"已按当前参数标定…"/"关闭中…"/新的"N 太小"）
全是空操作，老师永远看不到。这里补上元素 + 样式（:empty 自动隐藏，不占高度）。

改动两处（幂等）：
  ① CSS：`#symInfo`（有内容才显示）
  ② HTML：`#bar` 之后插 `<div id="symInfo"></div>`
"""
import hashlib
import os
import sys

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                    'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

CSS_OLD = """.spacer{flex:1}"""
CSS_NEW = """.spacer{flex:1}
/* 「⇅ 上下等密」的状态行：有内容才显示（:empty 隐藏），不占高度 */
#symInfo{padding:7px 12px 9px;background:var(--bg3);border-top:1px dashed var(--line);
  font-size:12px;line-height:1.65;color:var(--ink3);letter-spacing:.2px}
#symInfo:empty{display:none}
#symInfo b{color:var(--warm);font-weight:600}"""

HTML_OLD = """    <button id="tog" class="gh">⚙ 参数面板</button>
  </div>

  <div id="panel">"""
HTML_NEW = """    <button id="tog" class="gh">⚙ 参数面板</button>
  </div>
  <div id="symInfo"></div>

  <div id="panel">"""

REPS = [(CSS_OLD, CSS_NEW), (HTML_OLD, HTML_NEW)]


def main():
    dry = '--dry' in sys.argv
    b = open(PAGE, 'rb').read()
    t = b.decode('utf-8')
    print('原体量 %d B  LF %d  md5 %s' % (len(b), b.count(b'\n'), hashlib.md5(b).hexdigest()[:10]))
    if '<div id="symInfo">' in t:
        print('已改过，跳过')
        return 0
    for old, new in REPS:
        n = t.count(old)
        print('  锚点 %d  %s' % (n, old.strip().split('\n')[0][:50]))
        assert n == 1, '锚点数 != 1'
        t = t.replace(old, new)
    if dry:
        print('--dry：未写盘')
        return 0
    d = t.encode('utf-8')
    with open(PAGE, 'r+b') as f:
        f.seek(0)
        f.write(d)
        f.flush()
        f.truncate()
    b2 = open(PAGE, 'rb').read()
    s = b2.decode('utf-8')
    print('新体量 %d B  LF %d  md5 %s' % (len(b2), b2.count(b'\n'), hashlib.md5(b2).hexdigest()[:10]))
    print('  含 <div id="symInfo"> %d  含 #symInfo:empty %d'
          % (s.count('<div id="symInfo">'), s.count('#symInfo:empty')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
