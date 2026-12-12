# -*- coding: utf-8 -*-
"""补丁180：给摆线1/t(hyp)档加可调「调制强度」滑条，默认0.25（原式），范围0~0.60，最低可到0(=纯1/t)。
   按 patch178 模式：reps.append((old,new,tag)) → repr 序列化成 rep(...) 语句插到写OUT之前。
   old/new 都是"生成器运行时最终HTML文本"（含真实换行），repr 自动转义。"""
import io
P = '_gen_egd_page.py'
gen = io.open(P, encoding='utf-8').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if gen.count(MARK) != 1:
    raise SystemExit('[p180 写OUT锚点失败]')
if '_P180_MARK' in gen:
    raise SystemExit('[p180 已注入]')

reps = []
def add(old, new, tag):
    reps.append((old, new, tag))

# 1) 全局默认 HAM=0.25（贴着 ENVS 定义之后）
add("var P27_ENVS = 1;   /* ★ 补丁178：新三档包络强度指数 s，A(t)^s；默认 1 逐位不变 */",
    "var P27_ENVS = 1;   /* ★ 补丁178：新三档包络强度指数 s，A(t)^s；默认 1 逐位不变 */\nvar P27_HAM = 0.25;  /* ★ 补丁180：摆线1/t 调制强度 h∈[0,0.60]，默认0.25原式；0=纯1/t */", 'p180-global27')
add("var P22_ENVS = 1;   /* ★ 补丁178：新三档包络强度指数 s，A(t)^s；默认 1 逐位不变 */",
    "var P22_ENVS = 1;   /* ★ 补丁178：新三档包络强度指数 s，A(t)^s；默认 1 逐位不变 */\nvar P22_HAM = 0.25;  /* ★ 补丁180：摆线1/t 调制强度 h∈[0,0.60]，默认0.25原式；0=纯1/t */", 'p180-global22')

# 2) newFamAmp 增第5形参 ham；hyp 分支用 ham
add("function newFamAmp(fam,t,tlo,s){\n  var T = 2*Math.PI, A = 1;",
    "function newFamAmp(fam,t,tlo,s,ham){\n  var T = 2*Math.PI, A = 1;\n  if (!(ham >= 0)) ham = 0.25; ham = Math.max(0, Math.min(0.60, ham));   /* ★ 补丁180：调制强度夹到[0,0.60] */", 'p180-sig')
add("    function h(tt){ return (tlo/tt)*(1 + 0.25*Math.cos(3*Math.PI/4 - tt)*Math.sin(2*tt)); }",
    "    function h(tt){ return (tlo/tt)*(1 + ham*Math.cos(3*Math.PI/4 - tt)*Math.sin(2*tt)); }   /* ★ 补丁180：0.25→ham */", 'p180-ham')

# 3) dispatch 传 HAM
add("  if (isNewAmp(fam)) return newFamAmp(fam, t, P27_LO*Math.PI, P27_ENVS);   /* ★ 补丁177+178 */",
    "  if (isNewAmp(fam)) return newFamAmp(fam, t, P27_LO*Math.PI, P27_ENVS, P27_HAM);   /* ★ 补丁177+178+180 */", 'p180-dispatch27')
add("  if (isNewAmp(P22_AMP)) return newFamAmp(P22_AMP, t, P22_LO*Math.PI, P22_ENVS);   /* ★ 补丁177+178 */",
    "  if (isNewAmp(P22_AMP)) return newFamAmp(P22_AMP, t, P22_LO*Math.PI, P22_ENVS, P22_HAM);   /* ★ 补丁177+178+180 */", 'p180-dispatch22')

