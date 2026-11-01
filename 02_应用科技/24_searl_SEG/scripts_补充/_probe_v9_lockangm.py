# -*- coding: utf-8 -*-
"""_probe_v9_lockangm.py —— 三件事的验收探针（2026-11-01 夜场七）

① 自由内落档（L 守恒）默认开：状态 / 按钮 / ρs 行
② 镜像开 ⟹ 画面自转方向反向（用 HUD 方位角实测，不是读代码）
③ 「k=3 只 1 圈」的两个真 bug 已修：
   A. 等密 ON 时点 k=3 ⟹ 等密被挂起、P.OM0 不再被盖回去
   B. Ω₀* 自洽校正 ⟹ 实测 turns 与 k 一致（k=1/2/3 逐档）
   C. 面板不再显示「Ω₀*×k」的算式值冒充实际值

用法：py -3.12 scripts_补充/_probe_v9_lockangm.py
"""
import functools, http.server, json, math, os, socket, socketserver, subprocess, threading, time, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html"          # 注意：**不带** symlock=0，就是要测等密默认 ON
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

FAILS = []
OKS = [0]


def A(cond, msg):
    if cond:
        OKS[0] += 1
        print('  ✔ %s' % msg)
    else:
        FAILS.append(msg)
        print('  ✘ %s' % msg)


def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


JS_DEF = r"""
(function(){
  var E=window.__egg, b=document.getElementById('btnAngM'), rr=document.getElementById('rowRhoS');
  return {angm:E.angmOn(), LMOD:E.P.LMOD, RHOS:E.P.RHOS,
          btn:b?b.textContent:null, btnOn:b?/ on\b/.test(b.className):null,
          rhoRow:rr?getComputedStyle(rr).display:null,
          info:(document.getElementById('angmInfo')||{}).innerHTML||'',
          symLock:!!window.__eggSym.state().lock};
})()
"""

JS_LOCK = r"""
(function(){
  var E=window.__egg, o=E.ORB();
  var out={LKK:E.lockK(), OM0:+E.P.OM0.toFixed(6), OML:+E.OML().toFixed(6),
           symLock:!!window.__eggSym.state().lock,
           hLockK:(document.getElementById('hLockK')||{}).innerHTML||'',
           hOM:(document.getElementById('hOM')||{}).textContent||'',
           orbEmpty:!(o&&o.pts&&o.pts.length>=9)};
  if(out.orbEmpty) return out;
  var p=o.pts, n=p.length/3, acc=0, prev=null;
  for(var i=0;i<n;i++){
    var a=Math.atan2(p[3*i+1],p[3*i]);
    if(prev!==null){var d=a-prev;while(d>Math.PI)d-=2*Math.PI;while(d<-Math.PI)d+=2*Math.PI;acc+=d;}
    prev=a;
  }
  out.N=o.N; out.turns=o.turns; out.turnsMap=o.turnsMap; out.kRing=o.kRing;
  out.T=+o.T.toFixed(4); out.res=o.res; out.npts=n;
  out.geoPhi=acc/(2*Math.PI);          /* 曲线几何上真的绕了几圈（带符号） */
  out.omSingle=o.omSingle?+o.omSingle.toFixed(5):null;
  return out;
})()
"""

JS_AZ = r"+document.getElementById('sAZ').value"


def session():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    hd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    hd.daemon_threads = True
    threading.Thread(target=hd.serve_forever, daemon=True).start()
    time.sleep(.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_pr_lock_%d' % cdp)
    pr = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                           '--mute-audio', '--user-data-dir=' + prof,
                           '--remote-debugging-port=%d' % cdp, '--window-size=1400,900',
                           'http://127.0.0.1:%d/%s' % (port, PAGE)],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws = None
    for _ in range(160):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for t in json.load(r):
                    if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                        ws = t['webSocketDebuggerUrl']
            if ws: break
        except Exception:
            pass
        time.sleep(.25)
    import websocket
    w = websocket.create_connection(ws, timeout=500)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        w.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(w.recv())
            if r.get('id') == mid[0]:
                return r

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'timeout': 240000})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:400]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(200):
        if ev('!!window.__egg'): break
        time.sleep(.25)
    return w, pr, hd, ev


def dAng(a, b):
    """a→b 的角度差，落在 (−180,180]"""
    return ((b - a + 540) % 360) - 180


