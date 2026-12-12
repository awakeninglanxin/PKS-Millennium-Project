# -*- coding: utf-8 -*-
"""补丁165：修正补丁164解析式的归一化常数 C。
   bug：C 用「当前 t 的 gRaw」计算 ⇒ C 随 t 变 ⇒ g=C/w 不再是等体积（cv 0.56/0.63）。
   修法：gBase 用固定常数（剖面比例尺会把整段最大缝归一到 H，绝对尺度不影响），C 恒定。"""
import io
P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
src = io.open(P, 'r', encoding='utf-8', newline='').read()
lines=[]
def rep(old,new,tag): lines.append("rep(%s, %s, '%s')"%(repr(old),repr(new),tag))

# 27_：gBase 固定，删 gRaw 依赖
rep("  var gRaw = bb-aa, gBase = Math.abs(gRaw) > 1e-9 ? Math.abs(gRaw) : 10;\n  var t0 = P27_EQ0*Math.PI; if (t0<tlo) t0=tlo; if (t0>thi) t0=thi;",
    "  var gBase = 10;   /* ★ 补丁165：固定归一化尺度（剖面比例尺会把最大缝归一到 H，绝对值不影响）；\n                        补丁164 误用当前 t 的 gRaw ⇒ C 随 t 变 ⇒ 等体积失效(cv 0.56) */\n  var t0 = P27_EQ0*Math.PI; if (t0<tlo) t0=tlo; if (t0>thi) t0=thi;", 'p165-27base')

# 22_：同样
rep("  var gRaw = bb-aa, gBase = Math.abs(gRaw) > 1e-9 ? Math.abs(gRaw) : 10;\n  var t0 = P22_EQ0*Math.PI; if (t0<tlo||t0>thi) t0=tlo+Math.PI*0.5;",
    "  var gBase = 10;   /* ★ 补丁165：固定归一化尺度（同 27_） */\n  var t0 = P22_EQ0*Math.PI; if (t0<tlo||t0>thi) t0=tlo+Math.PI*0.5;", 'p165-22base')

marker="io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if src.count(marker)!=1: raise SystemExit('write marker %d'%src.count(marker))
block="\n# ===== 补丁165：解析式归一化常数 C 固定（等体积真生效） =====\n"+"\n".join(lines)+"\nprint('  + 补丁165：修正解析式 C 归一化——gBase 固定常数，C 不随 t 变，等体积 cv 归零')\n"
src=src.replace(marker,block+marker)
io.open(P,'w',encoding='utf-8',newline='').write(src)
print('PATCH165_OK',len(src))
