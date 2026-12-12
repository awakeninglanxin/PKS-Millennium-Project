# -*- coding: utf-8 -*-
"""补丁141（师示 2026-12-11 19:06）：强制「剖面蓝线」随螺旋臂数变化。
老师选『强制剖面蓝线随臂数变』。根因：臂数注入相位 = -EQQ_ARM*θ，θ=0 恒 0，
故 θ=0 剖面（子午小窗蓝线/剖面浮窗）数学上不动。
修法（A3 全链同源）：定义 armPhase0() = -EQQ_ARM*π/6（每臂 30°，仅 sin 外盘 tri=false），
把它加到三处 sin 外盘相位：eggPt(2D/寻优/包住判据) + skel(剖面表) + buildSheet(3D 曲面的
θ=0 母线 _ph)；并把 EQQ_ARM 加进 egg86Bus/egg87Read 两个缓存 key。
arm=0 时 armPhase0=0 ⇒ 完全不动现有默认/快照，不推翻已调对项。
幂等：以 '补丁141' 标记判重。
"""
import io

P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(P, encoding='utf-8').read()

if '补丁141' in s:
    print('SKIP: 补丁141 已存在')
else:
    def rep(old, new, tag):
        global s
        c = s.count(old)
        assert c == 1, (tag, c)
        s = s.replace(old, new)
        print('  rep', tag, 'ok')

    # ① 定义 armPhase0：紧跟 EQQ_SHIFT 变量（唯一锚点）
    rep('var EQQ_SHIFT = 0;   /* 补丁122',
        "/* 补丁141：臂数代表相位 —— θ=0 剖面蓝线随臂数变的注入量。\\n"
        "   螺旋真注入 = -EQQ_ARM*θ（θ=0 恒 0，剖面不动）；这里额外给 θ=0 一个 -EQQ_ARM*π/6\\n"
        "   （每臂 30°）的代表相位，只作用于 sin 外盘 tri=false。eggPt/skel/buildSheet 三处同源，\\n"
        "   2D 大轮廓、剖面蓝线、3D 曲面一起随臂数变。arm=0 ⇒ 0，不动默认与快照。 */\\n"
        "function armPhase0(){ return -(EQQ_ARM || 0) * Math.PI / 6; }\\n"
        "var EQQ_SHIFT = 0;   /* 补丁122",
        'p141-var')

    # ② eggPt：_argS 加 armPhase0（p122 生成的源码字符串）
    rep("'  var _argS = arg + (tri ? 0 : EQQ_SHIFT*Math.PI/180);\\n'",
        "'  var _argS = arg + (tri ? 0 : EQQ_SHIFT*Math.PI/180 + armPhase0());\\n'",
        'p141-eggpt')

    # ③ skel：_vArg 加 armPhase0（p135 生成的源码字符串）
    rep('"      var _vArg = c*Math.PI*v + (tri ? 0 : EQQ_SHIFT*Math.PI/180);\\n"',
        '"      var _vArg = c*Math.PI*v + (tri ? 0 : EQQ_SHIFT*Math.PI/180 + armPhase0());\\n"',
        'p141-skel')

    # ④ buildSheet：θ=0 母线相位 _ph 叠加 armPhase0（补丁110 的原始字符串）
    rep('var _ph = -_earm * thv[j];',
        'var _ph = -_earm * thv[j] + (_up ? 0 : armPhase0());  /* 补丁141：下盘 sin 外盘 θ=0 也随臂数变 */',
        'p141-buildsheet')

    # ⑤ 两个缓存 key 加 EQQ_ARM
    rep('var key = [EQQ_BT, EQQ_BS, EQQ_KT, EQQ_KS, EGG_C, EQQ_A, EQQ_D, EQQ_SHIFT].join',
        'var key = [EQQ_BT, EQQ_BS, EQQ_KT, EQQ_KS, EGG_C, EQQ_A, EQQ_D, EQQ_SHIFT, EQQ_ARM].join',
        'p141-key1')
    rep('var key = [EQQ_BT,EQQ_BS,EQQ_KT,EQQ_KS,EGG_C,EQQ_A,EQQ_D,P.Dmm,EQQ_SHIFT].join',
        'var key = [EQQ_BT,EQQ_BS,EQQ_KT,EQQ_KS,EGG_C,EQQ_A,EQQ_D,P.Dmm,EQQ_SHIFT,EQQ_ARM].join',
        'p141-key2')

    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('OK: 补丁141 应用完成')
