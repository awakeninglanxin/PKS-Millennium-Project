# -*- coding: utf-8 -*-
"""补丁178：给 oct/hyp/step 三档接 1mm 寻优（师示 2026-12-12 12:15「给它单独接 1mm 寻优」）。
   ★ 关键根因（CDP 探测 probe_envs.mjs 实证）：新三档是「起点归一的固定包络」，
     p27 的 SH 对它几乎无效（强收窄包络把平移量按比例压掉），p22 靠起点也够不到 1mm（step 最小 2.02）。
     唯一连续单调、六组全覆盖 1mm 的旋钮是「包络强度指数 s」：A(t)→A(t)^s，s↑收窄↑、gapmm↓。
  1) 全局 P22_ENVS/P27_ENVS=1（默认 1 ⇒ 三档曲线逐位不变，补丁177 行为不动）。
  2) newFamAmp 增 s 形参：三档返回 Math.pow(A, s)，s=1 逐位原样。
  3) p27ampAt/p22amp 派发点把 ENVS 传给 newFamAmp。
  4) p27Opt/p22Opt 的新档分支：二分 s 使 egapMM→1mm，锁定档位不变。
  5) 2D 文案显示 s；存档 save/apply 带 envS，导入后不丢。
唯一源：_gen_egd_page.py；全部 rep 放在写 OUT 之前。"""
import io
P = '_gen_egd_page.py'
gen = io.open(P, encoding='utf-8').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if gen.count(MARK) != 1:
    raise SystemExit('[p178 写OUT锚点失败]')
if '_P178_MARK' in gen:
    raise SystemExit('[p178 已注入]')

reps = []

# ---------- 1) 全局变量 ----------
reps.append((
  "var P27_AMP = 'off', P27_P = 1, P27_SH = 0;",
  "var P27_AMP = 'off', P27_P = 1, P27_SH = 0;\nvar P27_ENVS = 1;   /* ★ 补丁178：新三档包络强度指数 s，A(t)^s；默认 1 逐位不变 */",
  'p178-envs27'))
reps.append((
  "var P22_B = 5/3, P22_K = 2/3, P22_M = 2/3, P22_P = 1, P22_AMP = 'pow';",
  "var P22_B = 5/3, P22_K = 2/3, P22_M = 2/3, P22_P = 1, P22_AMP = 'pow';\nvar P22_ENVS = 1;   /* ★ 补丁178：新三档包络强度指数 s，A(t)^s；默认 1 逐位不变 */",
  'p178-envs22'))

# ---------- 2) newFamAmp 增 s 形参 ----------
FAM_OLD = """function newFamAmp(fam,t,tlo){
  var T = 2*Math.PI;
  if (!(t > tlo)) t = tlo + 1e-6;
  if (fam === 'oct'){
    var q = Math.pow(2,t/T)/Math.sqrt(9 + Math.pow(2,4*t/T - 2));
    var q0 = Math.pow(2,tlo/T)/Math.sqrt(9 + Math.pow(2,4*tlo/T - 2));
    return q0 > 1e-12 ? q/q0 : 1;
  }
  if (fam === 'hyp'){
    function h(tt){ return (tlo/tt)*(1 + 0.25*Math.cos(3*Math.PI/4 - tt)*Math.sin(2*tt)); }
    var v = h(t), v0 = h(tlo + 1e-6);
    return (isFinite(v) && isFinite(v0) && v0 > 1e-9 && v > 1e-9) ? v/v0 : 1;
  }
  if (fam === 'step'){
    var idx = Math.floor(t/T), idx0 = Math.floor((tlo + 1e-6)/T);
    return (idx0 + 2)/(idx + 2);
  }
  return 1;
}"""
FAM_NEW = """function newFamAmp(fam,t,tlo,s){
  var T = 2*Math.PI, A = 1;
  if (!(s > 0)) s = 1;                       /* ★ 补丁178：s≤0 视为 1 */
  if (!(t > tlo)) t = tlo + 1e-6;
  if (fam === 'oct'){
    var q = Math.pow(2,t/T)/Math.sqrt(9 + Math.pow(2,4*t/T - 2));
    var q0 = Math.pow(2,tlo/T)/Math.sqrt(9 + Math.pow(2,4*tlo/T - 2));
    A = q0 > 1e-12 ? q/q0 : 1;
  } else if (fam === 'hyp'){
    function h(tt){ return (tlo/tt)*(1 + 0.25*Math.cos(3*Math.PI/4 - tt)*Math.sin(2*tt)); }
    var v = h(t), v0 = h(tlo + 1e-6);
    A = (isFinite(v) && isFinite(v0) && v0 > 1e-9 && v > 1e-9) ? v/v0 : 1;
  } else if (fam === 'step'){
    var idx = Math.floor(t/T), idx0 = Math.floor((tlo + 1e-6)/T);
    A = (idx0 + 2)/(idx + 2);
  }
  if (!(A > 0) || !isFinite(A)) return 1;
  return s === 1 ? A : Math.pow(A, s);       /* ★ 补丁178：包络强度指数 */
}"""
reps.append((FAM_OLD, FAM_NEW, 'p178-famS'))

