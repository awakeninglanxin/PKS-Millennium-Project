# -*- coding: utf-8 -*-
"""_dump_merid.py —— 把轨迹点云按 λ 档 dump 出来，并用 matplotlib 画高对比子午剖面

为什么另起一套：页面里那块 #prof 只有 152×200（放大重绘也还是淡），而老师要判的
正是「四个漏斗的口径是否一样粗」。这里直接拿顶点 (ρ,z) 做 2D 直方图（log 密度），
再把解析外鞘 ρe(z) 按 λ 叠上去，就能一眼看出「口」在哪、谁粗谁细，还能量出数字。

用法：py -3.12 _dump_merid.py --lams 0,1 --wait 9
      产出 <out>/merid_<lam>.png 与 <out>/merid_pts.json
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


def mkgeo(lam, R=4.0):
    """与页面 mkGeo 逐行相同（RREF=4）。用于叠解析外鞘。"""
    import math
    PHI = (1 + 5 ** 0.5) / 2
    k = lam / PHI
    b = 1 + lam * (PHI - 1)
    hh = math.sqrt(1 + k * k); s = k / hh; c = 1 / hh
    cs = s * c; bc = b * c
    utip = 2 / (bc + math.sqrt(max(0, bc * bc - 4 * cs)))
    ublunt = -2 / (bc + math.sqrt(bc * bc + 4 * cs))
    lo, hi = 0.0, utip
    for _ in range(60):
        m = 0.5 * (lo + hi); d = b - m * s
        hv = s - m * c * c * d * d * d
        if hv > 0:
            lo = m
        else:
            hi = m
    umax = 0.5 * (lo + hi); dum = b - umax * s
    rhoeMax = math.sqrt(max(1e-30, 1 / (dum * dum) - umax * umax * c * c))
    S = R / rhoeMax
    return dict(lam=lam, k=k, b=b, s=s, c=c, S=S, R=R, utip=utip, ublunt=ublunt,
                umax=umax, rhoeMax=rhoeMax, ZLO=S * ublunt, ZHI=S * utip,
                rhoe0=S / b)


def rhoe_at(g, z):
    import math
    uu = z / g['S']; q = g['b'] - uu * g['s']
    v = g['S'] ** 2 * (1 / (q * q) - uu * uu * g['c'] ** 2)
    F = 0.5 * (v + abs(v))          # Δ 很小，这里取 Δ→0
    return math.sqrt(F) if F > 0 else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lams', default='0,1')
    ap.add_argument('--wait', type=float, default=9.0)
    ap.add_argument('--query', default='symlock=0')
    ap.add_argument('--out', default=os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_merid'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_md%d' % cdp)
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
    ws = websocket.create_connection(ws_url, timeout=600)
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
            return {'__err': res['exceptionDetails'].get('text')}
        return res.get('result', {}).get('value')

    for _ in range(300):
        if ev("!!(window.__egg&&window.__egg.R)"):
            break
        time.sleep(0.1)
    ev("(function(){var R=__egg.R;R.playing=false;R.breathing=false;})()")

    store = {}
    for lam in [float(x) for x in a.lams.split(',')]:
        ev("__egg.setLam(%f)" % lam)
        t0 = time.time()
        time.sleep(a.wait)
        info = ev("(function(){var s=__egg.state();return {pts:s.pts,np:s.np,om:s.omNow,"
                  "lam:s.lam,ZHI:s.ZHI,ZLO:s.ZLO,rhoe0:s.rhoe0};})()")
        pts = ev("""(function(){
          var a=[],i,k,n,step;
          var CN=__egg.CN(),CX=__egg.CX(),CZ=__egg.CZ();
          for(i=0;i<__egg.R.np;i++){
            n=CN[i]|0; step=Math.max(1,Math.round(n/900));
            for(k=0;k<n;k+=step){
              a.push(Math.round(Math.sqrt(CX[i][k]*CX[i][k]+__egg.CY()[i][k]*__egg.CY()[i][k])*1000)/1000,
                     Math.round(CZ[i][k]*1000)/1000);
            }
          }
          return a;})()""")
        n = len(pts) // 2 if isinstance(pts, list) else 0
        store['%.2f' % lam] = {'info': info, 'rho': pts[0::2] if n else [],
                               'z': pts[1::2] if n else []}
        print('λ=%.2f  %.1fs  %s  点 %d' % (lam, time.time() - t0,
                                            json.dumps(info, ensure_ascii=False), n))

    fn = os.path.join(a.out, 'merid_pts.json')
    json.dump(store, open(fn, 'w', encoding='utf-8'))
    print('点云 ->', fn, os.path.getsize(fn), 'B')

    # ---- 画图 ----
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import rcParams
    rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
    rcParams['axes.unicode_minus'] = False

    for key, d in store.items():
        lam = float(key)
        rho = np.array(d['rho']); z = np.array(d['z'])
        if rho.size == 0:
            continue
        g = mkgeo(lam, 4.0)
        fig, ax = plt.subplots(figsize=(6.4, 8.4), dpi=140)
        fig.patch.set_facecolor('#07090f'); ax.set_facecolor('#07090f')
        hb = ax.hexbin(rho, z, gridsize=130, bins='log', cmap='inferno',
                       extent=(0, 6.2, -4.6, 7.8), mincnt=1)
        zs = np.linspace(g['ZLO'], g['ZHI'], 400)
        rs = np.array([rhoe_at(g, t) for t in zs])
        ax.plot(rs, zs, color='#7fd8ff', lw=1.4, label='ρe(z) λ=%.2f' % lam)
        ax.plot(-rs, zs, color='#7fd8ff', lw=1.4)
        for lam2, col in ((0.0, '#8aa0c0'), (1.0, '#ffbe5a')):
            g2 = mkgeo(lam2, 4.0)
            zs2 = np.linspace(g2['ZLO'], g2['ZHI'], 400)
            rs2 = np.array([rhoe_at(g2, t) for t in zs2])
            ax.plot(rs2, zs2, col, lw=1.0, ls='--', alpha=.75, label='λ=%.1f 对照' % lam2)
            ax.plot(-rs2, zs2, col, lw=1.0, ls='--', alpha=.75)
        ax.set_xlim(-6.2, 6.2); ax.set_ylim(-4.6, 7.8)
        ax.set_aspect('equal')
        ax.tick_params(colors='#9fb0cc'); ax.set_xlabel('ρ', color='#9fb0cc')
        ax.set_ylabel('z', color='#9fb0cc')
        for sp in ax.spines.values():
            sp.set_color('#2a3550')
        ax.grid(color='#1b2438', lw=.5)
        ax.legend(loc='upper right', fontsize=8, facecolor='#0d1322',
                  edgecolor='#2a3550', labelcolor='#cfd9ee')
        ax.set_title('子午剖面点云 λ=%.2f ｜ Z_HI %.3f / Z_LO %.3f ｜ ρe(0) %.3f ｜ 点 %d'
                     % (lam, g['ZHI'], g['ZLO'], g['rhoe0'], rho.size),
                     color='#cfd9ee', fontsize=9)
        fn = os.path.join(a.out, 'merid_%03d.png' % int(round(lam * 100)))
        fig.tight_layout(); fig.savefig(fn, facecolor='#07090f'); plt.close(fig)
        print('图 ->', fn, os.path.getsize(fn), 'B')

    proc.terminate(); httpd.shutdown()
    return 0


if __name__ == '__main__':
    sys.exit(main())
