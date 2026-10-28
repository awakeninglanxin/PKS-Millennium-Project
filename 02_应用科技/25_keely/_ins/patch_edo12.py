# -*- coding: utf-8 -*-
"""09 号页：图 3b 调律组「谐波 1:2:…:7」→「12 平均律（白键）」
   替换成一个 12-EDO 的对照反例档（钢琴白键 C D E F G A B）。
   锚点全部断言 count==1，CRLF 安全。"""
import io

P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/25_keely/09_Dynasphere振动几何_康普顿波长与超导交互详解.html'
NL = '\r\n'
s = io.open(P, encoding='utf-8', newline='').read()

def rep(tag, a, b):
    global s
    a = a.replace('\n', NL); b = b.replace('\n', NL)
    n = s.count(a)
    assert n == 1, '[%s] 锚点命中 %d 次' % (tag, n)
    s = s.replace(a, b, 1)
    print('  ✓ %-34s Δ%+d' % (tag, len(b) - len(a)))

# ---------- ① 按钮：谐波 → 12 平均律（白键） ----------
rep('按钮 bTuneHarm → bTune12edo',
"""      <button id="bTuneHarm" title="Keely 第 4 条定律：以基频的谐波比振动">谐波 1:2:…:7</button>""",
"""      <button id="bTune12edo" title="12 平均律的钢琴白键七音 C D E F G A B（半音数 0 2 4 5 7 9 11，比值 2^(s/12)）⇒ 本页的对照反例：除 C 外全是无理数，闭合残差必然非零">12 平均律（白键）</button>""")

# ---------- ② 正文补充说明 ----------
rep('正文补 12 平均律对照说明',
"""    <br>⚠ 若你把某管改成<b>十二平均律</b>的频率（如 261.63），该管就引入无理音程 ⇒ 闭合残差必然非零，
    读数会显式标成「近似闭合」。<b>Keely 原文方案下永远是精确闭合。</b>""",
"""    <br>⚠ 若你把某管改成<b>十二平均律</b>的频率（如 261.63），该管就引入无理音程 ⇒ 闭合残差必然非零，
    读数会显式标成「近似闭合」。<b>Keely 原文方案下永远是精确闭合。</b>
    <br><b>浮窗「调律」组里有「12 平均律（白键）」一键对照档</b>：七个音 = 钢琴白键
    <b>C D E F G A B</b>（半音数 0 2 4 5 7 9 11，比值 2<sup>s/12</sup>）。
    切换后读数立刻显示「闭合残差非零」——同一张图上可直接对比
    <b>2:3:5 纯律（残差 0）</b>与<b>12 平均律（残差非零）</b>的差别。""")

# ---------- ③ 图 3b 标题（基音不再固定为 B♭） ----------
rep('图 3b 标题',
"""  <div class="vt">图 3b · 七音的 pintograph 音迹图（每个振子 = 一个音，以 B♭ 为基音）</div>""",
"""  <div class="vt">图 3b · 七音的 pintograph 音迹图（每个振子 = 一个音；调律可切：原文 B♭ 和弦 / 纯律七音 / 12 平均律）</div>""")

# ---------- ④ JS：EDO12 定义 + bestFrac + resetPeriod 扩展 ----------
rep('新增 EDO12 + bestFrac + resetPeriod 扩展',
"""/* 每管最小整数复位周期：分数 r = p/q 时，周期 = q/gcd(p,q)。
   ★ 注意：十二平均律的音程（如 B♭ = 2^(−1/12)）是【无理数】，不存在精确整数周期。
     这里用 576 = 2^6·3^2 做整数化，会得到近似周期（如 18）⇒ 闭合存在残差。
     故 isRational() 用来判断「真闭合」还是「近似闭合」，页面上分别标注。 */
function resetPeriod(r){
  /* 纯律比（2^n·3^m·5^p）都是可约分数 ⇒ 精确求最小整数复位周期。
     若判定为无理数（不应出现在 Keely 方案里），退回 1 并由 isRational() 标红。 */
  if(!isFinite(r)||r<=0)return 1;
  var f=toFrac(r);
  return f? f.d/gcd(f.n,f.d) : 1;
}""",
"""/* ---- 12 平均律 · 钢琴白键七音（本页的「对照反例」档）----
   半音数 0 2 4 5 7 9 11 ⇒ C D E F G A B，相对 f₀(=C) 的比值 = 2^(s/12)。
   ★ 除 C 外全是无理数 ⇒ 不存在精确整数复位周期，闭合残差【必然】非零。
     这正是 §3 那条结论的活体对照 —— Keely 原文方案（2:3:5 纯律）永远精确闭合。 */
var EDO12={
  semi:[0,2,4,5,7,9,11],
  names:['C','D','E','F','G','A','B'],
  ratio:function(k){ return Math.pow(2,EDO12.semi[k]/12); }
};
/* 连分数最佳有理逼近（分母 ≤ maxDen）。★ 只在【已知无理】时用来挑显示窗口 ——
   与 toFrac 分工不重叠：toFrac 判「是否精确有理」（容差 1e-12），
   bestFrac 取"最像"的小分母分数（如 2^(2/12)→9/8、2^(1/3)→5/4、2^(11/12)→15/8）。
   取 maxDen=8（一个八度内音程的分母不超过 8）⇒ 12 平均律七音的窗口正好回到 lcm = 24，
   与纯律七音同尺度，两者可逐点对照。 */
function bestFrac(r,maxDen){
  maxDen=maxDen||8;
  if(!isFinite(r)||r<=0)return null;
  var x=r,p0=0,q0=1,p1=1,q1=0,pn=p1,qn=q1;
  for(var it=0;it<40;it++){
    var a=Math.floor(x);
    var p2=a*p1+p0, q2=a*q1+q0;
    if(q2>maxDen)break;
    p0=p1;q0=q1;p1=p2;q1=q2;pn=p2;qn=q2;
    var fr=x-a;
    if(fr<1e-13)break;
    x=1/fr;
  }
  return qn>0?{n:pn,d:qn}:null;
}
/* 每管最小整数复位周期：分数 r = p/q 时，周期 = q/gcd(p,q)。
   ★ 有理比 ⇒ 精确求最小整数复位周期；
     无理比（十二平均律的 2^(s/12)）⇒ 不存在精确整数周期，退回 bestFrac 的【近似窗口】——
     它只决定画多长，不参与闭合判定（闭合与否由 isRational() 独立判定，页面上分别标注）。 */
function resetPeriod(r){
  if(!isFinite(r)||r<=0)return 1;
  var f=toFrac(r);
  if(f)return f.d/gcd(f.n,f.d);
  var g=bestFrac(r,8);
  return g? g.d/gcd(g.n,g.d) : 1;
}""")

