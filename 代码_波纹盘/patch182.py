# -*- coding: utf-8 -*-
"""补丁182：给摆线1/t(hyp)档加「降频」可选项 f∈{2原式,1降频}，默认 f=2（原式逐位不变）。
   师示：「让摆线调制=0，你试试方案2（降频）我看看图，你可以增加可选项」。
   数学事实（CDP 实测）：h(t)=(tlo/t)·[1+ham·cos(3π/4−t)·sin(f·t)]；ham=0 时整项被乘掉，
   f=2/f=1 逐位等价（截图字节同为 31919）；降频只在 ham>0 生效（极值 40→24）。
   照 patch178/180 模式：reps.append → repr 序列化成 rep(...) 语句插到写OUT之前。"""
import io
P = '_gen_egd_page.py'
gen = io.open(P, encoding='utf-8').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if gen.count(MARK) != 1:
    raise SystemExit('[p182 写OUT锚点失败]')
if '_P182_MARK' in gen:
    raise SystemExit('[p182 已注入]')

reps = []
def add(old, new, tag):
    reps.append((old, new, tag))

# 1) 全局默认 FREQ=2
G27 = "var P27_HAM = 0.25;  /* ★ 补丁180：摆线1/t 调制强度 h∈[0,0.60]，默认0.25原式；0=纯1/t */"
G22 = "var P22_HAM = 0.25;  /* ★ 补丁180：摆线1/t 调制强度 h∈[0,0.60]，默认0.25原式；0=纯1/t */"
add(G27, G27 + "\nvar P27_HYFREQ = 2;  /* ★ 补丁182：摆线频率 f，2=原式sin(2t)，1=降频sin(t)；默认2逐位不变 */", 'p182-global27')
add(G22, G22 + "\nvar P22_HYFREQ = 2;  /* ★ 补丁182：摆线频率 f，2=原式sin(2t)，1=降频sin(t)；默认2逐位不变 */", 'p182-global22')

# 2) newFamAmp 增第6形参 freq；hyp 分支 sin(freq*tt)
SIG = "function newFamAmp(fam,t,tlo,s,ham){\n  var T = 2*Math.PI, A = 1;"
add(SIG, "function newFamAmp(fam,t,tlo,s,ham,freq){\n  var T = 2*Math.PI, A = 1;\n  if (!(freq === 1 || freq === 2)) freq = 2;   /* ★ 补丁182：f∈{2原式,1降频} */", 'p182-sig')
HF  = "    function h(tt){ return (tlo/tt)*(1 + ham*Math.cos(3*Math.PI/4 - tt)*Math.sin(2*tt)); }   /* ★ 补丁180：0.25→ham */"
add(HF, "    function h(tt){ return (tlo/tt)*(1 + ham*Math.cos(3*Math.PI/4 - tt)*Math.sin(freq*tt)); }   /* ★ 180ham+182freq */", 'p182-freq')

# 3) dispatch 传 FREQ（守卫）
D27 = "  if (isNewAmp(fam)) return newFamAmp(fam, t, P27_LO*Math.PI, P27_ENVS, P27_HAM);   /* ★ 补丁177+178+180 */"
D22 = "  if (isNewAmp(P22_AMP)) return newFamAmp(P22_AMP, t, P22_LO*Math.PI, P22_ENVS, P22_HAM);   /* ★ 补丁177+178+180 */"
add(D27, "  if (isNewAmp(fam)) return newFamAmp(fam, t, P27_LO*Math.PI, P27_ENVS, P27_HAM, (typeof P27_HYFREQ==='number'?P27_HYFREQ:2));   /* ★ 177+178+180+182 */", 'p182-dispatch27')
add(D22, "  if (isNewAmp(P22_AMP)) return newFamAmp(P22_AMP, t, P22_LO*Math.PI, P22_ENVS, P22_HAM, (typeof P22_HYFREQ==='number'?P22_HYFREQ:2));   /* ★ 177+178+180+182 */", 'p182-dispatch22')

