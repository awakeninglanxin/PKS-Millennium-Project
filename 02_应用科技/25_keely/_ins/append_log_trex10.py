# -*- coding: utf-8 -*-
"""把 10 号页工作日志追加到当日日志（append-only，行尾统一 LF）"""
import os

LOG = r"C:\Users\ThinkPad\WorkBuddy\2026-09-02-16-30-24\.workbuddy\memory\2026-10-15.md"
SRC = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\25_keely\_ins\_log_trex10.md"

before = open(LOG, "rb").read()

if "10 号页：Trexar 三金属导线".encode("utf-8") in before:
    print("SKIP  日志已存在该段，未重复追加")
    raise SystemExit(0)

add = open(SRC, "r", encoding="utf-8").read().replace("\r\n", "\n").replace("\r", "\n")
if before and not before.endswith(b"\n"):
    add = "\n" + add
if not add.endswith("\n"):
    add += "\n"

with open(LOG, "ab") as f:
    f.write(add.encode("utf-8"))

after = open(LOG, "rb").read()
print("before", len(before), "-> after", len(after), "delta", len(after) - len(before))
print("expect add", len(add.encode("utf-8")), "OK" if len(after) - len(before) == len(add.encode("utf-8")) else "MISMATCH")
b = after
print("crlf", b.count(b"\r\n"), "bareLF", b.count(b"\n") - b.count(b"\r\n"))
