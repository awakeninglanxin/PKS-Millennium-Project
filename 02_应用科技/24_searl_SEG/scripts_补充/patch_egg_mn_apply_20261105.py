# -*- coding: utf-8 -*-
"""patch_egg_mn_apply_20261105.py —— v9.45 接线：mnApply / mnRender / 导出 / 文案

配合 patch_egg_mn_auto：让 mnApply 走 survey 选轨，并且
  · 被接管的 τ **不再按滑条量程截断**（T_ρ≈4.4 s 时 m=12 要 52.8 s，旧上限 48 会截掉 4.8 s
    ⟹ 少一个瓣却仍显示「成功」，属于静默错，比失败更坏）
  · 失败信息带取证数字（试了几条轨道、极大极小各几个）
  · 卡片写出「自动选了哪颗起点、为什么换」
"""
import io
import os
import shutil

SRC = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"

REPL = []

# ── 1. MN 状态对象加字段 ────────────────────────────────────────────
REPL.append((
"""var MN={on:false,m:0,T:0,Tm:0,Tn:0,Tbad:0,Thm:0,Tnh:0,C:0,span:0,om:0,panelOm:0,extAt:0,k:1,
        warn:'',key:'',busy:false,pre:null,preDual:false,preBreath:false,trunc:false,ms:0};""",
"""var MN={on:false,m:0,T:0,Tm:0,Tn:0,Tbad:0,Thm:0,Tnh:0,C:0,span:0,om:0,panelOm:0,extAt:0,k:1,
        warn:'',key:'',busy:false,pre:null,preDual:false,preBreath:false,trunc:false,ms:0,
        /* v9.45 自动选轨：survey 结果（可跨 m 复用）/ 选中的起点 / 可用条数 / T 散布 */
        survey:null,seedTag:-1,syn:false,frac:0,nCand:0,nOk:0,Tmin:0,Tmax:0,sms:0,spanMax:0};"""))

# ── 2. mnApply：先 survey 再 calib ─────────────────────────────────
REPL.append((
"""  var r=mnCalib(m,0);
  if(r.ok && r.trunc){                    /* WMAX 截断 ⟹ 用解出的 Ω₀ 再标一次（局部线性修正） */
    var r2=mnCalib(m,r.panelOm*Math.pow(simS(),1.5));
    if(r2.ok) r=r2;
  }""",
"""  /* v9.45 选轨：指纹没变就复用上一次的 survey（拖 m 滑条时省掉 ~100 ms 的重扫） */
  var ts=(typeof performance!=='undefined'&&performance.now)?performance.now():Date.now();
  var sur=(MN.survey && MN.key && MN.key===sig)?MN.survey:null;
  if(!sur){ sur=mnSurvey(); MN.survey=sur; }
  MN.sms=((typeof performance!=='undefined'&&performance.now)?performance.now():Date.now())-ts;
  var r=mnCalib(m,0,{survey:sur});
  if(r.ok && r.trunc){                    /* WMAX 截断 ⟹ 用解出的 Ω₀ 再标一次（局部线性修正） */
    var r2=mnCalib(m,r.panelOm*Math.pow(simS(),1.5),{survey:sur});
    if(r2.ok) r=r2;
  }"""))

# ── 3. 失败分支带取证 ──────────────────────────────────────────────
REPL.append((
"""    if(el){ el.className='mcard'; el.innerHTML='<span class="hd">⚠ m = '+m+' 标定失败</span>'
      +'<span class="bad">'+r.why+'</span><br><span class="k">已回退到手调 τ / Ω₀。</span>'; }""",
"""    if(el){ el.className='mcard'; el.innerHTML='<span class="hd">⚠ m = '+m+' 标定失败</span>'
      +'<span class="bad">'+r.why+'</span>'
      +'<br><span class="k">已回退到手调 τ / Ω₀。试了 '
      +((r.survey&&r.survey.nCand)||MN.nCand||0)+' 条候选轨道'
      +(r.survey&&r.survey.ok?'（其中 '+r.survey.nOk+' 条能振荡，但选中那条在 m='+m+' 的窗口里又不行）':'')
      +'。</span>'; }"""))

