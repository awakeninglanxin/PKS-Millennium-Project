# -*- coding: utf-8 -*-
"""
md2html.py —— 把本项目的 .md 笔记装配成可直接在浏览器阅读的 .html（白底黑字、带目录）

为什么要它：浏览器直开 .md 时服务器多半给 text/markdown 又不带 charset，
            整篇中文变乱码、Markdown 语法也不渲染 —— 看着就"链接失效了"。
            这里把 .md 编译成静态页，.md 原件保留作源文件。

用法：
    python md2html.py                # 编译本目录全部被引用过的 md
    python md2html.py a.md b.md      # 只编译指定文件
    python md2html.py --css          # 只刷新 _katex/ 资源

依赖：_build/mdparse.py（解析）+ _build/texrender.js（KaTeX 批量预渲染，走 node）
产物：与 .md 同名的 .html（CRLF、UTF-8 无 BOM）
"""

import io
import os
import re
import json
import shutil
import datetime
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                     # …/四面体
sys.path.insert(0, HERE)

import mdparse                                    # noqa: E402

NODE = r'C:/Users/ThinkPad/.workbuddy/binaries/node/versions/22.22.2-6/node.exe'
KATEX_DIST = r'C:/Users/ThinkPad/.workbuddy/binaries/node/workspace/node_modules/katex/dist'

# 被各页面引用的 md（按需改这个清单即可）
DEFAULT_FILES = [
    # ① 项目原有笔记
    '01_Keely技术全景_SVP同情振动物理学.md',
    '02_369与Fibonacci_数字宇宙学与PKS关联.md',
    '03_Keely的40条振动定律_现代物理学术语全译.md',
    '04_FranDeAquino引力质量控制_理论与实验.md',
    '05_Keely七大维度体系_六力平衡与重力干涉仪.md',
    '06_TGFT湍动引力场理论详解.md',
    '07_SEG磁芯材料优化方向_综合四理论.md',
    '08_元宝对话_康普顿波长与Keely振动几何_2026-10-15.md',
    # ② IMA 知识库归档（子目录里的源文件，编译到归档目录顶层）
    '00_ima归档/_raw/A6_线性尺寸定律_v6_最新.md',
    '00_ima归档/_raw/A4_线性尺寸定律_v4.md',
    '00_ima归档/_raw/A3_线性尺寸定律_v3.md',
    '00_ima归档/_raw/A1_线性尺寸定律_初版.md',
    '00_ima归档/_raw/B2_GDR核信号检验_v2_最新.md',
    '00_ima归档/_raw/B1_GDR核信号检验_初版.md',
    '00_ima归档/00_归档说明.md',
]

BACK_FALLBACK = 'keely核心技术与现代声子物理技术对比.html'


def out_dir_of(name):
    """输出目录（相对 ROOT）。规则：00_ima归档/_raw/*.md 落到 00_ima归档/，
    其余落在 ROOT 根 —— 这样阅读页与它引用的 _katex/ 距离固定，路径好算。"""
    n = name.replace('\\', '/')
    if n.startswith('00_ima归档/') and (n.startswith('00_ima归档/_raw/') or n.count('/') == 1):
        return '00_ima归档'
    return ''


# ---------------------------------------------------------------- 资源

def sync_katex():
    """把 KaTeX 的 CSS 与 woff2 字体拷进 _katex/（只拷 woff2，现代浏览器够用）。"""
    dst = os.path.join(ROOT, '_katex')
    fonts_dst = os.path.join(dst, 'fonts')
    os.makedirs(fonts_dst, exist_ok=True)
    shutil.copyfile(os.path.join(KATEX_DIST, 'katex.min.css'),
                    os.path.join(dst, 'katex.min.css'))
    n = 0
    src_fonts = os.path.join(KATEX_DIST, 'fonts')
    for f in os.listdir(src_fonts):
        if f.endswith('.woff2'):
            shutil.copyfile(os.path.join(src_fonts, f), os.path.join(fonts_dst, f))
            n += 1
    return n


# ---------------------------------------------------------------- 公式

