# -*- coding: utf-8 -*-
# 补丁146（师示 2026-12-11 19:41）：N_arm=5 拖 r₀ 时蛋形盘中心底部破面。
# 根因（CDP 实测）：补丁137 的孔壁让母线 rr[i] 从进度 _u0（r=r₀ 处）起采样，
#   但补丁112 的螺旋臂重算 _rmod 时用 _tt = t_max·i/NI（从 t=0 起），两处口径错位：
#   螺旋臂 i=0 取到 t=0（盘心）而非孔边，内圈顶点与孔壁不接 ⇒ 中心底部白破面。
# 修法：螺旋臂 _tt 也走同一进度：_tt = t_max·(_u0 + (1−_u0)·i/NI)。arm=0 或 r₀=0（_u0=0）时逐位不变。
import io

P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(P, encoding='utf-8').read()

def rep(old, new, tag):
    global s
    n = s.count(old)
    assert n == 1, '%s anchor count=%d' % (tag, n)
    s = s.replace(old, new, 1)
    print('  + ' + tag)

if '补丁146' in s:
    print('patch146 already applied, skip')
    raise SystemExit(0)

_old = "          var _tt = (_up ? _tu : _td) * i/NI;"
_new = ("          /* 补丁146：螺旋臂半径必须与孔壁同源 —— 母线从进度 _u0 起，"
        "这里也用同一进度，否则 N_arm>0 且 r₀>0 时内圈从 t=0 起、与孔壁脱开成破面。 */" + chr(92) + "n" +
        "          var _tt = (_up ? _tu : _td) * (_u0 + (1 - _u0)*i/NI);")
rep(_old, _new, 'p146-tt')

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('patch146 applied, chars=', len(s))
