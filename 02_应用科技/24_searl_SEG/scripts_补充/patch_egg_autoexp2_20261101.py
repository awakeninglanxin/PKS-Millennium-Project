# -*- coding: utf-8 -*-
"""蛋外鞘：自动曝光第二轮 —— 闭环微调 + 辉光半径相似律修复

第一轮（patch_egg_autoexp_20261101.py）只做了前馈解析模型，实测（_probe_v9_autoexp.py）：

    N= 56  w=1.88 a=0.50 L= 89k 亮度=0.0314
    N= 96  w=1.24 a=0.50 L=145k 亮度=0.0303
    N=168  w=0.73 a=0.50 L=229k 亮度=0.0371
    N=280  w=0.45 a=0.47 L=408k 亮度=0.0374
    N=420  w=0.45 a=0.33 L=647k 亮度=0.0401     ← 极差 43%
    τ=6 → 33：0.0234 → 0.0375                    ← 极差 60%

解析式预测 B 恒为 0.105，实测却随密度涨 30~60%。原因：预测用的是「全画布平均
覆盖深度 L·w/A」，而墨是**集中**的 —— 局部深度比平均值大一个 1/cover 因子，
`lighter` 叠加在局部先饱和（min(1, k·a)），于是「挤在一起」的那些配置丢光更多。
纯解析要么引入 cover 估计、要么拟合指数，都会随配色/DPR/浏览器漂。

改法：**前馈 + 闭环**。
  · 前馈（已有）：量 L ⟹ 定线宽 w（稀疏粗、稠密细），这决定「手感」，要快。
  · 闭环（新增）：每 350 ms 把画布**降采样到 96×64** 读一次平均亮度（
    drawImage + 6k 像素 getImageData ≈ 亚毫秒），与目标比 ⟹ 只调 alpha 的乘子 trim。
    任何让解析失准的因素（配色、抗锯齿、饱和、DPR）都会被这个环直接吃掉。
  · 测点放在**画完丝团、画辉光之前** ⟹ 辉光不进来，量到的就是丝团本身。

顺带修一个真 bug：`drawGlow` 里 `rad = max(14, k*0.42)`，而 k ∝ 1/R。
R 下限放到 0.05 后 k 大 80 倍 ⟹ 辉光半径大 80 倍、整屏糊白（实测 mean=0.50 / cover=1.00，
本该 ~0.03）。相似律下不变量是 k·g.R，所以换成 `k*0.105*g.R`（R=4 时与旧式逐位相同）。
"""
import io
import sys

P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html'
DRY = '--dry' in sys.argv

raw = io.open(P, 'rb').read()
t = raw.decode('utf-8')

# ─────────────────────────────────────────────────────────────
# ① AUTO 加 trim / 实测量 / 目标
# ─────────────────────────────────────────────────────────────
B1_OLD = """var AUTO={on:true,B:0.105,a0:0.50,wMin:0.45,wMax:2.6,
          L:0,w:1.10,a:0.50,ready:false,_t:0};"""

B1_NEW = r"""var AUTO={on:true,B:0.105,a0:0.50,wMin:0.45,wMax:2.6,
          L:0,w:1.10,a:0.50,ready:false,_t:0,
          /* 闭环：T=目标平均亮度（画完丝团、画辉光之前量的，全画布平均，0~1）。
             初值取默认档 N=28 / R=4 / τ=20 的实测量，所以开箱就是 trim≈1。
             trim=alpha 的乘子，只由这个环动；w 仍由前馈决定（管"手感"，不管亮度）。 */
          T:0.0330,trim:1.0,meas:-1,_lumT:0};"""

# ─────────────────────────────────────────────────────────────
# ② 闭环函数（插在 syncAutoInfo 之前）
# ─────────────────────────────────────────────────────────────
B2_OLD = """/* 面板实况（4 Hz 节流，别每帧写 DOM） */
var _autoMs=0,_autoTxt='';"""

B2_NEW = r"""/* 平均亮度：把画布降采样到 96×64 再读，6k 像素 getImageData ≈ 亚毫秒。
   **必须乘 alpha** —— 画布画在透明底上，只看 RGB 会把「1% 覆盖」和「100% 覆盖」算成一样亮。 */
var _lumCv=null,_lumCx=null;
function lumMean(){
  try{
    if(!_lumCv){_lumCv=document.createElement('canvas');_lumCv.width=96;_lumCv.height=64;
      _lumCx=_lumCv.getContext('2d',{willReadFrequently:true});}
    var LW=_lumCv.width,LH=_lumCv.height;
    _lumCx.clearRect(0,0,LW,LH);
    if(!cv.width||!cv.height)return -1;
    _lumCx.drawImage(cv,0,0,cv.width,cv.height,0,0,LW,LH);
    var d=_lumCx.getImageData(0,0,LW,LH).data,s=0,n=0;
    for(var i=0;i<d.length;i+=4){s+=(d[i]+d[i+1]+d[i+2])/765*(d[i+3]/255);n++;}
    return n?s/n:-1;
  }catch(e){return -1;}          /* 画布被污染/尺寸为 0 时静默退化，别打断渲染 */
}
/* 亮度伺服：350 ms 一次，比例增益 0.5，死区 5%，trim 夹在 [0.2,3]。
   死区存在的理由：画布本身在呼吸/逐帧积分，读数有 ~2% 抖动，不设死区会来回蹭。 */
function expServo(){
  if(!AUTO.on)return;
  var now=(typeof performance!=='undefined'&&performance.now)?performance.now():Date.now();
  if(now-AUTO._lumT<350)return;AUTO._lumT=now;
  var m=lumMean();if(!(m>0))return;
  AUTO.meas=m;
  var r=AUTO.T/m;
  if(Math.abs(r-1)<0.05)return;
  AUTO.trim=Math.max(0.2,Math.min(3,AUTO.trim*Math.pow(r,0.5)));
}

/* 面板实况（4 Hz 节流，别每帧写 DOM） */
var _autoMs=0,_autoTxt='';"""