# ---------- 3) 派发点传 s ----------
reps.append((
  "  if (isNewAmp(fam)) return newFamAmp(fam, t, P27_LO*Math.PI);   /* ★ 补丁177 */",
  "  if (isNewAmp(fam)) return newFamAmp(fam, t, P27_LO*Math.PI, P27_ENVS);   /* ★ 补丁177+178 */",
  'p178-dispatch27'))
reps.append((
  "  if (isNewAmp(P22_AMP)) return newFamAmp(P22_AMP, t, P22_LO*Math.PI);   /* ★ 补丁177 */",
  "  if (isNewAmp(P22_AMP)) return newFamAmp(P22_AMP, t, P22_LO*Math.PI, P22_ENVS);   /* ★ 补丁177+178 */",
  'p178-dispatch22'))

# ---------- 4) 寻优：二分 s 使 egapMM→1mm ----------
OPT27_OLD = "  if (isNewAmp(cur)) return '寻优（' + newAmpName(cur) + '·锁定当前档）：固定解析包络，无额外可调参数；档位不变';   /* ★ 补丁177 */"
OPT27_NEW = """  if (isNewAmp(cur)){   /* ★ 补丁178：二分包络强度 s ⇒ 水路缝 1mm，锁定档位 */
    var loS=0.05, hiS=3.20, midS, gg, sIt, bestS=-1, bestGap=1e9, savS=P27_ENVS;
    for (sIt=0; sIt<30; sIt++){
      midS=(loS+hiS)/2; P27_ENVS=Math.round(midS*1000)/1000;
      gg=egapMM('p27');
      if (!isFinite(gg) || gg<=0){ loS=midS; continue; }   /* 无效(交叉/空)⇒强度不足，抬高 s */
      if (Math.abs(gg-1)<bestGap){ bestGap=Math.abs(gg-1); bestS=P27_ENVS; }
      if (gg>1) loS=midS; else hiS=midS;                    /* s↑⇒gap↓，单调二分 */
    }
    P27_ENVS = bestS>0 ? bestS : savS;
    P27_AMP = cur;
    var gf = egapMM('p27');
    return '寻优（' + newAmpName(cur) + '·锁定当前档）：包络强度 s=' + P27_ENVS.toFixed(2) +
           ' ⇒ 水路缝 ' + (isFinite(gf)?gf.toFixed(2):'—') + 'mm（目标 1.00mm）；档位不变';
  }"""
