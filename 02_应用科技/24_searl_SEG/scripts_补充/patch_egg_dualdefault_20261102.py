# -*- coding: utf-8 -*-
"""v9.20 蛋外鞘：双线并绕 **默认开** + 两族**互为反色** + 图例

老师 2026-11-02 两条要求：
  1) 「你不能叠加但是轨迹相位错位吗？就不会矢量相加为 0 场」
     —— 口径纠正：我们的实现一直是**轨迹层的相位错位**（两族各自用 σ=±1 的场独立积分，
        一批粒子走两遍），从来没有把两个速度矢量相加成一个场 ⟹ 不存在 v+(−v)=0 的零场。
        原注释里那句「v + (−v) ≡ 0，矢量叠加是零场」容易被误读成「做不到」，
        改成明确写「不做场叠加，走的是轨迹层」。
  2) 「双线要不要改成默认开，要开，而且双线互为反色处理，否则我不知道正反流是哪个」
     ⟹ dualFlow 默认 true；两族配色改为**同明度互补色相**（琥珀 35° ↔ 靛蓝 212°），
        并加一条色带图例写清哪边是正流。

为什么不用严格 RGB 互补 255−c：那会把亮度也一起翻过来（正流下暗上亮、反流下亮上暗），
高度编码被反转，视觉上只会更乱；而同明度互补（色相 ±180°、亮度序列相同）才是
「一眼分出两族、又不破坏高度」的正确做法。

幂等：所有锚点 assert count==1；已打过的会因锚点位移而报错（不会重复插入）。
"""
import sys
import hashlib

P = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"

EDITS = []

# ---------------------------------------------------------------- 1) 状态默认开
EDITS.append((
    "       /* v9.19 双线并绕（默认关）：同一结构里**同时**跑正流与反流两族粒子（i 奇偶各一半）。\n"
    "          反流那族在 φ 上整体偏 dualPhi 度 ⟹ 俯视图上两族的臂彼此错开 90°、一出一入交替，\n"
    "          像特斯拉双线并绕（两线电流异向）；子午剖面里两族叠在同一条曲线上，轮廓更干净。\n"
    "          🔴 这是「两族共存」，不是「场相加」：v + (−v) ≡ 0，矢量叠加是零场。\n"
    "             真正叠加的是**密度** n = n₊ + n₋，各自被自己的场输运、彼此不作用\n"
    "             （渲染层没有相互作用项；看起来\"更平衡\"是两族填对方的空隙，不是动力学耦合）。 */\n"
    "       dualFlow:false,dualPhi:90,",

    "       /* v9.20 双线并绕（**默认开**，老师 2026-11-02 要求；同时要求两族互为反色）。\n"
    "          同一结构里**同时**跑正流与反流两族粒子，按**配对号** (i>>1)&1 各占一半\n"
    "          （按 i 奇偶会把反流族锁死在下半空间，原因见 spcOf 上方注释）。\n"
    "          反流那族在 φ 上整体偏 dualPhi 度 ⟹ 俯视图上两族的臂彼此错开 90°、一出一入交替，\n"
    "          像特斯拉双线并绕（两线电流异向）；子午剖面里两族叠在同一条曲线上，轮廓更干净。\n"
    "          ★ 老师点的关键：走的是**轨迹层的相位错位**，不是场的矢量叠加 ——\n"
    "            两族各自用自己的场（σ=+1 / σ=−1）独立积分，同一批粒子走两遍，\n"
    "            **不存在 v+(−v)=0 的问题**（那是「先把两个速度相加成一个场」才会踩的坑，我们不做）。\n"
    "            屏幕上只是两条轨迹分别上色、同屏绘制 n = n₊ + n₋；渲染层无相互作用项。 */\n"
    "       dualFlow:true,dualPhi:90,",
))

