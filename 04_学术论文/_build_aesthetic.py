# -*- coding: utf-8 -*-
"""把 base64 示例图注入模板，产出成品 HTML，并抽出 JS 供 node --check 校验。"""
import json, io, os, re, subprocess

DIR = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/04_学术论文"
TPL = os.path.join(DIR, "_tpl_aesthetic.html")
B64 = os.path.join(DIR, "_aesthetic_b64.json")
OUT = os.path.join(DIR, "AAA_审美打分台.html")
CHK = os.path.join(os.path.dirname(B64), "_check_aesthetic.js")

tpl = io.open(TPL, encoding="utf-8").read()
raw = json.load(io.open(B64, encoding="utf-8"))
samples = [{"name": "示例 %d（%d×%d）" % (i + 1, r["w"], r["h"]), "data": r["data"]} for i, r in enumerate(raw)]
payload = json.dumps(samples, ensure_ascii=False)
assert "__SAMPLES__" in tpl, "占位符缺失"
html = tpl.replace("__SAMPLES__", payload)
io.open(OUT, "w", encoding="utf-8").write(html)

# 抽出 <script> 里的 JS（最后一个 script 块）
m = re.findall(r"<script>(.*?)</script>", html, re.S)
assert m, "没有找到 script 块"
js = m[-1]
io.open(CHK, "w", encoding="utf-8").write(js)
print("HTML", round(len(html.encode("utf-8")) / 1024, 1), "KB")
print("JS  ", round(len(js.encode("utf-8")) / 1024, 1), "KB")

node = r"C:/Users/ThinkPad/.workbuddy/binaries/node/versions/22.22.2-3/node.exe"
if not os.path.exists(node):
    node = "node"
p = subprocess.run([node, "--check", CHK], capture_output=True, text=True)
print("node --check rc =", p.returncode)
print(p.stdout.strip() or p.stderr.strip()[:1500])
