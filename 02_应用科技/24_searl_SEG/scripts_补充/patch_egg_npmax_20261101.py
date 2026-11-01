# -*- coding: utf-8 -*-
"""patch_egg_npmax_20261101.py —— 蛋外鞘「粒子数 N」上限 64 → 1680（老师 2026-11-01 指定）

只改滑杆数字是不够的：`MAXP=12000` 是**每颗粒子**的存点上限，
N=1680 时 1680×12000×3×4B ≈ **242 MB** ⟹ 必卡死。所以五处一起改：

  ① `#sNP` 的 max 64 → 1680
  ② 手输夹回 [1,1680]（原 [1,64]）
  ③ `allocBuf` 里让单颗容量随 N 自适应（N≤64 时仍用 12000，旧行为逐位不变）
  ④ 等密标定抽样上限 128 颗（全 1680 颗 × 16 次评估要几分钟）
  ⑤ 面板文案写清代价
"""
import hashlib
import os
import sys

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                    'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

REPS = [
    # ① 上下限（老师 2026-11-01：下限 0、上限 1680）
    ('<input type="range" id="sNP" min="1" max="64" step="1" value="28">',
     '<input type="range" id="sNP" min="0" max="1680" step="1" value="28">'),

    # ② 手输夹回
    ("  var cl=Math.max(1,Math.min(64,Math.round(R.np)));",
     "  var cl=Math.max(0,Math.min(1680,Math.round(R.np)));"),

    # ⑤ 文案
    ("""        <div class="hint">下限放到 <b>1 颗</b>：只为看<b>单独一条丝</b>怎么走（此时没有「疏密」可言）。
          质量档只改这个数与 τ；<b>「⇅ 上下等密」需要 ≥6 颗</b>才能统计（它量的是上下两半的线密度）。</div>""",
     """        <div class="hint">范围 <b>0 ~ 1680</b>（1680 与本体 Ⅺ 的 1680 同数）。<b>0 = 一条丝都不画</b>（只剩外壳，
          用来看几何/剖面）；<b>1 = 只看单独一条丝</b>怎么走（此时没有「疏密」可言）。
          <b>「⇅ 上下等密」需要 ≥6 颗</b>才能统计，N 很大时只抽前 128 颗标定。<br>
          滑动是粗调（一格 ≈ 8 颗），要精确值就<b>双击右侧数字手输</b>。
          ⚠️ 总点数预算固定 15 万：<b>N 越大，每颗分到的点越少、丝越粗</b>（1680 颗时每颗仅约 90 点）。</div>"""),

    # ③ 单颗容量随 N 自适应
    ("""var MAXP=12000, PT_BUDGET=150000;""",
     """var MAXP_HI=12000, MAXP=MAXP_HI, PT_BUDGET=150000;"""),

    ("""function allocBuf(N){
  CX=[];CY=[];CZ=[];CN=[];CL=[];CVM=new Float32Array(N);CLA=new Float32Array(N);""",
     """function allocBuf(N){
  /* ★ 单颗容量随 N 自适应（2026-11-01：滑杆上限放到 1680）。
     固定 12000/颗 ⇒ N=1680 要 1680×12000×3×4B ≈ 242 MB，浏览器必卡死。
     分辨率真正的上限是 PT_BUDGET（总点数），单颗容量只是「防单条越界」⇒ 按 N 均分即可：
     下限 320（再低折线难看），N≤64 时仍取 12000 ⟹ 旧行为逐位不变。 */
  MAXP = (N<=64) ? MAXP_HI
       : Math.max(320, Math.min(MAXP_HI, Math.ceil(PT_BUDGET/Math.max(1,N)*2)+64));
  CX=[];CY=[];CZ=[];CN=[];CL=[];CVM=new Float32Array(N);CLA=new Float32Array(N);"""),

    # ④ 标定抽样上限
    ("""    arr.push([SYM_OM[i],symRatio(lam,R.np)]);   /* 必须用全部粒子：样本数不同会系统性偏移 */""",
     """    /* 抽样：N≤128 用全部（与画面同一样本）；N 更大时只取前 128 颗 ——
       全量 1680 颗 × 2 pass × 16 次评估要几分钟，而 128 对已经足够稳（噪声 ~1/√128）。
       注意：改抽样数会让密度比系统性偏移（实测 10 vs 12 颗差 0.07~0.1）⟹ 这个上限别随手改。 */
    arr.push([SYM_OM[i],symRatio(lam,Math.min(R.np,128))]);"""),

    ("""    +'<br>改了 rc / R / J / EPS 之后请再点一次按钮重标定（这张表是按标定那一刻的参数算的）。';""",
     """    +'<br>改了 rc / R / J / EPS（或粒子数）之后请再点一次按钮重标定（这张表是按标定那一刻的参数算的）。'
    +(R.np>128?'<br>N='+R.np+'：标定只抽<b>前 128 颗</b>（全量太慢），画面用全部 '+R.np+' 颗。':'');"""),
]


def main():
    dry = '--dry' in sys.argv
    b = open(PAGE, 'rb').read()
    t = b.decode('utf-8')
    print('原体量 %d B  LF %d  md5 %s' % (len(b), b.count(b'\n'), hashlib.md5(b).hexdigest()[:10]))
    if 'max="1680"' in t and 'MAXP_HI' in t:
        print('已改过，跳过')
        return 0
    for old, new in REPS:
        n = t.count(old)
        print('  锚点 %d  %s' % (n, old.strip().split('\n')[0][:56]))
        assert n == 1, '锚点数 != 1：%r' % old[:60]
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
    s = b2.decode('utf-8')
    print('新体量 %d B  LF %d  md5 %s'
          % (len(b2), b2.count(b'\n'), hashlib.md5(b2).hexdigest()[:10]))
    for k in ['max="1680"', 'MAXP_HI', 'Math.min(R.np,128)', 'Math.min(1680,Math.round']:
        print('  含 %-30s %d' % (k, s.count(k)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
