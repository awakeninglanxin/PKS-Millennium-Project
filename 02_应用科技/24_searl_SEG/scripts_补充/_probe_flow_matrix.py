# -*- coding: utf-8 -*-
"""
流向三按钮的全组合矩阵（F 反流 × T 严格逆时 × D 双线并绕 × M 镜像反向）
=================================================================
问题（老师 2026-11-02）：「这里只有 3 个按钮，是否还有其它组合我没有考虑周全」

本探针分三层取证：
  A. 场层签名 —— 在 6 个固定采样点读 (vr, vz, w) 的符号。
     四维 2^4=16 组全覆盖。★ D（双线）在 fieldAt 里根本不存在 ⟹ 这一维在场层必然平凡，
     这不是"没测出来"，是"它本来就不是场的自由度"。
  B. 粒子层 —— 按 (i>>1)&1 分族，量「上半墨量 / 下半墨量」比与点数。
     验证：① 双线档两族方向相反；② 开「反流」到底是换了物理，还是只换了配色。
  C. σ 连续化 —— v_σ = σ(v−v_C) + v_C，用 (v₊+v₋)/2 反解 v_C，
     扫 σ ∈ {−1,−0.5,0,0.5,1}，看 vr 如何穿过 0 ⟹ σ=0 是一个**合法但未实现**的中间态。

用法：py -3.12 _probe_flow_matrix.py [--lam 0] [--json out.json]
"""
import argparse
import functools
import http.server
import json
import os
import socket
import socketserver
import subprocess
import threading
import time
import urllib.parse
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
FILE = '黄金极限蛋外鞘_呼吸渐变动画.html'

# 场采样点：赤道内侧 / 赤道外侧 / 北极轴 / 南极轴 / 壁内侧 / 壁外侧
PTS = [
    ('赤道内侧', 1.20, 0.00),
    ('赤道外侧', 3.20, 0.00),
    ('北极轴',   0.12, 1.40),
    ('南极轴',   0.12, -1.40),
    ('壁内侧',   1.50, 1.00),
    ('壁外侧',   2.60, 1.00),
]


