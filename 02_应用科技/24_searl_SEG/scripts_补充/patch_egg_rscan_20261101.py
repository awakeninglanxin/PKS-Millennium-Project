# -*- coding: utf-8 -*-
"""
蛋外鞘页面 · R 扫描 GIF（2026-11-01 夜场十）

老师要求：
  「外鞘尺度（把最大半径钉到 R）… 外鞘半径 R，这下面增加一个键：一键保存当前视图，
    R 从 0 开始截图，然后每增加 0.1 截图一张，一直到 R=5，
    把这些 koilon 等角图居中 1:1 正方形的图合成一个 gif 小于 5mb」

四处改动（都在一个文件里，顺序无所谓，幂等各管各的）：
  ① #sR 的 min 0.05 → 0（要能扫到 0）；hint 里的范围说明同步
  ② R 滑杆下面加一个 .presets 容器 + #btnRScan 按钮
  ③ 把 bind('sR') 里那坨「重撒种子 + 清 EMA + markDirty」抽成 applyRs(v)，
     成为 R 的**唯一入口**（滑条 / 双击手输 / R 扫描 三条路都走它）
  ④ 新增 §8e 扫描器：冻结视图 → 逐档设 R → 等轨迹追平 → 抓中心 1:1 正方形 → 编 GIF

R=0 的坑（必须钳位）：
  mkGeo 里 S=R/rhoeMax ⟹ S=0 ⟹ invS=1/S=Infinity ⟹ rhoeAt 里 uu=z*Inf=NaN；
  projK 里 H*0.90/max(1e-6, hi-lo)、hi-lo=0 ⟹ 缩放爆到 9e7。
  所以内部钳 RS_MIN=0.02（此时涡旋芯 RJ/R=8.5，画面已被芯吞掉，与 0 视觉等价）。

用法：
    python patch_egg_rscan_20261101.py --dry
    python patch_egg_rscan_20261101.py                 # 默认改主文件
    python patch_egg_rscan_20261101.py --file <path>   # 改线上工作副本（带 pnid 注入）
"""
import sys, os, io, argparse

DEFAULT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "koilon本体_蛋外鞘与anu", "黄金极限蛋外鞘_呼吸渐变动画.html")

PATCHES = []
MARKS = []


def P(tag, old, new):
    PATCHES.append((tag, old, new))


# ── ① sR 的 min 与 hint ──────────────────────────────────────────────────
P("H_HTML_min",
  '<input type="range" id="sR" min="0.05" max="8" step="0.01" value="4">',
  '<input type="range" id="sR" min="0" max="8" step="0.01" value="4">')

P("H_HTML_hint",
  '<div class="hint">范围 <b>0.05 ~ 8</b>（默认 4）。',
  '<div class="hint">范围 <b>0 ~ 8</b>（默认 4；R&lt;0.02 是几何奇点，内部按 0.02 算）。')

# ── ② 按钮 ──────────────────────────────────────────────────────────────
P("H_HTML_btn",
  '<input type="range" id="sR" min="0" max="8" step="0.01" value="4">\n',
  '<input type="range" id="sR" min="0" max="8" step="0.01" value="4">\n'
  '        <div class="presets">'
  '<button id="btnRScan" class="gh" '
  'title="冻结当前视图，把外鞘半径 R 从 0 扫到 5（每 0.1 一帧，共 51 帧），'
  '取画布中心 1:1 正方形合成循环 GIF（自动压到 5 MB 内）。'
  'R=0 是几何奇点，内部按 0.02 算（画面与 0 等价）。'
  '导出期间会暂停呼吸与自转；想等轴测就先点 ⚖ 等轴测 把视角摆正再按。'
  '⚠ 相似律锁定<b>开着</b>时 R 只是等比缩放、形态自相似，51 帧几乎一模一样 —— '
  '想看「从一颗光点长成完整外鞘」的演化，先把它关掉（关掉后已实测：R=0.02 一个点 → '
  'R=0.5 上下双环 → R=1.5 起丝 → R=3 完整外鞘 → R=8 散开）。">'
  '🎞 R 扫描 GIF（0→5）</button></div>\n')

