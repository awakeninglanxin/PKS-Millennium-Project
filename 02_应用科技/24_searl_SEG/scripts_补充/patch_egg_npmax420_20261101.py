# -*- coding: utf-8 -*-
"""patch_egg_npmax420_20261101.py —— 粒子数 N 上限 1680 → 420（老师 2026-11-01 改口）

为什么改：`_probe_v9_nperf.py` 实测（headless 1400×900，软件渲染）——

    N      fps    总点数    单颗均点   最大段长
    28    10.35   37.3k     1333      3.01 px
    64     6.47   67.3k     1051      2.85 px
    96     3.98   114k      1191      3.05 px
    128    3.66   128k      1002      3.20 px
    168    2.91   163k ←峰   971      4.87 px
    256    2.45   127k       494     10.6 px
    420    2.80   108k       257     19.0 px
    1680   4.00   57.8k       34     33.9 px

  ⟹ 瓶颈是**总点数 PT_BUDGET=15 万**，不是粒子数：
     N>168 之后多出来的粒子靠「每颗减点」换来，总点反而下降（1680 的 fps 比 256 还高），
     代价是丝退化成折线（段长 34 px ≈ 撒点）。
  ⟹ 上限 420：折线已可见（19 px）但还能当「短线密铺」看；1680 纯属撒点，砍掉。
  ⟹ 「看着仍是连续丝」的临界在 N≈168（段长 4.9 px <6 px），提示里写明。

四处改动：滑杆 max、手输夹取、注释、面板 hint（带实测表）。
幂等：以 hint 里 `> 168 之后` 标记串为闸门。
"""
import io
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
     r"/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")

OLD_HINT = (
    '        <div class="hint">范围 <b>0 ~ 1680</b>（1680 与本体 Ⅺ 的 1680 同数）。<b>0 = 一条丝都不画</b>（只剩外壳，\n'
    '          用来看几何/剖面）；<b>1 = 只看单独一条丝</b>怎么走（此时没有「疏密」可言）。\n'
    '          <b>「⇅ 上下等密」需要 ≥6 颗</b>才能统计，N 很大时只抽前 128 颗标定。<br>\n'
    '          滑动是粗调（一格 ≈ 8 颗），要精确值就<b>双击右侧数字手输</b>。\n'
    '          ⚠️ 总点数预算固定 15 万：<b>N 越大，每颗分到的点越少、丝越粗</b>（1680 颗时每颗仅约 90 点）。</div>'
)
NEW_HINT = (
    '        <div class="hint">范围 <b>0 ~ 420</b>。<b>0 = 一条丝都不画</b>（只剩外壳，用来看几何/剖面）；\n'
    '          <b>1 = 只看单独一条丝</b>怎么走（此时没有「疏密」可言）。\n'
    '          <b>「⇅ 上下等密」需要 ≥6 颗</b>才能统计，N 很大时只抽前 128 颗标定。<br>\n'
    '          滑动是粗调（一格 ≈ 2 颗），要精确值就<b>双击右侧数字手输</b>。<br>\n'
    '          ⚠️ 总点数预算固定 15 万 ⟹ <b>N &gt; 168 之后「加粒子」是靠「每颗减点」换来的</b>，总点反而下降、\n'
    '          画面从「连续丝」退化成「短线/撒点」。实测（1400×900）：N=28 段长 3.0 px、64 → 2.9、\n'
    '          96 → 3.0、128 → 3.2、<b>168 → 4.9（仍是连续丝，总点见顶 16.3 万）</b>、256 → 10.6、\n'
    '          420 → 19.0、1680 → 33.9（纯撒点，已从上限砍掉）。想看更密的丝请看 R / rc，别靠堆 N。</div>'
)

ANCHORS = [
    # ① 滑杆上限
    ('<input type="range" id="sNP" min="0" max="1680" step="1" value="28">',
     '<input type="range" id="sNP" min="0" max="420" step="1" value="28">'),
    # ② 手输夹取上限
    ('  var cl=Math.max(0,Math.min(1680,Math.round(R.np)));',
     '  var cl=Math.max(0,Math.min(420,Math.round(R.np)));'),
    # ③ 注释里的旧数字（机制不变，只是把例子换成当下的上限）
    ('  /* ★ 单颗容量随 N 自适应（2026-11-01：滑杆上限放到 1680）。\n'
     '     固定 12000/颗 ⇒ N=1680 要 1680×12000×3×4B ≈ 242 MB，浏览器必卡死。\n',
     '  /* ★ 单颗容量随 N 自适应（2026-11-01：滑杆上限曾放到 1680，实测画质崩，改回 420）。\n'
     '     固定 12000/颗 ⇒ N=1680 要 1680×12000×3×4Float32 ≈ 242 MB，浏览器必卡死；\n'
     '     就算上限砍到 420，这里也不能写死（防以后再放开）。\n'),
    # ④ 面板 hint
    (OLD_HINT, NEW_HINT),
]


def main():
    dry = '--dry' in sys.argv
    raw = io.open(P, 'rb').read()
    if b'> 168 \xe4\xb9\x8b\xe5\x90\x8e' in raw:      # "> 168 之后"
        print('already patched (hint marker found) -> skip')
        return 0
    t = raw.decode('utf-8')
    for i, (old, new) in enumerate(ANCHORS, 1):
        c = t.count(old)
        print('  anchor %d: count=%d' % (i, c))
        assert c == 1, 'anchor %d count=%d != 1' % (i, c)
        t = t.replace(old, new, 1)
    out = t.encode('utf-8')
    print('dry=%s  %d -> %d bytes (%+d)' % (dry, len(raw), len(out), len(out) - len(raw)))
    if dry:
        return 0
    with io.open(P, 'r+b') as f:
        f.seek(0)
        f.write(out)
        f.truncate()
    print('written')
    return 0


if __name__ == '__main__':
    sys.exit(main())
