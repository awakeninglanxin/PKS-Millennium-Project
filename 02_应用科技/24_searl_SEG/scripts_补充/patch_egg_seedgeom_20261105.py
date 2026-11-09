# -*- coding: utf-8 -*-
"""patch_egg_seedgeom_20261105.py —— 赤道薄盘几何三参数（v9.40）

老师 2026-11-05 要求：
  ① 「只占泡高 6%」的 6% 要能调；
  ② 希望更贴赤道、更贴绕中轴线。

做法：把薄盘档写死的三个量提成参数
  seedH   薄盘半厚（参考尺度 R=4 的长度，默认 0.060）→ 更贴赤道
  seedRin 内圈起点（同上，默认 0.060）              → 更贴中轴
  seedSpan 环带宽度（占 ρe0 比例，默认 0.80）        → 配合上一条把盘整体内移

🔴 三个默认值必须逐位复现旧式：
   旧  rho0 = 0.06·sc + rnd()·0.80·ρe0
   旧  |z0| = (0.01 + rnd()·0.05)·sc     而 0.01 = 0.06/6、0.05 = 0.06·5/6
   浮点上 0.06/6 ≠ 0.01 ⟹ seedStates 里保留「默认走原式」分支。
   不改这条，20 多条探针基线与存点数会整体漂。

🔴 顺带修正一个口径错误：旧文案「只占泡高 6%」是**把参数值 0.06 当成了百分比**。
   实测（R=4、λ=1）：泡高 Z_HI−Z_LO = 11.161，半厚最大 0.060 ⟹ 0.54%，差 11 倍。
   页面改为运行时实算，并把这件事写出来（铁律：不成立就写不成立）。

用法：py -3.12 scripts_补充/patch_egg_seedgeom_20261105.py
"""
import io
import os
import shutil
import sys

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
SRC = os.path.join(ROOT, '黄金极限蛋外鞘_呼吸渐变动画.html')
TMP = os.path.join(ROOT, '_tmp_seedgeom.html')

# ---------------------------------------------------------------- 1. 锚点
OLD_HINT = '''        <div class="hint"><b>赤道薄盘</b>（默认）种子贴在赤道面上，只占泡高 6%。
          反流下会被压成「中央竖柱 + 赤道水平盘」—— 因为极轴 ρ=0 与赤道面 z=0 是<b>精确不变流形</b>，
          落在上面的粒子只能走直线，不是渲染问题。<br>
          <b>双锥漏斗</b>把种子排在「从赤道边缘收到南北极」的两张锥面上，
          开「⇄ 反流」时看见的就是上下两个朝中心的漏斗。<br>
          <b>泡内全空间</b>按体积均匀铺满整颗蛋。切档会重撒种子、重算全部轨迹。</div>
      </div>
'''

NEW_HINT = '''        <div class="hint"><b>赤道薄盘</b>（默认）种子贴在赤道面上，厚薄与环带由下面三个参数定
          （出厂值即旧版那一档）。反流下会被压成「中央竖柱 + 赤道水平盘」——
          因为极轴 ρ=0 与赤道面 z=0 是<b>精确不变流形</b>，落在上面的粒子只能走直线，不是渲染问题。<br>
          <b>双锥漏斗</b>把种子排在「从赤道边缘收到南北极」的两张锥面上，
          开「⇄ 反流」时看见的就是上下两个朝中心的漏斗。<br>
          <b>泡内全空间</b>按体积均匀铺满整颗蛋。切档会重撒种子、重算全部轨迹。</div>
      </div>
      <div class="row" id="rowSeedH">
        <div class="lab"><span>薄盘半厚 h</span><span class="v" id="vSH">0.060</span></div>
        <input type="range" id="sSH" min="0.002" max="0.060" step="0.001" value="0.060">
      </div>
      <div class="row" id="rowSeedR">
        <div class="lab"><span>内圈起点 ρ₀</span><span class="v" id="vSR">0.060</span></div>
        <input type="range" id="sSR" min="0" max="3.000" step="0.010" value="0.060">
      </div>
      <div class="row" id="rowSeedS">
        <div class="lab"><span>环带宽度</span><span class="v" id="vSS">0.80</span></div>
        <input type="range" id="sSS" min="0.05" max="1.20" step="0.01" value="0.80">
      </div>
      <div class="hint" id="hSeedG">读表中…</div>
'''

