# -*- coding: utf-8 -*-
"""patch_egg_quietcal_20261102.py —— 蛋外鞘 v9.21

老师 2026-11-02 三条：
 ① 打开网页时**不许**再演示一遍「λ 从 0 到 1」的定格（说了好几次）。
 ② 自动设置的**线宽与亮度各提高 15%**（看不清线）。
 ③ 外鞘三角化网格保持**固定**亮度/线宽，但数值比现在**低 20%**。

① 的根因（这一条必须记牢，别再当成「文案闪烁」处理）：
   启动 900 ms 后自动跑等密标定 symStart()，symRatio() 里直接调用 integrateP。
   而 integrateP 写的是**全局屏幕缓冲** CX/CY/CZ/CN，并顺手写 CL[i]=g.lam。
   CL 是「这条丝属于哪个 λ」的唯一记录 ⟹ 标定的 4 档 λ(0.20/0.45/0.70/0.95) 被写进 CL，
   而画面 lamNow=0 ⟹ 下一帧脏判定 |lamNow−CL[i]|>tol 成立，屏幕上就依次出现
   那几档 λ 的**定格形状**（= 老师说的「球形→蛋形跳跃一遍」）。
   上一轮的 SYM_VERBOSE=false 只静默了**按钮文案**，视觉一秒没少。
   修法：标定期间把全局缓冲换成**影子缓冲**，结束后原样换回（屏幕一个点都不动）。

用法：py -3.12 patch_egg_quietcal_20261102.py [--dry]
"""
import hashlib
import io
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/"
     r"koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")

MARK = "SYM_SHADOW"

# ── ① 标定借影子缓冲 ────────────────────────────────────────────────
OLD_SYM = """function symRatio(lam,npUse){
  var g=mkGeo(lam,P.R),GX=30,GY=30,NG=GX*GY;
  var _ss=symSeeds(g,npUse);"""

NEW_SYM = """function symRatio(lam,npUse){
  var g=mkGeo(lam,P.R),GX=30,GY=30,NG=GX*GY;
  var _ss=symSeeds(g,npUse);
  /* v9.21【SYM_SHADOW】标定期间**借影子缓冲**，绝不动屏幕缓冲。
     🔴 根因（老师反复提过的那件事）：integrateP 直接写全局 CX/CY/CZ/CN，并写
        CL[i]=g.lam；CL 是「这条丝属于哪个 λ」的唯一记录 ⟹ 标定的 4 档 λ 一旦写进 CL，
        画面（lamNow=0）下一帧就被判脏并换成那些 λ 的形状 ——
        肉眼看到的就是「打开先演示一遍 λ 0→1 的定格」。只静默按钮文案治不了它。
     影子按 npUse 建（integrateP 只碰 i<npUse）；CVM/CLA 一起影子化，否则本帧的
     全屏弧长累加与 CFL 会被标定的临时值污染。 */
  var svCX=CX,svCY=CY,svCZ=CZ,svCN=CN,svCL=CL,svCVM=CVM,svCLA=CLA;
  var shX=[],shY=[],shZ=[],shN=[],shL=[],_i0;
  for(_i0=0;_i0<npUse;_i0++){
    shX.push(new Float32Array(MAXP));shY.push(new Float32Array(MAXP));
    shZ.push(new Float32Array(MAXP));shN.push(0);shL.push(-9);
  }
  CX=shX;CY=shY;CZ=shZ;CN=shN;CL=shL;
  CVM=new Float32Array(npUse);CLA=new Float32Array(npUse);
  function _unsym(){CX=svCX;CY=svCY;CZ=svCZ;CN=svCN;CL=svCL;CVM=svCVM;CLA=svCLA;}"""

OLD_R1 = """  if(nu<3||nd<3) return 1;"""
NEW_R1 = """  if(nu<3||nd<3){_unsym();return 1;}"""

OLD_R2 = """  return (su/Math.max(1,nTU))/Math.max(1e-9,(sd/Math.max(1,nTD)));"""
NEW_R2 = """  var _res=(su/Math.max(1,nTU))/Math.max(1e-9,(sd/Math.max(1,nTD)));
  _unsym();
  return _res;"""

# ── ② 自动曝光：亮度目标 ×1.15、线宽 ×1.15 ──────────────────────────
OLD_T = """          T:0.0150,trim:1.0,meas:-1,_lumT:0};"""
NEW_T = """          /* v9.21【KW15】老师 2026-11-02：自动档的线宽与亮度各 +15%（原来看不清线）。
             亮度由这个闭环目标定 ⟹ T ×1.15（0.0150 → 0.01725，伺服会把画布拉到新目标）；
             线宽由前馈定 ⟹ autoExp 里乘 KW（夹取范围也一起乘，否则撞 wMax 会吃掉这 15%）。 */
          KW:1.15,T:0.01725,trim:1.0,meas:-1,_lumT:0};"""