def render_tex(items):
    """一次 node 调用渲染全部公式（构建期完成，页面运行时零依赖）。"""
    if not items:
        return []
    p = subprocess.run(
        [NODE, os.path.join(HERE, 'texrender.js')],
        input=json.dumps(items, ensure_ascii=False).encode('utf-8'),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError('texrender 失败：' + p.stderr.decode('utf-8', 'replace')[:400])
    return json.loads(p.stdout.decode('utf-8'))


# ---------------------------------------------------------------- 模板

CSS = r"""
:root{
  --bg:#f4f7fb; --card:#ffffff; --line:#e2e8f2; --line2:#eef2f8;
  --ink:#1c2534; --ink2:#495a72; --ink3:#7d8ca3;
  --blue:#3457d5; --blue2:#5b7bf0; --amber:#e08a17; --teal:#0e9c8e;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);
  font:15.5px/1.86 -apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei","PingFang SC",sans-serif}
a{color:var(--blue);text-decoration:none;border-bottom:1px solid rgba(52,87,213,.28)}
a:hover{color:#22409f;border-bottom-color:var(--blue)}
code,kbd{font-family:ui-monospace,Consolas,"Cascadia Mono",Menlo,monospace}

/* ---- 顶栏 ---- */
.bar{position:sticky;top:0;z-index:30;display:flex;align-items:center;gap:12px;
  padding:9px 20px;background:rgba(255,255,255,.94);border-bottom:1px solid var(--line);
  backdrop-filter:blur(8px)}
.bar .bk{display:inline-flex;align-items:center;gap:5px;border:1px solid var(--line);
  background:#fff;color:var(--ink2);border-radius:8px;padding:5px 11px;font-size:13px;
  cursor:pointer;line-height:1.2}
.bar .bk:hover{border-color:#c7d4ea;background:#f8fbff;color:var(--blue)}
.bar .tt{font-size:13px;color:var(--ink3);white-space:nowrap;overflow:hidden;
  text-overflow:ellipsis;flex:1 1 auto;min-width:0}
.bar .tt b{color:var(--ink2);font-weight:700}
.bar .act{display:flex;gap:7px;flex:0 0 auto}
.bar .act a{display:inline-flex;align-items:center;gap:4px;border:1px solid var(--line);
  background:#fff;color:var(--ink2);border-radius:8px;padding:5px 10px;font-size:12.5px;line-height:1.2}
.bar .act a:hover{border-color:#c7d4ea;background:#f8fbff;color:var(--blue)}
.bar .act a.ghost{cursor:pointer;user-select:none}

/* ---- 铁律 205：.md 不得作 href 目标 ⇒ 跨目录 .md 引用降级为「可读路径标注」 ---- */
.xmd{border-bottom:1px dashed rgba(73,90,114,.5);color:var(--ink2);cursor:help}
.xmd::after{content:"md";font-size:9px;color:var(--ink3);vertical-align:super;
  margin-left:2px;letter-spacing:.3px}

/* ---- 布局 ---- */
.wrap{display:grid;grid-template-columns:236px minmax(0,1fr);gap:26px;
  max-width:1220px;margin:0 auto;padding:22px 22px 60px}
.toc{position:sticky;top:66px;align-self:start;max-height:calc(100vh - 92px);overflow:auto;
  background:var(--card);border:1px solid var(--line);border-radius:13px;padding:13px 10px 15px}
.toc .h{font-size:11.5px;letter-spacing:1.1px;color:var(--ink3);font-weight:700;
  padding:0 8px 8px;border-bottom:1px solid var(--line2);margin-bottom:7px}
.toc a{display:block;font-size:12.8px;line-height:1.5;color:var(--ink2);
  padding:4px 8px;border-radius:6px;border-bottom:none;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.toc a:hover{background:#f2f7ff;color:var(--blue)}
.toc a.lv3{padding-left:20px;font-size:12.2px;color:var(--ink3)}
.toc a.on{background:#eef4ff;color:var(--blue);font-weight:700}

/* ---- 正文卡片 ---- */
article{background:var(--card);border:1px solid var(--line);border-radius:14px;
  padding:30px 40px 44px;box-shadow:0 4px 20px rgba(30,60,120,.05);min-width:0}
.meta{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:12.2px;color:var(--ink3);
  border-bottom:1px dashed var(--line);padding-bottom:12px;margin:0 0 22px}
.meta span b{color:var(--ink2);font-weight:700}

h1,h2,h3,h4,h5,h6{line-height:1.42;font-weight:700;color:var(--ink)}
h1{font-size:25px;margin:0 0 6px;padding-bottom:12px;border-bottom:2px solid var(--blue)}
h2{font-size:19.5px;margin:34px 0 12px;padding-left:11px;border-left:4px solid var(--blue)}
h3{font-size:16.6px;margin:26px 0 9px;color:#20304a}
h4{font-size:15.2px;margin:20px 0 7px;color:var(--ink2)}
h5{font-size:14.2px;margin:16px 0 6px;color:var(--ink2)}
h6{font-size:13.6px;margin:14px 0 6px;color:var(--ink3)}
p{margin:11px 0}
strong{color:#12203a}
em{color:var(--ink2)}
del{color:var(--ink3)}
hr{border:none;border-top:1px dashed #d7e0ee;margin:26px 0}

/* ---- 代码 ---- */
code{background:#f2f5fa;border:1px solid #e7edf7;border-radius:5px;
  padding:1px 5px;font-size:12.9px;color:#1d3a6e;word-break:break-word}
pre.code{background:#f8fafd;border:1px solid var(--line);border-radius:10px;
  padding:12px 15px;overflow-x:auto;margin:13px 0;line-height:1.66}
pre.code code{background:none;border:none;padding:0;font-size:12.7px;color:#26364f;
  white-space:pre;word-break:normal}

/* ---- 引用 ---- */
blockquote{margin:14px 0;padding:9px 16px;background:#f7faff;
  border-left:3px solid var(--blue2);border-radius:0 9px 9px 0;color:var(--ink2)}
blockquote>p{margin:5px 0}
blockquote blockquote{margin:8px 0;background:#fff}

/* ---- 表格 ---- */
.tw{overflow-x:auto;margin:14px 0;border:1px solid var(--line);border-radius:10px}
table{width:100%;border-collapse:collapse;font-size:13.4px;background:#fff}
th{background:#f4f7fb;color:#243449;font-weight:700;text-align:left;
  padding:8px 11px;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:7px 11px;border-bottom:1px solid var(--line2);color:var(--ink2);vertical-align:top}
tbody tr:last-child td{border-bottom:none}
tbody tr:hover td{background:#fbfdff}
td code,th code{font-size:12.4px}

/* ---- 列表 ---- */
ul,ol{margin:11px 0;padding-left:26px}
li{margin:4px 0}
li>ul,li>ol{margin:5px 0}

/* ---- 公式 ---- */
.mathblock{overflow-x:auto;overflow-y:hidden;padding:4px 0;margin:14px 0;text-align:center}
.katex{font-size:1.045em}
.katex-display{margin:0}
.xref{border-bottom:none}
.xref code{background:#eef4ff;border-color:#d3e0fb;color:var(--blue)}
.xref:hover code{background:#e2ecff;border-color:#b9cdf8}
.texerr{background:#fff3f5;color:#b3384c;border:1px solid #f0ccd3;border-radius:5px;
  padding:1px 5px;font-family:ui-monospace,Consolas,monospace;font-size:12.5px}

/* ---- 页脚 ---- */
.foot{margin:26px 0 0;padding-top:14px;border-top:1px dashed var(--line);
  font-size:12.2px;color:var(--ink3);display:flex;flex-wrap:wrap;gap:8px 18px}
.foot a{border-bottom:none}

.mdtip{position:fixed;left:50%;top:64px;transform:translateX(-50%) translateY(-8px);
  background:#1c2534;color:#fff;font-size:13px;line-height:1.6;padding:9px 16px;border-radius:9px;
  box-shadow:0 8px 26px rgba(20,40,80,.28);opacity:0;pointer-events:none;transition:.18s;z-index:60;
  max-width:min(560px,92vw)}
.mdtip.on{opacity:1;transform:translateX(-50%) translateY(0)}
.mdtip b{color:#ffd48a}
.top{position:fixed;right:22px;bottom:22px;width:40px;height:40px;border-radius:50%;
  border:1px solid var(--line);background:#fff;color:var(--ink2);cursor:pointer;
  box-shadow:0 4px 16px rgba(30,60,120,.13);font-size:16px;display:none;z-index:40}
.top:hover{color:var(--blue);border-color:#c7d4ea}
.top.on{display:block}

@media (max-width:900px){
  .wrap{grid-template-columns:minmax(0,1fr);padding:14px 12px 50px}
  .toc{position:static;max-height:none;order:2}
  article{padding:22px 18px 34px}
  .bar .tt{display:none}
}
@media print{
  .bar,.toc,.top{display:none!important}
  body{background:#fff}
  .wrap{display:block;max-width:none;padding:0}
  article{border:none;box-shadow:none;padding:0}
  h2{break-after:avoid}
  table,pre.code,blockquote{break-inside:avoid}
}
"""

JS = r"""
(function(){
  var b=document.getElementById('btnBack');
  if(b) b.addEventListener('click',function(e){
    e.preventDefault();
    if(history.length>1){ history.back(); }
    else { location.href='%BACK%'; }
  });
  /* 铁律 205：.md 一律不作 href 目标（浏览器直开 .md 会乱码，且预览面板下 404）。
     所以「.md 源文件」按钮与正文里的 .md 引用都只报路径、不跳转。 */
  var tip=document.getElementById('mdTip');
  function showPath(p){
    if(!tip) return;
    tip.innerHTML='源文件（不是链接）：<b>'+p+'</b><br>'
      +'用 Typora / Obsidian 打开编辑；浏览器直接打开 .md 会乱码。';
    tip.classList.add('on');
    clearTimeout(tip._t);
    tip._t=setTimeout(function(){ tip.classList.remove('on'); },4200);
  }
  var bm=document.getElementById('btnMd');
  if(bm) bm.addEventListener('click',function(e){
    e.preventDefault(); showPath(bm.getAttribute('data-md'));
  });
  [].slice.call(document.querySelectorAll('.xmd')).forEach(function(s){
    s.addEventListener('click',function(){ showPath(s.getAttribute('data-md')); });
  });
  var t=document.getElementById('btnTop');
  if(t){
    addEventListener('scroll',function(){ t.classList.toggle('on', scrollY>600); },{passive:true});
    t.addEventListener('click',function(){ scrollTo({top:0,behavior:'smooth'}); });
  }
  var links=[].slice.call(document.querySelectorAll('.toc a'));
  var heads=links.map(function(a){ return document.getElementById(a.getAttribute('href').slice(1)); });
  if(!heads.length || !('IntersectionObserver' in window)) return;
  var cur=-1;
  var io=new IntersectionObserver(function(es){
    es.forEach(function(en){
      var i=heads.indexOf(en.target);
      if(en.isIntersecting && i>=0 && i!==cur){
        cur=i;
        links.forEach(function(a){ a.classList.remove('on'); });
        links[i].classList.add('on');
      }
    });
  },{rootMargin:'-70px 0px -72% 0px'});
  heads.forEach(function(h){ if(h) io.observe(h); });
})();
"""

PAGE = u"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="{katex}">
<style>{css}</style>
</head>
<body>
<div class="bar">
  <a class="bk" id="btnBack" href="{backurl}">&larr; 返回</a>
  <div class="tt">{crumb}</div>
  <div class="act">
    <a class="ghost" id="btnMd" data-md="{md}" title="源文件路径（不是链接）—— 用 Typora / Obsidian 打开编辑；IMA 归档的原件在 _raw/">&#11015; .md 源文件</a>
    <a href="javascript:window.print()" title="打印 / 存 PDF">&#128424; 打印</a>
  </div>
</div>

<div class="wrap">
{toc}
<article>
{body}
<div class="foot">
  <span>源文件 <b>{md}</b></span>
  <span>正文 {words} 字 · 公式 {nmath} 处 · {nsec} 节</span>
  <span>由 <b>_build/md2html.py</b> 从 Markdown 自动生成 · {stamp}</span>
</div>
</article>
</div>
<div class="mdtip" id="mdTip"></div>
<button class="top" id="btnTop" title="回到顶部">&#8593;</button>
<script>{js}</script>
</body>
</html>
"""


def make_linkify(src_dir=''):
    """把反引号里的文件名解析成页内相对链接（.md 有同名 .html 就指过去）。

    ⚠ 必须按「源 md 所在目录」解析：归档说明在 00_ima归档/ 下提到
      `keely核心技术与现代声子物理技术对比.html` 时，目标其实在**上一级**，
      以前拿 ROOT 直接拼 ⇒ 判定成存在、生成同级 href ⇒ 死链（2026-10-17 抓到）。
    """
    base = os.path.normpath(os.path.join(ROOT, src_dir)) if src_dir else ROOT

    def fn(name):
        if not os.path.exists(os.path.normpath(os.path.join(base, name))):
            return None
        if name.lower().endswith('.md'):
            alt = name[:-3] + '.html'
            if os.path.exists(os.path.normpath(os.path.join(base, alt))):
                return alt
            return None
        return name
    return fn


MDX_RE = re.compile(r'<a href="([^"]+?\.md)"\s+data-md="1">(.*?)</a>', re.S)


def resolve_md_links(html, src_name):
    """SOUL 铁律 205：.md 不得作 href 目标。逐个判断怎么处理：

    - 目标有同名 .html（同目录）⇒ 改指 .html，正常可点（本目录 01–08 就是这种）。
    - 目标只有 .md（常见于跨目录、别人的项目）⇒ 降级成「路径标注」：
      虚线下划线 + 右上角 superscript `md`，悬停显示完整路径，点击弹提示条。
      这种文件在浏览器里本来就打不开（乱码 / 预览面板 404），做成链接是骗人。

    信息不丢，链接不假。
    """
    src_dir = os.path.dirname(src_name)

    def fn(m):
        url, text = m.group(1), m.group(2)
        frag = ''
        if '#' in url:
            url, frag = url.split('#', 1)
            frag = '#' + frag
        alt = url[:-3] + '.html'
        if os.path.exists(os.path.normpath(os.path.join(ROOT, src_dir, alt))):
            return '<a href="%s%s">%s</a>' % (alt, frag, text)
        return ('<span class="xmd" data-md="%s" title="%s">%s</span>'
                % (url, u'跨目录 .md 源文件（不是网页），用 Typora / Obsidian 打开：' + url, text))

    return MDX_RE.sub(fn, html)


def build_toc(headings):
    if len(headings) < 3:
        return ''
    h = ['<nav class="toc"><div class="h">目录</div>']
    for x in headings:
        cls = 'lv3' if x['lv'] == 3 else 'lv2'
        h.append('<a class="%s" href="#%s" title="%s">%s</a>'
                 % (cls, x['id'], x['text'].replace('"', '&quot;'), x['text']))
    h.append('</nav>')
    return '\n'.join(h)


def first_title(html):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
    if not m:
        return '(未命名文档)'
    return re.sub(r'<[^>]+>', '', m.group(1)).strip()


def plain_len(html):
    t = re.sub(r'<[^>]+>', '', html)
    t = re.sub(r'\s+', '', t)
    return len(t)


# ---------------------------------------------------------------- 主流程

def main(argv):
    if '--css' in argv:
        n = sync_katex()
        print('KaTeX 资源已刷新：%d 个 woff2 字体' % n)
        return 0

    os.makedirs(os.path.join(ROOT, '_katex'), exist_ok=True)
    if not os.path.exists(os.path.join(ROOT, '_katex', 'katex.min.css')):
        sync_katex()

    names = [a for a in argv[1:] if not a.startswith('-')] or DEFAULT_FILES
    parsed = []
    for name in names:
        src = os.path.join(ROOT, name)
        text = io.open(src, encoding='utf-8').read()
        html, ctx = mdparse.parse(text, mdparse.Ctx(linkify=make_linkify(os.path.dirname(name))))
        parsed.append((name, html, ctx))
        print('  解析 %-34s 标题%-3d 公式%-4d  HTML %d KB'
              % (name, len(ctx.headings), len(ctx.formulas), len(html) // 1024))

    # 一次性批量渲染所有公式
    flat, bounds = [], []
    for name, html, ctx in parsed:
        start = len(flat)
        flat.extend(ctx.formulas)
        bounds.append((start, len(flat)))
    rendered = render_tex(flat)
    print('  KaTeX 预渲染 %d 个公式' % len(rendered))
    bad = sum(1 for r in rendered if 'texerr' in r or 'katex-error' in r)
    if bad:
        print('  ⚠ 渲染失败 %d 个' % bad)

    stamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    for (name, html, ctx), (a, b) in zip(parsed, bounds):
        body = resolve_md_links(mdparse.substitute(html, rendered[a:b]), name)
        title = first_title(html)
        stem = os.path.splitext(name)[0]
        # ⚠ 不能用 str.format：模板里的 CSS 本身全是花括号，会把占位符解析搞崩
        odir = out_dir_of(name)
        depth = 0 if not odir else odir.count('/') + 1
        pref = '../' * depth
        vals = {
            'title': mdparse.esc(title),
            'css': CSS,
            'js': JS.replace('%BACK%', pref + BACK_FALLBACK),
            'backurl': pref + BACK_FALLBACK,
            'katex': pref + '_katex/katex.min.css',
            'mdurl': os.path.basename(name),
            'back': BACK_FALLBACK,
            'md': name,
            'crumb': u'<b>%s</b>' % mdparse.esc(stem),
            'toc': build_toc(ctx.headings),
            'body': body,
            'words': plain_len(body),
            'nmath': len(ctx.formulas),
            'nsec': len(ctx.headings),
            'stamp': stamp,
        }
        out = PAGE
        for k, v in vals.items():
            out = out.replace('{' + k + '}', u'%s' % v)
        odir = out_dir_of(name)
        stem = os.path.basename(stem)          # 去掉子目录，输出到 odir 下
        dst = os.path.join(ROOT, odir, stem + '.html')
        with io.open(dst, 'w', encoding='utf-8', newline='\r\n') as f:
            f.write(out)
        rel = (odir + '/' + stem + '.html') if odir else (stem + '.html')
        print('  → %-46s %6.1f KB' % (rel, len(out.encode('utf-8')) / 1024.0))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
