# -*- coding: utf-8 -*-
"""_probe_v9_vlaw.py —— v9.40「⑥ 三层速度律 6 档」验收（2026-11-02 21:4x）

背景：老师点名把 seg_orbit_spin.html 的 6 档速度律搬进蛋外鞘，让
      「SEG 三层 ⟷ koilon 涡球」共用同一条 ω(ρ) 定则在同一个界面里可见。
判据（Python 独立复算解析解 vs DOM 实际渲染文字）：
  ① ⑥ 段存在、#selVlaw 恰 6 个 option、默认 p15
  ② 逐档（6 档）表格 ω / v / ω_self 三行 × 3 层，与复算逐位一致
  ③ 反算 p 与该档标称值一致（p0/p1/p15/p2 四档）
  ④ p=2 与 peq **端点值完全相同**（证明「反算 p 不辨中间层」是真的）
  ⑤ p=2 判「非等比」、peq 判「每级等比」、p0 判「三层同速」、ramp 判「每级等比 base」
  ⑥ ramp 档出现 base 滑条，改 base ⟹ ω 变、且 ω_中/ω_内 = base
  ⑦ r_out 改 1.28 ⟹ ⑥ 表随 ρ 刷新，与复算对拍
  ⑧ 方案档（mode=1，ρ 非等分）也能出数且与复算对拍
  ⑨ 展开 ⑥ 后拖 r_out ⟹ ⑥ 仍保持展开（v9.40 的 details 态保持）
  ⑩ 无 JS 异常、无横向滚动
"""
import json
import math
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _cdp import CDP  # noqa: E402

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'

OK, BAD = [], []


def A(c, m, d=''):
    (OK if c else BAD).append(m)
    print(('  ok   ' if c else '  FAIL ') + m + (('   ' + str(d)) if d else ''))


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def serve(root, port):
    h = partial(SimpleHTTPRequestHandler, directory=root)
    httpd = ThreadingHTTPServer(('127.0.0.1', port), h)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def ws_url(port, tries=90):
    for _ in range(tries):
        try:
            raw = urllib.request.urlopen('http://127.0.0.1:%d/json/list' % port, timeout=1).read()
            for t in json.loads(raw):
                if t.get('type') == 'page' and t.get('url', '') != 'about:blank':
                    return t['webSocketDebuggerUrl']
        except Exception:
            pass
        time.sleep(0.25)
    return None


# ---------------------------------------------------------------- 参考实现（Python）
VLAW_P = {'p0': 0.0, 'p1': 1.0, 'p15': 1.5, 'p2': 2.0}


def ref_layer_speed(law, i, r, base=2.5):
    if law == 'ramp':
        return base ** i
    if law == 'peq':
        return ((r[0] / r[-1]) ** (2.0 / (len(r) - 1))) ** i
    return (r[0] / r[i]) ** VLAW_P[law]


def ref_table(law, r, N, base=2.5):
    om = [ref_layer_speed(law, i, r, base) for i in range(3)]
    lin = [om[i] * r[i] for i in range(3)]
    omS = [(N[i] + 1) * om[i] for i in range(3)]
    q1, q2, qo = om[1] / om[0], om[2] / om[1], om[2] / om[0]
    pEff = math.log(om[2] / om[0]) / math.log(r[0] / r[2]) if (om[0] > 0 and om[2] > 0 and r[2] > r[0]) else float('nan')
    return dict(om=om, lin=[v / lin[0] for v in lin], omS=[v / omS[0] for v in omS],
                q1=q1, q2=q2, qo=qo, pEff=pEff, sq=(r[0] / r[2]) ** 2)