OLD_W = """  var w=Math.min(AUTO.wMax,Math.max(AUTO.wMin,AUTO_DS/Math.max(1e-9,d)));"""
NEW_W = """  /* v9.21：线宽整体 ×KW（默认 1.15）；夹取上下限同样按 KW 缩放 ⟹ 这 15% 不会被限幅吃掉 */
  var w=Math.min(AUTO.wMax*AUTO.KW,Math.max(AUTO.wMin*AUTO.KW,AUTO_DS/Math.max(1e-9,d)*AUTO.KW));"""

OLD_LWINFO = """  if(lw)lw.textContent=AUTO.w.toFixed(2);"""
NEW_LWINFO = """  if(lw)lw.textContent=(AUTO.w*AUTO.KW).toFixed(2);   /* v9.21：显示真正生效的线宽 */"""

# ── ③ 外鞘三角网格：固定，但 -20% ───────────────────────────────────
OLD_MW = """  ctx.lineWidth=1;
  /* —— 纬圈（环向独立取 64 段，圆才不显棱角）—— */"""
NEW_MW = """  /* v9.21【MESH80】外鞘三角网格：**固定**亮度/线宽（不吃自动曝光），
     但整体比改前的 1 px / 各档 alpha 再低 20% —— 网格只是参照系，不该抢丝团的对比。
     0.80 px 在 DPR=2 下仍是 1.6 物理像素，不会灰成一团虚影。 */
  ctx.lineWidth=0.80;
  /* —— 纬圈（环向独立取 64 段，圆才不显棱角）—— */"""

OLD_RING = """  ctx.strokeStyle=rgb?('rgba('+rgb+',0.16)')
    :(R.dualFlow?(A.light?'rgba(70,74,84,0.26)':'rgba(206,212,222,0.20)')
                :(A.light?'rgba(30,90,150,0.31)':'rgba(120,190,255,0.21)'));"""
NEW_RING = """  ctx.strokeStyle=rgb?('rgba('+rgb+',0.128)')
    :(R.dualFlow?(A.light?'rgba(70,74,84,0.208)':'rgba(206,212,222,0.160)')
                :(A.light?'rgba(30,90,150,0.248)':'rgba(120,190,255,0.168)'));"""

OLD_DIAG = """  ctx.strokeStyle=rgb?('rgba('+rgb+',0.135)')
    :(R.dualFlow?(A.light?'rgba(70,74,84,0.21)':'rgba(206,212,222,0.155)')
                :(A.light?'rgba(30,90,150,0.27)':'rgba(120,190,255,0.185)'));"""
NEW_DIAG = """  ctx.strokeStyle=rgb?('rgba('+rgb+',0.108)')
    :(R.dualFlow?(A.light?'rgba(70,74,84,0.168)':'rgba(206,212,222,0.124)')
                :(A.light?'rgba(30,90,150,0.216)':'rgba(120,190,255,0.148)'));"""

EDITS = [
    ("1 影子缓冲", OLD_SYM, NEW_SYM),
    ("1 早退恢复", OLD_R1, NEW_R1),
    ("1 末尾恢复", OLD_R2, NEW_R2),
    ("2 亮度目标", OLD_T, NEW_T),
    ("2 线宽前馈", OLD_W, NEW_W),
    ("2 面板读数", OLD_LWINFO, NEW_LWINFO),
    ("3 网格线宽", OLD_MW, NEW_MW),
    ("3 纬圈 alpha", OLD_RING, NEW_RING),
    ("3 斜线 alpha", OLD_DIAG, NEW_DIAG),
]


def main():
    dry = "--dry" in sys.argv
    b = open(P, "rb").read()
    s = b.decode("utf-8")
    print("BEFORE %d B  md5 %s  CRLF %d  LF %d"
          % (len(b), hashlib.md5(b).hexdigest()[:10], b.count(b"\r\n"), b.count(b"\n")))
    if MARK in s:
        print("已打过补丁（找到 %s），退出" % MARK)
        return 0

    bad = 0
    for name, old, new in EDITS:
        n = s.count(old)
        print("  %-14s count=%d" % (name, n))
        if n != 1:
            bad += 1
    if bad:
        print("锚点异常 %d 处，未写入" % bad)
        return 1

    for name, old, new in EDITS:
        s = s.replace(old, new, 1)

    nb = s.encode("utf-8")
    assert OLD_T not in s and "KW:1.15" in s
    assert "0.80;" in s and "0.128" in s and "0.108" in s
    print("AFTER  %d B  md5 %s  LF %d  Δ=%+d"
          % (len(nb), hashlib.md5(nb).hexdigest()[:10], nb.count(b"\n"), len(nb) - len(b)))
    if dry:
        print("--dry：未写入")
        return 0
    with open(P, "r+b") as f:
        f.seek(0)
        f.write(nb)
        f.truncate()
    print("已写入", P)
    return 0


if __name__ == "__main__":
    sys.exit(main())
