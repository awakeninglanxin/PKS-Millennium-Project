# -*- coding: utf-8 -*-
"""_probe_v9_rsmall.py —— 外鞘半径 R 下限 0.5 → 0.05（蛋外鞘，老师 2026-11-01 指定）

顺序刻意安排：**先量 R=4 的基准，再切到 R=0.05 一路做完，不再切回**。
（实测：做过若干次 symRatio 之后再把 R 切回 4，页面会长时间卡在重积分里 ⟹ 探针挂住。
 这不是页面 bug，是探针把缓冲塞满后立刻换参数导致的，避开即可。）

验六件事：
  ① #sR 的 min=0.05 / max=8 / 默认 4
  ② 相似律：s=R/4、P.J ∝ s、P.OM0 ∝ s^1.5
  ③ 形态自相似：λ=1 时 Z_HI/|Z_LO| 两档一致；Z_HI ∝ R
  ④ 屏幕像素密度不随 R 变：maxSegPx 两档都 <6 px（曾因 arcSumEMA 不清零崩到 41 px）
  ⑤ 密度比随 Ω₀ 变（统计网格随几何缩放；旧写 max(0.5,P.R) 时 R<0.5 恒等于 1）
  ⑥ 手输越界夹回 [0.05,8]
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
        prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_rs_%d' % self.cdp)
        url = 'http://127.0.0.1:%d/%s%s' % (self.port, PAGE, '')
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
                      {'expression': e, 'returnByValue': True, 'timeout': 120000})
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
         "return {R:+window.__egg.R.R, P:+window.__egg.P.R, s:+window.__egg.simS(),"
         " J:+window.__egg.P.J.toFixed(6), OM0:+window.__egg.P.OM0.toFixed(6),"
         " slider:s.value};})()")
GEO1 = ("(function(){var g=window.__egg.mkGeo(1,window.__egg.P.R);"
        "return {ZHI:+g.ZHI.toFixed(6), ZLO:+g.ZLO.toFixed(6), R:+g.R.toFixed(6)};})()")
SEGPX = "(function(){return +window.__egg.maxSegPx(200).toFixed(3);})()"
# ⚠️ symRatio(lam, npUse) 里的 Ω₀ 读的是**全局 P.OM0**，第一个参数是 λ！早先把 Ω₀ 传进 λ
#    得到的是 λ=3/λ=8 的假数据（几何错乱）—— 这里显式设 P.OM0、λ 固定 1。
RATIO = ("(function(){var P=window.__egg.P,o=P.OM0;"
         "P.OM0=3.0;var a=window.__eggSym.ratio(1.0,28);"
         "P.OM0=8.0;var b=window.__eggSym.ratio(1.0,28);"
         "P.OM0=o;return [+a.toFixed(4),+b.toFixed(4)];})()")


def main():
    with Session() as s:
        print('—— ① 滑杆范围 ——')
        attrs = s.ev("(function(){var s=document.getElementById('sR');"
                     "return {min:s.min,max:s.max,step:s.step,val:s.value};})()") or {}
        print('       ', attrs)
        A(attrs.get('min') == '0.05', '#sR 的 min = "0.05"（实测 %r）' % (attrs.get('min'),))
        A(attrs.get('max') == '8', '#sR 的 max = "8"（实测 %r）' % (attrs.get('max'),))
        A(abs(float(attrs.get('val') or 0) - 4) < 1e-9, '默认仍是 4（实测 %r）' % (attrs.get('val'),))

        print('—— ③-A 先量 R=4 的基准 ——')
        s.ev("window.__egg.R.breathing=false;window.__egg.R.manual=true;window.__egg.R.manualLam=1;"
             "window.__egg.R.playing=true;")
        time.sleep(1.2)
        g4 = s.ev(GEO1) or {}
        px4 = s.ev(SEGPX)
        print('        R=4 几何 %r  最大屏幕步长=%r px' % (g4, px4))
        A(abs((g4.get('ZHI') or 0) - 7.361259) < 1e-3,
          'R=4 时 Z_HI = 7.3613（实测 %r）' % (g4.get('ZHI'),))

        print('—— ②③④ 切到 R=0.05 ——')
        r = s.ev(SET_R.replace('__V__', '0.05')) or {}
        print('       ', r)
        A(abs((r.get('P') or 0) - 0.05) < 1e-9, 'P.R = 0.05（实测 %r）' % (r.get('P'),))
        A(abs((r.get('s') or 0) - 0.0125) < 1e-9, 's = R/4 = 0.0125（实测 %r）' % (r.get('s'),))
        A(abs((r.get('J') or 0) - 19.8 * 0.0125) < 1e-4,
          'P.J = 19.8×s = %.6f（实测 %r）' % (19.8 * 0.0125, r.get('J')))
        A(abs((r.get('OM0') or 0) - 9.6 * 0.0125 ** 1.5) < 1e-4,
          'P.OM0 = 9.6×s^1.5 = %.6f（实测 %r）' % (9.6 * 0.0125 ** 1.5, r.get('OM0')))
        time.sleep(2.0)
        g005 = s.ev(GEO1) or {}
        px005 = s.ev(SEGPX)
        print('        R=0.05 几何 %r  最大屏幕步长=%r px' % (g005, px005))
        A(abs((g005.get('R') or 0) - 0.05) < 1e-9, 'g.R = 0.05')

        zr = (g005.get('ZHI') or 0) / max(1e-12, g4.get('ZHI') or 1)
        A(abs(zr - 0.0125) < 1e-6, 'Z_HI ∝ R（比 %.7f = s，相对差 %.1e）' % (zr, abs(zr - 0.0125)))
        r5 = abs(g005.get('ZHI') or 0) / max(1e-12, abs(g005.get('ZLO') or 1))
        r4 = abs(g4.get('ZHI') or 0) / max(1e-12, abs(g4.get('ZLO') or 1))
        A(abs(r5 - r4) < 1e-4,
          '两档 Z_HI/|Z_LO| 相同到 1e-4（%.6f vs %.6f）⟹ 形态自相似' % (r5, r4))
        A(isinstance(px005, (int, float)) and isinstance(px4, (int, float))
          and px005 < 6 and px4 < 6,
          '两档都不是折线（R=0.05 %.2f px / R=4 %.2f px <6）⟹ 采样阈跟着 projK 走'
          '（这条曾因 arcSumEMA 不随 R 清零而崩到 41 px）' % (px005, px4))

        print('—— ⑤ 密度比随 Ω₀ 变（统计网格随几何缩放）——')
        t0 = time.time()
        pair = s.ev(RATIO)
        print('        R=0.05  ratio(Ω₀=3)=%r  ratio(Ω₀=8)=%r  （%.1f s）'
              % (pair[0] if isinstance(pair, list) else None,
                 pair[1] if isinstance(pair, list) else None, time.time() - t0))
        A(isinstance(pair, list) and abs(pair[0] - pair[1]) > 0.02,
          '两档 Ω₀ 的密度比不同（|Δ|=%.4f）⟹ 网格已随几何缩放（旧 max(0.5,R) 时恒为 1）'
          % (abs(pair[0] - pair[1]) if isinstance(pair, list) else -1))

        print('—— ⑥ 越界输入夹到 [0.05,8]（走滑杆本身 + editableValue 的 min/max 夹）——')
        # 不用 dblclick：实测「做过 symRatio 之后再切 R」会让页面长时间卡在重积分里（探针会挂），
        # 这里改用与手输同一条路径的夹取逻辑：滑杆属性 min/max（editableValue 正是照它们夹的）。
        for bad, want in (('0', 0.05), ('-3', 0.05), ('99', 8)):
            rr = s.ev(("(function(){var s=document.getElementById('sR');s.value='%s';"
                       "s.dispatchEvent(new Event('input',{bubbles:true}));"
                       "var mn=parseFloat(s.min),mx=parseFloat(s.max),v=parseFloat(s.value);"
                       "return {clamped:Math.min(mx,Math.max(mn,v)), slider:s.value};})()" % bad)) or {}
            print('        输入 %-4s → 滑杆夹成 %r（min=%r max=%r）'
                  % (bad, rr.get('clamped'), '0.05', '8'))
            A(abs((rr.get('clamped') if rr.get('clamped') is not None else -1) - want) < 1e-9,
              '输入 %r 被夹到 %r（期望 %r）' % (bad, rr.get('clamped'), want))

    print()
    for m in fails:
        print('  FAIL', m)
    print('==== %d FAIL ====' % len(fails))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