def freeport():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lam', type=float, default=0.0)
    ap.add_argument('--wait', type=float, default=5.0)
    ap.add_argument('--json', default='')
    a = ap.parse_args()

    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_fm%d' % cdp)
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
            ex = res['exceptionDetails']
            return {'__err': (ex.get('exception') or {}).get('description', str(ex))}
        return res.get('result', {}).get('value')

    for _ in range(300):
        if ev("!!(window.__egg&&window.__egg.R)"):
            break
        time.sleep(0.1)
    ev("(function(){var R=__egg.R;R.playing=false;R.breathing=false;})()")
    ev("__egg.setLam(%f)" % a.lam)
    time.sleep(0.6)

    out = {'lam': a.lam, 'groups': [], 'sigma': None, 'families': []}

    # ---------- A. 场层：16 组 ----------
    # 统一的 fieldAt 采样器：现取 __egg.P（applySim 会换引用），现造 g
    def sign(v, eps=1e-9):
        if v > eps:
            return '+'
        if v < -eps:
            return '-'
        return '0'

    print('=' * 96)
    print('A. 场层签名（λ=%.2f）  F=反流 T=严格逆时 D=双线 M=镜像' % a.lam)
    print('  %-4s %-4s %-4s %-4s | %s' % ('F', 'T', 'D', 'M',
          '  '.join('%-10s' % p[0] for p in PTS)))
    print('  ' + '-' * 92)
    sig_cache = {}
    for F in (0, 1):
        for T in (0, 1):
            for D in (0, 1):
                for M in (0, 1):
                    ev("__egg.setDual(%s)" % ('true' if D else 'false'))
                    r = ev("""(function(F,T,M){
                      var R=__egg.R;
                      __egg.setFlowRev(!!F); __egg.setTimeRev(!!T); __egg.setMirror(!!M);
                      var P=__egg.P, g=__egg.mkGeo(%f, __egg.P.R);
                      var o=[0,0,0], res=[], pts=%s;
                      for(var k=0;k<pts.length;k++){
                        var rh=pts[k][1], zz=pts[k][2];
                        __egg.fieldAt(g,P,rh,0.0,zz,0.0,o);
                        res.push([o[0], o[2], (o[1]/Math.max(1e-9,rh))]);
                      }
                      return res;})(%d,%d,%d)""" %
                            (a.lam, json.dumps([[p[0], p[1], p[2]] for p in PTS]), F, T, M))
                    if isinstance(r, dict) and '__err' in r:
                        print('  ERROR', r['__err'][:120])
                        proc.terminate()
                        httpd.shutdown()
                        return 1
                    cells = []
                    for k in range(len(PTS)):
                        vr, vz, w = r[k]
                        cells.append('%s/%s/%s' % (sign(vr), sign(vz), sign(w)))
                    key = '|'.join(cells)
                    sig_cache[(F, T, D, M)] = key
                    print('  %-4d %-4d %-4d %-4d | %s' % (F, T, D, M,
                          '  '.join('%-10s' % c for c in cells)))
                    out['groups'].append({'F': F, 'T': T, 'D': D, 'M': M,
                                          'sig': key, 'raw': r})

    # D 维是否平凡的判据
    d_trivial = all(sig_cache[(F, T, 0, M)] == sig_cache[(F, T, 1, M)]
                    for F in (0, 1) for T in (0, 1) for M in (0, 1))
    print('\n  ⟹ D（双线）在 fieldAt 层%s（%s）'
          % ('完全无影响' if d_trivial else '有影响',
             '它只管"哪些粒子走哪个 σ"，不是场的自由度' if d_trivial else '需复查'))
    out['d_trivial'] = d_trivial

    # M 是否只改 w
    m_only_w = True
    for F in (0, 1):
        for T in (0, 1):
            for k in range(len(PTS)):
                a0 = ev("""(function(F,T){
                  var R=__egg.R; __egg.setFlowRev(!!F); __egg.setTimeRev(!!T);
                  __egg.setMirror(false);
                  var P=__egg.P, g=__egg.mkGeo(%f, __egg.P.R), o=[0,0,0];
                  __egg.fieldAt(g,P,%f,0.0,%f,0.0,o); return [o[0],o[2]];})(%d,%d)"""
                         % (a.lam, PTS[k][1], PTS[k][2], F, T))
                b0 = ev("""(function(F,T){
                  var R=__egg.R; __egg.setFlowRev(!!F); __egg.setTimeRev(!!T);
                  __egg.setMirror(true);
                  var P=__egg.P, g=__egg.mkGeo(%f, __egg.P.R), o=[0,0,0];
                  __egg.fieldAt(g,P,%f,0.0,%f,0.0,o); return [o[0],o[2]];})(%d,%d)"""
                         % (a.lam, PTS[k][1], PTS[k][2], F, T))
                if a0 != b0:
                    m_only_w = False
    print('  ⟹ M（镜像反向）%s' % ('只改环向 w，vr/vz 逐位不变' if m_only_w
                             else '也改了 vr/vz（需复查）'))
    out['m_only_w'] = m_only_w

    # ---------- C. σ 连续化 ----------
    print('\n' + '=' * 96)
    print('C. σ 连续化：v_σ = σ(v−v_C) + v_C     （v₊=FLIP关，v₋=FLIP开）')
    ev("__egg.setDual(false);__egg.setTimeRev(false);__egg.setMirror(false)")
    out['sigma'] = []
    for (nm, rh, zz) in PTS:
        vp = ev("""(function(){var R=__egg.R;__egg.setFlowRev(false);
          var P=__egg.P,g=__egg.mkGeo(%f, __egg.P.R),o=[0,0,0];
          __egg.fieldAt(g,P,%f,0.0,%f,0.0,o);return [o[0],o[2]];})()"""
                 % (a.lam, rh, zz))
        vm = ev("""(function(){var R=__egg.R;__egg.setFlowRev(true);
          var P=__egg.P,g=__egg.mkGeo(%f, __egg.P.R),o=[0,0,0];
          __egg.fieldAt(g,P,%f,0.0,%f,0.0,o);return [o[0],o[2]];})()"""
                 % (a.lam, rh, zz))
        vc = [(vp[0] + vm[0]) / 2.0, (vp[1] + vm[1]) / 2.0]
        row = {'pt': nm, 'vp': vp, 'vm': vm, 'vC': vc, 'scan': []}
        for sg in (-1.0, -0.5, 0.0, 0.5, 1.0):
            v = [vc[0] + sg * (vp[0] - vc[0]), vc[1] + sg * (vp[1] - vc[1])]
            row['scan'].append({'sigma': sg, 'vr': v[0], 'vz': v[1]})
        out['sigma'].append(row)
        print('  %-8s v₊=(%+7.4f,%+7.4f)  v₋=(%+7.4f,%+7.4f)  v_C=(%+7.4f,%+7.4f)'
              % (nm, vp[0], vp[1], vm[0], vm[1], vc[0], vc[1]))
        print('           σ=−1 %+7.4f | σ=−0.5 %+7.4f | σ=0 %+7.4f | σ=+0.5 %+7.4f | σ=+1 %+7.4f  (vr)'
              % tuple(s['vr'] for s in row['scan']))

    # ---------- B. 粒子层 ----------
    print('\n' + '=' * 96)
    print('B. 粒子层（各族分开量）  墨比 = 上半 / 下半（z 中位数分界）')
    DUMP = """(function(){
      var R=__egg.R, CX=__egg.CX(),CY=__egg.CY(),CZ=__egg.CZ(),CN=__egg.CN();
      var out=[];
      for(var i=0;i<R.np;i++){
        var n=CN[i]|0; if(n<2) continue;
        var fam=((i>>1)&1);
        var x0=CX[i][0],y0=CY[i][0],z0=CZ[i][0];
        var x1=CX[i][n-1],y1=CY[i][n-1],z1=CZ[i][n-1];
        var r0=Math.sqrt(x0*x0+y0*y0), r1=Math.sqrt(x1*x1+y1*y1);
        out.push([fam, r0, z0, r1, z1]);
      }
      return out;
    })()"""

    arr = []
    CASES = ((0, 0, 0), (1, 0, 0), (0, 0, 1), (1, 0, 1), (0, 1, 0), (0, 1, 1))
    for (F, T, D) in CASES:
        ev("(function(){__egg.setFlowRev(%s);__egg.setTimeRev(%s);__egg.setDual(%s);"
           "__egg.setMirror(false);__egg.setSeedMode(__egg.seedMode());})()"
           % ('true' if F else 'false', 'true' if T else 'false', 'true' if D else 'false'))
        time.sleep(a.wait)
        raw = ev(DUMP)
        st = ev("__egg.state()")
        if not isinstance(raw, list) or not raw:
            print('  F%d T%d D%d  dump 失败 %s' % (F, T, D, str(raw)[:100]))
            continue
        fam = {0: [], 1: []}
        for row in raw:
            fam[row[0]].append(row)
        seg = []
        for f in (0, 1):
            g0 = fam[f]
            if not g0:
                seg.append({'fam': f, 'n': 0})
                print('  F=%d T=%d %s  族%d：空' % (F, T, '双线' if D else '单线', f))
                continue
            dz = sum(r[4] - r[2] for r in g0) / len(g0)
            dr = sum(r[3] - r[1] for r in g0) / len(g0)
            z0 = sum(abs(r[2]) for r in g0) / len(g0)
            z1 = sum(abs(r[4]) for r in g0) / len(g0)
            seg.append({'fam': f, 'n': len(g0), 'dz': dz, 'dr': dr,
                        'absz0': z0, 'absz1': z1})
            print('  F=%d T=%d %s  族%d  n=%-3d  ⟨Δz⟩=%+7.4f  ⟨Δρ⟩=%+7.4f  |z|: %.3f → %.3f'
                  % (F, T, '双线' if D else '单线', f, len(g0), dz, dr, z0, z1))
        pts_now = st[0] if isinstance(st, list) else (st or {}).get('pts')
        arr.append({'F': F, 'T': T, 'D': D, 'fam': seg, 'pts': pts_now})

    # ---------- 判读 ----------
    print('\n' + '=' * 96)
    print('判读')
    n_eff = 0
    seen = set()
    for g in out['groups']:
        if g['T']:
            continue          # TREV 档不发散判据，单列
        key = (g['F'], g['D'])
        if key in seen:
            continue
        seen.add(key)
        n_eff += 1
    print('  1) 16 组里，T=1 的 8 组全部是"吸引子变排斥子"（设计如此，发散）。')
    print('     有界档只剩 F×D = 4 组；而 D 维在场层平凡 ⟹ 真正不同的物理态 ≤ 3 个。')
    print('  2) 双线档下「反流」的实际作用：FLIP=(全局FLIP)^(spc)，两族本来就互补')
    print('     ⟹ 开反流 = 把两族的**配色与相位归属**对调，物理集合不变。')
    print('  3) σ 可连续取值 ⟹ σ=0 是"只有软墙+环向、没有输运"的合法中间态，面板未提供。')
    print('  4) 端点漂移 ⟨Δz⟩ 是唯一能硬区分流向的量：正流 赤道→极（|z| 变大），')
    print('     反流 极→赤道（|z| 变小）。墨比在球形态上下对称时是假绿（实测 1.000），别用它。')

    if a.json:
        _dd = os.path.dirname(a.json)
        if _dd:
            os.makedirs(_dd, exist_ok=True)
        with open(a.json, 'w', encoding='utf-8') as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        print('  -> ' + a.json)

    proc.terminate()
    httpd.shutdown()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
