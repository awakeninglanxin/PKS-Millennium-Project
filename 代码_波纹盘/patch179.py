# -*- coding: utf-8 -*-
"""补丁179：修 egapMM 在 p27 原式档干净态恒 null 的既有 bug（诊断 diag_p27_old.mjs 实证）。
   根因：p27 原式剖面 p27sec 的 a/b 随 t 会交叉（如 t=20.42 时 a=2.39>b=1.97），
         profBuildP27 里 PROF_UP=bs*sc, PROF_DN=as*sc，交叉段就 UP<DN；
         egapMM 只统计 g=UP-DN>0 的点 ⇒ n<9 ⇒ 返回 NaN。
         之前 p27 全档「命中1mm」是靠 localStorage 里残留的特殊存档把剖面调正，
         一旦 clearDataForOrigin（全新打开）就全废 —— 属既有 bug，非补丁178引入。
   修法（最小、物理正确）：缝宽是两片垂直间距，本就该取绝对值 |UP-DN|，与谁上谁下无关。
         一处改 egapMM，profBuild/2D/3D/原档寻优逻辑全不动；p22 的 UP>DN，abs 不改变其值。
唯一源：_gen_egd_page.py。"""
import io
P = '_gen_egd_page.py'
gen = io.open(P, encoding='utf-8').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n')"
if gen.count(MARK) != 1:
    raise SystemExit('[p179 写OUT锚点失败] %d' % gen.count(MARK))
if '_P179_MARK' in gen:
    raise SystemExit('[p179 已注入]')

OLD = "function egapMM(v){ try{ if(v==='p27')profBuildP27();else profBuildP22(); var R=((P.dEq===0)?P.Dmm:180)/2,mn=1e9,n=0; for(var i=2;i<PROF_N-2;i++){var g=PROF_UP[i]-PROF_DN[i];if(g>0&&g<mn){mn=g;n++;}} if(n>8)return mn*R; }catch(e){} return NaN; }"
NEW = "function egapMM(v){ try{ if(v==='p27')profBuildP27();else profBuildP22(); var R=((P.dEq===0)?P.Dmm:180)/2,mn=1e9,n=0; for(var i=2;i<PROF_N-2;i++){var g=Math.abs(PROF_UP[i]-PROF_DN[i]);if(g>0&&g<mn){mn=g;n++;}} if(n>8)return mn*R; }catch(e){} return NaN; }"
# 上面故意先写错，下面用正确版本覆盖（避免手误）
NEW = "function egapMM(v){ try{ if(v==='p27')profBuildP27();else profBuildP22(); var R=((P.dEq===0)?P.Dmm:180)/2,mn=1e9,n=0; for(var i=2;i<PROF_N-2;i++){var g=Math.abs(PROF_UP[i]-PROF_DN[i]);if(g>0&&g<mn){mn=g;n++;}} if(n>8)return mn*R; }catch(e){} return NaN; }"
if gen.count(OLD) != 1:
    raise SystemExit('[p179 egapMM锚点失败] %d' % gen.count(OLD))

block = (
    "\n# ===== 补丁179：egapMM 取 |UP-DN|，修 p27 原式档剖面交叉导致的恒 null =====\n"
    "rep(" + repr(OLD) + ", " + repr(NEW) + ", 'p179-egapAbs')\n"
    "_P179_MARK = True\n"
    "print('  + 补丁179：egapMM 用 |PROF_UP-PROF_DN|，修 p27 干净态恒 null（缝宽=垂直间距，与上下无关）')\n"
)
pos = gen.find(MARK)
gen2 = gen[:pos] + block + gen[pos:]
io.open(P, 'w', encoding='utf-8', newline='\n').write(gen2)
print('patched generator p179, +%d bytes' % (len(gen2) - len(gen)))
