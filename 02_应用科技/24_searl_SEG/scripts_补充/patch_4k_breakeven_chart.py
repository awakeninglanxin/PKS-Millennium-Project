# -*- coding: utf-8 -*-
"""
patch_4k_breakeven_chart.py  ——  往 §2 里插入 2.5「可拖动盈亏临界图」

三处改动：
  A. <style> 末尾加 .ig / .eqline 等样式
  B. 2.1 表后加一行小字，指到 2.5
  C. <!-- ==== 3 --> 之前插入 2.5 整块（含 SVG 交互 + JS）

幂等：跑第二遍会因闸门命中而整体跳过。
跑法： python patch_4k_breakeven_chart.py [--dry]
"""
import hashlib
import io
import os
import shutil
import sys
import time

P = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html"
DRY = '--dry' in sys.argv

MARK = 'id="igSvg"'

# ---------------------------------------------------------------- A. CSS
CSS_OLD = """  .foot-note{font-size:12px;color:var(--dim);margin-top:6px}
</style>"""

CSS_NEW = """  .foot-note{font-size:12px;color:var(--dim);margin-top:6px}
  /* ---- 2.5 盈亏临界交互图 ---- */
  .eqline{font:13px/2 ui-monospace,Consolas,"Courier New",monospace;text-align:center;
    color:var(--ink);background:#fff;border:1px solid #dfe8f6;border-radius:7px;
    padding:6px 10px;margin:7px 0;overflow-x:auto;white-space:nowrap}
  .eqline b{color:var(--red)}
  .eqnote{font-size:12.5px;color:var(--dim);line-height:1.75;margin-top:8px}
  .ig{border:1px solid var(--line);border-radius:12px;padding:16px 18px 14px;background:#fff;margin:18px 0}
  .ig h5{margin:0 0 3px;font-size:14.5px;color:var(--blu)}
  .ig .sub{font-size:12.5px;color:var(--dim);margin:0 0 12px;line-height:1.7}
  .ig .ctl{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:10px 0 4px}
  @media(max-width:760px){.ig .ctl{grid-template-columns:1fr}}
  .ig .ctl .r{font-size:12.5px;min-width:0}
  .ig .ctl label{display:block;color:var(--dim);margin-bottom:4px}
  .ig .ctl input[type=range]{width:100%;margin:0 0 5px}
  .ig .ctl input[type=number]{width:110px;border:1px solid #d6d9de;border-radius:5px;
    padding:3px 6px;font:12.5px ui-monospace,Consolas,monospace;text-align:right}
  .ig svg{width:100%;height:auto;display:block;margin:10px 0 2px;overflow:visible}
  .ig .presets{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 2px}
  .ig .presets button{font:12.5px inherit;border:1px solid #cfdffa;background:var(--blubg);
    color:var(--blu);border-radius:16px;padding:3px 11px;cursor:pointer;line-height:1.5}
  .ig .presets button:hover{background:#e2ecfa}
  .ig .read{margin-top:10px;padding:10px 12px;border-radius:8px;background:var(--soft);
    border-left:3px solid var(--blu);font:12.8px/1.9 ui-monospace,Consolas,monospace;
    overflow-x:auto}
  .ig .read .ok{color:var(--grn);font-weight:700}
  .ig .read .ng{color:var(--red);font-weight:700}
</style>"""

# ---------------------------------------------------------------- B. 2.1 表后指路
B_OLD = """</tbody>
</table>

<p><b>所以 4 K 这条我认：它把「废热必然烤热房间」那堵墙拆了。</b>"""

B_NEW = """</tbody>
</table>

<p class="foot-note">这张表只是五个孤立的点。把它们连成一条连续的轴、看净输出由正变负的那一点落在哪里，
见 <a href="#s25" style="color:var(--blu)"><b>2.5 的可拖动图</b></a>。</p>

<p><b>所以 4 K 这条我认：它把「废热必然烤热房间」那堵墙拆了。</b>"""

# ---------------------------------------------------------------- C. 2.5 整块
C_OLD = "<!-- ============================================ 3 -->"