OPT22_OLD = "  if (isNewAmp(cur)) return '寻优（' + newAmpName(cur) + '·锁定当前档）：固定解析包络，无额外可调参数；档位不变';   /* ★ 补丁177 */"
OPT22_NEW = """  if (isNewAmp(cur)){   /* ★ 补丁178：二分包络强度 s ⇒ 水路缝 1mm，锁定档位 */
    var loS=0.05, hiS=3.20, midS, gg, sIt, bestS=-1, bestGap=1e9, savS=P22_ENVS;
    for (sIt=0; sIt<30; sIt++){
      midS=(loS+hiS)/2; P22_ENVS=Math.round(midS*1000)/1000;
      gg=egapMM('p22');
      if (!isFinite(gg) || gg<=0){ loS=midS; continue; }
      if (Math.abs(gg-1)<bestGap){ bestGap=Math.abs(gg-1); bestS=P22_ENVS; }
      if (gg>1) loS=midS; else hiS=midS;
    }
    P22_ENVS = bestS>0 ? bestS : savS;
    P22_AMP = cur;
    var gf = egapMM('p22');
    return '寻优（' + newAmpName(cur) + '·锁定当前档）：包络强度 s=' + P22_ENVS.toFixed(2) +
           ' ⇒ 水路缝 ' + (isFinite(gf)?gf.toFixed(2):'—') + 'mm（目标 1.00mm）；档位不变';
  }"""
# 两个 old 字符串相同，用带 cur 声明的上下文锚点区分
reps.append((
  "  var cur = P27_AMP;\n" + OPT27_OLD,
  "  var cur = P27_AMP;\n" + OPT27_NEW,
  'p178-opt27-ctx'))
reps.append((
  "  var cur = P22_AMP;\n" + OPT22_OLD,
  "  var cur = P22_AMP;\n" + OPT22_NEW,
  'p178-opt22-ctx'))

# ---------- 5) 2D 文案显示 s ----------
reps.append((
  "  g.fillText('amp ' + (isNewAmp(P22_AMP) ? newAmpName(P22_AMP)",
  "  g.fillText('amp ' + (isNewAmp(P22_AMP) ? (newAmpName(P22_AMP) + ' s=' + P22_ENVS.toFixed(2))",
  'p178-label22'))
reps.append((
  "  g.fillText('amp ' + (isNewAmp(P27_AMP) ? newAmpName(P27_AMP)",
  "  g.fillText('amp ' + (isNewAmp(P27_AMP) ? (newAmpName(P27_AMP) + ' s=' + P27_ENVS.toFixed(2))",
  'p178-label27'))

# ---------- 6) 存档 save/apply 带 envS ----------
reps.append((
  "        {amp:P22_AMP, p:P22_P, txt:r}); } catch (e){}",
  "        {amp:P22_AMP, p:P22_P, envS:P22_ENVS, txt:r}); } catch (e){}   /* ★ 补丁178 */",
  'p178-save22'))
reps.append((
  "        {amp:P27_AMP, p:P27_P, sh:P27_SH, eq0:P27_EQ0, txt:r}); } catch (e){}",
  "        {amp:P27_AMP, p:P27_P, sh:P27_SH, eq0:P27_EQ0, envS:P27_ENVS, txt:r}); } catch (e){}   /* ★ 补丁178 */",
  'p178-save27'))
reps.append((
  "      P22_AMP=s.amp; P22_P=s.p;",
  "      P22_AMP=s.amp; P22_P=s.p;\n      if (typeof s.envS === 'number' && s.envS > 0) P22_ENVS = s.envS;   /* ★ 补丁178 */",
  'p178-apply22'))
reps.append((
  "      P27_AMP=s.amp; P27_P=s.p; P27_SH=s.sh;",
  "      P27_AMP=s.amp; P27_P=s.p; P27_SH=s.sh;\n      if (typeof s.envS === 'number' && s.envS > 0) P27_ENVS = s.envS;   /* ★ 补丁178 */",
  'p178-apply27'))

# ---------- 注入 ----------
block = "\n# ===== 补丁178：oct/hyp/step 三档接 1mm 寻优（包络强度指数 s）=====\n"
for old, new, tag in reps:
    block += "rep(" + repr(old) + ", " + repr(new) + ", '" + tag + "')\n"
block += "_P178_MARK = True\n"
block += "print('  + 补丁178：oct/hyp/step 三档二分包络强度 s⇒水路缝1mm，锁定档位，存档带 envS')\n"

pos = gen.find(MARK)
gen2 = gen[:pos] + block + gen[pos:]
io.open(P, 'w', encoding='utf-8', newline='\n').write(gen2)
print('patched generator p178, +%d bytes, %d reps' % (len(gen2) - len(gen), len(reps)))
