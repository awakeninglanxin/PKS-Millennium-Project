# -*- coding: utf-8 -*-
"""patch_egg_seedgeom2_20261105.py —— v9.40 第二刀：读数带口径 + 三个一键预设

第一刀已把 6% 提成参数（seedH/seedRin/seedSpan），但实测暴露两个问题：
  ① 探针 C1 判据错：rin=0 时 N=18 的 min|ρ| 仍是 13.75%（抽样下界，不是参数没生效）
     ⟹ 真「贴中轴」必须 rin→0 **且** span 小，于是加一键预设，别让人手拖两根滑杆。
  ② 读数只给实测区间，读者会以为「环带宽度 0.80 应该铺到 86%」，却看到 80.5%
     ⟹ 同时给**理论区间**（与 N 无关）与 N=18 实测区间，各带口径。

另外：呼吸会改 λ ⟹ 泡高变 ⟹ 百分比变。加 1.2 s 刷新，但字符串没变就不写 DOM。

用法：py -3.12 scripts_补充/patch_egg_seedgeom2_20261105.py
"""
import io
import os
import shutil
import sys

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
SRC = os.path.join(ROOT, '黄金极限蛋外鞘_呼吸渐变动画.html')
TMP = os.path.join(ROOT, '_tmp_seedgeom2.html')

OLD_HINT = """function updSeedHint(){
  var box=document.getElementById('hSeedG'); if(!box)return;
  var G=seedGeom();
  var f2v=function(x){return (Math.round(x*100)/100).toFixed(2);};
  var stock=G.zPctStock;
  box.innerHTML=
    '实测（当前档，N='+G.n+'）：半厚 <b>'+f2v(G.zAbsMin)+' ~ '+f2v(G.zAbsMax)+
    '</b>（sc='+f2v(G.sc)+'）⟹ 占泡高 <b>'+f2v(G.zPctMin)+'% ~ '+f2v(G.zPctMax)+'%</b>'+
    '（泡高 Z<sub>HI</sub>−Z<sub>LO</sub> = '+f2v(G.H)+'）。<br>'+
    '径向 ρ 从 <b>'+f2v(G.rPctMin)+'%</b> 铺到 <b>'+f2v(G.rPctMax)+
    '%</b> 赤道半径（ρ<sub>e0</sub> = '+f2v(G.rhoe0)+'）。<br>'+
    '<b>怎么更贴赤道</b>：拖小「薄盘半厚 h」；<b>怎么更贴中轴</b>：拖小「内圈起点」并拖小「环带宽度」。'+
    'h 拖到 0.002 时厚度只剩出厂值的 1/30。<br>'+
    '⚠️ 三个参数只对「赤道薄盘」档生效（另两档会变灰，值保留）。'+
    '行星子全落在 z=0 上，就落进<b>精确不变流形</b>，整条丝退化成直线 —— 这是物理，不是渲染 bug。<br>'+
    '🔴 出厂值核对：旧文案「只占泡高 6%」是把参数值 0.06 当成了百分比；'+
    '出厂档实测算得 <b>'+f2v(stock)+'%</b>，差 <b>'+f2v(6/Math.max(1e-9,stock))+' 倍</b>，此处已改为实算。';
}
"""

