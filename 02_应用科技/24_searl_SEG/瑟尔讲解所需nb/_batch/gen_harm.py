# -*- coding: utf-8 -*-
"""批量生成 harmonograph 同族三页（相位12分 / 相位16分 / searl原版）"""
import os, json

BATCH = os.path.dirname(os.path.abspath(__file__))
MATH = r'''/* 阻尼四摆 Harmonograph：x(t), y(t) 见 NB Body */
(function () {
  var H = window.PG_H;
  function pt(t, S) {
    var p = S.phaseStep || 12;
    var ph1 = S.p1 * Math.PI / p, ph2 = S.p2 * Math.PI / p,
        ph3 = S.p3 * Math.PI / p, ph4 = S.p4 * Math.PI / p;
    var x = S.amp * (Math.sin((S.a + S.af) * t + ph1) * Math.exp(-S.xd1 * t) +
                     Math.sin((S.b + S.bf) * t + ph2) * Math.exp(-S.xd2 * t));
    var y = S.amp * (Math.sin((S.c + S.cf) * t + ph3) * Math.exp(-S.yd1 * t) +
                     Math.sin((S.d + S.df) * t + ph4) * Math.exp(-S.yd2 * t));
    return [x, y];
  }
  function curve(S, frac) {
    var T = S.tmax * (frac === undefined ? 1 : frac);
    var N = Math.min(24000, Math.max(1200, Math.floor(T * 3 * Math.max(1, Math.sqrt(S.rec)))));
    var pts = [];
    for (var i = 0; i <= N; i++) pts.push(pt(T * i / N, S));
    return pts;
  }
  function metrics(S) {
    var pts = [], ts = [0, 0.5, 1, 2, 5, 10, 20, 50, 100];
    for (var i = 0; i < ts.length; i++) pts.push(pt(ts[i], S).map(function (v) { return +v.toFixed(9); }));
    return { samples: pts, end: pt(S.tmax, S).map(function (v) { return +v.toFixed(9); }) };
  }
  function draw2d(ctx, W, Hp, S) {
    var frac = S._gif ? (0.08 + 0.92 * S.animT) : 1;
    var pts = curve(S, frac);
    H.draw2d(ctx, W, Hp, [{ pts: pts, rgb: '#6b3fa0', lw: 1.0 }], { pad: 32 });
    if (S.axis) H.axes(ctx, W, Hp);
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('x(t) = amp·[sin((a+af)t+φ1)e^(−xd1 t) + sin((b+bf)t+φ2)e^(−xd2 t)]', 32, 20);
    ctx.fillText('y(t) = amp·[sin((c+cf)t+φ3)e^(−yd1 t) + sin((d+df)t+φ4)e^(−yd2 t)]   t∈[0,' + (S.tmax * frac).toFixed(1) + ']', 32, 38);
  }
  window.PAGE_MATH = { pt: pt, curve: curve, metrics: metrics, draw2d: draw2d };
})();
'''

REF = '''# -*- coding: utf-8 -*-
"""独立黄金基准：阻尼四摆解析式（Python 独立实现，与 math.js 对拍）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
PSTEP = __PSTEP__

def pt(t, st):
    ph = [st['p%d' % i] * math.pi / PSTEP for i in (1, 2, 3, 4)]
    x = st['amp'] * (math.sin((st['a'] + st['af']) * t + ph[0]) * math.exp(-st['xd1'] * t) +
                     math.sin((st['b'] + st['bf']) * t + ph[1]) * math.exp(-st['xd2'] * t))
    y = st['amp'] * (math.sin((st['c'] + st['cf']) * t + ph[2]) * math.exp(-st['yd1'] * t) +
                     math.sin((st['d'] + st['df']) * t + ph[3]) * math.exp(-st['yd2'] * t))
    return [x, y]

def metrics(st):
    ts = [0, 0.5, 1, 2, 5, 10, 20, 50, 100]
    return dict(samples=[[round(v, 9) for v in pt(t, st)] for t in ts],
                end=[round(v, 9) for v in pt(st['tmax'], st)])

CASES = __CASES__
emit(metrics, CASES, tol=1e-7)
'''

P = []
for k, lo, hi, st, lab in [
    ('a', 0, 60, 0.01, 'x 频率 a'), ('b', 0, 60, 0.01, 'x 频率 b'),
    ('c', 0, 60, 0.01, 'y 频率 c'), ('d', 0, 60, 0.01, 'y 频率 d'),
    ('af', -2, 2, 0.01, 'a 微调 af'), ('bf', -2, 2, 0.01, 'b 微调 bf'),
    ('cf', -2, 2, 0.01, 'c 微调 cf'), ('df', -2, 2, 0.01, 'd 微调 df'),
    ('p1', -24, 24, 1, '相位1 (π/' + 'N' + ')'), ('p2', -24, 24, 1, '相位2'),
    ('p3', -24, 24, 1, '相位3'), ('p4', -24, 24, 1, '相位4'),
    ('xd1', 0, 0.1, 0.0005, 'x 阻尼1'), ('xd2', 0, 0.1, 0.0005, 'x 阻尼2'),
    ('yd1', 0, 0.1, 0.0005, 'y 阻尼1'), ('yd2', 0, 0.1, 0.0005, 'y 阻尼2'),
    ('tmax', 1, 144000, 1, '时间 tmax'), ('amp', 0.5, 3, 0.1, '振幅 amp'),
    ('rec', 1, 12, 1, '采样 RecMax'),
]:
    P.append(dict(id=k, label=lab, min=lo, max=hi, step=st, **{'def': 0}, vary=True))