# ---------------------------------------------------------------- DOM
READ = r"""
(function(){
  var out={},E=window.__egg;
  var des=[].slice.call(document.querySelectorAll('#sout details.segd'));
  out.nd=des.length;
  out.titles=des.map(function(d){var s=d.querySelector('summary');return s?s.textContent.trim():'';});
  out.opens=des.map(function(d){return d.open;});
  var sel=document.getElementById('selVlaw');
  out.sel=sel?{n:sel.options.length,val:sel.value,
               txt:[].slice.call(sel.options).map(function(o){return o.textContent.trim();})}:null;
  var rng=document.getElementById('vlawBase');
  out.ramp={has:!!rng, val:rng?parseFloat(rng.value):null};
  out.modeJS=(E&&E.VLAW)?E.VLAW.mode:null;
  /* ⑥ 段内的表格 + 比值行 + 判据文字 */
  var d6=des[des.length-1];
  out.d6txt=d6?d6.textContent.replace(/\s+/g,' ').trim():null;
  var t6=d6?d6.querySelector('table.tbl'):null;
  out.t6=null;
  if(t6){
    var rows=[],trs=t6.querySelectorAll('tr');
    for(var i=0;i<trs.length;i++){
      var cs=trs[i].querySelectorAll('th,td'),rr=[];
      for(var j=0;j<cs.length;j++)rr.push(cs[j].textContent.trim());
      rows.push(rr);
    }
    out.t6=rows;
  }
  var wrs=d6?d6.querySelectorAll('.wr'):[];
  out.wr=[];
  for(var k=0;k<wrs.length;k++){
    var kk=wrs[k].querySelector('.k'),vv=wrs[k].querySelector('.v');
    out.wr.push([kk?kk.textContent.trim():'',vv?vv.textContent.trim():'']);
  }
  var subs=d6?d6.querySelectorAll('.sub'):[];
  out.subs=[];
  for(var m=0;m<subs.length;m++)out.subs.push(subs[m].textContent.replace(/\s+/g,' ').trim());
  try{var q=E.segCalc();out.r=q.r.slice();out.N=q.N.slice();}catch(e){out.r=null;}
  var so=document.getElementById('sSRO'),dm=document.getElementById('selSDes');
  out.rout=so?parseFloat(so.value):null;
  out.mode=dm?parseInt(dm.value,10):null;
  out.hscroll=document.body.scrollWidth-document.body.clientWidth;
  out.err=window.__err||null;
  return out;
})()
"""

SETLAW = r"""
(function(){
  var s=document.getElementById('selVlaw');
  if(!s)return {fatal:'no #selVlaw'};
  s.value='%s'; s.dispatchEvent(new Event('change',{bubbles:true}));
  return {v:s.value};
})()
"""

SETBASE = r"""
(function(){
  var r=document.getElementById('vlawBase');
  if(!r)return {fatal:'no #vlawBase'};
  r.value='%s'; r.dispatchEvent(new Event('input',{bubbles:true}));
  return {v:r.value};
})()
"""

SETROUT = r"""
(function(){
  var s=document.getElementById('sSRO');
  if(!s)return {fatal:'no #sSRO'};
  s.value='%s'; s.dispatchEvent(new Event('input',{bubbles:true}));
  s.dispatchEvent(new Event('change',{bubbles:true}));
  return {v:s.value};
})()
"""

SETMODE = r"""
(function(){
  var s=document.getElementById('selSDes');
  if(!s)return {fatal:'no #selSDes'};
  s.value='%s'; s.dispatchEvent(new Event('change',{bubbles:true}));
  return {v:s.value};
})()
"""

OPEN6 = r"""
(function(){
  var d=document.querySelectorAll('#sout details.segd');
  var e=d[d.length-1]; if(e)e.open=true;
  return d.length;
})()
"""


def num(txt):
    try:
        return float(txt)
    except Exception:
        return float('nan')


def close(a, b, tol):
    return abs(a - b) <= tol


