# -*- coding: utf-8 -*-
"""patch_egg_mesh80b_20261102.py —— 网格口径修正：只降线宽，alpha 回原值

第一版把 lineWidth 与 alpha **各乘 0.8**，实测纯网格画面平均亮度
    0.00651 → 0.00411 = **−37%**（两个 0.8 相乘 ≈ 0.64），比老师说的 20% 过了一大截 ——
因为「画面亮度」本来就 ∝ 线宽 × alpha，线宽降到 0.8 时亮度已经跟着降了 20%。
所以正确口径是：**线宽 ×0.8，alpha 不动** ⟹ 感知亮度 ≈ −20%。

（老师原话：「外鞘三角化网格的网格保持固定亮度和线宽，你设置比目前的值要低 20% 更好」
  —— 保持固定 = 不吃自动曝光；低 20% = 线宽与画面亮度各低 20%。）
"""
import hashlib
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/"
     r"koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")

OLD_RING = """  ctx.strokeStyle=rgb?('rgba('+rgb+',0.128)')
    :(R.dualFlow?(A.light?'rgba(70,74,84,0.208)':'rgba(206,212,222,0.160)')
                :(A.light?'rgba(30,90,150,0.248)':'rgba(120,190,255,0.168)'));"""
NEW_RING = """  ctx.strokeStyle=rgb?('rgba('+rgb+',0.16)')
    :(R.dualFlow?(A.light?'rgba(70,74,84,0.26)':'rgba(206,212,222,0.20)')
                :(A.light?'rgba(30,90,150,0.31)':'rgba(120,190,255,0.21)'));"""

OLD_DIAG = """  ctx.strokeStyle=rgb?('rgba('+rgb+',0.108)')
    :(R.dualFlow?(A.light?'rgba(70,74,84,0.168)':'rgba(206,212,222,0.124)')
                :(A.light?'rgba(30,90,150,0.216)':'rgba(120,190,255,0.148)'));"""
NEW_DIAG = """  ctx.strokeStyle=rgb?('rgba('+rgb+',0.135)')
    :(R.dualFlow?(A.light?'rgba(70,74,84,0.21)':'rgba(206,212,222,0.155)')
                :(A.light?'rgba(30,90,150,0.27)':'rgba(120,190,255,0.185)'));"""

OLD_NOTE = """  /* v9.21【MESH80】外鞘三角网格：**固定**亮度/线宽（不吃自动曝光），
     但整体比改前的 1 px / 各档 alpha 再低 20% —— 网格只是参照系，不该抢丝团的对比。
     0.80 px 在 DPR=2 下仍是 1.6 物理像素，不会灰成一团虚影。 */"""
NEW_NOTE = """  /* v9.21【MESH80】外鞘三角网格：**固定**亮度/线宽（不吃自动曝光），
     线宽比原来的 1 px 低 20% ⟹ 0.80 px（DPR=2 下仍是 1.6 物理像素）。
     🔴 口径：**alpha 保持原值不动**。第一版把 alpha 也乘 0.8，实测纯网格画面亮度
        0.00651→0.00411 = −37%（两个 0.8 相乘），比「低 20%」过了一大截 ——
        画面亮度本来就 ∝ 线宽×alpha，线宽降 20% 时亮度已经跟着降了。 */"""

EDITS = [("网格 alpha 恢复(纬圈)", OLD_RING, NEW_RING),
         ("网格 alpha 恢复(斜线)", OLD_DIAG, NEW_DIAG),
         ("注释改口径", OLD_NOTE, NEW_NOTE)]


def main():
    b = open(P, "rb").read()
    s = b.decode("utf-8")
    print("BEFORE %d B md5 %s" % (len(b), hashlib.md5(b).hexdigest()[:10]))
    if "0.128" not in s:
        print("已是修正版（无 0.128），退出")
        return 0
    for name, old, new in EDITS:
        n = s.count(old)
        print("  %-18s count=%d" % (name, n))
        if n != 1:
            print("锚点异常，未写入")
            return 1
    for name, old, new in EDITS:
        s = s.replace(old, new, 1)
    nb = s.encode("utf-8")
    assert "0.128" not in s and "0.108" not in s
    print("AFTER  %d B md5 %s" % (len(nb), hashlib.md5(nb).hexdigest()[:10]))
    with open(P, "r+b") as f:
        f.seek(0)
        f.write(nb)
        f.truncate()
    print("已写入")
    return 0


if __name__ == "__main__":
    sys.exit(main())