# ── ③ applyRs：R 的唯一入口 ─────────────────────────────────────────────
P("J_applyRs",
  'function applySim(){\n',
  '''/* ==================================================================
 * ★ R 的唯一入口。滑条 / 双击手输 / R 扫描 三条路都走这里
 *   （教训见 2026-11-01：相似律锁定当初有三个入口各写一套，行为分叉）。
 *
 * 为什么要重撒种子：几何整体按 R 缩放（mkGeo 里 S=R/rhoeMax），初始位置
 * 还停在旧 R 的坐标上就必须重撒，否则粒子从「旧尺度」出发、要好几秒才收回来。
 *
 * 为什么要清 arcSumEMA：它是全屏总弧长的滑动均值。从 R=4 切到 R=0.05
 * 时它还停在旧值（大 80 倍）⟹ sampTarget 被顶住、采样阈值大 20 倍
 * ⟹ 画面变折线（实测存点数 1268→74，每段 41 px）。
 *
 * ⚠️ R=0 是几何奇点，不是「小 R 的极限」：
 *     mkGeo: S=R/rhoeMax=0 ⟹ invS=1/S=Infinity ⟹ rhoeAt 里 uu=z*Inf=NaN
 *     projK: hi-lo=0 ⟹ H*0.90/max(1e-6,0)=9e7 倍缩放
 *   所以钳到 RS_MIN=0.02（涡旋芯 RJ/R=8.5，画面已被芯吞掉，与 0 视觉等价）。
 * ================================================================== */
var RS_MIN=0.02;
function applyRs(v){
  v=+v;
  if(!isFinite(v)) v=R.R;
  var rv=Math.max(RS_MIN,Math.min(8,v));
  R.R=rv;
  P.R=rv; applySim(); fillGeoTable();
  var g=mkGeo(lamNow,P.R); seedStates(R.np,g,seed); overEMA=-0.02;
  arcSumEMA=0; markDirty();
  /* 钳位时把读数与滑条一起拉回来（否则 R=0 会显示 0.00 而实际跑 0.02） */
  var lb=document.getElementById('vR'); if(lb) lb.textContent=rv.toFixed(2);
  var sl=document.getElementById('sR'); if(sl&&Math.abs(parseFloat(sl.value)-rv)>1e-9) sl.value=rv;
}
function applySim(){
''')

P("J_bindR",
  """bind('sR','vR','R',f2,function(){P.R=R.R;applySim();fillGeoTable();
  /* 几何整体按 R 缩放 ⇒ 初始位置也必须重撒（否则还停在旧 R 的坐标上） */
  var g=mkGeo(lamNow,P.R);seedStates(R.np,g,seed);overEMA=-0.02;
  /* ★ 换 R 时把「弧长 EMA」清零：arcSumEMA 是全屏总弧长的滑动均值，
     从 R=4 切到 R=0.05 时它还停在旧值（大 80 倍）⟹ sampTarget 被它顶住，
     采样阈值比该有的大 20 倍 ⟹ 画面变成折线（实测存点数 1268→74，每段 41 px）。
     清零后一帧内就按新的 projK 重新定标。 */
  arcSumEMA=0;markDirty();});""",
  """/* R 的全部副作用都在 applyRs 里（重撒种子 / 清弧长 EMA / 钳位 / 回写读数） */
bind('sR','vR','R',f2,function(){applyRs(R.R);});""")

# ── ④ 主循环挂钩 ────────────────────────────────────────────────────────
P("J_hook",
  '  if(gifCap) gifCapStep();\n',
  '  if(gifCap) gifCapStep();\n  if(rsc) rscanStep();\n')

