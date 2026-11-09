# -*- coding: utf-8 -*-
"""patch_egg_ovclip_20261105.py —— v9.49 越界段绘制层裁剪（不动积分、不动任何数值基线）

背景：严格逆时档下软壁恢复力反号 ⇒ 粒子真的被推出壳外（实测 16 段端点在外、
最深 0.556R）。这是物理，不该改。但 `integrateP` 一步跨 0.68R 只落一个终点 ⇒
画面上是一条僵直长线穿出壳壁，看着像画错了。

试过的路（已回滚，脚本留在 revert_egg_substep_20261105.py）：
  在积分里做局部步长减半 —— 更准，但 18 颗粒子 **1 s 内全部清空**（画面全空），
  因为粗步长本来把逃逸"拖慢"了。⇒ 老师要的是别把线画到壳外，不是让粒子快点消失。

本补丁：存点时给每个点打「是否在壳外」标记（`OVF[i][k]`），绘制时**跳过任一端点
在壳外的线段**。轨迹数据一分不动 ⇒ 所有数值基线（T_ρ、m 芒、越界 EMA）逐位不变。
按钮可切回「照画」，HUD 同时报出被裁段数 —— 不是偷偷藏掉。
"""
import io, hashlib, os

SRC = '黄金极限蛋外鞘_呼吸渐变动画.html'
out = io.open(SRC, encoding='utf-8', newline='').read()
n0 = len(out)

PAIRS = []

# ① 全局缓冲：每点一个「壳外」字节
PAIRS.append((
"var CX=[],CY=[],CZ=[],CN=[],CL=[],CIX=[],CIY=[],CIZ=[],CVM=null,CLA=null;",
"""var CX=[],CY=[],CZ=[],CN=[],CL=[],CIX=[],CIY=[],CIZ=[],CVM=null,CLA=null;
/* ★ v9.49 每点「是否在壳外」标记（绘制层裁剪用，1 字节/点）。
   🔴 只影响**怎么画**，不改任何轨迹数据：CX/CY/CZ 与越界 EMA 一个字都没动。 */
var OVF=[], OVSTAT={nOut:0,nSkip:0};"""))

# ② 分配
PAIRS.append((
"""    CZ.push(new Float32Array(MAXP));CN.push(0);CL.push(-9);CVM[i]=0;CLA[i]=0;}""",
"""    CZ.push(new Float32Array(MAXP));CN.push(0);CL.push(-9);CVM[i]=0;CLA[i]=0;
    OVF.push(new Uint8Array(MAXP));}"""))

# ③ integrateP 局部别名
PAIRS.append((
"  var ox=CX[i],oy=CY[i],oz=CZ[i];",
"  var ox=CX[i],oy=CY[i],oz=CZ[i],oov=OVF[i];"))

# ④ 折半重采样时标记也要跟着折半（漏了会错位半条轨迹）
PAIRS.append((
"""          for(q2=0;q2<np;q2+=2){ox[w]=ox[q2];oy[w]=oy[q2];oz[w]=oz[q2];w++;}
          if(np%2===0){ox[w]=ox[np-1];oy[w]=oy[np-1];oz[w]=oz[np-1];w++;}""",
"""          for(q2=0;q2<np;q2+=2){ox[w]=ox[q2];oy[w]=oy[q2];oz[w]=oz[q2];oov[w]=oov[q2];w++;}
          if(np%2===0){ox[w]=ox[np-1];oy[w]=oy[np-1];oz[w]=oz[np-1];oov[w]=oov[np-1];w++;}"""))

# ⑤ 弧长模式存点
PAIRS.append((
"""        ox[np]=x;oy[np]=y;oz[np]=z;np++;
        sAcc-=sTar;stall=0;""",
"""        ox[np]=x;oy[np]=y;oz[np]=z;
        /* 用与 HUD/探针**同一个** rhoeAt 判内外（球近似在极区能差 30%，不能用） */
        oov[np]=(Math.sqrt(x*x+y*y)>rhoeAt(g,z))?1:0;
        np++;
        sAcc-=sTar;stall=0;"""))

# ⑥ stride 模式存点
PAIRS.append((
"    }else if(n%stride===0&&np<MAXP){ox[np]=x;oy[np]=y;oz[np]=z;np++;}",
"""    }else if(n%stride===0&&np<MAXP){ox[np]=x;oy[np]=y;oz[np]=z;
      oov[np]=(Math.sqrt(x*x+y*y)>rhoeAt(g,z))?1:0;np++;}"""))

# ⑦ R 表加开关（默认开）
PAIRS.append((
"       timeRev:false,",
"""       timeRev:false,
       /* v9.49 越界段裁剪（默认开）：只裁**绘制**，不裁剪数据。关掉即回到旧画面。 */
       ovClip:true,"""))