# ---------------------------------------------------------------- 2) 相错注释纠错
EDITS.append((
    "/* v9.19 双线并绕的**相错**：σ=−1 那族（i 为奇数）整体绕 z 转 R.dualPhi 度。\n"
    "   🔴 这不是另造一条流线，而是同一族流线的**转动副本**：\n"
    "      环向速度 w(ρ) 与 φ 无关 ⟹ 两族的相对方位差 Δφ 是运动不变量（实测漂移 <1e-9 rad），\n"
    "      所以它们永远保持「并绕」、不会自己合并成一条。这正是特斯拉双线并绕的几何。 */",

    "/* v9.19/v9.20 双线并绕的**相错**：σ=−1 那族整体绕 z 转 R.dualPhi 度。\n"
    "   ★ 这不是另造一条流线，而是同一族流线的**转动副本**（只在起点转 φ，之后的场完全一样）。\n"
    "   🔴 「Δφ 是运动不变量」是**错的**，2026-11-02 已改：w=w(ρ) 随 ρ 变，而两族的 ρ 走向相反，\n"
    "      Δφ 会一路漂 ⟹ 并绕是「两股在同一形状里对流」，不是一根刚性双股螺旋。 */",
))

# ---------------------------------------------------------------- 3) 按钮 title / 文案
EDITS.append((
    'class="gh" id="btnDual" title="双线并绕：同一结构里**同时**跑正流与反流两族粒子，各占一半（i 奇偶分）。',
    'class="gh on" id="btnDual" title="双线并绕（默认开）：同一结构里**同时**跑正流与反流两族粒子，'
    '按配对号 (i&gt;&gt;1)&amp;1 各占一半。',
))
EDITS.append((
    "⚠ 这是「两族共存」，不是「场相加」：v + (−v) ≡ 0。真正叠加的是密度 n = n₊ + n₋，"
    "各自被自己的场输运、彼此不作用。默认关。\">⇄⇄ 双线并绕 · 关</button>",
    "两族**互为反色**：正流暖（琥珀→奶白）、反流冷（深靛→天蓝），同明度、色相相差 180°，"
    "一眼分正反。★ 走的是**轨迹层的相位错位**：两族各自用 σ=±1 的场独立积分，"
    "不存在 v+(−v)=0 的零场问题（我们从不把两个速度相加成一个场）。\">⇄⇄ 双线并绕 · 开</button>",
))

# ---------------------------------------------------------------- 4) 配色：同明度互补
EDITS.append((
    "var NB2=NB*2, DPAL=[];\n"
    "function buildDualPal(){\n"
    "  var fw=ramp([[0,150,62,12],[.5,238,152,44],[1,255,236,178]]);\n"
    "  var fc=ramp([[0,8,70,140],[.5,48,170,236],[1,198,244,255]]);\n"
    "  DPAL=[];\n"
    "  for(var k=0;k<2;k++){\n"
    "    var f=k?fc:fw;\n"
    "    for(var i=0;i<NB;i++){\n"
    "      var c=toneFor(f(i/(NB-1)));\n"
    "      DPAL.push([Math.round(c[0]),Math.round(c[1]),Math.round(c[2])]);\n"
    "    }\n"
    "  }\n"
    "}",

    "var NB2=NB*2, DPAL=[];\n"
    "/* v9.20：两族**互为反色**（老师原话「否则我不知道正反流是哪个」）。\n"
    "   做法 = 同明度 + 色相相差 180°：琥珀 35° ↔ 靛蓝 212°，两条色带的**亮度序列逐档对齐**\n"
    "   （暗端 L≈79 vs 83、中段 L≈162 vs 165、亮端 L≈234 vs 235，差 <3%）。\n"
    "   🔴 不用严格 RGB 互补 255−c：那会把亮度也一起翻过来 —— 琥珀暗端 (150,62,12) 的互补是\n"
    "      (105,193,243) 亮蓝，反流就变成「下亮上暗」，高度编码被反转，只会更乱。\n"
    "      同明度互补才是「一眼分出两族、又不破坏高度」的正确做法。 */\n"
    "function buildDualPal(){\n"
    "  var fw=ramp([[0,150,62,12],[.5,238,152,44],[1,255,236,178]]);   /* 正流：深琥珀→金→奶白 */\n"
    "  var fc=ramp([[0,14,90,190],[.5,70,190,255],[1,215,240,255]]);    /* 反流：深靛→天蓝→冷白 */\n"
    "  DPAL=[];\n"
    "  for(var k=0;k<2;k++){\n"
    "    var f=k?fc:fw;\n"
    "    for(var i=0;i<NB;i++){\n"
    "      var c=toneFor(f(i/(NB-1)));\n"
    "      DPAL.push([Math.round(c[0]),Math.round(c[1]),Math.round(c[2])]);\n"
    "    }\n"
    "  }\n"
    "}",
))