# 4) DOM ham 后插降频按钮行
DM22 = '<input id="eggP22Ham" type="range" min="0" max="0.60" step="0.01" value="0.25">\n          <b id="eggP22Hamv">0.25</b>\n        </div>\n          <b id="eggP22Kx"'
DM27 = '<input id="eggP27Ham" type="range" min="0" max="0.60" step="0.01" value="0.25">\n          <b id="eggP27Hamv">0.25</b>\n        </div>\n          <b id="eggP27Kx2"'
add(DM22,
    '<input id="eggP22Ham" type="range" min="0" max="0.60" step="0.01" value="0.25">\n'
    '          <b id="eggP22Hamv">0.25</b>\n'
    '        </div>\n'
    '        <div class="ebctl" id="eggP22FreqRow" style="margin-top:3px;display:none">\n'
    '          <span class="ebl" title="补丁182：摆线1/t调制频率。f=2原式sin(2t)；f=1降频sin(t)。ham=0时两档完全相同。">降频</span>\n'
    '          <span class="seg2" id="eggP22Freq"><button type="button" data-f="2" class="on">原式 f=2</button><button type="button" data-f="1">降频 f=1</button></span>\n'
    '        </div>\n'
    '          <b id="eggP22Kx"', 'p182-dom22')
add(DM27,
    '<input id="eggP27Ham" type="range" min="0" max="0.60" step="0.01" value="0.25">\n'
    '          <b id="eggP27Hamv">0.25</b>\n'
    '        </div>\n'
    '        <div class="ebctl" id="eggP27FreqRow" style="margin-top:3px;display:none">\n'
    '          <span class="ebl" title="补丁182：摆线1/t调制频率。f=2原式sin(2t)；f=1降频sin(t)。ham=0时两档完全相同。">降频</span>\n'
    '          <span class="seg2" id="eggP27Freq"><button type="button" data-f="2" class="on">原式 f=2</button><button type="button" data-f="1">降频 f=1</button></span>\n'
    '        </div>\n'
    '          <b id="eggP27Kx2"', 'p182-dom27')

# 5) 绑定
B22 = "  bindP22Geo('eggP22P', 'P22_P');"
add(B22,
    "  bindP22Geo('eggP22P', 'P22_P');\n"
    "  (function(){ var box=document.getElementById('eggP22Freq'); if(box) box.addEventListener('click', function(ev){\n"
    "    var b=ev.target&&ev.target.getAttribute?ev.target:null; if(!b) return; var f=b.getAttribute('data-f');\n"
    "    if(f!=='1'&&f!=='2') return; P22_HYFREQ=+f; syncP22Geo(); drawEgg(); profSync();\n"
    "  }); })();   /* ★ 补丁182 */", 'p182-bind22')
B27 = "    if (e3) e3.addEventListener('input', function(){ P27_HAM = +e3.value; push(); });   /* ★ 补丁180 */"
add(B27,
    B27 + "\n"
    "    var fbox = document.getElementById('eggP27Freq');\n"
    "    if (fbox) fbox.addEventListener('click', function(ev){\n"
    "      var b=ev.target&&ev.target.getAttribute?ev.target:null; if(!b) return;\n"
    "      var f=b.getAttribute('data-f'); if(f!=='1'&&f!=='2') return; P27_HYFREQ=+f; push();\n"
    "    });   /* ★ 补丁182 */", 'p182-bind27')

# 6) sync 显示 + 高亮（首帧守卫）
S22 = "    var hv = document.getElementById('eggP22Hamv');\n    if (hv) hv.textContent = P22_HAM.toFixed(2);"
add(S22,
    S22 + "\n"
    "    /* ★ 补丁182：降频按钮 —— 仅 hyp 显示 */\n"
    "    if (typeof P22_HYFREQ !== 'number' || (P22_HYFREQ !== 1 && P22_HYFREQ !== 2)) P22_HYFREQ = 2;\n"
    "    var fr = document.getElementById('eggP22FreqRow');\n"
    "    if (fr) fr.style.display = (P22_AMP === 'hyp') ? '' : 'none';\n"
    "    var fb = document.getElementById('eggP22Freq');\n"
    "    if (fb){ var fbs = fb.getElementsByTagName('button');\n"
    "      for (var fi=0; fi<fbs.length; fi++) fbs[fi].className = (+fbs[fi].getAttribute('data-f') === P22_HYFREQ) ? 'on' : '';\n"
    "    }", 'p182-sync22')
