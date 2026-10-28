# -*- coding: utf-8 -*-
"""把 _m1.html（结构+样式）与 _m2.html（脚本）拼成成品，并抽出 JS 供 node --check 校验。
改页面请改 _m1/_m2，不要直接改 AAA_音乐审美打分台.html。"""
import io, os, re, subprocess

DIR = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/04_学术论文"
P1 = os.path.join(DIR, "_m1.html")
P2 = os.path.join(DIR, "_m2.html")
PLAIN = os.path.join(DIR, "_tpl_music.html")
OUT = os.path.join(DIR, "AAA_音乐审美打分台.html")
CHK = os.path.join(DIR, "_check_music.js")

a = io.open(P1, encoding="utf-8").read()
b = io.open(P2, encoding="utf-8").read()
html = a + b
io.open(PLAIN, "w", encoding="utf-8").write(html)
io.open(OUT, "w", encoding="utf-8").write(html)

m = re.findall(r"<script>(.*?)</script>", html, re.S)
assert m, "没有找到 script 块"
io.open(CHK, "w", encoding="utf-8").write(m[-1])

print("HTML", round(len(html.encode("utf-8")) / 1024, 1), "KB")
node = r"C:/Users/ThinkPad/.workbuddy/binaries/node/versions/22.22.2-3/node.exe"
if not os.path.exists(node):
    node = "node"
p = subprocess.run([node, "--check", CHK], capture_output=True, text=True)
print("node --check rc =", p.returncode)
print((p.stdout or p.stderr).strip()[:800])
