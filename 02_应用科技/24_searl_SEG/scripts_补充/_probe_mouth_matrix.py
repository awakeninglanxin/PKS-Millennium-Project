# -*- coding: utf-8 -*-
"""_probe_mouth_matrix.py —— 「四个漏斗的口径」参数敏感性矩阵

问题（老师 2026-11-02 下午）：
  ① 目前子午剖面里「南北极的口」明显比「赤道的口」粗 —— 有没有一种调参让它俩一样大？
  ② r_J · 喷口半径 是不是该调到接近 0？
  ③ 「自由内落档（L 守恒）」该不该开？
  ④ 要把参数面板里各个因子对边界的影响**全量**看一遍。

做法：每换一组参数 —— 先 reseed（setSeedMode 会同值重撒 + markDirty，历史轨迹清零），
等 WAIT 秒让轨迹重新铺满，再把 (ρ,z) 点云 dump 回来，用同一套口径量：

  赤道口径 W_eq  = 2 × min|z|   （取 1<ρ<3 的点）
  极轴口径 W_pol = 2 × min ρ    （取 1<|z|<3 的点）
  ⇒ 相等 ⟺ W_pol/W_eq = 1

用法：py -3.12 _probe_mouth_matrix.py [--lam 0] [--wait 8] [--json out.json]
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


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


# ---------------------------------------------------------------- 指标
def metrics(rho, z):
    import numpy as np
    rho = np.asarray(rho); z = np.asarray(z)
    if rho.size < 50:
        return None
    m_eq = (rho > 1.0) & (rho < 3.0)
    m_po = (np.abs(z) > 1.0) & (np.abs(z) < 3.0)
    weq = 2 * float(np.percentile(np.abs(z[m_eq]), 0.05)) if m_eq.sum() > 20 else float('nan')
    wpo = 2 * float(np.percentile(rho[m_po], 0.05)) if m_po.sum() > 20 else float('nan')
    out = {'n': int(rho.size), 'Weq': weq, 'Wpol': wpo,
           'ratio': (wpo / weq) if weq else float('nan')}
    for sgn, nm in ((1, 'N'), (-1, 'S')):
        mm = (z * sgn) > 0.2
        if mm.sum() > 20:
            out['%s_rho' % nm] = [round(float(rho[mm].min()), 2), round(float(rho[mm].max()), 2)]
            out['%s_z' % nm] = [round(float(z[mm].min()), 2), round(float(z[mm].max()), 2)]
            out['%s_n' % nm] = int(mm.sum())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lam', type=float, default=0.0)
    ap.add_argument('--wait', type=float, default=8.0)
    ap.add_argument('--json', default='')
    ap.add_argument('--query', default='symlock=0')
    a = ap.parse_args()

    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_mm%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?%s' % (port, urllib.parse.quote(FILE), a.query)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1680,1050', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for t in json.load(r):
                    if t.get('type') == 'page':
                        ws_url = t['webSocketDebuggerUrl']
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
            return {'__err': res['exceptionDetails'].get('text'),
                    'd': (res['exceptionDetails'].get('exception') or {}).get('description')}
        return res.get('result', {}).get('value')

    for _ in range(300):
        if ev("!!(window.__egg&&window.__egg.R)"):
            break
        time.sleep(0.1)
    ev("(function(){var R=__egg.R;R.playing=false;R.breathing=false;})()")
    ev("__egg.setLam(%f)" % a.lam)

    # 每项：名字 + 应用参数并重撒的 JS（重撒统一走 setSeedMode，同值也会重撒）
    CFG = [
        ('基线', ""),
        ('rJ=0.05（滑条下限）', "__egg.R.RJ=0.05;__egg.applySim();"),
        ('rJ=0.02', "__egg.R.RJ=0.02;__egg.applySim();"),
        ('rJ=0.35（大喷口）', "__egg.R.RJ=0.35;__egg.applySim();"),
        ('关 自由内落档', "__egg.setAngM(false);"),
        ('自由内落 ρs=0.25', "__egg.setAngM(true);__egg.R.rhoS=0.25;__egg.P.RHOS=0.25;"),
        ('J=8（弱射流）', "__egg.R.J=8;__egg.applySim();"),
        ('J=40（强射流）', "__egg.R.J=40;__egg.applySim();"),
        ('Ω₀=4', "__egg.R.OM0=4;__egg.applySim();"),
        ('Ω₀=20', "__egg.R.OM0=20;__egg.applySim();"),
        ('r_c=0.40', "__egg.R.RC=0.40;__egg.applySim();"),
        ('EPS=0（关扰动）', "__egg.R.EPS=0;__egg.applySim();"),
        ('EPS=0.20（强扰动）', "__egg.R.EPS=0.20;__egg.applySim();"),
        ('R=8（相似律开）', "__egg.R.R=8;__egg.applySim();"),
        ('R=2', "__egg.R.R=2;__egg.applySim();"),
        ('初值 全空间', "__egg.setSeedMode(1);"),
        ('初值 赤道薄盘', "__egg.setSeedMode(0);"),
        ('np=6（少丝）', "__egg.R.np=6;__egg.setSeedMode(2);"),
        ('np=40（多丝）', "__egg.R.np=40;__egg.setSeedMode(2);"),
        ('刀瓣 n=3 开', "__egg.setBladeN(3);__egg.setBlade(true);"),
        ('刀瓣 n=6 开', "__egg.setBladeN(6);__egg.setBlade(true);"),
        ('M1 偶极 0.30', "__egg.setM1(0.30);"),
    ]

    def reset_js():
        return ("(function(){var R=__egg.R;"
                "R.RJ=0.17;R.rhoS=0;R.J=19.8;R.OM0=9.6;R.RC=0;R.EPS=0.055;R.R=4;R.np=18;"
                "__egg.setM1(0);__egg.setAngM(true);__egg.setBlade(false);"
                "__egg.applySim();__egg.setSeedMode(2);return 1;})()")

    rows = []
    for name, js in CFG:
        ev(reset_js())
        if js:
            r = ev("(function(){%s return 1;})()" % js)
            if isinstance(r, dict) and '__err' in r:
                print('  !! %s 出错: %s' % (name, str(r)[:200]))
                continue
        # 同值重撒 + 清脏（历史轨迹作废，避免上一组的残迹混进来）
        ev("__egg.setSeedMode(__egg.seedMode())")
        time.sleep(a.wait)
        pts = ev("""(function(){
          var a=[],i,k,n,step,CX=__egg.CX(),CY=__egg.CY(),CZ=__egg.CZ(),CN=__egg.CN();
          for(i=0;i<__egg.R.np;i++){
            n=CN[i]|0; step=Math.max(1,Math.round(n/1200));
            for(k=0;k<n;k+=step)
              a.push(Math.sqrt(CX[i][k]*CX[i][k]+CY[i][k]*CY[i][k]), CZ[i][k]);
          }
          return a;})()""")
        prm = ev("(function(){var s=__egg.state();return {pts:s.pts,RJ:__egg.P.RJ,angm:__egg.R.angmom,"
                 "rhoS:__egg.R.rhoS,ZHI:s.ZHI,ZLO:s.ZLO,rhoe0:s.rhoe0};})()")
        m = metrics(pts[0::2], pts[1::2]) if isinstance(pts, list) and pts else None
        if m is None:
            print('  !! %s 取点失败' % name)
            continue
        m['name'] = name
        m['prm'] = prm
        rows.append(m)
        print('%-22s W_eq %.3f  W_pol %.3f  比 %.2f  pts %d  RJ %.3f angm %s ρs %.2f'
              % (name, m['Weq'], m['Wpol'], m['ratio'], prm['pts'], prm['RJ'],
                 prm['angm'], prm['rhoS']))

    if a.json:
        json.dump(rows, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('->', a.json)

    # 汇总
    print('\n=== 汇总（λ=%.2f）===' % a.lam)
    print('%-22s %8s %8s %6s' % ('配置', '赤道口', '极轴口', '极/赤'))
    for r in rows:
        print('%-22s %8.3f %8.3f %6.2f' % (r['name'], r['Weq'], r['Wpol'], r['ratio']))

    proc.terminate(); httpd.shutdown()
    return 0


if __name__ == '__main__':
    sys.exit(main())
