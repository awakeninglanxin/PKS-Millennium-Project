# -*- coding: utf-8 -*-
"""接线：BLA 状态 / bladeEff 用 corr / 探针接口 —— 用 Write 落盘避免 heredoc 吃转义"""
import io
import sys

P = "D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"
d = open(P, "rb").read()

E = []
E.append((
    "var BLA = {on:true, G:1, A:0, T:0, KB:0.389, n:3, _t:0, _ui:0, txt:''};",
    "/* KB 默认 0.164 = 离线实测「B=0.30、n=2/3、不补偿」时的 A/B（0.0493/0.30）；\n"
    "   n≤3 一旦被量到就换成现场值。corr[n] = 每档的一次性修正倍数（默认 1 = 只用 c(n) 表）。 */\n"
    "var BLA = {on:true, corr:{}, A:0, T:0, KB:0.164, n:3, _ui:0, txt:'', pend:0, _arm:0};",
))
E.append((
    "  return Math.max(0, Math.min(0.45, b * bladeComp(n) * BLA.G));",
    "  return Math.max(0, Math.min(0.50, b * bladeComp(n) * bladeK(n)));",
))
E.append((
    "  BLA.G = 1;",
    "  BLA.pend = 0; BLA._arm = 0; _blaSig = '';",
))
E.append((
    "      c:bladeComp((R.NBL|0)||3),G:BLA.G,A:BLA.A,T:BLA.T,KB:BLA.KB,n:BLA.n};}",
    "      c:bladeComp((R.NBL|0)||3),k:bladeK((R.NBL|0)||3),A:BLA.A,T:BLA.T,KB:BLA.KB,n:BLA.n};}",
))

for i, (old, new) in enumerate(E, 1):
    ob, nb = old.encode("utf-8"), new.encode("utf-8")
    c = d.count(ob)
    assert c == 1, "锚点 %d 命中 %d 次：%r" % (i, c, old[:60])
    d = d.replace(ob, nb)
    print("  ✓ %d %s" % (i, old[:50]))

with open(P, "r+b") as f:
    f.seek(0)
    f.write(d)
    f.truncate()
d2 = open(P, "rb").read()
assert len(d2) == len(d)
print("ok %d B  %s" % (len(d2), "CRLF" if b"\r\n" in d2 else "LF"))
