# -*- coding: utf-8 -*-
"""补丁183：彻底删掉摆线1/t 的「调制强度滑条」(p180) 与「降频按钮」(p182)，
   hyp 档固定为纯 1/t：h(t)=t₀/t。p22/p27 共用 newFamAmp，一次改动两档同时生效。

   做法：本生成器里 p180/p182 各注入了一整段 rep(...) 语句（写 OUT 之前）。
   直接删掉这两段连续块 = 产物回到 p178/179 状态（无 ham/freq、无滑条、无按钮），
   再追加一条 rep 把 hyp 里残留的固定 0.25 调制改成纯 t₀/t。
   幂等：用 _P183_MARK 守卫；块必须各自恰好命中一次。"""
import io
P = '_gen_egd_page.py'
gen = io.open(P, encoding='utf-8').read()
if '_P183_MARK' in gen:
    raise SystemExit('[p183 已注入]')

# --- 1) 删除 p180 块（从块头到 _P180_MARK 那行 print 结束，含其后的空行） ---
h180 = "# ===== 补丁180：摆线1/t 调制强度滑条 h∈[0,0.60] 默认0.25 =====\n"
t180 = "_P180_MARK = True\nprint('  + 补丁180：摆线1/t 加调制强度滑条 h∈[0,0.60] 默认0.25，0=纯1/t；存档带 ham')\n\n"
i180 = gen.find(h180)
j180 = gen.find(t180)
if gen.count(h180) != 1 or gen.count(t180) != 1 or i180 < 0 or j180 < i180:
    raise SystemExit('[p183 删p180块锚点失败] h=%d t=%d i=%d j=%d' % (gen.count(h180),gen.count(t180),i180,j180))
gen = gen[:i180] + gen[j180+len(t180):]
print('  + p183 删除补丁180块 %d 字节' % (j180+len(t180)-i180))

# --- 2) 删除 p182 块 ---
h182 = "# ===== 补丁182：摆线1/t 降频可选项 f∈{2,1} 默认2（原式逐位不变） =====\n"
t182 = "_P182_MARK = True\nprint('  + 补丁182：摆线降频 f∈{2,1} 默认2，仅 hyp 显示；存档带 freq')\n\n"
i182 = gen.find(h182)
j182 = gen.find(t182)
if gen.count(h182) != 1 or gen.count(t182) != 1 or i182 < 0 or j182 < i182:
    raise SystemExit('[p183 删p182块锚点失败] h=%d t=%d i=%d j=%d' % (gen.count(h182),gen.count(t182),i182,j182))
gen = gen[:i182] + gen[j182+len(t182):]
print('  + p183 删除补丁182块 %d 字节' % (j182+len(t182)-i182))

# --- 3) 追加 rep：hyp 固定 0.25 调制 → 纯 t₀/t（删块后产物里是 p178 的固定式） ---
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if gen.count(MARK) != 1:
    raise SystemExit('[p183 写OUT锚点失败]')

block = "\n# ===== 补丁183：摆线1/t 纯 1/t（删 p180 调制滑条 / p182 降频按钮） =====\n"
reps = [
    # h 函数：0.25cos·sin 调制整段删掉
    ("    function h(tt){ return (tlo/tt)*(1 + 0.25*Math.cos(3*Math.PI/4 - tt)*Math.sin(2*tt)); }",
     "    function h(tt){ return tlo/tt; }   /* ★ 补丁183：纯 1/t，无调制；师示 2026-12-12 */",
     'p183-hyp-pure'),
]
# title 在生成器源码里是字面量（2 处完全相同），直接在源码替换，不走产物 rep
OLD_TITLE = 'data-a="hyp" title="补丁177：16_显式1/t 摆线衰减 (t₀/t)·[1+0.25cos(3π/4−t)sin2t]，起点归一。">摆线1/t</button>'
NEW_TITLE = 'data-a="hyp" title="补丁183：16_显式1/t 摆线衰减 纯 t₀/t（无调制），起点归一。">摆线1/t</button>'
if gen.count(OLD_TITLE) != 2:
    raise SystemExit('[p183 title 锚点失败] count=%d' % gen.count(OLD_TITLE))
gen = gen.replace(OLD_TITLE, NEW_TITLE)
print('  + p183 改 title 2 处')

for old, new, tag in reps:
    block += "rep(%r, %r, '%s')\n" % (old, new, tag)
block += ("_P183_MARK = True\n"
          "print('  + 补丁183：删调制滑条/降频按钮，摆线1/t 固定纯 1/t（p22/p27）')\n\n")
gen = gen.replace(MARK, block + MARK)
io.open(P, 'w', encoding='utf-8', newline='\n').write(gen)
print('p183 注入 rep %d 条，生成器字节 %d' % (len(reps), len(gen.encode('utf-8'))))
