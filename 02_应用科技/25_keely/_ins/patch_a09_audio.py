# -*- coding: utf-8 -*-
"""
09 号页补丁：④-b 音频自检 + WAV 导出（1 周期 / 12 周期 / 公共周期 / 自定义）
- 新增 UI 块（浮窗 ④ 与 ⑤ 之间）
- 抽出 mixGains()：实时播放与离线导出共用同一套频率与声像增益
- 新增 renderMix / wavBytes / saveWav / exportWav / selfTest / diag / bindAudUI
- 播放按钮改成等 resume() 真起来再翻状态 + 首个手势兜底唤醒
"""
import io, os, sys

P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/25_keely/09_Dynasphere振动几何_康普顿波长与超导交互详解.html'
D = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/25_keely/_ins'

s = open(P, encoding='utf-8', newline='').read()      # 保留 CRLF
def CRLF(t):
    return t.replace('\r\n', '\n').replace('\n', '\r\n')

fails = []

def cut(start, end_incl, new, tag):
    """按起点/终点字符串切片替换（比整段 old_string 更抗空白差异）"""
    global s
    start = CRLF(start); end_incl = CRLF(end_incl)
    i = s.find(start)
    if i < 0:
        fails.append(tag + '：找不到起点'); return
    j = s.find(end_incl, i)
    if j < 0:
        fails.append(tag + '：找不到终点'); return
    j += len(end_incl)
    if s.find(start, i + 1) >= 0:
        fails.append(tag + '：起点不唯一'); return
    s = s[:i] + CRLF(new) + s[j:]
    print('ok  ' + tag)

def rep(old, new, tag):
    global s
    old = CRLF(old); new = CRLF(new)
    n = s.count(old)
    if n != 1:
        fails.append(tag + '：命中 ' + str(n) + ' 次'); return
    s = s.replace(old, new)
    print('ok  ' + tag)

# ---------------------------------------------------------------- 1. UI
ctl = open(os.path.join(D, 'frag_a09_ctl.html'), encoding='utf-8').read()
anchor = '''      <label><input type="checkbox" id="cAudMono"> 强制单声道</label>
    </div>
'''
rep(anchor, anchor + CRLF(ctl.strip('\n')) + '\r\n', '插入 ④-b 面板')

# ---------------------------------------------------------------- 2. 正文说明
note_anchor = '''    属<b>设计推演（B− 级）</b>，不是原文复原 —— 原文只给了数量与调律方式。
  </div>
</div>
'''
note_new = '''    属<b>设计推演（B− 级）</b>，不是原文复原 —— 原文只给了数量与调律方式。
  </div>
  <div class="note" style="margin-top:10px">
    <b>听不到声音怎么办：</b>浮窗「④-b 音频自检 · WAV 导出」里给了一条两步判定链 ——
    ① 点<b>自检音</b>（绕过增益/声像/压缩/混响，直接接输出端点）：听到"嘀"⇒ 浏览器与系统都正常，
    问题在本页链路；听不到 ⇒ 与页面无关。② 点<b>导出 WAV</b>，用系统播放器放同一份混音：
    播放器有声而网页没声 ⇒ 浏览器或预览容器在拦；两边都没声 ⇒ 输出设备或音量。
    <br>顺带一条与 §3 对得上的事实：<b>12 T₀ 的接缝残差不是零</b>
    （纯律七音要 <b>24 T₀</b> 才同时复位，见 §3 的公共周期），
    所以「12 个周期」的文件只适合比对波形，<b>要无缝循环请导「1 个公共周期」</b>。
  </div>
</div>
'''
rep(note_anchor, note_new, '插入正文说明')

# ---------------------------------------------------------------- 3. 抽 mixGains
cut('    var lv=EAR.mono;\n', '    var norm=nAct?TARGET/Math.sqrt(Math.max(sumQ,1e-12)):0;\n',
    '''    /* ★ 归一化与声像增益统一由 mixGains() 给出：实时播放与 WAV 导出同一份公式 */
    var G=mixGains(m);
''', '替换 syncAudio 的权重计算')

cut('      var w=wts[k], kL,kR;\n', '      v.gr.gain.setTargetAtTime(Math.min(1,kR),t,0.05);\n',
    '''      v.g.gain.setTargetAtTime(1,t,0.03);   /* ★★ 总闸：这句以前漏了 ⇒ 全程静音 */
      v.gl.gain.setTargetAtTime(G.kL[k],t,0.05);
      v.gr.gain.setTargetAtTime(G.kR[k],t,0.05);
''', '替换 syncAudio 的每路增益')

# ---------------------------------------------------------------- 4. diag 调用
rep("""      (pk>0.99?' ⚠ 削波':'')+(EAR.playing&&window.__audDb<-60?' ⚠ 无输出（检查总闸/音量）':'');
  }
""",
"""      (pk>0.99?' ⚠ 削波':'')+(EAR.playing&&window.__audDb<-60?' ⚠ 无输出（检查总闸/音量）':'');
    diag();
  }
""", 'syncAudio 末尾挂 diag')

# ---------------------------------------------------------------- 5. 插入新函数
frag = open(os.path.join(D, 'frag_a09_wav.js'), encoding='utf-8').read()
rep('  var lastT=performance.now();\n', frag.strip('\n') + '\n\n  var lastT=performance.now();\n',
    '插入导出/自检函数')

# ---------------------------------------------------------------- 6. 播放按钮 + 绑定
rep("""  $('bPlayAudio').onclick=function(){
    buildAudio();
    if(!AUD)return;
    if(AUD.ctx.state==='suspended')AUD.ctx.resume();
    EAR.playing=!EAR.playing;
    this.textContent=EAR.playing?'⏸ 停止':'▶ 播放';
    this.classList.toggle('on',EAR.playing);
  };
""",
"""  $('bPlayAudio').onclick=function(){
    buildAudio();
    if(!AUD){ if($('vAudDx')) $('vAudDx').textContent='此浏览器不支持 Web Audio'; return; }
    var btn=this;
    function toggle(){
      EAR.playing=!EAR.playing;
      btn.textContent=EAR.playing?'⏸ 停止':'▶ 播放';
      btn.classList.toggle('on',EAR.playing);
      if(EAR.playing){ try{AUD.ctx.resume();}catch(e){} }
      lastDiagT=0; diag();
    }
    /* 有些 Chrome 版本的 resume() 是异步生效的：等它真起来再翻状态，
       否则会出现"按钮显示在播放、上下文其实还 suspended"的假象 */
    if(!EAR.playing && AUD.ctx.state!=='running'){
      var pr=null;
      try{ pr=AUD.ctx.resume(); }catch(e){}
      if(pr&&pr.then) pr.then(toggle,toggle); else toggle();
    } else toggle();
  };
  /* 兜底：页面上的第一次点击往往被焦点事件吃掉，这里再唤醒一次 */
  window.addEventListener('pointerdown',function(){
    if(AUD&&AUD.ctx.state!=='running'){ try{AUD.ctx.resume();}catch(e){} }
  },{once:true});
  bindAudUI();
""", '改写播放按钮 + 绑定导出')

if fails:
    print('\n!! 未应用的补丁：')
    for f in fails: print('   - ' + f)
    sys.exit(1)

open(P, 'wb').write(s.encode('utf-8'))
print('\n写入 %d 字节' % len(s.encode('utf-8')))
