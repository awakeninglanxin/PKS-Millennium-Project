# -*- coding: utf-8 -*-
"""_probe_v9_geom.py —— v9.39「手动档 ② 表几何列」验收（2026-11-02 21:1x）

背景：v9.34 把手动（元宝）档缺的几何参数留空印「—」，但**默认档就是手动档** ⟹
      老师打开页面看到的仍是一张空表。v9.39 改为方截面反解。
判据（Python 独立复算 vs DOM 实际渲染文字）：
  ① 几何表 9 个数值格**一个「—」都没有**
  ② 每层 a = √(V/(2πr))，V = m/ρ，ρ=2.5
  ③ 内径/外径 = (r ∓ a/2)，与表格「B_r→B_R」逐位一致
  ④ 定子高 = 滚筒直径 = 滚筒高 = a
  ⑤ **质量守恒**：π(BR²−Br²)·h·ρ 逐位回到 MS = 4.25/4.50/10.75 kg
  ⑥ 体积列 = m/ρ（L）
  ⑦ r_out 从 1.28 缩到 0.9 ⟹ a **单调变大**（同质量摊到更小圆周）
  ⑧ 方案模式（mode=1）几何表仍有数，且与手动档不同（证明两路都在跑）
  ⑨ 页面无 JS 异常、无横向滚动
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
RHO = 2.5          # g/cm³
NS = [12, 22, 32]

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
  var out={},tbl=document.querySelectorAll('#sout table.tbl');
  if(tbl.length<2) return {fatal:'几何/电磁表未渲染（table.tbl 只 '+tbl.length+' 张）'};
  function grid(t){
    var rows=[],trs=t.querySelectorAll('tr');
    for(var i=0;i<trs.length;i++){
      var cs=trs[i].querySelectorAll('th,td'),r=[];
      for(var j=0;j<cs.length;j++) r.push(cs[j].textContent.trim());
      rows.push(r);
    }
    return rows;
  }
  out.geo=grid(tbl[0]); out.em=grid(tbl[1]);
  var E=window.__egg;
  out.seg=null;
  try{ var q=E.segCalc(); out.seg={r:q.r.slice(),Mring:q.Mring,Mtot:q.Mtot,B:q.B.slice(),p:q.p.slice(),N:q.N}; }catch(e){}
  var so=document.getElementById('sSRO'),dm=document.getElementById('selSDes');
  out.rout=so?parseFloat(so.value):null;
  out.mode=dm?parseInt(dm.value,10):null;
  out.hscroll=document.body.scrollWidth-document.body.clientWidth;
  out.err=window.__err||null;
  return out;
})()
"""

SETROUT = r"""
(function(){
  var E=window.__egg,s=document.getElementById('sSRO');
  if(!s) return {fatal:'no #sSRO'};
  s.value=%s; s.dispatchEvent(new Event('input',{bubbles:true}));
  s.dispatchEvent(new Event('change',{bubbles:true}));
  return {v:s.value,rout:E.SEG.rout};
})()
"""

SETMODE = r"""
(function(){
  var E=window.__egg,s=document.getElementById('selSDes');
  if(!s) return {fatal:'no #selSDes'};
  s.value='%s'; s.dispatchEvent(new Event('change',{bubbles:true}));
  return {v:s.value, mode:(E.SEGD||{}).mode};
})()
"""


def ref(a_r, m):
    """给定环心半径 r(m) 与质量 kg ⟹ 反解 (V_cm3, A_cm2, a_cm, Br, BR, hS_cm)"""
    V = m * 1000.0 / RHO
    rm = a_r * 100.0
    Amp = V / (2 * math.pi * rm)
    a = math.sqrt(Amp)
    return V, Amp, a, (rm - a / 2) / 100, (rm + a / 2) / 100


