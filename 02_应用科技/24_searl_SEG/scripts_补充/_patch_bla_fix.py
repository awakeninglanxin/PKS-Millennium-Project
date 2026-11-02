# -*- coding: utf-8 -*-
"""收尾两处口径：
  1) 关自动时 bladeInfo 的 c 应当报 1（否则「关自动」看起来还在按表补偿，「看着对其实错」）
  2) 实况行别再显示「目标」—— 已经不闭环了，A 是随 B_eff 变的，写「目标」会误导
"""
P = "D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"
d = open(P, "rb").read()

E = [
    # ① bladeInfo：关自动时报 c=1
    ("      c:bladeComp((R.NBL|0)||3),k:bladeK((R.NBL|0)||3),A:BLA.A,T:BLA.T,KB:BLA.KB,n:BLA.n};}",
     "      c:(BLA.on?bladeComp((R.NBL|0)||3):1),k:(BLA.on?bladeK((R.NBL|0)||3):1),\n"
     "      A:BLA.A,T:BLA.T,KB:BLA.KB,n:BLA.n,auto:!!BLA.on};}"),
    # ② 实况行：去掉「目标」
    ("      var t = '×' + (be / Math.max(1e-6, b)).toFixed(2) + ' · A ' + BLA.A.toFixed(3) +\n"
     "              ' / 目标 ' + BLA.T.toFixed(3);",
     "      var t = '×' + (be / Math.max(1e-6, b)).toFixed(2) + ' · 实测瓣深 A ' + BLA.A.toFixed(3);"),
]

for i, (old, new) in enumerate(E, 1):
    ob, nb = old.encode("utf-8"), new.encode("utf-8")
    c = d.count(ob)
    assert c == 1, "锚点 %d 命中 %d 次" % (i, c)
    d = d.replace(ob, nb)
    print("  ok %d" % i)

with open(P, "r+b") as f:
    f.seek(0)
    f.write(d)
    f.truncate()
d2 = open(P, "rb").read()
print("ok %d B  %s" % (len(d2), "CRLF" if b"\r\n" in d2 else "LF"))