# ---------------------------------------------------------------- 5) 图例 + hint id
EDITS.append((
    '        <div class="hint">只对「⇄⇄ 双线并绕」有效：σ=−1 那族绕 z 整体转过的角度。',

    '        <div class="hint" id="hDual">'
    '<div style="display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;margin:0 0 7px">'
    '<span style="display:inline-block;width:30px;height:8px;border-radius:5px;'
    'background:linear-gradient(90deg,#963e0c,#ee982c,#ffecb2)"></span>'
    '<b>正流 σ=+1</b><span style="opacity:.75">赤道聚 → 两极喷 · 暖</span>'
    '<span style="display:inline-block;width:30px;height:8px;border-radius:5px;'
    'background:linear-gradient(90deg,#0e5abe,#46beff,#d7f0ff);margin-left:6px"></span>'
    '<b>反流 σ=−1</b><span style="opacity:.75">两极吸 → 赤道出 · 冷</span>'
    '<span style="opacity:.55">（两色互为反色：同明度、色相 +180°）</span>'
    '</div>'
    '只对「⇄⇄ 双线并绕」有效：σ=−1 那族绕 z 整体转过的角度。',
))

# ---------------------------------------------------------------- 6) 上电时同步按钮态
EDITS.append((
    "var _duBtn=document.getElementById('btnDual');\n"
    "if(_duBtn)_duBtn.onclick=function(){setDual(!R.dualFlow);};",

    "var _duBtn=document.getElementById('btnDual');\n"
    "if(_duBtn)_duBtn.onclick=function(){setDual(!R.dualFlow);};\n"
    "setDual(R.dualFlow);   /* v9.20 初始化：把按钮文案/高亮/提示一起对齐到默认态（默认开） */",
))

# ---------------------------------------------------------------- 7) hint.dim 样式
EDITS.append((
    "button.gh.dim{opacity:.5}",
    "button.gh.dim{opacity:.5}\n.hint.dim{opacity:.55}   /* v9.20：双线关掉时那段说明压暗（原来 div.hint.dim 没有样式，切换是空操作） */",
))

# ---------------------------------------------------------------- 8) 版本标记
EDITS.append((
    "<!-- flowui v9.12 -->",
    "<!-- flowui v9.20：双线并绕默认开 + 两族互为反色 -->",
))


def main():
    dry = "--dry" in sys.argv
    raw = open(P, "rb").read()
    txt = raw.decode("utf-8")
    before = (len(raw), hashlib.md5(raw).hexdigest()[:10])

    for i, (old, new) in enumerate(EDITS, 1):
        c = txt.count(old)
        if c != 1:
            print("FAIL edit#%d 锚点出现 %d 次（应为 1）" % (i, c))
            print("  锚点首行:", old.split("\n")[0][:90])
            return 2
        txt = txt.replace(old, new)

    out = txt.encode("utf-8")
    print("before %d B / md5 %s" % before)
    print("after  %d B" % len(out))
    if dry:
        print("[dry] 8 处锚点全部唯一，未写盘")
        return 0

    with open(P, "r+b") as f:
        f.seek(0)
        f.write(out)
        f.truncate()

    chk = open(P, "rb").read()
    print("written %d B / md5 %s / LF %d / CRLF %d"
          % (len(chk), hashlib.md5(chk).hexdigest()[:10], chk.count(b"\n"), chk.count(b"\r\n")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
