# -*- coding: utf-8 -*-
"""补丁172：q 档下盘也接 slip 径向滑移（与 22_/27_ 全档同源）。
   q 档走蛋形分支(L3300)，相位在 _ph 里注入；下盘加 -slip·ρ·θ（ρ=i/NI 归一化进度）。"""
import io
P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
src = io.open(P, encoding='utf-8', newline='').read()
lines = []

def R(s):
    return repr(s)

def rep(old, new, tag):
    lines.append("rep(%s, %s, '%s')" % (R(old), R(new), tag))

rep("          var _ph = -_earm * thv[j] + (_up ? 0 : armPhase0());  /* 补丁141：下盘 sin 外盘 θ=0 也随臂数变 */",
"""          var _ph = -(_earm + (_up ? 0 : (P.slip || 0)*(i/NI))) * thv[j] + (_up ? 0 : armPhase0());  /* 补丁141+170：下盘局部臂数=arm+slip·ρ，径向滑移错相；θ=0 仍0 */""", 'p172-qslip')

marker = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if src.count(marker) != 1:
    raise SystemExit('write marker %d' % src.count(marker))
block = "\n# ===== 补丁172：q 档下盘接 slip 径向滑移 =====\n" + "\n".join(lines) + \
        "\nprint('  + 补丁172：q 档下盘也接 slip（臂数 arm+slip·ρ），三档错相全同源')\n"
src = src.replace(marker, block + marker)
io.open(P, 'w', encoding='utf-8', newline='').write(src)
print('PATCH172_OK', len(src))
