# -*- coding: utf-8 -*-
"""蛋外鞘 v9.10：⇄ 反流（极点吸聚 → 赤道旋出）可选项

为什么不能直接 t -> -t：
  本场是耗散的（div F < 0，吸引子存在的前提）。严格逆时等价于 v -> -v，
  散度整体变号 => 吸引子变排斥子，轨迹指数逃逸（实测 |x| 上千，页面直接清空）。
  正确做法：把速度拆成「输运 v_T」+「约束 v_C」两部分，只反输运、保留约束：
      v = v_T + v_C          （v_C = -KR·a1 径向软墙，KZ·(a3-a2) 轴向软墙）
      v_flip = -v_T + v_C = -v + 2·v_C
  软墙永远指向可行域 => 反流仍有界；环向 w 不反（自转方向不变）。

落点 5 处：fieldAt 1 处 + 热路径 4 阶段（RK4 的 k1..k4）。
  FLIP=0 时全部走 if 短路 => 与加这个开关之前逐位相同。
"""
import argparse, hashlib, sys

PAGE = ("D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/"
        "koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")

MARK = "/* ==== 反流 FLIP（v9.10） ==== */"

# ── ① 状态位 ────────────────────────────────────────────────────────
A_OLD = "       bladeOn:false,NBL:3,KTZ:0,BL:0.30,\n"
A_NEW = ("       bladeOn:false,NBL:3,KTZ:0,BL:0.30,\n"
         "       /* 反流（可选，默认关 ⟹ 逐位不变）：true 时把输运反号、软墙保留，\n"
         "          即「南北极吸聚 → 赤道旋出」。详见 setFlowRev 上的注释。 */\n"
         "       flowRev:false,\n")

# ── ② applySim 传参 ────────────────────────────────────────────────
B_OLD = "  P.CN  = R.bladeOn ? 1 : 0;   /* 1 ⇒ 整场严格 C_n（vz 也换成 n 阶） */\n"
B_NEW = ("  P.CN  = R.bladeOn ? 1 : 0;   /* 1 ⇒ 整场严格 C_n（vz 也换成 n 阶） */\n"
         "  /* 反流：0=正流（默认）、1=输运反号；见 fieldAt 里 v = -v + 2·v_C 的推导 */\n"
         "  P.FLIP = R.flowRev ? 1 : 0;\n")

# ── ③ fieldAt（解析场，rk4/探针走这条）────────────────────────────
C_OLD = "  vz-=Pp.KZ*t2;vz+=Pp.KZ*t3;\n"
C_NEW = ("  vz-=Pp.KZ*t2;vz+=Pp.KZ*t3;\n"
         "  if(Pp.FLIP){vr=-vr-2*Pp.KR*t1;vz=-vz-2*Pp.KZ*t2+2*Pp.KZ*t3;}\n"
         "  /* FLIP=1：vr/vz 的**输运**部分反号，-KR·t1 / ±KZ·t2,3 这两处软墙保持原号\n"
         "     （等价 v_flip = -v + 2·v_C）。t→−t 的严格逆时会把软墙也反掉 ⟹ 轨迹逃逸。 */\n")

# ── ④ 热路径：取 FLIP ─────────────────────────────────────────────
D_OLD = "  var KR=Pp.KR,KZ=Pp.KZ,ea2=Pp.EPSA*Pp.EPSA,dt2=Pp.DTANH*Pp.DTANH,RMv=0.005*R;\n"
D_NEW = ("  var KR=Pp.KR,KZ=Pp.KZ,ea2=Pp.EPSA*Pp.EPSA,dt2=Pp.DTANH*Pp.DTANH,RMv=0.005*R;\n"
         "  var FLIP=Pp.FLIP?1:0;   /* 反流：0 时下面 4 处 if 全短路，逐位不变 */\n")

# ── ⑤ 热路径 4 阶段（每阶段都有同一行，出现 4 次）─────────────────
E_OLD = "      vz-=KZ*a2;vz+=KZ*a3;\n"
E_NEW = ("      vz-=KZ*a2;vz+=KZ*a3;\n"
         "      if(FLIP){vr=-vr-2*KR*a1;vz=-vz-2*KZ*a2+2*KZ*a3;}\n")