# ── 4. 记录选轨元数据 ─────────────────────────────────────────────
REPL.append((
"""  MN.panelOm=r.panelOm; MN.extAt=(r.ext!==undefined?r.ext:0)|0; MN.k=1;
  MN.trunc=!!r.trunc; MN.warn=r.warn||'';""",
"""  MN.panelOm=r.panelOm; MN.extAt=(r.ext!==undefined?r.ext:0)|0; MN.k=1;
  MN.trunc=!!r.trunc; MN.warn=r.warn||'';
  MN.seedTag=(r.seedTag===undefined?-1:r.seedTag); MN.syn=!!r.syn; MN.frac=r.frac||0;
  MN.nCand=r.nCand||0; MN.nOk=r.nOk||0;
  MN.Tmin=r.Tmin||r.T; MN.Tmax=r.Tmax||r.T;"""))

# ── 5. τ 不按量程截断 ─────────────────────────────────────────────
REPL.append((
"""  R.span = Math.min(MN_HI,Math.max(MN_LO,r.span));
  R.OM0  = Math.min(24,Math.max(0,r.panelOm));
  var s1=document.getElementById('sSP'), s2=document.getElementById('sOM');
  var v1=document.getElementById('vSP'), v2=document.getElementById('vOM');
  if(s1){ s1.value=R.span; s1.disabled=true; }""",
"""  /* v9.45：**不按滑条量程截断**。T_ρ≈4.4 s 时 m=12 要 52.8 s，旧上限 48 会静默截掉 4.8 s
     ⟹ 少一个瓣却照样显示「成功」，这比失败更难发现。滑条已 disabled，只做视觉同步，
     所以把它 max 临时撑到真值之上（mnOff 里还原）。 */
  R.span = Math.max(0.5, r.span);
  R.OM0  = Math.min(24,Math.max(0,r.panelOm));
  var s1=document.getElementById('sSP'), s2=document.getElementById('sOM');
  var v1=document.getElementById('vSP'), v2=document.getElementById('vOM');
  if(s1){ if(!MN.spanMax) MN.spanMax=+s1.max||MN_HI;
          if(+(s1.max) < R.span*1.02) s1.max=String(Math.ceil(R.span*1.02));
          s1.value=R.span; s1.disabled=true; }"""))

# ── 6. mnOff 还原滑条 max ─────────────────────────────────────────
REPL.append((
"""  var s1=document.getElementById('sSP'), s2=document.getElementById('sOM');
  if(s1)s1.disabled=false; if(s2)s2.disabled=false;""",
"""  var s1=document.getElementById('sSP'), s2=document.getElementById('sOM');
  if(s1){ s1.disabled=false; if(MN.spanMax) s1.max=String(MN.spanMax); }
  if(s2)s2.disabled=false;
  MN.survey=null; MN.nCand=0; MN.nOk=0; MN.seedTag=-1; MN.syn=false; MN.frac=0;"""))

# ── 7. 卡片加「轨道」一行 ─────────────────────────────────────────
REPL.append((
"""  var h='<span class="hd">⚠ 自动接管中 · m = '+MN.m+' 芒（这两项已标红）</span>';
  h+='<span class="k">① 瓣数：</span>""",
"""  var h='<span class="hd">⚠ 自动接管中 · m = '+MN.m+' 芒（这两项已标红）</span>';
  if(MN.nCand){
    var sp=(MN.Tmax-MN.Tmin)/Math.max(1e-9,MN.T)*100;
    h+='<span class="k">轨道：</span>自动选<b>第 '+MN.seedTag+' 颗</b>'
      +(MN.syn?'<b class="bad">（画面可用起点 '+MN.nCand+' 条、原起点会内落贴壁 ⟹ 改用内部探针 '
             +(MN.frac*100).toFixed(0)+'% 赤道半径）</b>':'')
      +' <span class="k">共试 '+MN.nCand+' 条、'+MN.nOk+' 条能振荡，T<sub>ρ</sub> 散布 '
      +sp.toFixed(1)+'%；选轨耗时 '+MN.sms.toFixed(0)+' ms</span><br>';
  }
  h+='<span class="k">① 瓣数：</span>"""))