OLD_STATE = '''       seedMode:0,
'''

NEW_STATE = '''       seedMode:0,
       /* v9.40（老师 2026-11-05）薄盘几何三参数 —— 只对 seedMode=0 生效。
          🔴 三个默认值必须**逐位等于旧式**：0.06 / 0.06 / 0.80。
             旧式 rho0 = 0.06·sc + rnd()·0.80·ρe0、|z0| = (0.01+rnd()·0.05)·sc，
             而 0.01 = 0.06/6、0.05 = 0.06·5/6 ⟹ 出厂值走原式时种子逐位不变
             （20 多条探针基线与存点数依赖这一条）。浮点上 0.06/6 ≠ 0.01，
             所以 seedStates 里保留「出厂值走原式」的分支 —— 不是洁癖。 */
       seedH:0.06,seedRin:0.06,seedSpan:0.80,
'''

OLD_SEED = '''      rho0=0.06*sc+rnd()*(0.80*g0.rhoe0);
      ph0=rnd()*2*Math.PI;
      /* ★ 必须 ×sc：az0 是**长度**（z 方向初始偏移）。漏乘时 R≠4 的初始条件不再相似：
         R=0.05 下 az0/ρ ≈ 0.2~1.2（R=4 只有 0.003~0.015）⟹ 轨迹完全换了一条，
         存点数 1268→52、屏幕步长 2.9px→45.8px（实测 2026-11-01）。 */
      var az0=(0.01+rnd()*0.05)*sc;
      z0v=(i%2===0?1:-1)*az0;
'''

NEW_SEED = '''      /* v9.40：出厂三参数 ⇒ 走原式（逐位不变）；拖过滑杆才进新式。
         rnd() 调用次数两条路径都是 3 次（rho0 → ph0 → az0），顺序不许动。 */
      var _sd=(R.seedH===0.06&&R.seedRin===0.06&&R.seedSpan===0.80);
      rho0=_sd?(0.06*sc+rnd()*(0.80*g0.rhoe0))
              :(R.seedRin*sc+rnd()*(R.seedSpan*g0.rhoe0));
      ph0=rnd()*2*Math.PI;
      /* ★ 必须 ×sc：az0 是**长度**（z 方向初始偏移）。漏乘时 R≠4 的初始条件不再相似：
         R=0.05 下 az0/ρ ≈ 0.2~1.2（R=4 只有 0.003~0.015）⟹ 轨迹完全换了一条，
         存点数 1268→52、屏幕步长 2.9px→45.8px（实测 2026-11-01）。
         v9.40：|z0| ∈ [h/6, h]，h=R.seedH；h=0.06 时即旧的 [0.01, 0.06]。 */
      var az0=_sd?((0.01+rnd()*0.05)*sc)
                :((R.seedH/6+rnd()*R.seedH*(5/6))*sc);
      z0v=(i%2===0?1:-1)*az0;
'''

OLD_API = '''    seedMode:function(){return R.seedMode;},
'''

NEW_API = '''    seedMode:function(){return R.seedMode;},
    /* v9.40 薄盘几何三参数（探针入口）+ 现场实测（数字全量，不写死一个） */
    setSeedH:function(v){return setSeedH(v);},
    setSeedRin:function(v){return setSeedRin(v);},
    setSeedSpan:function(v){return setSeedSpan(v);},
    seedGeom:seedGeom,
'''

