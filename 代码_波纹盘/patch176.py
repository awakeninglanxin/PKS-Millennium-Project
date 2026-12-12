# -*- coding: utf-8 -*-
"""补丁176（师示 2026-12-12 11:02）：解析式档 n 控制波纹个数。
根因（CDP 实证）：p27secE（解析式截面）完全不含 P27_N(n) —— 它只用 κ/起点/t 量程；
    原式档 p27sec 才有 off=p27off(N)。故解析式档拖 n=9→1，2D/3D 波纹峰数不变。
修法：中心线相位用 nEff = clamp(n/9, 1/9, 16/9) 乘 sin/cos 参数（n=9 时 nEff=1 逐位不变）。
    · 判别式 d0=bb²−4k 仍用原 t ⇒ κ 恒定、消尖点性质不动；
    · 等体积缝宽 g=C/w 只受 w(ρ) 管，与相位无关 ⇒ 每环体积相等不变；
    · 沙盒实证峰数 n=1→1、n=5→6、n=9→10，invalid=0。
只改 p27secE，原式档与各 amp 分派不动。"""
import io
P = '_gen_egd_page.py'
s = io.open(P, encoding='utf-8').read()

def rep(old, new, tag):
    global s
    c = s.count(old)
    if c != 1:
        raise SystemExit('[p176 锚点失败] %s 命中 %d 次' % (tag, c))
    s = s.replace(old, new)

# 锚点1：p27secE 里 sin/cos 相位（原式 sin(t)/cos(t)）
rep("var d0 = bE*bE - 4*kE; if (!(d0>0)) return null;\\n  var ss = bE*bE - 4*kE*Math.cos(t); if (!(ss>0)) return null;",
    "var d0 = bE*bE - 4*kE; if (!(d0>0)) return null;\\n  /* ★ 补丁176：解析式档 n 控波纹个数 —— 相位乘子 nEff=n/9（n=9 逐位原式）。\\n"
    "     d0 判别式仍用原 t ⇒ κ 恒定、消尖点不动；w(ρ) 不含相位 ⇒ 等体积 g·w=C 不变。 */\\n"
    "  var nEff = Math.max(1/9, Math.min(16/9, P27_N/9));\\n"
    "  var ss = bE*bE - 4*kE*Math.cos(t*nEff); if (!(ss>0)) return null;",
    'p176-cos')

rep("var aa = TA_*(2*Math.sin(t)/(bE+r3)), bb = TA_*(mU*t1+t2);",
    "var aa = TA_*(2*Math.sin(t*nEff)/(bE+r3)), bb = TA_*(mU*t1+t2);   /* ★ 补丁176：相位 nEff */",
    'p176-sin')

# 若生成器里 var 名不同（aa/bbv 也许是别的），上面锚点会失败；下面 print 提示重放顺序
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('  + 补丁176：解析式档 n 控制波纹个数（相位 nEff=n/9，n=9 逐位原式；d0/等体积不动）')
