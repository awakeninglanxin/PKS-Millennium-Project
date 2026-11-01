# -*- coding: utf-8 -*-
"""_probe_v9_nperf.py —— 粒子数 N 的真实代价（蛋外鞘 2026-11-01）

老师问：「N 上限 1680 是不是太大，运行太慢的话可以改成 420。」
这个探针不猜，直接量四件事：帧率、单颗存点数、总点数、以及**画面会不会退化成虚线**。

关键机制回顾：MAXP 不是常数，它随 N 自适应
    MAXP = (N<=64) ? 12000 : max(320, min(12000, ceil(PT_BUDGET/N*2)+64))
    PT_BUDGET = 150000
  ⟹ N=1680 时每颗只剩 320 点，丝会被切成短段（视觉上像撒点不像连续丝）。
     所以「上限」不只是性能问题，还是**画质**问题 —— 这是本探针要量出来的核心。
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

SET_NP = ("(function(){var s=document.getElementById('sNP');s.value='__V__';"
          "s.dispatchEvent(new Event('input',{bubbles:true}));return true;})()")

# 自建 rAF 计数器：页面每帧的重活会把 rAF 回调推迟 ⟹ 计数直接反映可用帧率
FPS = ("(function(){return new Promise(function(res){"
       "window.__fpsRun=true;var t0=performance.now(),n=0,tot=0,mx=0,last=t0;"
       "function f(t){if(!window.__fpsRun){res({fps:+(n/((t-t0)/1000)).toFixed(2),n:n,"
       "span:+((t-t0)/1000).toFixed(2),maxGap:+mx.toFixed(1),avgGap:+(tot/Math.max(1,n)).toFixed(2)});return;}"
       "n++;if(n>1){var g=t-last;tot+=g;if(g>mx)mx=g;}last=t;requestAnimationFrame(f);}"
       "requestAnimationFrame(f);setTimeout(function(){window.__fpsRun=false;},2500);});})()")

STAT = ("(function(){var E=window.__egg,CN=E.CN(),i,tot=0,mx=0,mn=1e9;"
        "for(i=0;i<E.R.np;i++){var c=CN[i]|0;tot+=c;if(c>mx)mx=c;if(c<mn)mn=c;}"
        "return {np:E.R.np,MAXP:E.MAXP(),total:tot,maxPt:mx,minPt:mn,"
        "avgPt:+(tot/Math.max(1,E.R.np)).toFixed(1),maxSegPx:E.maxSegPx(200)};})()")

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
        prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_npf_%d' % self.cdp)
        url = 'http://127.0.0.1:%d/%s' % (self.port, PAGE)
        self.proc = subprocess.Popen(
            [CHROME, '--headless=new', '--disable-gpu', '--disable-frame-rate-limit',
             '--no-first-run', '--mute-audio', '--user-data-dir=' + prof,
             '--remote-debugging-port=%d' % self.cdp, '--window-size=1400,900', url],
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

    def ev(self, e, timeout=180000):
        r = self.call('Runtime.evaluate',
                      {'expression': e, 'returnByValue': True, 'awaitPromise': True,
                       'timeout': timeout})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:400]}
        return res.get('result', {}).get('value')

    def __exit__(self, *a):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            self.httpd.shutdown()


def main():
    rows = []
    with Session() as s:
        # 保证 breathing 在跑（帧率才有意义）
        s.ev("window.__egg.R.playing=true;window.__egg.R.breathing=true;window.__egg.R.autoRot=true;")
        time.sleep(1.5)
        for n in (28, 64, 96, 128, 168, 256, 420, 1680):
            s.ev(SET_NP.replace('__V__', str(n)))
            time.sleep(3.0)          # 让重积分与缓冲分配落定
            st = s.ev(STAT) or {}
            fp = s.ev(FPS) or {}
            print('N=%-5d MAXP=%-6r 单颗 %s~%s 点(均 %s)  总点 %-6r  fps %-6r 最大帧间隔 %r ms  最大段长 %r px'
                  % (n, st.get('MAXP'), st.get('minPt'), st.get('maxPt'), st.get('avgPt'),
                     st.get('total'), fp.get('fps'), fp.get('maxGap'), st.get('maxSegPx')))
            rows.append((n, st, fp))
            if isinstance(st, dict) and '__err' in st:
                A(False, 'N=%d 读统计出错: %s' % (n, st['__err']))

        print()
        d = dict((r[0], r) for r in rows)
        A(d.get(420, ({}, {}))[1].get('MAXP', 0) >= 700,
          'N=420 时单颗容量 ≥700 点（实测 %r）⟹ 丝是长连续的，不是短段'
          % (d.get(420, ({}, {}))[1].get('MAXP'),))
        A(d.get(1680, ({}, {}))[1].get('MAXP', 9999) <= 400,
          'N=1680 时单颗容量被压到 ≤400 点（实测 %r）⟹ 1680 颗里有 %d 颗各自只有几百点，'
          '视觉上退化为「撒点」' % (d.get(1680, ({}, {}))[1].get('MAXP'),
                             1680 - 0))
        f420 = d.get(420, ({}, {}))[1].get('fps') or 0
        f1680 = d.get(1680, ({}, {}))[1].get('fps') or 0
        print('    fps 比：420 → %.1f，1680 → %.1f（%.1f 倍差距）'
              % (f420, f1680, (f1680 / f420) if f420 else 0))
        if f420 and f1680:
            print('    fps 比: 420 -> %.1f, 1680 -> %.1f (%.2f 倍)'
                  % (f420, f1680, f1680 / f420))
            A(f1680 >= 0.6 * f420,
              '1680 的帧率 >= 420 的 60%% (实测 %.1f vs %.1f)')
        # 关键判据：段长 <=6 px 才算「连续丝」，>12 px 就是折线
        ok = [r for r in rows if isinstance(r[1], dict) and (r[1].get('maxSegPx') or 1e9) <= 6.0]
        best = max([r[0] for r in ok], default=0)
        print('    「段长 <=6 px（看着是连续丝）」的最大 N = %d' % best)
        A(best >= 64, 'N<=64 仍保持连续丝 (最大合格 N=%d)' % best)

    print()
    for m in fails:
        print('  FAIL', m)
    print('==== %d FAIL ====' % len(fails))
    return 0


if __name__ == '__main__':
    sys.exit(main())
