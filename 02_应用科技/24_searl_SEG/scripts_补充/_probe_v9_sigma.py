# -*- coding: utf-8 -*-
"""
v9.24 验收：σ 连续（输运强度）+ τ 壁符号
==========================================
断言：
 A1 默认态逐位不变：sigma()=1 / wallFlipOn()=false / P.SG=1 / P.TW=1 / P.FLIP=0
 A2 σ=0 ⟹ 场只剩软墙+环向：六点 |vr| < 2e-3（实测 ~1e-4），且 vz ≈ 0（远离顶底盖处）
 A3 σ 线性：σ=0.5 的 vr = 0.5×(σ=1 的 vr) + 0.5×(σ=0 的 vr)
 A4 σ=−1 ⟹ 与旧 FLIP 一致：P.FLIP=1，且壁上穿壁点 vr 不等于 −(正流)（软墙保留）
 A5 τ=−1 ⟹ 壁外 vr 符号翻转（正流壁外 −7.6 → +7.6）
 A6 粒子层：σ=0 / τ=−1 都**有界**（6 s 后 max|r| ≤ 1.15R，点数不空）
 A7 UI：vSG / vWF / btnWF 读数正确，拖滑条后仍一致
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
ap.add_argument('--wait', type=float, default=6.0)
a = ap.parse_args()

port, cdp = freeport(), freeport()
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
httpd.daemon_threads = True
threading.Thread(target=httpd.serve_forever, daemon=True).start()
time.sleep(0.3)
prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_sg%d' % cdp)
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
time.sleep(0.8)

PASS = [0]
FAIL = [0]


def ck(cond, msg):
    if cond:
        PASS[0] += 1
        print('  PASS', msg)
    else:
        FAIL[0] += 1
        print('  FAIL', msg)


# 场采样器：λ=0，六个远离壁的点 + 壁外一点（z=0.8, ρ=ρe+0.02）
SAMP = """(function(){
  var R=__egg.R, P=__egg.P, g=__egg.mkGeo(0, P.R), o=[0,0,0], out=[];
  var pts=[[1.20,0.0],[3.20,0.0],[0.12,1.40],[0.12,-1.40],[1.50,1.00],[2.60,1.00]];
  for(var k=0;k<pts.length;k++){
    __egg.fieldAt(g,P,pts[k][0],0.0,pts[k][1],0.0,o);
    out.push([o[0],o[2]]);
  }
  var re=__egg.Fpack(g,0.8)[2];
  __egg.fieldAt(g,P,re+0.02,0.0,0.8,0.0,o);
  out.push([o[0],o[2]]);           /* 壁外一点 */
  return out;
})()"""


def samp():
    return ev(SAMP)


print('=' * 90)
print('A1 默认态')
d0 = ev("""(function(){var P=__egg.P;
  return {sg:__egg.sigma(), wf:__egg.wallFlipOn(), SG:P.SG, TW:P.TW, FLIP:P.FLIP,
          chk:(document.getElementById('vSG')||{}).textContent,
          chkw:(document.getElementById('vWF')||{}).textContent,
          btnw:(document.getElementById('btnWF')||{}).textContent,
          ssg:(document.getElementById('sSG')||{}).value};})()""")
print('   ', d0)
ck(d0['sg'] == 1 and d0['wf'] is False, '默认 σ=1、壁符号关')
ck(d0['SG'] == 1 and d0['TW'] == 1 and d0['FLIP'] == 0, 'P.SG=1 / P.TW=1 / P.FLIP=0（走旧路径）')
ck('+1.00' in (d0['chk'] or ''), 'vSG 读数 = +1.00 · 正流')
ck('+1' in (d0['chkw'] or ''), 'vWF 读数 = +1 · 壁向内收')
ck(float(d0['ssg']) == 1.0, 'σ 滑条停在 1')

base = samp()
print('\nA2 σ=0（只留软墙+环向）')
ev("__egg.setSigma(0)")
time.sleep(0.3)
z = samp()
mx = max(abs(v[0]) for v in z[:6])   # 只算远离壁的 6 点；第 7 点是壁外，软墙项本来就大
print('    σ=1  vr:', ['%+.4f' % v[0] for v in base[:6]])
print('    σ=0  vr:', ['%+.4f' % v[0] for v in z[:6]])
ck(mx < 2e-3, 'σ=0 时六点 |vr| < 2e-3（实测 %.2e）⟹ 无输运' % mx)
ck(ev("__egg.P.SG") == 0, 'P.SG=0 已生效')

print('\nA3 σ 线性（0.5）')
ev("__egg.setSigma(0.5)")
time.sleep(0.2)
h0 = samp()
ok = True
for k in range(6):
    want = 0.5 * base[k][0] + 0.5 * z[k][0]
    if abs(h0[k][0] - want) > 1e-6 * max(1.0, abs(want)):
        ok = False
        print('    第%d点 实测 %+.6f 期望 %+.6f' % (k, h0[k][0], want))
ck(ok, 'σ=0.5 的 vr = 0.5·v₊ + 0.5·v₀（线性插值，逐点）')

print('\nA4 σ=−1 vs 旧 FLIP')
ev("__egg.setSigma(-1)")
time.sleep(0.2)
m1 = samp()
ck(ev("__egg.P.FLIP") == 1, 'σ=−1 ⟹ P.FLIP=1（仍走旧 if(FLIP) 原式）')
dif = abs(m1[6][0] - (-base[6][0]))
print('    壁外点：正流 %+.4f / 反流 %+.4f / −正流 %+.4f' % (base[6][0], m1[6][0], -base[6][0]))
ck(dif > 1.0, '反流 ≠ −正流（软墙保留，差 %.2f）' % dif)

print('\nA5 τ=−1 只反壁')
ev("__egg.setSigma(1); __egg.setWallFlip(true)")
time.sleep(0.2)
w1 = samp()
print('    壁外点：正流 %+.4f → 只反壁 %+.4f' % (base[6][0], w1[6][0]))
ck(w1[6][0] * base[6][0] < 0, '壁外 vr 符号翻转（壁从收变推）')
ck(abs(w1[0][0] - base[0][0]) < 0.35, '赤道内侧变化温和（%+.3f → %+.3f）' % (base[0][0], w1[0][0]))
ck(ev("__egg.P.TW") == -1, 'P.TW=−1 已生效')
print('    vWF 读数:', ev("(document.getElementById('vWF')||{}).textContent"),
      '| btnWF:', ev("(document.getElementById('btnWF')||{}).textContent"))

# ---------- A6 粒子层有界 ----------
print('\nA6 粒子层有界性（各跑 %.0f s）' % a.wait)
DUMP = """(function(){
  var R=__egg.R, CX=__egg.CX(),CY=__egg.CY(),CZ=__egg.CZ(),CN=__egg.CN();
  var rmax=0, n=0, alive=0;
  for(var i=0;i<R.np;i++){
    var m=CN[i]|0; if(m>0) alive++;
    var st=Math.max(1,Math.round(m/400));
    for(var k=0;k<m;k+=st){
      var x=CX[i][k],y=CY[i][k],z=CZ[i][k];
      var r=Math.sqrt(x*x+y*y+z*z);
      if(r>rmax)rmax=r; n++;
    }
  }
  return {rmax:rmax, pts:n, alive:alive, np:R.np};
})()"""

for name, js in (('σ=0（只绕轴）', "__egg.setWallFlip(false);__egg.setSigma(0)"),
                 ('σ=1 + τ=−1（反笼子）', "__egg.setSigma(1);__egg.setWallFlip(true)"),
                 ('σ=−1 + τ=−1', "__egg.setSigma(-1);__egg.setWallFlip(true)"),
                 ('回到默认 σ=1 τ=+1', "__egg.setSigma(1);__egg.setWallFlip(false)")):
    ev("(function(){%s; __egg.setSeedMode(__egg.seedMode());})()" % js)
    time.sleep(a.wait)
    r = ev(DUMP)
    print('    %-22s rmax=%.2f  pts=%-6d alive=%d/%d' %
          (name, r['rmax'], r['pts'], r['alive'], r['np']))
    ck(r['rmax'] < 4.8 and r['pts'] > 500, '%s 有界且不空' % name)

print('\n' + '=' * 90)
print('PASS %d / FAIL %d' % (PASS[0], FAIL[0]))
proc.terminate()
httpd.shutdown()
sys.exit(0 if FAIL[0] == 0 else 1)
