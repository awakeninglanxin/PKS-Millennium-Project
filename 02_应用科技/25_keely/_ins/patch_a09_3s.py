# -*- coding: utf-8 -*-
"""把 09_Dynasphere 页的播放/导出改成「整数周期凑够 N 秒」（默认 3 s）。
   —— 播放键与导出共用同一个 planLen()，周期数与基音频率一致。
"""
import io, sys, re

P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/25_keely/09_Dynasphere振动几何_康普顿波长与超导交互详解.html'
s = io.open(P, encoding='utf-8', newline='').read()
orig = s
fails = []

def rep(old, new, tag):
    global s
    if old not in s:
        fails.append(tag + ' :: NOT FOUND')
        return
    if s.count(old) != 1:
        fails.append(tag + ' :: count=%d' % s.count(old))
        return
    s = s.replace(old, new, 1)

# ---------------------------------------------------------------- A. HTML ④
old_ctl = '''      <button id="bPlayAudio" class="on">▶ 播放</button>
      <div class="note">声源组：</div>'''
new_ctl = '''      <button id="bPlayAudio" class="on">▶ 播放 3.01 s</button>
      <label>时长 <input type="number" id="nPlaySec" min="0.2" max="30" step="0.1" value="3"
        title="播放与导出共用这个时长；程序自动取【整数个基音周期】凑够它"
        style="width:56px;font:inherit;font-family:var(--mono);font-size:12px;padding:1px 4px;
        border:1px solid var(--line);border-radius:4px"> s</label>
      <span class="val" id="vPlayLen">884 T&#8320; · 3.010 s</span>
      <div class="note">声源组：</div>'''
rep(old_ctl, new_ctl, 'A1 bPlayAudio')

# ④ 组说明：加一句「播放会自动停」
old_note = '''      <label><input type="checkbox" id="cAudMono"> 强制单声道</label>
    </div>'''
new_note = '''      <label><input type="checkbox" id="cAudMono"> 强制单声道</label>
    </div>
    <div class="ctl">
      <div class="note" style="flex:1 1 100%;margin:0">
        <b>播放键默认只响 3 秒然后自动停</b>，不是一直响。3 秒不是随便定的：
        程序取 <b>最接近且不少于 3 s 的整数个基音周期</b>（默认 293.66 Hz ⇒ 884 T&#8320; = 3.010 s），
        所以「听多久」与「导出多长」是同一个数。<b>时长框改一下，播放与导出一起变</b>。
      </div>
    </div>'''
rep(old_note, new_note, 'A2 play note')

# ---------------------------------------------------------------- B. HTML ④-b
old_wav = '''      <button id="bWav1">⬇ 1 个周期</button>
      <button id="bWav12">⬇ 12 个周期</button>
      <button id="bWavCC">⬇ 公共周期</button>
      <label>自定义 <input type="number" id="nWavCyc" min="1" max="200" step="1" value="24"
        style="width:54px;font:inherit;font-family:var(--mono);font-size:12px;padding:1px 4px;
        border:1px solid var(--line);border-radius:4px"></label>
      <button id="bWavN">⬇ 导出</button>'''
new_wav = '''      <button id="bWav3s">⬇ 导出 3 s（884 周期）</button>
      <button id="bWav1">⬇ 1 个周期</button>
      <button id="bWavCC">⬇ 公共周期</button>'''
rep(old_wav, new_wav, 'B1 wav buttons')

old_tip = '''        <b>导出 WAV</b>：离线合成，与播放同一套频率与左右声像（归一化到 RMS 0.30），
        <b>不依赖网页能不能出声</b>。周期 = 基频周期 T₀。'''
new_tip = '''        <b>导出 WAV</b>：离线合成，与播放同一套频率与左右声像（归一化到 RMS 0.30），
        <b>不依赖网页能不能出声</b>。<b>默认导出 = 上面那个时长</b>（整数个基音周期），
        文件名会写上<b>周期数与基音频率</b>，例如
        <span style="font-family:var(--mono);font-size:11.5px">Dynasphere_内环7_884T0_3.010s_基音293.66Hz.wav</span>。'''