# ── 8. __egg.mn() 导出新字段 ──────────────────────────────────────
REPL.append((
"""    mn:function(){return {on:MN.on,m:MN.m,T:MN.T,Tm:MN.Tm,Tn:MN.Tn,Tbad:MN.Tbad,Thm:MN.Thm,Tnh:MN.Tnh,C:MN.C,span:MN.span,panelOm:MN.panelOm,
                           extAt:MN.extAt,k:MN.k,trunc:MN.trunc,warn:MN.warn,ms:MN.ms,
                           T0:MN_T0,LO:MN_LO,HI:MN_HI};},""",
"""    mn:function(){return {on:MN.on,m:MN.m,T:MN.T,Tm:MN.Tm,Tn:MN.Tn,Tbad:MN.Tbad,Thm:MN.Thm,Tnh:MN.Tnh,C:MN.C,span:MN.span,panelOm:MN.panelOm,
                           extAt:MN.extAt,k:MN.k,trunc:MN.trunc,warn:MN.warn,ms:MN.ms,
                           T0:MN_T0,LO:MN_LO,HI:MN_HI,
                           /* v9.45 自动选轨：探针要能验证「不是靠 seedFor(0) 撞对的」 */
                           seedTag:MN.seedTag,syn:MN.syn,frac:MN.frac,nCand:MN.nCand,nOk:MN.nOk,
                           Tmin:MN.Tmin,Tmax:MN.Tmax,sms:MN.sms,spanMax:MN.spanMax,
                           survey:(MN.survey?{ok:MN.survey.ok,nCand:MN.survey.nCand,
                                              nOk:MN.survey.nOk,T:MN.survey.T,
                                              tag:MN.survey.tag,syn:!!MN.survey.syn}:null)};},
    mnSurvey:mnSurvey,mnRun:mnRun,mnCands:mnCands,"""))

# ── 9. 面板文案：说明「起点自动选」 ───────────────────────────────
REPL.append((
"""          <br>⚠ 开启时自动关「双线并绕」（两族 T<sub>ρ</sub> 不同，会叠出两层芒）与「呼吸」（λ 变 ⟹ T<sub>ρ</sub> 变）。""",
"""          <br>⚠ 开启时自动关「双线并绕」（两族 T<sub>ρ</sub> 不同，会叠出两层芒）与「呼吸」（λ 变 ⟹ T<sub>ρ</sub> 变）。
          <br>★ <b>起点自动选</b>（v9.45）：温度计不能随便挑 —— 默认档第 1 颗种子会<b>一路内落贴壁</b>
          （ρ 0.686→0.07，实测 9 s 内 0 个极大 / 1 个极小），拿它测周期必然失败，这正是此前「只有 m=0 能用」的原因。
          现在逐颗试跑，取<b>能用轨道 T<sub>ρ</sub> 的中位</b>；「单周期环」把粒子数收到 1 时，
          还会沿 ρ 补几条内部探针（只挪体温计落点，不改你的参数）。"""))

s = io.open(SRC, 'r', encoding='utf-8').read()
orig = len(s)
out = s
for k, (a, b) in enumerate(REPL, 1):
    c = out.count(a)
    assert c == 1, ('REPL#%d 命中 %d 次' % (k, c), a[:60])
    out = out.replace(a, b, 1)

# 复核：每条新串都在、每条旧串只在「不该有」的地方没有
for k, (a, b) in enumerate(REPL, 1):
    assert b in out, ('新串缺失 #%d' % k)
assert out.count('function mnSurvey(') == 1
assert out.count('mnSurvey:mnSurvey') == 1
assert out.count('MN.spanMax') >= 3
assert len(out) > orig

TMP = SRC + '.tmp'
io.open(TMP, 'w', encoding='utf-8', newline='\n').write(out)
chk = io.open(TMP, 'r', encoding='utf-8').read()
assert chk == out
for feat in ['轨道：', '起点自动选', 'mnCands:mnCands']:
    assert feat in chk, feat
shutil.copyfile(TMP, SRC)
os.remove(TMP)
print('ok  %d -> %d chars (delta %+d)' % (orig, len(out), len(out) - orig))
print('bytes', os.path.getsize(SRC))
