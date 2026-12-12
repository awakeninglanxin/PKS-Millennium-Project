# -*- coding: utf-8 -*-
"""补丁170：下盘径向滑移错相。
   师示 2026-12-12：「上下波纹盘相位对齐，有没有错相的，从中心往外圈走相位滑移」+ 选「下盘加 φ(ρ)=k·ρ」。
   数学：下盘相位 −(arm + slip·ρ)·θ —— 局部臂数从盘心 arm 线性增到外缘 arm+slip，
         θ=0 时相位项恒 0 ⇒ 2D 剖面(θ=0)不变；θ≠0 时从内到外相位滑移。
   ⚠ 第一版把 slip·ρ 当独立相位项加在 spiralW 里，被 zUp/zDn 的「减自身 θ=0 基准」抵消 ⇒ 3D 不变；
     必须进 θ 系数才不被抵消（A3 根因递归）。
   全链同源：spiralW 一处改，zUp/zDn(3D+gap+相碰校核)、buildSheet、profBuildQ 自动跟随。"""
import io
P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
src = io.open(P, encoding='utf-8', newline='').read()
lines = []

def R(s):
    return repr(s)

def rep(old, new, tag):
    lines.append("rep(%s, %s, '%s')" % (R(old), R(new), tag))

# ── 1. P 对象新增 slip 参数 ──
rep("""  e2ph:  0.0,         // 下盘调制相位偏移（周期）· 0 = 两盘同相（剖面两条平行波浪线，同原图）
              //   0.5 = 齿对槽，缝宽周期性伸缩 —— 但相对起伏翻倍，外缘 hN 只有 0.22 会贴死，幅度须减半""",
"""  e2ph:  0.0,         // 下盘调制相位偏移（周期）· 0 = 两盘同相（剖面两条平行波浪线，同原图）
              //   0.5 = 齿对槽，缝宽周期性伸缩 —— 但相对起伏翻倍，外缘 hN 只有 0.22 会贴死，幅度须减半
  slip:  0.0,         /* ★ 补丁170：下盘径向滑移错相 —— 下盘局部臂数=arm+slip·ρ，
                         相位 −(arm+slip·ρ)·θ：ρ=0 与上盘对齐，往外圈逐圈滑移。
                         0=上下同臂对齐（默认）；θ=0 剖面不受影响。全档通用(q/22_/27_)。 */""", 'p170-pslip')

# ── 2. spiralW：下盘 θ 系数加 slip·rho（不是独立相位项，否则被减基准抵消） ──
rep("""function spiralW(rho, th, tri){
  var w = Math.sin(TAU*EGG_C*rho - (P.arm || 0)*th);
  return tri ? (Math.asin(w)/(Math.PI/2)) : w;
}""",
"""function spiralW(rho, th, tri){
  /* ★ 补丁170：下盘径向滑移错相 —— 相位 −(arm+slip·ρ)·θ。
     局部臂数随半径线性从 arm 增到 arm+slip ⇒ 从盘心往外圈相位滑移；
     θ=0 时该项恒0 ⇒ 剖面(θ=0)不变；进 θ 系数才不会被 zUp/zDn 的减基准抵消。 */
  var armEff = (P.arm || 0) + (tri ? 0 : (P.slip || 0)*rho);
  var w = Math.sin(TAU*EGG_C*rho - armEff*th);
  return tri ? (Math.asin(w)/(Math.PI/2)) : w;
}""", 'p170-spiral')

# ── 3. 剖面缓存 key 加 slip ──
rep("var PROF_K = {h: NaN, r0: NaN, arm: NaN, d: NaN};",
    "var PROF_K = {h: NaN, r0: NaN, arm: NaN, slip: NaN, d: NaN};   /* ★ 补丁170：加 slip */", 'p170-profk')
rep("  PROF_K.h = P.H; PROF_K.r0 = P.r0; PROF_K.arm = P.arm;",
    "  PROF_K.h = P.H; PROF_K.r0 = P.r0; PROF_K.arm = P.arm; PROF_K.slip = P.slip;   /* ★ 补丁170 */", 'p170-profk2')
rep("PROF_K.arm !== P.arm || PROF_K.d !== (P.dEq === 0 ? P.Dmm : 180)",
    "PROF_K.arm !== P.arm || PROF_K.slip !== P.slip || PROF_K.d !== (P.dEq === 0 ? P.Dmm : 180)   /* ★ 补丁170 */", 'p170-profk3')

# ── 4. 参数面板加滑条 ──
rep("  {k:'arm',  t:'螺旋臂数 N_arm（0=同心环 · N=从内到外的螺旋臂数）', min:0, max:16, st:1, dp:0, grp:'几何 · 真生效（螺旋臂）'},",
"""  {k:'arm',  t:'螺旋臂数 N_arm（0=同心环 · N=从内到外的螺旋臂数）', min:0, max:16, st:1, dp:0, grp:'几何 · 真生效（螺旋臂）'},
  {k:'slip', t:'下盘径向滑移错相（0=上下相位对齐 · 越大从中心往外错相越多）',
   min:0, max:12, st:0.1, dp:1, grp:'几何 · 真生效（螺旋臂）',
   tip:'下盘局部臂数 = N_arm + slip·ρ，相位 −(N_arm+slip·ρ)·θ —— 从盘心(ρ=0)到外缘(ρ=1)'
     + '相位逐圈滑移 slip 弧度·圈。0=上下完全对齐（默认）；θ=0 的 2D 剖面不受影响。'
     + '全档通用（¼弧/22_外乘/27_内化）。'},""", 'p170-ui')

marker = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if src.count(marker) != 1:
    raise SystemExit('write marker %d' % src.count(marker))
block = "\n# ===== 补丁170：下盘径向滑移错相（臂数随半径 arm+slip·ρ）=====\n" + "\n".join(lines) + \
        "\nprint('  + 补丁170：下盘径向滑移错相 arm_eff=arm+slip·ρ（θ=0 剖面不变，3D 逐圈滑移）')\n"
src = src.replace(marker, block + marker)
io.open(P, 'w', encoding='utf-8', newline='').write(src)
print('PATCH170_OK', len(src))