def check_tbl(d, law, tag, N_expect):
    """把 ⑥ 表与 Python 复算对拍"""
    t6 = d.get('t6')
    if not t6 or len(t6) != 5:
        A(False, '%s ⑥ 表 5 行（表头 + 4 行量）' % tag, '%d 行' % (len(t6) if t6 else 0))
        return
    A(True, '%s ⑥ 表 5 行' % tag)
    r = d['r']
    ref = ref_table(law, r, N_expect, d.get('ramp', {}).get('val') or 2.5)
    rows = {t6[i][0]: [num(x) for x in t6[i][1:]] for i in range(1, 5)}
    # 行键：'ρ / m' / 'ω / ω内' / 'v=ωρ / v内' / 'ω自∝(n+1)ω'
    key_om = [k for k in rows if k.startswith('ω / ω')]
    key_v = [k for k in rows if k.startswith('v=')]
    key_s = [k for k in rows if k.startswith('ω自') or '∝(n+1)' in k]
    okr = True
    if key_om:
        got = rows[key_om[0]]
        okr = all(close(got[i], ref['om'][i], 6e-4) for i in range(3))
        A(okr, '%s ② ω 三档与复算一致' % tag,
          '表 ' + ' / '.join('%.4f' % v for v in got) + '  算 ' + ' / '.join('%.4f' % v for v in ref['om']))
    else:
        A(False, '%s ② 找不到 ω 行' % tag, list(rows))
    if key_v:
        got = rows[key_v[0]]
        okv = all(close(got[i], ref['lin'][i], 6e-4) for i in range(3))
        A(okv, '%s ② v=ωρ 归一三档与复算一致' % tag,
          '表 ' + ' / '.join('%.4f' % v for v in got) + '  算 ' + ' / '.join('%.4f' % v for v in ref['lin']))
    if key_s:
        got = rows[key_s[0]]
        oks = all(close(got[i], ref['omS'][i], 6e-4) for i in range(3))
        A(oks, '%s ② ω_self∝(n+1)ω 归一三档与复算一致' % tag,
          '表 ' + ' / '.join('%.4f' % v for v in got) + '  算 ' + ' / '.join('%.4f' % v for v in ref['omS']))
    # 比值行
    wr = dict((k, v) for k, v in d.get('wr', []))
    keyq = [k for k in wr if k.startswith('ω 中/内')]
    if keyq:
        parts = [num(x) for x in wr[keyq[0]].replace('·', ' ').split()]
        okq = (len(parts) == 3 and close(parts[0], ref['q1'], 6e-4)
               and close(parts[1], ref['q2'], 6e-4) and close(parts[2], ref['qo'], 6e-4))
        A(okq, '%s ② 比值 ω 中/内·外/中·外/内 一致' % tag,
          '表 ' + wr[keyq[0]] + '  算 %.4f · %.4f · %.4f' % (ref['q1'], ref['q2'], ref['qo']))
    else:
        A(False, '%s ② 找不到比值行' % tag, list(wr))
    keyp = [k for k in wr if k.startswith('反算 p')]
    if keyp:
        gotp = num(wr[keyp[0]])
        okp = (math.isnan(ref['pEff']) and math.isnan(gotp)) or close(gotp, ref['pEff'], 6e-3)
        A(okp, '%s ② 反算 p 与复算一致' % tag, '表 %s / 算 %.4f' % (wr[keyp[0]], ref['pEff']))
    keysq = [k for k in wr if '(ρ内/ρ外)²' in k]
    if keysq:
        oksq = close(num(wr[keysq[0]]), ref['sq'], 6e-4)
        A(oksq, '%s ② 平方律目标 (ρ内/ρ外)² 一致' % tag, '表 %s / 算 %.4f' % (wr[keysq[0]], ref['sq']))
    return ref


