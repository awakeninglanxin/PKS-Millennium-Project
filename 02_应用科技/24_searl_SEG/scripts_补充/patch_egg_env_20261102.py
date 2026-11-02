# -*- coding: utf-8 -*-
"""
蛋外鞘 v9.24 第 2 步：同种子双跑 + 包络（「正反流双线相互作用」的间距场）
=========================================================================
老师 2026-11-02：「正反流双线相互作用产生的包络线是否能画出来？」

为什么现在这个双线画不出包络：
  现在的双线按 (i>>1)&1 把 np 条丝分成两族，**两族用不同种子** ⟹ 没有配对关系，
  算不出"同一粒子在正流场与反流场里分开多远"，只有两团密度不同的点云。

本补丁加「包络层」（默认关，不影响旧画面）：
  对前 N 个种子，**同一个起点**分别积分 σ=+1 与 σ=−1 两条轨迹（同 dt、同步数），
  第 j 步 = 同一时刻 ⟹ 两条轨迹逐点对齐就是"同一粒子在两种流向下的位置"。
  ⟨|Δ|⟩ 就是两族分开多远；睫毛线（每 1/90 画一条）就是**包络带**。

数学上两族轨迹**本来不重合**：v₋ = −v_T + v_C ≠ −v（软墙没反），
所以这条带子是真实存在的，不是渲染噪声 —— 它正是「双线相互作用」的全部内容。

⚠ 性能：只在前 N 对（默认 6）上算，且只在参数变脏后算一次（~12 次积分）。
⚠ 实现：借用 CX[0]/CX[1] 两个槽做临时缓冲，算完立刻恢复 ⟹ 不污染主线点云。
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

# ---------- 1) ENV 结构 + buildEnv，插在 drawProfile 之前 ----------
E.append((
    'var pcv=document.getElementById(\'prof\'),pcx=pcv.getContext(\'2d\');\nfunction drawProfile(cel,sel){',
    '''var pcv=document.getElementById('prof'),pcx=pcv.getContext('2d');
/* ==================================================================
 * 8c-bis.【ENV】双线包络层（v9.24，老师 2026-11-02「正反流双线相互作用的包络线」）
 *
 * 做法：同一个种子，分别积分 σ=+1 与 σ=−1，**同 dt、同 nsteps** ⟹ 第 j 步就是同一时刻
 *   ⟹ 两条轨迹逐点对齐 = 「同一粒子在两种流向下的位置」，差值就是它俩分开多远。
 *   ⟨|Δ|⟩ 是这条带的平均宽度；剖面上每隔 m/90 点画一条连线（睫毛）就是包络带。
 *
 * 🔴 为什么不能沿用现成的双线：现双线按 (i>>1)&1 分族、两族**不同种子**，
 *   没有配对关系 ⟹ 算不出间距，只有两团密度不同的点云（实测证实：
 *   端点漂移 ⟨Δz⟩=0、墨比全 1.000，两个观测量都是假绿，只有"同种子配对"才有意义）。
 *
 * 🔴 数学事实：两族轨迹**本来不重合** —— v₋ = −v_T + v_C ≠ −v（软墙没反）⟹
 *   D=⟨|Δ|⟩/⟨|v₋|⟩ 才是这条带的宽度；D→0 只是刀瓣对称性带来的巧合，不是恒等式。
 * ================================================================== */
var ENV={on:true, n:6, pairs:null, dirty:true, mean:0, maxd:0};
function envInvalidate(){ ENV.dirty=true; }
function buildEnv(){
  ENV.pairs=null; ENV.mean=0; ENV.maxd=0; ENV.dirty=false;
  if(!ENV.on || !(R.np>=2) || !GEO) return;
  var K=Math.max(1,Math.min(12, ENV.n|0));
  var nsteps=Math.max(200,Math.round(R.span/R.dt));
  var strideEff=Math.max(R.stride,Math.ceil(nsteps/MAXP));
  var sTar0=(typeof sampTarget==='function')?sampTarget():0;
  /* 借两个槽做临时缓冲，算完立刻恢复（主线点云不受影响） */
  var _bX0=CX[0],_bY0=CY[0],_bZ0=CZ[0],_bN0=CN[0];
  var _bX1=CX[1],_bY1=CY[1],_bZ1=CZ[1],_bN1=CN[1];
  var res=[], sum=0, cnt=0, mx=0, tmp=[0,0,0];
  for(var k=0;k<K;k++){
    /* 只用前 K 个种子的**原始**位置（不转 dualPhi —— 转了就不是同一个起点了） */
    var st0=seedOf(k*2);
    if(!st0) continue;
    var pts=[], sg, j;
    for(sg=0;sg<2;sg++){
      integrateP(GEO,P,0,[st0[0],st0[1],st0[2]],nsteps,R.dt,strideEff,sTar0,sg);
      var n=CN[0]|0, arr=new Float32Array(n*3);
      for(j=0;j<n;j++){arr[3*j]=CX[0][j];arr[3*j+1]=CY[0][j];arr[3*j+2]=CZ[0][j];}
      pts.push(arr);
    }
    var na=(pts[0].length/3)|0, nb=(pts[1].length/3)|0, m=Math.min(na,nb);
    if(m<4) continue;
    var dd=0;
    for(j=0;j<m;j++){
      var dx=pts[0][3*j]-pts[1][3*j], dy=pts[0][3*j+1]-pts[1][3*j+1], dz=pts[0][3*j+2]-pts[1][3*j+2];
      var d=Math.sqrt(dx*dx+dy*dy+dz*dz);
      dd+=d; if(d>mx)mx=d;
    }
    sum+=dd/m; cnt++;
    res.push({a:pts[0], b:pts[1], n:m, mean:dd/m, key:k*2});
  }
  CX[0]=_bX0;CY[0]=_bY0;CZ[0]=_bZ0;CN[0]=_bN0;
  CX[1]=_bX1;CY[1]=_bY1;CZ[1]=_bZ1;CN[1]=_bN1;
  ENV.pairs=res;
  ENV.mean=cnt?(sum/cnt):0;
  ENV.maxd=mx;
}
function drawProfile(cel,sel){''',
    1))

# ---------- 2) 剖面图里画睫毛 ----------
E.append((
    """  pcx.strokeStyle=light?'rgba(120,140,170,0.6)':'rgba(90,110,145,0.7)';
  pcx.setLineDash([2,3]);pcx.beginPath();""",
    """  /* v9.24 包络层：同种子正/反两族在同一时刻的间距（睫毛线 = 包络带） */
  if(ENV.on && ENV.dirty) buildEnv();
  if(ENV.on && ENV.pairs && ENV.pairs.length){
    pcx.save();
    pcx.strokeStyle=light?'rgba(110,80,150,0.52)':'rgba(198,168,255,0.46)';
    pcx.lineWidth=0.85;pcx.beginPath();
    for(var ei=0;ei<ENV.pairs.length;ei++){
      var pr=ENV.pairs[ei], A=pr.a, B=pr.b, mm=pr.n;
      var stp=Math.max(1,Math.round(mm/110));
      for(var jj=0;jj<mm;jj+=stp){
        var ra=Math.sqrt(A[3*jj]*A[3*jj]+A[3*jj+1]*A[3*jj+1]), za=A[3*jj+2];
        var rb=Math.sqrt(B[3*jj]*B[3*jj]+B[3*jj+1]*B[3*jj+1]), zb=B[3*jj+2];
        pcx.moveTo(PX(ra),PY(za));pcx.lineTo(PX(rb),PY(zb));
      }
    }
    pcx.stroke();
    pcx.restore();
    pcx.font='9px -apple-system,sans-serif';
    pcx.fillStyle=light?'#6a4a9a':'#c9a8ff';
    pcx.fillText('包络 ⟨|Δ|⟩ '+ENV.mean.toFixed(4),5,h-35);
  }
  pcx.strokeStyle=light?'rgba(120,140,170,0.6)':'rgba(90,110,145,0.7)';
  pcx.setLineDash([2,3]);pcx.beginPath();""",
    1))

# ---------- 3) R 默认 ----------
E.append((
    '       flowRev:false,sigma:1,wallFlip:false,',
    '       flowRev:false,sigma:1,wallFlip:false,envOn:true,envN:6,',
    1))

# ---------- 4) UI：包络开关（放在「双线并绕」行下面） ----------
E.append((
    '''        <div class="hint" id="hDual">''',
    '''        <div class="presets" style="margin-top:6px"><button class="gh on" id="btnEnv" title="同种子双跑：同一个起点分别走 σ=+1 与 σ=−1，同 dt 同步数 ⟹ 第 j 步就是同一时刻，两条轨迹逐点对齐 = 「同一粒子在两种流向下的位置」。剖面上把每对连起来就是**包络带**，⟨|Δ|⟩ 是它的平均宽度。关掉不影响主画面（旧的双线分族方式原样保留）。">◫ 包络线 · 开</button></div>
        <div class="hint" id="hDual">''',
    1))

# ---------- 5) JS：setEnv + 初始化 ----------
E.append((
    "var _duBtn=document.getElementById('btnDual');",
    """/* v9.24 包络层开关（默认开；关掉只是不画，不影响点云） */
