# -*- coding: utf-8 -*-
"""
patch_seg_vlaw.py —— 给 seg_orbit_spin.html 加「三层速度律」面板

做四件事：
  1. 顶栏下拉：ramp(原行为) / p=0 / p=1 / p=1.5 / p=2 五档；layerSpeed(i) 按档计算
  2. 面板实时读数：ρ / 公转 ω / 公转 v / 自转 (n+1)ω 的四行三层比 + 反算 p
  3. 「中层→几何中项」按钮：把中层滚筒数调到让 ρ中 ≈ √(ρ内·ρ外)
  4. 修两处旧硬编码：粒子 vt 的 [1,2.5,6.25]、sub=Math.round(layerSpeed) 可能为 0

文件是 CRLF（353 对），所有插入块一律 .replace('\n','\r\n')。
用法： py -3.12 patch_seg_vlaw.py [--dry]
"""
import sys, os, hashlib

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'seg_orbit_spin.html')
DRY = '--dry' in sys.argv


def nl(t):
    return t.replace('\n', '\r\n')


CSS_ADD = nl('''
/* ==== 三层速度律面板（2026-11-01 增） ==== */
.vlrow{display:flex;gap:6px;align-items:center;justify-content:center;flex-wrap:wrap;font-size:.62em;color:#556;margin:2px 0}
.vlrow .vlab{font-weight:bold;color:#445}
.vlrow select{font-size:1em;padding:1px 3px;background:#fff;color:#333;border:1px solid #ccc;border-radius:4px}
.vlrow button{font-size:1em;padding:2px 8px;background:#1d9e75;border:none;color:#fff;border-radius:4px;cursor:pointer}
.vlrow button:hover{background:#178a66}
.vlrow .vlnote{color:#889}
#vLawTab{margin:1px auto 2px;max-width:960px;overflow-x:auto}
.vltab{width:100%;border-collapse:collapse;font-size:.58em;color:#445}
.vltab th,.vltab td{border:1px solid #ddd;padding:1px 5px;text-align:center;white-space:nowrap}
.vltab th{background:#f0f0f5;font-weight:bold}
.vltab td.lab{text-align:left}
.vljudge{font-size:.58em;color:#556;text-align:center;line-height:1.5;margin-top:2px}
.vljudge b{color:#c0392b}
''')

HTML_ADD = nl('''
<div class="vlrow">
  <span class="vlab">三层速度律</span>
  <select id="vLawSel" onchange="onVLawChange(this.value)">
    <option value="ramp">ramp 档 base^i（原行为 · 外层快）</option>
    <option value="p2">p=2 角动量守恒 ω∝ρ⁻²（内层快）</option>
    <option value="p15">p=1.5 开普勒场 ω∝ρ⁻¹·⁵</option>
    <option value="p1">p=1 线速度相同（固态盘）</option>
    <option value="p0">p=0 刚体同转（三层同步）</option>
  </select>
  <button onclick="setMiddleGeoMean()">中层 → 几何中项</button>
  <span class="vlnote">改滚筒数会改 ρ，读数实时重算</span>
</div>
<div id="vLawTab"></div>
''')

JS_LAYER = nl('''/* ============================================================
   三层速度律（2026-11-01）：ω_i 与 ρ_i 的关系
   ramp  : ω_i = base^i·ω_0，base 由 rampProg 从 1 爬到 2.5  ⟹ 外层快（原行为）
   p0..p2: ω_i = (ρ_0/ρ_i)^p·ω_0
           p=0 刚体 / p=1 线速度均匀 / p=1.5 开普勒 / p=2 角动量守恒（内层快）
   ============================================================ */
const VLAW_P={p0:0,p1:1,p15:1.5,p2:2};
function layerSpeed(i){
  if(vLaw==='ramp'){const base=1+1.5*rampProg;return Math.pow(base,i);}
  const p=VLAW_P[vLaw];
  const r0=(geo&&geo.layers[0].orbit)||1, ri=(geo&&geo.layers[i].orbit)||1;
  return Math.pow(r0/ri,p);
}
function spdMul(i){return Math.max(0.02,layerSpeed(i));}
function onVLawChange(v){vLaw=v;rampProg=0;vlawReport();}
function f4(x,d){return isFinite(x)?x.toFixed(d===undefined?4:d):'—';}
function vlawReport(){
  if(!geo||!geo.layers||geo.layers.length<3)return;
  const L=geo.layers, r=L.map(l=>l.orbit), w=L.map((l,i)=>layerSpeed(i));
  const v=w.map((x,i)=>x*r[i]);
  const ws=L.map((l,i)=>(l.num+1)*w[i]);          /* 纯滚动：ω_self ∝ (n+1)·ω_orb */
  const n=L.map(l=>l.num);
  const gm=Math.sqrt(r[0]*r[2]), dev=gm>0?r[1]/gm-1:0;
  const pEff=(w[0]>0&&w[2]>0&&r[2]>r[0])?Math.log(w[2]/w[0])/Math.log(r[0]/r[2]):NaN;
  const sq=Math.pow(r[0]/r[2],2);                 /* 平方律：外/内 = (ρ内/ρ外)² */
  const e1=document.getElementById('vLawInfo');
  let h='<table class="vltab"><tr><th>量</th><th>内</th><th>中</th><th>外</th><th>中/内</th><th>外/中</th><th>外/内</th></tr>';
  function row(name,arr,dec){
    h+='<tr><td class="lab">'+name+'</td><td>'+f4(arr[0],dec)+'</td><td>'+f4(arr[1],dec)+'</td><td>'+f4(arr[2],dec)+'</td>'+
       '<td>'+f4(arr[1]/arr[0])+'</td><td>'+f4(arr[2]/arr[1])+'</td><td>'+f4(arr[2]/arr[0])+'</td></tr>';
  }
  row('半径 ρ (cm) · 滚筒数 '+n.join('/'),r,2);
  row('公转角速度 ω',w,4);
  row('公转线速度 v = ωρ',v,4);
  row('自转角速度 ∝(n+1)·ω',ws,4);
  h+='</table>';
  const dirTxt=(w[2]>w[0])?'外层快':(w[2]<w[0]?'内层快':'三层同速');
  const jt='ω 的 <b>外/内 = '+f4(w[2]/w[0])+'</b>（'+dirTxt+'） · 反算 p = <b>'+f4(pEff,3)+'</b>'
    +' · 平方律目标 (ρ内/ρ外)² = <b>'+f4(sq)+'</b>（即内层快 '+f4(1/sq,3)+' 倍）'
    +'<br>中层 ρ = '+f4(r[1],2)+' cm vs 几何中项 √(ρ内·ρ外) = '+f4(gm,2)+' cm ⟹ 偏 <b>'
    +(dev>=0?'+':'')+f4(dev*100,1)+'%</b> · 两级倍率 '+f4(w[1]/w[0])+' / '+f4(w[2]/w[1])
    +'（差 '+f4(Math.abs(w[1]/w[0]/(w[2]/w[1])-1)*100,1)+'%）';
  const t=document.getElementById('vLawTab');
  if(t)t.innerHTML=h+'<div class="vljudge">'+jt+'</div>';
}
/* 中层 → 几何中项：让两级倍率相等（平方律 + 三层的必要条件） */
function setMiddleGeoMean(){
  if(!geo||!geo.layers)return;
  const r0=geo.layers[0].orbit, r2=geo.layers[2].orbit, gm=Math.sqrt(r0*r2);
  const BR1=geo.layers[1].BR, n1=geo.layers[1].num, del=geo.layers[1].orbit-BR1;
  if(!(BR1>0&&n1>0))return;
  const guess=Math.round(n1*((gm-del)/BR1));
  let best=null;
  for(let n=Math.max(4,guess-3);n<=Math.min(60,guess+3);n++){
    document.getElementById('rn1').value=n; document.getElementById('rnn1').value=n;
    rollerNumAuto=false; rebuild();
    const d=Math.abs(geo.layers[1].orbit-gm);
    if(!best||d<best.d)best={n:n,d:d};
  }
  if(best){document.getElementById('rn1').value=best.n;document.getElementById('rnn1').value=best.n;rollerNumAuto=false;rebuild();}
  vlawReport();
}
''')

