# -*- coding: utf-8 -*-
"""补丁166：解析式缝宽量级锚到起点原式缝宽（3D 视觉波纹可见）。
   补丁165 的 gBase=10 固定值使 g 量级过大(153~2366)，剖面比例尺把中心线波纹淹没了。
   改 gBase = 起点原式缝宽 g0 × w0 ⇒ C=g0，g(t0)=g0，g 从 g0 按 1/w 收窄，量级匹配原式。"""
import io
P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
src = io.open(P, 'r', encoding='utf-8', newline='').read()
lines=[]
def rep(old,new,tag): lines.append("rep(%s, %s, '%s')"%(repr(old),repr(new),tag))

# 27_：重排 t0/w0/gBase/C
rep("  var gBase = 10;   /* ★ 补丁165：固定归一化尺度（剖面比例尺会把最大缝归一到 H，绝对值不影响）；\n                        补丁164 误用当前 t 的 gRaw ⇒ C 随 t 变 ⇒ 等体积失效(cv 0.56) */\n  var t0 = P27_EQ0*Math.PI; if (t0<tlo) t0=tlo; if (t0>thi) t0=thi;\n  var w0 = p27EqW(t0,tlo,thi), ws = p27EqW(t,tlo,thi);\n  var C = gBase/Math.max(1e-9,w0), wsm = Math.max(ws,w0);",
    "  var t0 = P27_EQ0*Math.PI; if (t0<tlo) t0=tlo; if (t0>thi) t0=thi;\n  var w0 = p27EqW(t0,tlo,thi), ws = p27EqW(t,tlo,thi);\n  /* ★ 补丁166：缝宽量级锚到起点原式缝宽 ⇒ C=g0，g(t0)=g0，3D 波纹可见且等体积仍成立 */\n  var g0 = p27Gap0(t0); if (!(isFinite(g0) && g0>0)) g0 = 10;\n  var C = g0, wsm = Math.max(ws,w0);", 'p166-27base')

# 22_：同（22_ 起点原式缝宽）
rep("  var gBase = 10;   /* ★ 补丁165：固定归一化尺度（同 27_） */\n  var t0 = P22_EQ0*Math.PI; if (t0<tlo||t0>thi) t0=tlo+Math.PI*0.5;\n  var w0 = p22EqW(t0,tlo,thi), ws = p22EqW(t,tlo,thi);\n  var C = gBase/Math.max(1e-9,w0), wsm = Math.max(ws,w0);",
    "  var t0 = P22_EQ0*Math.PI; if (t0<tlo||t0>thi) t0=tlo+Math.PI*0.5;\n  var w0 = p22EqW(t0,tlo,thi), ws = p22EqW(t,tlo,thi);\n  /* ★ 补丁166：缝宽量级锚到起点原式缝宽（同 27_） */\n  var g0 = p22Gap0(t0); if (!(isFinite(g0) && g0>0)) g0 = 10;\n  var C = g0, wsm = Math.max(ws,w0);", 'p166-22base')

marker="io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if src.count(marker)!=1: raise SystemExit('write marker %d'%src.count(marker))
block="\n# ===== 补丁166：解析式缝宽量级锚到起点原式缝宽（3D 波纹可见） =====\n"+"\n".join(lines)+"\nprint('  + 补丁166：解析式 C 锚到起点原式缝宽 g0，g(t0)=g0，3D 波纹不再被巨大缝宽淹没')\n"
src=src.replace(marker,block+marker)
io.open(P,'w',encoding='utf-8',newline='').write(src)
print('PATCH166_OK',len(src))
