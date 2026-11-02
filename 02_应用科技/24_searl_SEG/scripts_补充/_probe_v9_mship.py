# -*- coding: utf-8 -*-
"""_probe_v9_mship.py —— v9.31「整机质量 M 输入」验收（2026-11-02）

判据（Python 独立复算 vs 页面 JS）：
  ① 默认 mship=19.5 ⟹ Mring=Mtot=19.5、Madd=0 ⟹ **与 v9.30 逐位同值**（默认不破）
  ② mship=200 ⟹ Mtot=200、Madd=180.5、a 恰为 19.5/200 倍
  ③ mship=10（< 三环 19.5）⟹ clamp 到 19.5，a 不虚高
  ④ 环质量占比 share 之和 = 1 且三值不随 mship 变（占比只认三环）
  ⑤ 面板文字出现「整机 200.0 kg」「附加 180.50 kg」
  ⑥ 滑条量程 19.5…2000、step 0.5；#sres 仍在 #wres 下方且页面无横向滚动
"""
import functools
import hashlib
import http.server
import json
import math
import os
import socket
import socketserver
import subprocess
import threading
import time
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'
MU0 = 4 * math.pi * 1e-7
RJET, B0, G0 = 0.1923, 2.0, 9.80665
MS = [4.25, 4.50, 10.75]
MRING = sum(MS)

OK = []
BAD = []


def A(c, m):
    (OK if c else BAD).append(m)


def near(a, b, tol=1e-9):
    if a is None or b is None:
        return False
    return abs(a - b) <= tol * max(1.0, abs(b))


def ref_side(rout=0.9, e=0.02, m=7, mship=MRING):
    F1 = sum((B0 * (RJET / (rout * k / 3)) ** 2) ** 2 / (2 * MU0) * 2 * math.pi * (rout * k / 3) ** 2
             for k in (1, 2, 3))
    mm = int(round(m))
    Fs = 0.0 if mm <= 0 else (F1 * (1 + e) if mm == 1 else F1 * e * mm / 2)
    M = max(MRING, mship)
    return F1, Fs, M, Fs / M


