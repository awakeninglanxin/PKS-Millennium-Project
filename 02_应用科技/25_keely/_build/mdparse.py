# -*- coding: utf-8 -*-
"""
mdparse.py —— 把本项目的 .md 笔记转成 HTML 片段（公式以占位符形式抽出，稍后批量交给 KaTeX）

只覆盖本项目实际用到的 Markdown 子集：
  标题 / 段落 / 围栏代码 / 表格(GFM) / 引用(可嵌套) / 有序无序列表(可嵌套) / 分隔线
  行内：粗体 / 斜体 / 删除线 / 行内代码 / 链接 / 反斜杠转义 / $公式$
不含：图片、内嵌 HTML、脚注、任务列表 —— 这些在源文件里本来就一处都没有（已核）。

设计：解析期不做公式排版，只登记到 ctx.formulas 并留下占位符 \\x00TEX{n}\\x00，
      由 md2html 一次性批量渲染后替换 —— 一个页面只启动一次 node，快且稳。
"""

import re

# ---------------------------------------------------------------- 常量

FENCE_RE   = re.compile(r'^(\s*)```([\w+.-]*)\s*$')
HEAD_RE    = re.compile(r'^(#{1,6})\s+(.*?)\s*#*\s*$')
HR_RE      = re.compile(r'^\s{0,3}([-*_])\s*(?:\1\s*){2,}$')
LIST_RE    = re.compile(r'^(\s*)([-*+]|\d{1,3}[.)])\s+(.*)$')
QUOTE_RE   = re.compile(r'^\s{0,3}>\s?(.*)$')
DELIM_RE   = re.compile(r'^\s*\|?\s*:?-{2,}:?\s*(?:\|\s*:?-{2,}:?\s*)*\|?\s*$')

# CJK 与全角标点：拼接折行时若两侧都是中文，就不要插入空格
_CJK = re.compile(r'[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]')

PLACE = '\x00TEX%d\x00'
PH_RE = re.compile('\x00TEX(\\d+)\x00')

# 反引号里"整段就是一个文件名"的情形（不含空格、不含路径分隔符）
FILE_ONLY_RE = re.compile(r'^[^\s/\\:*?"<>|]+\.(?:html?|md)$')


class Ctx(object):
    """解析上下文：登记公式、登记标题（供目录用）、把反引号里的文件名变成交叉链接。"""
    def __init__(self, linkify=None):
        self.formulas = []      # [{'t':tex, 'd':0|1}]
        self.headings = []      # [{'lv':2,'id':'h2-3','text':'...'}]
        self.linkify = linkify  # callable(name)->href|None
        self._hid = 0

    def tex(self, tex, display):
        self.formulas.append({'t': tex.strip(), 'd': 1 if display else 0})
        return PLACE % (len(self.formulas) - 1)

    def next_id(self):
        self._hid += 1
        return 'h%d' % self._hid


# ---------------------------------------------------------------- 小工具

def is_blank(s):
    return not s.strip()


def smart_join(parts):
    """把折行的多行并成一段：中文之间不加空格，西文之间加一个空格。"""
    out = ''
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if not out:
            out = p
            continue
        if _CJK.search(out[-1]) and _CJK.search(p[0]):
            out += p
        else:
            out += ' ' + p
    return out


def split_row(line):
    """按未转义、且不在反引号内的 | 切单元格。"""
    line = line.strip()
    if line.startswith('|'):
        line = line[1:]
    if line.endswith('|') and not line.endswith('\\|'):
        line = line[:-1]
    cells, cur, in_code = [], '', False
    i = 0
    while i < len(line):
        c = line[i]
        if c == '\\' and i + 1 < len(line) and line[i + 1] == '|':
            cur += '|'
            i += 2
            continue
        if c == '`':
            in_code = not in_code
            cur += c
            i += 1
            continue
        if c == '|' and not in_code:
            cells.append(cur.strip())
            cur = ''
            i += 1
            continue
        cur += c
        i += 1
    cells.append(cur.strip())
    return cells


def dedent(lines, n):
    out = []
    for ln in lines:
        k = 0
        while k < len(ln) and k < n and ln[k] in ' \t':
            k += 1
        out.append(ln[k:] if k else ln)
    return out


# ---------------------------------------------------------------- 行内