C_NEW = r"""<h3 id="s25">2.5 把 2.1 那张表拖一遍：净输出由正变负的那一点</h3>

<p>2.1 那张表只有五行。真正决定成败的其实只有一个数：<b>热源温度低于多少，制冷机就把输出全吃掉</b>。
这个点不用试算，可以直接解出来。</p>

<div class="box blu">
  <b class="t">那一点是一个闭式，不是试出来的</b>
  <div class="eqline">P<sub>net</sub> = P − W<sub>p</sub>&nbsp;&nbsp;&nbsp;&nbsp;W<sub>p</sub> = c<sub>s</sub>·Q<sub>c</sub>&nbsp;&nbsp;&nbsp;&nbsp;Q<sub>c</sub> = P·(1/η − 1) = P·4/(T<sub>h</sub> − 4)</div>
  <div class="eqline">⟹ P<sub>net</sub>/P = 1 − c<sub>s</sub>·4/(T<sub>h</sub> − 4) = 0 ⟹ <b>T* = 4·(1 + c<sub>s</sub>) = T<sub>c</sub>·(1 + 1/COP)</b></div>
  <div class="eqnote">c<sub>s</sub> 是制冷比耗（把 1 W 热从 4 K 泵回去要耗几 W 电）。所以临界热源温度只看两件事：
  <b>冷端多冷</b>、<b>制冷机多好</b>——与功率大小无关，与怎么充磁更无关。</div>
</div>

<p>这条式子可以当场自检：把 c<sub>s</sub> 换成卡诺比耗 (300−4)/4 = <b>74</b>（即 COP = 1/74，物理上最好的制冷机），
则 T* = 4 × 75 = <b>300 K，正好是室温</b>。这不是巧合——卡诺热机与卡诺制冷机接在一起就是一个可逆循环，
净功必须<b>恰为 0</b>。公式只要错一位数，「4 × 75 = 300」就凑不出来。</p>

<div class="ig">
  <h5>拖动两个参数：热源温度 T<sub>h</sub> × 制冷比耗 c<sub>s</sub></h5>
  <p class="sub">固定冷端 4 K、固定输出 1×10¹² W（<b>净输出的正负与功率大小无关</b>，P 只缩放绝对值）。
  横轴为对数温度；红区 = 净负，绿区 = 净正，斜纹 = 只能是等离子体的温度段。</p>

  <div class="ctl">
    <div class="r">
      <label>热源温度 T<sub>h</sub>（K，对数刻度）</label>
      <input type="range" id="igT" min="0" max="600" step="1" value="600">
      <input type="number" id="igTn" value="1.0e8" step="any">
    </div>
    <div class="r">
      <label>制冷比耗 c<sub>s</sub>（抽 1 W 热要几 W 电，对数刻度）</label>
      <input type="range" id="igC" min="0" max="600" step="1" value="0">
      <input type="number" id="igCn" value="1400" step="1">
    </div>
  </div>

  <div class="presets">
    <button type="button" data-t="300">室温 300 K</button>
    <button type="button" data-t="373">水沸 373 K</button>
    <button type="button" data-t="1e6">10⁶ K</button>
    <button type="button" data-t="1e8">1 亿 K 聚变</button>
    <button type="button" id="igCrit">跳到临界 T*</button>
    <button type="button" data-c="74">切到卡诺理想机</button>
  </div>

  <svg id="igSvg" viewBox="0 0 1000 224" role="img" aria-label="4 K 冷端的盈亏临界温度轴"></svg>

  <div class="read" id="igRd"></div>
  <p class="foot-note">c<sub>s</sub> 刻度锚：<b>74</b> 卡诺极限（不存在）｜<b>700</b> LHC 级氦制冷机｜<b>1400</b> 小型 4 K 制冷机（PT415 级）。
  横轴 300 K – 10⁸ K。数值来源：<code>scripts_补充/seg_4k_breakeven_calc.py</code>。</p>
</div>

<div class="box amb">
  <b class="t">拖完之后：图上没有一块面积同时满足「净正」与「不需要极端条件」</b>
  <b>① 红区（T<sub>h</sub> &lt; 5604 K）</b>：制冷机吃掉全部输出。「从空气取热」这条路永远落在红区，
  而且<b>贴着边界</b>——室温离 5604 K 差 18.7 倍。<br>
  <b>② 淡绿区（5604 K – 10⁶ K）</b>：纸上净正，但要有人把热源撑到 5604 K 以上。
  钨熔 3695 K、石墨升华 3925 K，都差一截；再往上就只能是等离子体。<br>
  <b>③ 斜纹区（&gt; 10⁶ K）</b>：那就是聚变，§4 的中子 / 燃料 / 约束场三堵墙全部回来。<br>
  4 K 冷端把问题从「废热」搬到「热源」，这张图就是那次搬家的全貌。
  <span style="color:var(--dim)">（5604 K 是对 c<sub>s</sub> = 1400 而言；拖动 c<sub>s</sub> 时它按 4×(1+c<sub>s</sub>) 平移。）</span>
</div>

<script>
(function(){
  var TC = 4, LN10 = Math.LN10, L0 = Math.log(300)/LN10, L1 = 8;
  var AX0 = 70, AX1 = 930, BARX = 150, PXP = 220, CAP = 3;
  var CS_MIN = 74, CS_MAX = 2000;

  var elT  = document.getElementById('igT'),  elTn = document.getElementById('igTn');
  var elC  = document.getElementById('igC'),  elCn = document.getElementById('igCn');
  var svg  = document.getElementById('igSvg'), rd   = document.getElementById('igRd');
  var crit = document.getElementById('igCrit');
  if(!svg || !elTn || !elCn) return;

  var SUP = {'-':'\u207B','0':'\u2070','1':'\u00B9','2':'\u00B2','3':'\u00B3','4':'\u2074',
             '5':'\u2075','6':'\u2076','7':'\u2077','8':'\u2078','9':'\u2079'};
  function uni(s){ return String(s).replace(/\^([-\d]+)/g, function(_, g){
    return g.split('').map(function(c){ return SUP[c] || c; }).join(''); }); }
  function fmt(x, k){
    if(!isFinite(x)) return '\u2014';
    var a = Math.abs(x);
    if(a === 0) return '0';
    if(a >= 1e5 || a < 1e-3) return x.toExponential(k || 2).replace('e+','×10^').replace('e-','×10^-');
    if(a > 0.9999 && a < 1.0001) return String(x).indexOf('.') >= 0 ? x.toFixed(12).replace(/0+$/,'').replace(/\.$/,'') : String(x);
    var d = Math.max(0, 2 - Math.floor(Math.log(a)/LN10));
    var o = x.toFixed(d);
    if(o.indexOf('.') >= 0) o = o.replace(/\.?0+$/, '');
    return o;
  }
  function fmtT(x){
    if(x < 1e4) return String(Math.round(x));
    return uni(x.toExponential(2).replace('e+','×10^'));
  }
  function pct(x){   /* 0.99999996 -> 99.999996% */
    var p = 100*x;
    if(p > 99.999 && p < 100) return p.toFixed(6) + '%';
    if(p > 99) return p.toPrecision(4) + '%';
    return fmt(p) + '%';
  }
  function lg(x){ return Math.log(x)/LN10; }
  function clamp(v, a, b){ return v < a ? a : (v > b ? b : v); }
  function vToT(v){ return Math.pow(10, L0 + v/600*(L1 - L0)); }
  function tToV(t){ return clamp((lg(t) - L0)/(L1 - L0)*600, 0, 600); }
  function vToC(v){ return Math.pow(10, lg(CS_MIN) + v/600*(lg(CS_MAX) - lg(CS_MIN))); }
  function cToV(c){ return clamp((lg(c) - lg(CS_MIN))/(lg(CS_MAX) - lg(CS_MIN))*600, 0, 600); }
  function xOf(t){ return AX0 + clamp((lg(t) - L0)/(L1 - L0), 0, 1)*(AX1 - AX0); }
  function tt(x, y, s, fill, size, anchor, weight){
    return '<text x="' + x.toFixed(1) + '" y="' + y + '" fill="' + fill + '" font-size="' + (size||11) +
           '" text-anchor="' + (anchor||'middle') + '"' + (weight ? ' font-weight="' + weight + '"' : '') +
           ' font-family="-apple-system,Segoe UI,Microsoft YaHei,sans-serif">' + s + '</text>';
  }
  function rect(x, y, w, h, fill, extra){
    return '<rect x="' + x.toFixed(1) + '" y="' + y + '" width="' + Math.max(0, w).toFixed(1) +
           '" height="' + h + '" fill="' + fill + '"' + (extra || '') + '/>';
  }

  function draw(T, cs){
    var eta = 1 - TC/T;
    var qc  = TC/(T - TC);          /* Q_c / P */
    var wp  = cs*qc;                /* W_p / P */
    var net = 1 - wp;               /* P_net / P */
    var Ts  = TC*(1 + cs);

    var xh = xOf(T), xt = xOf(Ts), xp = xOf(1e6);
    var s = [];

    s.push('<defs><pattern id="igHatch" width="7" height="7" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">'
         + '<rect width="7" height="7" fill="#eaf7f0"/>'
         + '<line x1="0" y1="0" x2="0" y2="7" stroke="#a8d8bd" stroke-width="3"/></pattern></defs>');

    /* --- 三段底色 --- */
    var rEnd = Math.min(xt, AX1);
    s.push(rect(AX0, 70, rEnd - AX0, 64, '#fdedec'));
    var ltA = Math.min(xt, AX1), ltB = Math.min(Math.max(xt, xp), AX1);
    s.push(rect(ltA, 70, ltB - ltA, 64, '#eaf7f0'));
    s.push(rect(ltB, 70, AX1 - ltB, 64, 'url(#igHatch)'));
    s.push(rect(AX0, 70, AX1 - AX0, 64, 'none', ' stroke="#e3e6ea"'));

    /* --- 段内注 --- */
    var wRed = rEnd - AX0;
    if(wRed > 128){
      s.push(tt((AX0 + rEnd)/2, 90,  '净负', '#b3261e', 11.5, 'middle', 700));
      s.push(tt((AX0 + rEnd)/2, 105, '制冷机吃掉全部输出', '#b3261e', 10.5, 'middle'));
    }
    if(ltB - ltA > 150){
      s.push(tt((ltA + ltB)/2, 90,  '净正', '#0f7b46', 11.5, 'middle', 700));
      s.push(tt((ltA + ltB)/2, 105, '前提：热源 ≥ ' + fmtT(Ts) + ' K', '#0f7b46', 10.5, 'middle'));
    }
    if(AX1 - ltB > 150){
      s.push(tt((ltB + AX1)/2, 90,  '净正', '#0f7b46', 11.5, 'middle', 700));
      s.push(tt((ltB + AX1)/2, 105, '只能是等离子体 ⟹ §4 三堵墙', '#0f7b46', 10.5, 'middle'));
    }

    /* --- 轴与刻度 --- */
    s.push('<line x1="' + AX0 + '" y1="134" x2="' + AX1 + '" y2="134" stroke="#1a1a1a" stroke-width="1.4"/>');
    var ticks = [[300,'300 K 室温','start'],[1800,'1800 K 铁熔','middle'],[1e4,'10⁴','middle'],
                 [1e5,'10⁵','middle'],[1e6,'10⁶ 等离子','middle'],[1e8,'10⁸ K','end']];
    for(var i=0;i<ticks.length;i++){
      var x = xOf(ticks[i][0]);
      s.push('<line x1="' + x.toFixed(1) + '" y1="134" x2="' + x.toFixed(1) + '" y2="140" stroke="#9aa3ad"/>');
      s.push(tt(x, 152, ticks[i][1], '#6b7280', 11, ticks[i][2]));
    }

    /* --- 临界线 --- */
    s.push('<line x1="' + xt.toFixed(1) + '" y1="62" x2="' + xt.toFixed(1) + '" y2="142" stroke="#b3261e" stroke-width="1.6" stroke-dasharray="5 3"/>');
    var lw = 104, lx = clamp(xt + 3, AX0, AX1 - lw);   /* 标签挂虚线右侧，避免压红区那两行字 */
    s.push(rect(lx, 112, lw, 14, '#ffffff', ' opacity="0.94" rx="2"'));
    s.push(tt(lx + lw/2, 122.5, '打平 ' + fmtT(Ts) + ' K', '#b3261e', 11, 'middle', 700));

    /* --- 当前点游标 --- */
    s.push('<polygon points="' + (xh-5).toFixed(1) + ',70 ' + (xh+5).toFixed(1) + ',70 ' + xh.toFixed(1) + ',78" fill="#12305e"/>');
    var anch = xh < 150 ? 'start' : (xh > 860 ? 'end' : 'middle');
    var tx = xh < 150 ? xh - 2 : (xh > 860 ? xh + 2 : xh);
    s.push(tt(tx, 60, '当前 ' + fmtT(T) + ' K', '#12305e', 11.5, anch, 700));

    /* --- 两条对比条 --- */
    s.push(tt(BARX - 9, 181, '输出 P', '#6b7280', 11, 'end'));
    s.push(rect(BARX, 170, PXP, 15, '#0f7b46', ' opacity="0.9" rx="2"'));
    s.push(tt(BARX + PXP + 9, 182, '1.00 P', '#0f7b46', 11, 'start', 700));

    s.push(tt(BARX - 9, 205, '泵功 W_p', '#6b7280', 11, 'end'));
    var w2 = PXP*Math.min(wp, CAP);
    s.push(rect(BARX, 194, w2, 15, '#b3261e', ' opacity="0.9" rx="2"'));
    if(wp > 1) s.push(rect(BARX + PXP, 194, PXP*(Math.min(wp, CAP) - 1), 15, '#7a1a14', ' opacity="0.9"'));
    s.push(tt(BARX + w2 + 9, 206, uni(fmt(wp)) + ' P' + (wp > CAP ? '（已截断）' : ''), '#b3261e', 11, 'start', 700));

    if(wp > CAP) s.push('<line x1="' + (BARX + PXP*CAP) + '" y1="165" x2="' + (BARX + PXP*CAP) +
                        '" y2="214" stroke="#b3261e" stroke-dasharray="3 3" opacity="0.5"/>');

    svg.innerHTML = s.join('');

    /* --- 读数 --- */
    var nP = net*1e12, wpP = wp*1e12, qcP = qc*1e12;
    var rel = T >= Ts ? ('是临界值的 ' + uni(fmt(T/Ts)) + ' 倍')
                      : ('只有临界值的 ' + uni(fmt(100*T/Ts)) + '%');
    var verdict = Math.abs(net) < 1e-9 ? '<span class="ok">恰好打平（可逆循环）</span>'
                : (net > 0 ? '<span class="ok">净正</span>' : '<span class="ng">净负</span>');
    rd.innerHTML =
      '卡诺效率 η = <b style="color:#1a1a1a">' + pct(eta) + '</b> &nbsp;（1 − 4/' + fmtT(T) + '）<br>' +
      '4 K 端必须泵走 Q<sub>c</sub> = <b style="color:#1a1a1a">' + uni(fmt(qcP)) + ' W</b><br>' +
      '泵功 W<sub>p</sub> = <b style="color:#1a1a1a">' + uni(fmt(wpP)) + ' W</b>' +
        ' &nbsp;＝ 输出的 ' + (wp < 1 ? pct(wp) : (Math.abs(wp - 1) < 1e-9 ? '1.000 倍（恰好等于输出）' : uni(fmt(wp)) + ' 倍')) + '<br>' +
      '净 = 1.00×10¹² − ' + uni(fmt(wpP)) + ' = <b style="color:#1a1a1a">' + (nP > 0 ? '+' : '') + uni(fmt(nP, 3)) + ' W</b> ⟹ ' + verdict + '<br>' +
      '临界 T* = 4×(1+' + cs + ') = <b style="color:#1a1a1a">' + fmtT(Ts) + ' K</b>；当前 ' + fmtT(T) + ' K ' + rel;
  }

  function sync(from){
    if(from === 'T'){
      var T = clamp(vToT(parseFloat(elT.value)), 300, 1e8);
      elTn.value = String(Math.round(T));      /* 不截断：跳到临界点时必须精确命中 T* */
      draw(T, clamp(parseFloat(elCn.value), CS_MIN, CS_MAX));
    } else if(from === 'Tnum'){
      var t = parseFloat(elTn.value);
      if(!isFinite(t)) return;
      t = clamp(t, 300, 1e8);
      elT.value = tToV(t);
      draw(t, clamp(parseFloat(elCn.value), CS_MIN, CS_MAX));
    } else if(from === 'C'){
      var c = Math.round(clamp(vToC(parseFloat(elC.value)), CS_MIN, CS_MAX));
      elCn.value = c;
      draw(clamp(parseFloat(elTn.value), 300, 1e8), c);
    } else if(from === 'Cnum'){
      var cc = parseFloat(elCn.value);
      if(!isFinite(cc)) return;
      cc = clamp(cc, CS_MIN, CS_MAX);
      elC.value = cToV(cc);
      draw(clamp(parseFloat(elTn.value), 300, 1e8), cc);
    }
  }

  elT.addEventListener('input', function(){ sync('T'); });
  elC.addEventListener('input', function(){ sync('C'); });
  elTn.addEventListener('input', function(){ sync('Tnum'); });
  elCn.addEventListener('input', function(){ sync('Cnum'); });

  var btns = document.querySelectorAll('.ig .presets button');
  for(var i=0;i<btns.length;i++){
    btns[i].addEventListener('click', function(){
      var t = this.getAttribute('data-t'), c = this.getAttribute('data-c');
      if(t) elTn.value = t;
      if(c) elCn.value = c;
      sync(t ? 'Tnum' : 'Cnum');
    });
  }
  if(crit) crit.addEventListener('click', function(){
    elTn.value = String(Math.round(TC*(1 + clamp(parseFloat(elCn.value), CS_MIN, CS_MAX))));
    sync('Tnum');
  });

  /* 初始：以两个 number 框为准，滑块跟着走（若以后改 HTML 默认值也不会脱节） */
  elC.value = cToV(parseFloat(elCn.value) || 1400);
  sync('Tnum');
})();
</script>

<!-- ============================================ 3 -->"""


