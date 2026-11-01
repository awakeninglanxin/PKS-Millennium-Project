# -*- coding: utf-8 -*-
"""patch_egg_rscan_online_20261101.py —— 把 R 扫描按钮打到**线上工作副本**上

为什么要单独一份（记忆 §28）：
  线上产物被平台重排过属性（`<input type="range" id="sR" min=...>` 变成
  `<input data-page-node-id="..." id="sR" max="8" min="0.05" step="0.01" type="range" value="4">`），
  而且往元素内部插了 `<!--pnid:xxx-->` 注释（`0.05 ~ 8</b><!--pnid:...-->（默认 4）。`）。
  ⟹ 本地补丁的 HTML 锚点一个都命中不了；**绝不能拿本地文件直接覆盖线上**，否则 610 个
  data-page-node-id 会被抹掉、页面就退化成「只能看不能编辑」。

所以：HTML 三处按线上形态重写锚点（只用不含开标签的片段），JS 四处与本地完全一致（直接复用）。

用法：
    py -3.12 scripts_补充/patch_egg_rscan_online_20261101.py --file <线上副本> --dry
"""
import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "L", os.path.join(HERE, "patch_egg_rscan_20261101.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

BTN = ('\n        <div class="presets"><button id="btnRScan" class="gh" '
       'title="冻结当前视图，把外鞘半径 R 从 0 扫到 5（每 0.1 一帧，共 51 帧），'
       '取画布中心 1:1 正方形合成循环 GIF（自动压到 5 MB 内）。'
       'R=0 是几何奇点，内部按 0.02 算（画面与 0 等价）。'
       '导出期间会暂停呼吸与自转；想等轴测就先点 ⚖ 等轴测 把视角摆正再按。'
       '⚠ 相似律锁定<b>开着</b>时 R 只是等比缩放、形态自相似，51 帧几乎一模一样 —— '
       '想看「从一颗光点长成完整外鞘」的演化，先把它关掉（关掉后已实测：R=0.02 一个点 → '
       'R=0.5 上下双环 → R=1.5 起丝 → R=3 完整外鞘 → R=8 散开）。">'
       '🎞 R 扫描 GIF（0→5）</button></div>')

ONLINE = [
    # ①+② 一次替换：改 min 并紧跟插入按钮（线上属性是字母序）
    ("O_input_btn",
     'id="sR" max="8" min="0.05" step="0.01" type="range" value="4">',
     'id="sR" max="8" min="0" step="0.01" type="range" value="4">' + BTN),
    # ③ hint 里的范围说明（线上被 pnid 注释切碎，只匹配纯文本片段）
    ("O_hint",
     '0.05 ~ 8</b>',
     '0 ~ 8</b>'),
] + [p for p in L.PATCHES if p[0].startswith("J_")]

MARKS = ["btnRScan", "function applyRs", "__eggRScan"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    with open(a.file, "rb") as f:
        b = f.read()
    print("目标 %s" % a.file)
    print("  [原始] %d B · LF %d · pnid %d"
          % (len(b), b.count(b"\n"), b.count(b"data-page-node-id=")))

    done = [m for m in MARKS if m.encode("utf-8") in b]
    if len(done) == len(MARKS):
        print("ALREADY-DONE：三个标记都在，无需再打")
        return 0
    if done:
        print("!! 半成品：只有 %s 存在，拒绝继续" % done)
        return 2

    nb = b
    for tag, old, new in ONLINE:
        o, n = old.encode("utf-8"), new.encode("utf-8")
        c = nb.count(o)
        if c != 1:
            print("FAIL [%s] 锚点命中 %d 次（要求 1）：%r" % (tag, c, old[:90]))
            return 3
        nb = nb.replace(o, n)
        print("  OK  [%s] +%d B" % (tag, len(n) - len(o)))

    print("  [改后] %d B · LF %d · pnid %d"
          % (len(nb), nb.count(b"\n"), nb.count(b"data-page-node-id=")))
    if nb.count(b"data-page-node-id=") != b.count(b"data-page-node-id="):
        print("!! pnid 数量变了，中止")
        return 4
    if a.dry:
        print("--dry 未落盘")
        return 0
    with open(a.file, "r+b") as f:
        f.seek(0); f.write(nb); f.truncate()
    print("已落盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
