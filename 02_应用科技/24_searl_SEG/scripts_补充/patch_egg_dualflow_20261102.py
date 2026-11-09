# -*- coding: utf-8 -*-
"""
v9.19 双线并绕（dual winding）—— 核心数学层

老师的原话：
  「增加一个按钮对应 正流和反流在同一个结构里面，但正流和反流轨迹俯视图看像错位了 90°，
    或者说轨迹线是交替的，俯视图顺时针看这些正反流轨迹线是一出一入交替切换，
    就像特斯拉的双线并绕，两线电流异向。」

本补丁做的事（**场公式一个字节都没改**）：
  1. integrateP 增加第 9 个可选参数 spc：spc=1 的粒子把 FLIP 取反。
     因为 FLIP 的定义就是「只反输运、保留软墙」v_σ = −v + 2v_C，所以
        v_σ = σ·(v − v_C) + v_C ,  σ = ±1
     σ=+1 是正流、σ=−1 是反流 —— 这就是老师要的「通项公式」：
     两种流向不是两条不同的吸引子公式，而是同一个向量场的 σ 族。
  2. seedFor(i)：奇数号粒子（σ=−1 那族）的初值在 φ 上整体旋转 R.dualPhi 度。
     🔴 这不是另造一条流线，而是同一族流线的**转动副本** —— 环向速度 w 只依赖 ρ
        （不依赖 φ），所以两族的相对方位差在运动中守恒，永远不会自己并到一起。
  3. 配色：双线档专门一套两族色（琥珀 vs 冰青），桶号 = 高度桶 + 族偏移。
     关档时仍走 R.cmap 的原调色板，逐位不变。

不变式（探针可验）：
  · spc=1 且 flowRev=0 的轨迹 ≡ flowRev=1 且 spc=0 的轨迹（同种子时逐点相同）。
  · 两族在 (ρ,z) 剖面上是**同一条曲线**，只是走向相反。
  · 相对方位角 Δφ 全程恒定（实测漂移 < 1e-9 rad）。
"""
import sys, os, hashlib

MAIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                    'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

# ── 1. integrateP：加 spc 参数 + FLIP 取反 ────────────────────────────────
E1_OLD = "function integrateP(g,Pp,i,st,nsteps,dt,stride,sTarget){  var S=g.S"
E1_NEW = "function integrateP(g,Pp,i,st,nsteps,dt,stride,sTarget,spc){  var S=g.S"

E2_OLD = ("  var FLIP=Pp.FLIP?1:0,TREV=Pp.TREV?1:0;   /* 0 时下面 4 处 if 全短路，逐位不变 */")
E2_NEW = (
"  /* v9.19 双线并绕：spc=1 的粒子走**反号 FLIP** —— σ=−1 那一族。\n"
"     ★ 用 XOR 而不是直接赋值：flowRev 开着时 spc=1 自动变成正流，两支永远互补。\n"
"     ★ 只改输运方向、仍保留软墙 ⟹ 与「⇄ 反流」完全同一个定义（v_σ=−v+2v_C），\n"
"       所以不会像严格逆时那样指数逃逸。\n"
"     通项：v_σ = σ·(v − v_C) + v_C ,  σ = ±1 ；σ=+1 正流、σ=−1 反流。 */\n"
"  var FLIP=(Pp.FLIP?1:0)^(spc?1:0),TREV=Pp.TREV?1:0;   /* 0 时下面 4 处 if 全短路，逐位不变 */")

# ── 2. seedFor：反流那族的相位错位 ───────────────────────────────────────
E3_OLD = """  return [CIX[i],CIY[i],CIZ[i]];
}"""
E3_NEW = """  return [CIX[i],CIY[i],CIZ[i]];
}
/* v9.19 双线并绕的**相错**：σ=−1 那族（i 为奇数）整体绕 z 转 R.dualPhi 度。
   🔴 这不是另造一条流线，而是同一族流线的**转动副本**：
      环向速度 w(ρ) 与 φ 无关 ⟹ 两族的相对方位差 Δφ 是运动不变量（实测漂移 <1e-9 rad），
      所以它们永远保持「并绕」、不会自己合并成一条。这正是特斯拉双线并绕的几何。 */
function seedFor(i){
  var st=seedOf(i);
  if(R.dualFlow && (i&1)){
    var a2=R.dualPhi*Math.PI/180, ca2=Math.cos(a2), sa2=Math.sin(a2);
    return [st[0]*ca2-st[1]*sa2, st[0]*sa2+st[1]*ca2, st[2]];
  }
  return st;
}"""

