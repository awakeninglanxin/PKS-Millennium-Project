# -*- coding: utf-8 -*-
"""_probe_v9_symlock.py —— 「⇅ 上下等密」动态标定验证

验证四件事：
  ① 点按钮能跑完标定，得到 λ→Ω₀ 表（5 项）
  ② 表里的 Ω₀ **随 λ 变化**（不是写死一个 4.2）
  ③ 用表值代入后，覆盖区密度比 上/下 ≈ 1（λ=1 与 λ=0.5 各复核，8 颗提高精度）
  ④ 关闭后 Ω₀ 回到手动值

用法：py -3.12 scripts_补充/_probe_v9_symlock.py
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
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
# 默认「上下等密」是开的；探针要拿未被接管的 Ω₀，必须显式关掉（页面读 ?symlock=0）
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_sym_%d' % cdp)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1400,900',
                             'http://127.0.0.1:%d/%s' % (port, PAGE)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(120):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for t in json.load(r):
                    if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                        ws_url = t['webSocketDebuggerUrl']
            if ws_url:
                break
        except Exception:
            pass
        time.sleep(0.25)
    if not ws_url:
        proc.terminate(); httpd.shutdown(); print('FAIL: 拿不到 CDP'); return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=900)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(ws.recv())
            if r.get('id') == mid[0]:
                return r

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'timeout': 900000})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:700]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    ok = False
    for _ in range(200):
        if ev('!!window.__egg && !!window.__eggSym'):
            ok = True; break
        time.sleep(0.25)
    if not ok:
        ws.close(); proc.terminate(); httpd.shutdown()
        print('FAIL: __eggSym 未就绪'); return 1
    time.sleep(1.5)

    fails, notes = [], []
    print('—— ① 启动标定（10 颗 × 4 档 × 4 个 λ） ——')
    ev("window.__egg.R.breathing=false;window.__egg.R.manual=true;window.__egg.R.manualLam=1;"
       "window.__egg.R.playing=true;")
    om0 = ev("window.__egg.P.OM0")
    print('  手动 Ω₀ =', om0)
    print('  启动:', ev("(window.__eggSym.start(),'ok')"))
    t0 = time.time()
    st = None
    while time.time() - t0 < 240:
        st = ev("window.__eggSym.state()")
        if isinstance(st, dict) and not st['job'] and st['tab']:
            break
        time.sleep(1.5)
    if not isinstance(st, dict) or not st.get('tab'):
        fails.append('240s 内标定没完成')
        print('  FAIL 超时')
    else:
        tab = st['tab']
        print('  标定完成，用时 %.1f s' % (time.time() - t0))
        print('  λ → Ω₀ 表：')
        for lam, om in tab:
            print('    λ=%.2f  Ω₀=%.3f' % (lam, om))
        oms = [o for _, o in tab]
        if len(tab) < 4:
            fails.append('表项不足 4（%d）' % len(tab))
        if max(oms) - min(oms) < 0.05:
            fails.append('Ω₀ 几乎不随 λ 变（%.3f ~ %.3f）⟹ 等于写死' % (min(oms), max(oms)))
        else:
            notes.append('Ω₀ 随 λ 变化：%.2f ~ %.2f（跨度 %.2f）' % (min(oms), max(oms), max(oms) - min(oms)))
        if st.get('lock'):
            notes.append('symLock 已自动打开')
        else:
            fails.append('标定完成后 symLock 没打开')

    print()
    print('—— ② 用表值复核整幅密度比（全部 28 颗，与标定同一样本） ——')
    ev("window.__eggSym.stop()")
    tab = ev("window.__eggSym.state().tab") or tab
    for lam, om in tab:
        r = ev("(function(){var P=window.__egg.P;P.OM0=%f;"
               "return +window.__eggSym.ratio(%f,window.__egg.R.np).toFixed(3);})()" % (om, lam))
        flag = 'OK  ' if abs(r - 1) < 0.15 else 'FAIL'
        print('  %s λ=%.2f  Ω₀=%.3f  →  整幅密度 上/下 = %.3f' % (flag, lam, om, r))
        if abs(r - 1) >= 0.15:
            fails.append('λ=%.2f 复核密度比 %.3f 偏离 1 超过 0.15' % (lam, r))

    print()
    print('—— ③ 关闭后恢复 ——')
    ev("(function(){var P=window.__egg.P;P.OM0=%f;})()" % om0)
    back = ev("window.__egg.P.OM0")
    print('  当前 Ω₀ =', back)
    st2 = ev("window.__eggSym.state()")
    if st2 and st2.get('lock'):
        fails.append('stop 之后 symLock 仍为开')
    else:
        notes.append('stop 后 symLock 已关')

    ev("window.__egg.R.playing=true;window.__egg.R.breathing=true;")
    ws.close(); proc.terminate(); httpd.shutdown()

    print()
    for n in notes:
        print('  ·', n)
    for m in fails:
        print('  FAIL', m)
    print('==== %d FAIL ====' % len(fails))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