# ─────────────────────────────────────────────────────────────
# ③ 应用 trim + 面板显示实测
# ─────────────────────────────────────────────────────────────
B3_OLD = """  AUTO.w+=(w-AUTO.w)*0.18;                  /* 输出 EMA：轻，避免逐帧跳 */
  AUTO.a+=(a-AUTO.a)*0.18;
  return {w:AUTO.w,a:AUTO.a};"""

B3_NEW = """  AUTO.w+=(w-AUTO.w)*0.18;                  /* 输出 EMA：轻，避免逐帧跳 */
  var a2=Math.min(1,Math.max(0.04,a*AUTO.trim));   /* ★ 闭环乘子只作用在 alpha 上 */
  AUTO.a+=(a2-AUTO.a)*0.18;
  return {w:AUTO.w,a:AUTO.a};"""

B4_OLD = """  var txt='墨长 '+Math.round(AUTO.L/1000)+'k px · 覆盖深度 '+dep.toFixed(2)+
    ' · 叠加亮度 '+(100*AUTO.B).toFixed(0)+'%（恒定）';"""

B4_NEW = """  var txt='墨长 '+Math.round(AUTO.L/1000)+'k px · 覆盖深度 '+dep.toFixed(2)+
    ' · 实测亮度 '+(AUTO.meas>0?AUTO.meas.toFixed(4):'—')+
    ' / 目标 '+AUTO.T.toFixed(4)+
    (AUTO.trim!==1?'（校正 ×'+AUTO.trim.toFixed(2)+'）':'');"""

# ─────────────────────────────────────────────────────────────
# ④ 在「画完丝团、画辉光之前」量亮度
# ─────────────────────────────────────────────────────────────
B5_OLD = """  drawGlow(ox,oy,k,light);
  if(tot<2)return;"""
B5_NEW = """  /* ★ 测点选在这里：丝团已画完、辉光还没画 ⟹ 量到的就是丝团本身，
     辉光（常量、且与小 R 强相关）不会把伺服带偏。 */
  if(tot>=2)expServo();
  drawGlow(ox,oy,k,light);
  if(tot<2)return;"""

# ─────────────────────────────────────────────────────────────
# ⑤ 辉光半径：改成相似律不变量 k·g.R
# ─────────────────────────────────────────────────────────────
B6_OLD = """  var rad=Math.max(14,k*0.42);"""
B6_NEW = """  /* 旧写 k*0.42 —— 但 k∝1/R，R 下限放到 0.05 后 k 大 80 倍 ⟹ 辉光半径大 80 倍、
     整屏糊白（实测 R=0.05 时 mean=0.50 / cover=1.00，本该 ~0.03）。
     相似律下不变量是 k·g.R，所以用 k*0.105*(g.R)：R=4 时 0.105*4=0.42，与旧式**逐位相同**。 */
  var rad=Math.max(14,k*0.105*(GEO?GEO.R:4));"""

PAIRS = [('① AUTO 增闭环量', B1_OLD, B1_NEW),
         ('② 闭环函数', B2_OLD, B2_NEW),
         ('③ trim 作用于 alpha', B3_OLD, B3_NEW),
         ('④ 面板显示实测', B4_OLD, B4_NEW),
         ('⑤ 测点位置', B5_OLD, B5_NEW),
         ('⑥ 辉光半径相似律', B6_OLD, B6_NEW)]

ok = True
for name, old, new in PAIRS:
    c = t.count(old)
    print('%-22s 命中 %d 处' % (name, c))
    if c != 1:
        ok = False
        continue
    t = t.replace(old, new, 1)

if not ok:
    print('\n✗ 有锚点不是恰好 1 处，未写盘')
    sys.exit(1)

out = t.encode('utf-8')
print('\n体积 %d → %d（+%d B）' % (len(raw), len(out), len(out) - len(raw)))
if DRY:
    print('[dry] 不写盘')
    sys.exit(0)

with io.open(P, 'r+b') as f:
    f.seek(0)
    f.write(out)
    f.truncate()
print('✔ 已写盘')
