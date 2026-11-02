# -*- coding: utf-8 -*-
"""v9.41：按老师 2026-11-02 21:44 的四条纠错改 SEG 的物理口径。

① 「铜线 796 kg」错：SEG 自持靠永磁（滚筒+定子环），不要励磁线圈。
   铜只在三处：滚筒铜 / 定子环铜 / 拾取发电线圈。⟹ ④ 段整段重写。
② 「F₁ = p·S」不是推力 ⟹ 改叫「磁压载荷」。
③ Tc=4 K 才是 SEG 运行的最低温度（再低就「起飞」），加负载会降温。
   92 K 是 YBCO 材料上限、不是工作温度。⟹ ⑤ 段整段重写。
④ 旧的励磁/92K 字段**保留在返回对象里**（segB 探针继续对拍那段数学没退化），
   但页面不再显示 —— 它们不代表 SEG 的口径。

用法：python _patch_v941_physics.py [--dry]
"""
import hashlib
import sys

PAGE = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html'
DRY = '--dry' in sys.argv

_raw0 = open(PAGE, 'rb').read()
n0 = len(_raw0)                      # 字节数（不是字符数！中文 UTF-8 一字 3 字节）
md0 = hashlib.md5(_raw0).hexdigest()[:10]
s = _raw0.decode('utf-8')
done = []

# ---------------------------------------------------------------- 1) SEGK 补常量
old = ("var SEGK={RJET:0.1923,IDOC:4.6e5,TURN:200,LEN:0.30,WIRE:0.010,RHOCU:1.68e-8,\n"
       "          TC:92.0,TAMB:300.0,QLEAK:50.0,MS:[4.25,4.50,10.75],NS:[12,22,32],G0:9.80665};")
assert s.count(old) == 1, 'SEGK %d' % s.count(old)
new = ("var SEGK={RJET:0.1923,IDOC:4.6e5,TURN:200,LEN:0.30,WIRE:0.010,RHOCU:1.68e-8,\n"
       "          TC:92.0,TAMB:300.0,QLEAK:50.0,MS:[4.25,4.50,10.75],NS:[12,22,32],G0:9.80665,\n"
       "          /* v9.41（老师 2026-11-02 21:44）：SEG 是永磁自持，无励磁线圈。\n"
       "             TOP = 运行温度（液氦常压，再低就「起飞」）；TC 只是 YBCO 材料上限。\n"
       "             MAG_RHO = NdFeB 密度 g/cm³；LIQ = 4 K 制冷机「每瓦冷量要多少瓦电功」实测区间。 */\n"
       "          TOP:4.0,MAG_RHO:7.5,LIQ:[300,1000]};")
s = s.replace(old, new, 1); done.append('SEGK +TOP/+MAG_RHO/+LIQ')

# ---------------------------------------------------------------- 2) segCalc 注释 + 磁体质量
old = ("  /* 线圈：安匝 N·I = B₀L/μ₀ 是硬指标（与绕几匝无关） */\n"
       "  o.NI=SEG.B0*K.LEN/MU0;")
assert s.count(old) == 1, 'NI %d' % s.count(old)
new = ("  /* ── ⚠ 下面 10 行是「励磁线圈」口径，**对 SEG 不适用**（v9.41，老师 2026-11-02 21:44）──\n"
       "     SEG 自持靠**永磁**（滚筒 + 定子环），正常运行不需要励磁电流、没有励磁焦耳热。\n"
       "     铜只出现在三处：① 滚筒表面的铜 ② 定子环上的铜 ③ 拾取（发电）线圈的铜线。\n"
       "     🔴 这些字段**保留在返回对象里**只为 segB 探针继续对拍「这段数学没退化」，\n"
       "        页面已不再显示 —— 曾经据此报出「I=2.4 kA / 焦耳热 1.4 MW / 铜线 796 kg」，\n"
       "        那是把 SEG 当成一只大螺线管算的，与 SEG 无关。 */\n"
       "  o.NI=SEG.B0*K.LEN/MU0;")
s = s.replace(old, new, 1); done.append('segCalc 励磁段注释')