def md5(b):
    return hashlib.md5(b).hexdigest()


raw = io.open(P, 'rb').read()
before_len = len(raw)
before_md5 = md5(raw)

# ---- 铁律：文本模式读 CRLF 会静默吞 \r，一律走 rb
if raw.count(b'\r') != 0:
    print('!! 页面出现 CR，行尾基线被破坏，中止')
    sys.exit(2)

s = raw.decode('utf-8')

# ---- 幂等闸门
if MARK in s:
    print('已打过补丁（%s 命中），跳过。当前 %d B / md5 %s' % (MARK, before_len, before_md5[:10]))
    sys.exit(0)

for old, tag in ((CSS_OLD, 'CSS'), (B_OLD, '2.1 指路'), (C_OLD, '§3 锚点')):
    n = s.count(old)
    if n != 1:
        print('!! 锚点 %s 命中 %d 次（应为 1），中止' % (tag, n))
        sys.exit(2)

n_dry = 0
for old, new in ((CSS_OLD, CSS_NEW), (B_OLD, B_NEW), (C_OLD, C_NEW)):
    s = s.replace(old, new, 1)
    n_dry += 1

out = s.encode('utf-8')
if out.count(b'\r') != 0:
    print('!! 替换后出现 CR，中止')
    sys.exit(2)

print('改动 %d 处 | %d B → %d B（+%d）| LF %d → %d'
      % (n_dry, before_len, len(out), len(out) - before_len,
         raw.count(b'\n'), out.count(b'\n')))

if DRY:
    print('--dry：未写盘')
    sys.exit(0)

# ---- 备份
bak = P + '.bak_ig_' + time.strftime('%Y%m%d_%H%M%S')
shutil.copy2(P, bak)
print('备份 →', os.path.basename(bak))

# ---- 原地写（r+b + truncate）
f = io.open(P, 'r+b')
f.seek(0)
f.write(out)
f.truncate()
f.close()

chk = io.open(P, 'rb').read()
print('落盘核对：%d B（期望 %d）| md5 %s | CR %d | LF %d'
      % (len(chk), len(out), md5(chk)[:10], chk.count(b'\r'), chk.count(b'\n')))
assert len(chk) == len(out) and md5(chk) == md5(out)
print('OK')
