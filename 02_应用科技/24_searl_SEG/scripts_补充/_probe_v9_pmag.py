# -*- coding: utf-8 -*-
"""_probe_v9_pmag.py —— v9.41「永磁自持 + 4 K 运行温度」验收（2026-11-02 21:5x）

背景：老师 2026-11-02 21:44 三条纠错
  ① SEG 自持靠永磁（滚筒+定子环），不需要励磁线圈 ⟹ 「铜线 796 kg」作废
  ② F₁ = p·S 是磁压载荷，不是推力
  ③ Tc=4 K 才是运行最低温度（再低会「起飞」），加负载会降温；92 K 只是材料上限

判据（Python 独立复算 vs DOM 渲染文字）：
  ① ④ 段标题 = 永磁，且不再出现「安匝是硬指标」
  ② 磁体体积 V = 柱数 × π(D/2)²·h_r（D、h_r 来自 ② 表），质量 = V·7.5/1000
  ③ 磁体合计 = Σ三层；占比 = 合计 / 三环机械质量
  ④ ⑤ 段 T_op = 4.0 K、ΔT = 296 K、卡诺 COP = 4/296
  ⑤ 理想电功 = 50/COP；实际区间 = 50×300 ~ 50×1000 W
  ⑥ ① 段标「磁压载荷 F₁（≠ 推力）」
  ⑦ 无 JS 异常、无横向滚动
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

MS = [4.25, 4.50, 10.75]
NS = [12, 22, 32]
RHO_RING = 2.5      # g/cm³ 环材料
MAG_RHO = 7.5       # g/cm³ NdFeB
TOP = 4.0
TAMB = 300.0
QLEAK = 50.0
LIQ = [300.0, 1000.0]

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


READ = r"""
(function(){
  var out={},E=window.__egg;
  var des=[].slice.call(document.querySelectorAll('#sout details.segd'));
  out.titles=des.map(function(d){var s=d.querySelector('summary');return s?s.textContent.trim():'';});
  out.nd=des.length;
  var d4=null,d5=null;
  for(var i=0;i<des.length;i++){
    var t=out.titles[i];
    if(t.indexOf('④')===0)d4=des[i];
    if(t.indexOf('⑤')===0)d5=des[i];
  }
  function wrs(el){
    var o={},ws=el?el.querySelectorAll('.wr'):[];
    for(var i=0;i<ws.length;i++){
      var k=ws[i].querySelector('.k'),v=ws[i].querySelector('.v');
      o[(k?k.textContent:'').trim()]=(v?v.textContent:'').trim();
    }
    return o;
  }
  out.w4=wrs(d4); out.w5=wrs(d5);
  var t4=d4?d4.querySelector('table.tbl'):null;
  out.t4=null;
  if(t4){
    var rows=[],trs=t4.querySelectorAll('tr');
    for(var i=0;i<trs.length;i++){
      var cs=trs[i].querySelectorAll('th,td'),r=[];
      for(var j=0;j<cs.length;j++)r.push(cs[j].textContent.trim());
      rows.push(r);
    }
    out.t4=rows;
  }
  out.sub4=d4?d4.textContent.replace(/\s+/g,' ').trim():null;
  out.sub5=d5?d5.textContent.replace(/\s+/g,' ').trim():null;
  var d1=des[0];
  out.sub1=d1?d1.textContent.replace(/\s+/g,' ').trim():null;
  try{
    var q=E.segCalc();
    out.r=q.r.slice(); out.N=q.N; out.Mring=q.Mring; out.Mtot=q.Mtot;
    out.Vmag=q.Vmag.slice(); out.Mmag=q.Mmag.slice(); out.MmagSum=q.MmagSum;
    out.MmagFrac=q.MmagFrac; out.Top=q.Top; out.dT4=q.dT4; out.cop4=q.cop4;
    out.PcoolIdeal=q.PcoolIdeal; out.PcoolLo=q.PcoolLo; out.PcoolHi=q.PcoolHi;
    out.F1=q.F1; out.M=q.M.slice();
  }catch(e){ out.err2=String(e); }
  out.hscroll=document.body.scrollWidth-document.body.clientWidth;
  out.err=window.__err||null;
  return out;
})()
"""


import re as _re


def num(t):
    """从「7.22 kg」「4.0 K」「92 K ≠ 工作温度」这类带单位的读数里取首个数字。"""
    m = _re.search(r'-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?', str(t).replace(',', ''))
    return float(m.group(0)) if m else float('nan')


def close(a, b, tol):
    return abs(a - b) <= tol


def main():
    port, cdp = free_port(), free_port()
    serve(ROOT, port)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_pmag_prof')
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
        c.ev("(function(){var p=document.getElementById('panel');"
             "if(p&&getComputedStyle(p).display==='none'){var b=document.getElementById('tog');if(b)b.click();}"
             "return 1;})()")
        time.sleep(1.4)
        d = c.ev(READ)
        if not d:
            print('FATAL READ 空'); return 2
        if d.get('err2'):
            print('FATAL segCalc 抛错:', d['err2']); return 2

        print('=' * 84)
        print('① 段落标题（旧口径必须已撤）')
        print('=' * 84)
        A(d['nd'] == 6, '① 仍是 6 个折叠段', d['nd'])
        A(any('永磁' in t for t in d['titles']), '① ④ 段标题含「永磁」',
          [t for t in d['titles'] if t.startswith('④')])
        A(not any('安匝' in t for t in d['titles']), '① ④ 段不再叫「安匝是硬指标」',
          [t for t in d['titles'] if t.startswith('④')])
        A(any('运行温度' in t for t in d['titles']), '① ⑤ 段标题含「运行温度」',
          [t for t in d['titles'] if t.startswith('⑤')])
        A(not any('临界温度' in t for t in d['titles']), '① ⑤ 段不再叫「临界温度与制冷」',
          [t for t in d['titles'] if t.startswith('⑤')])

        print()
        print('=' * 84)
        print('② 永磁体质量（V = 柱数 × π(D/2)²·h_r，ρ = 7.5 g/cm³）')
        print('=' * 84)
        t4 = d.get('t4')
        if not t4 or len(t4) != 4:
            A(False, '② 磁体表 4 行（表头 + 3 层）', len(t4) if t4 else None)
        else:
            A(True, '② 磁体表 4 行',
              ' | '.join(t4[0]))
            r = d['r']
            # 复用 ② 段的方截面反解：a = √(m/(2πr·ρ))
            exp_V, exp_M = [], []
            for i in range(3):
                Vc = MS[i] * 1000.0 / RHO_RING          # cm³
                rm = r[i] * 100.0                        # cm
                a = math.sqrt(Vc / (2 * math.pi * rm))   # cm
                Vm = NS[i] * math.pi * (a / 2) ** 2 * a  # cm³
                exp_V.append(Vm); exp_M.append(Vm * MAG_RHO / 1000.0)
                row = t4[i + 1]
                okv = close(num(row[2]), Vm, 0.6)
                okm = close(num(row[3]), Vm * MAG_RHO / 1000.0, 6e-3)
                A(okv and okm, '② [%d] V=%.1f cm³ / m=%.3f kg 一致' % (i, Vm, Vm * MAG_RHO / 1000.0),
                  '表 ' + row[2] + ' / ' + row[3])
                A(row[1] == str(NS[i]), '② [%d] 柱数 = %d' % (i, NS[i]), row[1])
            A(close(d['MmagSum'], sum(exp_M), 6e-3), '② 磁体合计 = Σ三层',
              '内部 %.3f / 复算 %.3f kg' % (d['MmagSum'], sum(exp_M)))
            A(close(d['MmagFrac'], sum(exp_M) / d['Mring'], 6e-4), '② 占三环质量比例一致',
              '%.4f vs %.4f' % (d['MmagFrac'], sum(exp_M) / d['Mring']))
            print('   [info] 磁体 %.2f kg 占三环 %.1f%%（整机 %.1f kg）⟹ 与「铜线 796 kg」差 %.0f 倍'
                  % (d['MmagSum'], d['MmagFrac'] * 100, d['Mtot'], 796.0 / d['MmagSum']))
            # 界面读数也要显示合计
            k4 = [k for k in d['w4'] if '磁体合计' in k]
            A(bool(k4) and close(num(d['w4'][k4[0]]), d['MmagSum'], 6e-3),
              '② ④ 段「磁体合计」行数值与内部一致',
              d['w4'][k4[0]] if k4 else 'no row')

        print()
        print('=' * 84)
        print('③ 4 K 运行温度与制冷')
        print('=' * 84)
        A(close(d['Top'], TOP, 1e-9), '③ T_op = 4.0 K', d['Top'])
        A(close(d['dT4'], TAMB - TOP, 1e-9), '③ ΔT = 300 − 4 = 296 K', d['dT4'])
        cop = TOP / (TAMB - TOP)
        A(close(d['cop4'], cop, 1e-12), '③ 卡诺 COP = 4/296 = %.6f' % cop, d['cop4'])
        A(close(d['PcoolIdeal'], QLEAK / cop, 1e-6), '③ 理想电功 = 50/COP = %.0f W' % (QLEAK / cop),
          d['PcoolIdeal'])
        A(close(d['PcoolLo'], QLEAK * LIQ[0], 1e-9) and close(d['PcoolHi'], QLEAK * LIQ[1], 1e-9),
          '③ 实际区间 = 50×300 ~ 50×1000 = 15k ~ 50k W',
          '%s / %s' % (d['PcoolLo'], d['PcoolHi']))
        w5 = d['w5']
        ktop = [k for k in w5 if '运行温度' in k]
        ktc = [k for k in w5 if '材料 Tc' in k]
        A(bool(ktop) and close(num(w5[ktop[0]]), 4.0, 1e-9), '③ 页面「运行温度」行 = 4.0 K',
          w5[ktop[0]] if ktop else 'no row')
        A(bool(ktc) and close(num(w5[ktc[0]]), 92.0, 1e-9), '③ 页面「材料 Tc」行 = 92 K（标注≠工作温度）',
          w5[ktc[0]] if ktc else 'no row')
        s5 = d.get('sub5') or ''
        A('起飞' in s5, '③ ⑤ 段写明「再低就进非设计区（会起飞）」')
        A('加负载会降温' in s5, '③ ⑤ 段写明「加负载会降温 ⟹ 存在负载上限」')
        A('下限' in s5, '③ ⑤ 段写明 4 K 是运行下限（不是可优化点）')

        # ③b 效率比自洽（v9.41b）：同一句里既给「300~1000 W/W」又说「约卡诺的 x%」
        #     ⟹ x 必须由这两个数算出来，不能凭印象写。
        #     COP_real = 1/300 ~ 1/1000；ratio = COP_real / COP_carnot
        #     300 W/W ⟹ 0.0033333/0.0135135 = 24.67%
        #     1000 W/W ⟹ 0.0010000/0.0135135 =  7.40%
        #     旧文案写「2%~7%」，与自己的 300~1000 W/W 相差 3.3 倍（自相矛盾），已改「7%~25%」
        r_lo = (1.0 / LIQ[0]) / cop
        r_hi = (1.0 / LIQ[1]) / cop
        A(abs(r_lo - 0.246667) < 5e-4 and abs(r_hi - 0.074000) < 5e-4,
          '③b 卡诺比端点复算 = 24.7% / 7.4%（300 / 1000 W/W）',
          '%.4f / %.4f' % (r_lo, r_hi))
        A('7%~25%' in s5, '③b ⑤ 段文案 =「约为卡诺的 7%~25%」，与 300~1000 W/W 自洽')
        A('2%~7%' not in s5, '③b ⑤ 段不再出现旧文案「2%~7%」（反向）')
        docp = os.path.join(ROOT, '_docs', '黄金极限蛋外鞘_v9公式总表_20261102.md')
        try:
            with open(docp, 'r', encoding='utf-8') as f:
                dtxt = f.read()
        except Exception as e:
            dtxt = ''
            A(False, '③b 能读到 v9 公式总表', str(e))
        if dtxt:
            A('7%~25%' in dtxt, '③b 文档 v9 公式总表同步为「7%~25%」')
            # 文档**允许**引用旧文案当反例（并写明差 3.3 倍），但不许把它当结论留在正文里
            nold = dtxt.count('2%~7%')
            A(nold <= 1, '③b 文档最多 1 处「2%~7%」（仅作反例引用），实 ' + str(nold) + ' 处')
            A(nold == 0 or '3.3 倍' in dtxt, '③b 文档引用处写明「差 3.3 倍」以标明它错在哪')

        print()
        print('=' * 84)
        print('④ F₁ 措辞与旧口径说明')
        print('=' * 84)
        s1 = d.get('sub1') or ''
        A('磁压载荷' in s1, '④ ① 段写明「磁压载荷 F₁」')
        A('≠ 推力' in s1 or '不是推力' in s1, '④ ① 段写明「≠ 推力」')
        A('净力恒为 0' in s1 or '恒为 0' in s1, '④ ① 段说明均匀磁压净力恒为 0')
        s4 = d.get('sub4') or ''
        A('旧口径已作废' in s4, '④ ④ 段保留「旧口径已作废」诚实说明')
        A('796 kg' in s4, '④ ④ 段点名撤掉的错值 796 kg')
        A('永磁自持' in s4, '④ ④ 段说明 SEG 是永磁自持')
        A('拾取' in s4, '④ ④ 段列明铜只在三处（含拾取线圈）')

        print()
        print('=' * 84)
        print('⑤ 健康检查')
        print('=' * 84)
        A(not d.get('err'), '⑤ 无 JS 异常', d.get('err'))
        A(not d.get('hscroll'), '⑤ 无横向滚动', d.get('hscroll'))

        print()
        print('=' * 84)
        print('结果: %d OK / %d FAIL' % (len(OK), len(BAD)))
        print('=' * 84)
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
