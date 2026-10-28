# -*- coding: utf-8 -*-
"""
导出 expect_rl.json —— 供 JS 逐点对拍（目标误差 < 1e-9）

用法：python dump_expect.py
输出：_rl_web_dev/expect_rl.json
"""
import json, io, os, math
import ref

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'expect_rl.json')

CASES = [
    dict(n=20, d=0.77, shift=1.1, tilt=1.0, m=24),                       # nb 默认
    dict(n=3,  d=0.70, shift=-2.0, tilt=0.0, m=10),                      # n/d/shift 下界, tilt=0
    dict(n=40, d=0.99, shift=2.0, tilt=math.pi / 2, m=20),               # n 上界, tilt 上界, d 上界
    dict(n=12, d=0.85, shift=0.5, tilt=0.4, m=16),                       # 一般值
    dict(n=7,  d=0.90, shift=0.0, tilt=0.25, m=12),                      # shift=0
]


def main():
    cases = []
    tot = 0
    for idx, c in enumerate(CASES):
        n, d, shift, tilt, m = c['n'], c['d'], c['shift'], c['tilt'], c['m']
        A = ref.frame_pts(n)
        B = ref.hole_pts(n, d)
        qs = ref.disk_quads(n, d)
        red, yel = ref.scene_quads(n, d, shift, tilt, m)
        pts = ref.all_points(n, d, shift, tilt, m)
        sc, sr = ref.sphere_of(pts)
        mn, mx = ref.bbox(pts)
        cases.append(dict(
            id=idx, params=dict(n=n, d=d, shift=shift, tilt=tilt, m=m),
            holeCenter=list(ref.hole_center_radius(d)[0]),
            holeRadius=ref.hole_center_radius(d)[1],
            frame=[list(p) for p in A],
            hole=[list(p) for p in B],
            diskQuads=[[list(p) for p in q] for q in qs],
            red=[[list(p) for p in q] for q in red],
            yellow=[[list(p) for p in q] for q in yel],
            sphere=dict(c=list(sc), r=sr),
            bbox=dict(mn=list(mn), mx=list(mx)),
            counts=dict(diskQuads=len(qs), red=len(red), yellow=len(yel),
                        points=len(pts)),
        ))
        tot += len(red) + len(yel)
    doc = dict(
        meta=dict(source='（重点）圆环灯罩参数可变.nb', cases=len(cases),
                  totalQuads=tot,
                  note='红组 tilt=+tilt，黄组 tilt=-tilt；四边形 = 月牙的条带分解'),
        cases=cases,
    )
    s = json.dumps(doc, ensure_ascii=False)
    io.open(OUT, 'w', encoding='utf-8').write(s)
    print('WROTE %s  (%d cases, %d quads, %.1f KB)' %
          (OUT, len(cases), tot, len(s.encode('utf-8')) / 1024.0))
    for c in cases:
        p = c['params']
        print('  #%d n=%-3d d=%-4s shift=%-5s tilt=%-6.4f m=%-3d  quads=%d/%d  R=%.6f'
              % (c['id'], p['n'], p['d'], p['shift'], p['tilt'], p['m'],
                 c['counts']['red'], c['counts']['yellow'], c['sphere']['r']))


if __name__ == '__main__':
    main()
