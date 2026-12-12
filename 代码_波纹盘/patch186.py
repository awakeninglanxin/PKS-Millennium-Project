# -*- coding: utf-8 -*-
"""补丁186：三档视图「七轴最优」预设按钮（各档搜自己强项，clr>=0.8 三档统一约束，q 档另加 ex>=0.8，D=180 锁定）
   师示：把「最好」拆成七把尺子；三档各一个最优方案按钮；出口缝>=0.8、收敛率越大越好、D=180 可比。
   搜索结果（CDP 实测 E:/Temp/eggfig/search_final.mjs）：
     q  ¼弧      α3(1.796/0.796)+外二(1.90/0.8664)+a1.14  clr0.86 ex2.389 ratio3.65 P40.96
     p22 22_外乘  B=1.667 amp=off N=5                      clr0.86 P12.0
     p27 27_内化  N=7 amp=eqana                            clr0.86 P22.0   （只有 eqana clr>=0.8）
"""
import io, os
B = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(B, '_gen_egd_page.py')
H = os.path.join(B, 'AAA_双波纹盘_EGD蛋对偶相位场_实验台.html')
gen = io.open(P, encoding='utf-8').read()
assert '_P186_MARK' not in gen, 'p186 已注入'

html = io.open(H, encoding='utf-8').read()
a = html.index('var PRESETS = [')
b = html.index('\n];', a) + 3
OLD_BLOCK = html[a:b]
assert OLD_BLOCK.count("剖 90° 看通道") == 1

# ---- 三条新预设：复用 PRESETS 的 v(P.*) / e(EQQ_*) 机制，新增 view/p22/p27 字段 ----
NEW3 = r'''  /* ★ 补丁186：三档「七轴最优」——各档搜自己强项，约束 clr>=0.8（D=180 锁定可比） */
  {t:'★ 七轴最优 · ¼弧', view:'q',
   v:{Dmm:180},
   e:{bt:1.796394671839745,kt:0.796394671839745,bs:1.90,ks:0.8664,a:1.14,d:1,shift:0,triKey:'a3',gKey:'k2',goldOn:false},
   n:'补丁186 七轴最优（CDP 实测）：¼弧档调上盘 α3 + 外盘第二组 + a=1.14 → 收敛率 en/ex=3.65、出口缝 ex=2.389mm、真实最小缝 clr=0.86mm（D=180 锁定）。硬约束 clr>=0.8 且 ex>=0.8；收敛率越大越好。电荷功率 P≈40.96mW。点击自动切到 ¼弧对照视图。'},
  {t:'★ 七轴最优 · 22_外乘', view:'p22',
   v:{Dmm:180},
   p22:{N:5,B:5/3,K:2/3,AMP:'off'},
   n:'补丁186 七轴最优（CDP 实测）：22_ 外乘档在 B=5/3、amp=off、N=5 时真实最小缝 clr=0.86mm（该档上限，受 qGapAt 0.86 钳位，36/45 组合并列）、电荷功率 P≈12.0mW。clr>=0.8；D=180 锁定。点击自动切到 22_ 外乘视图。'},
  {t:'★ 七轴最优 · 27_内化', view:'p27',
   v:{Dmm:180},
   p27:{N:7,AMP:'eqana'},
   n:'补丁186 七轴最优（CDP 实测）：27_ 内化档仅解析式 eqana 使真实最小缝 clr=0.86mm（其余 off/pow/eqvol 为负=互穿，15 组仅 3 组合格）、P≈22.0mW。N=7。clr>=0.8；D=180 锁定。点击自动切到 27_ 内化视图。'},
'''
NEW_BLOCK = OLD_BLOCK[:-2].rstrip() + ',\n' + NEW3 + '];'

# ---- onclick：在写 P.* / EQQ_* 之后、buildUI 之前，处理 view / p22 / p27 ----
OLD_CLICK = "  b.onclick = function(){\n    var p = PRESETS[+b.getAttribute('data-i')], v = p.v || {}, e = p.e || {}, k;"
NEW_CLICK = r'''  b.onclick = function(){
    var p = PRESETS[+b.getAttribute('data-i')], v = p.v || {}, e = p.e || {}, k;
    /* ★ 补丁186：七轴最优按钮——先切视图 + 写档内参数，再走原有 EQQ 与 P 应用链 */
    if (p.view){
      var vb = document.querySelector('#eggView button[data-v="'+p.view+'"]');
      if (vb && !vb.classList.contains('on')) vb.click();
    }
    if (p.p22){
      if (p.p22.N !== undefined) P22_N = p.p22.N;
      if (p.p22.B !== undefined) P22_B = p.p22.B;
      if (p.p22.K !== undefined) P22_K = p.p22.K;
      if (p.p22.AMP !== undefined){
        P22_AMP = p.p22.AMP;
        var ab = document.querySelector('#eggP22A button[data-a="'+p.p22.AMP+'"]');
        if (ab) ab.click();
      }
    }
    if (p.p27){
      if (p.p27.N !== undefined) P27_N = p.p27.N;
      if (p.p27.AMP !== undefined){
        P27_AMP = p.p27.AMP;
        var a7 = document.querySelector('#eggP27A button[data-a="'+p.p27.AMP+'"]');
        if (a7) a7.click();
      }
    }'''
assert html.count(OLD_CLICK) == 1, 'onclick anchor %d' % html.count(OLD_CLICK)

# 用 repr 序列化，零转义风险，追加到写 OUT 前
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert gen.count(MARK) == 1, 'OUT mark %d' % gen.count(MARK)
block = (
    "\n# ===== 补丁186：三档七轴最优预设按钮（各档搜强项；clr>=0.8；q 另加 ex>=0.8；D=180） =====\n"
    "rep(%r, %r, 'p186-presets')\n"
    "rep(%r, %r, 'p186-onclick')\n"
    "_P186_MARK = True\n"
    "print('  + 补丁186：三档七轴最优预设按钮')\n\n"
) % (OLD_BLOCK, NEW_BLOCK, OLD_CLICK, NEW_CLICK)
gen = gen.replace(MARK, block + MARK, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(gen)
print('注入完成，生成器字节', len(gen.encode('utf-8')))