NEW_HINT = """var _seedHintCache='';
function updSeedHint(){
  var box=document.getElementById('hSeedG'); if(!box)return;
  var G=seedGeom();
  var q=function(x){return (Math.round(x*100)/100).toFixed(2);};
  var sc=G.sc,H=Math.max(1e-9,G.H),re=Math.max(1e-9,G.rhoe0);
  /* 理论区间：只由三个参数与几何定，与实际抽了几个点无关 */
  var zLo=R.seedH/6*sc, zHi=R.seedH*sc;
  var rLo=R.seedRin*sc,  rHi=R.seedRin*sc+R.seedSpan*re;
  var stock=G.zPctStock;
  var html=
    '<b>理论区间</b>（与本档画几条丝无关）：|z| ∈ ['+q(zLo)+', '+q(zHi)+'] ⟹ 占泡高 '+
    q(zLo/H*100)+'% ~ '+q(zHi/H*100)+'%；ρ ∈ ['+q(rLo/re*100)+'%, '+q(rHi/re*100)+'%] 赤道半径。<br>'+
    '<b>N='+G.n+' 实测</b>：|z| ∈ ['+q(G.zAbsMin)+', '+q(G.zAbsMax)+']（占泡高 '+
    q(G.zPctMin)+'% ~ '+q(G.zPctMax)+'%），ρ ∈ ['+q(G.rPctMin)+'%, '+q(G.rPctMax)+
    '%]。<b>实测总比理论窄</b>—— 抽 n 个点的最大值够不到端点，这是抽样，不是参数没生效。<br>'+
    '泡高 Z<sub>HI</sub>−Z<sub>LO</sub> = '+q(H)+'（λ 呼吸时它会变，百分比跟着变；'
    +'所以「厚度」按长度读，「贴不贴」按百分比读）。<br>'+
    '<b>贴赤道</b>＝拖小「薄盘半厚 h」（到 0.002 只剩出厂 1/30）；'
    '<b>贴中轴</b>＝「内圈起点」拖到 0 ＋「环带宽度」拖小，<b>两个一起</b>才看得出来'
    '（只拖内圈起点，18 条丝里最近那条仍可能落在 15% 处 —— 那是抽样下界）。<br>'+
    '⚠️ 只对「赤道薄盘」档生效（另两档变灰，值保留）。行星子全落在 z=0 上就进了'
    '<b>精确不变流形</b>，整条丝退化成直线 —— 物理，不是 bug。<br>'+
    '🔴 旧文案「只占泡高 6%」是把参数值 0.06 当成了百分比：出厂档实算 <b>'+q(stock)+
    '%</b>，差 <b>'+q(6/Math.max(1e-9,stock))+' 倍</b>（λ=0 时 8 倍、λ=1 时约 11 倍），此处已改实算。';
  if(html===_seedHintCache) return;      /* 呼吸每帧都会调，内容没变就别动 DOM */
  _seedHintCache=html; box.innerHTML=html;
}
"""

OLD_SETTER = """function _seedClamp(id,vid,key,lo,hi,dec){
  var v=R[key], cl=Math.max(lo,Math.min(hi,v));
  if(!isFinite(v)) cl=(lo+hi)/2;
  R[key]=cl;
  var s=document.getElementById(id); if(s&&Math.abs(parseFloat(s.value)-cl)>1e-12) s.value=String(cl);
  var t=document.getElementById(vid); if(t) t.textContent=cl.toFixed(dec);
  _seedReseed(); return cl;
}
function setSeedH(v){ R.seedH=+v; return _seedClamp('sSH','vSH','seedH',0.002,0.060,3); }
function setSeedRin(v){ R.seedRin=+v; return _seedClamp('sSR','vSR','seedRin',0,3.000,3); }
function setSeedSpan(v){ R.seedSpan=+v; return _seedClamp('sSS','vSS','seedSpan',0.05,1.20,2); }
"""

NEW_SETTER = """/* 三个参数一次写全（预设按钮要一次改三个，别连撒三次种） */
var SEED_LIM={seedH:[0.002,0.060,3],seedRin:[0,3.000,3],seedSpan:[0.05,1.20,2]};
function setSeedGeom(h,rin,span){
  var ins=[[ 'seedH',h,'sSH','vSH'],['seedRin',rin,'sSR','vSR'],['seedSpan',span,'sSS','vSS']];
  for(var i=0;i<ins.length;i++){
    var k=ins[i][0], v=ins[i][1], lim=SEED_LIM[k];
    if(v===undefined||v===null||!isFinite(+v)) continue;
    R[k]=Math.max(lim[0],Math.min(lim[1],+v));
  }
  for(i=0;i<ins.length;i++){
    var k2=ins[i][0], lim2=SEED_LIM[k2], val=R[k2];
    var s=document.getElementById(ins[i][2]);
    if(s&&Math.abs(parseFloat(s.value)-val)>1e-12) s.value=String(val);
    var t=document.getElementById(ins[i][3]);
    if(t) t.textContent=val.toFixed(lim2[2]);
  }
  _seedReseed();
  return {h:R.seedH,rin:R.seedRin,span:R.seedSpan};
}
function setSeedH(v){ return setSeedGeom(v,null,null).h; }
function setSeedRin(v){ return setSeedGeom(null,v,null).rin; }
function setSeedSpan(v){ return setSeedGeom(null,null,v).span; }
"""

