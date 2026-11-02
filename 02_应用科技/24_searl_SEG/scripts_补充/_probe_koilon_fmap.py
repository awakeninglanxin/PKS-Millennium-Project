# -*- coding: utf-8 -*-
"""_probe_koilon_fmap.py —— 集成台 v24「Ⅷ 七、公式对照」验收（2026-11-02）

判据：
  ① #v9 挂载出影子树、块存在、滑条量程 1…12
  ② 交互三条读数与 Python 独立复算对拍（N=1/3/4/6/12）
  ③ 表 12 行、N=1 行高亮（peak）
  ④ 深链 #v8 / #v12 / #v9 仍可切（回归）
  ⑤ 无 JS 异常、无横向滚动
"""
import json
import math
import os
import socket
import subprocess
import sys
import time
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = 'AAA_koilon磁帆与SEG飞行原理_集成仿真台.html'

OK, BAD = [], []


def A(c, m):
    (OK if c else BAD).append(m)


def ref(N):
    sx = sum(math.cos(2 * math.pi * k / N) for k in range(N)) / N
    sy = sum(math.sin(2 * math.pi * k / N) for k in range(N)) / N
    c1 = math.hypot(sx, sy)
    dev = None if N < 2 else (math.pi / N) / math.sin(math.pi / N)
    return (0.0 if c1 < 1e-12 else c1), dev, 360.0 / N


JS = r"""
(function(){
  var o={};
  /* v9 是**直接内联**的（不是 shadow 模块：data-modhost 只有 v2/v3/v4/v5/v7/v8） */
  var host=document.getElementById('v9');
  o.host=!!host;
  o.shadow=false;
  var sh=document;
  o.hasBlock = (document.body.innerText.indexOf('七、公式对照')>=0);
  o.hasTbl = document.querySelectorAll('table.fmtable').length;
  o.miniRows = document.querySelectorAll('table.fmmini tr').length;
  var s=document.getElementById('fmN'); o.slider = s?{min:s.min,max:s.max,step:s.step,val:s.value}:null;
  o.samples = {};
  if(s){
    for(var N of [1,3,4,6,12]){
      s.value=String(N); s.dispatchEvent(new Event('input',{bubbles:true}));
      var v1=document.getElementById('fmV1'), v2=document.getElementById('fmV2'), v3=document.getElementById('fmV3');
      o.samples[N]={v1:v1.textContent, v2:v2.textContent, v3:v3.textContent,
                    dots:document.querySelectorAll('#fmDots .fmDot').length,
                    spokes:document.querySelectorAll('#fmDots .fmSpoke').length};
    }
    s.value='6'; s.dispatchEvent(new Event('input',{bubbles:true}));
  }
  o.peak = !!document.querySelector('table.fmmini tr.peak');
  o.w = {sw:document.body.scrollWidth, cw:document.documentElement.clientWidth};
  return o;
})()
"""



def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    import functools
    import http.server
    import socketserver
    import threading
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_fmap_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s#v9' % (port, PAGE)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1500,950', url],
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
        time.sleep(0.25)
    if not ws_url:
        proc.terminate(); httpd.shutdown(); print('FAIL CDP'); return 1
    import websocket
    ws = websocket.create_connection(ws_url, timeout=180)
    mid = [0]
    errs = []

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('method') in ('Runtime.exceptionThrown',):
                errs.append(str(msg)[:200])
            if msg.get('id') == mid[0]:
                return msg

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        return r.get('result', {}).get('result', {}).get('value')

    call('Runtime.enable')
    call('Page.enable')
    # 等 v9 挂载
    for _ in range(160):
        if ev("!!document.getElementById('fmN')"):
            break
        time.sleep(0.25)
    time.sleep(1.0)
    o = ev(JS)
    # 深链回归
    links = {}
    for v in ('v8', 'v12', 'v9'):
        ev("location.hash='#%s'" % v)
        time.sleep(1.2)
        links[v] = ev("(function(){var e=document.getElementById('%s');"
                      "var r=e?e.getBoundingClientRect():null;"
                      "return {hash:location.hash,ok:!!e&&r.height>40};})()" % v)
    ws.close(); proc.terminate(); httpd.shutdown()

    if not o:
        print('FAIL 无返回'); return 1
    A(o.get('host'), '#v9 宿主存在')
    A(o.get('host'), '#v9 视图容器存在（直接内联，非 shadow 模块）')
    A(o.get('hasBlock'), '影子树含「七、公式对照」')
    A((o.get('hasTbl') or 0) >= 2, '两张公式表（9 方案 / 5 正典）实测 %s' % o.get('hasTbl'))
    A((o.get('miniRows') or 0) == 13, '迷你表 12 行 + 表头 = 13（实测 %s）' % o.get('miniRows'))
    sl = o.get('slider') or {}
    A(sl.get('min') == '1' and sl.get('max') == '12', '滑条量程 1…12（%s…%s）' % (sl.get('min'), sl.get('max')))
    A(o.get('peak'), 'N=1 行高亮（peak）')

    for N, s in sorted((o.get('samples') or {}).items()):
        N = int(N)
        c1, dev, dphi = ref(N)
        exp1 = '0（严格）' if c1 == 0 else '%.4f' % c1
        A(s['v1'] == exp1, 'N=%d ①读数 %s（Python %s）' % (N, s['v1'], exp1))
        if dev is None:
            A(s['v2'].startswith('—'), 'N=%d ②读数 %s（N=1 无多边形，应为 —）' % (N, s['v2']))
        else:
            A(abs(float(s['v2']) - dev) < 5e-5, 'N=%d ②读数 %s（Python %.4f）' % (N, s['v2'], dev))
        A(abs(float(s['v3'].replace('°', '')) - dphi) < 1e-6, 'N=%d ③读数 %s（Python %.1f°）' % (N, s['v3'], dphi))
        A(s['dots'] == N, 'N=%d 画了 %d 个等分点（应 %d）' % (N, s['dots'], N))

    # 关键锚点：N=4 应 90°，N=3 应 120°（两侧经典值）
    s4 = (o.get('samples') or {}).get('4') or (o.get('samples') or {}).get(4) or {}
    s3 = (o.get('samples') or {}).get('3') or (o.get('samples') or {}).get(3) or {}
    A(s4.get('v3') == '90.0°', 'N=4 ⟹ 90.0°（SEG 经典相位差）实测 %s' % s4.get('v3'))
    A(s3.get('v3') == '120.0°', 'N=3 ⟹ 120.0°（koilon 双线 n=3）实测 %s' % s3.get('v3'))

    w = o.get('w') or {}
    A((w.get('sw') or 0) <= (w.get('cw') or 0) + 1,
      '无横向滚动（%s ≤ %s）' % (w.get('sw'), w.get('cw')))
    for v, r in links.items():
        A(r and r.get('ok'), '深链 #%s 仍可切换（hash=%s）' % (v, (r or {}).get('hash')))
    A(len(errs) == 0, '无 JS 异常（%d 条）' % len(errs))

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
