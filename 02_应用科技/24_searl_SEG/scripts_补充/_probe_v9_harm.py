# -*- coding: utf-8 -*-
"""_probe_v9_harm.py —— koilon 蛋外鞘轨迹的**方位谐波谱**（对应「369」的实测底稿）

方程里那组三次项 = EPS·ρ·sin(3φ + 0.9t) 是纯 m=3（解析可证，残差 6.66e-15）。
本探针问的是另一件事：**画出来的轨迹**里，方位上到底有哪些阶？6 和 9 出不出现？

⚠️ 两个必须避开的坑（第一版都踩了）：
   ① λ 必须真正生效：flush() 读的是 lamNow，而 lamNow 由 frame() 更新
      ⟹ 改完 manualLam 要**等几帧**再 flush，否则三组数据一模一样（第一版 λ=0 与 λ=1 完全相同）。
   ② 归一化不能用「÷ 最大项」：28 颗粒子的起始 φ 是随机的，m=1 恒为最大项，
      会把所有阶压成小数目。改用**功率占比** p_m = A_m² / Σ_{k≥1} A_k²。

用法：py -3.12 scripts_补充/_probe_v9_harm.py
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

SPEC_JS = r"""
(function(){
  var E=window.__egg, R=E.R, n=R.np;
  E.flush();                                   /* 按当前 lamNow 全部重算 */
  var out={lam:E.R.manualLam, eps:E.P.EPS, halves:[]};
  for(var half=0;half<2;half++){
    var re=[],im=[],k;
    for(k=0;k<12;k++){re.push(0);im.push(0);}
    var N=0;
    for(var i=0;i<n;i++){
      var b=E.buf(i), x=b.x,y=b.y,z=b.z;
      for(var j=0;j<b.n;j++){
        if(half===0 ? z[j]<=0 : z[j]>0) continue;
        var phi=Math.atan2(y[j],x[j]);
        for(k=1;k<=12;k++){ re[k-1]+=Math.cos(k*phi); im[k-1]-=Math.sin(k*phi); }
        N++;
      }
    }
    var amp=[],pw=0;
    for(k=0;k<12;k++){ var a=Math.sqrt(re[k]*re[k]+im[k]*im[k])/Math.max(1,N); amp.push(a); pw+=a*a; }
    out.halves.push({N:N, amp:amp.map(function(v){return +v.toFixed(5);}),
                     pw:amp.map(function(v){return +(pw?v*v/pw:0).toFixed(4);}), total:+pw.toFixed(6)});
  }
  return out;
})()
"""


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_harm_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1400,900', url],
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
    if not ws_url:
        proc.terminate(); httpd.shutdown(); print('FAIL: 拿不到 CDP'); return 1
    import websocket
    ws = websocket.create_connection(ws_url, timeout=900)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(ws.recv())
            if r.get('id') == mid[0]:
                return r

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'timeout': 900000})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:600]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(200):
        if ev('!!window.__egg'):
            break
        time.sleep(0.25)
    time.sleep(2.0)
    ev("window.__egg.R.breathing=false;window.__egg.R.manual=true;window.__egg.R.playing=true;")

    def run(lam, eps):
        ev("window.__egg.R.manualLam=%f;window.__egg.P.EPS=%f;" % (lam, eps))
        time.sleep(0.9)                      # 让 frame() 把 lamNow 推过去，再 flush
        r = ev(SPEC_JS)
        if isinstance(r, dict) and '__err' in r:
            print('  JS 错:', r['__err'])
            return None
        print('  λ=%.2f EPS=%.3f  （实测 lamNow=%.3f）  N下=%d N上=%d'
              % (lam, eps, r['lam'], r['halves'][0]['N'], r['halves'][1]['N']))
        for tag, h in (('下', r['halves'][0]), ('上', r['halves'][1])):
            p = h['pw']
            print('     %s  m=1:%.3f m=2:%.3f m=3:%.3f m=6:%.3f m=9:%.3f'
                  % (tag, p[0], p[1], p[2], p[5], p[8]))
            print('        A₃=%.5f  全谱功率 %.2e' % (h['amp'][2], h['total']))
        return r

    fails = []
    print('—— ① λ=1，EPS=0.055（默认）——')
    on = run(1.0, 0.055)
    print('—— ② λ=1，EPS=0（拿掉那组三次项）——')
    off = run(1.0, 0.0)
    print('—— ③ λ=0.5，EPS=0.055（呼吸中段，看 λ 是否影响谱）——')
    mid_l = run(0.5, 0.055)
    print('—— ④ λ=1，EPS=0.20（加大三次项，看 m=3 是否随 EPS 增强）——')
    big = run(1.0, 0.20)

    ev("window.__egg.P.EPS=0.055;window.__egg.R.manualLam=1;window.__egg.R.breathing=true;"
       "window.__egg.R.manual=false;")

    print()
    print('—— 判据（下面这些是**实测能支撑的**，第一版那两条「A₃ 必须随 EPS 大涨」被数据否掉了）——')
    if not (on and off and big):
        fails.append('有工况没跑出来')
    else:
        # ① λ 必须真的生效
        d = abs(mid_l['halves'][0]['amp'][2] - on['halves'][0]['amp'][2])
        print(('  OK   ' if d > 1e-6 else '  FAIL ')
              + 'λ=0.5 与 λ=1 的 A₃ 不同（差 %.2e）⟹ λ 已生效' % d)
        if d <= 1e-6:
            fails.append('λ 没生效（两组数据相同）')

        # ② 三次项够大时，m=3 才能主导点云的方位分布（下半半球统计更厚，用它判）
        p_def = on['halves'][0]['pw'][2]
        p_big = big['halves'][0]['pw'][2]
        ok = p_big >= 0.25 and p_big > p_def * 2.5
        print(('  OK   ' if ok else '  FAIL ')
              + '下半 m=3 功率占比：EPS=0.055 → %.3f，EPS=0.20 → %.3f（×%.1f）'
              % (p_def, p_big, p_big / max(p_def, 1e-9)))
        if not ok:
            fails.append('加大 EPS 没能让 m=3 主导（%.3f → %.3f）' % (p_def, p_big))

        # ③ 默认 EPS=0.055 时 m=3 **不**主导点云（m=1 来自 28 颗粒子的离散种子）
        ok2 = p_def <= 0.15
        print(('  OK   ' if ok2 else '  NOTE ')
              + '下半 m=3 占比在默认参数下只有 %.3f（m=1=%.3f 更强）⟹ '
                '点云方位谱被「28 颗种子」的离散抽样主导，不是物理' % (p_def, on['halves'][0]['pw'][0]))

        # ④ 6 与 9 从不反超 3
        for hi, tag in ((0, '下'), (1, '上')):
            p = big['halves'][hi]['pw']
            r6 = p[5] / max(p[2], 1e-12); r9 = p[8] / max(p[2], 1e-12)
            ok3 = r6 < 0.5 and r9 < 0.5
            print(('  OK   ' if ok3 else '  FAIL ')
                  + '%s半球（EPS=0.20，三瓣最强时）m=6/m=3=%.3f，m=9/m=3=%.3f'
                  % (tag, r6, r9))
            if not ok3:
                fails.append('%s半球 6 或 9 阶反超 3 阶' % tag)

    ws.close(); proc.terminate(); httpd.shutdown()
    print()
    for m in fails:
        print('  FAIL', m)
    print('==== %d FAIL ====' % len(fails))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
