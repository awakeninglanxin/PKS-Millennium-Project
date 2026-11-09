# -*- coding: utf-8 -*-
"""蛋外鞘 v9.11：↺ 严格时间反演 t→−t（可选项，可叠加在反流之上）

与 v9.10 的「反流」区别：
  反流   v_flip = −v_T + v_C    只反输运、保留软墙 ⟹ 有界（实测 rmax 7.3）
  严格逆时 v_rev = −v           全场反号（含软墙、含环向 ω）⟹ 真 t→−t
         耗散场反时必然 div 变号：吸引子 → 排斥子 ⟹ 轨迹指数逃逸，
         这是**数学必然而不是 bug**（实测数据写进 hint，见下）。

TREV 优先于 FLIP（两者可同时点，严格逆时接管）。
TREV=0 且 FLIP=0 时全部 if 短路 ⟹ 与加开关前逐位相同。
"""
import argparse, hashlib, sys

PAGE = ("D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/"
        "koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")
MARK = "/* ==== 严格逆时 TREV（v9.11） ==== */"

# ① 状态
A_OLD = "       flowRev:false,\n"
A_NEW = ("       flowRev:false,\n"
         "       /* 严格逆时 t→−t（可选，默认关）：全场反号、含软墙与环向 ω。\n"
         "          耗散场反时 div 变号 ⟹ 轨迹指数逃逸，这是数学必然（见 setTimeRev 注释）。 */\n"
         "       timeRev:false,\n")

# ② applySim
B_OLD = "  P.FLIP = R.flowRev ? 1 : 0;\n"
B_NEW = ("  P.FLIP = R.flowRev ? 1 : 0;\n"
         "  P.TREV = R.timeRev ? 1 : 0;\n")

# ③ fieldAt：改成 if/else 链（TREV 优先），并让环向 ω 也反
C_OLD = "  if(Pp.FLIP){vr=-vr-2*Pp.KR*t1;vz=-vz-2*Pp.KZ*t2+2*Pp.KZ*t3;}\n"
C_NEW = ("  if(Pp.TREV){vr=-vr;vz=-vz;}   /* 严格 t→−t：连软墙一起反 ⟹ 必然发散 */\n"
         "  else if(Pp.FLIP){vr=-vr-2*Pp.KR*t1;vz=-vz-2*Pp.KZ*t2+2*Pp.KZ*t3;}\n")

D_OLD = "  w*=(Pp.MIRROR||1);            /* 一键镜像：环向整体反号 */\n"
D_NEW = ("  w*=(Pp.MIRROR||1)*(Pp.TREV?-1:1);   /* 镜像反号；严格逆时 t→−t 环向也反 */\n")

# ④ 热路径：取 TREV
E_OLD = "  var FLIP=Pp.FLIP?1:0;   /* 反流：0 时下面 4 处 if 全短路，逐位不变 */\n"
E_NEW = ("  var FLIP=Pp.FLIP?1:0,TREV=Pp.TREV?1:0;   /* 0 时下面 4 处 if 全短路，逐位不变 */\n")

# ⑤ 热路径 4 阶段的速度合成
F_OLD = "      if(FLIP){vr=-vr-2*KR*a1;vz=-vz-2*KZ*a2+2*KZ*a3;}\n"
F_NEW = ("      if(TREV){vr=-vr;vz=-vz;}\n"
         "      else if(FLIP){vr=-vr-2*KR*a1;vz=-vz-2*KZ*a2+2*KZ*a3;}\n")

# ⑥ 热路径 4 阶段的环向（每阶段 w*=MIR;）
G_OLD = "w*=MIR;"
G_NEW = "w*=MIR*(TREV?-1:1);"   # 🔴 不能预先算 WDIR：MIR 在本函数里是**后面**才 var 的，
                              #    提前引用 = undefined ⟹ w=NaN ⟹ 第一步就 |x|>1e3（踩过）

# ⑦ UI：同一行加第二个按钮
H_OLD = ('        <div class="presets"><button class="gh" id="btnFlip" ')
H_NEW = ('        <div class="presets"><button class="gh" id="btnTimeRev" '
         'title="严格时间反演 t→−t：把速度**整体**取反（含软墙约束、含环向自转），'
         '等于让时间倒流。⚠ 本场是耗散的（div F&lt;0 才有吸引子），逆时后散度变号 ⟹ '
         '吸引子变排斥子，粒子会指数飞出去、轨迹被清空 —— 这是数学必然，不是页面出错。'
         '想看「倒流但仍有界」请用左边那个 ⇄ 反流。可与反流同时点，严格逆时优先。">'
         '↺ 严格逆时 · 关</button><button class="gh" id="btnFlip" ')