rep(old_tip, new_tip, 'B2 wav tip')

# ---------------------------------------------------------------- C. EAR
rep('''var EAR={f0:293.66,sep:0.18,sphR:0.1524,srcR:0.127,vol:0.45,
        mono:false,spin:false,rev:false,playing:false,spinPhase:0,src:'7'};''',
    '''var EAR={f0:293.66,sep:0.18,sphR:0.1524,srcR:0.127,vol:0.45,
        mono:false,spin:false,rev:false,playing:false,spinPhase:0,src:'7',
        playSec:3, stopAt:0};   /* playSec = 播放/导出共用时长；stopAt = audio clock 停点 */''',
    'C1 EAR')

# ---------------------------------------------------------------- D. planLen
old_cc_end = '''  /* 离线合成：与 buildAudio 的稳态输出等价（正弦 + 定值左右增益），'''
new_plan = '''  /* ★ 时长 → 整数周期（2026-10-17 老师要求）
     老师原话：「默认周期为整数凑够 3s 播放时间，网页播放键默认播放 3s，导出也是 3 秒」。
     规则：
       ① 先算 want = 秒数 × 基音频率（= 需要的周期数，通常是小数）；
       ② 若当前声源有公共复位周期 cc，就往【上】取到 cc 的整数倍 —— 这样首尾同相、可无缝循环；
          但只允许多花 25% 的时间，否则为了"无缝"把 3 秒拖成 6 秒就不划算了；
       ③ 没有公共周期（含无理比，如 12 平均律）就四舍五入到最近的整数周期。
     返回的 sec 是【换算回来的真实时长】，播放与导出都用它，绝不各算一遍。 */
  function planLen(sec){
    sec=(sec>0?sec:3);
    var f0=Math.max(20,EAR.f0||293.66), want=sec*f0;
    var cc=commonCyclesEar(), cyc=Math.max(1,Math.round(want)), mode='round';
    if(cc>0){
      var up=Math.ceil(want/cc-1e-9)*cc;
      if(up<=want*1.25){ cyc=up; mode='seam'; }
    }
    return {cycles:cyc, sec:cyc/f0, mode:mode, cc:cc, f0:f0, want:want};
  }

  function playSec(){
    var el=$('nPlaySec'), v=el?parseFloat(el.value):3;
    if(!(v>0)) v=3;
    return Math.max(0.2,Math.min(30,v));
  }

  /* 离线合成：与 buildAudio 的稳态输出等价（正弦 + 定值左右增益），'''
rep(old_cc_end, new_plan, 'D1 planLen')

# ---------------------------------------------------------------- E. name / info
rep('''    var tag=(EAR.src==='7'?'内环7':(EAR.src==='24'?'外环24':'内环7+外环24'));
    var name='Dynasphere_'+tag+'源_f'+f0.toFixed(2)+'Hz_'+cycles+'T0.wav';''',
    '''    var tag=(EAR.src==='7'?'内环7':(EAR.src==='24'?'外环24':'内环7+外环24'));
    /* 文件名必须自带【周期数】与【基音频率】：老师要拿文件名直接认内容 */
    var name='Dynasphere_'+tag+'_'+cycles+'T0_'+T.toFixed(3)+'s_基音'+f0.toFixed(2)+'Hz.wav';''',
    'E1 name')

rep('''    var info=cycles+' T₀ = '+(T*1000).toFixed(2)+' ms · '+N+' 点 · '+(sr/1000)+' kHz · '+''',
    '''    var info=cycles+' T₀ = '+(T*1000).toFixed(2)+' ms ('+T.toFixed(3)+' s) · 基音 '+f0.toFixed(2)+' Hz · '+N+' 点 · '+(sr/1000)+' kHz · '+''',
    'E2 info')