old = ("  o.J=o.I/o.Aw/1e6;                            /* A/mm² */")
assert s.count(old) == 1, 'J %d' % s.count(old)
new = ("  o.J=o.I/o.Aw/1e6;                            /* A/mm² */\n"
       "  /* ── v9.41：永磁体估算（滚筒整体按永磁体算）──\n"
       "     V = 柱数 × π(D/2)²·h_r，D 与 h_r 取 ② 表几何（cm）；ρ = 7.5 g/cm³（NdFeB）。\n"
       "     滚筒是不是纯永磁体、定子环里有多少磁通回路，元宝没给 ⟹ 这里只给<b>量级</b>。 */\n"
       "  var gmC=G||segGeomManual();\n"
       "  o.Vmag=[];o.Mmag=[];o.MmagSum=0;\n"
       "  for(i=0;i<3;i++){\n"
       "    var Dm=(gmC&&gmC.D&&gmC.D[i]!==null)?gmC.D[i]:null;    /* cm */\n"
       "    var Hm=(gmC&&gmC.hR&&gmC.hR[i]!==null)?gmC.hR[i]:null; /* cm */\n"
       "    var Vm=(Dm&&Hm&&o.N[i])?(o.N[i]*Math.PI*Math.pow(Dm/2,2)*Hm):null;   /* cm³ */\n"
       "    o.Vmag.push(Vm);\n"
       "    o.Mmag.push(Vm===null?null:Vm*K.MAG_RHO/1000);         /* kg */\n"
       "    if(Vm!==null)o.MmagSum+=Vm*K.MAG_RHO/1000;\n"
       "  }\n"
       "  o.MmagFrac=o.Mring>0?o.MmagSum/o.Mring:0;")
s = s.replace(old, new, 1); done.append('segCalc +Vmag/Mmag/MmagSum')

# ---------------------------------------------------------------- 3) segCalc 温度新字段
old = ("  o.TcFake=K.TC+16*(o.share3/0.551);           /* 示意：占比 55.1% ⟹ +16 K */")
assert s.count(old) == 1, 'TcFake %d' % s.count(old)
new = ("  o.TcFake=K.TC+16*(o.share3/0.551);           /* 示意：占比 55.1% ⟹ +16 K（已否证） */\n"
       "  /* ── v9.41：温度口径（老师 2026-11-02 21:44 纠错）──\n"
       "     🔴 4 K 才是 SEG 的运行温度（液氦常压），**再低就要「起飞」**；加负载会降温。\n"
       "     92 K 是 YBCO 的临界温度 = 材料上限，**不是工作温度**。\n"
       "     旧 o.Tc/o.dT/o.cop/o.Pcool 保留原值只为 segB 对拍，页面改用下面这组。 */\n"
       "  o.Top=K.TOP;                       /* K 运行温度 */\n"
       "  o.dT4=K.TAMB-o.Top;                /* K 300 → 4 */\n"
       "  o.cop4=o.Top/o.dT4;                /* 卡诺 COP */\n"
       "  o.PcoolIdeal=K.QLEAK/o.cop4;       /* W 理想电功 */\n"
       "  o.PcoolLo=K.QLEAK*K.LIQ[0];        /* W 实际下限 */\n"
       "  o.PcoolHi=K.QLEAK*K.LIQ[1];        /* W 实际上限 */")
s = s.replace(old, new, 1); done.append('segCalc +Top/dT4/cop4/Pcool 区间')

# ---------------------------------------------------------------- 4) ① 段 F₁ 措辞
old = ("  h+='<div class=\"wr\"><span class=\"k\">F₁ 单口 / 整机</span><span class=\"v\">'+segN(o.F1)+'</span></div>';")
assert s.count(old) == 1, 'F1 %d' % s.count(old)
new = ("  h+='<div class=\"wr\"><span class=\"k\">磁压载荷 F₁（≠ 推力）</span><span class=\"v\">'+segN(o.F1)+'</span></div>';\n"
       "  h+='<div class=\"sub\">🔴 F₁ = p·S 是<b>磁压载荷</b>，<b>不是推力</b>：闭合曲面上均匀磁压的净力恒为 0'\n"
       "    +'（半球面 p·2πr² 必被底面 p·πr² 抵掉一半，再被对称性抵消）。真正的净推力只有'\n"
       "    +'<b>偏心 e 或多极调制</b>贡献的那一份，就是下面的 F_side。</div>';")
s = s.replace(old, new, 1); done.append('① 段 F₁ → 磁压载荷')

nb = s.encode('utf-8')
print('size %d -> %d (%+d)' % (n0, len(nb), len(nb) - n0))
print('md5  %s -> %s' % (md0, hashlib.md5(nb).hexdigest()[:10]))
print('CR   %d -> %d' % (_raw0.count(b'\r'), nb.count(b'\r')))
for d in done:
    print('  ok', d)
if DRY:
    print('[dry] 未写入')
else:
    with open(PAGE, 'r+b') as f:
        f.seek(0)
        f.write(nb)
        f.truncate()
    rb = open(PAGE, 'rb').read()
    print('落盘 %d B  md5 %s' % (len(rb), hashlib.md5(rb).hexdigest()[:10]))