# ⑧ JS：setTimeRev + syncFlowUI（两个按钮的统一刷新）
I_OLD = "function setFlowRev(on){\n"
I_NEW = (MARK + "\n"
         "/* 两个流向开关的统一刷新：按钮文案/亮灭 + 优先级提示（TREV 优先于 FLIP）\n"
         "   🔴 只在这里改样式 ⟹ setFlowRev / setTimeRev 不会各写一套（相似律锁定踩过的坑） */\n"
         "function syncFlowUI(){\n"
         "  var b1=document.getElementById('btnFlip'), b2=document.getElementById('btnTimeRev');\n"
         "  if(b2){b2.textContent='↺ 严格逆时 · '+(R.timeRev?'开':'关');\n"
         "         b2.className='gh'+(R.timeRev?' on':'');}\n"
         "  if(b1){\n"
         "    b1.textContent=R.flowRev?'⇄ 反流 · 开（极点吸 → 赤道出）'\n"
         "                            :'⇄ 反流 · 关（赤道聚 → 极区喷）';\n"
         "    /* 严格逆时开着 ⟹ 反流被接管：加 dim 但仍显示自己的状态，不撒谎 */\n"
         "    b1.className='gh'+(R.flowRev?' on':'')+(R.timeRev?' dim':'');\n"
         "    b1.title=R.timeRev?'严格逆时已接管：反流只反输运，逆时是全反，两者叠加时以后者为准。'\n"
         "                     :'只反输运、保留软墙 ⟹ 有界反流（实测 rmax 7.3，不逃逸）。';\n"
         "  }\n"
         "  var v=document.getElementById('vFLIP');\n"
         "  if(v){\n"
         "    v.textContent = R.timeRev ? '严格逆时 t→−t（发散）'\n"
         "                  : (R.flowRev ? '反流 · 极点吸 → 赤道出' : '正流 · 赤道聚 → 极区喷');\n"
         "    v.className='v'+((R.timeRev||R.flowRev)?'':' dim');\n"
         "  }\n"
         "  var h=document.getElementById('hFlip');\n"
         "  if(h)h.className='hint'+(R.timeRev?' warn':'');\n"
         "}\n"
         "function setTimeRev(on){\n"
         "  R.timeRev=!!on; syncFlowUI(); applySim(); markDirty();\n"
         "}\n"
         "function setFlowRev(on){\n")

J_OLD = "  applySim();markDirty();\n}\nvar _flBtn=document.getElementById('btnFlip');\n"
J_NEW = ("  syncFlowUI(); applySim();markDirty();\n}\n"
         "var _trBtn=document.getElementById('btnTimeRev');\n"
         "if(_trBtn)_trBtn.onclick=function(){setTimeRev(!R.timeRev);};\n"
         "setTimeRev(false);   /* 初始化：按钮文字 + P.TREV=0 */\n"
         "var _flBtn=document.getElementById('btnFlip');\n")

# ⑨ CSS：让严格逆时的提示文字转红（.warn 原本只作用在 .warp-out 里）
L_OLD = ".warp-out .warn{color:var(--hot)}      /* 视界警告——红 */\n"
L_NEW = (L_OLD + ".hint.warn{color:var(--hot)}\n")

# ⑩ __egg
K_OLD = "    setFlowRev:setFlowRev,flowRevOn:function(){return !!R.flowRev;},\n"
K_NEW = ("    setFlowRev:setFlowRev,flowRevOn:function(){return !!R.flowRev;},\n"
         "    setTimeRev:setTimeRev,timeRevOn:function(){return !!R.timeRev;},\n"
         "    trevP:function(){return P.TREV?1:0;},\n")

PATCHES = [
    ('状态位 timeRev', A_OLD, A_NEW, 1),
    ('applySim', B_OLD, B_NEW, 1),
    ('fieldAt TREV', C_OLD, C_NEW, 1),
    ('fieldAt 环向', D_OLD, D_NEW, 1),
    ('热路径取 TREV', E_OLD, E_NEW, 1),
    ('热路径 4 阶段', F_OLD, F_NEW, 4),
    ('热路径 环向 ×4', G_OLD, G_NEW, 4),
    ('UI 第二按钮', H_OLD, H_NEW, 1),
    ('JS syncFlowUI', I_OLD, I_NEW, 1),
    ('JS 绑定', J_OLD, J_NEW, 1),
    ('CSS .hint.warn', L_OLD, L_NEW, 1),
    ('__egg', K_OLD, K_NEW, 1),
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
        print('已是 v9.11，不动。')
        return 0
    for name, old, new, need in PATCHES:
        c = s.count(old)
        assert c == need, '锚点[%s] 命中 %d，期望 %d：%r' % (name, c, need, old[:60])
        s = s.replace(old, new)
        print('  ✓ %-18s ×%d' % (name, need))
    out = s.encode('utf-8')
    print('输出 %d B (+%d)  md5 %s' % (len(out), len(out) - len(raw), hashlib.md5(out).hexdigest()[:10]))
    assert b'\r\n' not in out, '出现 CRLF'
    if a.dry:
        print('--dry：未写盘'); return 0
    f = open(a.file, 'r+b'); f.seek(0); f.write(out); f.truncate(); f.close()
    print('已落盘')
    return 0


if __name__ == '__main__':
    sys.exit(main())
