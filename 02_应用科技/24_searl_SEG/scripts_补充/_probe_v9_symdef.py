# -*- coding: utf-8 -*-
"""_probe_v9_symdef.py —— 「⇅ 上下等密」是否**默认开启**（蛋外鞘 v9.2）

验证五件事：
  ① 不带任何参数打开页面：__eggSym.def === true
  ② 首帧后**自动**完成标定（没人点按钮）⟹ lock=true、表 4 项
  ③ 自动标定出来的表，Ω₀ 确实随 λ 变（不是写死 4.2）
  ④ 呼吸跟随时，P.OM0 会被按 λ 插值接管（改 R.manualLam ⟹ P.OM0 跟着变）
  ⑤ URL 加 ?symlock=0 ⟹ def=false，等 8 s 后 lock 仍为 false、Ω₀ 停在 9.6

用法：py -3.12 scripts_补充/_probe_v9_symdef.py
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
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

fails, notes = [], []


def A(cond, msg):
    print(('  OK   ' if cond else '  FAIL ') + msg)
    if not cond:
        fails.append(msg)


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


class Session(object):
    """一个 headless 页面 + CDP 会话；with 语句退出时自动收摊（只杀自己的 PID）。"""

    def __init__(self, query=''):
        self.query = query

    def __enter__(self):
        self.port, self.cdp = free_port(), free_port()
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
        self.httpd = socketserver.ThreadingTCPServer(('127.0.0.1', self.port), handler)
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        time.sleep(0.3)
        prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_symdef_%d' % self.cdp)
        url = 'http://127.0.0.1:%d/%s%s' % (self.port, PAGE, self.query)
        self.proc = subprocess.Popen(
            [CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
             '--user-data-dir=' + prof, '--remote-debugging-port=%d' % self.cdp,
             '--window-size=1400,900', url],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ws_url = None
        for _ in range(120):
            try:
                with urllib.request.urlopen('http://127.0.0.1:%d/json' % self.cdp, timeout=1) as r:
                    for t in json.load(r):
                        if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                            ws_url = t['webSocketDebuggerUrl']
                if ws_url:
                    break
            except Exception:
                pass
            time.sleep(0.25)
        assert ws_url, '拿不到 CDP'
        import websocket
        self.ws = websocket.create_connection(ws_url, timeout=900)
        self.mid = [0]
        self.call('Runtime.enable')
        for _ in range(200):
            if self.ev('!!window.__egg && !!window.__eggSym'):
                break
            time.sleep(0.25)
        return self

    def call(self, m, p=None):
        self.mid[0] += 1
        self.ws.send(json.dumps({'id': self.mid[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get('id') == self.mid[0]:
                return r

    def ev(self, e):
        r = self.call('Runtime.evaluate',
                      {'expression': e, 'returnByValue': True, 'timeout': 900000})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:700]}
        return res.get('result', {}).get('value')

    def __exit__(self, *a):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            self.httpd.shutdown()


def main():
    print('—— ① 默认打开页面（不带参数）——')
    with Session('') as s:
        time.sleep(1.2)
        d = s.ev('window.__eggSym.def')
        A(d is True, '__eggSym.def === true（实测 %r）⟹ 默认开启' % (d,))
        st = s.ev('window.__eggSym.state()') or {}
        A(st.get('def') is True, 'state().def === true')
        if st.get('job'):
            notes.append('进入页面 1.2 s 时已在自动标定中（job=true）')

        print('—— ② 无人点击，自动完成标定 ——')
        t0 = time.time()
        st = {}
        while time.time() - t0 < 180:
            st = s.ev('window.__eggSym.state()') or {}
            if not st.get('job') and st.get('tab'):
                break
            time.sleep(1.5)
        el = time.time() - t0
        tab = st.get('tab') or []
        A(bool(tab), '自动标定产出 %d 项表（用时 %.1f s，全程无人点按钮）' % (len(tab), el))
        A(st.get('lock') is True, 'auto 完成后 lock=true（实测 %r）' % (st.get('lock'),))
        for lam, om in tab:
            print('       λ=%.2f  Ω₀=%.3f' % (lam, om))
        oms = [o for _, o in tab]
        A(len(oms) >= 4, '表项 ≥ 4（实测 %d）' % len(oms))
        if len(oms) >= 2:
            A(max(oms) - min(oms) > 0.05,
              'Ω₀ 随 λ 变化 %.2f~%.2f（跨度 %.2f）⟹ 不是写死 4.2'
              % (min(oms), max(oms), max(oms) - min(oms)))

        print('—— ③ 呼吸时 P.OM0 被按 λ 插值接管 ——')
        s.ev("window.__egg.R.breathing=false;window.__egg.R.manual=true;")
        got = []
        for lam in (0.0, 0.5, 1.0):
            s.ev("window.__egg.R.manualLam=%f;" % lam)
            time.sleep(0.7)
            om = s.ev('+window.__egg.P.OM0.toFixed(3)')
            sv = s.ev("document.getElementById('vOM').textContent")
            got.append((lam, om, sv))
            print('       λ=%.2f  →  P.OM0=%.3f   标签=%s' % (lam, om, sv))
        vals = [g[1] for g in got]
        A(max(vals) - min(vals) > 0.05, 'λ 0→1 过程中 Ω₀ 实际被改写（%.2f → %.2f → %.2f）'
          % (vals[0], vals[1], vals[2]))
        A(abs(parse(got[-1][2]) - got[-1][1]) < 0.02,
          '滑杆读数 vOM 与 P.OM0 同步（%s vs %.3f）' % (got[-1][2], got[-1][1]))
        # 表端点应被精确命中（λ=1 时 Ω₀ 应等于表末项）
        if tab:
            A(abs(vals[2] - tab[-1][1]) < 0.06,
              'λ=1 时 Ω₀=%.3f 与表末项 %.3f 一致' % (vals[2], tab[-1][1]))

        print('—— ④ 按钮仍可手动关闭并恢复原 Ω₀ ——')
        s.ev("window.__eggSym.stop()")
        time.sleep(0.4)
        st2 = s.ev('window.__eggSym.state()') or {}
        A(st2.get('lock') is False, 'stop() 后 lock=false')
        A(abs((s.ev('window.__egg.P.OM0') or 0) - 9.6) < 1e-6,
          'stop() 后 Ω₀ 回到标定前的 9.6（实测 %r）' % (s.ev('window.__egg.P.OM0'),))

    print()
    print('—— ⑤ 对照：?symlock=0 必须保持关闭 ——')
    with Session('?symlock=0') as s:
        time.sleep(2.0)
        d = s.ev('window.__eggSym.def')
        A(d is False, '?symlock=0 ⟹ def === false（实测 %r）' % (d,))
        time.sleep(6.0)
        st = s.ev('window.__eggSym.state()') or {}
        A(st.get('lock') is False, '等了 8 s，lock 仍为 false（实测 %r）' % (st.get('lock'),))
        A(not st.get('tab'), '未产生标定表（tab=%r）' % (st.get('tab'),))
        om = s.ev('window.__egg.P.OM0')
        A(abs((om or 0) - 9.6) < 1e-6, 'Ω₀ 停在默认 9.6（实测 %r）' % (om,))

    print()
    for n in notes:
        print('  ·', n)
    for m in fails:
        print('  FAIL', m)
    print('==== %d FAIL ====' % len(fails))
    return 0 if not fails else 1


def parse(x):
    try:
        return float(x)
    except Exception:
        return float('nan')


if __name__ == '__main__':
    sys.exit(main())
