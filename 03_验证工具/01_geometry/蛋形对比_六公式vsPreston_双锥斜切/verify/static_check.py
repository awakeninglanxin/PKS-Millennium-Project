# -*- coding: utf-8 -*-
"""归档包最终静态自检

★ 2026-10-12：由「只查 3D 主页面」扩为「逐个页面 + 标签配对」。
  新增 04 姊妹页后，只查一页会让新页悄悄带病过关（本项目已因此漏过一轮）。
"""
import io, os, re

ARCH = os.path.dirname(os.path.abspath(__file__))
PAGES = ["蛋形双锥斜切_3D交互对照.html", "04_蛋形量化与飞行假说.html"]
BS = chr(92)                      # 反斜杠，避免转义歧义
# 本脚本归档在 <归档目录>/verify/ 下，自己找到归档根
if not os.path.isfile(os.path.join(ARCH, PAGES[0])):
    ARCH = os.path.dirname(ARCH)

ALLOWED = ("&amp;", "&lt;", "&gt;", "&quot;", "&apos;", "&nbsp;")
VOID = {"br", "hr", "img", "input", "meta", "link", "source", "area", "base",
        "col", "embed", "param", "track", "wbr"}
TAG = re.compile(r"<(/?)([a-zA-Z][a-zA-Z0-9]*)([^>]*?)(/?)>", re.S)

for HTML in PAGES:
    s = io.open(os.path.join(ARCH, HTML), encoding="utf-8", newline="").read()
    txt = io.open(os.path.join(ARCH, HTML), encoding="utf-8").read()
    print("=" * 74)
    print("### %s" % HTML)

    print("=== 基本量 ===")
    print("码点字符数 (Python len) =", len(txt))
    print("CRLF 个数              =", s.count(chr(13) + chr(10)))
    print("裸 CR 个数             =", s.count(chr(13)) - s.count(chr(13) + chr(10)))
    print("U+FFFD 替换符          =", txt.count(chr(0xFFFD)))

    ents = re.findall(r"&[#A-Za-z0-9]{1,10};", txt)
    bad = sorted(set(e for e in ents if e not in ALLOWED))
    print()
    print("=== 实体检查 ===")
    print("出现过的实体 :", sorted(set(ents)))
    print("越界实体     :", bad if bad else "无 OK")

    print()
    print("=== 手写转义检查 ===")
    print("反斜杠 uXXXX 个数 :", len(re.findall(BS + BS + "u[0-9a-fA-F]{4}", txt)), "（应为 0）")
    print("数字实体 &#N; 个数:", len(re.findall(r"&#" + "[0-9]+;", txt)), "（应为 0）")

    print()
    print("=== 标签配对检查（去注释 / script / style 后逐栈扫） ===")
    body = re.sub(r"<!--.*?-->", "", txt, flags=re.S)
    body = re.sub(r"<script\b.*?</script>", "", body, flags=re.S | re.I)
    body = re.sub(r"<style\b.*?</style>", "", body, flags=re.S | re.I)
    st, unmatched = [], []
    for m in TAG.finditer(body):
        close, tag, _attrs, selfc = m.group(1), m.group(2).lower(), m.group(3), m.group(4)
        if tag in VOID or selfc == "/":
            continue
        if close:
            if st and st[-1] == tag:
                st.pop()
            else:
                unmatched.append(tag)
        else:
            st.append(tag)
    print("未闭合栈 :", st if st else "空 OK")
    print("异常闭合 :", unmatched if unmatched else "无 OK")

    print()
    print("=== 引用/死链检查 ===")
    refs = sorted(set(re.findall(r'(?:src|href)="([^"#][^"]*)"', txt)))
    for r in refs:
        if r.startswith("http"):
            print("  外部链接（应无）:", r)
            continue
        ok = os.path.exists(os.path.join(ARCH, r))
        print(("  OK  " if ok else "  MISS"), r)
    print("  页面内 http(s) 出现次数 :", len(re.findall(r"https?://", txt)), "（0 = 全本地）")
    print()

print("=" * 74)
print("=== 归档文件清单 ===")
total = 0
for root, dirs, files in os.walk(ARCH):
    dirs[:] = sorted(d for d in dirs if d != "__pycache__")
    lvl = root.replace(ARCH, "").count(os.sep)
    print("  " * lvl + "[" + (os.path.basename(root) or os.path.basename(ARCH)) + "]")
    for f in sorted(files):
        p = os.path.join(root, f)
        sz = os.path.getsize(p)
        total += sz
        print("  " * (lvl + 1) + "%-44s %9.1f KB" % (f, sz / 1024.0))
print("  合计 %.2f MB" % (total / 1024.0 / 1024.0))
