# -*- coding: utf-8 -*-
"""把 10 号页的来源与核证记录追加到 链接源自.txt（行尾统一为 LF，与主文件一致）"""
import io, os

BASE = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\25_keely"
DST = os.path.join(BASE, "链接源自.txt")
SRC = os.path.join(BASE, "_ins", "_src_trex10.txt")

before = open(DST, "rb").read()

# 幂等保护：已追加过就不再追加
if "10 号页】Trexar".encode("utf-8") in before:
    print("SKIP  已存在相同记录，未重复追加")
    raise SystemExit(0)

add = open(SRC, "r", encoding="utf-8").read()
# 行尾归一化为 LF
add = add.replace("\r\n", "\n").replace("\r", "\n")
# 确保与原文之间恰好一个换行
if before and not before.endswith(b"\n"):
    add = "\n" + add
if not add.endswith("\n"):
    add += "\n"

with open(DST, "ab") as f:
    f.write(add.encode("utf-8"))

after = open(DST, "rb").read()
print("before bytes", len(before), "-> after bytes", len(after))
print("delta", len(after) - len(before), "== add", len(add.encode("utf-8")))
b = after
print("crlf", b.count(b"\r\n"), "bareLF", b.count(b"\n") - b.count(b"\r\n"))
print("tail 80 chars:", b[-80:].decode("utf-8").replace("\n", "\\n"))
