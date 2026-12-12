# -*- coding: utf-8 -*-
"""补丁175b：水路缝 mm 文案统一走剖面真实缝（等体积档 mn/mx 失真修正）。
   注入到生成器末尾，对最终 HTML 文本 s 做 rep（补丁173 同款机制）。"""
import io
P = '_gen_egd_page.py'
g = io.open(P, encoding='utf-8').read()

BLOCK = r'''
# ===== 补丁175b：水路缝 mm 统一剖面真实缝口径 =====
def _r175b(old, new, tag):
    global s
    c = s.count(old)
    if c != 1:
        raise SystemExit('[p175b 锚点失败] %s 命中 %d 次' % (tag, c))

_r175b("function p27Opt(){\n  /* ★ 补丁173：锁定当前 amp 档——只优化本档参数，绝不改 P27_AMP（师示 2026-12-12）。 */\n  var cur = P27_AMP;",
    "/* ★ 补丁175b：同一 t 相位两盘水路缝 mm —— 剖面表真实缝，等体积档唯一正确口径 */\n"
    "function egapMM(v){\n"
    "  try{\n"
    "    if (v==='p27') profBuildP27(); else profBuildP22();\n"
    "    var R=((P.dEq===0)?P.Dmm:180)/2, mn=1e9, n=0;\n"
    "    for(var i=2;i<PROF_N-2;i++){var g=PROF_UP[i]-PROF_DN[i];if(g>0&&g<mn){mn=g;n++;}}\n"
    "    if(n>8) return mn*R;\n"
    "  }catch(e){}\n"
    "  return NaN;\n"
    "}\n"
    "function p27Opt(){\n  /* ★ 补丁173：锁定当前 amp 档——只优化本档参数，绝不改 P27_AMP（师示 2026-12-12）。 */\n  var cur = P27_AMP;", 'helper')

for _tag, _old, _new in [
 ('p27off', "var _gm = (mx0>mn0&&mn0>0)?(mn0/mx0)*_sc0:NaN;",
            "var _gm = egapMM('p27');"),
 ('p27eqana', "' / 最大 ' + kB.mx.toFixed(2) + '，水路缝 ' + (kB.gapmm!=null?kB.gapmm.toFixed(2):'—') +",
              "' / 最大 ' + kB.mx.toFixed(2) + '，水路缝 ' + (isFinite(egapMM('p27'))?egapMM('p27').toFixed(2):'—') +"),
 ('p27last', "' / 最大 ' + best.mx.toFixed(2) + '，水路缝 ' + (best.gapmm!=null?best.gapmm.toFixed(2):'—') +",
             "' / 最大 ' + best.mx.toFixed(2) + '，水路缝 ' + (isFinite(egapMM('p27'))?egapMM('p27').toFixed(2):'—') +"),
 ('p22eqana', "kB2.mx.toFixed(2) + '，水路缝 ' + (kB2.gapmm!=null?kB2.gapmm.toFixed(2):'—') +",
              "kB2.mx.toFixed(2) + '，水路缝 ' + (isFinite(egapMM('p22'))?egapMM('p22').toFixed(2):'—') +"),
 ('p22last', "+'，水路缝 '+(best.gapmm!=null?best.gapmm.toFixed(2):'—')+'mm（目标 1.00mm）'",
             "+'，水路缝 '+(isFinite(egapMM('p22'))?egapMM('p22').toFixed(2):'—')+'mm（目标 1.00mm）'"),
]:
    _r175b(_old, _new, _tag)
print('  + 补丁175b：水路缝 mm 文案统一走剖面真实缝')
'''

MARK = "io.open(OUT, 'w', encoding='utf-8', newline='').write(s)"
if g.count(MARK) != 1:
    raise SystemExit('[p175b 写OUT锚点失败] count=%d' % g.count(MARK))
g = g.replace(MARK, BLOCK + "\n" + MARK)
io.open(P, 'w', encoding='utf-8', newline='\n').write(g)
print('injected p175b')