# ⑧ tracksPass：带上每颗的标记
PAIRS.append((
"""  var np2=0, pStart=[], pLen=[], Lsum=0, qx=0, qy=0;
  for(var i=0;i<R.np;i++){
    var n=CN[i];if(n<2)continue;
    var bx=CX[i],by=CY[i],bz=CZ[i];
    pStart.push(np2);pLen.push(n);""",
"""  var np2=0, pStart=[], pLen=[], pOvf=[], nSkip=0, nOut=0, Lsum=0, qx=0, qy=0;
  for(var i=0;i<R.np;i++){
    var n=CN[i];if(n<2)continue;
    var bx=CX[i],by=CY[i],bz=CZ[i];
    pStart.push(np2);pLen.push(n);pOvf.push(OVF[i]);"""))

# ⑨ 计数阶段也要跳过（少一处 ↦ seg 数组与桶数对不上，画出乱线）
PAIRS.append((
"""  for(var p=0;p<pStart.length;p++){
    var s0=pStart[p],L=pLen[p];
    for(var jj=0;jj<L-1;jj++) cnt[pB[s0+jj]]++;
  }""",
"""  for(var p=0;p<pStart.length;p++){
    var s0=pStart[p],L=pLen[p],ov0=pOvf[p];
    for(var jj=0;jj<L-1;jj++){
      /* ★ v9.49 越界段裁剪：任一端在壳外就不画这一段 */
      if(ov0[jj])nOut++;
      if(R.ovClip&&(ov0[jj]||ov0[jj+1])){nSkip++;continue;}
      cnt[pB[s0+jj]]++;
    }
  }
  OVSTAT.nSkip=nSkip;OVSTAT.nOut=nOut;"""))

# ⑩ 填充阶段同样跳过（必须与 ⑨ 逐条对齐）
PAIRS.append((
"""  for(var p2=0;p2<pStart.length;p2++){
    var s1=pStart[p2],L2=pLen[p2];
    for(var j3=0;j3<L2-1;j3++){
      var idx=s1+j3, b6=pB[idx], o4=cur[b6];""",
"""  for(var p2=0;p2<pStart.length;p2++){
    var s1=pStart[p2],L2=pLen[p2],ov1=pOvf[p2];
    for(var j3=0;j3<L2-1;j3++){
      if(R.ovClip&&(ov1[j3]||ov1[j3+1]))continue;
      var idx=s1+j3, b6=pB[idx], o4=cur[b6];"""))

# ⑪ 按钮 HTML（放在「双线并绕」右边）
PAIRS.append((
"""<button class="gh on" id="btnDual" title=""",
"""<button class="gh on" id="btnOvClip" title="越界段裁剪（默认开）：严格逆时档下软壁恢复力反号，粒子真的会被推出壳外（实测 16 段端点在外、最深 0.556R），而一步跨 0.68R 只落一个终点 ⟹ 画面上是一条僵直长线穿出壳壁。开 = 任一端点在壳外的线段**不画**（线正好停在壳壁上），轨迹数据一分不动；关 = 照画（旧画面）。HUD 的「越界」读数与关档完全一致，不受影响。">▤ 越界段 · 已裁</button><button class="gh on" id="btnDual" title="""))

# ⑫ 开关函数 + 绑定
PAIRS.append((
"""var _wfBtn=document.getElementById('btnWF');""",
"""/* v9.49 越界段裁剪开关：只改绘制，不动数据 */
function setOvClip(on){
  R.ovClip=!!on;
  var b=document.getElementById('btnOvClip');
  if(b){b.textContent='▤ 越界段 · '+(R.ovClip?'已裁':'照画');
        b.className='gh'+(R.ovClip?' on':'');}
  markDirty();
  return !!R.ovClip;
}
var _ovcBtn=document.getElementById('btnOvClip');
if(_ovcBtn)_ovcBtn.onclick=function(){setOvClip(!R.ovClip);};
setOvClip(R.ovClip);
var _wfBtn=document.getElementById('btnWF');"""))

# ⑬ 导出（探针用）
PAIRS.append((
"    setEnv:setEnv,envOn:function(){return !!ENV.on;},",
"""    setEnv:setEnv,envOn:function(){return !!ENV.on;},
    setOvClip:setOvClip,ovClip:function(){return !!R.ovClip;},
    ovStat:function(){return {on:!!R.ovClip,skip:OVSTAT.nSkip,out:OVSTAT.nOut};},"""))

for a, b in PAIRS:
    c = out.count(a)
    assert c == 1, '锚点出现 %d 次（应 1）: %r' % (c, a[:60])

new = out
for a, b in PAIRS:
    new = new.replace(a, b)
assert new != out
assert '\r' not in new
assert new.count('id="btnOvClip"') == 1
# 5 = 定义 1 + 绑定 1 + 初始化 1 + 导出行里 `setOvClip:setOvClip` 2
assert new.count("setOvClip") == 5, new.count('setOvClip')

tmp = SRC + '.tmp'
io.open(tmp, 'w', encoding='utf-8', newline='').write(new)
assert io.open(tmp, encoding='utf-8', newline='').read() == new

with io.open(SRC, 'w', encoding='utf-8', newline='') as f:
    f.write(new)
print('chars %d -> %d' % (n0, len(new)))
print('md5', hashlib.md5(new.encode('utf-8')).hexdigest()[:12])
os.remove(tmp)
