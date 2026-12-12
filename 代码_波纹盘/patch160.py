# -*- coding: utf-8 -*-
"""补丁160：q 档 arm>0 圆柱孔边未锁死（holeSD=0.0011）的根因修复

verify_p159b.mjs 实证：
  q  D40 a6: holeMin=0.108 holeMax=0.1111 holeSD=0.0011  ← 漏锁
  p22/p27  : holeSD=0（本就恒半径，不受影响）

根因：q 档 _rmod[i=0,j] 用 eggPt(_tt,...)*_mod 重算，Rcyl 附近随 θ 起伏；
补丁159 的 onCyl=(r<=Rcyl+eps) 只锁住 ≤Rcyl 的点，>Rcyl 的孔边点漏锁。

修法：在 _rmod 生成循环里，i==0 且 D柱主导(_rCyl>_r0v) 时把孔边圈半径严格钉到 Rcyl；
同时 HH 不变（孔壁上沿高度随波形起伏是允许的，判据是半径恒定=垂直圆柱面）。
D柱=0 时 _r0v 主导，i=0 保留原 r₀ 漏斗孔语义。
"""
import io
GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(MARK) == 1

edits = []
edits.append(('p160-pin-hole-ring',
"          if (_p){\n"
"            _rmod[i*NJ+j] = (_aa2*_p.x*_mod)/_sc2;\n"
"            HH[i*NJ+j] = P.zex*(_aa2*_p.y*_mod - _y02)/_sc2;\n"
"          } else {\n"
"            _rmod[i*NJ+j] = rr[i]; HH[i*NJ+j] = P.zex*zzT[i];\n"
"          }",
"          if (_p){\n"
"            _rmod[i*NJ+j] = (_aa2*_p.x*_mod)/_sc2;\n"
"            HH[i*NJ+j] = P.zex*(_aa2*_p.y*_mod - _y02)/_sc2;\n"
"          } else {\n"
"            _rmod[i*NJ+j] = rr[i]; HH[i*NJ+j] = P.zex*zzT[i];\n"
"          }\n"
"          /* ★ 补丁160：D柱主导时把孔边圈(i=0)半径严格钉到 Rcyl —— 垂直圆柱面。\n"
"             补丁159 的 onCyl 只锁 ≤Rcyl 的点，_rmod 起伏到 >Rcyl 的孔边点漏锁 ⇒ holeSD=0.0011。\n"
"             这里在源头钉死 i=0 圈；HH 不动（孔壁上沿随波形起伏 OK，判据是半径恒定）。\n"
"             D柱=0(_rCyl=0) 时不触发，r₀ 漏斗孔语义原样保留。 */\n"
"          if (i === 0 && _rCyl > _r0v + 1e-9) _rmod[i*NJ+j] = _rCyl;"))

lines = ["# ===== 补丁160：q 档 arm>0 孔边圈钉到 Rcyl，根治圆柱孔 holeSD≠0 ====="]
for tag, old, new in edits:
    lines.append("rep(%s,\n    %s, '%s')" % (repr(old), repr(new), tag))
lines.append("print('  + 补丁160：q档 arm>0 孔边圈严格钉到 Rcyl，圆柱孔 holeSD=0（与 p22/p27 一致）')")
lines.append("")
s = s.replace(MARK, "\n".join(lines) + "\n" + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('[补丁160] 追加', len(edits), '条 rep')