OLD_SETMODE = '''    var v=document.getElementById('vSeedF'); if(v) v.textContent=NAME[m];
    seedStates(R.np,GEO?GEO:mkGeo(0,P.R),seed);
    tB=0;overEMA=-0.02;markDirty();
  };
'''

NEW_SETMODE = '''    var v=document.getElementById('vSeedF'); if(v) v.textContent=NAME[m];
    seedStates(R.np,GEO?GEO:mkGeo(0,P.R),seed);
    tB=0;overEMA=-0.02;markDirty();
    syncSeedRows(); updSeedHint();
  };
'''

# 实现块：插在 __setSeedMode 那个 IIFE 之前
ANCHOR_IMPL = '''/* 初值分布（v9.15c 三档）：所有入口走同一个 setSeedMode，避免「按钮改了但状态没改」 */'''

IMPL = r'''/* ==================================================================
 * v9.40 赤道薄盘的几何三参数（老师 2026-11-05）
 *
 * 老师原话：「这模式的 6% 可以作为可调参数吗？我希望可以更加贴赤道和贴绕中轴线」。
 * 先把口径说清 —— 那个「6%」其实是**误读**：
 *   旧代码 |z0| ∈ (0.01, 0.06)·sc，而 0.06 是「参考尺度 R=4 下的长度」，
 *   不是百分比。实测（R=4、λ=1）泡高 Z_HI−Z_LO = 11.161 ⟹ 半厚最大只占 0.54%。
 *   所以旧文案差 11 倍；这里改成运行时实算，并把三个量提成参数。
 *
 * 三个参数只管**撒点区间**，不碰场、不碰积分：
 *   rho0  = rin·sc + U(0,1)·span·ρe0
 *   |z0|  = U(h/6, h)·sc，z 上下各半
 * 出厂值 (0.06, 0.06, 0.80) 逐位复现旧式（见 seedStates 的 _sd 分支）。
 * ================================================================== */
function seedGeom(){
  var g=mkGeo(lamNow,P.R), sc=simS();
  var H=Math.max(1e-9,g.ZHI-g.ZLO), re=g.rhoe0;
  var zlo=1e9,zhi=-1e9,rlo=1e9,rhi=-1e9,n=0,i,s,az,r;
  for(i=0;i<R.np;i++){
    s=seedOf(i); if(!s)continue;
    az=Math.abs(s[2]); r=Math.sqrt(s[0]*s[0]+s[1]*s[1]);
    if(az<zlo)zlo=az; if(az>zhi)zhi=az;
    if(r<rlo)rlo=r;  if(r>rhi)rhi=r;  n++;
  }
  if(!n){zlo=zhi=rlo=rhi=0;}
  return {n:n,h:R.seedH,rin:R.seedRin,span:R.seedSpan,sc:sc,
          H:H,rhoe0:re,
          zAbsMin:zlo,zAbsMax:zhi,rMin:rlo,rMax:rhi,
          /* 口径全部带上分母，屏上与 md 用同一个式子 */
          zPctMax:zhi/H*100, zPctMin:zlo/H*100,
          rPctMin:rlo/re*100, rPctMax:rhi/re*100,
          /* 出厂值那一档的固定口径（不随滑杆变，用来核对「6%」这件事） */
          zPctStock:(0.06*sc)/H*100};
}
function updSeedHint(){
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
function syncSeedRows(){
  var ids=['rowSeedH','rowSeedR','rowSeedS'],on=(R.seedMode===0),i,r,s;
  for(i=0;i<ids.length;i++){
    r=document.getElementById(ids[i]); if(!r)continue;
    r.style.opacity=on?'':'0.38';
    s=r.getElementsByTagName('input')[0];
    if(s) s.disabled=!on;
  }
}
/* 三条入口（滑杆 / 双击手输 / 探针）统一走这里 —— 2026-11-01 相似律锁定
   曾因「三个入口各写一套」行为分叉，这里不再犯。 */
function _seedReseed(){ var g=mkGeo(lamNow,P.R); seedStates(R.np,g,seed);
  overEMA=-0.02; markDirty(); syncSeedRows(); updSeedHint(); }
function _seedClamp(id,vid,key,lo,hi,dec){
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
bind('sSH','vSH','seedH',function(x){return x.toFixed(3)},function(){setSeedH(R.seedH);});
bind('sSR','vSR','seedRin',function(x){return x.toFixed(3)},function(){setSeedRin(R.seedRin);});
bind('sSS','vSS','seedSpan',function(x){return x.toFixed(2)},function(){setSeedSpan(R.seedSpan);});
syncSeedRows(); updSeedHint();

'''

