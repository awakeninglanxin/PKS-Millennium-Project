# -*- coding: utf-8 -*-
"""
把《175 / 176 弦图判据》里那条「1680 = 4·勾·股」的认知，织入所有提到 1680 的理论页。

设计三条铁律：
  1. 幂等：靠 data-x1680-pell="1" 标记，重跑直接跳过；
  2. 逐文件 EOL 检测 —— 这些页 CRLF / LF 混杂，写死一个必坏一页；
  3. 相对链接前缀逐文件给 —— 两个目录到 四面体/ 的深度不同。

用法：py -3.12 weave_1680_pell_20261101.py --dry
      py -3.12 weave_1680_pell_20261101.py
"""
import sys, os, re

DRY = '--dry' in sys.argv
MARK = 'data-x1680-pell="1"'

BLOCK = '''<aside {MARK} style="margin:30px 0 12px;padding:16px 18px;border:1px solid #d9d2f5;border-left:5px solid #6b5bd2;border-radius:8px;background:#f8f6ff;color:#1f2430;font-size:13.5px;line-height:1.78;">
  <div style="font-weight:700;color:#4a3f9e;font-size:14.5px;margin-bottom:9px;">附 · 1680 的另一条来路：4·勾·股（Pell 家族第 2 行 20 : 21 : 29）</div>
  <p style="margin:0 0 9px;color:#1f2430;"><span style="font-family:'Cascadia Mono',Consolas,monospace;background:#ece8ff;padding:1px 5px;border-radius:4px;color:#2a2350;">(勾+股)² − (股−勾)² = 4·勾·股</span> 是 <b>恒等式</b>：展开后两个平方项互相抵消，只剩交叉项。<br>所以「外方 − 内方 这一列恒等于 4·勾·股」<b>不是新算出来的量</b>，它只是同一条式子的第三种读法（另两种：= 2 × 天元数；= 外方 ÷ 内方 那一列减 1）。问「为什么这一列恒等于 4·勾·股」，答案就是这一行代数，不含别的。</p>
  <p style="margin:0 0 9px;color:#1f2430;">唯一整值撞上的一格是 Pell 第 2 行：<b>4 × 20 × 21 = 1680</b>。反查也闭合 —— 4·勾·股 = 1680 ⟹ 勾·股 = 420，而 420 的 12 对因数里只有 <b>20 × 21</b> 是两个连续整数，正好对上这张表的前提「股 − 勾 = 1」，所以它只能落在这一行，不可能落在别的行。</p>
  <p style="margin:0 0 9px;color:#1f2430;"><b>主张（2026-11-01）：这就是「2D 空间约束 3D 空间」的涌现自然锁相</b> —— 二维弦图的整数约束，把三维螺旋的整数匝数锁在 1680。本页采录这一读法，但把它标成 <b style="color:#a33;">【锁相候选 · 待判】</b>，不升【同构】：</p>
  <p style="margin:0 0 6px;color:#1f2430;"><b style="color:#1d6b3a;">支持</b>　① 六行 Pell 表里唯一命中，且反查闭合（正着能算出 1680，反着只能解回 20 : 21 : 29）；② 闭合相位的量子化本来就要求匝数取整数 —— 整数是两侧共同的硬约束，「锁相」在机制上不是空话；③ 两侧都是同余意义下的整数约束产物，不是连续量的巧合。</p>
  <p style="margin:0 0 9px;color:#1f2430;"><b style="color:#a33;">不足</b>　缺一条从 (勾,股) 到匝数 N 的<b>生成式</b>，两侧目前只有「数值相等」，中间没有推导链。而且 1680 = 2⁴·3·5·7 是<b>高合成数</b>（40 个因数，能被 1–7 全整除），4·勾·股 撞上它并不稀奇 —— 真正的约束来自「表只有六行、只中一次」，这是<b>弱证据而不是零证据</b>。</p>
  <p style="margin:0;color:#555b6e;font-size:12.6px;">升级门槛（可反驳）：给出 N = f(勾,股) 且它能预测<b>另一组</b>独立计数（如细旋 175 / 粗旋 176）⟹ 升【同构】；给不出 ⟹ 退回【巧合候选】。<br>出处：<a href="{P}勾股通项_任意直角三角形.html#h22a" style="color:#4a3f9e;">勾股通项 · §9.5 外方 − 内方</a> · <a href="{P}AAA_175与176_弦图判据.html" style="color:#4a3f9e;">175 / 176 弦图判据</a>（那边的三条口径与本块一致：数值相等 ≠ 同源；1680 ÷ 10 = 168 只是除法；不得反推「Pell 家族 = Anu 结构」）。</p>
</aside>
'''

ROOT = r'D:\AAA我的文件'
ANU = os.path.join(ROOT, 'anu与milnor7维流形')
SEG = os.path.join(ROOT, 'PKS_千禧难题_GitHub版', '02_应用科技', '24_searl_SEG', 'koilon本体_蛋外鞘与anu')
P_ANU = '../PKS_千禧难题_GitHub版/02_应用科技/四面体/'
P_SEG = '../../四面体/'

