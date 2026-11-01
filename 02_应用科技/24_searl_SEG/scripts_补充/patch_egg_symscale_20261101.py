# -*- coding: utf-8 -*-
"""patch_egg_symscale_20261101.py —— 等密标定表改存「参考尺度 Ω₀」，按 s^1.5 自适应

起因（老师 2026-11-01 把 R 下限放到 0.05 之后暴露）：
  SYM_OM=[3.0,4.5,6.0,8.0] 是 **R=RREF=4 时**的物理 Ω₀，但
    · symStep 直接 P.OM0=SYM_OM[i]（不乘 s^1.5）
    · symApply 直接 P.OM0=om
  而 applySim 里 P.OM0 = R.OM0 * s^1.5。
  ⟹ R=0.05 时 s^1.5=1.398e-3，应有的物理 Ω₀ ≈ 0.0134，标定却还在扫 3~8（大 224~600 倍），
    整张表错位；而「等密」默认开启、载入 900 ms 后自动标定一次 ⟹ 小 R 下开箱即错。

修法（数学上精确，不是打补丁）：
  场的尺度齐次性已验证 v(s·x)=s·v(x)（相对误差 ≤4.3e-13），
  故「λ → 密度比」只依赖无量纲量 Ω₀/s^1.5 ⟹ 表里一律存参考值，
  评估时乘 s^1.5、应用时乘 s^1.5，两边同乘 ⟹ 换 R 后这张表**仍然精确有效**。
  ⟹ 顺手把提示里「改 R 要重标定」去掉，改成「改 R 不用重标定」。

幂等：以 `function symRef()` 是否存在为闸门。
"""
import io
import os
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
     r"/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")

ANCHORS = []

# ① SYM_OM 注释 + symRef() 辅助函数
ANCHORS.append((
    "var SYM_LAM=[0.20,0.45,0.70,0.95];\nvar SYM_OM=[3.0,4.5,6.0,8.0];\n",
    "var SYM_LAM=[0.20,0.45,0.70,0.95];\n"
    "/* 🔴 下表是**参考尺度**（R=RREF=4）下的物理 Ω₀，不是当前 R 下的物理值。\n"
    "   真扫时乘 symRef()=s^1.5、symApply 应用时也乘回来 ⟹ 表与 R 无关。\n"
    "   （2026-11-01 补：R 下限放到 0.05 后若忘了乘，R=0.05 时还在扫 3~8 的物理 Ω₀，\n"
    "     那是应有值 0.0134 的 224~600 倍 ⟹ 标定出的整张表错位，而等密是默认开启的。） */\n"
    "var SYM_OM=[3.0,4.5,6.0,8.0];\n"
    "function symRef(){ return Math.pow(simS(),1.5); }   /* 参考 Ω₀ → 当前 R 的物理 Ω₀ */\n"
))

# ② symStart 记的「原 Ω₀」也换成参考值（symStop 要拿它还原）
ANCHORS.append((
    "  symJob={k:0,tab:[],om0:P.OM0};",
    "  symJob={k:0,tab:[],om0:P.OM0/symRef()};   /* 存参考值：symStop 按当时的 R 乘回去 */"
))

# ③ 扫的时候按当前 R 换成物理值再评估
ANCHORS.append((
    "  var lam=SYM_LAM[j.k],omS=P.OM0,i,arr=[];\n"
    "  for(i=0;i<SYM_OM.length;i++){\n"
    "    P.OM0=SYM_OM[i];\n",
    "  var lam=SYM_LAM[j.k],omS=P.OM0,i,arr=[],sr=symRef();\n"
    "  for(i=0;i<SYM_OM.length;i++){\n"
    "    P.OM0=SYM_OM[i]*sr;   /* 表里存参考值；评估时才换成当前 R 的物理值 */\n"
))

# ④ symApply 应用时乘回去（显示值与 sOM 滑杆同口径 = 参考值）
ANCHORS.append((
    "  P.OM0=om;\n"
    "  var vv=document.getElementById('vOM'); if(vv) vv.textContent=om.toFixed(2);",
    "  P.OM0=om*symRef();   /* 表存参考值 ⟹ 换 R 之后仍精确有效（s^1.5 自动跟随） */\n"
    "  var vv=document.getElementById('vOM'); if(vv) vv.textContent=om.toFixed(2);"
))

# ⑤ symStop 还原：R.OM0 是参考值，P.OM0 要乘回去
ANCHORS.append((
    "  if(R.symOm0!==undefined){ P.OM0=R.symOm0; R.OM0=R.symOm0;",
    "  if(R.symOm0!==undefined){ R.OM0=R.symOm0; P.OM0=R.symOm0*symRef();"
))

# ⑥ 提示文案：R 不再需要重标定
ANCHORS.append((
    "    +'<br>改了 rc / R / J / EPS（或粒子数）之后请再点一次按钮重标定（这张表是按标定那一刻的参数算的）。'",
    "    +'<br>改了 rc / J / EPS（或粒子数）之后请再点一次按钮重标定（这张表是按标定那一刻的参数算的）。'\n"
    "    +'<br>改 <b>R</b> 不用重标定：表存的是参考尺度（R=4）的 Ω₀，会按 s<sup>1.5</sup> 自动跟着缩放。'"
))


def main():
    dry = '--dry' in sys.argv
    with io.open(P, 'rb') as f:
        raw = f.read()
    if b'function symRef()' in raw:
        print('already patched (symRef exists) -> skip')
        return 0
    t = raw.decode('utf-8')
    for i, (old, new) in enumerate(ANCHORS, 1):
        c = t.count(old)
        print('  anchor %d: count=%d' % (i, c))
        assert c == 1, 'anchor %d count=%d != 1' % (i, c)
        t = t.replace(old, new, 1)
    out = t.encode('utf-8')
    print('dry=%s  %d -> %d bytes (+%d)' % (dry, len(raw), len(out), len(out) - len(raw)))
    if dry:
        return 0
    with io.open(P, 'r+b') as f:
        f.seek(0)
        f.write(out)
        f.truncate()
    print('written')
    return 0


if __name__ == '__main__':
    sys.exit(main())