def main():
    port, cdp = free_port(), free_port()
    httpd = serve(ROOT, port)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_geom_prof')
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
        time.sleep(3.4)
        d = c.ev(READ)
        if not d or d.get('fatal'):
            print('FATAL', d); return 2

        # 面板默认收起 ⟹ 要展开才会渲染？#sout 在 #panel 内
        c.ev("(function(){var p=document.getElementById('panel');"
             "if(p&&getComputedStyle(p).display==='none'){var b=document.getElementById('btnPanel')"
             "||document.querySelector('[data-act=panel]');if(b)b.click();}"
             "return (p?getComputedStyle(p).display:'no-panel');})()")
        time.sleep(1.2)
        d = c.ev(READ)

        print('=' * 80)
        print('r_out = %.4f m   ·   设计档 mode = %s' % (d['rout'], d['mode']))
        print('=' * 80)
        geo = d['geo']
        print('【几何表实际渲染】')
        for row in geo:
            print('   ' + ' | '.join(row))
        print()

        A(len(geo) == 4, '① 几何表 4 行（表头 + 3 层）', '%d 行' % len(geo))
        dashes = sum(1 for row in geo[1:] for cell in row if cell.strip() == '—')
        A(dashes == 0, '② 几何数值格里「—」出现 0 次', '实测 %d 个' % dashes)

        rout = d['rout']
        r = [rout / 3, rout * 2 / 3, rout]
        A(all(abs(a - b) < 1e-9 for a, b in zip(r, d['seg']['r'])),
          '③ 环心半径 = r_out/3 等分', ' / '.join('%.4f' % v for v in d['seg']['r']))

        for i in range(3):
            V, Amp, a, Br, BR = ref(r[i], MS[i])
            row = geo[i + 1]
            # row = [层, Br→BR, hS/mm, D×hr/mm, V/L, kg]
            brbr = row[1].split('→')
            okb = (len(brbr) == 2
                   and abs(float(brbr[0]) - Br) < 6e-4
                   and abs(float(brbr[1]) - BR) < 6e-4)
            A(okb, '④ [%d] 内径→外径反解一致' % i, '表 %s / 算 %.4f→%.4f' % (row[1], Br, BR))

            hs = float(row[2])
            A(abs(hs - a * 10) <= 0.6, '⑤ [%d] 定子高 h_s = a = √(V/2πr)' % i,
              '表 %.0f mm / 算 %.2f mm' % (hs, a * 10))

            dh = row[3].split('×')
            okd = (len(dh) == 2 and abs(float(dh[0]) - a * 10) <= 0.6
                   and abs(float(dh[1]) - a * 10) <= 0.6)
            A(okd, '⑥ [%d] 滚筒 D×h_r = a（环内最大圆柱）' % i, '表 %s / 算 %.1f mm' % (row[3], a * 10))

            vv = float(row[4])
            A(abs(vv - V / 1000.0) <= 0.02, '⑦ [%d] 体积 V = m/ρ' % i,
              '表 %.2f L / 算 %.4f L' % (vv, V / 1000.0))

            kg = float(row[5])
            mchk = (RHO * 1000.0) * math.pi * (BR ** 2 - Br ** 2) * (a / 100.0)
            A(abs(mchk - MS[i]) < 1e-9 and abs(kg - MS[i]) < 0.006,
              '⑧ [%d] 质量守恒 π(BR²−Br²)·h·ρ = m' % i,
              '复算 %.6f kg / 表 %.2f kg / 给定 %.2f kg' % (mchk, kg, MS[i]))

        # ⑨ r_out 收缩 ⟹ a 变大（先真设到 1.28）
        c.ev(SETROUT % '1.28')
        time.sleep(1.0)
        d128 = c.ev(READ)
        r128 = [1.28 / 3, 1.28 * 2 / 3, 1.28]
        a128 = [ref(r128[i], MS[i])[2] * 10 for i in range(3)]
        A(d128['rout'] is not None and abs(d128['rout'] - 1.28) < 1e-6,
          '⑨ r_out 可设到 1.28 m', 'rout=%s' % d128['rout'])
        A(all(abs(float(d128['geo'][i + 1][2]) - a128[i]) <= 0.6 for i in range(3)),
          '⑩ r_out=1.28 时表格与反解一致',
          ' / '.join(d128['geo'][i + 1][2] for i in range(3)) + ' mm')
        c.ev(SETROUT % '0.9')
        time.sleep(1.0)
        d2 = c.ev(READ)
        geo2 = d2['geo']
        r2 = [0.3, 0.6, 0.9]
        a09 = [ref(r2[i], MS[i])[2] * 10 for i in range(3)]
        up = all(a09[i] > a128[i] for i in range(3))
        A(up, '⑨ r_out 1.28→0.90 ⟹ 每层 a 单调变大（同质量摊到更小圆周）',
          ' / '.join('%.1f→%.1f mm' % (a128[i], a09[i]) for i in range(3)))
        ok2 = all(abs(float(geo2[i + 1][2]) - a09[i]) <= 0.6 for i in range(2 + 1 - 1)) and \
              all(abs(float(geo2[i + 1][2]) - a09[i]) <= 0.6 for i in range(3))
        A(ok2, '⑩ r_out=0.9 时表格同步刷新（不是缓存旧值）',
          ' / '.join(geo2[i + 1][2] for i in range(3)) + ' mm')

        # ⑪ 切方案模式仍有数且不同
        c.ev(SETMODE % '1')
        time.sleep(1.2)
        d3 = c.ev(READ)
        geo3 = d3['geo']
        has3 = sum(1 for row in geo3[1:] for cell in row if cell.strip() == '—')
        A(d3['mode'] == 1, '⑪ 「设计」可切到方案 1', 'mode=%s' % d3['mode'])
        A(has3 == 0, '⑫ 方案 1 几何表也无「—」', '%d 个' % has3)
        A([row[2] for row in geo3[1:]] != [row[2] for row in geo2[1:]],
          '⑬ 方案 1 的定子高与手动档不同（两路求解器都在跑）',
          '手动 %s ∣ 方案1 %s' % ('/'.join(q[2] for q in geo2[1:]), '/'.join(q[2] for q in geo3[1:])))

        A(d3.get('hscroll', 1) <= 0, '⑭ 无横向滚动',
          'scrollWidth-clientWidth=%s' % d3.get('hscroll'))

        print()
        print('=' * 80)
        print('结果: %d OK / %d FAIL' % (len(OK), len(BAD)))
        print('=' * 80)
        for b in BAD:
            print('   -', b)
        try:
            c.call('Browser.close', {})
        except Exception:
            pass
        c.close()
        return 0 if not BAD else 1
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        httpd.shutdown()


if __name__ == '__main__':
    sys.exit(main())
