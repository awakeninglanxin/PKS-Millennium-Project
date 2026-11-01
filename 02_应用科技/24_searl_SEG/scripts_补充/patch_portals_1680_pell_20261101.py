# -*- coding: utf-8 -*-
"""
三个入口页：把「1680 = 4·勾·股（Pell 第 2 行 20:21:29）」这一条补进合适位置。

三页 EOL 不一致（总入口 LF、演讲/双门 CRLF）⟹ 逐文件检测，不写死。
幂等：目标文件里已有「4·勾·股」就跳过。

用法：py -3.12 patch_portals_1680_pell_20261101.py --dry
"""
import sys, os

DRY = '--dry' in sys.argv
ROOT = r'D:\AAA我的文件'

TRI = 'PKS_千禧难题_GitHub版/02_应用科技/四面体/'

JOBS = [
    # ① 总入口（LF）：④ 组「本组四页签」深链行，Ⅺ 那一句后面补
    (os.path.join(ROOT, 'AAA_跨界总入口_总网页.html'),
     'Ⅺ 1680 三重身份</a>（匝数 / 1680 MeV / 4×10²³ Hz 的尺寸反查裁决）。',
     'Ⅺ 1680 三重身份</a>（匝数 / 1680 MeV / 4×10²³ Hz 的尺寸反查裁决）。'
     '<b>页末另有新节〈4·勾·股 算不算第四重身份〉</b>：Pell 家族第 2 行 <code>20 : 21 : 29</code> 的 '
     '<code>(勾+股)² − (股−勾)² = 4·20·21 = 1680</code> 与十丝总匝数同值；'
     '因 4·勾·股 是<b>恒等式</b>（平方项抵消，那一列本来恒等于它）、两侧无推导链 ⟹ 记 <b>【锁相候选 · 待判】</b>'
     '（判据见 <a href="' + TRI + 'AAA_175与176_弦图判据.html">175 / 176 判据</a>）。'),

    # ② 演讲入口（CRLF）：「有 · anu」那一格的 gloss
    (os.path.join(ROOT, 'AAA_演讲入口_60分钟.html'),
     '<div class="gloss">十根丝（<b>3 粗 + 7 细</b>）× 每根 <b>1680 匝</b>。整条链上唯一被「数」出来的数。</div>',
     '<div class="gloss">十根丝（<b>3 粗 + 7 细</b>）× 每根 <b>1680 匝</b>。整条链上唯一被「数」出来的数。'
     '<br>它在勾股家族里也撞上过一次：Pell 第 2 行 <b>20 : 21 : 29</b> 的 <code>4·20·21 = 1680</code>'
     ' —— 但那一列是恒等式，只记<b>【锁相候选 · 待判】</b>。</div>'),

    # ③ 双门入口（CRLF）：koilon 集成台那张卡
    (os.path.join(ROOT, 'AAA_双门入口_分享版.html'),
     '并给出 OC 图 11 的原文与反证。</p>',
     '并给出 OC 图 11 的原文与反证。'
     '<b>Ⅺ 1680</b> 页末另加一节：Pell 家族第 2 行 <code>20 : 21 : 29</code> 的 '
     '<code>4·20·21 = 1680</code> 与总匝数同值，但 4·勾·股 是恒等式 ⟹ 只记<b>【锁相候选 · 待判】</b>。</p>'),
]


def run():
    for path, old, new in JOBS:
        name = os.path.basename(path)
        raw = open(path, 'rb').read()
        s = raw.decode('utf-8')
        eol = '\r\n' if raw.count(b'\r\n') > raw.count(b'\n') / 2 else '\n'
        if '4·勾·股' in s:
            print('  [跳过·已有] %s' % name)
            continue
        n = s.count(old)
        if n != 1:
            print('  [锚点异常 %d] %s' % (n, name))
            continue
        o = old.replace('\n', eol)
        w = new.replace('\n', eol)
        s2 = s.replace(o, w)
        data = s2.encode('utf-8')
        d = data.count(b'\r\n') - raw.count(b'\r\n')
        print('  [%s] %-28s eol=%s  +%d B  Δcrlf=%d' %
              ('dry' if DRY else '写', name, 'CRLF' if eol == '\r\n' else 'LF',
               len(data) - len(raw), d))
        if not DRY:
            open(path, 'wb').write(data)


if __name__ == '__main__':
    run()
