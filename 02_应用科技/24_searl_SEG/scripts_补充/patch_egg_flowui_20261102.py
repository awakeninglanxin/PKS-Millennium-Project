# -*- coding: utf-8 -*-
"""蛋外鞘 v9.12：流向开关的 UI 收尾

1) 按钮顺序改成「反流 在前、严格逆时 在后」（基础开关在左）
2) 按钮文字缩短（原来「⇄ 反流 · 关（赤道聚 → 极区喷）」把一行占满），状态改由右侧读数显示
3) hint 补上严格逆时的**实测**逃逸时间（2.3/3.4/3.7/4.5/7.8/10.6 s）—— 让老师知道会看到什么
"""
import argparse, hashlib, re, sys

PAGE = ("D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/"
        "koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")
MARK = "<!-- flowui v9.12 -->"

NEW_PRESETS = (
    '        <div class="presets"><!-- flowui v9.12 -->'
    '<button class="gh" id="btnFlip" '
    'title="把整条混沌流的**输运方向**翻过来：正流是「赤道内聚 → 南北极喷射」，'
    '反流是「南北极吸聚入内核 → 赤道旋出」。做法是只反输运、保留软墙约束（v_flip = −v + 2·v_C），'
    '所以轨迹仍有界（实测 6 个种子跑 100 s，max|r| 7.1~7.3，不逃逸）。'
    '环向自转方向不变。可与右边「严格逆时」叠加。默认关。">⇄ 反流 · 关</button>'
    '<button class="gh" id="btnTimeRev" '
    'title="严格时间反演 t→−t：把速度**整体**取反（含软墙约束、含环向自转），等于让时间倒流。'
    '⚠ 本场是耗散的（div F&lt;0 才有吸引子），逆时后散度变号 ⟹ 吸引子变排斥子，粒子指数飞出去、'
    '轨迹被清空 —— 这是数学必然，不是页面出错。实测 6 个种子分别在 2.3 / 3.4 / 3.7 / 4.5 / 7.8 / 10.6 秒后 '
    '|r|&gt;1000 被清空。想看「倒流但仍有界」请只用左边那个 ⇄ 反流。">↺ 严格逆时 · 关</button></div>'
)

NEW_HINT = (
    '        <div class="hint" id="hFlip">关 = 原行为：赤道向内聚、南北极向外喷；'
    '开 = 反过来：粒子从南北两极被吸入、沿内壁下沉到赤道，再从赤道被旋出。'
    '<b>环向自转方向不跟着反</b>（只反径向/轴向输运），所以画面是「倒流但仍同一个转向」。<br>'
    '<b>两个开关可以叠加</b>：先反流、再整体逆时 ⟹ 输运取正、软墙取反（v_T − v_C），同样会逃逸。'
    '严格逆时（t→−t）是全场取反，耗散系统逆时必然发散 —— 实测 6 个种子在 <b>2.3 ~ 10.6 s</b> '
    '后 |r|&gt;1000 被清空，<b>这不是 bug，是吸引子变排斥子</b>。只想看有界的倒流，单开「⇄ 反流」即可。</div>'
)

JS_OLD = "    b1.textContent=R.flowRev?'⇄ 反流 · 开（极点吸 → 赤道出）'\n                            :'⇄ 反流 · 关（赤道聚 → 极区喷）';\n"
JS_NEW = "    b1.textContent=R.flowRev?'⇄ 反流 · 开':'⇄ 反流 · 关';\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', default=PAGE)
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    raw = open(a.file, 'rb').read()
    s = raw.decode('utf-8')
    print('输入 %d B  md5 %s' % (len(raw), hashlib.md5(raw).hexdigest()[:10]))
    if MARK in s:
        print('已是 v9.12，不动。')
        return 0

    # ① presets 块：从 btnFlip/btnTimeRev 所在的 div 整体替换（含顺序）
    m = re.search(r'        <div class="presets"><button class="gh" id="btn(?:Flip|TimeRev)".*?</button></div>\n',
                  s, re.S)
    assert m, '找不到流向按钮的 presets 块'
    assert 'btnFlip' in m.group(0) and 'btnTimeRev' in m.group(0), m.group(0)[:120]
    s = s[:m.start()] + NEW_PRESETS + '\n' + s[m.end():]
    print('  ✓ presets 块（反流在前、逆时在后）')

    # ② hint 块
    m2 = re.search(r'        <div class="hint" id="hFlip">.*?</div>\n', s, re.S)
    assert m2, '找不到 #hFlip'
    s = s[:m2.start()] + NEW_HINT + '\n' + s[m2.end():]
    print('  ✓ #hFlip 补实测逃逸时间')

    # ③ syncFlowUI 里的长文案 → 短文案
    c = s.count(JS_OLD)
    assert c == 1, 'JS 长文案命中 %d 次' % c
    s = s.replace(JS_OLD, JS_NEW)
    print('  ✓ syncFlowUI 文案缩短')

    out = s.encode('utf-8')
    assert b'\r\n' not in out, '出现 CRLF'
    print('输出 %d B  md5 %s' % (len(out), hashlib.md5(out).hexdigest()[:10]))
    if a.dry:
        print('--dry：未写盘'); return 0
    f = open(a.file, 'r+b'); f.seek(0); f.write(out); f.truncate(); f.close()
    print('已落盘')
    return 0


if __name__ == '__main__':
    sys.exit(main())