def inline(text, ctx):
    """行内标记 → HTML。顺序很重要：先把代码/公式/转义藏起来，再做加粗斜体。"""
    stash = []

    def keep(html):
        stash.append(html)
        return '\x01%d\x01' % (len(stash) - 1)

    # ① 行内代码（先藏，免得代码里的 $ 和 * 被当公式/强调）
    def code_span(m):
        inner = m.group(1)
        # 整段就是个文件名（如 `AAA四面体_主界面.html`）且目标存在 ⇒ 变成可点交叉链接
        if ctx.linkify and FILE_ONLY_RE.match(inner):
            href = ctx.linkify(inner)
            if href:
                return keep('<a class="xref" href="%s"><code>%s</code></a>'
                            % (href, esc(inner)))
        return keep('<code>%s</code>' % esc(inner))
    text = re.sub(r'`([^`]+)`', code_span, text)

    # ② 行内公式 —— 必须在反斜杠转义【之前】抽走。
    #    否则 $\{-2,0,2\}^3$ 里的 \{ \} 会被当成"转义字符"吃掉，公式里的大括号就没了
    #    ⇒ KaTeX 拿到 "0-2,0,21^3" 直接报错。(2026-10-17 实测踩到，10 处)
    text = re.sub(r'(?<!\$)\$(?!\$)([^$\n]+?)(?<!\$)\$(?!\$)',
                  lambda m: keep(ctx.tex(m.group(1), 0)), text)

    # ③ 反斜杠转义
    text = re.sub(r'\\([\\`*_{}\[\]()#+.!|~$-])', lambda m: keep(m.group(1)), text)

    # ④ 正文转义
    text = esc(text)

    # ⑤ 链接
    # ⚠ 以前这里无条件把 .md 改写成 .html —— 结果跨目录、根本没有 .html 的目标
    #   全变成死链（2026-10-17 核验抓出 10 条）。现在只打标记，由 md2html 里
    #   的 resolve_md_links() 按「目标 .html 是否存在」决定：存在就改链，不存在就降级成路径标注。
    def link(m):
        label, url = m.group(1), m.group(2)
        if url.endswith('.md'):
            return '<a href="%s" data-md="1">%s</a>' % (url, label)
        return '<a href="%s">%s</a>' % (url, label)
    text = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, text)

    # ⑥ 粗体 / 斜体 / 删除线
    text = re.sub(r'\*\*(?=\S)(.+?)(?<=\S)\*\*', r'<strong>\1</strong>', text, flags=re.S)
    text = re.sub(r'~~(?=\S)(.+?)(?<=\S)~~',     r'<del>\1</del>',    text, flags=re.S)
    text = re.sub(r'(?<!\*)\*(?=\S)([^*\n]+?)(?<=\S)\*(?!\*)', r'<em>\1</em>', text)

    # ⑦ 还原
    def back(m):
        return stash[int(m.group(1))]
    while '\x01' in text:
        text = re.sub('\x01(\\d+)\x01', back, text)
    return text


def esc(s):
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))


# ---------------------------------------------------------------- 块级

