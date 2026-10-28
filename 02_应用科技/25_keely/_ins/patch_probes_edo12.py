# -*- coding: utf-8 -*-
"""更新四个引用旧「谐波」按钮的探针 → 改用「12 平均律（白键）」。"""
import io, os

D = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/25_keely/_check/'

def patch(fn, pairs):
    p = D + fn
    b = open(p, 'rb').read()
    crlf = b.count(b'\r\n')
    s = b.decode('utf-8').replace('\r\n', '\n')
    for tag, a, c in pairs:
        n = s.count(a)
        assert n == 1, '[%s/%s] 锚点 %d 次' % (fn, tag, n)
        s = s.replace(a, c, 1)
        print('  ✓ %-12s %s' % (fn, tag))
    out = s.replace('\n', '\r\n') if crlf else s
    io.open(p, 'w', encoding='utf-8', newline='').write(out)

patch('_z_pure.js', [
    ('⑦ 12平均律对照档',
"""  /* ⑦ 谐波档也应精确闭合（整数比） */
  await page.evaluate(function(){document.getElementById('bTuneHarm').click();});
  await sleep(400);
  var r4=await rd();
  ck('⑦ 谐波 1:2…:7 档残差 ≈ 0', parseFloat(r4.p2)<1e-12, r4.p2+' | '+r4.p1);""",
"""  /* ⑦ 12 平均律（白键）档：含无理比 ⇒ 残差【必须非零】（本档就是对照反例） */
  await page.evaluate(function(){document.getElementById('bTune12edo').click();});
  await sleep(400);
  var r4=await rd();
  ck('⑦ 12 平均律（白键）档残差【非零】（无理音程的必然结果）',
     parseFloat(r4.p2)>1e-6, r4.p2+' | '+r4.p1);
  /* ⑦-b 七音 = 2^(s/12)·256（独立算，不抄页面） */
  var s12=[0,2,4,5,7,9,11].map(function(sv){return Math.pow(2,sv/12)*256;});
  ck('⑦-b 七音 = 钢琴白键 C D E F G A B（独立 2^(s/12)·256）',
     r4.nm7.join(',')==='C,D,E,F,G,A,B' &&
     r4.n7.every(function(v,i){return Math.abs(parseFloat(v)-s12[i])<0.15;}),
     '独立 '+s12.map(function(f){return f.toFixed(2);}).join(', ')+' | 页面 '+r4.n7.join(', '));"""),
])

patch('_z_tubes.js', [
    ('③ 12平均律',
"""  /* ③ 谐波 1:2..7 */
  await page.evaluate(function(){document.getElementById('bTuneHarm').click();});
  await sleep(250);
  var t2=await tubes();
  var harm=[1,2,3,4,5,6,7].map(function(k){return k*256;});
  ck('③ 谐波 1:2…:7 = '+harm.join(','),
     harm.every(function(f,i){return Math.abs(parseFloat(t2.n7[i].txt)-f)<0.15;}),
     '页面 '+t2.n7.map(function(u){return u.txt;}).join(', '));""",
"""  /* ③ 12 平均律（白键）C D E F G A B —— 半音数 0 2 4 5 7 9 11 */
  await page.evaluate(function(){document.getElementById('bTune12edo').click();});
  await sleep(250);
  var t2=await tubes();
  var edo=[0,2,4,5,7,9,11].map(function(sv){return Math.pow(2,sv/12)*256;});
  ck('③ 12 平均律（白键）= '+edo.map(function(f){return f.toFixed(1);}).join(','),
     edo.every(function(f,i){return Math.abs(parseFloat(t2.n7[i].txt)-f)<0.15;}),
     '页面 '+t2.n7.map(function(u){return u.txt;}).join(', '));
  ck('③ 七个频率互不相同', new Set(t2.n7.map(function(u){return u.txt;})).size===7, '');"""),
])

patch('_z_rms.js', [
    ('用例改 12平均律',
"""    {tag:'谐波 1:2:…:7（7 个不同频率）', link:true, ratios:[1,2,3,4,5,6,7],
     prep:async function(){await setChk('cWavLink',true); await clk('bTuneHarm');}},""",
"""    {tag:'12 平均律（白键）C D E F G A B（7 个不同频率）', link:true,
     ratios:[0,2,4,5,7,9,11].map(function(sv){return Math.pow(2,sv/12);}),
     prep:async function(){await setChk('cWavLink',true); await clk('bTune12edo');}},"""),
])

patch('_z_redraw_all.js', [
    ('调律按钮改 12平均律',
"""  await probe('图3b','调律 bTuneHarm','cvPinto',clk('bTuneHarm'));""",
"""  await probe('图3b','调律 bTune12edo','cvPinto',clk('bTune12edo'));"""),
])

print('done')