JS_GLOBALS = 'let vLaw=\'ramp\';'

anchors = [
    # (描述, old, new, 期望次数)
    ('CSS 折叠规则', '#header.collapsed .htpanel,#header.collapsed .smoothbar,#header.collapsed .info{display:none}',
     '#header.collapsed .htpanel,#header.collapsed .smoothbar,#header.collapsed .info,#header.collapsed .vlrow,#header.collapsed #vLawTab{display:none}', 1),
    ('CSS 新增', '</style>', CSS_ADD.rstrip('\r\n') + '</style>', 1),
    ('HTML 面板', '<div class="info" id="statusBar"></div>',
     '<div class="info" id="statusBar"></div>' + HTML_ADD.rstrip('\r\n'), 1),
    ('全局变量', 'let spiralTrail=[],bSpiralTrail=[],trajTrail=[[],[],[]],trailMul=1,rampProg=0,rampRate=0.002,selfRotLocked=true,selfRotOver=[-1,-1,-1],selfAngles=[0,0,0];',
     'let spiralTrail=[],bSpiralTrail=[],trajTrail=[[],[],[]],trailMul=1,rampProg=0,rampRate=0.002,selfRotLocked=true,selfRotOver=[-1,-1,-1],selfAngles=[0,0,0];' + JS_GLOBALS, 1),
    ('layerSpeed 重写', 'function layerSpeed(i){const base=1+1.5*rampProg;return Math.pow(base,i);}',
     JS_LAYER.rstrip('\r\n'), 1),
    ('粒子 vt 硬编码', '[1,2.5,6.25][ri]*0.01*(0.5+Math.random())',
     'spdMul(ri)*0.01*(0.5+Math.random())', 2),
    ('sub 取整保护', 'sub=Math.round(layerSpeed(i))', 'sub=Math.max(1,Math.round(layerSpeed(i)))', 1),
    ('状态栏挂钩', "document.getElementById('smoothVal').textContent=sc+'分';}",
     "document.getElementById('smoothVal').textContent=sc+'分';vlawReport();}", 1),
]

b = open(P, 'rb').read()
md5_before = hashlib.md5(b).hexdigest()
s = b.decode('utf-8')

print('原体积 %d  md5 %s  CRLF %d' % (len(b), md5_before[:10], b.count(b'\r\n')))

for name, old, new, want in anchors:
    c = s.count(old)
    status = 'OK ' if c == want else ('已有' if (c == 0 and new in s) else 'FAIL')
    print('  [%s] %-16s count=%d want=%d' % (status, name, c, want))
    if c == 0 and new in s:
        continue            # 幂等：已经打过
    if c != want:
        print('   ⟹ 锚点不符，中止')
        sys.exit(1)
    s = s.replace(old, new)

out = s.encode('utf-8')
print('新体积 %d  (+%d)  CRLF %d  LF %d' % (len(out), len(out) - len(b), out.count(b'\r\n'), out.count(b'\n')))

if DRY:
    print('--dry：未写盘')
    sys.exit(0)

with open(P, 'r+b') as f:
    f.seek(0)
    f.write(out)
    f.truncate()
print('已写盘  md5', hashlib.md5(out).hexdigest()[:10])