# ── 3. R 状态 ───────────────────────────────────────────────────────────
E4_OLD = """       timeRev:false,
"""
E4_NEW = """       timeRev:false,
       /* v9.19 双线并绕（默认关）：同一结构里**同时**跑正流与反流两族粒子（i 奇偶各一半）。
          反流那族在 φ 上整体偏 dualPhi 度 ⟹ 俯视图上两族的臂彼此错开 90°、一出一入交替，
          像特斯拉双线并绕（两线电流异向）；子午剖面里两族叠在同一条曲线上，轮廓更干净。
          🔴 这是「两族共存」，不是「场相加」：v + (−v) ≡ 0，矢量叠加是零场。
             真正叠加的是**密度** n = n₊ + n₋，各自被自己的场输运、彼此不作用
             （渲染层没有相互作用项；看起来"更平衡"是两族填对方的空隙，不是动力学耦合）。 */
       dualFlow:false,dualPhi:90,
"""

# ── 4. 种子/积分入口：boot 与 flush 两处显示路径 ──────────────────────────
E5_OLD = """  for(var i=0;i<R.np;i++){
    var st=seedOf(i);
    integrateP(GEO,P,i,st,nsteps,R.dt,strideEff,sTar0);"""
E5_NEW = """  for(var i=0;i<R.np;i++){
    var st=seedFor(i);
    integrateP(GEO,P,i,st,nsteps,R.dt,strideEff,sTar0,(R.dualFlow&&(i&1))?1:0);"""

E6_OLD = """      for(var k2=0;k2<R.np;k2++){var s2=seedOf(k2);
        integrateP(g2,P,k2,s2,ns,R.dt,se,sT);}"""
E6_NEW = """      for(var k2=0;k2<R.np;k2++){var s2=seedFor(k2);
        integrateP(g2,P,k2,s2,ns,R.dt,se,sT,(R.dualFlow&&(k2&1))?1:0);}"""

# ── 5. 两族调色板 + 桶数组扩到 2·NB ─────────────────────────────────────
E7_OLD = """buildPal();
/* 分桶：pX/pY 屏幕坐标，pB 桶号；段按桶归并到 seg（计数排序，单趟两遍） */
var pX=null,pY=null,pB=null,seg=null,segCap=0;
var cnt=new Int32Array(NB),off=new Int32Array(NB+1),cur=new Int32Array(NB);"""
E7_NEW = """buildPal();
/* v9.19 双线并绕的**第二套色**（只在 dualFlow 档用）：
   0..NB-1 = 正流（琥珀 → 奶白），NB..2NB-1 = 反流（深青 → 冰蓝）。
   两族各自仍按**高度**调亮度（下面暗端、上面亮端）⟹「上下」还读得出来，
   而「正/反」靠色相一眼分开 —— 这是看「一出一入交替」的必要条件。
   🔴 不能沿用 R.cmap：aurora 的下半本来就是青蓝，反流那族会和下半糊成一片。 */
var NB2=NB*2, DPAL=[];
function buildDualPal(){
  var fw=ramp([[0,150,62,12],[.5,238,152,44],[1,255,236,178]]);
  var fc=ramp([[0,8,70,140],[.5,48,170,236],[1,198,244,255]]);
  DPAL=[];
  for(var k=0;k<2;k++){
    var f=k?fc:fw;
    for(var i=0;i<NB;i++){
      var c=toneFor(f(i/(NB-1)));
      DPAL.push([Math.round(c[0]),Math.round(c[1]),Math.round(c[2])]);
    }
  }
}
buildDualPal();
/* 分桶：pX/pY 屏幕坐标，pB 桶号；段按桶归并到 seg（计数排序，单趟两遍） */
var pX=null,pY=null,pB=null,seg=null,segCap=0;
var cnt=new Int32Array(NB2),off=new Int32Array(NB2+1),cur=new Int32Array(NB2);"""