OLD_ROW = """      <div class="row" id="rowSeedH">
"""
NEW_ROW = """      <div class="presets" id="seedGPick">
        <button class="gh" data-sg="thin">贴赤道</button>
        <button class="gh" data-sg="axis">贴中轴</button>
        <button class="gh on" data-sg="stock">出厂薄盘</button>
      </div>
      <div class="row" id="rowSeedH">
"""

OLD_TAIL = """bind('sSS','vSS','seedSpan',function(x){return x.toFixed(2)},function(){setSeedSpan(R.seedSpan);});
syncSeedRows(); updSeedHint();
"""

NEW_TAIL = """bind('sSS','vSS','seedSpan',function(x){return x.toFixed(2)},function(){setSeedSpan(R.seedSpan);});
/* 一键预设：老师要的两件事各给一个按钮，省得手拖两根滑杆还看不出差别。
   三档都是**参数组合**，不是新档位 —— 语义仍属「赤道薄盘」。 */
(function(){
  var box=document.getElementById('seedGPick'); if(!box)return;
  var PR={thin:[0.006,0.06,0.80],axis:[0.06,0,0.15],stock:[0.06,0.06,0.80]};
  var bs=box.getElementsByTagName('button'),i;
  function sync(k){ for(var j=0;j<bs.length;j++)
    bs[j].className='gh'+(bs[j].getAttribute('data-sg')===k?' on':''); }
  for(i=0;i<bs.length;i++)
    bs[i].onclick=function(){
      var k=this.getAttribute('data-sg'), p=PR[k]; if(!p)return;
      setSeedGeom(p[0],p[1],p[2]); sync(k);
    };
  window.__syncSeedPick=sync;
})();
syncSeedRows(); updSeedHint();
setInterval(function(){ if(R.seedMode===0) updSeedHint(); },1200);
"""


def main():
    s = io.open(SRC, 'r', encoding='utf-8').read()
    n0 = len(s)
    reps = [('updSeedHint', OLD_HINT, NEW_HINT),
            ('setter块', OLD_SETTER, NEW_SETTER),
            ('presets行', OLD_ROW, NEW_ROW),
            ('尾部', OLD_TAIL, NEW_TAIL)]
    bad = False
    for name, a, b in reps:
        c = s.count(a)
        print('%-10s 期望 1 命中 %d %s' % (name, c, 'OK' if c == 1 else '<<< 不唯一/缺失'))
        if c != 1:
            bad = True
    if bad:
        print('PRE-FAIL：未写盘')
        return 1

    out = s
    for name, a, b in reps:
        out = out.replace(a, b, 1)

    checks = [
        (out.count('function updSeedHint(){') == 1, 'updSeedHint 只一份'),
        ('var _seedHintCache=' in out, '去重缓存已加'),
        (out.count('function setSeedGeom(h,rin,span)') == 1, 'setSeedGeom 一份'),
        (out.count('function _seedClamp(') == 0, '旧 _seedClamp 已清'),
        (out.count('id="seedGPick"') == 1 and out.count('data-sg="thin"') == 1
         and out.count('data-sg="axis"') == 1 and out.count('data-sg="stock"') == 1, '三个预设按钮齐'),
        ('setInterval(function(){ if(R.seedMode===0) updSeedHint(); },1200);' in out, '1.2s 刷新在'),
        (out.count('bind(\'sSH\'') == 1, 'sSH 仍只 bind 一次'),
        ('seedGeom:seedGeom,' in out, 'API 未被动坏'),
    ]
    for ok, msg in checks:
        print('%-28s %s' % (msg, 'OK' if ok else '<<< FAIL'))
        if not ok:
            print('POST-FAIL：未写盘')
            return 1

    io.open(TMP, 'w', encoding='utf-8', newline='\n').write(out)
    assert io.open(TMP, 'r', encoding='utf-8').read() == out
    print('\n长度 %d -> %d（+%d）' % (n0, len(out), len(out) - n0))
    shutil.copyfile(TMP, SRC)
    print('已写回：%d bytes' % os.stat(SRC).st_size)
    return 0


if __name__ == '__main__':
    sys.exit(main())
