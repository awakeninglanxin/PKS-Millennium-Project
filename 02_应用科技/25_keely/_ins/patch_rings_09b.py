# -*- coding: utf-8 -*-
"""给 09b 加：谐振管布置（SVP 复原）+ 外环 24 管被动耦合 + pintograph 映射"""
import io, sys

P = '09b_球腔声场_回音干涉与模态.html'
s = open(P, encoding='utf-8', newline='').read()
orig = len(s)

def frag(p):
    t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
    return t.replace('\n', '\r\n')

def rep(old, new, cnt=1, tag=''):
    global s
    old = old.replace('\r\n', '\n').replace('\n', '\r\n')
    new = new.replace('\r\n', '\n').replace('\n', '\r\n')
    n = s.count(old)
    if n == 0:
        print('!! MISS', tag, repr(old[:60])); sys.exit(1)
    if cnt == 1 and n > 1:
        print('!! AMBIG', tag, n); sys.exit(1)
    s = s.replace(old, new, cnt)
    print('  ok', tag, n)

# ---------- A. 参数卡 ----------
rep('  <div class="stage">', frag('_ins/frag_ctl_09b.html') + '\r\n' + '  <div class="stage">', 1, 'ctl')

# ---------- B. 新 viz（图 1b） ----------
old_wb = '</div>\r\n\r\n<div class="warnbox">'
print('   warnbox anchor count', s.count(old_wb))
rep(old_wb, '</div>\r\n\r\n' + frag('_ins/frag_viz_09b.html') + '\r\n<div class="warnbox">', 1, 'viz')

# ---------- C. P 字段 ----------
rep("""  lock:false     /* 锁相放大通道（核验用：量 ω=ka 的复振幅与角向谱） */
};""",
"""  lock:false,    /* 锁相放大通道（核验用：量 ω=ka 的复振幅与角向谱） */
  /* ★ 谐振管布置（SVP 复原） */
  inMode:'even',     /* 内环角分布 even | diatonic | custom */
  inStart:0,         /* 内环起始角（度） */
  inSpread:1,        /* 自定义模式的展开倍率 */
  outG:8, outK:3,    /* 外环：8 组 × 3 根（＝立方体 8 个三面角） */
  outMode:'cluster', /* 三面簇 | 整圈等分 */
  outD:5.0,          /* 组内半张角（度） */
  outR:0.94,         /* 外环半径 / 球半径 */
  outOn:true,        /* 外环是否耦合进场 */
  ringKa:2.0,        /* 管共振 ka_H（无量纲） */
  ringQ:18,          /* 品质因数 */
  ringC:0.12,        /* 耦合强度 */
  pinK:1, pinPhi:90, pinD:0.90, pinMode:'vector'   /* pintograph：偏移/相位/中心距/模型 */
};""", 1, 'P')

# ---------- D. srcList 改用 innerAngles ----------
old_src = """function srcList(){
  var m=P.m, r=ratios(m,P.scheme), A=[];
  var dphi=P.dphi*Math.PI/180;
  var off=Math.round((Math.PI/2)/dth);          /* 源环整体转角，取整到格点 */
  var ri=P.srcA*NR-0.5, i0=Math.floor(ri), fr=ri-i0;
  if(i0<0){ i0=0; fr=0; }
  if(i0>NR-2){ i0=NR-2; fr=1; }
  for(var s=0;s<m;s++){
    var j0=((Math.round(NT*s/m)+off)%NT+NT)%NT;
    A.push({ c:[[i0,j0,1-fr],[i0+1,j0,fr]],
             w:kaOf(P.f0)*r[s], ph:s*dphi });
  }
  return A;
}"""
new_src = """function srcList(){
  var m=P.m, r=ratios(m,P.scheme), A=[];
  var dphi=P.dphi*Math.PI/180;
  var off=Math.round((Math.PI/2)/dth);          /* 源环整体转角，取整到格点 */
  var ang=innerAngles();                        /* ★ 内环角分布（可非等分） */
  var ri=P.srcA*NR-0.5, i0=Math.floor(ri), fr=ri-i0;
  if(i0<0){ i0=0; fr=0; }
  if(i0>NR-2){ i0=NR-2; fr=1; }
  for(var s=0;s<ang.length;s++){
    /* 均布时 ang[s] 落在 2πs/m，Math.round(ang/dth) 正好 = NT·s/m + off ⇒ 精确落格；
       非均布时只能取最近格点（此时选择定则本就退化，格点误差不再重要）。 */
    var j0=((Math.round(ang[s]/dth)+off)%NT+NT)%NT;
    A.push({ c:[[i0,j0,1-fr],[i0+1,j0,fr]],
             w:kaOf(P.f0)*r[s], ph:s*dphi });
  }
  return A;
}"""
rep(old_src, new_src, 1, 'srcList')

# ---------- E. initGrid 末尾 ----------
rep("""  ox=$('cv1').getContext('2d'); oy=$('cv2').getContext('2d');
}""",
"""  ox=$('cv1').getContext('2d'); oy=$('cv2').getContext('2d');
  initRingCanvas();
  resDirty=true;                 /* 网格重建 ⇒ 共振器索引必须重算 */
}""", 1, 'initGrid')

# ---------- F. step 里挂共振器 ----------
rep("""  /* 源注入 */
  if(srcDirty){ srcs=srcList(); srcDirty=false; }""",
"""  /* ★ 外环被动共振器：先更新再让源注入叠上去 */
  if(resDirty) buildRes();
  stepRes();
  /* 源注入 */
  if(srcDirty){ srcs=srcList(); srcDirty=false; }""", 1, 'stepRes')

# ---------- G. loop ----------
rep("""  render();
  requestAnimationFrame(loop);
}""",
"""  render();
  drawLay();
  drawPin();
  requestAnimationFrame(loop);
}""", 1, 'loop')

# ---------- H. bind 末尾 ----------
rep("""  $('sGain').addEventListener('input',function(){ P.gain=parseFloat(this.value);
    $('vGain').textContent='×'+P.gain.toFixed(2); });""",
"""  $('sGain').addEventListener('input',function(){ P.gain=parseFloat(this.value);
    $('vGain').textContent='×'+P.gain.toFixed(2); });
  bindRings();""", 1, 'bind')

# ---------- I. 插入 frag JS ----------
rep("/* ---- 主循环 ---- */", frag('_ins/frag_rings_09b.js') + "\r\n/* ---- 主循环 ---- */", 1, 'fragJS')

# ---------- J. 选择定则：非均布 ⇒ 无严格禁戒 ----------
rep("""function qIndexOfDphi(){
  var step=360/P.m, qv=P.dphi/step;""",
"""function qIndexOfDphi(){
  /* ★ 角分布非均布 ⇒ 离散旋转对称被破坏 ⇒ 没有严格选择定则（所有模态都漏一点）。
     diatonic 一定非均布；custom 只有展开倍率 = 1 才等价于均布。 */
  if(P.inMode==='diatonic') return null;
  if(P.inMode==='custom' && Math.abs(P.inSpread-1)>1e-9) return null;
  var step=360/P.m, qv=P.dphi/step;""", 1, 'qIndex')

# ---------- K. m 滑条范围 ----------
rep('<label>源数 m <input type="range" id="sM" min="1" max="12" step="1" value="7">',
    '<label>内环管数 m <input type="range" id="sM" min="1" max="24" step="1" value="7">', 1, 'sM')

open(P, 'wb').write(s.encode('utf-8'))
print('bytes', orig, '->', len(s))