# 4) DOM：两组 amp 按钮行后插滑条行（紧跟 Kx 读数做唯一锚）
add('面积阶梯</button></span>\n          <b id="eggP22Kx"',
    '面积阶梯</button></span>\n'
    '        <div class="ebctl" id="eggP22HamRow" style="margin-top:3px;display:none">\n'
    '          <span class="ebl" title="补丁180：摆线1/t调制幅度h。0.25=原式，0=纯1/t(最顺)，0.60=最抖。">摆线调制</span>\n'
    '          <input id="eggP22Ham" type="range" min="0" max="0.60" step="0.01" value="0.25">\n'
    '          <b id="eggP22Hamv">0.25</b>\n'
    '        </div>\n'
    '          <b id="eggP22Kx"', 'p180-dom22')
add('面积阶梯</button></span>\n          <b id="eggP27Kx2"',
    '面积阶梯</button></span>\n'
    '        <div class="ebctl" id="eggP27HamRow" style="margin-top:3px;display:none">\n'
    '          <span class="ebl" title="补丁180：摆线1/t调制幅度h。0.25=原式，0=纯1/t(最顺)，0.60=最抖。">摆线调制</span>\n'
    '          <input id="eggP27Ham" type="range" min="0" max="0.60" step="0.01" value="0.25">\n'
    '          <b id="eggP27Hamv">0.25</b>\n'
    '        </div>\n'
    '          <b id="eggP27Kx2"', 'p180-dom27')

# 5) 滑条绑定
add("  bindP22Geo('eggP22P', 'P22_P');",
    "  bindP22Geo('eggP22P', 'P22_P');\n"
    "  (function(){ var e=document.getElementById('eggP22Ham'); if(e) e.addEventListener('input', function(){ P22_HAM=+e.value; syncP22Geo(); drawEgg(); profSync(); }); })();   /* ★ 补丁180 */", 'p180-bind22')
add("    if (e2) e2.addEventListener('input', function(){ P27_SH = +e2.value; push(); });",
    "    if (e2) e2.addEventListener('input', function(){ P27_SH = +e2.value; push(); });\n"
    "    var e3 = document.getElementById('eggP27Ham');\n"
    "    if (e3) e3.addEventListener('input', function(){ P27_HAM = +e3.value; push(); });   /* ★ 补丁180 */", 'p180-bind27')

# 6) sync：回填 + 仅 hyp 档显示
add("    var ab = document.getElementById('eggP22A');\n    if (ab){\n      var bs = ab.getElementsByTagName('button'), q;\n      for (q = 0; q < bs.length; q++)\n        bs[q].className = (bs[q].getAttribute('data-a') === P22_AMP) ? 'on' : '';\n    }",
    "    var ab = document.getElementById('eggP22A');\n    if (ab){\n      var bs = ab.getElementsByTagName('button'), q;\n      for (q = 0; q < bs.length; q++)\n        bs[q].className = (bs[q].getAttribute('data-a') === P22_AMP) ? 'on' : '';\n    }\n"
    "    /* ★ 补丁180：摆线调制滑条 —— 仅 hyp 档显示 */\n"
    "    if (typeof P22_HAM !== 'number' || !isFinite(P22_HAM)) P22_HAM = 0.25;   /* ★ 首帧守卫：var 声明在后面 */\n"
    "    var hr = document.getElementById('eggP22HamRow');\n"
    "    if (hr) hr.style.display = (P22_AMP === 'hyp') ? '' : 'none';\n"
    "    var hm = document.getElementById('eggP22Ham');\n"
    "    if (hm) hm.value = P22_HAM;\n"
    "    var hv = document.getElementById('eggP22Hamv');\n"
    "    if (hv) hv.textContent = P22_HAM.toFixed(2);", 'p180-sync22')
add("    var ab2 = document.getElementById('eggP27A');",
    "    /* ★ 补丁180：摆线调制滑条 —— 仅 hyp 档显示 */\n"
    "    if (typeof P27_HAM !== 'number' || !isFinite(P27_HAM)) P27_HAM = 0.25;   /* ★ 首帧守卫 */\n"
    "    var h2r = document.getElementById('eggP27HamRow');\n"
    "    if (h2r) h2r.style.display = (P27_AMP === 'hyp') ? '' : 'none';\n"
    "    var h2m = document.getElementById('eggP27Ham');\n"
    "    if (h2m) h2m.value = P27_HAM;\n"
    "    var h2v = document.getElementById('eggP27Hamv');\n"
    "    if (h2v) h2v.textContent = P27_HAM.toFixed(2);\n"
    "    var ab2 = document.getElementById('eggP27A');", 'p180-sync27')

