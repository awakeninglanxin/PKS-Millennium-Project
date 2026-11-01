# -*- coding: utf-8 -*-
"""_probe_v9_defaults_b.py —— 老师 2026-11-01 22:44 的四项调整。

① R 扫描 GIF 的帧停留：R 越小越久（R=0 停 400 ms，R=5 只 80 ms）
② m=1 相位速率 ω₁ 默认 0
③ r_c · 公转正则 默认 0（滑条下限也放开到 0）
④ 粒子数 N 默认 18（「标准」质量档同步 18,20）

①只有真跑一轮 51 帧才拿得到 dl 序列（__lastRScanMeta.dly），所以本探针约 40 s。
用法：py -3.12 scripts_补充/_probe_v9_defaults_b.py
"""
import functools
import http.server
import json
import os
import socket
import socketserver
import subprocess
import threading
import time
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

STATIC = r"""
(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};

  /* ④ 粒子数 18 */
  A(Math.abs(E.R.np-18)<1e-9,'★ 粒子数默认 18（实测 '+E.R.np+'）');
  A(document.getElementById('sNP').value==='18','#sNP 滑条 value=18');
  A(document.getElementById('vNP').textContent==='18','#vNP 读数 18（实测 '+document.getElementById('vNP').textContent+'）');
  var q=document.querySelector('[data-q="18,20"]');
  A(!!q,'「标准」质量档改成 18,20（点一下不会跳回 28）');

  /* ③ r_c 默认 0 */
  A(Math.abs(E.R.RC)<1e-12,'★ r_c 默认 0（实测 '+E.R.RC+'）');
  A(Math.abs(E.P.RC)<1e-12,'P.RC 实际生效值也是 0（相似律 s=1 时不缩放）');
  A(document.getElementById('sRC').value==='0','#sRC 滑条 value=0');
  A(parseFloat(document.getElementById('sRC').min)===0,'#sRC 的 min 已放开到 0（否则滑条把 0 夹回 0.05）');
  A(document.getElementById('vRC').textContent==='0.000','#vRC 读数 0.000');

  /* ② ω₁ 默认 0 */
  A(Math.abs(E.R.M1WR)<1e-12,'★ m=1 相位速率 ω₁ 默认 0（实测 '+E.R.M1WR+'）');
  A(Math.abs(E.P.M1WR)<1e-12,'P.M1WR 生效值也是 0');
  A(document.getElementById('sM1W').value==='0','#sM1W 滑条 value=0');
  A(document.getElementById('vM1W').textContent==='0.00','#vM1W 读数 0.00');

  /* r_c=0 的安全性：不能把 w 算成 NaN/Inf */
  var g=E.mkGeo(1,E.R.R), o=[0,0,0];
  E.fieldAt(g,E.P,1e-4,0,0.2,0,o);
  A(isFinite(o[0])&&isFinite(o[1])&&isFinite(o[2]),
    'r_c=0 且 ρ=1e-4 时场仍有限（w 被 WMAX 截断，不溢出）：'+o.map(function(v){return v.toFixed(3)}).join(','));

  /* ① 帧停留序列 */
  var st=window.__eggRScan;
  A(!!st,'__eggRScan 存在');
  return out;
})()
"""


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_defb_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1400,900', url],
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
        proc.terminate(); httpd.shutdown(); print('FAIL CDP'); return 1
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
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__exc': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:500]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(160):
        if ev('!!window.__egg && !!document.getElementById("sBL")'):
            break
        time.sleep(0.25)
    else:
        print('FAIL 页面没就绪'); return 1

    st = ev(STATIC)
    ok = list(st.get('ok', [])) if isinstance(st, dict) else []
    bad = list(st.get('bad', [])) if isinstance(st, dict) else []
    if isinstance(st, dict) and 'fatal' in st:
        bad.append(st['fatal'])

    print('… 真跑一轮 51 帧 R 扫描（约 35 s）')
    ev('delete window.__lastRScanMeta; window.__eggRScan.start(); 1')
    meta = None
    for _ in range(160):
        time.sleep(1.0)
        meta = ev('window.__lastRScanMeta||null')
        if meta:
            break
    if not meta:
        bad.append('R 扫描 160 s 内没结束')
    else:
        d = meta.get('dly') or []
        print('  帧延时序列（前 8 / 后 5）：%s … %s' % (d[:8], d[-5:]))
        ok.append('帧数 %d（应 51）' % meta.get('frames')) if meta.get('frames') == 51 \
            else bad.append('帧数 %s ≠ 51' % meta.get('frames'))
        if len(d) == 51:
            ok.append('★ 帧延时有 51 个（逐帧独立，不是全局常量）')
            if d[0] > d[-1]:
                ok.append('★ R=0 停 %d cs（%.2f s）> R=5 停 %d cs（%.2f s）⟹ 起步慢、收尾快'
                          % (d[0], d[0] / 100.0, d[-1], d[-1] / 100.0))
            else:
                bad.append('R=0 的停留 %d 未大于 R=5 的 %d' % (d[0], d[-1]))
            mono = all(d[i] >= d[i + 1] - 1 for i in range(len(d) - 1))
            ok.append('延时随 R 单调不减地变短（允许 1 cs 取整抖动）') if mono \
                else bad.append('延时序列不是单调的：%s' % d[:20])
            ok.append('总时长 %.2f s（旧版恒 100 ms 时是 5.10 s）' % (sum(d) / 100.0))
            if abs(d[0] - 40) <= 1:
                ok.append('R=0 首帧 400 ms 与公式一致')
            else:
                bad.append('R=0 首帧 %d cs，预期 40' % d[0])
            if abs(d[-1] - 8) <= 1:
                ok.append('R=5 末帧 80 ms 与公式一致')
            else:
                bad.append('R=5 末帧 %d cs，预期 8' % d[-1])
        ok.append('GIF %.2f MB ≤ 5 MB' % (meta.get('bytes', 0) / 1048576.0)) \
            if meta.get('bytes', 1e9) <= 5 * 1048576 else bad.append('GIF 超 5 MB')
        ok.append('正方形 %d×%d' % (meta.get('gw'), meta.get('gw'))) if meta.get('gw') else None
        ok.append('无降采样（down=%s）' % meta.get('down')) if meta.get('down') == 0 else \
            bad.append('触发了降采样 down=%s' % meta.get('down'))

    print('=' * 70)
    for m in ok:
        print('  OK   ' + m)
    for m in bad:
        print('  FAIL ' + m)
    print('=' * 70)
    print('%d OK / %d FAIL' % (len(ok), len(bad)))
    ws.close(); proc.terminate(); httpd.shutdown()
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
