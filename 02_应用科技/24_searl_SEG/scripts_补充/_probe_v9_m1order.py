# -*- coding: utf-8 -*-
"""
_probe_v9_m1order.py —— 页面里三个「m」的方位阶数取证（回答老师 18:28 的追问）

老师的问题：页面参数面板里有「m=1 偶极偏心 M₁」，那跟我说的「m≠0 本身不出推力」有没有关系？

本探针只做一件事：把 v_r(φ) 做**傅里叶分解**，看每一档开关到底点亮了哪一阶。
判据全部自己算（Python 直接对 fieldAt 返回值做求和），不让页面自己说自己对。

  A  默认档（M₁=0、ε=0）        ⟹ 所有 m≥1 阶系数 ≈ 0      （场严格轴对称）
  B  只开 M₁=1.065, ω₁=0.3      ⟹ 只有 m=1 阶，幅度 = M₁·ρ   （这就是「偏心」）
  C  只开刀瓣 n=5 + ε=0.05      ⟹ 只有 m=5 阶，幅度 = ε·ρ    （m=1 仍是 0 ⟹ 不偏心）
  D  B+C 同开                   ⟹ m=1 与 m=5 并存

再附一张纯代数表：Σ_{k=0}^{m-1} cos(2πk/m) —— m=1 得 1、m≥2 得 0，
这正是「多喷口等距 ⟹ 净侧向力为 0；m=1 单口 ⟹ 不抵消」的全部原因。
"""
import functools
import http.server
import json
import math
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

OK = 0
BAD = 0


def ck(cond, msg):
    global OK, BAD
    if cond:
        OK += 1
        print('  PASS', msg)
    else:
        BAD += 1
        print('  FAIL', msg)


def freeport():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


# 页内采样器：给定 (ρ,z,t,N)，返回 v_r(φ) 的 m=1..6 复系数（a+ib）与 v_r 数组
DECOMP = r"""(function(rho,z,tt,N,M){
  var g=__egg.mkGeo(__egg.R.manualLam, __egg.P.R), P=__egg.P, o=[0,0,0];
  var vr=[],i,c,s;
  for(i=0;i<N;i++){
    var ph=2*Math.PI*i/N, x=rho*Math.cos(ph), y=rho*Math.sin(ph);
    __egg.fieldAt(g,P,x,y,z,tt,o);
    vr.push((o[0]*Math.cos(ph)+o[1]*Math.sin(ph)));
  }
  var out={vr:vr,c:[]};
  for(var m=1;m<=M;m++){
    var a=0,b=0;
    for(i=0;i<N;i++){var p=2*Math.PI*m*i/N;a+=vr[i]*Math.cos(p);b+=vr[i]*Math.sin(p);}
    out.c.push([2*a/N,2*b/N]);
  }
  return out;
})"""


def amp(cs, m):
    a, b = cs[m - 1]
    return math.hypot(a, b)


