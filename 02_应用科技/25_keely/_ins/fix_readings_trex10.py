# -*- coding: utf-8 -*-
"""把记录文件里 10 号页的读数更新为最终落盘后的实测值（铁律 174）"""
import os

BASE = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\25_keely"
LOG = r"C:\Users\ThinkPad\WorkBuddy\2026-09-02-16-30-24\.workbuddy\memory\2026-10-15.md"

PAIRS = [
    ("93,314 B".encode("utf-8"), "93,321 B".encode("utf-8")),
    ("71,626 码点".encode("utf-8"), "71,635 码点".encode("utf-8")),
    ("0cf3f3ac26490900fcddc6e94ff34d34".encode("utf-8"),
     "c3faa52127430211866435c70ca96b66".encode("utf-8")),
]

for path in [os.path.join(BASE, "链接源自.txt"), LOG]:
    b = open(path, "rb").read()
    n = 0
    for old, new in PAIRS:
        n += b.count(old)
        b = b.replace(old, new)
    with open(path, "wb") as f:
        f.write(b)
    print(os.path.basename(path), "替换", n, "处；新大小", len(b))

# 回读校验
for path in [os.path.join(BASE, "链接源自.txt"), LOG]:
    s = open(path, "rb").read().decode("utf-8")
    print("---", os.path.basename(path))
    for line in s.split("\n"):
        if "93,321 B" in line or "c3faa521" in line:
            print("   ", line.strip()[:160])
