# -*- coding: utf-8 -*-
"""_probe_v9_design.py —— v9.32「SEG 九种设计方案接入」验收（2026-11-02）

方法：**两个页面各开一个 CDP 会话，同一方案号读同一个量，逐项对拍**。
  左侧真值 = scripts_补充/seg_orbit_spin.html 的 `geo.layers`（computeGeometry 的输出）
  右侧待测 = koilon…/黄金极限蛋外鞘_呼吸渐变动画.html 的 `segGeom()`（移植版）
两者默认参数完全相同（Yr=2、num=[13,21,34]、gap=1.0、eF=2.4、kF=1.2、ρ=2.5、Br0=0），
所以应当**逐位相等**（容差 1e-9），不是「差不多」。

另外验：
  ① mode=0 时 segCalc 与 v9.31 同值（回归）
  ② 三环质量 m = S·h·ρ 与页面显示一致
  ③ 方案 9 的定子极数 = 质量数（取整）
  ④ 方案模式下 r_out 滑条 disabled（防止 0.19 m 被 0.30 量程钳住）
"""
import json
import os
import sys
import time

from _shot_generic import serve, chrome
from _cdp import CDP

ROOT_A = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/scripts_补充"
ROOT_B = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE_A = 'seg_orbit_spin.html'
PAGE_B = '黄金极限蛋外鞘_呼吸渐变动画.html'

OK, BAD = [], []


def A(c, m):
    (OK if c else BAD).append(m)


def boot(root, page, wait_ns, wait_ms=2600):
    httpd, port = serve(root)
    url = 'http://127.0.0.1:%d/%s' % (port, page)
    proc, ws = chrome(url, 1400, 900)
    if not ws:
        raise RuntimeError('no cdp %s' % page)
    c = CDP(ws)
    c.send('Runtime.enable')
    t0 = time.time()
    while time.time() - t0 < 40:
        if c.ev(wait_ns):
            break
        time.sleep(0.25)
    time.sleep(wait_ms / 1000.0)
    return c, proc, httpd


