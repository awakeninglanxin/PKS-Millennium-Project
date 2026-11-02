# -*- coding: utf-8 -*-
"""_probe_v9_bladeauto.py —— 瓣深自动（v9.23）验收

⚠️ 这里验的是**确定性**行为，不是「幅度闭环收敛」：
   实测 A（瓣形幅度）是点云存量，换档后要十几秒重塑，闭环会自激
   （见 patch 注释与 INDEX §39.8）。所以判据是：
     A. 默认开
     B. 每一档 B_eff ≡ clamp(B_user · c(n), 0, 0.50)（逐档对上公式）
     C. c(6)·0.30 落在 0.35~0.40（正好是老师说的「拉到 0.35~0.40」）
     D. 关自动 ⟹ B_eff ≡ B_user
     E. 面板 B 读数显示「用户值 → 生效值」，且实况行会动（只读不控）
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
# v9.23 起 c(3) ≡ 1（n=3 是默认参照档 ⟹ 默认画面逐位不变）；此表原先残留 1.025 是旧值。
C = {2: 1.000, 3: 1.000, 4: 1.048, 5: 1.124, 6: 1.285, 7: 1.467, 8: 1.553}
PASS, FAIL = [], []


def ck(cond, msg):
    (PASS if cond else FAIL).append(msg)
    print(('  \u2713 ' if cond else '  \u2717 ') + msg)


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_ba%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(FILE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1680,1050', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for t in json.load(r):
                    if t.get('type') == 'page':
                        ws_url = t['webSocketDebuggerUrl']
            if ws_url:
                break
        except Exception:
            pass
        time.sleep(0.2)
    import websocket
    ws = websocket.create_connection(ws_url, timeout=900)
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
    ev("__egg.setLam(0)")

    ck(ev("__egg.bladeAuto()") is True, '默认「瓣深自动」是开的')

    ev("__egg.setBlade(true);__egg.setBladeB(0.30);__egg.setBladeAuto(true);")
    ok = True
    for n in range(2, 9):
        ev("__egg.setBladeN(%d)" % n)
        time.sleep(0.4)
        inf = ev("__egg.bladeInfo()")
        want = max(0.0, min(0.50, 0.30 * C[n]))
        good = abs(inf['B_eff'] - want) < 1e-6 and abs(inf['c'] - C[n]) < 1e-6
        ok = ok and good
        print('    n=%2d  c=%.3f  B_user=0.30 -> B_eff=%.3f (期望 %.3f)'
              % (n, inf['c'], inf['B_eff'], want))
    ck(ok, '每一档 B_eff ≡ clamp(B·c(n), 0, 0.50)（逐档与公式一致）')

    ev("__egg.setBladeN(6)")
    time.sleep(0.4)
    inf6 = ev("__egg.bladeInfo()")
    ck(0.35 <= inf6['B_eff'] <= 0.40,
       'n=6 时生效 B 落在 0.35~0.40（%.3f）—— 正是老师手调的档位' % inf6['B_eff'])

    ev("__egg.setBladeAuto(false)")
    time.sleep(0.3)
    off = ev("__egg.bladeInfo()")
    ck(abs(off['B_eff'] - off['B_user']) < 1e-9 and abs(off['c'] - 1.0) < 1e-9,
       '关自动 ⟹ B_eff ≡ B_user、c ≡ 1（逐位回落到旧行为）')
    ev("__egg.setBladeAuto(true)")

    ev("__egg.setBladeN(6);__egg.setSeedMode(__egg.seedMode())")
    time.sleep(6.0)
    a1 = ev("__egg.bladeInfo()")
    time.sleep(6.0)
    a2 = ev("__egg.bladeInfo()")
    print('    A 两次读数 %.4f -> %.4f；B_eff 两次 %.3f -> %.3f'
          % (a1['A'], a2['A'], a1['B_eff'], a2['B_eff']))
    ck(abs(a1['B_eff'] - a2['B_eff']) < 0.01, '实况只读：B_eff 不会随 A 的波动自己改')
    lbl = ev("(document.getElementById('vBL2')||{}).textContent")
    live = ev("(document.getElementById('vBLA')||{}).textContent")
    print('    面板读数：B=%r  实况=%r' % (lbl, live))
    ck(isinstance(lbl, str) and '\u2192' in lbl, '面板 B 读数显示「用户值 → 生效值」')
    ck(isinstance(live, str) and 'A ' in live, '实况行显示实测幅度 A / 目标')

    print('\n%d PASS / %d FAIL' % (len(PASS), len(FAIL)))
    proc.terminate(); httpd.shutdown()
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
