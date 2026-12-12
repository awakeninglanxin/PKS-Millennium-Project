# -*- coding: utf-8 -*-
"""补丁142（师示 2026-12-11 19:16/19:21）：对转误停 + 红圈跑出盘面的根因修复。
根因1（CDP 实证）：turnGapNow 用 (A−need)·R − 2·amp·R 近似，arm=9 真值 0.86mm 安全却报 −5.19mm
      ⇒ 每帧误判相碰、对转自动停止。
根因2（师示截图）：红圈用 r=0.92(老档归一化半径) + zUpD(老档高度)，超出蛋形盘面；
      且相碰扫描 phaseSweep 扫 r∈[r0,1] 包含了 t>π/2 的卷边，老师明确不要那段。
修法（A3 同源）：相碰判据改用 egg87Read().gap.min —— 那是【0~π/2+δ 段】同弧位上下盘真实最小缝(mm)，
      与 2D/3D/读数同源、随 arm 稳定(实测 0.093~0.102mm)。红圈标在该最小缝点的真实母线世界坐标上，
      不再用老档 r=0.92/zUpD。arm=0~12 缝都 >0.02 ⇒ 对转不再误停；真相碰(缝≤0.02)仍停并标红圈。
幂等：以 '补丁142' 判重。
"""
import io

P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(P, encoding='utf-8').read()

if '补丁142' in s:
    print('SKIP: 补丁142 已存在')
else:
    def rep(old, new, tag):
        global s
        c = s.count(old)
        assert c == 1, (tag, c)
        s = s.replace(old, new)
        print('  rep', tag, 'ok')

    # ① turnGapNow：改用 egg87Read 弧段(0~π/2+δ)同弧位最小缝真值
    rep('''function turnGapNow(ph){
  /* 默认 EQQ_ARM=0：两盘是绕 Y 轴的严格旋转面，转 ph 不改变几何，
     所以裕度只由静态 a−need 决定；有螺旋臂时才扣掉周向起伏的最坏值。 */
  var margin = (EQQ_A - window.eggNeedNow()) * (P.Dmm/2);
  if (EQQ_ARM > 0) margin -= 2*profAmpR(0.6)*(P.Dmm/2);
  return margin;
}''',
        '''function turnGapNow(ph){
  /* 补丁142：改用 egg87Read().gap.min —— 【0~π/2+δ 段】同弧位上下盘真实最小缝(mm)，
     与 2D/3D/读数同源。旧式 (A−need)·R−2·amp·R 与真值脱节(arm=9 真值0.86却报−5.19)
     ⇒ 每帧误判相碰、对转自动停止。该缝与当前相位 ph 无关(同弧位配对)，读缓存即可。 */
  try { return egg87Read().gap.min; } catch (e){ return NaN; }
}''',
        'p142-gap')

    # ② 红圈：标在 egg87Read 最小缝点的真实母线世界坐标（不再用老档 r=0.92/zUpD）
    rep('''    var r = 0.92, th = ph;                       /* 与场景同一口径：r∈[0,1]，y=zUpD */
    _hitMark.position.set(r*Math.cos(th), zUpD(r, th), r*Math.sin(th));''',
        '''    /* 补丁142：红圈标在【0~π/2+δ 段】最小缝点的真实母线世界坐标上。
       旧版 r=0.92/zUpD 是老档旋转面口径，超出蛋形盘面(老师截图红圈飘在外)。 */
    var bus = egg86Bus(), g = egg87Read().gap, idx = Math.round(g.minAt*(bus.d.length-1));
    idx = Math.max(0, Math.min(bus.d.length-1, idx));
    var dpt = bus.d[idx], upt = bus.u[Math.min(idx, bus.u.length-1)];
    var rr = (dpt && dpt[0] > 1e-6) ? dpt[0] : (upt ? upt[0] : 0.6);
    var yy = dpt && upt ? P.zex*(dpt[1] + upt[1])/2 : (dpt ? P.zex*dpt[1] : 0);
    var th = ph;
    _hitMark.position.set(rr*Math.cos(th), yy, rr*Math.sin(th));''',
        'p142-mark')

    # ③ 末尾标记
    marker = '# ===== 补丁136（师示 2026-12-11 15:05'
    note = ('# ===== 补丁142（师示 2026-12-11 19:16/19:21）：对转误停 + 红圈出盘的修复 =====\n'
            '# 相碰判据 = egg87Read().gap.min（0~π/2+δ 段同弧位真实最小缝），不再用失真的 A−need−2amp。\n'
            '# 红圈标在该最小缝点的真实母线世界坐标，不再用老档 r=0.92/zUpD。\n'
            '# ===== 补丁142 end =====\n')
    assert s.count(marker) == 1, ('marker', s.count(marker))
    s = s.replace(marker, note + marker)

    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('OK: 补丁142 应用完成')