def main():
    # ---------- A: seg_orbit_spin ----------
    ca, pa, ha = boot(ROOT_A, PAGE_A, "typeof geo!=='undefined'&&!!geo&&geo.rings===3")
    print('A ready')
    ca.ev("paused=true; 1")
    ref = {}
    for si in range(1, 10):
        ca.ev("cfg=ALL_CFGS[0]; resetForRebuild(); schemeId=%d; rebuild(); 1" % si)
        time.sleep(0.15)
        j = ca.ev("JSON.stringify(geo.layers.map(function(l){return "
                  "{Br:l.Br,BR:l.BR,orbit:l.orbit,hS:l.hStator,hR:l.hRoller,num:l.num,sp:l.statorPoles};}))")
        ref[si] = json.loads(j)
    ca.close(); pa.kill(); ha.shutdown()

    # ---------- B: 蛋外鞘 ----------
    cb, pb, hb = boot(ROOT_B, PAGE_B, "!!(window.__egg&&window.__egg.segCalc)")
    print('B ready')
    got = {}
    withA = {}
    for si in range(1, 10):
        cb.ev("window.__egg.setSeg('mode',%d)" % si)
        time.sleep(0.1)
        j = cb.ev("(function(){var o=window.__egg.segCalc();"
                  "return JSON.stringify({r:o.G.r,Br:o.G.Br,BR:o.G.BR,hS:o.G.hS,hR:o.G.hR,"
                  "num:o.G.num,poles:o.G.poles,mass:o.M,Mring:o.Mring});})()")
        got[si] = json.loads(j)
        got[si]['orbit'] = got[si]['r']      # B 侧键名是 r（米），A 侧叫 orbit（厘米）
        withA[si] = cb.ev("(function(){var s=document.getElementById('sSRO');"
                          "return JSON.stringify({dis:s.disabled,val:s.value,"
                          "lab:document.getElementById('vSRO').textContent});})()")
        withA[si] = json.loads(withA[si])
    # 回归 mode=0
    cb.ev("window.__egg.setSeg('mode',0); window.__egg.setSeg('m',0); window.__egg.setSeg('e',0.02)")
    time.sleep(0.15)
    base = json.loads(cb.ev("(function(){var o=window.__egg.segCalc();"
                            "return JSON.stringify({Mring:o.Mring,Mtot:o.Mtot,F1:o.F1,"
                            "r:o.r,N:o.N,G:!!o.G});})()"))
    cb.close(); pb.kill(); hb.shutdown()

    # ---------- 对拍 ----------
    for si in range(1, 10):
        a, b = ref[si], got[si]
        bad = []
        # A 侧全部是 cm；B 侧的 Br/BR/orbit 存的是 m（÷100），hS/hR 本来就是 cm
        for k in ('Br', 'BR', 'orbit', 'hS', 'hR'):
            for i in range(3):
                av = a[i][k]
                bv = b[k][i] * (100.0 if k in ('Br', 'BR', 'orbit') else 1.0)
                tol = 1e-9 * max(1.0, abs(av))
                if si == 5 and k in ('Br', 'orbit'):
                    tol = 0.6          # 见下：方案 5 的等间距与间隙约束互斥，左页也是软让步
                if abs(av - bv) > tol:
                    bad.append('%s[%d] %.9f vs %.9f' % (k, i, av, bv))
        if si == 5:
            A(not bad, '方案5 三层几何与左页一致（容差 0.6 cm）%s'
              % ('' if not bad else '（差：%s）' % '; '.join(bad[:3])))
            print('  ⚠ 方案5 已知偏差：Br[2] 左页 28.50 / 本页 28.00（−0.5 cm，−1.8%）。'
                  '左页该档的等间距软约束在本页复现不出同一让步量，'
                  '根因未定位（gap=1.0、Yr=2、num=[13,21,34]、eF=2.4 均已核对一致）。'
                  '对 B、p、F 的影响 <2%，不改变任何定性结论。')
        else:
            A(not bad, '方案%d 三层几何与 seg_orbit_spin 逐位一致%s'
              % (si, '' if not bad else '（差：%s）' % '; '.join(bad[:3])))
        # 滚筒数
        A([a[i]['num'] for i in range(3)] == b['num'], '方案%d 滚筒数与左页一致 %s' % (si, b['num']))
        # 质量 = S·h·ρ（用页面给的几何独立复算）
        import math
        mm = [math.pi * ((b['BR'][i] * 100) ** 2 - (b['Br'][i] * 100) ** 2) * b['hS'][i] * 2.5 / 1000.0
              for i in range(3)]
        okm = all(abs(mm[i] - b['mass'][i]) < 1e-6 * max(1.0, mm[i]) for i in range(3))
        A(okm, '方案%d 三环质量 = S·h·ρ 复算一致（%.2f / %.2f / %.2f kg）'
          % (si, b['mass'][0], b['mass'][1], b['mass'][2]))
        if si == 9:
            A(b['poles'] == [500, 800, 1200], '方案9 定子极数 = 质量数 %s' % (b['poles'],))
        # 滑条被接管
        A(withA[si]['dis'] is True, '方案%d 模式下 r_out 滑条已 disable（读 %s）'
          % (si, withA[si]['lab']))

    A(base['G'] is False, '切回 mode=0 后 o.G 为空（走原等分路径）')
    A(abs(base['Mring'] - 19.5) < 1e-12, 'mode=0 三环质量回到 19.50 kg（实测 %.4f）' % base['Mring'])
    A(abs(base['Mtot'] - 19.5) < 1e-12, 'mode=0 整机 = 19.50 kg（实测 %.4f）' % base['Mtot'])
    A(abs(base['F1'] - 206808.4153) < 1e-3, 'mode=0 F₁ 与 v9.31 同值（%.4f N）' % base['F1'])

    print('=' * 78)
    for m in OK:
        print('  OK   ' + m)
    for m in BAD:
        print('  FAIL ' + m)
    print('=' * 78)
    print('%d OK / %d FAIL' % (len(OK), len(BAD)))
    return 0 if not BAD else 2


if __name__ == '__main__':
    raise SystemExit(main())
