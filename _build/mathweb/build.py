# -*- coding: utf-8 -*-
"""把元宝原版 DATA + 增补数据合并，生成 135 节点版单文件网页。
运行：python build.py
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "_src_mathweb.html")  # 原版副本
SRC2 = r"D:/AAA我的文件/_yb_tmp_NO9D/数学工具之网_原版.html"
OUT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/04_学术论文/AAA_数学物理跨界关联.html"
TPL = os.path.join(HERE, "template.html")

sys.path.insert(0, HERE)
from add import NODES_ADD, EDGES_ADD, EDGES_DROP, DESC_PATCH

src = SRC if os.path.exists(SRC) else SRC2
h = open(src, encoding="utf-8").read()
m = re.search(r"const DATA = (\{.*?\});\s*\n", h, re.S)
base = json.loads(m.group(1))

nodes = {n["id"]: n for n in base["nodes"]}
for nid, d in DESC_PATCH.items():
    if nid in nodes:
        nodes[nid]["desc"] = d

# 加节点
added_n = 0
for (nid, name, en, cat, era, desc) in NODES_ADD:
    if nid in nodes:
        continue
    nodes[nid] = {"id": nid, "name": name, "en": en, "cat": cat, "era": era, "desc": desc}
    added_n += 1

drop = {tuple(sorted(p)) for p in EDGES_DROP}
seen = set()
edges = []
for e in base["edges"]:
    key = tuple(sorted((e["s"], e["t"])))
    if key in drop:
        continue
    if key in seen:
        continue
    seen.add(key)
    edges.append(e)
dropped = len(base["edges"]) - len(edges)

added_e = 0
missing = []
for s, t, r in EDGES_ADD:
    if s not in nodes or t not in nodes:
        missing.append((s, t))
        continue
    key = tuple(sorted((s, t)))
    if key in seen:
        continue
    seen.add(key)
    edges.append({"s": s, "t": t, "r": r})
    added_e += 1

data = {"nodes": list(nodes.values()), "edges": edges}
js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))

tpl = open(TPL, encoding="utf-8").read()
assert "__DATA__" in tpl
out = tpl.replace("__DATA__", js)
open(OUT, "w", encoding="utf-8").write(out)

print(f"节点 {len(base['nodes'])} -> {len(data['nodes'])} (+{added_n})")
print(f"边   {len(base['edges'])} -> {len(data['edges'])} (+{added_e}, 去重/删除 {dropped})")
if missing:
    print("!! 缺失端点:", missing)
print("输出", OUT, len(out), "B")