TARGETS = [
    (os.path.join(ANU, 'AAA_1680_匝数相位频率_三重身份与尺寸自洽检验.html'), P_ANU, 'block'),
    (os.path.join(ANU, 'AAA_Anu七级螺旋主界面.html'), P_ANU, 'line'),
    (os.path.join(ANU, 'AAA_Anu尺度阶梯_四种主张差24个数量级.html'), P_ANU, 'block'),
    (os.path.join(ANU, 'AAA_Leadbeater证据链.html'), P_ANU, 'block'),
    (os.path.join(ANU, 'AAA_φ1680与X1750_同一个1680吗.html'), P_ANU, 'block'),
    (os.path.join(ANU, 'AAA_七重对称_几何闭合与七元环超导.html'), P_ANU, 'block'),
    (os.path.join(SEG, 'AAA_1680_匝数相位频率_三重身份与尺寸自洽检验.html'), P_SEG, 'block'),
    (os.path.join(SEG, 'AAA_Anu七级螺旋主界面.html'), P_SEG, 'line'),
    (os.path.join(SEG, 'AAA_Leadbeater证据链.html'), P_SEG, 'block'),
]

# 插入位置：从第一次出现 1680 的地方往后，找**第一个正文里的标题**（h2 / section），插在它之前。
# 这样这条附录就落在「引言刚讲完 1680、正文还没展开」的位置，而不是塞进浮层参数面板或 <header> 里。
REGIONS = ['nav', 'header', 'aside', 'footer']
HEAD_RE = re.compile(r'<(h2|section)(?=[\s>])', re.I)


def _inside_region(s, i):
    """i 处是否落在 nav/header/aside/footer 内部（按最近的同名开关判）。"""
    for tag in REGIONS:
        o = s.rfind('<' + tag, 0, i)
        if o < 0:
            continue
        c = s.rfind('</' + tag + '>', 0, i)
        if o > c:
            return tag
    return None


def pick_insert_point(s):
    i = s.find('1680')
    if i < 0:
        return None
    for m in HEAD_RE.finditer(s, i):
        if _inside_region(s, m.start()) is None:
            return m.start()
    j = s.rfind('</body>')
    return j if j > 0 else None


LINE = '''<p {MARK} style="margin:16px 0 0;padding:10px 12px;border-left:4px solid #6b5bd2;border-radius:6px;background:#f8f6ff;color:#1f2430;font-size:12.8px;line-height:1.74;"><b style="color:#4a3f9e;">1680 的另一条来路</b>：Pell 家族第 2 行 <code>20 : 21 : 29</code> 的 <code>(勾+股)² − (股−勾)² = 4·勾·股 = 1680</code>，正好等于本页十丝的总匝数。<br>但 4·勾·股 是<b>恒等式</b>（展开后平方项抵消，不是新量），两侧只有「数值相等」、没有推导链 ⟹ 记为<b style="color:#a33;">【锁相候选 · 待判】</b>。见 <a href="{P}勾股通项_任意直角三角形.html#h22a" style="color:#4a3f9e;">§9.5 外方 − 内方</a> · <a href="{P}AAA_175与176_弦图判据.html" style="color:#4a3f9e;">175 / 176 判据</a>。</p>
'''

def pick_line_point(s):
    """全屏 canvas 应用页：塞进左侧参数面板的末尾（面板折叠时不影响舞台布局）。"""
    st = s.find('<section class="stage">')
    if st < 0:
        return pick_insert_point(s)
    j = s.rfind('</aside>', 0, st)
    return j if j > 0 else st

def run():
    ok = 0
    for path, prefix, mode in TARGETS:
        name = os.path.basename(path)
        if not os.path.exists(path):
            print('  [缺] %s' % path)
            continue
        raw = open(path, 'rb').read()
        s = raw.decode('utf-8')
        eol = '\r\n' if raw.count(b'\r\n') > raw.count(b'\n') / 2 else '\n'
        if MARK in s:
            print('  [跳过·已有] %s' % name)
            continue
        pos = pick_line_point(s) if mode == 'line' else pick_insert_point(s)
        if pos is None:
            print('  [无插入点] %s' % name)
            continue
        tpl = LINE if mode == 'line' else BLOCK
        block = tpl.replace('{MARK}', MARK).replace('{P}', prefix)
        if eol == '\r\n':
            block = block.replace('\n', '\r\n')
        # 插入点后补一个换行，保持块级结构
        new = s[:pos] + eol + block + s[pos:]
        data = new.encode('utf-8')
        # 行尾守恒校验：新增的 \r\n 数应等于插入文本里的行数
        d_crlf = data.count(b'\r\n') - raw.count(b'\r\n')
        expect = (block.count('\r\n') + 1) if eol == '\r\n' else 0   # +1 = 插入块前补的那个换行
        assert d_crlf == expect, (name, d_crlf, expect)
        print('  [%s] %-40s %-5s +%d B  @%d  eol=%s' % ('dry' if DRY else '写', name, mode,
              len(data) - len(raw), pos, 'CRLF' if eol == '\r\n' else 'LF'))
        if not DRY:
            open(path, 'wb').write(data)
        ok += 1
    print('--- 处理 %d 个文件 ---' % ok)


if __name__ == '__main__':
    run()
