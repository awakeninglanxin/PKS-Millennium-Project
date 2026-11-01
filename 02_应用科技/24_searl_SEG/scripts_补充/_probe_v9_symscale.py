# -*- coding: utf-8 -*-
"""_probe_v9_symscale.py —— 等密标定表「参考尺度」改造的验收（蛋外鞘 2026-11-01）

背景：R 下限放到 0.05 后暴露 —— SYM_OM=[3,4.5,6,8] 是 R=4 时的物理 Ω₀，
      但 symStep / symApply 都没乘 s^1.5，而 applySim 里 P.OM0=R.OM0*s^1.5。
      ⟹ R=0.05 时标定扫的是应有值（0.0134）的 224~600 倍，整表错位（而等密默认开启）。

验五件事：
  ① symRef() = s^1.5（R=4 → 1；R=0.05 → 1.398e-3）
  ② symApply 应用表时乘 symRef：注入参考表 [[0.5,9.6],[1,9.6]]，R=0.05 时 P.OM0 应 ≈0.0134214
     （改之前这里会得到 9.6 —— 900 倍）
  ③ symStop 还原也乘 symRef（P.OM0 回到 R.OM0*s^1.5，不是 R.OM0）
  ④ 在 R=0.05 下真跑一次标定：表内数值必须落在参考尺度（1.2~20），P.OM0 必须是物理小量（<0.1）
  ⑤ 标定完 ratio(λ=1) ≈ 1（等密真的成立，不是「小而无意义」）

顺序刻意：**先用 R=0.05 一路做完，不再切回 R=4**
（实测「做过若干次 symRatio 之后再把 R 切回 4」会让页面长时间卡在重积分里，探针会挂）。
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
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

fails = []


def A(cond, msg):
    print(('  OK   ' if cond else '  FAIL ') + msg)
    if not cond:
        fails.append(msg)


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


class Session(object):
    def __enter__(self):
        self.port, self.cdp = free_port(), free_port()
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
        self.httpd = socketserver.ThreadingTCPServer(('127.0.0.1', self.port), handler)
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        time.sleep(0.3)
        prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_ss_%d' % self.cdp)
        url = 'http://127.0.0.1:%d/%s' % (self.port, PAGE)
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
        self.ws = websocket.create_connection(ws_url, timeout=300)
        self.mid = [0]
        self.call('Runtime.enable')
        for _ in range(200):
            if self.ev('!!window.__egg'):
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
                      {'expression': e, 'returnByValue': True, 'timeout': 180000})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:600]}
        return res.get('result', {}).get('value')

    def __exit__(self, *a):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            self.httpd.shutdown()


SET_R = ("(function(){var s=document.getElementById('sR');s.value='__V__';"
         "s.dispatchEvent(new Event('input',{bubbles:true}));"
         "var E=window.__egg;return {P:+E.P.R, s:+E.simS(), OM0:+E.P.OM0, RC:+E.P.RC.toFixed(6)};})()")

FAKE = ("(function(){var E=window.__egg,R=E.R;"
        "R.symTab=[[0.5,9.6],[1.0,9.6]];R.symLock=true;"
        "return true;})()")

READ_OM = "(function(){return {P:+window.__egg.P.OM0, R:+window.__egg.R.OM0, s:+window.__egg.simS()};})()"

STOP = ("(function(){window.__eggSym.stop();var E=window.__egg;"
        "return {P:+E.P.OM0, R:+E.R.OM0, s:+E.simS(), lock:!!E.R.symLock};})()")


def main():
    with Session() as s:
        print('—— ① 先把 R 拉到 0.05（顺序：一开始就设，避免中途切 R）——')
        r1 = s.ev(SET_R.replace('__V__', '0.05')) or {}
        print('       ', r1)
        A(abs((r1.get('s') or 0) - 0.0125) < 1e-9, 's = R/4 = 0.0125（实测 %r）' % (r1.get('s'),))
        sref = 0.0125 ** 1.5
        print('        期望 symRef = s^1.5 = %.9f' % sref)
        time.sleep(2.0)

        print('—— ② 注入参考表 [[0.5,9.6],[1,9.6]]，看全局 P.OM0 被写成什么 ——')
        s.ev(FAKE)
        time.sleep(0.6)
        om = s.ev(READ_OM) or {}
        want = 9.6 * sref
        print('        P.OM0 = %r（期望 9.6×s^1.5 = %.9f；改之前会是 9.6）' % (om.get('P'), want))
        A(om.get('P') is not None and abs(om.get('P') - want) < 1e-6,
          'symApply 乘了 s^1.5（P.OM0=%.9f vs 期望 %.9f，改之前是 9.6 ⟹ 差 715 倍）'
          % (om.get('P') or -1, want))

        print('—— ③ symStop 还原也要乘 s^1.5 ——')
        st = s.ev(STOP) or {}
        print('       ', st)
        rwant = 9.6 * sref
        A(st.get('lock') is False, 'symLock 已关')
        A(abs((st.get('R') or 0) - 9.6) < 1e-9,
          'R.OM0 回到参考值 9.6（滑杆同口径；实测 %r）' % (st.get('R'),))
        A(abs((st.get('P') or 0) - rwant) < 1e-6,
          'P.OM0 = 9.6×s^1.5 = %.9f（实测 %r）' % (rwant, st.get('P')))

        print('—— ④ 在 R=0.05 下真跑一次标定 ——')
        s.ev("window.__egg.R.breathing=true;window.__egg.R.manual=false;")
        s.ev("window.__eggSym.start()")
        tab, t0 = None, time.time()
        for _ in range(140):
            time.sleep(0.5)
            stt = s.ev("window.__eggSym.state()") or {}
            if stt.get('lock'):
                tab = stt.get('tab')
                break
        print('        标定耗时 %.1f s' % (time.time() - t0))
        if not tab:
            A(False, '标定没完成（140×0.5 s 内未 lock）')
        else:
            pretty = [(a[0], a[1]) for a in tab]
            print('        表（参考尺度）=', pretty)
            A(all(1.2 - 1e-9 <= a[1] <= 20 + 1e-9 for a in tab),
              '表内数值都落在参考尺度区间 [1.2,20]（说明扫的是参考值、不是被缩了 715 倍的物理值）')
            om2 = s.ev(READ_OM) or {}
            print('        标定后的 P.OM0 = %r（s^1.5=%.6f）' % (om2.get('P'), sref))
            A(om2.get('P') is not None and om2.get('P') < 0.1,
              'P.OM0 是物理小量 < 0.1（实测 %r；改之前这里会是 3~8）' % (om2.get('P'),))
            ref_om = (om2.get('P') or 0) / sref if om2.get('P') else 0
            A(1.2 <= ref_om <= 20,
              'P.OM0/s^1.5 = %.3f 落在参考区间 ⟹ 两边同乘、量纲自洽' % ref_om)

            print('—— ⑤ 等密真的成立吗：ratio(λ=1) 应 ≈ 1 ——')
            rat = s.ev("window.__eggSym.ratio(1.0,28)")
            print('        ratio(λ=1) = %r' % (rat,))
            A(isinstance(rat, (int, float)) and abs(rat - 1) < 0.25,
              '密度比 ≈ 1（实测 %.4f，容差 0.25：插值 4 档 + 28 颗抽样噪声）' % (rat or -1))

    print()
    for m in fails:
        print('  FAIL', m)
    print('==== %d FAIL ====' % len(fails))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