if __name__ == '__main__':
    w, pr, hd, ev = session()
    try:
        print('=== ① 自由内落档是不是默认开 ===')
        time.sleep(13.0)          # 等载入 900 ms 的等密自动标定跑完（4 档×2 pass，实测 ~10 s）
        d = ev(JS_DEF) or {}
        print('     %r' % (d,))
        A(d.get('angm') is True, 'R.angmom 默认 = true（实测 %r）' % (d.get('angm'),))
        A(d.get('LMOD') == 1, 'P.LMOD 默认 = 1（实测 %r）—— R 与 P 没有分家' % (d.get('LMOD'),))
        A('开' in (d.get('btn') or ''), '按钮文案 = %r' % (d.get('btn'),))
        A(d.get('btnOn') is True, '按钮带 on 类（高亮）')
        A(d.get('rhoRow') != 'none', 'ρs 那一行默认可见（display=%r）' % (d.get('rhoRow'),))
        print('     angmInfo = %r' % (d.get('info'),))
        print('     等密默认 lock = %r' % (d.get('symLock'),))

        print()
        print('=== ② 镜像开 ⟹ 自转方向反向（按 HUD 方位角实测）===')
        ev("document.getElementById('btnRotP').click();true")   # 自转 开
        time.sleep(0.6)
        a0 = ev(JS_AZ); time.sleep(2.2); a1 = ev(JS_AZ)
        d1 = dAng(a0, a1)
        print('    镜像关：az %7.2f° → %7.2f°  Δ=%+.2f°' % (a0, a1, d1))
        A(d1 > 5, '镜像关时方位角递增（Δ=%+.2f°）' % d1)
        ev("document.getElementById('btnMirror').click();true")   # 镜像 开
        time.sleep(0.6)
        b0 = ev(JS_AZ); time.sleep(2.2); b1 = ev(JS_AZ)
        d2 = dAng(b0, b1)
        print('    镜像开：az %7.2f° → %7.2f°  Δ=%+.2f°' % (b0, b1, d2))
        A(d2 < -5, '镜像开后方位角递减（Δ=%+.2f°）⟹ 自转方向真的反了' % d2)
        A(d1 * d2 < 0, '两档符号相反（%+.2f vs %+.2f）' % (d1, d2))
        A(abs(abs(d1) - abs(d2)) < 0.45 * max(abs(d1), abs(d2), 1e-9),
          '两档速率量级相同（|Δ| %0.2f vs %0.2f）⟹ 只是反向、没变速' % (abs(d1), abs(d2)))
        ev("document.getElementById('btnMirror').click();true")   # 关回镜像
        ev("document.getElementById('btnRotP').click();true")     # 关自转（省 CPU）
        time.sleep(0.4)

        print()
        print('=== ③ 锁相档 k=3（等密仍开着 —— 老师截图那一幕）===')
        A(d.get('symLock') is True, '前置：等密在载入后是 ON（%r）' % (d.get('symLock'),))
        ev("document.getElementById('btnL3').click();true")
        time.sleep(26.0)          # 两轮校正，每轮 solveBothHalves 约 3~8 s
        r3 = ev(JS_LOCK) or {}
        print('     %r' % (r3,))
        A(r3.get('symLock') is False, '等密已被挂起（symLock=%r）⟹ 不再每帧盖 Ω₀' % (r3.get('symLock'),))
        A(not r3.get('orbEmpty'), '解出了闭合轨道（npts=%r）' % (r3.get('npts'),))
        if not r3.get('orbEmpty'):
            t = r3.get('turns'); g = r3.get('geoPhi')
            print('     实测 turns=%r  kRing=%r  曲线几何圈数=%r  N=%r  T=%r  res=%.2e'
                  % (t, r3.get('kRing'), g, r3.get('N'), r3.get('T'), r3.get('res') or 0))
            A(t is not None and abs(t - 3.0) < 0.05,
              '实测绕轴圈数 ≈ 3（turns=%r）—— 修前是 2.0000' % (t,))
            A(g is not None and abs(abs(g) - 3.0) < 0.08,
              '曲线 pts 的累计极角 ≈ 3 圈（%r）⟹ 黄线看得见三圈' % (g,))
            A(r3.get('kRing') == 3, 'kRing = 3（实测判定，不是滑杆值）')
            # 面板必须说实话
            hl = r3.get('hLockK') or ''
            A('实测' in hl, '面板判定改用「实测」口径（不再直接写「✓ 整数圈 k=3」）')
            A(('%.4f' % (r3.get('OM0') or 0)) in hl,
              '面板显示的 Ω₀ 就是真实 P.OM0=%r' % (r3.get('OM0'),))
            A(abs((r3.get('OM0') or 0) - (r3.get('hOM') and float(r3['hOM']) or -1)) < 1e-3,
              'HUD 的 Ω₀(%r) 与面板一致' % (r3.get('hOM'),))

        print()
        print('=== ③-b 逐档 k=1 / 2 / 4（验证校正不是只对 3 有效）===')
        for k in (1, 2, 4):
            ev("window.__egg.setLockK(%d);true" % k)
            time.sleep(22.0)
            r = ev(JS_LOCK) or {}
            if r.get('orbEmpty'):
                A(False, 'k=%d 没解出轨道' % k)
                continue
            t, g = r.get('turns'), r.get('geoPhi')
            print('     k=%d: turns=%r  geo=%r  OM0=%r  OML=%r  kRing=%r  T=%r'
                  % (k, t, g and round(g, 4), r.get('OM0'), r.get('OML'), r.get('kRing'), r.get('T')))
            A(t is not None and abs(t - k) < 0.06,
              'k=%d 的实测圈数 ≈ %d（turns=%r）' % (k, k, t))
            A(g is not None and abs(abs(g) - k) < 0.10,
              'k=%d 的曲线几何圈数 ≈ %d（%r）' % (k, k, g and round(g, 4)))

        print()
        print('=== ③-c 再开等密 ⟹ 锁相交还（互斥是双向的）===')
        ev("document.getElementById('btnSym').click();true")
        time.sleep(24.0)
        rr = ev(JS_LOCK) or {}
        print('     symLock=%r  OM0=%r  hOM=%r' % (rr.get('symLock'), rr.get('OM0'), rr.get('hOM')))
        A(rr.get('symLock') is True, '再点等密能重新标定成功（symLock=%r）' % (rr.get('symLock'),))

    finally:
        try: w.close()
        except Exception: pass
        pr.terminate()
        try: hd.shutdown()
        except Exception: pass

    print()
    print('=' * 60)
    print('结果：%d OK / %d FAIL' % (OKS[0], len(FAILS)))
    for m in FAILS:
        print('  FAIL: %s' % m)