# ── ⑤ 扫描器 ────────────────────────────────────────────────────────────
SCAN = r'''
/* ==================================================================
 * 8e. R 扫描 GIF —— 冻结当前视图，R: 0 → 5.0 每步 0.1（51 帧），
 *     取画布中心 1:1 正方形，编码成循环 GIF（≤5 MB）
 *
 * 与 8d（呼吸周期 GIF）的三点差别：
 *   ① 8d 录**时间**，这里录**参数**。所以必须先冻结：停播放、停呼吸、停自转。
 *      不冻结的话每帧 λ 和 az 都在变，R 的效应被盖住（画面一边长大一边转）。
 *   ② 改 R = 重撒种子 + markDirty ⟹ 所有粒子都要重新积分。每档必须等追平，
 *      判据 = 连续 3 帧 nRefresh===0（nRefresh 是 frame 里的全局：本帧刷新了几颗）。
 *      不等待会截到「一半粒子还在旧 R 坐标」的残缺轨迹。
 *   ③ 8d 超体积时**隔帧丢弃**；这里绝不能丢 —— R 序列断档就失去意义，
 *      所以只降分辨率（最近邻重采样）重编。
 * ================================================================== */
var rsc=null;
var RSC_N=51, RSC_STEP=0.1, RSC_PX=512, RSC_DELAY=10, RSC_STILL=3, RSC_MAXW=150;
var RSC_LABEL='\U0001f39e R 扫描 GIF（0→5）';

function rscanStart(opt){
  if(rsc||gifCap) return false;
  var btn=document.getElementById('btnRScan'); if(!btn) return false;
  opt=opt||{};
  var vals=[],i;
  for(i=0;i<RSC_N;i++) vals.push(Math.round(i*RSC_STEP*1000)/1000);
  var S=Math.min(cv.width,cv.height);
  var gw=Math.min(opt.px||RSC_PX,S); gw=Math.max(64,gw-(gw&1));
  var c={btn:btn,vals:vals,i:0,frames:[],sigs:[],gw:gw,S:S,
         sx:(cv.width-S)/2, sy:(cv.height-S)/2,
         light:document.body.classList.contains('light'),
         phase:'settle',still:0,wait:0,
         wasP:R.playing,wasB:R.breathing,wasM:R.manual,wasL:R.manualLam,
         wasRot:R.autoRot,wasR:R.R};
  R.playing=false; R.breathing=false; R.autoRot=false;
  rsc=c;
  setSlider('sR',vals[0]);
  btn.textContent='\u25cf R 扫描 0/'+vals.length;
  btn.style.background='#c62828'; btn.style.color='#fff'; btn.style.borderColor='#c62828';
  return true;
}

function rscanSetR(v){ setSlider('sR',v); }

/* 每帧只推进一步。放在 draw() 之后 ⟹ 画布已经是本帧内容。 */
function rscanStep(){
  var c=rsc; if(!c) return;
  if(c.phase==='settle'){
    c.wait++;
    if(nRefresh===0) c.still++; else c.still=0;
    /* 至少跨 4 帧：设 R 的那一帧 draw 用的还是旧布；且 kSig 变会再 markDirty 一次 */
    if((c.still>=RSC_STILL&&c.wait>=4)||c.wait>=RSC_MAXW) c.phase='shot';
    return;
  }
  rscanGrab(c);
  c.i++;
  if(c.i>=c.vals.length){ rscanFinish(); return; }
  rscanSetR(c.vals[c.i]);
  c.phase='settle'; c.still=0; c.wait=0;
  c.btn.textContent='\u25cf R 扫描 '+c.i+'/'+c.vals.length;
}

/* 抓中心 1:1 正方形 → 量化到 216 web-safe + 40 灰阶 */
function rscanGrab(c){
  if(!gifCv){
    gifCv=document.createElement('canvas');
    gifCx=gifCv.getContext('2d',{willReadFrequently:true});
  }
  if(!gifPal){ gifPal=gifMakePal(); gifLut=gifMakeLut(gifPal); }
  gifCv.width=c.gw; gifCv.height=c.gw;
  /* GIF 这一版没有透明通道（disposal=1、无透明标志）⟹ 透明区会落成调色板 0 号色。
     所以先铺底色：亮色主题铺白，暗色铺黑，与画面一致。 */
  gifCx.fillStyle=c.light?'#ffffff':'#000000';
  gifCx.fillRect(0,0,c.gw,c.gw);
  gifCx.drawImage(cv,c.sx,c.sy,c.S,c.S,0,0,c.gw,c.gw);
  var d=gifCx.getImageData(0,0,c.gw,c.gw).data;
  var p=c.gw*c.gw,idx=new Uint8Array(p),i,q=0,nz=0,bg=-1;
  for(i=0;i<p;i++){
    idx[i]=gifLut[((d[q]>>3)<<10)|((d[q+1]>>3)<<5)|(d[q+2]>>3)];
    /* 逐帧指纹：与「背景色」（左上角像素）不同的像素数。R 若真的起作用，
       这个数必须随 R 变 —— 全帧相同就说明扫描没生效（只是把同一张图存了 51 遍）。 */
    if(i===0) bg=idx[0]; else if(idx[i]!==bg) nz++;
    q+=4;
  }
  c.sigs.push(nz);
  c.frames.push(idx);
}

/* 索引数组的最近邻重采样（只在超 5 MB 时才用；宁可略有锯齿也不丢帧） */
function rscanDown(frames,src,dst){
  var map=new Uint8Array(dst*dst),x,y;
  for(y=0;y<dst;y++){
    var sy=Math.min(src-1,(y*src/dst)|0);
    for(x=0;x<dst;x++){
      var sx=Math.min(src-1,(x*src/dst)|0);
      map[y*dst+x]=sy*src+sx;
    }
  }
  var out=[],i,o,f,nf,d2=dst*dst;
  for(i=0;i<frames.length;i++){
    f=frames[i]; nf=new Uint8Array(d2);
    for(o=0;o<d2;o++) nf[o]=f[map[o]];
    out.push(nf);
  }
  return out;
}

function rscanFinish(){
  var c=rsc; if(!c) return;
  rsc=null;
  /* 先恢复现场：R 回原值（会重撒种子），播放 / 呼吸 / 自转照旧 */
  setSlider('sR',c.wasR);
  R.playing=c.wasP; R.breathing=c.wasB; R.manual=c.wasM;
  R.manualLam=c.wasL; R.autoRot=c.wasRot;
  if(c.frames.length<2){
    c.btn.textContent=RSC_LABEL;
    c.btn.style.background=''; c.btn.style.color=''; c.btn.style.borderColor='';
    return;
  }
  var frames=c.frames, gw=c.gw, dl=[], i;
  for(i=0;i<frames.length;i++) dl.push(RSC_DELAY);
  c.btn.textContent='编码中…';
  setTimeout(function(){
    var px=gw, out=null, fs=frames, tryN=0;
    while(tryN<6){
      out=gifBuild(fs,px,px,dl);
      if(out.length<=GIF_MAXB) break;
      var nx=Math.round(px*0.82); nx-=(nx&1);
      if(nx<192) break;
      fs=rscanDown(frames,gw,nx); px=nx; tryN++;
    }
    window.__lastRScanGif=out;            /* 给探针取证，无副作用 */
    window.__lastRScanMeta={frames:fs.length,gw:px,bytes:out.length,down:tryN,
                            sigs:c.sigs.slice(),
                            head:String.fromCharCode(out[0],out[1],out[2],out[3],out[4],out[5])};
    var mb=(out.length/1048576).toFixed(2);
    try{
      var blob=new Blob([out],{type:'image/gif'});
      var url=URL.createObjectURL(blob);
      var a=document.createElement('a');
      a.href=url;
      a.download='koilon_R0-5_'+frames.length+'f_'+Date.now()+'.gif';
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
      setTimeout(function(){URL.revokeObjectURL(url);},6000);
    }catch(e){}
    c.btn.textContent='\u2713 '+mb+'MB / '+frames.length+'帧';
    c.btn.style.background=''; c.btn.style.color=''; c.btn.style.borderColor='';
    setTimeout(function(){c.btn.textContent=RSC_LABEL;},7000);
  },40);
}

/* 中止（切页面 / 用户反悔）：不产出文件，但必须把现场恢复干净 */
function rscanAbort(){
  var c=rsc; if(!c) return false;
  rsc=null;
  setSlider('sR',c.wasR);
  R.playing=c.wasP; R.breathing=c.wasB; R.manual=c.wasM;
  R.manualLam=c.wasL; R.autoRot=c.wasRot;
  c.btn.textContent=RSC_LABEL;
  c.btn.style.background=''; c.btn.style.color=''; c.btn.style.borderColor='';
  return true;
}

document.getElementById('btnRScan').onclick=rscanStart;
window.__eggRScan={start:rscanStart,abort:rscanAbort,step:rscanStep,
                   down:rscanDown,state:function(){return rsc;},
                   label:RSC_LABEL};

'''

