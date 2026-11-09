# -*- coding: utf-8 -*-
"""patch_egg_mn_diag_20261105.py —— 把 seedFor / lamNow 挂到 __egg（诊断与探针入口）

理由：mnCalib 只用 seedFor(0) 一个起点，出问题时要能 dump 它的轨迹；
探针要能验证「T_ρ 对 dt 不敏感」也必须能自己积分。都靠这两个入口。
"""
import io
import os
import shutil

SRC = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"

s = io.open(SRC, 'r', encoding='utf-8').read()
orig = len(s)

ANCHOR = "    integrateP:integrateP,PHI:PHI,KG:KG,KE:KE,"
assert s.count(ANCHOR) == 1, s.count(ANCHOR)

ADD = (ANCHOR + "\n"
       "    /* v9.45：λ 只读入口（诊断 / 探针 dump 轨迹用；seedFor 早已导出） */\n"
       "    lam:function(){return lamNow;},")

out = s.replace(ANCHOR, ADD, 1)
assert out != s
assert out.count('lam:function(){return lamNow;}') == 1
# 复核：不动任何其它行
assert len(out) - orig == len(ADD) - len(ANCHOR), (len(out) - orig, len(ADD) - len(ANCHOR))

TMP = SRC + '.tmp'
io.open(TMP, 'w', encoding='utf-8', newline='\n').write(out)
chk = io.open(TMP, 'r', encoding='utf-8').read()
assert 'lam:function(){return lamNow;}' in chk
assert len(chk) == len(out)
shutil.copyfile(TMP, SRC)
os.remove(TMP)
print('ok', orig, '->', os.path.getsize(SRC))
