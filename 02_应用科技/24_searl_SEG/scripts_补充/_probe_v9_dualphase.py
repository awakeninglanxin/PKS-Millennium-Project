# -*- coding: utf-8 -*-
"""_probe_v9_dualphase.py —— 验收「双线相位差自动求解」

断言（每项都要数）：
  A  默认（刀瓣关）        ⟹ Δφ = 120°（无结构时取"最小非零"，保住双股可见）
  B  刀瓣 n=3              ⟹ Δφ = 120°（C_3：转 360/3 与不转等价）
  C  刀瓣 n=4              ⟹ Δφ = 90°
  D  刀瓣 n=5              ⟹ Δφ = 72°   ← 若只扫 5° 网格会漏掉这个点，必须精确命中
  E  每次所选 Δφ 的合并误差 D(所选) ≤ D(0) + 0.03（"合并成 2v_C"不能比不转更差）
  F  关刀瓣回 120°；拖滑条 ⟹ 自动转手动；点回自动 ⟹ 重新求解
  G  求解耗时（防卡 UI）：单次 < 120 ms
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


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_dph%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(FILE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1200,800', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(160):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for t in json.load(r):
                    if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                        ws_url = t['webSocketDebuggerUrl']
                if ws_url:
                    break
        except Exception:
            pass
        time.sleep(0.2)
    import websocket
    ws = websocket.create_connection(ws_url, timeout=600)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'timeout': 120000})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__exc': str(res['exceptionDetails'])[:300]}
        return res.get('result', {}).get('value')

    for _ in range(200):
        if ev("!!(window.__egg&&window.__egg.dualSolve)"):
            break
        time.sleep(0.1)
    if not ev("!!(window.__egg&&window.__egg.dualSolve)"):
        print('FAIL __egg.dualSolve 不存在（脚本没加载？）')
        proc.terminate(); httpd.shutdown(); return 1

    fails, rows = [], []

    def snap(tag):
        time.sleep(0.55)   # 让 260 ms 防抖跑完
        r = ev("""(function(){var E=window.__egg;var s=E.dualSolve();
                  return {phi:E.R.dualPhi, auto:E.dualAuto(),
                          tab:s.tab, best:s.best, pick:s.phi, pickD:s.D, n:s.n,
                          ui:document.getElementById('vDP').textContent,
                          slider:+document.getElementById('sDP').value,
                          btn:document.getElementById('btnDPA').textContent};})()""")
        rows.append((tag, r))
        print('%-16s %s' % (tag, json.dumps(r, ensure_ascii=False)))
        return r

    # 计时
    ms = ev("""(function(){var E=window.__egg,t=performance.now();
                 E.dualSolve(); return +(performance.now()-t).toFixed(1);})()""")
    print('单次求解耗时 %.1f ms' % ms)
    if not isinstance(ms, (int, float)) or ms > 120:
        fails.append('求解太慢：%r ms（>120，会卡 UI）' % ms)

    expect = [('默认 刀瓣关', None, 120), ('刀瓣 n=3', 3, 120), ('刀瓣 n=4', 4, 90), ('刀瓣 n=5', 5, 72)]
    for tag, nb, want in expect:
        if nb is None:
            ev("window.__egg.setBlade(false)")
        else:
            ev("window.__egg.setBladeN(%d);window.__egg.setBlade(true)" % nb)
        r = snap(tag)
        if not isinstance(r, dict) or '__exc' in r:
            fails.append('%s：读取异常 %r' % (tag, r))
            continue
        if abs(r['phi'] - want) > 1e-6:
            fails.append('%s：Δφ=%r，期望 %d' % (tag, r['phi'], want))
        # 合并质量：所选不能比不转更差
        d0 = [x[1] for x in r['tab'] if x[0] == 0]
        d0 = d0[0] if d0 else None
        if d0 is not None and r['pickD'] > d0 + 0.0301:
            fails.append('%s：D(所选)=%.4f > D(0)+0.03=%.4f' % (tag, r['pickD'], d0 + 0.03))
        if abs(r['slider'] - r['phi']) > 1e-6:
            fails.append('%s：滑条 %.2f 与 Δφ %.2f 不一致' % (tag, r['slider'], r['phi']))

    # 关刀瓣
    ev("window.__egg.setBlade(false)")
    r = snap('关刀瓣')
    if isinstance(r, dict) and abs(r['phi'] - 120) > 1e-6:
        fails.append('关刀瓣后 Δφ=%r，期望回 120' % r['phi'])

    # 手动 / 回自动
    ev("window.__egg.setDualPhi(60)")
    time.sleep(0.3)
    m = ev("(function(){var E=window.__egg;return {auto:E.dualAuto(),phi:E.R.dualPhi,"
           "btn:document.getElementById('btnDPA').textContent};})()")
    print('拖滑条到 60° ->', m)
    if not isinstance(m, dict) or m.get('auto') is not False:
        fails.append('拖滑条没有转手动：%r' % (m,))
    ev("window.__egg.setDualAuto(true)")
    time.sleep(0.5)
    b2 = ev("(function(){var E=window.__egg;return {auto:E.dualAuto(),phi:E.R.dualPhi};})()")
    print('点回自动 ->', b2)
    if not isinstance(b2, dict) or b2.get('auto') is not True or abs(b2.get('phi', -1) - 120) > 1e-6:
        fails.append('切回自动没有重新求解：%r' % (b2,))

    print()
    if fails:
        for f in fails:
            print('FAIL', f)
    else:
        print('PASS 相位差自动：默认 120° / n=3 120° / n=4 90° / n=5 72°；'
              'D 不劣于「不转」；手动/自动切换正常')
    proc.terminate(); httpd.shutdown()
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