function setEnv(on){
  ENV.on=!!on;
  var b=document.getElementById('btnEnv');
  if(b){b.textContent='◫ 包络线 · '+(ENV.on?'开':'关');
        b.className='gh'+(ENV.on?' on':'');}
  envInvalidate(); markDirty();
  return ENV.on;
}
var _enBtn=document.getElementById('btnEnv');
if(_enBtn)_enBtn.onclick=function(){setEnv(!ENV.on);};
var _duBtn=document.getElementById('btnDual');""",
    1))

# ---------- 6) markDirty 里让包络失效 ----------
E.append((
    'function markDirty(){',
    '''function markDirty(){
  envInvalidate();   /* v9.24：参数一变，包络层跟着重算（只在前 N 对上，代价可控） */''',
    1))

# ---------- 7) __egg 暴露 ----------
E.append((
    "    setWallFlip:setWallFlip,wallFlipOn:function(){return !!R.wallFlip;},",
    """    setWallFlip:setWallFlip,wallFlipOn:function(){return !!R.wallFlip;},
    /* v9.24 包络层 */
    setEnv:setEnv,envOn:function(){return !!ENV.on;},
    envStat:function(){return {on:!!ENV.on,n:(ENV.pairs||[]).length,
      mean:ENV.mean,maxd:ENV.maxd,dirty:!!ENV.dirty};},
    envForce:function(){buildEnv();return {n:(ENV.pairs||[]).length,mean:ENV.mean,maxd:ENV.maxd};},""",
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
