# -*- coding: utf-8 -*-
"""清理 HTML 正文里的 \\" 残留（浏览器会原样显示反斜杠）。
   规则：按行统计，偶数个 ⇒ 交替转成中文左右引号 “ ”；奇数个 ⇒ 全部转 ASCII " 并告警。
   script 块内一律不动（那是合法 JS 转义）。"""
import re, io, sys

P = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\25_keely\10_Trexar三金属导线_图纸复原工艺与材料物理.html"
BS = "\\" + '"'          # 反斜杠 + 双引号
LQ, RQ = "\u201c", "\u201d"

src = open(P, "rb").read().decode("utf-8")
before = src.count(BS)

parts = re.split(r"(<script[^>]*>.*?</script>)", src, flags=re.S)
odd_lines, fixed, changed = [], 0, 0

for idx, part in enumerate(parts):
    if part.startswith("<script"):
        continue
    lines = part.split("\n")          # 注意：文件是 CRLF，split("\n") 后行尾带 \r，原样拼回
    out = []
    for ln in lines:
        n = ln.count(BS)
        if n == 0:
            out.append(ln); continue
        changed += 1
        if n % 2 == 0:
            buf, k = [], 0
            i = 0
            while i < len(ln):
                if ln.startswith(BS, i):
                    buf.append(LQ if k % 2 == 0 else RQ); k += 1; i += 2
                else:
                    buf.append(ln[i]); i += 1
            out.append("".join(buf))
        else:
            odd_lines.append(ln.strip()[:110])
            out.append(ln.replace(BS, '"'))
        fixed += n
    parts[idx] = "\n".join(out)

dst = "".join(parts)
after = dst.count(BS)

open(P, "wb").write(dst.encode("utf-8"))
print("处理前 \\\" 数量：", before)
print("修复", fixed, "处，涉及", changed, "行")
print("处理后剩余：", after)
if odd_lines:
    print("\n⚠ 奇数个（已退回 ASCII \"）的行：")
    for x in odd_lines[:10]:
        print("   ", x)
