# -*- coding: utf-8 -*-
"""v9.41 第二批：④⑤ 两段重写 + 底部固定值行。

④ 线圈（安匝硬指标）  → 磁场来源·永磁（无励磁功率）
⑤ 临界温度与制冷      → 运行温度 4 K·制冷
"""
import hashlib
import sys

PAGE = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html'
DRY = '--dry' in sys.argv

_raw0 = open(PAGE, 'rb').read()
n0 = len(_raw0)
md0 = hashlib.md5(_raw0).hexdigest()[:10]
s = _raw0.decode('utf-8')

# ---------------------------------------------------------------- ④ + ⑤ 整块替换
BEG = "  h+='<details class=\"segd\"><summary class=\"wt\">④ 线圈 · 安匝是硬指标（real）</summary>';"
END = "  h+='</details>';\n  /* ===== ⑥ 三层速度律（v9.40 增）====="
i, j = s.find(BEG), s.find(END)
assert i > 0, '找不到 ④ 段起点'
assert j > i, '找不到 ⑤ 段终点'
old_block = s[i:j]
print('待替换块 %d 字符，首行=' % len(old_block), old_block.split('\n')[0][:70])

NEW = """  h+='<details class="segd"><summary class="wt">④ 磁场来源 · 永磁（real · 无励磁功率）</summary>';
  h+='<div class="wr"><span class="k">B₀ 由谁给</span><span class="v real">永磁体（滚筒 + 定子环）</span></div>';
  h+='<div class="wr"><span class="k">励磁电流 / 励磁焦耳热</span><span class="v">—（不需要）</span></div>';
  h+='<table class="tbl"><tr><th>层</th><th>柱数</th><th>磁体V/cm³</th><th>磁体kg</th></tr>';
  for(i=0;i<3;i++){
    h+='<tr><td>'+nm[i]+'</td><td>'+o.N[i]+'</td><td>'
      +(o.Vmag[i]===null?'—':segF(o.Vmag[i],0))+'</td><td>'
      +(o.Mmag[i]===null?'—':segF(o.Mmag[i],2))+'</td></tr>';
  }
  h+='</table>';
  h+='<div class="wr"><span class="k">磁体合计（ρ='+segF(SEGK.MAG_RHO,1)+' g/cm³）</span><span class="v">'
    +segF(o.MmagSum,2)+' kg</span></div>';
  h+='<div class="wr"><span class="k">占三环机械质量</span><span class="v">'+segF(o.MmagFrac*100,1)+'%</span></div>';
  h+='<div class="sub">按「<b>每个滚筒整体是永磁体</b>」估：V = 柱数 × π(D/2)²·h<sub>r</sub>，'
    +'D 与 h<sub>r</sub> 取 ② 表几何，密度取 NdFeB 的 '+segF(SEGK.MAG_RHO,1)+' g/cm³。'
    +'滚筒是否纯永磁、定子环里有多少磁通回路，元宝没给 ⟹ 此处只给量级。</div>';
  h+='<div class="wr"><span class="k">铜只有三处</span><span class="v">滚筒 · 定子环 · 拾取线圈</span></div>';
  h+='<div class="sub"><b>①</b> 滚筒表面的铜　<b>②</b> 定子环上的铜　<b>③</b> 汲取发电（拾取）线圈的铜线。'
    +'前两处随结构走；第三处按输出功率定：I=P/U、铜损 I²R=P(1−η)/η。'
    +'元宝原文没给输出 P ⟹ 此处不填数。</div>';
  h+='<div class="sub warn">⚠ <b>旧口径已作废</b>：曾把整机当成一只大螺线管，按 N·I=B₀L/μ₀ 算出 '
    +'I≈2.4 kA ⟹ 焦耳热 1.4 MW ⟹ 铜线 796 kg。那是<b>励磁线圈</b>的算法，而 SEG 是<b>永磁自持</b>、'
    +'正常运行没有励磁电流 ⟹ 这套数字与 SEG 无关，「796 kg = 40.8 倍整机」也是伪问题。</div>';
  h+='</details>';
  h+='<hr>';
  h+='<details class="segd"><summary class="wt">⑤ 运行温度 4 K · 制冷（real）</summary>';
  h+='<div class="wr"><span class="k">运行温度 T_op</span><span class="v real">'+segF(o.Top,1)+' K</span></div>';
  h+='<div class="wr"><span class="k">材料 Tc（YBCO 上限）</span><span class="v">'+segF(o.Tc,0)+' K ≠ 工作温度</span></div>';
  h+='<div class="wr"><span class="k">温跨 300 → '+segF(o.Top,0)+' K</span><span class="v">'+segF(o.dT4,0)+' K</span></div>';
  h+='<div class="wr"><span class="k">卡诺 COP = T_op/ΔT</span><span class="v">'+o.cop4.toFixed(4)+'</span></div>';
  h+='<div class="wr"><span class="k">理想电功（漏热 '+segF(SEGK.QLEAK,0)+' W）</span><span class="v">'
    +segW(o.PcoolIdeal)+'</span></div>';
  h+='<div class="wr"><span class="k">实际制冷机 '+segF(SEGK.LIQ[0],0)+'~'+segF(SEGK.LIQ[1],0)+' W/W</span>'
    +'<span class="v warn">'+segW(o.PcoolLo)+' ~ '+segW(o.PcoolHi)+'</span></div>';
  h+='<div class="sub">4 K 是液氦常压温区：卡诺 COP 只有 '+o.cop4.toFixed(4)+'，工程制冷机每瓦冷量要 '
    +segF(SEGK.LIQ[0],0)+'~'+segF(SEGK.LIQ[1],0)+' W 电功（约卡诺的 2%~7%）⟹ 漏热 '
    +segF(SEGK.QLEAK,0)+' W 就要十几到几十 kW 电功。这是 4 K 的<b>本能代价</b>，与磁路设计无关。</div>';
  h+='<div class="sub warn">⚠ <b>4 K 是运行下限，不是可优化点</b>：再低就进非设计区（会「起飞」）。'
    +'而<b>加负载会降温</b> ⟹ 负载越大越贴近 4 K 下限 ⟹ 存在<b>负载上限</b>，不是越冷越好。</div>';
  h+='<div class="sub">质量与 Tc 无关（03 §3）：Tc 由材料/晶格/掺杂定；越重热容越大、降温反而更难。</div>';
  h+='</details>';
"""
s = s[:i] + NEW + s[j:]

