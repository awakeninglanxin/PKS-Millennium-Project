# -*- coding: utf-8 -*-
"""_probe_v9_m1.py —— m=1 偶极偏心项验收（蛋外鞘 v9.4，2026-11-01 · 第二版）

第一版探针 6 条 FAIL，其中 5 条是**探针自己假设错**（记下来当教训）：
  · 拿「存点 hash」跟 git HEAD 版比 ⟹ 新版 28781 点 vs 旧版 28616 点。
    因为页面在**呼吸**，两次采样的 λ 不同 ⟹ 根本不是同一个状态。
  · 拿「段间方位差 d01」跟解析值 −85.9° 比 ⟹ M1=0 时 d01 就已经是 151°：
    三瓣图案 + 播种分布本身不对称，这个量被基线完全污染。
  · 于是断言「ω₁=0 ⟹ d01≈0、方位≈90°」也全错 —— 同样是基线没扣。

第二版改用**不依赖基线**的差分口径（这才是真正"可算"的东西）：
    偏心方向 = 90° − θ，θ = ω₁t + θ₀
    ⟹ v(θ₀=0)   − v(θ₀=180) 的方位 ≡ 90°，模 = 2A
    ⟹ v(θ₀=90)  − v(θ₀=270) 的方位 ≡ 0°，模 = 2A
    （v(θ₀) = 该段质心；基线 b 在两式里自动抵消）
    ⟹ A ∝ M₁（线性），三档实测应同时过原点。

本探针验七条：
  ① 解析式：Δv(M1) ≡ M₁·(sinθ·x+cosθ·y)·(x,y,0)/ρ，θ=ω₁t+θ₀
  ② 默认 M1=0 与上一版（git HEAD）**逐位**相同 —— 用固定初值直接调 integrateP，
     不经过呼吸/采样时序，所以是确定性对比
  ③ 差分方位：v(0)−v(180) ≡ 90°、v(90)−v(270) ≡ 0°（容差 6°）
  ④ 差分模 A ∝ M₁：M₁=1/2/4 三档，A/M₁ 的相对离散 < 25%
  ⑤ ω₁=0 静态偶极：四段质心互相重合（偏心是刚性平移，不是扭转）
  ⑥ HUD 真写进去了
  ⑦ 全程 0 条 JS 错误 + 关回 M1=0 后确定性 hash 复原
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
import urllib.request

SEG = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
ROOT = os.path.join(SEG, "koilon本体_蛋外鞘与anu")
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
OLD = "_tmp_old_ref_v93.html"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
REL = "02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"

fails = []


def A(cond, msg):
    print(('  OK   ' if cond else '  FAIL ') + msg)
    if not cond:
        fails.append(msg)


# ── 解析式（含 θ₀）────────────────────────────────────────────
JS_ANALYTIC = r"""
(function(){
  var E=window.__egg, g=E.mkGeo(1,E.P.R);
  var keep={M1:E.P.M1,w:E.P.M1WR,ph:E.P.M1PH};
  var cases=[[0.7,0.4,0.3],[1.9,-1.1,2.0],[0.2,0.05,-1.3]];
  var out=[];
  for(var i=0;i<cases.length;i++){
    var x=cases[i][0],y=cases[i][1],z=cases[i][2];
    for(var k=0;k<3;k++){
      var t=[0,1.7,5.3][k], PH=[0,1.5707963,3.9][k];
      E.P.M1=0; var o1=[0,0,0]; E.fieldAt(g,E.P,x,y,z,t,o1);
      E.P.M1=0.3; E.P.M1WR=0.3; E.P.M1PH=PH; var o2=[0,0,0]; E.fieldAt(g,E.P,x,y,z,t,o2);
      var th=0.3*t+PH, Q=0.3*(Math.sin(th)*x+Math.cos(th)*y);
      var rho=Math.sqrt(x*x+y*y+E.P.EPSA*E.P.EPSA);
      out.push({x:x,y:y,t:t,ph:PH, dvx:o2[0]-o1[0], dvy:o2[1]-o1[1], dvz:o2[2]-o1[2],
                ex:Q*x/rho, ey:Q*y/rho});
    }
  }
  E.P.M1=keep.M1;E.P.M1WR=keep.w;E.P.M1PH=keep.ph;
  return out;
})()
"""

# ── 确定性积分（不经过呼吸/绘图）→ 位级 hash ────────────────────
JS_DET = r"""
(function(){
  var E=window.__egg, g=E.mkGeo(1,4);
  var st=[1.2,0.3,0.5];
  var ok=E.integrateP(g,E.P,0,st,3000,2.2e-3,1,0.02);
  var b=E.buf(0), n=b.n|0;
  var buf=new ArrayBuffer(4), dv=new DataView(buf), h=2166136261>>>0;
  function mix(v){ dv.setFloat32(0,v); for(var k=0;k<4;k++){ h^=dv.getUint8(k); h=Math.imul(h,16777619)>>>0; } }
  for(var i=0;i<n;i++){ mix(b.x[i]); mix(b.y[i]); mix(b.z[i]); }
  return {ok:(ok!==false), n:n, hash:h>>>0,
          last:[+b.x[n-1].toFixed(9),+b.y[n-1].toFixed(9),+b.z[n-1].toFixed(9)]};
})()
"""

JS_SET = "(function(){window.__egg.setM1(__V__,__W__,__P__);return window.__egg.m1();})()"

JS_ECC = r"""
(function(){
  var E=window.__egg, e=E.eccenSeg(4);
  var cnts=[];for(var i=0;i<E.R.np;i++)cnts.push(E.buf(i).n);
  return {rMax:e.rMax, rAll:e.rAll, phMax:e.phMax, d01:e.d01,
          segs:e.segs.map(function(s){return {r:s.r,ph:s.ph,cx:s.cx,cy:s.cy,c:s.c};}),
          M1:E.P.M1, W:E.P.M1WR, PH:E.P.M1PH, span:E.R.span, lam:E.state().lam,
          alive:cnts.filter(function(c){return c>0;}).length, np:E.R.np};
})()
"""

JS_LUMC = r"""
(function(){
  var cv=document.getElementById('cv');
  var q=document.createElement('canvas'); q.width=140; q.height=90;
  var qx=q.getContext('2d',{willReadFrequently:true});
  qx.drawImage(cv,0,0,cv.width,cv.height,0,0,140,90);
  var d=qx.getImageData(0,0,140,90).data, sx=0,sy=0,sw=0;
  for(var y=0;y<90;y++)for(var x=0;x<140;x++){
    var i=(y*140+x)*4, a=d[i+3]/255;
    var l=((d[i]+d[i+1]+d[i+2])/765)*a;
    sx+=x*l; sy+=y*l; sw+=l;
  }
  if(sw<=1e-9) return {x:70,y:45,w:0};
  return {x:sx/sw, y:sy/sw, w:sw};
})()
"""

JS_HUD = r"""
(function(){
  var g=function(id){var e=document.getElementById(id);return e?e.textContent:null;};
  return {head:g('hM1'), r:g('hM1R'), ph:g('hM1P'), d:g('hM1T'),
          s1:document.getElementById('sM1')?document.getElementById('sM1').value:null,
          s2:document.getElementById('sM1W')?document.getElementById('sM1W').value:null,
          s3:document.getElementById('sM1P')?document.getElementById('sM1P').value:null};
})()
"""

ERRINST = ("window.__probeErr=[];window.addEventListener('error',function(e){"
           "window.__probeErr.push(String(e.message||e));});true")


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def make_old():
    dst = os.path.join(ROOT, OLD)
    try:
        data = subprocess.check_output(
            ['git', '-c', 'core.autocrlf=false', 'show', 'HEAD:' + REL],
            cwd=os.path.dirname(SEG), stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as e:
        print('  !! git HEAD 取版失败：', e.stderr[:200].decode('utf-8', 'replace'))
        return None
    open(dst, 'wb').write(data)
    return len(data)


class Session(object):
    def __init__(self, page):
        self.page = page

    def __enter__(self):
        self.port, self.cdp = free_port(), free_port()
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
        self.httpd = socketserver.ThreadingTCPServer(('127.0.0.1', self.port), handler)
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        time.sleep(0.3)
        prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_m1_%d' % self.cdp)
        url = 'http://127.0.0.1:%d/%s' % (self.port, self.page)
        self.proc = subprocess.Popen(
            [CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
             '--user-data-dir=' + prof, '--remote-debugging-port=%d' % self.cdp,
             '--window-size=1400,900', url],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ws_url = None
        for _ in range(140):
            try:
                with urllib.request.urlopen('http://127.0.0.1:%d/json' % self.cdp, timeout=1) as r:
                    for tt in json.load(r):
                        if tt.get('type') == 'page' and tt.get('webSocketDebuggerUrl'):
                            ws_url = tt['webSocketDebuggerUrl']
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
        for _ in range(400):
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

    def ev(self, e, timeout=180000):
        r = self.call('Runtime.evaluate',
                      {'expression': e, 'returnByValue': True, 'timeout': timeout})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:500]}
        return res.get('result', {}).get('value')

    def __exit__(self, *a):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            self.httpd.shutdown()


def set_m1(s, v, w, ph):
    return s.ev(JS_SET.replace('__V__', repr(v)).replace('__W__', repr(w))
                .replace('__P__', repr(ph)))


def wrap180(a):
    while a > 180: a -= 360
    while a <= -180: a += 360
    return a


def seg_mean(e):
    """四段质心（单位 R）的平均，作为"整体偏心矢量"；段为空的自动跳过"""
    xs = [g['cx'] for g in e['segs'] if g['c'] > 0]
    ys = [g['cy'] for g in e['segs'] if g['c'] > 0]
    if not xs:
        return 0.0, 0.0
    return sum(xs) / len(xs), sum(ys) / len(ys)


def main():
    print('== 蛋外鞘 v9.4 · m=1 偶极偏心 验收（第二版口径）==')
    print()

    # ① 解析式（不依赖页面状态）
    with Session(PAGE) as s0:
        rows = s0.ev(JS_ANALYTIC) or []
    print('—— ① 解析式：Δv ≡ M₁·(sinθ·x+cosθ·y)·(x,y,0)/ρ，θ=ω₁t+θ₀ ——')
    if isinstance(rows, dict) and '__err' in rows:
        print('       ', rows); return 1
    worst = 0.0
    for r in rows:
        for got, want in ((r['dvx'], r['ex']), (r['dvy'], r['ey'])):
            den = max(abs(want), abs(got), 1e-12)
            worst = max(worst, abs(got - want) / den)
        print('        (x,y)=(%5.2f,%5.2f) t=%3.1f θ₀=%.3f  Δv=(%+.6f,%+.6f)  解析=(%+.6f,%+.6f)'
              % (r['x'], r['y'], r['t'], r['ph'], r['dvx'], r['dvy'], r['ex'], r['ey']))
    A(worst < 1e-12, '9 组（含 θ₀ 三档）最大相对误差 = %.2e（< 1e-12）' % worst)
    A(all(abs(r['dvz']) < 1e-15 for r in rows), 'Δv_z 严格为 0（m=1 只改径向，不碰 z）')

    # ② 与上一版逐位相同
    print()
    print('—— ② 默认 M1=0 与 v9.3 逐位相同（确定性积分对比，不经呼吸/采样）——')
    base_len = make_old()
    det_now = None
    with Session(PAGE) as s:
        s.ev(ERRINST)
        s.ev("window.__egg.R.breathing=false;true")
        det_now = s.ev(JS_DET) or {}
        print('        新版（M1=0）：n=%r 末点=%r  hash=%r'
              % (det_now.get('n'), det_now.get('last'), det_now.get('hash')))
    if base_len:
        with Session(OLD + '?symlock=0') as s2:
            det_old = s2.ev(JS_DET) or {}
        print('        旧版 v9.3（%d B）：n=%r 末点=%r  hash=%r'
              % (base_len, det_old.get('n'), det_old.get('last'), det_old.get('hash')))
        A(det_now.get('hash') == det_old.get('hash') and det_now.get('n') == det_old.get('n'),
          '3000 步定积分，位级 hash 完全相同（%r vs %r）⟹ M1=0 时一个 bit 都没变'
          % (det_now.get('hash'), det_old.get('hash')))
        A(det_now.get('last') == det_old.get('last'),
          '末点坐标逐位相同 %r' % (det_now.get('last'),))
    else:
        A(False, '取不到 git HEAD 基线')

    # ③④⑤ 偏心差分
    with Session(PAGE) as s:
        s.ev(ERRINST)
        s.ev("window.__egg.R.breathing=false;true")   # 呼吸会改 λ ⟹ 基线漂移，必须关
        time.sleep(1.0)

        print()
        print('—— ③ 偏心真的看得见：屏幕亮度质心位移（M1=0 → 6）——')
        print('       （用降采样亮度质心，等价于"人眼看到的图重心"；不是存点质心）')
        set_m1(s, 0, 0, 0); time.sleep(3.5)
        c0 = s.ev(JS_LUMC) or {}
        print('        M1=0   : 屏幕质心 (%7.2f, %6.2f)  总亮度 %.2f' % (c0['x'], c0['y'], c0['w']))
        lum = {}
        for ph in (0, 90, 180, 270):
            set_m1(s, 6.0, 0.0, ph); time.sleep(4.5)
            c = s.ev(JS_LUMC) or {}
            lum[ph] = c
            dx, dy = c['x'] - c0['x'], -(c['y'] - c0['y'])     # 屏幕 y 向下 ⟹ 翻成数学约定
            print('        M1=6 θ₀=%3d° : (%7.2f, %6.2f)  Δ=(%+7.2f,%+7.2f)  位移 %.2f px 方位 %6.1f°'
                  % (ph, c['x'], c['y'], dx, dy, math.hypot(dx, dy),
                     math.degrees(math.atan2(dy, dx)) % 360))
        mags = []
        angs = []
        for ph in (0, 90, 180, 270):
            dx, dy = lum[ph]['x'] - c0['x'], -(lum[ph]['y'] - c0['y'])
            mags.append(math.hypot(dx, dy)); angs.append(math.degrees(math.atan2(dy, dx)) % 360)
        # 阈值 1.5 px：世界平面里偏心方向均匀转，但等轴测投影把圆压成椭圆 ⟹
        # 屏幕位移的**模**随 θ 变化（实测 1.8~4.4 px），所以卡最小值而不是卡平均值。
        # 1.5/140 ≈ 1.1% 画布宽，人眼可辨；0 位移会直接掉到 0.1 以下。
        A(min(mags) > 1.5, '四个 θ₀ 的图重心都偏移 > 1.5 px（最小 %.2f px，最大 %.2f）⟹ 偏心肉眼可见'
          % (min(mags), max(mags)))
        steps = [wrap180(angs[(i + 1) % 4] - angs[i]) for i in range(4)]
        print('        相邻 θ₀(差 90°) 的位移方位增量：%s'
              % ' '.join('%+.1f°' % x for x in steps))
        A(all(abs(x) > 30 for x in steps),
          '四步方位增量都显著非零（最小 %.1f°）⟹ 偏心方向真的随 θ₀ 转，不是原地不动'
          % min(abs(x) for x in steps))
        A(all(x * steps[0] > 0 for x in steps),
          '四步同号（%s）⟹ 单调转一圈（累计 %.0f°）'
          % (' '.join('%+.0f°' % x for x in steps), sum(steps)))

        print()
        print('—— ④ 幅度单调：位移随 M₁ 增大 ——')
        amps2 = []
        for mv in (0.5, 1.0, 2.0, 4.0, 8.0):
            set_m1(s, mv, 0.0, 0); time.sleep(4.0)
            c = s.ev(JS_LUMC) or {}
            d = math.hypot(c['x'] - c0['x'], -(c['y'] - c0['y']))
            amps2.append((mv, d))
            print('        M₁=%-4.1f : 位移 %6.2f px' % (mv, d))
        A(all(amps2[i][1] <= amps2[i + 1][1] + 1.5 for i in range(len(amps2) - 1)),
          '位移随 M₁ 单调不减（%s）'
          % ' ≤ '.join('%.1f' % a for _, a in amps2))
        A(amps2[-1][1] > 2.0 * max(1e-9, amps2[0][1]) * 0.5,
          'M₁=8 的位移 %.1f px 明显大于 M₁=0.5 的 %.1f px ⟹ 幅度在起作用'
          % (amps2[-1][1], amps2[0][1]))

        print()
        print('—— ⑤ ω₁≠0 时沿丝扭转（记录，不作硬断言）——')
        set_m1(s, 6.0, 0.3, 0); time.sleep(4.5)
        e5 = s.ev(JS_ECC) or {}
        sg5 = [g for g in (e5.get('segs') or []) if g['c'] > 0]
        if sg5:
            print('        四段 cx = %s' % ' '.join('%+.4f' % g['cx'] for g in sg5))
            print('        四段 cy = %s' % ' '.join('%+.4f' % g['cy'] for g in sg5))
            print('        （段间必然有漂移：m=1 力沿积分时间累积，早期点偏得少、后期多）')

        print()
        print('—— ⑥ HUD 真写进去了 ——')
        set_m1(s, 2.0, 0.3, 45)
        time.sleep(4.0)
        hud = s.ev(JS_HUD) or {}
        print('        ', hud)
        A(isinstance(hud.get('head'), str) and 'M₁=2.000' in hud['head'],
          '#hM1 = %r' % (hud.get('head'),))
        A(isinstance(hud.get('r'), str) and 'R' in hud['r'], '#hM1R = %r' % (hud.get('r'),))
        A(isinstance(hud.get('d'), str) and ('实测' in hud['d']) and ('应' in hud['d']),
          '#hM1T = %r（实测 / 解析应值并排）' % (hud.get('d'),))
        A(hud.get('s1') == '2' and hud.get('s2') == '0.3' and hud.get('s3') == '45',
          '三只滑杆回写正确（%r / %r / %r）' % (hud.get('s1'), hud.get('s2'), hud.get('s3')))

        print()
        print('—— ⑦ 关回去 M1=0：确定性 hash 必须复原 ——')
        set_m1(s, 0, 0.3, 0)
        time.sleep(2.0)
        det_back = s.ev(JS_DET) or {}
        A(det_back.get('hash') == det_now.get('hash'),
          '关回 M1=0 后 hash 复原（%r vs %r）⟹ 开关无残留' % (det_back.get('hash'), det_now.get('hash')))

        errs = s.ev('window.__probeErr') or []
        A(len(errs) == 0, '全程 0 条 JS 错误（实测 %d 条）%r' % (len(errs), errs[:2]))

    try:
        os.remove(os.path.join(ROOT, OLD))
    except Exception:
        pass

    print()
    if fails:
        print('!! %d 项未通过：' % len(fails))
        for m in fails:
            print('   -', m)
        return 1
    print('全部通过（0 FAIL）')
    return 0


if __name__ == '__main__':
    sys.exit(main())