S27 = "    var h2v = document.getElementById('eggP27Hamv');\n    if (h2v) h2v.textContent = P27_HAM.toFixed(2);"
add(S27,
    S27 + "\n"
    "    /* ★ 补丁182：降频按钮 —— 仅 hyp 显示 */\n"
    "    if (typeof P27_HYFREQ !== 'number' || (P27_HYFREQ !== 1 && P27_HYFREQ !== 2)) P27_HYFREQ = 2;\n"
    "    var f2r = document.getElementById('eggP27FreqRow');\n"
    "    if (f2r) f2r.style.display = (P27_AMP === 'hyp') ? '' : 'none';\n"
    "    var f2b = document.getElementById('eggP27Freq');\n"
    "    if (f2b){ var f2bs = f2b.getElementsByTagName('button');\n"
    "      for (var f2i=0; f2i<f2bs.length; f2i++) f2bs[f2i].className = (+f2bs[f2i].getAttribute('data-f') === P27_HYFREQ) ? 'on' : '';\n"
    "    }", 'p182-sync27')

# 7) 存档
SV22 = "        {amp:P22_AMP, p:P22_P, envS:P22_ENVS, ham:P22_HAM, txt:r}); } catch (e){}   /* ★ 补丁178+180 */"
SV27 = "        {amp:P27_AMP, p:P27_P, sh:P27_SH, eq0:P27_EQ0, envS:P27_ENVS, ham:P27_HAM, txt:r}); } catch (e){}   /* ★ 补丁178+180 */   /* ★ 补丁152 */"
add(SV22, SV22.replace("ham:P22_HAM, txt", "ham:P22_HAM, freq:P22_HYFREQ, txt").replace("178+180 */", "178+180+182 */"), 'p182-save22')
add(SV27, SV27.replace("ham:P27_HAM, txt", "ham:P27_HAM, freq:P27_HYFREQ, txt").replace("178+180 */", "178+180+182 */"), 'p182-save27')
AP22 = "      if (typeof s.ham === 'number' && s.ham >= 0) P22_HAM = s.ham;   /* ★ 补丁180 */"
AP27 = "      if (typeof s.ham === 'number' && s.ham >= 0) P27_HAM = s.ham;   /* ★ 补丁180 */"
add(AP22, AP22 + "\n      if ((s.freq === 1 || s.freq === 2) && typeof P22_HYFREQ !== 'undefined') P22_HYFREQ = s.freq;   /* ★ 补丁182 */", 'p182-apply22')
add(AP27, AP27 + "\n      if ((s.freq === 1 || s.freq === 2) && typeof P27_HYFREQ !== 'undefined') P27_HYFREQ = s.freq;   /* ★ 补丁182 */", 'p182-apply27')

# 8) 2D 文案显示 h 与 f
L22 = "  g.fillText('amp ' + (P22_AMP === 'hyp' ? ('摆线1/t·调制h=' + (typeof P22_HAM==='number'&&isFinite(P22_HAM)?P22_HAM:0.25).toFixed(2))"
L27 = "  g.fillText('amp ' + (P27_AMP === 'hyp' ? ('摆线1/t·调制h=' + (typeof P27_HAM==='number'&&isFinite(P27_HAM)?P27_HAM:0.25).toFixed(2))"
add(L22,
    "  g.fillText('amp ' + (P22_AMP === 'hyp' ? ('摆线1/t·h=' + (typeof P22_HAM==='number'&&isFinite(P22_HAM)?P22_HAM:0.25).toFixed(2) + '·f=' + ((typeof P22_HYFREQ==='number'&&P22_HYFREQ===1)?1:2))", 'p182-label22')
add(L27,
    "  g.fillText('amp ' + (P27_AMP === 'hyp' ? ('摆线1/t·h=' + (typeof P27_HAM==='number'&&isFinite(P27_HAM)?P27_HAM:0.25).toFixed(2) + '·f=' + ((typeof P27_HYFREQ==='number'&&P27_HYFREQ===1)?1:2))", 'p182-label27')

# 生成 rep 语句文本插到 MARK 前
block = "\n# ===== 补丁182：摆线1/t 降频可选项 f∈{2,1} 默认2（原式逐位不变） =====\n"
for old, new, tag in reps:
    block += "rep(%r, %r, '%s')\n" % (old, new, tag)
block += "_P182_MARK = True\nprint('  + 补丁182：摆线降频 f∈{2,1} 默认2，仅 hyp 显示；存档带 freq')\n\n"
gen = gen.replace(MARK, block + MARK)
io.open(P, 'w', encoding='utf-8', newline='\n').write(gen)
print('p182 注入 rep 语句 %d 条，生成器字节 %d' % (len(reps), len(gen.encode('utf-8'))))