# ── ⑥ UI 一行（放在「动力学」组的最上面）──────────────────────────
F_OLD = '      <div class="gt">动力学（调参链 R×2 / J×3 / Ω₀×2）</div>\n'
F_NEW = ('      <div class="gt">动力学（调参链 R×2 / J×3 / Ω₀×2）</div>\n'
         '      <div class="row">\n'
         '        <div class="lab"><span>流向 <span class="std">（可选项）</span></span>'
         '<span class="v" id="vFLIP">正流 · 赤道聚 → 极区喷</span></div>\n'
         '        <div class="presets"><button class="gh" id="btnFlip" '
         'title="把整条混沌流的**输运方向**翻过来：正流是「赤道内聚 → 南北极喷射」，'
         '反流是「南北极吸聚入内核 → 赤道旋出」。做法是只反输运、保留软墙约束'
         '（v_flip = −v + 2·v_C）—— 严格时间反演 t→−t 会把耗散也反号，吸引子变排斥子、'
         '轨迹指数逃逸，所以不能直接取 −v。环向自转方向不变。默认关。">'
         '⇄ 反流 · 关（赤道聚 → 极区喷）</button></div>\n'
         '        <div class="hint" id="hFlip">关 = 原行为：赤道向内聚、南北极向外喷。'
         '开 = 反过来：粒子从南北两极被吸入、沿内壁下沉到赤道，再从赤道被旋出。'
         '<b>环向自转方向不跟着反</b>（只反径向/轴向输运），所以画面是「倒流但仍同一个转向」。</div>\n'
         '      </div>\n')

# ── ⑦ JS：唯一入口 setFlowRev ────────────────────────────────────
G_OLD = "function setBlade(on){\n"
G_NEW = (MARK + "\n"
         "/* 反流唯一入口（按钮 / __egg / 以后任何入口都走这里，别再各写一套） */\n"
         "function setFlowRev(on){\n"
         "  R.flowRev=!!on;\n"
         "  var b=document.getElementById('btnFlip');\n"
         "  if(b){b.textContent=R.flowRev?'⇄ 反流 · 开（极点吸 → 赤道出）'\n"
         "                                 :'⇄ 反流 · 关（赤道聚 → 极区喷）';\n"
         "        b.className='gh'+(R.flowRev?' on':'');}\n"
         "  var v=document.getElementById('vFLIP');\n"
         "  if(v){v.textContent=R.flowRev?'反流 · 极点吸 → 赤道出':'正流 · 赤道聚 → 极区喷';\n"
         "        v.className='v'+(R.flowRev?'':' dim');}\n"
         "  applySim();markDirty();\n"
         "}\n"
         "var _flBtn=document.getElementById('btnFlip');\n"
         "if(_flBtn)_flBtn.onclick=function(){setFlowRev(!R.flowRev);};\n"
         "setFlowRev(false);   /* 初始化：按钮文字 + P.FLIP=0 */\n"
         "function setBlade(on){\n")

# ── ⑧ __egg 暴露（探针用）───────────────────────────────────────
H_OLD = "    setBlade:setBlade,setBladeN:setBladeN,pickBladeN:pickBladeN,\n"
H_NEW = ("    setBlade:setBlade,setBladeN:setBladeN,pickBladeN:pickBladeN,\n"
         "    setFlowRev:setFlowRev,flowRevOn:function(){return !!R.flowRev;},\n"
         "    flipP:function(){return P.FLIP?1:0;},\n")

PATCHES = [
    ('状态位 flowRev',       A_OLD, A_NEW, 1),
    ('applySim 传 P.FLIP',   B_OLD, B_NEW, 1),
    ('fieldAt 反流',         C_OLD, C_NEW, 1),
    ('热路径取 FLIP',        D_OLD, D_NEW, 1),
    ('热路径 4 阶段',        E_OLD, E_NEW, 4),
    ('UI 一行',              F_OLD, F_NEW, 1),
    ('JS setFlowRev',        G_OLD, G_NEW, 1),
    ('__egg 暴露',           H_OLD, H_NEW, 1),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', default=PAGE)
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()

    raw = open(a.file, 'rb').read()
    s = raw.decode('utf-8')
    print('输入 %d B  md5 %s' % (len(raw), hashlib.md5(raw).hexdigest()[:10]))

    if MARK in s:
        print('已是 v9.10（幂等闸门命中 %r），不动。' % MARK)
        return 0

    for name, old, new, need in PATCHES:
        c = s.count(old)
        assert c == need, '锚点[%s] 命中 %d 次，期望 %d：%r' % (name, c, need, old[:70])
        s = s.replace(old, new)
        print('  ✓ %-18s ×%d' % (name, need))

    out = s.encode('utf-8')
    print('输出 %d B (+%d)  md5 %s' % (len(out), len(out) - len(raw),
                                      hashlib.md5(out).hexdigest()[:10]))
    assert b'\r\n' not in out, '出现 CRLF（本页应为 LF）'
    if a.dry:
        print('--dry：未写盘')
        return 0
    f = open(a.file, 'r+b'); f.seek(0); f.write(out); f.truncate(); f.close()
    print('已落盘')
    return 0


if __name__ == '__main__':
    sys.exit(main())