P("J_scan",
  'document.getElementById(\'btnGif\').onclick=gifStart;\n',
  'document.getElementById(\'btnGif\').onclick=gifStart;\n' + SCAN)

MARKS = ['btnRScan', 'function applyRs', '__eggRScan']


def stats(tag, b):
    lf = b.count(b'\n')
    print("  [%s] %d B · LF %d" % (tag, len(b), lf))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default=DEFAULT)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    with open(a.file, "rb") as f:
        b = f.read()
    print("目标 %s" % a.file)
    stats("原始", b)

    # 幂等闸门：三个标记全在 ⟹ 已打过
    done = [m for m in MARKS if m.encode("utf-8") in b]
    if len(done) == len(MARKS):
        print("ALREADY-DONE：三个标记都在（%s），无需再打补丁" % ", ".join(MARKS))
        return 0
    if done:
        print("!! 半成品状态：只有 %s 存在 ⟹ 拒绝继续，先人工核对" % done)
        return 2

    nb = b
    for tag, old, new in PATCHES:
        o = old.encode("utf-8")
        n = new.encode("utf-8")
        c = nb.count(o)
        if c != 1:
            print("FAIL [%s] 锚点命中 %d 次（要求 1）" % (tag, c))
            print("   锚点前 120 字: %r" % old[:120])
            return 3
        nb = nb.replace(o, n)
        print("  OK  [%s] +%d B" % (tag, len(n) - len(o)))

    stats("改后", nb)
    if a.dry:
        print("--dry：未落盘")
        return 0

    with open(a.file, "r+b") as f:
        f.seek(0)
        f.write(nb)
        f.truncate()
    print("已落盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
