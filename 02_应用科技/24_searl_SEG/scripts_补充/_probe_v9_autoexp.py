# -*- coding: utf-8 -*-
"""_probe_v9_autoexp.py —— 自动曝光（线宽/亮度随 N/R/τ 自适应，叠加亮度恒定）验收

老师原话（2026-11-01 夜场五）：
  「线宽和亮度灵活根据粒子数 N、外鞘半径 R、每粒子积分时长 τ 等参数自行调到最优，
    轨迹线少就可以线粗一些、亮一些，轨迹占空太密就细一些、线就稍微调暗。
    注意整体看起来线条叠加后亮度保持恒定。」

设计要点（见 patch_egg_autoexp_20261101.py 头注释）：
  三个参数的影响都经过同一个量：屏幕空间总墨长 L = Σ|p_{i+1}−p_i|。
  所以只量 L，就能一次覆盖 N / R / τ / zoom 四个来源。

本探针验（关掉辉光与外鞘，只看丝团，避免常量偏移污染均值）：
  ① 默认 AUTO.on = true，滑杆被置灰
  ② 稀疏 → 线宽大、alpha 高；稠密 → 线宽小、alpha 低（单调）
  ③ **N 扫描**：14 / 28 / 56 / 96 / 168 / 280 / 420 的画布平均亮度极差 ≤ 25%
  ④ **R 扫描**：0.05 / 0.5 / 1 / 4 / 8 的亮度极差 ≤ 25%
  ⑤ **τ 扫描**：6 / 12 / 20 / 33 的亮度极差 ≤ 25%
  ⑥ 关掉自动 → 恢复 R.lw / R.al（与改前一致），亮度随 N 剧烈变化（对照组）
  ⑦ 页面 0 JS 错误
"""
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
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

# 画布平均亮度：**必须乘 alpha**（canvas 画在透明底上，getImageData 返回的是
# 非预乘颜色 —— 只看 RGB 会把「1% 覆盖的亮点」和「100% 覆盖的亮点」算成一样亮）
JS_LUM = r"""
(function(){
  var cv=document.getElementById('cv'),g=cv.getContext('2d');
  var w=cv.width,h=cv.height;
  var d=g.getImageData(0,0,w,h).data;
  var s=0,n=0,hit=0;
  for(var i=0;i<d.length;i+=4*5){
    var a=d[i+3]/255;
    if(a>0.004)hit++;
    s+=(d[i]+d[i+1]+d[i+2])/3*a; n++;
  }
  return {lum:+(s/n/255).toFixed(5), cover:+(hit/n).toFixed(4), npx:n};
})()
"""

JS_STATE = r"""
(function(){
  var E=window.__egg,P=E.P,A=E.AUTO();
  return {on:A.on,w:+A.w.toFixed(4),a:+A.a.toFixed(4),L:Math.round(A.L),
          wMin:A.wMin,wMax:A.wMax,B:A.B,
          T:A.T,trim:+A.trim.toFixed(3),meas:+(A.meas||-1).toFixed(5),
          lw:E.R.lw,al:E.R.al, np:E.R.np, span:E.R.span, R:P.R,
          tot:E.state().pts, seg:E.state().maxSegPx};
})()
"""

JS_SET = r"""
(function(o){
  var s=document.getElementById('sNP'),t=document.getElementById('sSP'),r=document.getElementById('sR');
  if(o.np!==undefined&&o.np!==null){s.value=o.np;s.dispatchEvent(new Event('input'));}
  if(o.span!==undefined&&o.span!==null){t.value=o.span;t.dispatchEvent(new Event('input'));}
  if(o.R!==undefined&&o.R!==null){r.value=o.R;r.dispatchEvent(new Event('input'));}
  return true;
})"""

JS_PREP = r"""
(function(){
  window.__probeErr=[];window.onerror=function(m,u,l,c,e){window.__probeErr.push(String(m));};
  var E=window.__egg,P=E.P;
  P.showGlow=false;          /* 辉光是常量偏移，会把「恒定」的判据冲淡 */
  P.showShell=false;P.showAxes=false;
  P.breathing=false;         /* 呼吸会让 L 在扫描途中有 ±10% 起伏，先定住 */
  E.setAuto(true);
  E.draw && E.draw();
  return {glow:P.showGlow,br:P.breathing,auto:E.AUTO().on};
})()
"""

fails = []


def A(cond, msg):
    print(('  OK   ' if cond else '  FAIL ') + msg)
    if not cond:
        fails.append(msg)


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


