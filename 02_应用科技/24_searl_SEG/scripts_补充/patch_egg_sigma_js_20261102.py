# -*- coding: utf-8 -*-
"""蛋外鞘 v9.24 第 1 步（续）：σ / τ 的 JS 接线
   - setSigma 成为「反流」的唯一入口（旧 setFlowRev 委托给它 ⟹ 旧探针语义不变）
   - syncFlowUI 同步 σ 读数
   - btnWF 只反壁
   - __egg 暴露 setSigma / sigma / setWallFlip / wallFlipOn
"""
import argparse
import hashlib
import sys

P = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"

ap = argparse.ArgumentParser()
ap.add_argument('--dry', action='store_true')
a = ap.parse_args()

d = open(P, 'rb').read()
t = d.decode('utf-8')
print('before', len(d), 'B | md5', hashlib.md5(d).hexdigest()[:10])

E = []

# ---------- 1) setSigma 作为唯一入口 + setFlowRev 委托 ----------
E.append((
    '''function setFlowRev(on){
  R.flowRev=!!on;''',
    '''/* v9.24 σ 连续：**唯一入口**。σ∈[−1,1]；σ=0 = 只留软墙+环向（纯绕轴转，有界中间态）。
   「⇄ 反流」按钮 = setSigma(∓1)，拖 σ 滑条 = setSigma(任意值)，__egg 也走这里。 */
function setSigma(v){
  var sg=+v; if(!(sg===sg)) sg=1;
  if(sg<-1)sg=-1; else if(sg>1)sg=1;
  R.sigma=sg;
  R.flowRev=(sg<0);
  var s=document.getElementById('sSG');
  if(s && Math.abs(parseFloat(s.value)-sg)>1e-9) s.value=sg;
  syncFlowUI(); applySim(); markDirty();
  return sg;
}
/* 旧入口（v9.10）：保留为「±1 两档」的别名，历史探针与 __egg.setFlowRev 全部照旧 */
function setFlowRev(on){ return setSigma(on?-1:1); }
function _setFlowRevLegacy(on){
  R.flowRev=!!on;''',
    1))

# ---------- 2) syncFlowUI 同步 σ 读数 ----------
E.append((
    '''  var h=document.getElementById('hFlip');
  if(h)h.className='hint'+(R.timeRev?' warn':'');
}''',
    '''  var h=document.getElementById('hFlip');
  if(h)h.className='hint'+(R.timeRev?' warn':'');
  /* v9.24：σ 滑条与读数（拖滑条 / 点反流按钮 / __egg 都汇总到这里） */
  var sg=(R.sigma===undefined?1:R.sigma);
  var ss=document.getElementById('sSG');
  if(ss && Math.abs(parseFloat(ss.value)-sg)>1e-9) ss.value=sg;
  var sv=document.getElementById('vSG');
  if(sv){
    var zero=Math.abs(sg)<1e-9;
    sv.textContent=(sg>0?'+':'')+sg.toFixed(2)+' · '+(zero?'只绕轴':(sg>0?'正流':'反流'));
    sv.className='v'+(zero?' dim':'');
  }
  var wv=document.getElementById('vWF'), wb=document.getElementById('btnWF');
  if(wb){wb.textContent='⧖ 只反壁 · '+(R.wallFlip?'开':'关');
         wb.className='gh'+(R.wallFlip?' on':'');}
  if(wv){wv.textContent=R.wallFlip?'−1 · 壁向外推（反笼子）':'+1 · 壁向内收';
         wv.className='v'+(R.wallFlip?' warn':'');}
}''',
    1))

# ---------- 3) σ 滑条监听 ----------
E.append((
    "bind('sEP','vEP','EPS',f3,function(){applySim();markDirty();});",
    """bind('sEP','vEP','EPS',f3,function(){applySim();markDirty();});
/* v9.24 σ 连续：走 setSigma 这一条入口（不另写一套 ⟹ 避免相似律锁定那种三入口分叉） */
(function(){
  var s=document.getElementById('sSG'); if(!s)return;
  s.addEventListener('input',function(){ setSigma(parseFloat(s.value)); });
})();""",
    1))

# ---------- 4) setWallFlip + 初始化（挂在 setFlowRev(false) 初始化之后） ----------
E.append((
    "setFlowRev(false);   /* 初始化：按钮文字 + P.FLIP=0 */",
    """setFlowRev(false);   /* 初始化：按钮文字 + P.FLIP=0（现在走 setSigma(1)） */
/* v9.24 只反壁：τ=−1 ⟹ v_C 反号，外鞘从「往里收」变「往外推」（反笼子，有界） */
function setWallFlip(on){
  R.wallFlip=!!on;
  syncFlowUI(); applySim(); markDirty();
  return !!R.wallFlip;
}
var _wfBtn=document.getElementById('btnWF');
if(_wfBtn)_wfBtn.onclick=function(){setWallFlip(!R.wallFlip);};
syncFlowUI();        /* σ / τ 读数初始化（不重复 applySim） */""",
    1))

# ---------- 5) __egg 暴露 ----------
E.append((
    "    setFlowRev:setFlowRev,flowRevOn:function(){return !!R.flowRev;},",
    """    setFlowRev:setFlowRev,flowRevOn:function(){return !!R.flowRev;},
    /* v9.24：σ 连续 + 壁符号 */
    setSigma:setSigma,sigma:function(){return (R.sigma===undefined?1:R.sigma);},
    setWallFlip:setWallFlip,wallFlipOn:function(){return !!R.wallFlip;},""",
    1))

if a.dry:
    for old, new, n in E:
        c = t.count(old)
        print('  count %d (want %d) | %s' % (c, n, old[:70].replace('\n', '⏎')))
    sys.exit(0)

for old, new, n in E:
    c = t.count(old)
    assert c == n, 'anchor count %d != %d: %r' % (c, n, old[:90])
    t = t.replace(old, new)

b = t.encode('utf-8')
with open(P, 'r+b') as f:
    f.seek(0)
    f.write(b)
    f.truncate()
print('after ', len(b), 'B | md5', hashlib.md5(b).hexdigest()[:10])