# ---------------------------------------------------------------- F. syncAudio 停点
rep('''  function syncAudio(){
    if(!AUD)return;
    var m=measure(), ctx=AUD.ctx, t=ctx.currentTime;
    AUD.master.gain.setTargetAtTime(EAR.playing?EAR.vol:0, t, 0.06);''',
    '''  function syncAudio(){
    if(!AUD)return;
    var m=measure(), ctx=AUD.ctx, t=ctx.currentTime;
    /* ★ 到点自动停：stopAt 是 audio clock 上的绝对时刻，不受 rAF 节流影响 */
    if(EAR.playing && EAR.stopAt>0 && t>=EAR.stopAt){
      EAR.playing=false; EAR.stopAt=0; syncPlayBtn();
    }
    if(EAR.playing && EAR.stopAt>0){
      var left=Math.max(0,EAR.stopAt-t), r1=Math.round(left*10)/10;
      if(r1!==EAR._lastLeft){ EAR._lastLeft=r1; syncPlayBtn(); }
    }
    AUD.master.gain.setTargetAtTime(EAR.playing?EAR.vol:0, t, 0.06);''',
    'F1 syncAudio stop')

# ---------------------------------------------------------------- G. 按钮同步函数 + bind
rep('''  function bindAudUI(){
    var e;
    if((e=$('bAudTest'))) e.onclick=function(){ selfTest(); };''',
    '''  /* 播放键文字：未播放显示【将要播放多长】，播放中显示【还剩几秒】 */
  function syncPlayBtn(){
    var b=$('bPlayAudio'); if(!b)return;
    if(EAR.playing){
      var left=EAR.stopAt>0?Math.max(0,EAR.stopAt-(AUD?AUD.ctx.currentTime:0)):0;
      b.textContent='⏸ 停止（剩 '+left.toFixed(1)+' s）';
      b.classList.add('on');
    }else{
      b.textContent='▶ 播放 '+planLen(playSec()).sec.toFixed(2)+' s';
      b.classList.remove('on');
    }
  }

  /* 面板上的「884 T₀ · 3.010 s」：播放与导出的共同口径 */
  function syncLenUI(){
    var p=planLen(playSec());
    if($('vPlayLen')) $('vPlayLen').textContent=
      p.cycles+' T\u2080 · '+p.sec.toFixed(3)+' s'+(p.mode==='seam'?' · 无缝':' · 非无缝');
    var b=$('bWav3s');
    if(b) b.textContent='⬇ 导出 '+p.sec.toFixed(2)+' s（'+p.cycles+' 周期）';
    if(!EAR.playing) syncPlayBtn();
  }

  function bindAudUI(){
    var e;
    if((e=$('bAudTest'))) e.onclick=function(){ selfTest(); };''',
    'G1 syncPlayBtn')

rep('''    if((e=$('bWav1')))  e.onclick=function(){ exportWav(1); };
    if((e=$('bWav12'))) e.onclick=function(){ exportWav(12); };''',
    '''    if((e=$('bWav3s'))) e.onclick=function(){ exportWav(planLen(playSec()).cycles); };
    if((e=$('bWav1')))  e.onclick=function(){ exportWav(1); };''',
    'G2 bWav bind')

rep('''    if((e=$('bWavN'))) e.onclick=function(){
      var v=parseInt(($('nWavCyc')||{}).value,10);
      if(!(v>0)) v=1;
      exportWav(Math.min(200,v));
    };''',
    '''    if((e=$('nPlaySec'))) e.oninput=function(){ syncLenUI(); };
    if((e=$('nPlaySec'))) e.onchange=function(){
      var p=planLen(playSec());
      EAR.playSec=p.sec;
      if(EAR.playing){ EAR.stopAt=AUD?AUD.ctx.currentTime+p.sec:0; }
      syncLenUI();
    };''',
    'G3 nPlaySec bind')