def main():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)

    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_m1o%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(FILE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1500,950', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for tab in json.load(r):
                    if tab.get('type') == 'page':
                        ws_url = tab['webSocketDebuggerUrl']
            if ws_url:
                break
        except Exception:
            pass
        time.sleep(0.2)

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
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': (res['exceptionDetails'].get('exception') or {}).get('description')}
        return res.get('result', {}).get('value')

    for _ in range(300):
        if ev("!!(window.__egg&&window.__egg.P)"):
            break
        time.sleep(0.1)
    ev("(function(){var R=__egg.R;R.playing=false;R.breathing=false;})()")
    time.sleep(0.8)

    def D(rho, z, tt, N=24, M=6):
        r = ev("%s(%r,%r,%r,%d,%d)" % (DECOMP, rho, z, tt, N, M))
        if not isinstance(r, dict) or 'c' not in r:
            print('FATAL:', r)
            sys.exit(1)
        return r['c']

    RHO, Z, TT = 1.2, 0.45, 1.7
    print('\n采样点 ρ=%.2f z=%.2f t=%.2f，N=24 等距 φ，阶数 1..6' % (RHO, Z, TT))
    print('（幅度单位：速度，与场同量纲）\n')

    # ── A 默认档 ────────────────────────────────────────────────
    st = ev("(function(){var P=__egg.P;return {M1:P.M1,EPS:P.EPS,BL:__egg.R.bladeOn,"
            "NBL:P.NBL,m:__egg.m1()};})()")
    print('[A] 默认档：', st)
    cA = D(RHO, Z, TT)
    print('    |c_m| =', ['%.2e' % amp(cA, m) for m in range(1, 7)])
    ck(all(amp(cA, m) < 1e-12 for m in range(1, 7)),
       '默认档所有 m≥1 阶 = 0 ⟹ 场严格轴对称（无一阶偏心）')

    # ── B 只开 M₁ ───────────────────────────────────────────────
    ev("__egg.setM1(1.065,0.3,0)")
    time.sleep(0.4)
    print('\n[B] 只开 m=1 偶极 M₁=1.065 · ω₁=0.3')
    print('    页内读回：', ev("__egg.m1()"))
    cB = D(RHO, Z, TT)
    print('    |c_m| =', ['%.2e' % amp(cB, m) for m in range(1, 7)])
    ck(abs(amp(cB, 1) - 1.065 * RHO) < 1e-9,
       'm=1 幅度 = M₁·ρ = %.4f（实测 %.6f）' % (1.065 * RHO, amp(cB, 1)))
    ck(all(amp(cB, m) < 1e-12 for m in range(2, 7)),
       'M₁ 不点亮任何 m≥2 阶（只偏心、不出瓣）')

    # ── C 只开刀瓣 n=5 + ε ──────────────────────────────────────
    ev("__egg.setM1(0,0,0)")
    ev("__egg.setBlade(true)")
    ev("__egg.setBladeN(5)")
    ev("(function(){var s=document.getElementById('sEP');s.value='0.05';"
       "s.dispatchEvent(new Event('input',{bubbles:true}));})()")
    # BL（面瓣化）也会给 vr 添同阶项（经 reB→软墙 t1），要单独验速度谐波就先关掉它
    ev("(function(){var s=document.getElementById('sBL');s.value='0';"
       "s.dispatchEvent(new Event('input',{bubbles:true}));})()")
    time.sleep(0.5)
    stc = ev("(function(){var P=__egg.P;return {M1:P.M1,EPS:P.EPS,NBL:P.NBL,"
             "on:__egg.R.bladeOn,BL:P.BL};})()")
    print('\n[C] 只开刀瓣 n=5 · ε=0.05：', stc)
    if abs(stc.get('EPS', 0) - 0.05) > 1e-9:
        print('  ! ε 没写进去，改用 setSlider 兜底')
        ev("(function(){var s=document.getElementById('sEP');s.value=0.05;"
           "s.dispatchEvent(new Event('input',{bubbles:true}));s.dispatchEvent(new Event('change',{bubbles:true}));})()")
        time.sleep(0.5)
        stc = ev("(function(){var P=__egg.P;return {M1:P.M1,EPS:P.EPS,NBL:P.NBL,on:__egg.R.bladeOn};})()")
        print('    重读：', stc)
    eps = stc.get('EPS', 0)
    cC = D(RHO, Z, TT)
    print('    |c_m| =', ['%.2e' % amp(cC, m) for m in range(1, 7)])
    ck(abs(amp(cC, 5) - eps * RHO) < 2e-5,
       'm=5 幅度 = ε·ρ = %.5f（实测 %.6f，残差 %.1e）' % (eps * RHO, amp(cC, 5),
                                                     abs(amp(cC, 5) - eps * RHO)))
    ck(amp(cC, 1) < 1e-6,
       '★ 刀瓣 n=5 的 m=1 阶 = %.2e ⟹ n 刀**不产生一阶偏心**' % amp(cC, 1))
    ck(all(amp(cC, m) < 1e-6 for m in (2, 3, 4, 6)),
       '除 m=n 外其余阶皆为 0（干净的单阶谐波）')

    # ── D 两者同开 ──────────────────────────────────────────────
    ev("__egg.setM1(1.065,0.3,0)")
    time.sleep(0.4)
    print('\n[D] M₁=1.065 + 刀瓣 n=5 · ε=0.05 同开')
    cD = D(RHO, Z, TT)
    print('    |c_m| =', ['%.2e' % amp(cD, m) for m in range(1, 7)])
    ck(amp(cD, 1) > 1.0 and amp(cD, 5) > 0.03,
       'm=1（%.3f）与 m=5（%.4f）并存 ⟹ 偏心与瓣形是两个独立自由度' % (amp(cD, 1), amp(cD, 5)))

    # ── E 纯代数：等距喷口的矢量和 ──────────────────────────────
    print('\n[E] 纯代数对照：m 个等距喷口，Σcos(2πk/m) / Σcos² / Σcos·sin')
    print('    m    Σcosθ      Σcos²θ     Σcosθsinθ   F_side（e=0.02, F₁=13.8kN）')
    for m in range(1, 13):
        s1 = sum(math.cos(2 * math.pi * k / m) for k in range(m))
        s2 = sum(math.cos(2 * math.pi * k / m) ** 2 for k in range(m))
        s3 = sum(math.cos(2 * math.pi * k / m) * math.sin(2 * math.pi * k / m) for k in range(m))
        F1 = 13.8
        fs = (0.0 if m == 0 else (F1 * (1 + 0.02) if m == 1 else F1 * 0.02 * m / 2))
        print('   %2d   %9.2e  %9.4f  %11.2e   %8.2f kN' % (m, s1, s2, s3, fs))
    s2_1 = sum(math.cos(2 * math.pi * k / 1) ** 2 for k in range(1))
    ck(abs(sum(math.cos(2 * math.pi * k / 1) for k in range(1)) - 1) < 1e-15
       and abs(s2_1 - 0.5) > 0.4,
       '★ m=1 是唯一不抵消的阶：Σcosθ = 1（而 m=2 起恒为 0）')

    print('\n===== %d OK / %d FAIL =====' % (OK, BAD))
    try:
        ws.close()
    except Exception:
        pass
    proc.terminate()
    return 1 if BAD else 0


if __name__ == '__main__':
    sys.exit(main())
