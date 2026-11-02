# -*- coding: utf-8 -*-
"""_patch_v936_fold.py —— v9.36：SEG 数据窗五段可折叠 + 加宽（2026-11-02）

为什么必须做：
  加了「整机质量」「设计模式」「完整几何表」之后，控件区 ~130 px、①~⑤ 正文 ~500 px，
  而左栏可用高度只有 ~190 px（曲速窗占 130~280、底栏在 553）⟹ ② 的几何表**永远看不到**
  （2026-11-02 截图实证：面板底部直接压在底栏上，表格被裁）。
  做法：①~⑤ 各自包 <details>，默认**只展开 ②**（老师当前关心的几何参数），其余收起。
  折叠头就是原来的段标题，不新增控件。
"""
import hashlib
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
     r"/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")

PAIRS = [
    # ① 包起来（默认收起）
    ('''  h+='<div class="wt">① 偏心 m 阶 ⟹ 净侧推力（model）</div>';''',
     '''  h+='<details class="segd"><summary class="wt">① 偏心 m 阶 ⟹ 净侧推力（model）</summary>';''',
     '① 开头'),
    ('''  h+='<hr>';
  h+='<div class="wt">② SEG 三层 · 结构与磁压</div>';''',
     '''  h+='</details>';
  h+='<hr>';
  h+='<details class="segd" open><summary class="wt">② SEG 三层 · 结构与磁压</summary>';''',
     '② 开头'),
    ('''  h+='<hr>';
  h+='<div class="wt">③ 磁帆力（real · 半球包覆 S=2πr²）</div>';''',
     '''  h+='</details>';
  h+='<hr>';
  h+='<details class="segd"><summary class="wt">③ 磁帆力（real · 半球包覆 S=2πr²）</summary>';''',
     '③ 开头'),
    ('''  h+='<hr>';
  h+='<div class="wt">④ 线圈 · 安匝是硬指标（real）</div>';''',
     '''  h+='</details>';
  h+='<hr>';
  h+='<details class="segd"><summary class="wt">④ 线圈 · 安匝是硬指标（real）</summary>';''',
     '④ 开头'),
    ('''  h+='<hr>';
  h+='<div class="wt">⑤ 临界温度与制冷</div>';''',
     '''  h+='</details>';
  h+='<hr>';
  h+='<details class="segd"><summary class="wt">⑤ 临界温度与制冷</summary>';''',
     '⑤ 开头'),
    # ⑤ 段尾闭合
    ('''  h+='<hr><div class="sub">固定值：r<sub>J</sub>=''',
     '''  h+='</details>';
  h+='<hr><div class="sub">固定值：r<sub>J</sub>=''',
     '⑤ 收尾'),
    # 窗宽 300 → 320（几何表 6 列在 300 px 里挤成一团）
    ('''#sres{position:fixed;left:12px;top:430px;width:300px;z-index:29;''',
     '''#sres{position:fixed;left:12px;top:430px;width:322px;z-index:29;''',
     '窗宽'),
    # 折叠样式
    ('''#sres .tbl{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;''',
     '''#sres .segd>summary{list-style:none;cursor:pointer;user-select:none;
  display:flex;align-items:center;gap:4px}
#sres .segd>summary::-webkit-details-marker{display:none}
#sres .segd>summary::before{content:'▸';color:var(--ink5);font-size:9px;flex:none}
#sres .segd[open]>summary::before{content:'▾'}
#sres .segd>summary:hover{color:var(--ink2)}
#sres .segd[open]>summary{margin-bottom:3px}
#sres .tbl{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;''',
     '折叠样式'),
]


def main():
    dry = '--dry' in sys.argv
    b = open(P, 'rb').read()
    s = b.decode('utf-8')
    print('BEFORE %d B  md5 %s' % (len(b), hashlib.md5(b).hexdigest()[:10]))
    ok = True
    for old, new, tag in PAIRS:
        c = s.count(old)
        print('  [%s] count=%d %s' % (tag, c, 'OK' if c == 1 else '✗ ABORT'))
        if c != 1:
            ok = False
    if not ok or dry:
        print('DRY / ABORT —— 未写盘')
        return 1
    for old, new, tag in PAIRS:
        s = s.replace(old, new, 1)
    out = s.encode('utf-8')
    assert out.count(b'\r') == b.count(b'\r')
    f = open(P, 'r+b')
    f.seek(0); f.write(out); f.truncate(); f.close()
    nb = open(P, 'rb').read()
    print('AFTER  %d B  md5 %s  </html> %d  <details> %d  </details> %d' %
          (len(nb), hashlib.md5(nb).hexdigest()[:10],
           nb.decode('utf-8').count('</html>'),
           nb.decode('utf-8').count('<details class="segd"'),
           nb.decode('utf-8').count("h+='</details>';")))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