# ---------------------------------------------------------------- 底部固定值行
old_tail = ("  h+='<hr><div class=\"sub\">固定值：r<sub>J</sub>='+String(SEGK.RJET)+' m（02 默认）· N='+SEGK.TURN\n"
            "    +' 匝 · L='+SEGK.LEN.toFixed(2)+' m · 铜线 φ'+(SEGK.WIRE*1000).toFixed(0)+' mm（ρ=1.68×10⁻⁸ Ω·m）· '\n"
            "    +'Tc='+SEGK.TC.toFixed(0)+' K（YBCO）· T<sub>amb</sub>='+SEGK.TAMB.toFixed(0)+' K · 漏热 '+SEGK.QLEAK.toFixed(0)+' W</div>';")
assert s.count(old_tail) == 1, 'tail %d' % s.count(old_tail)
new_tail = ("  h+='<hr><div class=\"sub\">固定值：r<sub>J</sub>='+String(SEGK.RJET)+' m（02 默认）· T_op='\n"
            "    +segF(SEGK.TOP,0)+' K（液氦常压）· Tc='+SEGK.TC.toFixed(0)+' K（YBCO 材料上限，非工作温度）· '\n"
            "    +'T<sub>amb</sub>='+SEGK.TAMB.toFixed(0)+' K · 漏热 '+SEGK.QLEAK.toFixed(0)\n"
            "    +' W · 拾取线圈匝数/输出功率元宝未给 ⟹ 留空不编</div>';")
s = s.replace(old_tail, new_tail, 1)

nb = s.encode('utf-8')
print('size %d -> %d (%+d)' % (n0, len(nb), len(nb) - n0))
print('md5  %s -> %s' % (md0, hashlib.md5(nb).hexdigest()[:10]))
print('CR   %d -> %d' % (_raw0.count(b'\r'), nb.count(b'\r')))
print('自证：④ 永磁=%d  ⑤ 4K=%d  旧安匝标题残留=%d  796kg 说明=%d' % (
    nb.count('永磁（real'.encode()), nb.count('运行温度 4 K'.encode()),
    nb.count('安匝是硬指标'.encode()), nb.count('796 kg'.encode())))
if DRY:
    print('[dry] 未写入')
else:
    with open(PAGE, 'r+b') as f:
        f.seek(0)
        f.write(nb)
        f.truncate()
    rb = open(PAGE, 'rb').read()
    print('落盘 %d B  md5 %s' % (len(rb), hashlib.md5(rb).hexdigest()[:10]))
