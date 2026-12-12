# -*- coding: utf-8 -*-
"""补丁148：师示 2026-12-11 删除三个不用的视图档 p30/p27q/p31。
只删三档相关注入，保留补丁144 同时打入的 p22->22_外乘 改名 与 p27_内化 档，
完全不动补丁145/146/147 的平移、r0、双蓝线修复。
生成器源码就地改写；备份已由外部 cp 到 .bak_before_p148。"""
import io

GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
before = len(s)

def rep(old, new, tag):
    global s
    c = s.count(old)
    if c != 1:
        raise SystemExit('[锚点失败] %s 命中 %d 次\n%r' % (tag, c, old[:120]))
    s = s.replace(old, new)

def cut(a, b, tag):
    global s
    if s.count(a) != 1:
        raise SystemExit('[起点失败] %s 命中 %d 次' % (tag, s.count(a)))
    if s.count(b) != 1:
        raise SystemExit('[终点失败] %s 命中 %d 次' % (tag, s.count(b)))
    i, j = s.index(a), s.index(b)
    if j <= i:
        raise SystemExit('[顺序失败] %s' % tag)
    s = s[:i] + s[j:]

# 1) 视图按钮：删 p30/p27q/p31 三个 button，保留 q/p22 外乘/p27 内化
rep(
    "'''<span class=\"ebseg\" id=\"eggView\"><button type=\"button\" data-v=\"q\" class=\"on\">¼弧对照</button><button type=\"button\" data-v=\"p22\">22_ 外乘</button><button type=\"button\" data-v=\"p27\">27_ 内化</button><button type=\"button\" data-v=\"p30\">30_ 四组</button><button type=\"button\" data-v=\"p27q\">27_ 螺旋</button><button type=\"button\" data-v=\"p31\">31_ 偏心波</button></span>''',",
    "'''<span class=\"ebseg\" id=\"eggView\"><button type=\"button\" data-v=\"q\" class=\"on\">¼弧对照</button><button type=\"button\" data-v=\"p22\">22_ 外乘</button><button type=\"button\" data-v=\"p27\">27_ 内化</button></span>''',",
    'p148-btn')

# 2) drawEgg 分派：删三行 if，保留 p22/p27
rep("""
  if (EGG_VIEW === 'p30'){ drawEggP30(); return; }  /* 30_ 四组旋转（补丁144）*/
  if (EGG_VIEW === 'p27q'){ drawEggP27Q(); return; }  /* 27_ 四象限螺旋（补丁144）*/
  if (EGG_VIEW === 'p31'){ drawEggP31(); return; }  /* 31_ 偏心旋转侧面波（补丁144）*/""", '', 'p148-dispatch')

# 3) classList：删补丁144 的 new3/p30on，保留 p22on/p27on
rep("""
        /* 补丁144：三新档是固定参数的参数曲线，藏掉所有专属控件与 eggOnly */
        var new3 = (EGG_VIEW === 'p30' || EGG_VIEW === 'p27q' || EGG_VIEW === 'p31');
        eb.classList.toggle('p30on', new3);""", '', 'p148-cls')

# 4) 副标题：删补丁144 的三档 if 链覆盖，保留 q/p22/p27 三元
rep("""
      /* 补丁144：三新档副标题（用 if 链覆盖，避免深层三元括号） */
      if (EGG_VIEW === 'p30') sb.textContent = '30_ 四组旋转 · middle + 90°×4';
      else if (EGG_VIEW === 'p27q') sb.textContent = '27_ 四象限螺旋 · (x(t),y(t))';
      else if (EGG_VIEW === 'p31') sb.textContent = '31_ 偏心旋转侧面波 · 椭圆族 + 侧面波';""", '', 'p148-sub')

# 5) 三套绘图函数整体（p30/p30sec/drawEggP30/drawEggP27Q/drawEggP31）：整块切断，
#    保留 profSrcOf() 与 p27off()（src1/src2 依赖 profSrcOf）
cut("/* ================= 补丁144：三套",
    "/* 当前视图 → 剖面源", 'p148-funcs')
rep('/* 当前视图 → 剖面源（三档一次说清，事件里不再各写一遍三元） */',
    '/* 当前视图 → 剖面源（事件里不再各写一遍三元） */', 'p148-profsrc-comment')

# 6) CSS：删 .p30on 选择器，保留 .p22on/.p27on
rep("'.eggbox.p22on .eggOnly,.eggbox.p27on .eggOnly,.eggbox.p30on .eggOnly{display:none}', 'p55-css')",
    "'.eggbox.p22on .eggOnly,.eggbox.p27on .eggOnly{display:none}', 'p55-css')", 'p148-css')

io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('patch148 OK %d -> %d bytes (delta %+d)' % (before, len(s), len(s) - before))
