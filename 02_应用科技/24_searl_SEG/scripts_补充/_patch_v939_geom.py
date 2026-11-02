# -*- coding: utf-8 -*-
"""_patch_v939_geom.py —— v9.39：手动（元宝）档 ② 表几何列由「—」改为方截面反解

三个锚点，逐条 assert count==1，落盘用 r+b+seek+truncate（禁 'w'）。
"""
import hashlib
import os
import sys

P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html'
DRY = '--dry' in sys.argv


def rep(b, old, new, tag):
    n = b.count(old)
    assert n == 1, '[%s] 锚点命中 %d 次（应为 1）' % (tag, n)
    return b.replace(old, new)


def main():
    b = open(P, 'rb').read()
    n0 = len(b)
    md0 = hashlib.md5(b).hexdigest()[:10]

    # ── ① 注释块 + segGeomManual 函数体 ─────────────────────────────
    old1 = (
        '/* 手动模式（元宝口径）只有两样东西是真的：三层质量 MS=[4.25,4.50,10.75] kg、\n'
        '   环心半径 r_out/3 等分。**壁厚、定子高、滚筒直径元宝一个都没给** ⟹ 这里返回 null，\n'
        '   表格显示「—」，绝不替它编一个「看起来合理」的数。\n'
        '   唯一能推的是体积：V = m/ρ（ρ=2.5 g/cm³）—— 这是「如果这 4.25 kg 是实心钢」的下限，\n'
        '   而它与 r_out=0.9 m 的环截面一比就知道厚度只有 3 mm（面板会把这句写出来）。 */\n'
        'function segGeomManual(){\n'
        '  var rr=[SEG.rout/3,SEG.rout*2/3,SEG.rout],i,V=[],mass=[];\n'
        '  var rho=SEGD.rho;\n'
        '  for(i=0;i<3;i++){mass[i]=SEGK.MS[i];V[i]=(mass[i]*1000)/rho;}   /* cm³ */\n'
        '  return {r:rr,Br:[null,null,null],BR:[null,null,null],hS:[null,null,null],\n'
        '          hR:[null,null,null],D:[null,null,null],mass:mass,\n'
        '          num:SEGK.NS,poles:SEGK.NS,manual:true,V:V};\n'
        '}\n'
    )
    new1 = (
        '/* 手动模式（元宝口径）几何反解 —— v9.39\n'
        '   元宝给全了的：三层质量 MS=[4.25,4.50,10.75] kg、环心半径 r_out/3 等分、每层柱数 NS、ρ。\n'
        '   **壁厚 / 定子高 / 滚筒直径 / 滚筒高 —— 元宝一个都没给**。\n'
        '   一个体积方程 V=m/ρ 撑不起 3 个未知量（Br、BR、h_s）⟹ 必须补一条**显式**几何假设。\n'
        '   取「方截面」假设（材料用量最小的那个唯一解）：环径向宽 = 定子高 = a = √(V/(2πr))。\n'
        '     实测 r_out=1.28 ⟹ a = 25.1 / 18.4 / 23.1 mm（内/中/外）\n'
        '   滚筒取「能塞进这个薄环里的最大圆柱」：D = h_r = a（再大装不进去）。\n'
        '   🔴 这不是元宝的真值，是**在给定质量下唯一自洽**的那套尺寸：π(BR²−Br²)·h = m/ρ\n'
        '      逐位回到 4.25 / 4.50 / 10.75 kg（探针 _probe_v9_geom 校验 9 项）。\n'
        '   🔴 也从这里能看出那组质量的含义：1.7 L 的钢摊在 r=0.43 m 的环上只剩 25 mm 见方，\n'
        '      而同半径要排 12 个「相切」滚筒得 D=225 mm ⟹ 差 9 倍，故 NS 只能是**稀疏柱数**，\n'
        '      不能按「滚筒相切布满环周」去解读。 */\n'
        'function segGeomManual(){\n'
        '  var rr=[SEG.rout/3,SEG.rout*2/3,SEG.rout],i;\n'
        '  var rho=SEGD.rho;                       /* g/cm³ */\n'
        '  var Br=[],BR=[],hS=[],hR=[],D=[],V=[],mass=[],A=[],a2=[];\n'
        '  for(i=0;i<3;i++){\n'
        '    mass[i]=SEGK.MS[i];                   /* kg（元宝给的真值） */\n'
        '    V[i]=(mass[i]*1000)/rho;              /* cm³ = kg×1000/ρ */\n'
        '    var rm=rr[i]*100;                     /* cm 环心半径 */\n'
        '    var Am=V[i]/(2*Math.PI*rm);           /* cm² 环等效截面 */\n'
        '    var a=Math.sqrt(Am);                  /* cm 方截面边长 */\n'
        '    A[i]=Am; a2[i]=a;\n'
        '    hS[i]=a;                              /* cm 定子高 = 环宽 */\n'
        '    Br[i]=(rm-a/2)/100; BR[i]=(rm+a/2)/100;   /* m 内径 / 外径 */\n'
        '    D[i]=a; hR[i]=a;                      /* cm 滚筒 D×h_r = 环内最大圆柱 */\n'
        '  }\n'
        '  return {r:rr,Br:Br,BR:BR,hS:hS,hR:hR,D:D,mass:mass,\n'
        '          num:SEGK.NS,poles:SEGK.NS,manual:true,V:V,A:A,sq:true};\n'
        '}\n'
    )

    # ── ② else 分支文案：从「那几列是—」改成「方截面反解」────────────
    old2 = (
        "  }else{\n"
        "    h+='<div class=\"sub warn\">⚠ <b>元宝口径没给几何</b>：只有三层质量 4.25/4.50/10.75 kg '\n"
        "      +'与环心等分半径，<b>壁厚、定子高、滚筒直径一个都没有</b> ⟹ 那几列是「—」，'\n"
        "      +'不是漏算。4.25 kg ÷ 2.5 g/cm³ = '+segF(o.M[0]*1000/2.5/1000,2)\n"
        "      +' L 是「若为实心钢」的体积，摊到 r≈'+segF(o.r[0],2)+' m 的环上只有约 '\n"
        "      +segF(o.M[0]*1000/2.5/(2*Math.PI*o.r[0]*100*10),2)+' mm 厚 —— 这说明那组质量'\n"
        "      +'与 0.9 m 的外径根本不是同一套几何。要完整参数，把上面的「设计」切到方案 1…9。</div>';\n"
        "  }\n"
    )
    new2 = (
        "  }else{\n"
        "    h+='<div class=\"sub\">几何由<b>元宝质量反解</b>（方截面假设：环宽 = 定子高 = √(V/2πr)，'\n"
        "      +'滚筒取环内能容纳的最大圆柱 D=h<sub>r</sub>）。ρ='+segF(SEGD.rho,2)+' g/cm³；'\n"
        "      +'V = m/ρ ⟹ '+segF(gm.V[0]/1000,2)+' / '\n"
        "      +segF(gm.V[1]/1000,2)+' / '\n"
        "      +segF(gm.V[2]/1000,2)+' L；'\n"
        "      +'环截面 '+segF(gm.A[0],2)+' / '+segF(gm.A[1],2)+' / '\n"
        "      +segF(gm.A[2],2)+' cm²。</div>';\n"
        "    h+='<div class=\"sub warn\">⚠ 元宝只给了<b>质量 + 环心半径 + 柱数</b>，壁厚/定子高/滚筒'\n"
        "      +'尺寸一个都没给 ⟹ 上表是<b>唯一自洽的反解</b>（π(BR²−Br²)·h = m/ρ 精确回到 '\n"
        "      +segF(o.Mring,2)+' kg），不是元宝真值。注意 r='+segF(o.r[0],2)+' m 的环只有 '\n"
        "      +segF(gm.hS[0]*10,1)+' mm 见方 —— 该半径下若要排 '+o.N[0]+' 个相切滚筒需 D='\n"
        "      +segF(2*Math.PI*o.r[0]/o.N[0]*1000,0)+' mm，差 '+segF(2*Math.PI*o.r[0]/o.N[0]/\n"
        "      (gm.hS[0]/100),1)+' 倍 ⟹ <b>「柱数 '+o.N.join('/')+'」只能读作稀疏柱数，'\n"
        "      +'不是滚筒相切布满</b>。要元宝原文没有的完整设计，把「设计」切到方案 1…9。</div>';\n"
        "  }\n"
    )

    # ── ③ 上表注释：补「手动档也出数」────────────────────────────
    old3 = (
        '  /* ② 完整几何（v9.34 补）：内径→外径 / 定子高 / 滚筒 D×h_r / 体积 / 质量 / 柱数\n'
        '     两张表分工：上表「几何」，下表「电磁」。300 px 宽放不下 9 列，这是唯一能读的排法。 */\n'
    )
    new3 = (
        '  /* ② 完整几何（v9.34 补 · v9.39 手动档也出数）：内径→外径 / 定子高 / 滚筒 D×h_r /\n'
        '     体积 / 质量。两张表分工：上表「几何」，下表「电磁」。322 px 宽放不下 9 列。\n'
        '     🔴 手动档曾经全印「—」（v9.34 的「诚实留空」）⟹ 默认档打开看到的就是一张空表，\n'
        '        等于没做。v9.39 改为方截面反解：唯一自洽、质量精确守恒、假设写在表下。 */\n'
    )

    for tag, o, nw in (('注释+函数', old1, new1), ('else文案', old2, new2), ('上表注释', old3, new3)):
        b = rep(b, o.encode('utf-8'), nw.encode('utf-8'), tag)

    assert b.count(b'\r') == 0, 'CR 应为 0'
    print('size %d -> %d  (%+d B)' % (n0, len(b), len(b) - n0))
    print('md5  %s -> %s' % (md0, hashlib.md5(b).hexdigest()[:10]))
    if DRY:
        print('[dry] 未写入')
        return 0
    with open(P, 'r+b') as f:
        f.seek(0)
        f.write(b)
        f.truncate()
    nb = open(P, 'rb').read()
    print('落盘 size=%d CR=%d LF=%d md5=%s'
          % (len(nb), nb.count(b'\r'), nb.count(b'\n'), hashlib.md5(nb).hexdigest()[:10]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
