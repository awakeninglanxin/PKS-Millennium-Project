# -*- coding: utf-8 -*-
# 补丁150：板厚法向交轴 —— 逐 θ 截面母线法向（周向恒0）
# 师示：沿法向加厚，向蛋内的法向射线应交于旋转中轴。CDP 实测 arm>0 用 nAt 真曲面法向
# 带强周向分量(nt 0.24~0.34)不交轴；旧母线法向交轴但有台阶。第三路：逐 θ 截面母线法向
# ——每个 θ 用自己的 (dr,dy)=(_rmod[ip,j]-_rmod[im,j], HH[ip,j]-HH[im,j]) 算法向，
# 周向分量恒0(严格交轴)且随 θ 自适应贴合螺旋(无台阶)。arm=0 沿用 QNR/QNY 不变。
# 本脚本在生成器末尾（写 OUT 前）追加三条运行时 rep。
import io
P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(P, 'r', encoding='utf-8', newline='').read()

MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if MARK not in s:
    # 兜底：找最后一个写 OUT
    MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
c = s.count(MARK)
if c != 1:
    raise SystemExit('[写OUT锚点] 命中 %d 次' % c)

BLOCK = r'''
# ======================================================================
# 补丁150（师示 2026-12-11 20:16）：板厚法向向内射线严格交旋转中轴。
#   实测 arm=0 法向周向分量 nt≈0.0003(交轴✓)；arm>0 用补丁149 nAt 真曲面法向
#   nt 0.24~0.34(不交轴✗)。用户公理：法向射线必须交中轴。
#   第三路：逐 θ 截面母线法向 RNR/RNY —— 每个 θ=j 用自己的母线 (dr,dy) 算法向，
#   周向分量恒0(严格交轴) 且随θ自适应贴合螺旋(无台阶)。arm=0 沿用 QNR/QNY。
# ======================================================================
_P150_DECL_OLD = "  var QNR = null, QNY = null;"
_P150_DECL_NEW = ("  var QNR = null, QNY = null;\n"
                  "  /* ★ 补丁150：逐θ截面母线法向缓存 RNR/RNY（径向/轴向，周向恒0=严格交中轴）。 */\n"
                  "  var RNR = null, RNY = null;")
rep(_P150_DECL_OLD, _P150_DECL_NEW, 'p150-decl')

_P150_CALC_OLD = "  var dth = (th1 - th0)/NJ;"
_P150_CALC_NEW = r'''  /* ★ 补丁150：arm>0 逐θ截面母线法向 RNR/RNY。
     每个 θ=j 截面内母线点 (r,y)=(_rmod[i,j],HH[i,j]) 在子午面内；法向 n=sgn·(−dy,dr)/|(dr,dy)|
     只有径向+轴向、周向=0 ⇒ 向内射线严格交中轴。补丁111 只用 θ=0 基线全圈复用（螺旋处错配⇒台阶）；
     这里每 θ 各算一条，既交轴又贴合螺旋。dr→0 尖波处平滑转向 y，不炸。 */
  if (PROF_SRC === 'q' && _rmod){
    RNR = new Float64Array((NI + 1)*NJ); RNY = new Float64Array((NI + 1)*NJ);
    for (i = 0; i <= NI; i++){
      var imr = (i > 0) ? i-1 : 0, ipr = (i < NI) ? i+1 : NI;
      for (j = 0; j < NJ; j++){
        var drr2 = _rmod[ipr*NJ+j] - _rmod[imr*NJ+j];
        var dyy2 = HH[ipr*NJ+j]    - HH[imr*NJ+j];
        var Ln2 = Math.sqrt(drr2*drr2 + dyy2*dyy2);
        if (Ln2 < 1e-12){ RNR[i*NJ+j] = 0; RNY[i*NJ+j] = sgn; }
        else { RNR[i*NJ+j] = -sgn*dyy2/Ln2; RNY[i*NJ+j] = sgn*drr2/Ln2; }
      }
    }
  }
  var dth = (th1 - th0)/NJ;'''
rep(_P150_CALC_OLD, _P150_CALC_NEW, 'p150-calc')

_P150_POS_OLD = ("      if (typeof EQQ_ARM === 'number' && EQQ_ARM > 0){\n"
                 "        var nn = nAt(ii, jj, nnS);\n"
                 "        out[0] = x0 + d*(nn.nr*cth[jj] - nn.nt*sth[jj]);\n"
                 "        out[1] = y0 + d*nn.ny;\n"
                 "        out[2] = z0 + d*(nn.nr*sth[jj] + nn.nt*cth[jj]);\n"
                 "        return out;\n"
                 "      }")
_P150_POS_NEW = ("      /* ★ 补丁150：arm>0 改用逐θ截面母线法向 RNR/RNY（周向=0、严格交中轴）；\n"
                 "         补丁149 的 nAt 真曲面法向虽消台阶但带周向分量、射线擦轴不交，违反师公理。 */\n"
                 "      if (typeof EQQ_ARM === 'number' && EQQ_ARM > 0 && RNR){\n"
                 "        var nr2 = RNR[ii*NJ + jj], ny2 = RNY[ii*NJ + jj];\n"
                 "        out[0] = x0 + d*nr2*cth[jj]; out[1] = y0 + d*ny2; out[2] = z0 + d*nr2*sth[jj];\n"
                 "        return out;\n"
                 "      }")
rep(_P150_POS_OLD, _P150_POS_NEW, 'p150-posat')

print('  + 补丁150：arm>0 板厚走逐θ母线法向 RNR/RNY（周向=0，射线严格交中轴）')

'''
s = s.replace(MARK, BLOCK + MARK)
io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('补丁150 注入完成，生成器字节', len(s.encode('utf-8')))