P.append(dict(id='axis', label='显示坐标轴', type='check', **{'def': False}, vary=False))

PAGES = [
    dict(pid='p16_harm12', idx=4, file='harmonogragh_simple_相位12分.html',
         doc='harmonogragh_simple_相位12分_网页版使用与原理说明.md',
         nb='harmonogragh simple 相位12分.nb',
         title='Harmonograph _simple 相位 12 分', zh='harmonograph 相位12分',
         en='phase 1/12', phaseStep=12, tmax=200, amp=1, rec=9,
         desc='四摆阻尼正弦 harmonograph，相位以 π/12 为步进；紫色曲线、PlotRange All。'),
    dict(pid='p17_harm16', idx=5, file='harmonogragh_simple_相位16分.html',
         doc='harmonogragh_simple_相位16分_网页版使用与原理说明.md',
         nb='harmonogragh simple 相位16分.nb',
         title='Harmonograph _simple 相位 16 分', zh='harmonograph 相位16分',
         en='phase 1/16', phaseStep=16, tmax=200, amp=1, rec=9,
         desc='四摆阻尼正弦 harmonograph，相位以 π/16 为步进；紫色曲线、PlotRange All。'),
    dict(pid='p18_harmsearl', idx=6, file='harmonograph searl原版.html',
         doc='harmonograph_searl原版_网页版使用与原理说明.md',
         nb='harmonograph searl原版.nb',
         title='Harmonograph 瑟尔原版（四摆同频 4410）', zh='harmonograph 瑟尔原版',
         en='Searl original', phaseStep=12, tmax=400, amp=2, rec=1,
         desc='瑟尔原版四摆同频 4410、双振幅、tmax=400 的 harmonograph 紫色曲线。'),
]

for pg in PAGES:
    d = os.path.join(BATCH, 'pages', pg['pid'])
    os.makedirs(d, exist_ok=True)
    params = []
    for q in P:
        r = dict(q)
        if r['id'] in ('a', 'b', 'c', 'd'): r['def'] = 4410 if pg['phaseStep'] == 12 and pg['amp'] == 2 else {'a': 1.74, 'b': 8.25, 'c': 3.63, 'd': 6.36}[r['id']]
        elif r['id'] == 'tmax': r['def'] = pg['tmax']
        elif r['id'] == 'amp': r['def'] = pg['amp']
        elif r['id'] == 'rec': r['def'] = pg['rec']
        elif r['id'] == 'p1': r['def'] = 6  # π/2 in π/12 units
        elif r['id'] == 'p2': r['def'] = 18  # 3π/2
        elif r['id'] == 'p3': r['def'] = 0
        elif r['id'] == 'p4': r['def'] = 12  # π
        if r['id'].startswith('p') and len(r['id']) == 2:
            r['label'] = r['label'] + ' (π/' + str(pg['phaseStep']) + ')'
        if r['id'] in ('a', 'b', 'c', 'd') and pg['amp'] == 2: r['max'] = 20000; r['step'] = 1
        params.append(r)
    spec = dict(
        nb=pg['nb'], file=pg['file'], doc=pg['doc'], title=pg['title'],
        zh=pg['zh'], en=pg['en'], sub='四摆阻尼正弦参数化复刻 · 相位步进 π/' + str(pg['phaseStep']),
        formula='x(t)=amp·[sin((a+af)t+φ₁)e^(−xd₁t)+sin((b+bf)t+φ₂)e^(−xd₂t)]，'
                'y(t)=amp·[sin((c+cf)t+φ₃)e^(−yd₁t)+sin((d+df)t+φ₄)e^(−yd₂t)]',
        tips=pg['desc'], notes=pg['desc'], desc=pg['desc'],
        keys='harmonograph 相位 分 阻尼 正弦 四摆 紫色 瑟尔 4410 ' + pg['en'],
        tech='纯 2D Canvas', mode='2d', orbit=False, duration=16,
        params=params, presets=[{'name': '原版默认', 'values': {q['id']: q['def'] for q in params}}],
        gifGroups=[{'tag': 'g_def', 'state': {q['id']: q['def'] for q in params}}],
    )
    # 把 phaseStep 加入 params（vary=false）
    spec['params'].insert(0, dict(id='phaseStep', label='相位步进分母', type='select',
                                  options=[{'value': 12, 'label': 'π/12'}, {'value': 16, 'label': 'π/16'}],
                                  **{'def': pg['phaseStep']}, vary=False))
    json.dump(spec, open(os.path.join(d, 'spec.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(d, 'math.js'), 'w', encoding='utf-8').write(MATH)
    base = {q['id']: q['def'] for q in spec['params']}
    cases = [('default', base), ('t=0', dict(base, tmax=1)),
             ('no_damp', dict(base, xd1=0, xd2=0, yd1=0, yd2=0)),
             ('shift_phase', dict(base, p1=base['p1'] + 3, p4=base['p4'] + 2))]
    ref = REF.replace('__PSTEP__', str(pg['phaseStep'])).replace('__CASES__', repr(cases))
    open(os.path.join(d, 'ref.py'), 'w', encoding='utf-8').write(ref)
    print('GEN', pg['pid'])
