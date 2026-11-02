# -*- coding: utf-8 -*-
"""两处说明文字跟上 v9.23（瓣深自动）"""
P = "D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"
d = open(P, "rb").read()

E = [
    ("    +'（峰值恒落在 k=n ⟹ 刀数 = n；n 越大瓣越浅，这是几何必然）。'",
     "    +'（峰值恒落在 k=n ⟹ 刀数 = n；n 越大瓣越浅 —— 几何必然，'\n"
     "    +'<b>已由上面的「瓣深自动」按 c(n) 补回</b>）。'"),
    ("          B=0 = 关闭（默认，逐位不变）。B≈0.15 起肉眼成瓣，0.3 已经很深。</div>",
     "          B=0 = 关闭（默认，逐位不变）。B≈0.15 起肉眼成瓣，0.3 已经很深。<br>\n"
     "          🔧 <b>瓣深自动（默认开）</b>：n 越大瓣越浅是几何必然（同一个 B 摊到 n 个瓣上，\n"
     "          每瓣角宽 ∝ 1/n），所以生效值取 <code>B·c(n)</code>，\n"
     "          c(4)=1.05 c(5)=1.12 <b>c(6)=1.29</b> c(7)=1.47 c(8)=1.55（n≤3 恒为 1 ⟹ 默认档逐位不变），\n"
     "          上限 0.50。所以 B=0.30 在 n=6 时实际按 <b>0.385</b> 画 —— 正是手调要的 0.35~0.40 档。\n"
     "          读数显示「0.30 → 0.385」，右边实时给实测瓣深 A（<b>只读</b>：A 是点云存量，\n"
     "          换档后要十几秒才重塑，闭环会自激，实测过，故不闭环）。</div>"),
]
for i, (old, new) in enumerate(E, 1):
    ob, nb = old.encode("utf-8"), new.encode("utf-8")
    c = d.count(ob)
    assert c == 1, "锚点 %d 命中 %d 次" % (i, c)
    d = d.replace(ob, nb)
    print("  ok %d" % i)

with open(P, "r+b") as f:
    f.seek(0); f.write(d); f.truncate()
d2 = open(P, "rb").read()
print("ok %d B  %s" % (len(d2), "CRLF" if b"\r\n" in d2 else "LF"))
