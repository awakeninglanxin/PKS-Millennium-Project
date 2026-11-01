# -*- coding: utf-8 -*-
"""patch_egg_np1_20261101.py —— 蛋外鞘「粒子数 N」滑杆下限 6 → 1（老师 2026-11-01 指定）

三处改动（全部幂等）：
  ① `#sNP` 的 `min="6"` → `min="1"`（滑杆真能拖到 1 颗）
  ② 该行加一条 hint：1 颗看单条丝、等密标定要 ≥6 颗
  ③ 手输越界夹回 + 等密标定加样本数闸门（N<4 时 symRatio 恒返回 1 ⟹ 整表塌成同一档）
"""
import hashlib
import os
import sys

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                    'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

REPS = [
    # ① 滑杆下限
    ('<input type="range" id="sNP" min="6" max="64" step="1" value="28">',
     '<input type="range" id="sNP" min="1" max="64" step="1" value="28">'),

    # ② hint（原来这一行没有提示）
    ('''        <div class="lab"><span>粒子数 N</span><span class="v" id="vNP">28</span></div>
        <input type="range" id="sNP" min="1" max="64" step="1" value="28">''',
     '''        <div class="lab"><span>粒子数 N</span><span class="v" id="vNP">28</span></div>
        <input type="range" id="sNP" min="1" max="64" step="1" value="28">
        <div class="hint">下限放到 <b>1 颗</b>：只为看<b>单独一条丝</b>怎么走（此时没有「疏密」可言）。
          质量档只改这个数与 τ；<b>「⇅ 上下等密」需要 ≥6 颗</b>才能统计（它量的是上下两半的线密度）。</div>'''),

    # ③ 手输越界夹回（双击右侧数值可手输，输入 0 会让画面全空、统计除零）
    ("""bind('sNP','vNP','np',function(x){return String(x|0)},function(){
  var g=mkGeo(lamNow,P.R);seedStates(R.np,g,seed);overEMA=-0.02;});""",
     """bind('sNP','vNP','np',function(x){return String(x|0)},function(){
  /* 双击数值可手输 ⟹ 可能得到 0 / 负数 / 小数 / >64；一律夹回 [1,64] 并回写滑块与标签，
     否则 N=0 会画成空屏（循环一次都不跑），统计里 np 还当分母。 */
  var cl=Math.max(1,Math.min(64,Math.round(R.np)));
  if(cl!==R.np){
    R.np=cl;
    var sq=document.getElementById('sNP'); if(sq)sq.value=String(cl);
    var vq=document.getElementById('vNP'); if(vq)vq.textContent=String(cl);
  }
  var g=mkGeo(lamNow,P.R);seedStates(R.np,g,seed);overEMA=-0.02;});"""),

    # ④ 等密标定闸门：样本太少时 nu<3||nd<3 ⟹ symRatio 恒 1 ⟹ 每个 λ 都返回第一档
    ("""function symStart(){
  if(symJob) return;""",
     """function symStart(){
  if(symJob) return;
  /* ★ 样本数闸门：symRatio 里若「每半非空格 <3」就直接 return 1（见函数开头），
     于是 4 档 Ω₀ 的比值全是 1 ⟹ 插值 (r0-1)*(r1-1)<=0 恒成立、f=0 ⟹ 整表塌成第一档 3.0。
     那不是「标定失败」而是「没数据」；N=1~3 时明确拒绝，别给出假表。 */
  if(R.np<4){
    symBtn('⇅ N 太小',false);
    var e1=document.getElementById('symInfo');
    if(e1) e1.innerHTML='粒子数 <b>N='+R.np+'</b> 太少：上下两半各需 ≥3 个非空网格才量得出密度比，'
      +'现在量不出来，硬标定只会得到一张假表。<br>请把 N 调回 <b>≥6</b>（建议 28）再点标定。';
    return;
  }"""),
]


def main():
    dry = '--dry' in sys.argv
    b = open(PAGE, 'rb').read()
    t = b.decode('utf-8')
    print('原体量 %d B  LF %d  CRLF %d  md5 %s'
          % (len(b), b.count(b'\n'), b.count(b'\r\n'), hashlib.md5(b).hexdigest()[:10]))
    print('已改过？', 'min="1" max="64"' in t and 'R.np<4' in t)
    for old, new in REPS:
        n = t.count(old)
        tag = old.strip().split('\n')[0][:56]
        print('  锚点 %d  %s' % (n, tag))
        assert n == 1, '锚点数 != 1：%r' % tag
        if old != new:
            t = t.replace(old, new)
    if dry:
        print('--dry：未写盘')
        return 0
    d = t.encode('utf-8')
    with open(PAGE, 'r+b') as f:
        f.seek(0)
        f.write(d)
        f.flush()
        f.truncate()
    b2 = open(PAGE, 'rb').read()
    print('新体量 %d B  LF %d  CRLF %d  md5 %s'
          % (len(b2), b2.count(b'\n'), b2.count(b'\r\n'), hashlib.md5(b2).hexdigest()[:10]))
    s = b2.decode('utf-8')
    for k in ['min="1" max="64"', 'R.np<4', 'Math.max(1,Math.min(64,Math.round(R.np)))',
              '下限放到']:
        print('  含 %-46s %d' % (k[:46], s.count(k)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