# ---------- ⑤ JS：applyTune 分支 ----------
rep('applyTune: harm → edo12',
"""  }else if(mode==='harm'){
    /* 谐波系列 1:2:3:4:5:6:7（Keely 第 4 条定律「以基频的谐波比振动」） */
    for(var k3=0;k3<7;k3++){ PIN7[k3].r=(k3+1); PIN7[k3].n=(k3+1)+'×'; }
  }""",
"""  }else if(mode==='edo12'){
    /* ★ 12 平均律的钢琴白键七音 C D E F G A B（半音数 0 2 4 5 7 9 11）。
       比值 = 2^(s/12)，除 C 外全是【无理数】⇒ 无精确公共周期、闭合残差必然非零。
       这是本页的对照反例档：与「原文 B♭ 和弦」「纯律七音」逐点比，
       可直接看见 2:3:5 纯律（精确闭合）与 12 平均律（只能近似闭合）的差别。 */
    for(var k5=0;k5<7;k5++){
      PIN7[k5].r=EDO12.ratio(k5);
      PIN7[k5].n=EDO12.names[k5];
    }
  }""")

# ---------- ⑥ JS：tuneBtns ----------
rep("tuneBtns 键名",
"""  var tuneBtns={bTuneKeely:'keely',bTunePure:'keely7',bTuneHarm:'harm'};""",
"""  var tuneBtns={bTuneKeely:'keely',bTunePure:'keely7',bTune12edo:'edo12'};""")

# ---------- ⑦ JS：bScToPinto 里的按钮清除列表 ----------
rep("bScToPinto 按钮列表",
"""    ['bTuneKeely','bTunePure','bTuneHarm'].forEach(function(id){""",
"""    ['bTuneKeely','bTunePure','bTune12edo'].forEach(function(id){""")

# ---------- ⑧ JS：p1x / p2x 读数文案 ----------
rep('p1x / p2x 文案',
"""    $('p1x').textContent='= '+(T/PIN.f0*1000).toFixed(2)+' ms'+
      (allRat?'（各音复位周期的最小公倍数 ⇒ 精确闭合）'
             :'（含无理音程 '+irrList.join('、')+'：十二平均律是无理数，不存在精确整数周期 ⇒ 只能近似闭合）');
    $('p2').textContent=closeErr.toExponential(2);
    $('p2x').textContent=allRat
      ? '闭合残差：纯律比可公度 ⇒ 理论为 0'
      : '闭合残差非零 = 无理音程的必然结果（不是 bug）；想精确闭合请用纯律/谐波调律';""",
"""    $('p1x').textContent='= '+(T/PIN.f0*1000).toFixed(2)+' ms'+
      (allRat?'（各音复位周期的最小公倍数 ⇒ 精确闭合）'
             :'（含无理音程 '+irrList.join('、')+'：2^(s/12) 是无理数 ⇒ 不存在精确公共周期，'+
              '上面的 T 只是按【最佳有理逼近】取的显示窗口）');
    $('p2').textContent=closeErr.toExponential(2);
    $('p2x').textContent=allRat
      ? '闭合残差：2:3:5 纯律比可公度 ⇒ 理论为 0（逐点精确）'
      : '闭合残差非零 = 无理音程的必然结果（不是 bug）；想精确闭合请切回「原文 B♭ 和弦」或「纯律七音」';""")

# ---------- ⑨ JS：频率表给无理比标 ≈ ----------
rep('频率表无理比标 ≈',
"""      '<div class="rt">×'+ratio.toFixed(4)+'</div></div>';""",
"""      '<div class="rt">×'+ratio.toFixed(4)+
        (isRational(ratio)?'':'<span title="无理比：不存在精确整数周期 ⇒ 只能近似闭合" style="color:#b4531f">≈</span>')+
        '</div></div>';""")

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('patch written, codepoints =', len(s))
