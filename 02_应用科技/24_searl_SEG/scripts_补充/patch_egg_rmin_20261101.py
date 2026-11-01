# -*- coding: utf-8 -*-
"""patch_egg_rmin_20261101.py —— 外鞘半径 R 下限 0.5 → 0.05（老师 2026-11-01 指定）

两处：
  ① `#sR` 的 min 0.5 → 0.05（step 0.01 ⇒ 0.05~0.94 段有细粒度）
  ② **真 bug**：symRatio 里 `rmax=Math.max(0.5,P.R)` —— R<0.5 时统计网格被撑到 ±0.5，
     而几何只有 ±0.05，所有点挤在中央 1~2 格 ⟹ 「每半非空格 <3」⟹ 恒返回 1 ⟹ 等密表塌成同一档。
     改成 `Math.max(1e-9,P.R)`；R≥0.5 时数值与旧行为**完全相同**（旧上限就是 P.R）。
"""
import hashlib
import os
import sys

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                    'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

REPS = [
    ('<input type="range" id="sR" min="0.5" max="8" step="0.01" value="4">',
     '<input type="range" id="sR" min="0.05" max="8" step="0.01" value="4">'),

    # 滑杆下加一行提示（原来这行只有半径表）
    ("""        <input type="range" id="sR" min="0.05" max="8" step="0.01" value="4">
      </div>""",
     """        <input type="range" id="sR" min="0.05" max="8" step="0.01" value="4">
        <div class="hint">范围 <b>0.05 ~ 8</b>（默认 4）。<b>相似律锁定</b>时 R 只改画面大小：
          J×s、Ω₀×s<sup>3/2</sup>、RC/RJ/SIG/Δ<sub>tanh</sub>×s、EPSA×s²，s=R/4 ⇒ 形态自相似。<br>
          R 很小时（如 0.05，s=0.0125）轨迹在屏幕上的<b>像素密度不变</b>，但绝对尺度下的数值余量变小，
          λ=1 的对称性统计仍按几何归一化（网格随 R 缩放）。</div>
      </div>"""),

    # 真 bug：统计网格下限
    ("var zmin=g.ZLO,zmax=g.ZHI,spanZ=Math.max(1e-9,zmax-zmin),rmax=Math.max(0.5,P.R);",
     "var zmin=g.ZLO,zmax=g.ZHI,spanZ=Math.max(1e-9,zmax-zmin),rmax=Math.max(1e-9,P.R);"
     "   /* 旧写 Math.max(0.5,P.R)：R<0.5 时网格比几何大 10 倍 ⟹ 点全挤中央、恒返回 1 */"),
]


def main():
    dry = '--dry' in sys.argv
    b = open(PAGE, 'rb').read()
    t = b.decode('utf-8')
    print('原体量 %d B  LF %d  md5 %s' % (len(b), b.count(b'\n'), hashlib.md5(b).hexdigest()[:10]))
    if 'id="sR" min="0.05"' in t and 'Math.max(1e-9,P.R)' in t:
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
    for k in ['id="sR" min="0.05"', 'Math.max(1e-9,P.R)', '范围 <b>0.05 ~ 8</b>']:
        print('  含 %-26s %d' % (k, s.count(k)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
