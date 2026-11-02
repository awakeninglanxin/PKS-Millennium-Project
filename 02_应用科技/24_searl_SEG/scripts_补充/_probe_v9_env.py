# -*- coding: utf-8 -*-
"""
v9.24 包络层验收（同种子双跑）
================================
断言：
 E1 默认开、6 对、都算出来了（n≥4）
 E2 ⟨|Δ|⟩ > 0 且 maxd > mean（带子有宽度、有极值）
 E3 **不污染主线点云**：envForce() 前后 totalPts / np 完全相同
 E4 包络恒用 σ=±1：把 σ 拖到 0.5，包络宽度不变（对比 σ=1）
 E5 关掉（setEnv(false)）后不再计算，UI 文案同步
 E6 τ=−1（反笼子）时包络仍能算（壁反号不破坏配对）
"""
import argparse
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


def freeport():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


ap = argparse.ArgumentParser()
ap.add_argument('--wait', type=float, default=4.0)
a = ap.parse_args()

port, cdp = freeport(), freeport()
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
httpd.daemon_threads = True
threading.Thread(target=httpd.serve_forever, daemon=True).start()
time.sleep(0.3)
prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_ev%d' % cdp)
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
            for it in json.load(r):
                if it.get('type') == 'page':
                    ws_url = it['webSocketDebuggerUrl']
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
        return {'__err': (res['exceptionDetails'].get('exception') or {}).get('description', '?')}
    return res.get('result', {}).get('value')


for _ in range(300):
    if ev("!!(window.__egg&&window.__egg.R)"):
        break
    time.sleep(0.1)
ev("(function(){var R=__egg.R;R.playing=false;R.breathing=false;})()")
ev("__egg.setLam(0)")
time.sleep(1.2)

PASS = [0]
FAIL = [0]


def ck(cond, msg):
    if cond:
        PASS[0] += 1
        print('  PASS', msg)
    else:
        FAIL[0] += 1
        print('  FAIL', msg)


TOT = """(function(){var R=__egg.R,CN=__egg.CN(),s=0;
  for(var i=0;i<R.np;i++)s+=CN[i]|0; return {pts:s, np:R.np};})()"""

print('=' * 90)
time.sleep(2.0)   # 等一帧 drawProfile 把 band 算出来
st = ev("__egg.envStat()")
print('  envStat:', st)
ck(st and st['on'] is True, '包络默认开')
ck(st and st['n'] >= 4, '同种子双跑算出 %s 对' % (st and st.get('n')))
ck(st and st['mean'] > 0, '⟨Δ⟩ > 0（实测 %.4f）⟹ 两族沿轨迹确实分开' % (st.get('mean') or 0))
ck(st and st['maxd'] >= st['mean'], 'Δmax ≥ ⟨Δ⟩（%.3f ≥ %.3f）' % (st.get('maxd') or 0, st.get('mean') or 0))
ck(st and st['mean'] < 2*(ev("__egg.P.R") or 4), '⟨Δ⟩ 小于 2R（不虚增）')

print('\nE3 不污染主线点云')
b0 = ev(TOT)
ev("__egg.envForce()")
time.sleep(0.2)
b1 = ev(TOT)
print('    前', b0, '后', b1)
ck(b0['pts'] == b1['pts'] and b0['np'] == b1['np'], 'envForce 前后 totalPts / np 完全相同')

print('\nE4 包络恒用 σ=±1')
ev("__egg.setSigma(1)"); time.sleep(2.0)
m1 = ev("__egg.envForce()")
ev("__egg.setSigma(0.5)"); time.sleep(0.5)
m2 = ev("__egg.envForce()")
print('    σ=1   →', m1)
print('    σ=0.5 →', m2)
ck(abs(m1['mean'] - m2['mean']) < 1e-6, '包络恒用 σ=±1（σ 拖到 0.5 时 ⟨Δ⟩ 不变）')

print('\nE6 τ=−1 时仍能算')
ev("__egg.setSigma(1);__egg.setWallFlip(true)"); time.sleep(0.5)
m3 = ev("__egg.envForce()")
print('    τ=−1 →', m3)
ck(m3['n'] >= 4 and m3['mean'] > 0, '反笼子档仍能配对（n=%s, ⟨Δ⟩=%.4f）' % (m3['n'], m3['mean']))
ev("__egg.setWallFlip(false)")

print('\nE5 关掉')
ev("__egg.setEnv(false)")
time.sleep(0.3)
st2 = ev("__egg.envStat()")
txt = ev("(document.getElementById('btnEnv')||{}).textContent")
print('    envStat:', st2, '| btn:', txt)
ck(st2['on'] is False, '关掉后状态为 off')
ck('关' in (txt or ''), '按钮文案 = 包络线 · 关')
ev("__egg.setEnv(true)")
time.sleep(0.4)
time.sleep(1.5)
ck((ev("__egg.envStat()").get('mean') or 0) > 0, '再打开能自动重算（⟨Δ⟩ 恢复）')

# 剖面截图（放大看睫毛）
ev("(function(){try{window.__egg.setPanelOpen(true);}catch(e){}})()")
time.sleep(1.0)
box = ev("""(function(){var p=document.getElementById('prof');
  if(!p)return null;var r=p.getBoundingClientRect();
  return {x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height)};})()""")
print('\n  剖面框:', box)
if box:
    sh = call('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
    import base64
    fn = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_env_prof.png')
    open(fn, 'wb').write(base64.b64decode(sh['result']['data']))
    print('   整屏 ->', fn, os.path.getsize(fn), 'B')

print('\n' + '=' * 90)
print('PASS %d / FAIL %d' % (PASS[0], FAIL[0]))
proc.terminate()
httpd.shutdown()
sys.exit(0 if FAIL[0] == 0 else 1)