rep('''    /* 面板一打开就把"当前 T₀ 与公共周期"写出来，老师照着选 */
    var cc=commonCyclesEar(), f0=EAR.f0;
    if($('vWavInfo')) $('vWavInfo').textContent=
      'T₀ = '+(1000/f0).toFixed(2)+' ms · 公共周期 = '+
      (cc?(cc+' T₀ = '+(1000*cc/f0).toFixed(0)+' ms'):'无（含无理比）')+
      ' · 12 T₀ = '+(12000/f0).toFixed(1)+' ms';''',
    '''    /* 面板一打开就把"当前 T₀ / 公共周期 / 默认导出长度"写出来，老师照着选 */
    var cc=commonCyclesEar(), f0=EAR.f0, p0=planLen(playSec());
    if($('vWavInfo')) $('vWavInfo').textContent=
      'T₀ = '+(1000/f0).toFixed(2)+' ms · 公共周期 = '+
      (cc?(cc+' T₀ = '+(1000*cc/f0).toFixed(0)+' ms'):'无（含无理比）')+
      ' · 默认导出 = '+p0.cycles+' 个周期 = '+p0.sec.toFixed(3)+' s';''',
    'G4 default info')

# ---------------------------------------------------------------- H. 播放键重写
old_play = '''  $('bPlayAudio').onclick=function(){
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
  };'''
new_play = '''  $('bPlayAudio').onclick=function(){
    buildAudio();
    if(!AUD){ if($('vAudDx')) $('vAudDx').textContent='此浏览器不支持 Web Audio'; return; }
    /* 播放中再点 = 立刻停 */
    if(EAR.playing){ EAR.playing=false; EAR.stopAt=0; syncPlayBtn(); lastDiagT=0; diag(); return; }
    function begin(){
      var p=planLen(playSec());
      EAR.playing=true;
      /* ★ 停点用 audio clock 算，不用 setTimeout（后台标签页定时器会被节流到 1 s 精度） */
      EAR.stopAt=AUD.ctx.currentTime+p.sec;
      EAR._lastLeft=-1;
      syncPlayBtn(); lastDiagT=0; diag();
    }
    /* 有些 Chrome 版本的 resume() 是异步生效的：等它真起来再计时，
       否则会出现"按钮在播、上下文其实还 suspended"的假象 */
    if(AUD.ctx.state!=='running'){
      var pr=null;
      try{ pr=AUD.ctx.resume(); }catch(e){}
      if(pr&&pr.then) pr.then(begin,begin); else begin();
    } else begin();
  };'''
rep(old_play, new_play, 'H1 bPlayAudio')

# ---------------------------------------------------------------- I. upd() 里同步长度
rep('''    EAR.f0=parseFloat($('sAudF0').value);
    if(!$('vAudF0').classList.contains('editing'))$('vAudF0').textContent=fmtNote(EAR.f0);''',
    '''    EAR.f0=parseFloat($('sAudF0').value);
    if(!$('vAudF0').classList.contains('editing'))$('vAudF0').textContent=fmtNote(EAR.f0);
    /* 基音一变，整数周期数跟着变 ⇒ 长度读数与播放键文字都要刷 */
    if(window.__syncLenUI) window.__syncLenUI();''',
    'I1 upd')

# 暴露给 upd（upd 在 initEar 内、syncLenUI 在同作用域，直接调用即可；这里用安全桥）
rep('''  function syncLenUI(){''',
    '''  window.__syncLenUI=null;
  function syncLenUI(){''',
    'I2 expose')

rep('''  function bindAudUI(){
    var e;''',
    '''  function bindAudUI(){
    window.__syncLenUI=syncLenUI;
    var e;''',
    'I3 bind hook')

# 初始化末尾调用一次
rep('''  bindAudUI();
  /* 双击音频栏的基频数值直接输入（老师指定） */''',
    '''  bindAudUI();
  syncLenUI();
  /* 双击音频栏的基频数值直接输入（老师指定） */''',
    'I4 init sync')

# ---------------------------------------------------------------- J. 正文文案
rep('''    问题在本页链路；听不到 ⇒ 与页面无关。② 点<b>导出 WAV</b>，用系统播放器放同一份混音：''',
    '''    问题在本页链路；听不到 ⇒ 与页面无关。② 点<b>导出 WAV</b>，用系统播放器放同一份混音：''',
    'J1 noop')

if fails:
    print('FAILS:')
    for f in fails: print('  ' + f)
    sys.exit(1)

io.open(P + '.new', 'w', encoding='utf-8', newline='').write(s)
print('OK  delta codepoints', len(s) - len(orig))
