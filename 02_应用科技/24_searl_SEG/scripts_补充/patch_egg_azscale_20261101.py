# -*- coding: utf-8 -*-
"""patch_egg_azscale_20261101.py —— 修「初始 z 偏移没乘相似因子」的缩放 bug

背景（2026-11-01，为了把 R 下限放到 0.05 才暴露出来）：
    seedStates 里三处初值只有两处乘了 sc=R/4：
     `rho0 = 0.06*sc + rnd()*0.80*rhoe0`   ← 已乘（注释还专门说明过）
     `ph0  = rnd()*2π`                      ← 无量纲，不该乘
     `az0  = 0.01 + rnd()*0.05`             ← **绝对长度，没乘** ❌
   az0 是 z 方向的初始偏移（长度量）。R=0.05 时 az0/ρ ≈ 0.2~1.2，
   R=4 时只有 0.0025~0.015 ⟹ 两档根本不是同一个初始条件：
   实测同一颗粒子 R=4 起点 (ρ/R, z/R)=(0.16615, 0.00346)，R=0.05 却是 (0.16615, **0.2767**)；
   存点数 1268 → 52（少了 24 倍），画面里每段屏幕步长 2.85 px → 45.8 px（折线）。
   修法：`az0=(0.01+rnd()*0.05)*sc`。R=4 时 sc=1 ⟹ 默认行为**逐位不变**（随机数调用次数也没变）。
"""
import hashlib
import os
import sys

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                    'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

OLD = "    var az0=0.01+rnd()*0.05;"
NEW = """    /* ★ 必须 ×sc：az0 是**长度**（z 方向初始偏移）。漏乘时 R≠4 的初始条件不再相似：
       R=0.05 下 az0/ρ ≈ 0.2~1.2（R=4 只有 0.003~0.015）⟹ 轨迹完全换了一条，
       存点数 1268→52、屏幕步长 2.9px→45.8px（实测 2026-11-01）。 */
    var az0=(0.01+rnd()*0.05)*sc;"""


def main():
    dry = '--dry' in sys.argv
    b = open(PAGE, 'rb').read()
    t = b.decode('utf-8')
    print('原体量 %d B  LF %d  md5 %s' % (len(b), b.count(b'\n'), hashlib.md5(b).hexdigest()[:10]))
    if 'var az0=(0.01+rnd()*0.05)*sc;' in t:
        print('已改过，跳过')
        return 0
    n = t.count(OLD)
    print('  锚点 %d  %s' % (n, OLD.strip()))
    assert n == 1
    t = t.replace(OLD, NEW)
    if dry:
        print('--dry：未写盘')
        return 0
    d = t.encode('utf-8')
    with open(PAGE, 'r+b') as f:
        f.seek(0); f.write(d); f.flush(); f.truncate()
    b2 = open(PAGE, 'rb').read()
    print('新体量 %d B  LF %d  md5 %s'
          % (len(b2), b2.count(b'\n'), hashlib.md5(b2).hexdigest()[:10]))
    print('  含 az0*sc：', 'var az0=(0.01+rnd()*0.05)*sc;' in b2.decode('utf-8'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