def blocks(lines, ctx, depth=0):
    out = []
    i, n = 0, len(lines)
    while i < n:
        ln = lines[i]

        if is_blank(ln):
            i += 1
            continue

        # --- 围栏代码 ---
        m = FENCE_RE.match(ln)
        if m:
            lang = m.group(2) or ''
            i += 1
            buf = []
            while i < n and not FENCE_RE.match(lines[i]):
                buf.append(lines[i])
                i += 1
            i += 1
            cls = ' class="lang-%s"' % lang if lang else ''
            out.append('<pre class="code"><code%s>%s</code></pre>'
                       % (cls, esc('\n'.join(buf))))
            continue

        # --- 分隔线（先于列表判，因为 --- 也像列表/标题）---
        if HR_RE.match(ln):
            out.append('<hr>')
            i += 1
            continue

        # --- 显示公式 $$ ---
        if ln.lstrip().startswith('$$'):
            body, i = _grab_display(lines, i)
            out.append('<div class="mathblock">%s</div>' % ctx.tex(body, 1))
            continue

        # --- 标题 ---
        m = HEAD_RE.match(ln)
        if m:
            lv = len(m.group(1))
            hid = ctx.next_id()
            txt = inline(m.group(2), ctx)
            k = re.sub(r'<[^>]+>', '', txt)
            if 2 <= lv <= 3:
                ctx.headings.append({'lv': lv, 'id': hid, 'text': k})
            out.append('<h%d id="%s">%s</h%d>' % (lv, hid, txt, lv))
            i += 1
            continue

        # --- 引用 ---
        if QUOTE_RE.match(ln):
            buf = []
            while i < n:
                m = QUOTE_RE.match(lines[i])
                if m:
                    buf.append(m.group(1))
                    i += 1
                    continue
                if is_blank(lines[i]) and i + 1 < n and QUOTE_RE.match(lines[i + 1]):
                    buf.append('')
                    i += 1
                    continue
                break
            out.append('<blockquote>%s</blockquote>' % blocks(buf, ctx, depth + 1))
            continue

        # --- 表格 ---
        if ('|' in ln) and i + 1 < n and DELIM_RE.match(lines[i + 1]):
            head = split_row(ln)
            aligns = []
            for c in split_row(lines[i + 1]):
                c = c.strip()
                if c.startswith(':') and c.endswith(':'):
                    aligns.append('center')
                elif c.endswith(':'):
                    aligns.append('right')
                elif c.startswith(':'):
                    aligns.append('left')
                else:
                    aligns.append('')
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith('|') and not is_blank(lines[i]):
                rows.append(split_row(lines[i]))
                i += 1
            h = ['<div class="tw"><table>', '<thead><tr>']
            for j, c in enumerate(head):
                st = ' style="text-align:%s"' % aligns[j] if j < len(aligns) and aligns[j] else ''
                h.append('<th%s>%s</th>' % (st, inline(c, ctx)))
            h.append('</tr></thead><tbody>')
            for r in rows:
                h.append('<tr>')
                for j in range(len(head)):
                    c = r[j] if j < len(r) else ''
                    st = ' style="text-align:%s"' % aligns[j] if j < len(aligns) and aligns[j] else ''
                    h.append('<td%s>%s</td>' % (st, inline(c, ctx)))
                h.append('</tr>')
            h.append('</tbody></table></div>')
            out.append(''.join(h))
            continue

        # --- 列表 ---
        if LIST_RE.match(ln):
            html, i = _list(lines, i, ctx)
            out.append(html)
            continue

        # --- 段落 ---
        buf = [ln]
        i += 1
        while i < n:
            nx = lines[i]
            if is_blank(nx):
                break
            if (FENCE_RE.match(nx) or HEAD_RE.match(nx) or HR_RE.match(nx)
                    or QUOTE_RE.match(nx) or LIST_RE.match(nx)
                    or nx.lstrip().startswith('$$')):
                break
            if ('|' in nx) and i + 1 < n and DELIM_RE.match(lines[i + 1]):
                break
            buf.append(nx)
            i += 1
        out.append('<p>%s</p>' % inline(smart_join(buf), ctx))

    return '\n'.join(out)


def _grab_display(lines, i):
    """从第 i 行起抓一个 $$...$$ 块，返回 (内容, 下一行号)。"""
    first = lines[i]
    j = first.find('$$')
    rest = first[j + 2:]
    k = rest.find('$$')
    if k >= 0:                                    # 单行闭合
        return rest[:k], i + 1
    buf = [rest]
    i += 1
    while i < len(lines):
        k = lines[i].find('$$')
        if k >= 0:
            buf.append(lines[i][:k])
            return '\n'.join(buf), i + 1
        buf.append(lines[i])
        i += 1
    return '\n'.join(buf), i


def _list(lines, i, ctx):
    m0 = LIST_RE.match(lines[i])
    own = len(m0.group(1))
    ordered = m0.group(2)[0].isdigit()
    tag = 'ol' if ordered else 'ul'
    out = ['<%s>' % tag]
    n = len(lines)
    while i < n:
        m = LIST_RE.match(lines[i])
        if not m:
            break
        ind = len(m.group(1))
        if ind != own or m.group(2)[0].isdigit() != ordered:
            break
        body = [m.group(3)]
        i += 1
        child = []
        while i < n:
            ln = lines[i]
            if is_blank(ln):
                j = i + 1
                while j < n and is_blank(lines[j]):
                    j += 1
                if j < n:
                    ind2 = len(lines[j]) - len(lines[j].lstrip())
                    if ind2 > own:
                        child.append('')
                        i += 1
                        continue
                break
            m2 = LIST_RE.match(ln)
            ind2 = len(ln) - len(ln.lstrip())
            if m2 and ind2 == own:
                break
            if m2 and ind2 < own:
                break
            if ind2 > own:
                child.append(ln)
                i += 1
                continue
            if m2 is None and not is_blank(ln):
                body.append(ln)          # 惰性续行
                i += 1
                continue
            break
        item = inline(smart_join(body), ctx)
        if child:
            item += blocks(dedent(child, own + 1), ctx)
        out.append('<li>%s</li>' % item)
    out.append('</%s>' % tag)
    return '\n'.join(out), i


# ---------------------------------------------------------------- 入口

def parse(text, ctx=None):
    ctx = ctx or Ctx()
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    html = blocks(text.split('\n'), ctx)
    return html, ctx


def substitute(html, rendered):
    """把占位符换成 KaTeX 产出的静态 HTML。"""
    return PH_RE.sub(lambda m: rendered[int(m.group(1))], html)