# 7) 存档 save / apply
add("        {amp:P22_AMP, p:P22_P, envS:P22_ENVS, txt:r}); } catch (e){}   /* ★ 补丁178 */",
    "        {amp:P22_AMP, p:P22_P, envS:P22_ENVS, ham:P22_HAM, txt:r}); } catch (e){}   /* ★ 补丁178+180 */", 'p180-save22')
add("        {amp:P27_AMP, p:P27_P, sh:P27_SH, eq0:P27_EQ0, envS:P27_ENVS, txt:r}); } catch (e){}   /* ★ 补丁178 */",
    "        {amp:P27_AMP, p:P27_P, sh:P27_SH, eq0:P27_EQ0, envS:P27_ENVS, ham:P27_HAM, txt:r}); } catch (e){}   /* ★ 补丁178+180 */", 'p180-save27')
add("      if (typeof s.envS === 'number' && s.envS > 0) P22_ENVS = s.envS;   /* ★ 补丁178 */",
    "      if (typeof s.envS === 'number' && s.envS > 0) P22_ENVS = s.envS;   /* ★ 补丁178 */\n"
    "      if (typeof s.ham === 'number' && s.ham >= 0) P22_HAM = s.ham;   /* ★ 补丁180 */", 'p180-apply22')
add("      if (typeof s.envS === 'number' && s.envS > 0) P27_ENVS = s.envS;   /* ★ 补丁178 */",
    "      if (typeof s.envS === 'number' && s.envS > 0) P27_ENVS = s.envS;   /* ★ 补丁178 */\n"
    "      if (typeof s.ham === 'number' && s.ham >= 0) P27_HAM = s.ham;   /* ★ 补丁180 */", 'p180-apply27')

# 8) 2D 文案：hyp 档显示 ham 值
add("  g.fillText('amp ' + (isNewAmp(P22_AMP) ? (newAmpName(P22_AMP) + ' s=' + P22_ENVS.toFixed(2))",
    "  g.fillText('amp ' + (P22_AMP === 'hyp' ? ('摆线1/t·调制h=' + (typeof P22_HAM==='number'&&isFinite(P22_HAM)?P22_HAM:0.25).toFixed(2))\n"
    "      : isNewAmp(P22_AMP) ? (newAmpName(P22_AMP) + ' s=' + P22_ENVS.toFixed(2))", 'p180-label22')
add("  g.fillText('amp ' + (isNewAmp(P27_AMP) ? (newAmpName(P27_AMP) + ' s=' + P27_ENVS.toFixed(2))",
    "  g.fillText('amp ' + (P27_AMP === 'hyp' ? ('摆线1/t·调制h=' + (typeof P27_HAM==='number'&&isFinite(P27_HAM)?P27_HAM:0.25).toFixed(2))\n"
    "             : isNewAmp(P27_AMP) ? (newAmpName(P27_AMP) + ' s=' + P27_ENVS.toFixed(2))", 'p180-label27')

# 生成 rep 语句文本插到 MARK 前
block = "\n# ===== 补丁180：摆线1/t 调制强度滑条 h∈[0,0.60] 默认0.25 =====\n"
for old, new, tag in reps:
    block += "rep(%r, %r, '%s')\n" % (old, new, tag)
block += "_P180_MARK = True\nprint('  + 补丁180：摆线1/t 加调制强度滑条 h∈[0,0.60] 默认0.25，0=纯1/t；存档带 ham')\n\n"
gen = gen.replace(MARK, block + MARK)
io.open(P, 'w', encoding='utf-8', newline='\n').write(gen)
print('p180 注入 rep 语句 %d 条，生成器字节 %d' % (len(reps), len(gen.encode('utf-8'))))
