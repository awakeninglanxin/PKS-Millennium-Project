# -*- coding: utf-8 -*-
"""把「音阶乘法闭合探索器」三处片段插入 09 号页面。
   策略：整文件按 LF 处理 -> 精确锚点替换（每处必须唯一）-> 统一回写 CRLF。"""
import io, os, sys, shutil, time

D   = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/25_keely'
F   = os.path.join(D, '09_Dynasphere振动几何_康普顿波长与超导交互详解.html')
INS = os.path.join(D, '_ins')

def rd(p):
    with io.open(p, 'r', encoding='utf-8') as f:
        return f.read()

s = rd(F).replace('\r\n', '\n')
if '\r' in s:
    print('FAIL 文件里有裸 CR，先别动'); sys.exit(1)

panel = rd(os.path.join(INS, 'panel.html')).replace('\r\n', '\n').strip('\n')
card  = rd(os.path.join(INS, 'card.html')).replace('\r\n', '\n').strip('\n')
js    = rd(os.path.join(INS, 'js.js')).replace('\r\n', '\n').strip('\n')

def rep(txt, old, new, tag):
    n = txt.count(old)
    if n != 1:
        print('FAIL', tag, '锚点出现', n, '次'); sys.exit(1)
    print('OK  ', tag)
    return txt.replace(old, new)

# 备份
bak = F + '.bak_dyn09_' + time.strftime('%Y%m%d_%H%M%S')
shutil.copy2(F, bak)
print('备份 ->', os.path.basename(bak))

# ① 浮窗控件：插在 ③ pintograph 分组之前
A1 = '    <div class="grp-t">\u2462 pintograph \u97f3\u8ff9\u56fe\uff08m=7\uff09</div>'
s = rep(s, A1, panel + '\n' + A1, 'panel')

# ② 图 3a 卡片 + 穷举卡片：插在图 3b 的 .viz 之前
A2 = '<div class="viz">\n  <div class="vt">\u56fe 3b \u00b7 \u4e03\u97f3\u7684 pintograph'
s = rep(s, A2, card + '\n\n' + A2, 'card')

# ③ JS 模块：插在 initHarsh 之前
A3 = 'function initHarsh(){'
s = rep(s, A3, js + '\n' + A3, 'js')

# ④ 初始化调用（★ 放在最后：本模块若抛错也不会连累 initPinto/initEar/initDyn 等）
A4 = 'initEnergy();'
s = rep(s, A4, 'initEnergy();\ninitScale();', 'init')

# ⑤ §3 结论补一句
A5 = ('        \u518d\u4e58\u4e00\u4e2a 16/15 \u56de\u5230\u9ad8\u516b\u5ea6 = <b>2.000000</b>'
      '\uff08\u7cbe\u786e\uff09\u2014\u2014 \u8fd9\u662f\u97f3\u9636\u7684\u9996\u5c3e\u95ed\u5408\u6052\u7b49\u5f0f\u3002</li>')
B5 = ('        \u518d\u4e58\u4e00\u4e2a 16/15 \u56de\u5230\u9ad8\u516b\u5ea6 = <b>2.000000</b>'
      '\uff08\u7cbe\u786e\uff09\u2014\u2014 \u8fd9\u662f\u97f3\u9636\u7684\u9996\u5c3e\u95ed\u5408\u6052\u7b49\u5f0f\u3002\n'
      '        <b>\u800c\u4e14\u8fd9\u4e0d\u662f\u552f\u4e00\u89e3</b>\uff1a\u89c1\u4e0b\u9762 <b>\u56fe 3a</b>\uff0c'
      '\u53ea\u8981\u4e03\u4e2a\u6bd4\u7684\u201c\u7d20\u6570\u8ba1\u6570\u201d\u6ee1\u8db3 \u03a33 = \u03a35 = 0\uff0c'
      '\u65e0\u8bba\u600e\u4e48\u6392\u5217\u90fd\u7cbe\u786e\u95ed\u5408 \u2014\u2014 \u4ec5\u7528 {9/8, 10/9, 16/15} '
      '\u5c31\u6709 <b>210 \u79cd</b>\uff0c\u4e03\u79cd\u6559\u4f1a\u8c03\u5f0f\u5168\u5728\u5176\u4e2d\u3002</li>')
s = rep(s, A5, B5, 'goodbox')

# ⑥ 页面 CSS：图 3a 探索器在浮窗里的两列网格
CSS = """  /* 图 3a 音阶闭合探索器：浮窗里的七步编辑网格（两列，紧凑） */
  #scSteps{display:grid;grid-template-columns:repeat(2,1fr);gap:4px;margin-top:5px}
  #scSteps .u{border:1px solid var(--line);border-radius:6px;background:var(--bg-soft);
    padding:3px 5px;text-align:center;min-width:0}
  #scSteps .u .nm{font-size:10px;color:var(--ink-3);line-height:1.3}
  #scSteps .u .rt{font-family:var(--mono);font-size:9.5px;color:var(--ink-3)}
  #scSteps select{max-width:100%;box-sizing:border-box;display:block;margin:1px auto}"""
A6 = ('  .tick{display:inline-block;width:9px;height:9px;border-radius:50%;'
      'margin-right:5px;vertical-align:baseline}')
s = rep(s, A6, A6 + '\n' + CSS, 'css')

out = s.replace('\n', '\r\n')
with io.open(F, 'w', encoding='utf-8', newline='') as f:
    f.write(out)

# 回读校验
b = open(F, 'rb').read()
t = b.decode('utf-8')
print('--- 落盘 ---')
print('bytes', len(b), 'codepoints', len(t))
print('CRLF', b.count(b'\r\n'), 'LF', b.count(b'\n'), '裸LF', b.count(b'\n') - b.count(b'\r\n'))
print('canvas', t.count('<canvas'))
print('cvScale', t.count('id="cvScale"'), 'initScale()调用', t.count('\ninitScale();'))
print('scSteps', t.count('id="scSteps"'), 'scN', t.count('id="scN"'))
