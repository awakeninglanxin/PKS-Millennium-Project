# -*- coding: utf-8 -*-
"""补丁178b：切换 amp 档时把包络强度 s 重置为 1（回原曲线）。
   避免上一档寻优得到的 s 泄漏到新档，导致「文案说八度包络、曲线却带别档的 s」。
   导入快照 applyP22/applyP27 会随后恢复各自 envS，不受影响。"""
import io
P = '_gen_egd_page.py'
g = io.open(P, encoding='utf-8').read()
if '_P178B_MARK' in g:
    raise SystemExit('[p178b 已注入]')
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if MARK not in g:
    # 生成器的写 OUT 语句形态可能不同，退回找 write 调用
    import re
    m = [ln for ln in g.split('\n') if 'io.open(OUT' in ln and 'write' in ln]
    raise SystemExit('[p178b 写OUT锚点未在预期形态找到] %r' % m[:3])

def rep(old, new, tag):
    global g
    c = g.count(old)
    if c != 1:
        raise SystemExit('[锚点失败] %s 命中 %d 次' % (tag, c))
    g = g.replace(old, new)

# 关键：生成器里 HTML 是以字符串 s 承载，rep 作用在生成器源码文本上。
# 点击绑定的源码在生成器里是 repr 字符串，直接对源码文本 rep 原样片段。
OLD22 = "    P22_AMP = bv.getAttribute('data-a') || 'pow';\n    syncP22Geo(); drawEgg(); profSync();"
NEW22 = "    P22_AMP = bv.getAttribute('data-a') || 'pow';\n    if (typeof P22_ENVS === 'number') P22_ENVS = 1;   /* ★ 补丁178b：切档回原包络 */\n    syncP22Geo(); drawEgg(); profSync();"
rep(OLD22, NEW22, 'p178b-click22')

OLD27 = "      P27_AMP = bv.getAttribute('data-a') || 'off';\n      push();"
NEW27 = "      P27_AMP = bv.getAttribute('data-a') || 'off';\n      if (typeof P27_ENVS === 'number') P27_ENVS = 1;   /* ★ 补丁178b：切档回原包络 */\n      push();"
rep(OLD27, NEW27, 'p178b-click27')

pos = g.find(MARK)
g2 = g[:pos] + "\n_P178B_MARK = True\nprint('  + 补丁178b：切换 amp 档重置包络强度 s=1')\n" + g[pos:]
io.open(P, 'w', encoding='utf-8', newline='\n').write(g2)
print('patched generator p178b, +%d bytes' % (len(g2) - len(g)))
