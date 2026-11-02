# -*- coding: utf-8 -*-
"""
_probe_v9_steady.py —— v9.25【FREQ_LOCK / 稳态默认】验收

判据设计（按「自测绿也可能是页面错」的纪律）：
  ★ S3 用**数值判据**证明「场不显含 t」：同一点、不同时刻（t=0 / T_ε / 7T_ε）的 fieldAt
    必须**逐位相同**（max|Δ| = 0）。
  ★ S4 是 S3 的**对照组**（防假绿）：把 EPS 恢复到 0.05，同一测试必须**明显不同**。
    如果 S4 也是 0，说明采样点全落在扰动节点上（m=3/m=2 谐波恰好过零）⟹ S3 是假绿。
  ★ S5 证明「ε 是唯一的时间入口」：把 EPS 归 0 后，即使 t 跨度 137 s，仍逐位相同。
"""
import functools
import http.server
import json
import os
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
FILE = '黄金极限蛋外鞘_呼吸渐变动画.html'
HTML = os.path.join(ROOT, FILE)

OK = 0
BAD = 0


def ck(cond, msg):
    global OK, BAD
    if cond:
        OK += 1
        print('  PASS', msg)
    else:
        BAD += 1
        print('  FAIL', msg)


def freeport():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def main():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)

    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_st%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(FILE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1600,1000', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for tab in json.load(r):
                    if tab.get('type') == 'page':
                        ws_url = tab['webSocketDebuggerUrl']
            if ws_url:
                break
        except Exception:
            pass
        time.sleep(0.2)

    import websocket
    ws = websocket.create_connection(ws_url, timeout=300)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': (res['exceptionDetails'].get('exception') or {}).get('description')}
        return res.get('result', {}).get('value')

    for _ in range(300):
        if ev("!!(window.__egg&&window.__egg.R)"):
            break
        time.sleep(0.1)
    ev("(function(){var R=__egg.R;R.playing=false;R.breathing=false;})()")
    time.sleep(1.2)

    # ── S1 频率常量 ──────────────────────────────────────────────
    print('\n[S1] FREQ_LOCK 常量')
    fq = ev("__egg.freq()")
    print('   ', fq)
    ck(isinstance(fq, dict), 'freq() 可读')
    ck(abs(fq.get('E1', 0) - 0.9) < 1e-12, 'FREQ_E1 = 0.9（实测 %s）' % fq.get('E1'))
    ck(abs(fq.get('E2', 0) - 0.6) < 1e-12, 'FREQ_E2 = 0.6（实测 %s）' % fq.get('E2'))
    ck(abs(fq.get('gcd', 0) - 0.3) < 1e-12, 'ω₀ = gcd = 0.3（实测 %s）' % fq.get('gcd'))
    ck(abs(fq.get('TEPS', 0) - 20.944) < 1e-3, 'T_ε = 2π/0.3 = %.6f' % fq.get('TEPS', 0))
    ck(abs(fq.get('TEPS', 0) - 2 * 3.141592653589793 / 0.3) < 1e-9,
       'T_ε 是算出来的（不是硬写 20.944）')
    ck(fq.get('steady') is True, 'steady 标记为真（EPS=0）')

    # ── S2 默认值 ────────────────────────────────────────────────
    print('\n[S2] 默认值（面板 / P / R 三处必须一致）')
    dv = ev("""(function(){
      var s=document.getElementById('sEP'), v=document.getElementById('vEP');
      return {P:__egg.P.EPS, R:__egg.R.EPS, slider:(s?s.value:null), txt:(v?v.textContent:null),
              J:__egg.P.J, RJ:__egg.P.RJ, OM0:__egg.P.OM0,
              lam:(document.getElementById('hL')||{}).textContent,
              man:__egg.R.manualLam, br:__egg.R.breathing};})()""")
    print('   ', dv)
    ck(dv['P'] == 0, 'P.EPS = 0（实测 %s）' % dv['P'])
    ck(dv['R'].get('EPS', dv['R']) == 0 if isinstance(dv['R'], dict) else dv['R'] == 0,
       'R.EPS = 0（实测 %s）' % dv['R'])
    ck(dv['slider'] == '0', '滑条 value="0"（实测 %s）' % dv['slider'])
    ck(dv['txt'] == '0.000', '读数显示 0.000（实测 %s）' % dv['txt'])
    # v9.26（老师 2026-11-02）：r_J 默认 0.17 → 0.1；J / Ω₀ 仍不动
    ck(abs(dv['J'] - 19.8) < 1e-9 and abs(dv['RJ'] - 0.1) < 1e-9 and abs(dv['OM0'] - 9.6) < 1e-9,
       'J / r_J / Ω₀ = 19.8 / 0.1 / 9.6（r_J 默认 v9.26 改 0.1）')
    ck(dv['lam'] is not None and dv['lam'].strip() in ('0.000', '0'),
       'λ 默认 0.000（实测 %r）' % dv['lam'])
    ck(dv['br'] is False, '呼吸默认关（形状不随时间变）')

    # ── 采样器：同点、不同时刻 ────────────────────────────────────
    SAMP = """(function(ts){
      var g=__egg.mkGeo(__egg.R.manualLam, __egg.P.R), P=__egg.P, o=[0,0,0], out=[];
      var pts=[[1.1,0.3,0.7],[0.0,1.3,0.9],[1.7,-1.1,-0.6],[-0.8,1.9,0.2],
               [2.2,0.4,-1.2],[0.5,-0.5,1.6],[3.1,1.4,0.4]];
      for(var i=0;i<ts.length;i++){
        var row=[];
        for(var j=0;j<pts.length;j++){
          __egg.fieldAt(g,P,pts[j][0],pts[j][1],pts[j][2],ts[i],o);
          row.push(o[0],o[1],o[2]);
        }
        out.push(row);
      }
      return out;})(%s)"""

    def maxdiff(m):
        base = m[0]
        mx = 0.0
        for row in m[1:]:
            for a, b in zip(base, row):
                mx = max(mx, abs(a - b))
        return mx

    # ── S3 定常性（默认 ε=0） ───────────────────────────────────
    print('\n[S3] 定常性：场真的不显含 t 吗')
    ts = [0.0, 20.944, 3.7, 137.0]
    m0 = ev(SAMP % (json.dumps(ts)))
    if not isinstance(m0, list):
        ck(False, '采样失败 %s' % str(m0)[:120])
    else:
        mx = maxdiff(m0)
        print('    四点（0 / T_ε / 3.7 / 137 s）21 分量 max|Δ| = %.3e' % mx)
        ck(mx == 0.0, 'ε=0 时四个时刻**逐位相同**（max|Δ|=%.1e）⟹ 场严格定常' % mx)

    # ── S4 对照组（防假绿） ─────────────────────────────────────
    print('\n[S4] 对照组：把 ε 放回 0.05，同一测试必须变')
    ev("(function(){__egg.R.EPS=0.05;__egg.applySim();})()")
    m1 = ev(SAMP % (json.dumps(ts)))
    if not isinstance(m1, list):
        ck(False, '对照组采样失败 %s' % str(m1)[:120])
    else:
        mx1 = maxdiff(m1)
        print('    ε=0.05 时同一测试 max|Δ| = %.3e' % mx1)
        ck(mx1 > 1e-3, 'ε=0.05 时明显随时间变（%.2e > 1e-3）⟹ S3 不是「采样点全在节点上」的假绿' % mx1)

    # ── S5 归零后恢复到 137 s 跨度仍逐位相同 ─────────────────────
    print('\n[S5] 归零 + 大时间跨度（证明 ε 是唯一时间入口）')
    ev("(function(){__egg.R.EPS=0;__egg.applySim();})()")
    m2 = ev(SAMP % (json.dumps([0.0, 500.0, 1234.5])))
    if not isinstance(m2, list):
        ck(False, '复测失败 %s' % str(m2)[:120])
    else:
        mx2 = maxdiff(m2)
        print('    ε=0 且 t 跨 1234.5 s：max|Δ| = %.3e' % mx2)
        ck(mx2 == 0.0, '跨 1234 s 仍逐位相同 ⟹ 除 ε 之外无第二个时间入口')

    # ── S6 源码：相位判据已条件化 ───────────────────────────────
    print('\n[S6] 闭合判据：T/T_ε 只在 ε≠0 时才显示')
    src = open(HTML, encoding='utf-8').read()
    i = src.find('相位回归 T / T')
    ck(i > 0, '源码里找到「相位回归 T / T_ε」')
    seg = src[max(0, i - 320):i + 520]
    ck('P.EPS===0' in seg, '该行被 P.EPS===0 守卫（前 320 字内含条件）')
    ck('不适用' in seg, 'ε=0 分支写明「不适用」并说明只剩整数圈判据')
    ck(src.count('PER_TAU') >= 3, 'PER_TAU 在源码里可见（出现 %d 次：声明/使用/导出/注释）' % src.count('PER_TAU'))
    ck(src.count('var PER_TAU') == 1, 'var PER_TAU 只有一处声明')
    ck(src.count('0.9*t') == 0 and src.count('0.6*t') == 0, '热路径再无 0.9*t / 0.6*t 字面量')

    print('\n%d PASS / %d FAIL' % (OK, BAD))
    proc.terminate()
    httpd.shutdown()
    return 0 if BAD == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