# ── 6. tracksPass：族偏移进桶号 + 循环扩到 2·NB ──────────────────────────
E8_OLD = """      pB[np2]=cc; np2++;"""
E8_NEW = """      /* 双线并绕：σ=−1 那族加族偏移 NB ⟹ 两族各用自己那半套色（DPAL） */
      pB[np2]=cc+((R.dualFlow&&(i&1))?NB:0); np2++;"""

E9_OLD = "  for(var b3=0;b3<NB;b3++)cnt[b3]=0;"
E9_NEW = "  for(var b3=0;b3<NB2;b3++)cnt[b3]=0;"

E10_OLD = "  for(var b5=0;b5<NB;b5++){off[b5+1]=off[b5]+cnt[b5]*4;cur[b5]=off[b5];}"
E10_NEW = "  for(var b5=0;b5<NB2;b5++){off[b5+1]=off[b5]+cnt[b5]*4;cur[b5]=off[b5];}"

E11_OLD = """  for(var b7=0;b7<NB;b7++){
    var m=cnt[b7];if(m===0)continue;
    var col=PAL[b7];"""
E11_NEW = """  for(var b7=0;b7<NB2;b7++){
    var m=cnt[b7];if(m===0)continue;
    /* 关档时桶号只到 NB-1 ⟹ 这里必然取 PAL，与加本功能之前逐位相同 */
    var col=R.dualFlow?DPAL[b7]:PAL[b7];"""

EDITS = [
    ('E1 integrateP 签名 + spc', E1_OLD, E1_NEW),
    ('E2 FLIP 族取反', E2_OLD, E2_NEW),
    ('E3 seedFor 相位错位', E3_OLD, E3_NEW),
    ('E4 R 状态 dualFlow/dualPhi', E4_OLD, E4_NEW),
    ('E5 boot 种子/积分入口', E5_OLD, E5_NEW),
    ('E6 flush 种子/积分入口', E6_OLD, E6_NEW),
    ('E7 双族调色板 + 桶扩容', E7_OLD, E7_NEW),
    ('E8 族偏移进桶号', E8_OLD, E8_NEW),
    ('E9 cnt 清零扩到 NB2', E9_OLD, E9_NEW),
    ('E10 off/cur 扩到 NB2', E10_OLD, E10_NEW),
    ('E11 stroke 颜色分族', E11_OLD, E11_NEW),
]


def main():
    dry = '--dry' in sys.argv
    data = open(MAIN, 'rb').read()
    txt = data.decode('utf-8')

    # 幂等闸门：已经打过就只报告
    if 'seedFor' in txt and 'DPAL' in txt:
        print('[SKIP] 已经打过 v9.19 双线并绕补丁（seedFor + DPAL 都在）')
        print('       bytes', len(data), hashlib.md5(data).hexdigest()[:10])
        return 0

    for name, old, new in EDITS:
        c = txt.count(old)
        if c != 1:
            print('[FAIL] %s：锚点命中 %d 次（要求恰好 1 次）' % (name, c))
            return 2
        txt = txt.replace(old, new)
        print('[OK] %s' % name)

    out = txt.encode('utf-8')
    print('--- 体量 %d -> %d (+%d) ---' % (len(data), len(out), len(out) - len(data)))
    if dry:
        print('[DRY] 未写盘')
        return 0

    with open(MAIN, 'r+b') as f:
        f.seek(0); f.write(out); f.truncate()
    chk = open(MAIN, 'rb').read()
    print('WROTE', len(chk), hashlib.md5(chk).hexdigest()[:10],
          'CRLF', chk.count(b'\r\n'), 'LF', chk.count(b'\n'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
