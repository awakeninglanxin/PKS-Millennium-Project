# -*- coding: utf-8 -*-
"""给 _z_trex10.js 加声学判据（第 11 组）并把画布数改成 8"""
P = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\25_keely\_check\_z_trex10.js"
s = open(P, "r", encoding="utf-8").read()

s = s.replace("=== 1. 7 张画布渲染 ===", "=== 1. 8 张画布渲染 ===")
s = s.replace("var cvIds = ['cvSec', 'cvFrac', 'cvFab', 'cvSkin', 'cvZ', 'cvX', 'cvNum'];",
              "var cvIds = ['cvSec', 'cvFrac', 'cvFab', 'cvSkin', 'cvLong', 'cvZ', 'cvX', 'cvNum'];")

NEW = r'''  /* ---------- 11 声学：轴向并联等效 + 相位跑偏（独立推导） ---------- */
  console.log('\n=== 11. 声学：轴向并联等效与相位跑偏 ===');
  /* 独立按 Voigt 并联算：E_eq = Sum(f_i*E_i)，f_i = 环面积/外径圆面积
     与页面实现无关（页面是硬编码数值 + 表格文本），判据独立推导 */
  var vr = {
    Ag: Math.sqrt(SND.Ag.E / SND.Ag.rho),
    Pt: Math.sqrt(SND.Pt.E / SND.Pt.rho),
    Au: Math.sqrt(SND.Au.E / SND.Au.rho)
  };
  var rAg = 0.500, rPt = 0.693, rAu = 0.866;
  var aT = Math.PI * rAu * rAu;
  var fv = {
    Ag: (Math.PI * rAg * rAg) / aT,
    Pt: (Math.PI * (rPt * rPt - rAg * rAg)) / aT,
    Au: (Math.PI * (rAu * rAu - rPt * rPt)) / aT
  };
  var Eeq = fv.Ag * SND.Ag.E + fv.Pt * SND.Pt.E + fv.Au * SND.Au.E;
  var rEq = fv.Ag * SND.Ag.rho + fv.Pt * SND.Pt.rho + fv.Au * SND.Au.rho;
  var vEq = Math.sqrt(Eeq / rEq), ZEq = rEq * vEq;
  var ZAg = SND.Ag.rho * vr.Ag;
  console.log('    独立(Voigt): E_eq ' + (Eeq / 1e9).toFixed(2) + ' GPa | rho ' + rEq.toFixed(0)
    + ' | v ' + vEq.toFixed(1) + ' m/s | Z/Z_Ag ' + (ZEq / ZAg * 100).toFixed(2) + '%');
  ck('并联等效模量 ≈ 107.66 GPa（页面表）', near(Eeq / 1e9, 107.66, 0.002), (Eeq / 1e9).toFixed(2));
  ck('并联等效密度 ≈ 17023 kg/m3（页面表）', near(rEq, 17023, 0.002), rEq.toFixed(0));
  ck('并联等效声速 ≈ 2514.8 m/s（页面表）', near(vEq, 2514.8, 0.002), vEq.toFixed(1));
  ck('等效声抗升到纯银 145.1%（页面表）', near(ZEq / ZAg * 100, 145.1, 0.004),
     (ZEq / ZAg * 100).toFixed(2) + '%');
  ck('等效声速降到纯银 89.4%（页面表）', near(vEq / vr.Ag * 100, 89.4, 0.004),
     (vEq / vr.Ag * 100).toFixed(2) + '%');

  var dInv = Math.abs(1 / vr.Au - 1 / vr.Ag);
  var Lp = function (f) { return 1 / (2 * f * dInv); };
  var LP = [Lp(20000) * 1000, Lp(180000) * 1000, Lp(1620000) * 1000];
  console.log('    独立: 反相长度 ' + LP.map(function (x) { return x.toFixed(2); }).join(' / ') + ' mm');
  ck('20 kHz 反相长度 ≈ 180 mm', near(LP[0], 180.16, 0.01), LP[0].toFixed(2) + ' mm');
  ck('180 kHz 反相长度 ≈ 20 mm', near(LP[1], 20.02, 0.01), LP[1].toFixed(2) + ' mm');
  ck('1.62 MHz 反相长度 ≈ 2.22 mm', near(LP[2], 2.22, 0.02), LP[2].toFixed(2) + ' mm');
  ck('金比银慢 28.1%', near((1 - vr.Au / vr.Ag) * 100, 28.1, 0.01),
     ((1 - vr.Au / vr.Ag) * 100).toFixed(2) + '%');
  ck('Ag↔Pt 声速差 < 1%（同速异密度）', Math.abs(vr.Ag - vr.Pt) / vr.Ag < 0.01,
     ((vr.Ag - vr.Pt) / vr.Ag * 100).toFixed(2) + '%');

  var txt = await page.evaluate(function () { return document.body.innerText; });
  ck('页面 §5.4 已写入并联等效表（107.66 / 2514.8 同现）',
     txt.indexOf('107.66') >= 0 && txt.indexOf('2514.8') >= 0,
     txt.indexOf('107.66') + ' / ' + txt.indexOf('2514.8'));
  ck('能量透射列已修正为 1−R（88.38 / 95.51 / 98.06）',
     txt.indexOf('88.38%') >= 0 && txt.indexOf('95.51%') >= 0 && txt.indexOf('98.06%') >= 0,
     '三值齐备');
  ck('已引用 SVP「Superconducting wire」与「acoustic introductory impulse」原文',
     txt.indexOf('Superconducting wire') >= 0 && txt.indexOf('acoustic introductory impulse') >= 0,
     '两条原文均在');
  ck('正文已无转义残留（反斜杠引号计数为 0）',
     txt.indexOf('\\"') < 0, '残留 ' + (txt.split('\\"').length - 1) + ' 处');

  /* ---------- 12 截图 ---------- */'''

s = s.replace("  /* ---------- 11 截图 ---------- */", NEW, 1)
s = s.replace("  await shot('cvNum', 150, '_t10_num.png');",
              "  await shot('cvNum', 150, '_t10_num.png');\r\n  await shot('cvLong', 170, '_t10_long.png');")
s = s.replace("console.log('\\n截图：_t10_full.png / _t10_sec.png / _t10_skin.png / _t10_fab.png / _t10_x.png / _t10_num.png');",
              "console.log('\\n截图：_t10_full.png / _t10_sec.png / _t10_skin.png / _t10_fab.png / _t10_x.png / _t10_num.png / _t10_long.png');")

open(P, "w", encoding="utf-8").write(s)
print("ok, 长度", len(s))
print("cvLong 入列:", "'cvLong'" in s)
print("第 11 组:", "=== 11. 声学" in s)
print("第 12 截图:", "---------- 12 截图 ----------" in s)
