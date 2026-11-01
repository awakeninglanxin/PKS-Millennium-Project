# -*- coding: utf-8 -*-
"""_scratch_rscale.py —— 临时诊断：R=0.05 与 R=4 的轨迹是不是同一个形状（不写入交付）

看三件事：
  A) 每颗粒子的存点数 CN 是否 ∝？  （若 ds∝R 应基本相等）
  B) 归一化形状 max|ρ/R − ρ4/4|（同一个种子）
  C) maxSegPx 与 sampTarget 各是多少（41 px 的那个谜）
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


def fp():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


port, cdp = fp(), fp()
h = http.server.SimpleHTTPRequestHandler
httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), lambda *a, **k: h(*a, directory=ROOT, **k))
httpd.daemon_threads = True
threading.Thread(target=httpd.serve_forever, daemon=True).start()
time.sleep(0.3)
prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_scr_r_%d' % cdp)
proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
                         '--user-data-dir=' + prof, '--remote-debugging-port=%d' % cdp,
                         '--window-size=1400,900',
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

import websocket
ws = websocket.create_connection(ws_url, timeout=300)
mid = [0]


def call(m, p=None):
    mid[0] += 1
    ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
    while True:
        r = json.loads(ws.recv())
        if r.get('id') == mid[0]:
            return r


def ev(e):
    r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'timeout': 600000})
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:400]}
    return res.get('result', {}).get('value')


for _ in range(160):
    if ev('!!window.__egg'):
        break
    time.sleep(0.25)
time.sleep(2)

SET_R = ("(function(){var s=document.getElementById('sR');s.value='%s';"
         "s.dispatchEvent(new Event('input',{bubbles:true}));return +window.__egg.P.R;})()")
PROF = ("(function(){var e=window.__egg,n=e.R.np,C=e.CN(),X=e.CX(),Y=e.CY(),Z=e.CZ();"
        "var R=e.P.R,out={np:n,P:R,CN:[],shape:[]};"
        "for(var i=0;i<Math.min(3,n);i++){"
        " out.CN.push(C[i]);"
        " var arr=[];for(var j=0;j<C[i];j+=Math.max(1,(C[i]/40)|0)){"
        "  arr.push([+(Math.sqrt(X[i][j]*X[i][j]+Y[i][j]*Y[i][j])/R).toFixed(5),"
        "            +(Z[i][j]/R).toFixed(5)]);}"
        " out.shape.push(arr);}"
        "out.sampTarget=e.sampTarget();out.maxSeg=e.maxSegPx(3);out.k=e.projK();"
        "out.geoR=e.mkGeo(1,e.P.R).R;return out;})()")

ev("window.__egg.R.breathing=false;window.__egg.R.manual=true;window.__egg.R.manualLam=1;"
   "window.__egg.R.playing=true;")
time.sleep(1.0)

res = {}
for tag, R in (('R4', '4'), ('R005', '0.05')):
    ev(SET_R % R)
    time.sleep(12.0)         # 让渐进重积分把前几颗跑完（3.5s 时还在 λ 半途，会误判）
    d = ev(PROF)
    res[tag] = d
    print('%-5s P.R=%-6s np=%s CN(前3)=%s sampTarget=%s maxSeg=%s k=%s'
          % (tag, d['P'], d['np'], d['CN'], '%.3e' % d['sampTarget'],
             round(d['maxSeg'], 3) if isinstance(d['maxSeg'], (int, float)) else d['maxSeg'],
             round(d['k'], 3)))

print()
print('归一化形状对比（ρ/R, z/R），前 40 个采样点：')
for i in range(min(3, len(res['R4']['shape']))):
    a = res['R4']['shape'][i]
    b = res['R005']['shape'][i]
    n = min(len(a), len(b))
    if n == 0:
        print('  粒子 %d：无点' % i)
        continue
    dmax = max(max(abs(a[j][0] - b[j][0]), abs(a[j][1] - b[j][1])) for j in range(n))
    print('  粒子 %d：前 %d 点  首点 %r vs %r   max|Δ|(归一化) = %.5f'
          % (i, n, a[0], b[0], dmax))
    print('           R=4  :', a[:6])
    print('           R=.05:', b[:6])

ws.close(); proc.terminate(); httpd.shutdown()