# ---------------------------------------------------------------- 2. 预检 + 替换
def main():
    s = io.open(SRC, 'r', encoding='utf-8').read()
    n0 = len(s)
    reps = [('hint块', OLD_HINT, NEW_HINT),
            ('R状态', OLD_STATE, NEW_STATE),
            ('seedStates', OLD_SEED, NEW_SEED),
            ('API', OLD_API, NEW_API),
            ('setSeedMode', OLD_SETMODE, NEW_SETMODE),
            ('实现块', ANCHOR_IMPL, IMPL + ANCHOR_IMPL)]
    bad = False
    for name, a, b in reps:
        c = s.count(a)
        print('%-12s 期望 1 命中 %d %s' % (name, c, 'OK' if c == 1 else '<<< 不唯一/缺失'))
        if c != 1:
            bad = True
    if bad:
        print('PRE-FAIL：未写盘')
        return 1

    out = s
    for name, a, b in reps:
        out = out.replace(a, b, 1)

    # 复核：新串在、旧串清空、关键标记齐全
    checks = [
        (NEW_HINT in out, 'hint 块已替换'),
        ('只有占泡高 6%' not in out, '旧「6%」文案已清除'),
        ('seedH:0.06,seedRin:0.06,seedSpan:0.80,' in out, 'R 三参数已加'),
        ('var _sd=(R.seedH===0.06&&R.seedRin===0.06&&R.seedSpan===0.80);' in out, 'seedStates 出厂分支在'),
        ('seedGeom:seedGeom,' in out, 'API seedGeom 在'),
        ('function seedGeom(){' in out, '实现 seedGeom 在'),
        ('function updSeedHint(){' in out, '实现 updSeedHint 在'),
        ('function syncSeedRows(){' in out, '实现 syncSeedRows 在'),
        (out.count('bind(\'sSH\'') == 1, 'sSH 只 bind 一次'),
        (out.count('bind(\'sSR\'') == 1, 'sSR 只 bind 一次'),
        (out.count('bind(\'sSS\'') == 1, 'sSS 只 bind 一次'),
        (out.count('syncSeedRows(); updSeedHint();') >= 2, 'setSeedMode 里已接 updSeedHint'),
        (out.count('id="sSH"') == 1 and out.count('id="sSR"') == 1 and out.count('id="sSS"') == 1, '三个滑杆 DOM 各一处'),
        (out.count('id="hSeedG"') == 1, 'hSeedG 只一处'),
    ]
    for ok, msg in checks:
        print('%-32s %s' % (msg, 'OK' if ok else '<<< FAIL'))
        if not ok:
            print('POST-FAIL：未写盘')
            return 1

    io.open(TMP, 'w', encoding='utf-8', newline='\n').write(out)
    got = io.open(TMP, 'r', encoding='utf-8').read()
    assert got == out
    assert '\r\n' not in got
    print('\n长度 %d -> %d（+%d）' % (n0, len(out), len(out) - n0))
    shutil.copyfile(TMP, SRC)
    st = os.stat(SRC)
    print('已写回：%d bytes' % st.st_size)
    return 0


if __name__ == '__main__':
    sys.exit(main())
