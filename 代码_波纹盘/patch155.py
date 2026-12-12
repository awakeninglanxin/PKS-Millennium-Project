# -*- coding: utf-8 -*-
"""补丁155：p27Opt 一键寻优纳入 eqvol 等体积族（起点 t0 也参与搜索）
老师问「这些寻优算法功能是否还有用？能否基于截图（寻优按钮）继续优化」。
缺口：补丁152 新增的 eqvol 族不在 p27Opt 的 fams=['pow','exp'] 里 ⇒ 一键寻优选不到等体积解。
修法：把评分循环抽成 tryAmp(fam,p)，pow/exp 扫 p、eqvol 扫起点 t0（临时设 P27_EQ0），
     评分口径（收窄 taper + sK≥0.2 门槛）与 SH 解算完全不变。
      相碰判据仍是 2D 截面 g>0（与 3D 带板厚实体的落差已在数学文档 §4 说明，
      本次不动评分语义，只扩搜索族，避免改变现有寻优结果）。
"""
import io
GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
OLD_FN = r'E:/Temp/eggfig/p27Opt_old.txt'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
old = io.open(OLD_FN, 'r', encoding='utf-8').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(MARK) == 1

NEW = r'''function p27Opt(){
  var tlo = P27_LO*Math.PI, thi = P27_T*Math.PI, i, t, q;
  if (tlo < 2*Math.PI*(1 + 1e-6)) tlo = 2*Math.PI*(1 + 1e-6);
  if (!(thi > tlo + 0.2)) thi = tlo + 0.2;
  var NS = 240, g = [], ts = [], cnt = 0, gminRaw = 1e9;
  for (i = 0; i <= NS; i++){
    t = tlo + (thi - tlo)*i/NS; q = p27sec(t, P27_N, P27_M);
    ts.push(t);
    if (!q){ g.push(NaN); continue; }
    g.push(q.b - q.a); cnt++;
    if (g[i] < gminRaw) gminRaw = g[i];
  }
  if (!cnt) return '寻优失败：这个 t 区间没有有效点（把 t 下限抬过 2π）';

  /* 解 SH：把最小缝抬到平均缝的 12% */
  var SH = Math.max(0, -gminRaw/2), it, mn, mean, v;
  for (it = 0; it < 6; it++){
    mn = 1e9; mean = 0;
    for (i = 0; i <= NS; i++){
      if (!isFinite(g[i])) continue;
      v = g[i] + 2*SH; if (v < mn) mn = v; mean += v;
    }
    mean /= cnt;
    if (mn >= 0.12*mean) break;
    SH += (0.12*mean - mn)/2;
  }

  /* ★ 补丁155：评分循环抽成 tryAmp(fam,p) —— pow/exp 扫 p，eqvol 扫起点 t0。
     评分口径（收窄 taper + sK≥0.2 门槛）与 SH 解算完全沿用原版，不改语义。 */
  function tryAmp(fam, p){
    var mn2 = 1e9, mx2 = -1e9, gI = 0, nI = 0, gO = 0, nO = 0, i2, A, v2;
    for (i2 = 0; i2 <= NS; i2++){
      if (!isFinite(g[i2])) continue;
      A = (fam === 'eqvol') ? p27AmpEq(ts[i2]) : p27ampAt(ts[i2], fam, p);
      v2 = (g[i2] + 2*SH)*A;
      if (v2 < mn2) mn2 = v2;
      if (v2 > mx2) mx2 = v2;
      if (i2 < NS*0.1){ gI += v2; nI++; }
      if (i2 > NS*0.9){ gO += v2; nO++; }
    }
    if (!(mn2 > 0) || !(mx2 > 0)) return null;
    gI /= Math.max(1, nI); gO /= Math.max(1, nO);
    var taper = (gO > 1e-12) ? gI/gO : 999;
    var sK = Math.min(1, mn2/(0.45*mx2));
    if (sK < 0.20) return null;
    return { sc: taper, fam: fam, p: p, SH: SH, mn: mn2, mx: mx2, taper: taper };
  }

  var best = null, c, fams = ['pow', 'exp'], fi, p;
  /* pow / exp：原 p 网格 */
  for (fi = 0; fi < 2; fi++)
    for (p = 0.10; p <= 2.001; p += 0.05){
      c = tryAmp(fams[fi], p);
      if (c && (!best || c.sc > best.sc)) best = c;
    }
  /* ★ 补丁155：eqvol —— 扫起点 t0（临时改 P27_EQ0，算完还原）。
     起点从 tlo 到 thi 取 25 档；每档的 p27AmpEq 会自动用 t0 归一化。 */
  var saveEQ = P27_EQ0, e0, e0i, e0best = null;
  for (e0i = 0; e0i <= 24; e0i++){
    e0 = tlo + (thi - tlo)*(0.05 + 0.9*e0i/24);
    P27_EQ0 = e0/Math.PI;
    c = tryAmp('eqvol', 1);
    if (c && !e0best){ e0best = {e0: P27_EQ0, c: c}; break; }   /* 等体积只需一个合法起点：每档体积恒等 */
  }
  P27_EQ0 = saveEQ;
  if (e0best){
    c = e0best.c;
    if (!best || c.sc >= best.sc) best = {sc:c.sc, fam:'eqvol', p:1, SH:SH, mn:c.mn, mx:c.mx, taper:c.taper, eq0:e0best.e0};
  }
  if (!best) return '寻优失败：这个 t 区间压不平（试把 t 上限调小，或 n 调小）';

  P27_AMP = best.fam;
  P27_P   = Math.round(best.p*100)/100;
  P27_SH  = Math.ceil(best.SH*100)/100;   /* 向上取整：宁宽一丝，不留贴死 */
  if (best.fam === 'eqvol' && typeof best.eq0 === 'number') P27_EQ0 = best.eq0;
  var famTxt = best.fam === 'pow' ? '幂律' : (best.fam === 'eqvol' ? '等体积' : '指数');
  return '寻优：amp=' + famTxt + ' p=' + P27_P.toFixed(2) +
         (best.fam === 'eqvol' ? ' 起点 ' + P27_EQ0.toFixed(2) + 'π' : '') +
         ' · 间距 ' + P27_SH.toFixed(2) + ' ⇒ 最小缝 ' + best.mn.toFixed(2) +
         ' / 最大 ' + best.mx.toFixed(2) + '，收窄 ' + best.taper.toFixed(1) + '×（收敛度最大·最小缝≥20%·交叉 0）';
}'''

lines = ["# ===== 补丁155（师示「寻优能否继续优化」）：p27Opt 纳入 eqvol 等体积族 =====",
         "rep(%s,\n    %s, 'p155-opt')" % (repr(old), repr(NEW)),
         "print('  + 补丁155：p27Opt 一键寻优纳入 eqvol 族（扫起点 t0，评分口径不变）')", ""]
BLOCK = "\n".join(lines) + "\n"
s = s.replace(MARK, BLOCK + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('[补丁155] 追加完成，old', len(old), 'new', len(NEW))