JS = r"""
(function(){
  var out={},E=window.__egg;
  if(!E||typeof E.segCalc!=='function') return {fatal:'__egg.segCalc 未导出'};
  function snap(){var q=E.segCalc();return {Mring:q.Mring,Mtot:q.Mtot,Madd:q.Madd,
    a:q.a,ag:q.ag,F1:q.F1,Fs:q.Fs,share:q.share,share3:q.share3};}
  var s=document.getElementById('sSMS');
  out.slider = s?{min:s.min,max:s.max,step:s.step,val:s.value}:null;
  /* 默认 m=0 ⟹ F_side≡0 ⟹ a 恒 0，比不出质量效应；先给 m=7/e=0.02 的有推力档 */
  E.setSeg('m',7); E.setSeg('e',0.02);
  out.d0 = snap();
  var t0=(document.getElementById('sout')||{}).textContent||'';
  E.setSeg('mship',200);
  out.d200 = snap();
  var t200=(document.getElementById('sout')||{}).textContent||'';
  E.setSeg('mship',10);
  out.d10 = snap();
  E.setSeg('mship',19.5);
  out.dback = snap();
  out.txt={m19:t0.slice(0,0), has200:t200.indexOf('整机 200.0 kg')>=0,
           hasAdd:t200.indexOf('180.50')>=0,
           hasSliderTitle:(s? (s.previousElementSibling.title||'') : '')};
  var d=document.getElementById('sres'),w=document.getElementById('wres');
  var rd=d.getBoundingClientRect(),rw=w.getBoundingClientRect();
  out.box={top:Math.round(rd.top),wbot:Math.round(rw.bottom),
           scrollW:document.body.scrollWidth,cliW:document.body.clientWidth};
  return out;
})()
"""


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_mship_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1400,900', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(150):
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
        proc.terminate(); httpd.shutdown(); print('FAIL CDP'); return 1
    import websocket
    ws = websocket.create_connection(ws_url, timeout=180)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        return r.get('result', {}).get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(140):
        if ev('!!(window.__egg&&window.__egg.segCalc)'):
            break
        time.sleep(0.25)
    time.sleep(0.8)
    o = ev(JS)
    ws.close(); proc.terminate(); httpd.shutdown()

    if not o or o.get('fatal'):
        print('FATAL', o); return 1

    F1, Fs, Mref, aref = ref_side(mship=MRING)
    print('== ① 默认 19.5 kg（必须与 v9.30 同值）')
    d0 = o['d0']
    A(near(d0['Mring'], MRING), 'Mring = 19.50 kg（页面 %.4f）' % d0['Mring'])
    A(near(d0['Mtot'], MRING), '默认 Mtot = 19.50 kg（页面 %.4f）' % d0['Mtot'])
    A(abs(d0['Madd']) < 1e-12, '默认 Madd = 0（页面 %.3e）' % d0['Madd'])
    A(near(d0['F1'], F1, 1e-9), 'F₁ = %.4f N（Python %.4f）' % (d0['F1'], F1))
    A(near(d0['a'], aref, 1e-9), 'a = F/M = %.6f m/s²（Python %.6f）' % (d0['a'], aref))

    print('== ② 200 kg')
    F1b, Fsb, M200, a200 = ref_side(mship=200.0)
    d2 = o['d200']
    A(near(d2['Mtot'], 200.0), 'Mtot = 200.0（页面 %.4f）' % d2['Mtot'])
    A(near(d2['Madd'], 200.0 - MRING), 'Madd = 180.50（页面 %.4f）' % d2['Madd'])
    A(near(d2['a'], a200, 1e-9), 'a = %.6f m/s²（Python %.6f）' % (d2['a'], a200))
    A(near(d2['a'] / d0['a'], MRING / 200.0, 1e-12),
      'a 按 19.5/200 = %.6f 倍缩小（实测 %.6f）' % (MRING / 200.0, d2['a'] / d0['a']))
    A(near(d2['Fs'], d0['Fs'], 1e-12), 'F_side 与质量无关（%.2f N）' % d2['Fs'])
    A(o['txt']['has200'], '面板文字含「整机 200.0 kg」')
    A(o['txt']['hasAdd'], '面板文字含「180.50」（附加质量）')

    print('== ③ 10 kg 低于三环 ⟹ clamp')
    d10 = o['d10']
    A(near(d10['Mtot'], MRING), 'Mtot 被夹到 19.5（页面 %.4f）' % d10['Mtot'])
    A(abs(d10['Madd']) < 1e-12, 'Madd = 0（不许出现负附加质量 %.3e）' % d10['Madd'])

    print('== ④ 环质量占比只认三环')
    for tag in ('d0', 'd200', 'd10'):
        sh = o[tag]['share']
        A(abs(sum(sh) - 1) < 1e-12, '%s Σshare = 1（%.15f）' % (tag, sum(sh)))
        A(all(near(sh[i], MS[i] / MRING, 1e-12) for i in range(3)),
          '%s share = 三环占比 %.4f/%.4f/%.4f' % (tag, sh[0], sh[1], sh[2]))

    print('== ⑤ 滑条量程')
    sl = o['slider'] or {}
    A(abs(float(sl.get('min', 0)) - 19.5) < 1e-9, 'min = 19.5（%s）' % sl.get('min'))
    A(abs(float(sl.get('max', 0)) - 2000) < 1e-9, 'max = 2000（%s）' % sl.get('max'))
    A(abs(float(sl.get('step', 0)) - 0.5) < 1e-9, 'step = 0.5（%s）' % sl.get('step'))

    print('== ⑥ 布局')
    bx = o['box']
    A(bx['top'] >= bx['wbot'] - 1, '#sres 仍在 #wres 下方（%d ≥ %d）' % (bx['top'], bx['wbot']))
    A(bx['scrollW'] <= bx['cliW'] + 1, '无横向滚动（%d ≤ %d）' % (bx['scrollW'], bx['cliW']))

    print('=' * 74)
    for m in OK:
        print('  OK   ' + m)
    for m in BAD:
        print('  FAIL ' + m)
    print('=' * 74)
    print('%d OK / %d FAIL' % (len(OK), len(BAD)))
    return 0 if not BAD else 2


if __name__ == '__main__':
    raise SystemExit(main())