def main():
    port, cdp = free_port(), free_port()
    serve(ROOT, port)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_vlaw_prof')
    proc = subprocess.Popen(
        [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
         '--no-default-browser-check', '--hide-scrollbars',
         '--remote-debugging-port=%d' % cdp, '--window-size=1400,900',
         '--user-data-dir=' + prof, 'http://127.0.0.1:%d/%s' % (port, PAGE)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ws = ws_url(cdp)
        if not ws:
            print('FATAL 拿不到 CDP'); return 2
        c = CDP(ws)
        time.sleep(3.6)
        # 展开参数面板（#panel 默认 display:none）
        c.ev("(function(){var p=document.getElementById('panel');"
             "if(p&&getComputedStyle(p).display==='none'){var b=document.getElementById('tog');if(b)b.click();}"
             "return p?getComputedStyle(p).display:'no-panel';})()")
        time.sleep(1.4)
        d = c.ev(READ)
        if not d:
            print('FATAL READ 空'); return 2

        print('=' * 86)
        print('① 结构与默认档')
        print('=' * 86)
        A(d['nd'] == 6, '① #sout 里恰 6 个折叠段', '%d 个' % d['nd'])
        A(any('⑥' in t and '速度律' in t for t in d['titles']),
          '① 第 6 段标题含「⑥ 三层速度律」', d['titles'][-1] if d['titles'] else '')
        sel = d['sel']
        A(sel is not None and sel['n'] == 6, '① #selVlaw 有 6 个 option', sel['n'] if sel else None)
        A(sel is not None and sel['val'] == 'p15', '① 默认档 = p15（开普勒，与 koilon 同源）',
          sel['val'] if sel else None)
        want = ['p15', 'ramp', 'p2', 'p1', 'p0', 'peq']
        A(sel is not None and sel['val'] in want, '① 默认档在 6 档之内')
        A(sel is not None and any('koilon' in t for t in sel['txt']),
          '① 选项文案标出了 koilon 关联', [t for t in (sel['txt'] or []) if 'koilon' in t][:1])

        print()
        print('=' * 86)
        print('② 逐档数值对拍（r_out=%.2f ⟹ ρ = %s m）' % (d['rout'], ' / '.join('%.3f' % v for v in d['r'])))
        print('=' * 86)
        for law in want:
            if law != 'p15':
                c.ev(SETLAW % law); time.sleep(0.7)
            dd = c.ev(READ)
            A(dd.get('modeJS') == law, '[%s] __egg.VLAW.mode 同步（内部态，不只 DOM）' % law,
              dd.get('modeJS'))
            check_tbl(dd, law, '[%s]' % law, dd['N'])
            print()

        print('=' * 86)
        print('③ 判据文字（能不能区分 p=2 与 peq）')
        print('=' * 86)
        seen = {}
        for law in ['p2', 'peq', 'p0', 'ramp', 'p15', 'p1']:
            c.ev(SETLAW % law); time.sleep(0.7)
            dd = c.ev(READ)
            subs = ' '.join(dd.get('subs') or [])
            if law == 'p2':
                A('非等比' in subs, '[p2] 判「非等比」', [s for s in dd['subs'] if '倍率' in s][:1])
            if law == 'peq':
                A('每级等比' in subs and '指纹' in subs, '[peq] 判「每级等比 · peq 指纹」',
                  [s for s in dd['subs'] if '倍率' in s][:1])
            if law == 'p0':
                A('三层同速' in subs, '[p0] 判「三层同速」', [s for s in dd['subs'] if '倍率' in s][:1])
            if law == 'ramp':
                A('每级等比 base' in subs, '[ramp] 判「每级等比 base」（不冒认 peq 指纹）',
                  [s for s in dd['subs'] if '倍率' in s][:1])
            if law == 'p15':
                A('koilon' in subs, '[p15] 判读里点明与 koilon 同源',
                  [s for s in dd['subs'] if 'koilon' in s][:1])
            if law == 'p1':
                # 物理自证：p=1 的定义就是「三层线速度相同」⟹ 表里 v 归一后必须全 1
                tv = [r[1:] for r in (dd.get('t6') or []) if r[0].startswith('v=')]
                okv = bool(tv) and all(abs(num(x) - 1.0) <= 6e-4 for x in tv[0])
                A(okv, '[p1] 物理自证：p=1 ⟹ 三层线速度 v 归一后全为 1.0000',
                  tv[0] if tv else 'no v row')
            if law == 'p1':
                A('非等比' in subs, '[p1] 判「非等比」（v 恒定的代价是 ω 非等比）')
            if law in ('p15', 'p2'):
                tw = ' '.join(dd.get('subs') or [])
                A('只做运动学分析' in tw, '[%s] 底部「只做运动学分析」诚实声明在位' % law)
            seen[law] = (dd['r'][:], ref_table(law, dd['r'], dd['N']))

        # ④ p2 与 peq 端点相同、中层不同
        _, p2 = seen['p2']
        _, peq = seen['peq']
        A(close(p2['qo'], peq['qo'], 1e-9),
          '④ p=2 与 peq **外/内完全相同**（证明反算 p 不辨中间层）',
          'p2 %.6f vs peq %.6f' % (p2['qo'], peq['qo']))
        A(not close(p2['q1'], peq['q1'], 1e-3),
          '④ 但 中/内 明显不同 ⟹ 看两级倍率才能分开',
          'p2 %.4f vs peq %.4f' % (p2['q1'], peq['q1']))

        print()
        print('=' * 86)
        print('④ ramp 档 base 滑条')
        print('=' * 86)
        c.ev(SETLAW % 'ramp'); time.sleep(0.7)
        d1 = c.ev(READ)
        A(d1['ramp']['has'], '④ ramp 档出现 base 滑条', d1['ramp'])
        A(d1['ramp']['val'] is not None and close(d1['ramp']['val'], 2.5, 1e-9),
          '④ base 默认 2.5（= 左页 ramp 的终态）', d1['ramp']['val'])
        c.ev(SETBASE % '1.4'); time.sleep(0.8)
        d2 = c.ev(READ)
        r2 = check_tbl(d2, 'ramp', '[ramp base=1.4]', d2['N'])
        A(r2 and close(r2['q1'], 1.4, 1e-9) and close(r2['q2'], 1.4, 1e-9),
          '④ base=1.4 ⟹ ω_中/ω_内 = ω_外/ω_中 = 1.4',
          '%.4f / %.4f' % (r2['q1'], r2['q2']) if r2 else '')
        c.ev(SETBASE % '2.5'); time.sleep(0.6)

        print()
        print('=' * 86)
        print('⑤ r_out 联动 + details 展开态保持')
        print('=' * 86)
        c.ev(SETLAW % 'p15'); time.sleep(0.6)
        c.ev(OPEN6); time.sleep(0.5)
        d3 = c.ev(READ)
        A(d3['opens'][-1] is True, '⑤ ⑥ 段已手动展开', d3['opens'])
        c.ev(SETROUT % '1.28'); time.sleep(1.2)
        d4 = c.ev(READ)
        A(close(d4['rout'], 1.28, 1e-9), '⑤ r_out 已设为 1.28 m', d4['rout'])
        A(d4['opens'][-1] is True, '⑤ 拖参数后 ⑥ 段**仍保持展开**（v9.40 新增态保持）', d4['opens'])
        A(close(d4['r'][2], 1.28, 1e-9), '⑤ ⑥ 用新 ρ 重算', ' / '.join('%.3f' % v for v in d4['r']))
        check_tbl(d4, 'p15', '[p15 r=1.28]', d4['N'])

        print()
        print('=' * 86)
        print('⑥ 方案档（ρ 非等分）也要出数')
        print('=' * 86)
        c.ev(SETMODE % '1'); time.sleep(1.6)
        d5 = c.ev(READ)
        r_odd = d5['r']
        r_std = [1.28 / 3, 1.28 * 2 / 3, 1.28]
        A(d5['mode'] == 1, '⑥ 已切到方案 1', d5['mode'])
        A(any(abs(a - b) > 1e-6 for a, b in zip(r_odd, r_std)),
          '⑥ 方案 1 的 ρ 确实非等分', ' / '.join('%.4f' % v for v in r_odd))
        check_tbl(d5, 'p15', '[方案1 p15]', d5['N'])

        print()
        print('=' * 86)
        print('⑦ 健康检查')
        print('=' * 86)
        A(not d5.get('err'), '⑦ 无 JS 异常', d5.get('err'))
        A(not d5.get('hscroll'), '⑦ 无横向滚动（scrollWidth==clientWidth）', d5.get('hscroll'))
        # 切回默认
        c.ev(SETMODE % '0'); time.sleep(1.2)
        c.ev(SETROUT % '0.9'); time.sleep(1.0)
        dz = c.ev(READ)
        A(close(dz['rout'], 0.9, 1e-9) and dz['mode'] == 0, '⑦ 已还原默认档 r 0.90 / 手动',
          'rout=%s mode=%s' % (dz['rout'], dz['mode']))

        print()
        print('=' * 86)
        print('结果: %d OK / %d FAIL' % (len(OK), len(BAD)))
        print('=' * 86)
        if BAD:
            print('失败项：')
            for m in BAD:
                print('  - ' + m)
        try:
            c.call('Browser.close', {})
        except Exception:
            pass
        try:
            c.close()
        except Exception:
            pass
        return 0 if not BAD else 1
    finally:
        try:
            proc.terminate()
        except Exception:
            pass


if __name__ == '__main__':
    sys.exit(main())
