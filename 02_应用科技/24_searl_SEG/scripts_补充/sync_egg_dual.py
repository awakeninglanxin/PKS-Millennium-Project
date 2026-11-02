# -*- coding: utf-8 -*-
"""sync_egg_dual.py —— 【已停用 · 2026-11-02 单落点收敛】

历史作用：把「黄金极限蛋外鞘_呼吸渐变动画.html」从主落点同步到副本落点，
         只替换「<div id="navB"> … </div>」段以保住副本的相对导航。

为什么停用
----------
2026-11-02 全盘取证：同名页面曾有 11 份、3 个 inode（nlink 9 的 v9.30 一份字节
被 9 处硬链接共享 ⟹ 8 处导航必死链；另有 1 份 10-31 的陈旧 245,553 B）。
已全部送回收站，全盘只剩**唯一正本**：

    D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/
        koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html

原副本落点 D:/AAA我的文件/螺旋混沌吸引子/ 已整体搬进 02_应用科技/螺旋混沌吸引子/，
并在原位置留了目录联接（junction）；该目录里现在只有一份 2 KB 的**跳转页**。
若本脚本再被跑一次，它会把那 2 KB 跳转页覆盖成 448 KB 正文 ⟹ 又出现第二个落点。

守卫
----
脚本开跑前先验副本：体积 < 50,000 B 或找不到 navB 段 ⟹ 直接判为「跳转页/非正文」，
拒绝写入并退出码 3。主落点缺失同样退出。

用法
----
   py -3.12 scripts_补充/sync_egg_dual.py --dry     # 只体检，不写
   py -3.12 scripts_补充/sync_egg_dual.py           # 默认也会被守卫挡下（除非 --force）

真要恢复双落点，先删掉这条守卫，并想清楚「哪一份是正本」。
"""
import hashlib
import os
import re
import sys

MAIN = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"
COPY = r"D:/AAA我的文件/螺旋混沌吸引子/黄金极限蛋外鞘_呼吸渐变动画.html"

NAV_RE = re.compile(rb'<div id="navB">.*?</div>', re.S)
BODY_MIN = 50000          # 正文页最小体积；低于此值必是跳转页/占位页


def md5(b):
    return hashlib.md5(b).hexdigest()[:10]


def main():
    dry = '--dry' in sys.argv
    force = '--force' in sys.argv

    if not os.path.exists(MAIN):
        print('[FAIL] 主落点不存在:', MAIN)
        return 1
    if not os.path.exists(COPY):
        print('[OK] 副本落点已不存在 —— 单落点状态，无需同步')
        print('     正本:', MAIN)
        return 0

    a = open(MAIN, 'rb').read()
    b = open(COPY, 'rb').read()

    # ---- 守卫：副本必须是「正文页」才允许同步 ----
    if len(b) < BODY_MIN and not force:
        print('[STOP] 副本只有 %d B（< %d B），判定为跳转页/占位页。' % (len(b), BODY_MIN))
        print('       副本:', COPY)
        print('       全站已收敛为单落点，再同步会重新制造第二个落点。')
        print('       确实要恢复双落点请加 --force，并自行确认哪一份是正本。')
        return 3

    ma = NAV_RE.search(a)
    mb = NAV_RE.search(b)
    if not ma or not mb:
        print('[STOP] 找不到 navB 段：main=%s copy=%s' % (bool(ma), bool(mb)))
        if not force:
            return 3

    nav_a = ma.group(0)
    nav_b = mb.group(0)
    if nav_a == nav_b:
        print('[WARN] 两边导航段已一致（疑似同源/硬链接）—— 仍按副本导航写入')

    out = a[:ma.start()] + nav_b + a[ma.end():]

    print('主落点 : %8d B  LF=%-5d md5=%s' % (len(a), a.count(b'\n'), md5(a)))
    print('副本旧 : %8d B  LF=%-5d md5=%s' % (len(b), b.count(b'\n'), md5(b)))
    print('将要写 : %8d B  LF=%-5d md5=%s' % (len(out), out.count(b'\n'), md5(out)))
    print('导航段长度: 主 %d B / 副本 %d B' % (len(nav_a), len(nav_b)))

    if out == b:
        print('内容已相同，无需写入')
        return 0
    if dry:
        print('[dry] 未写入')
        return 0

    with open(COPY, 'r+b') as f:
        f.seek(0)
        f.write(out)
        f.truncate()
    print('已写入副本')
    back = open(COPY, 'rb').read()
    print('校验   : %8d B  LF=%-5d md5=%s' % (len(back), back.count(b'\n'), md5(back)))
    return 0 if back == out else 1


if __name__ == '__main__':
    sys.exit(main())