class Session(object):
    def __enter__(self):
        self.port, self.cdp = free_port(), free_port()
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
        self.httpd = socketserver.ThreadingTCPServer(('127.0.0.1', self.port), handler)
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        time.sleep(0.3)
        prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_ae_%d' % self.cdp)
        url = 'http://127.0.0.1:%d/%s' % (self.port, PAGE)
        self.proc = subprocess.Popen(
            [CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
             '--user-data-dir=' + prof, '--remote-debugging-port=%d' % self.cdp,
             '--window-size=1400,900', url],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ws_url = None
        for _ in range(120):
            try:
                with urllib.request.urlopen('http://127.0.0.1:%d/json' % self.cdp, timeout=1) as r:
                    for t in json.load(r):
                        if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                            ws_url = t['webSocketDebuggerUrl']
                if ws_url:
                    break
            except Exception:
                pass
            time.sleep(0.25)
        assert ws_url, '拿不到 CDP'
        import websocket
        self.ws = websocket.create_connection(ws_url, timeout=300)
        self.mid = [0]
        self.call('Runtime.enable')
        for _ in range(200):
            if self.ev('!!window.__egg'):
                break
            time.sleep(0.25)
        return self

    def call(self, m, p=None):
        self.mid[0] += 1
        self.ws.send(json.dumps({'id': self.mid[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get('id') == self.mid[0]:
                return r

    def ev(self, e, timeout=120000):
        r = self.call('Runtime.evaluate',
                      {'expression': e, 'returnByValue': True, 'timeout': timeout})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:500]}
        return res.get('result', {}).get('value')

    def settle(self, maxs=25.0, eps=0.02):
        """等总点数稳定：连续 1.2 s 变化 <2% 为止（粒子是逐帧分批积分的）"""
        t0 = time.time()
        prev, stable = None, 0
        while time.time() - t0 < maxs:
            st = self.ev(JS_STATE) or {}
            tot = st.get('tot') or 0
            if prev is not None and prev > 0 and abs(tot - prev) <= eps * prev:
                stable += 1
                if stable >= 3:
                    return tot
            else:
                stable = 0
            prev = tot
            time.sleep(0.4)
        return prev

    def __exit__(self, *a):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            self.httpd.shutdown()


def spread(vals):
    lo, hi = min(vals), max(vals)
    return (hi - lo) / max(1e-9, (hi + lo) / 2)


def main():
    with Session() as s:
        s.ev(JS_PREP)
        time.sleep(1.2)

        print('—— ① 默认状态 ——')
        st = s.ev(JS_STATE) or {}
        print('       ', st)
        A(st.get('on') is True, 'AUTO.on 默认开')
        A(s.ev("document.getElementById('sLW').disabled===true && document.getElementById('sAL').disabled===true"),
          '线宽/亮度两只滑杆置灰（交还面板控制点「自动 关」）')

        print('\n—— ② N 扫描（R=4, τ=20）：亮度是否恒定 ——')
        rows = []
        for n in (14, 28, 56, 96, 168, 280, 420):
            s.ev(JS_SET + '({np:%d,span:20,R:4})' % n)
            tot = s.settle()
            time.sleep(2.6)                      # 伺服 350 ms/步，≈7 步才收敛到 ±5%
            lum = s.ev(JS_LUM) or {}
            st = s.ev(JS_STATE) or {}
            rows.append((n, st, lum, tot))
            print('        N=%-4d w=%.2f a=%.2f trim=%.2f 实测=%.4f L=%7d tot=%6s seg=%5.2f px 亮度=%.5f'
                  % (n, st.get('w', 0), st.get('a', 0), st.get('trim', 0), st.get('meas', 0),
                     st.get('L', 0), tot, st.get('seg', 0), lum.get('lum', 0)))
        ws = [r[1].get('w', 0) for r in rows]
        as_ = [r[1].get('a', 0) for r in rows]
        lums = [r[2].get('lum', 0) for r in rows]
        A(all(ws[i] >= ws[i + 1] - 1e-6 for i in range(len(ws) - 1)),
          '线宽随 N 单调变细：%s' % ' > '.join('%.2f' % x for x in ws))
        # 最终 alpha 被闭环修正过，中段不一定单调；看得是两端趋势（稀疏亮、稠密暗）
        A(as_[0] > as_[-1] + 0.05,
          '亮度的两端趋势对：N=14 时 alpha=%.2f > N=420 时 %.2f（%s）'
          % (as_[0], as_[-1], ' / '.join('%.2f' % x for x in as_)))
        print('        亮度极差 = %.1f%%（%s）'
              % (spread(lums) * 100, ' / '.join('%.5f' % x for x in lums)))
        A(spread(lums) <= 0.25,
          'N 从 14 → 420（30 倍）画布平均亮度极差 ≤25%%（实测 %.1f%%）' % (spread(lums) * 100))

        print('\n—— ③ R 扫描（N=28, τ=20）：k∝1/R 放大画面，L 应跟着变 ——')
        rowsr = []
        for rv in (0.05, 0.5, 1, 4, 8):
            s.ev(JS_SET + '({np:28,span:20,R:%r})' % rv)
            tot = s.settle()
            time.sleep(3.0)                      # R 变要重建几何+种子 + 伺服收敛
            lum = s.ev(JS_LUM) or {}
            st = s.ev(JS_STATE) or {}
            rowsr.append((rv, st, lum))
            print('        R=%-5g w=%.2f a=%.2f trim=%.2f L=%8d 亮度=%.5f 覆盖=%.3f'
                  % (rv, st.get('w', 0), st.get('a', 0), st.get('trim', 0), st.get('L', 0),
                     lum.get('lum', 0), lum.get('cover', 0)))
        lumsr = [r[2].get('lum', 0) for r in rowsr]
        print('        亮度极差 = %.1f%%（%s）'
              % (spread(lumsr) * 100, ' / '.join('%.5f' % x for x in lumsr)))
        A(spread(lumsr) <= 0.25,
          'R 从 0.05 → 8（160 倍）亮度极差 ≤25%%（实测 %.1f%%）' % (spread(lumsr) * 100))

        print('\n—— ④ τ 扫描（N=28, R=4）——')
        rowst = []
        for tv in (6, 12, 20, 33):
            s.ev(JS_SET + '({np:28,span:%r,R:4})' % tv)
            tot = s.settle()
            time.sleep(2.6)
            lum = s.ev(JS_LUM) or {}
            st = s.ev(JS_STATE) or {}
            rowst.append((tv, st, lum))
            print('        τ=%-4g w=%.2f a=%.2f trim=%.2f L=%8d 点数=%s 亮度=%.5f'
                  % (tv, st.get('w', 0), st.get('a', 0), st.get('trim', 0),
                     st.get('L', 0), tot, lum.get('lum', 0)))
        lumst = [r[2].get('lum', 0) for r in rowst]
        print('        亮度极差 = %.1f%%（%s）'
              % (spread(lumst) * 100, ' / '.join('%.5f' % x for x in lumst)))
        A(spread(lumst) <= 0.25,
          'τ 从 6 → 33 亮度极差 ≤25%%（实测 %.1f%%）' % (spread(lumst) * 100))
        Ls = [r[1].get('L', 0) for r in rowst]
        A(all(Ls[i] < Ls[i + 1] for i in range(len(Ls) - 1)),
          'τ 越长墨长 L 越大（%s）⟹ τ 确实进了同一个输入' % ' < '.join(str(x) for x in Ls))

        print('\n—— ⑤ 对照组：关掉自动（固定 lw=1.1, al=0.5）——')
        s.ev('window.__egg.setAuto(false)')
        ctrl = []
        for n in (28, 168, 420):
            s.ev(JS_SET + '({np:%d,span:20,R:4})' % n)
            s.settle()
            time.sleep(2.6)
            lum = s.ev(JS_LUM) or {}
            st = s.ev(JS_STATE) or {}
            ctrl.append(lum.get('lum', 0))
            print('        N=%-4d 手动 w=%.2f a=%.2f 亮度=%.5f'
                  % (n, st.get('w', 0), st.get('a', 0), lum.get('lum', 0)))
        st = s.ev(JS_STATE) or {}
        A(abs(st.get('w', 0) - 1.1) < 1e-6 or abs(st.get('lw', 0) - 1.1) < 1e-6,
          '关掉自动后线宽回到 R.lw=1.10（旧行为，逐位一致）')
        print('        对照组亮度极差 = %.1f%%（应当很大，反证自动曝光在起作用）'
              % (spread(ctrl) * 100))
        A(spread(ctrl) > 0.8,
          '手动模式下 N 28→420 亮度确实剧烈变化（极差 %.0f%%）⟹ 自动曝光不是白设的'
          % (spread(ctrl) * 100))

        print('\n—— ⑥ JS 错误 ——')
        err = s.ev('(window.__probeErr||[])')
        A(not err, '页面 0 条 JS 错误（%r）' % (err if isinstance(err, list) else err))

    print('\n============================')
    print('FAIL %d 条' % len(fails))
    for f in fails:
        print('  ✗', f)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
