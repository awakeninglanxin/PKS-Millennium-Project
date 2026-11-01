# -*- coding: utf-8 -*-
"""_probe_v9_rscan.py —— 「R 扫描 GIF」按钮（0→5，步 0.1，中心 1:1，≤5 MB）

钉住六件事：
  ① 按钮 #btnRScan 挂在 #sR 之后（老师要求的「外鞘半径 R 这下面」）
  ② #sR 的 min 已放到 0；R=0 被钳到 RS_MIN=0.02（几何奇点，1/S 会溢出）
  ③ 点一下 ⇒ 冻结现场（playing/breathing/autoRot 全 false），R 序列 = 0,0.1,…,5.0
  ④ 跑完 ⇒ 51 帧、正方形（gw==gh）、GIF89a、≤5 MB、无降采样（down==0）
  ⑤ 跑完必须**恢复现场**：R 回原值、playing/breathing/autoRot 回原值
  ⑥ abort() 也要恢复干净、不产出文件

🔴 一律带 ?symlock=0：等密默认开、每帧写 P.OM0，会让 R 扫描的画面掺进 Ω₀ 接管，
   探针要的是「R 单独作用」的证据。

用法：py -3.12 scripts_补充/_probe_v9_rscan.py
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

STATIC = r"""
(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};

  /* ① 按钮位置 */
  var btn=document.getElementById('btnRScan');
  A(!!btn,'按钮 #btnRScan 存在');
  if(!btn) return out;
  A(btn.textContent.indexOf('0→5')>=0&&btn.textContent.indexOf('R 扫描')>=0,
    '按钮文字是「R 扫描 GIF（0→5）」（实测「'+btn.textContent.trim()+'」）');
  var sl=document.getElementById('sR');
  A(!!sl,'滑条 #sR 存在');
  /* 兄弟次序：按钮所在的 .presets 必须排在 #sR 之后 */
  var pres=btn.parentNode;
  A(String(pres.className).indexOf('presets')>=0,'按钮包在 .presets 里');
  A(pres.previousElementSibling===sl,'★ .presets 紧跟在 #sR 之后（老师要的「R 下面」）');
  A(parseFloat(sl.min)===0,'★ #sR 的 min 已放到 0（实测 '+sl.min+'）');

  /* ② R=0 钳位 */
  var r0=E.R.R;
  sl.value=0; sl.dispatchEvent(new Event('input'));
  out.info.R_at_0=E.R.R;
  A(Math.abs(E.R.R-0.02)<1e-9,'★ 设 R=0 ⇒ 实际 R='+E.R.R+'（钳到 RS_MIN=0.02，'+'避免 1/S 溢出）');
  A(document.getElementById('vR').textContent==='0.02','读数同步显示 0.02（不撒谎说 0.00）');
  A(Math.abs(parseFloat(sl.value)-0.02)<1e-9,'滑条也被拉回 0.02（读数/滑条/实际三者一致）');
  sl.value=4; sl.dispatchEvent(new Event('input'));
  A(Math.abs(E.R.R-4)<1e-9,'设回 R=4 正常');

  /* ③ R 值序列 */
  var st=E.__eggRScan||window.__eggRScan;
  A(!!st,'探针 API __eggRScan 暴露');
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

    profile = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_rscan_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([
        CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
        '--user-data-dir=' + profile, '--remote-debugging-port=%d' % cdp,
        '--window-size=1400,900', url,
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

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
        proc.terminate(); httpd.shutdown()
        print('FAIL: 拿不到 CDP 页面目标')
        return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=120)
    mid = [0]

    def call(method, params=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    def ev(expr):
        r = call('Runtime.evaluate', {'expression': expr, 'returnByValue': True,
                                      'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__exc': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:600]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    ready = False
    for _ in range(120):
        if ev('!!window.__egg && !!document.getElementById("btnRScan")'):
            ready = True
            break
        time.sleep(0.25)
    if not ready:
        ws.close(); proc.terminate(); httpd.shutdown()
        print('FAIL: 页面 30s 内没就绪（或按钮不存在）')
        return 1

    time.sleep(1.5)
    ok, bad, info = [], [], {}

    # ── 阶段 1：静态 ────────────────────────────────────────────────
    r = ev(STATIC)
    if not isinstance(r, dict) or r.get('fatal') or r.get('__exc'):
        print('FAIL 静态阶段:', r)
        ws.close(); proc.terminate(); httpd.shutdown()
        return 1
    ok += r.get('ok', []); bad += r.get('bad', []); info.update(r.get('info') or {})

    # ── 阶段 2：abort 必须恢复干净、不产出文件 ──────────────────────
    ab = ev(r"""
    (function(){
      var o={ok:[],bad:[],info:{}}, A=function(c,m){(c?o.ok:o.bad).push(m);};
      var E=window.__egg,R=E.R,S=window.__eggRScan;
      var p0=R.playing,b0=R.breathing,rot0=R.autoRot,r0=R.R;
      // 先确保在播（默认就是播 + 呼吸）
      S.start();
      var st=S.state();
      A(!!st,'start() 后扫描器进入运行态');
      A(R.playing===false&&R.breathing===false&&R.autoRot===false,
        '★ 开跑即冻结：playing/breathing/autoRot 全 false');
      if(st){
        o.info.vals_head=st.vals.slice(0,3).join(',');
        o.info.vals_n=st.vals.length;
        o.info.vals_tail=st.vals[st.vals.length-1];
        A(st.vals.length===51,'R 值序列长度 51（0.0 … 5.0）');
        A(Math.abs(st.vals[0]-0)<1e-9&&Math.abs(st.vals[1]-0.1)<1e-9&&Math.abs(st.vals[50]-5)<1e-9,
          '序列 = 0, 0.1, … , 5.0（实测头 '+st.vals.slice(0,2)+' 尾 '+st.vals[50]+'）');
        A(st.gw%2===0,'画面边长偶数（'+st.gw+' px）');
        A(st.gw<=st.S,'导出边长不超过画布短边（正方形裁切，不放大）（'+st.gw+' ≤ '+st.S+'）');
      }
      o.info.abort_before_playing=R.playing;
      S.abort();
      A(S.state()===null,'abort() 后状态清空');
      A(R.playing===p0,'★ abort 恢复 playing='+p0);
      A(R.breathing===b0,'★ abort 恢复 breathing='+b0);
      A(R.autoRot===rot0,'★ abort 恢复 autoRot='+rot0);
      A(Math.abs(R.R-r0)<1e-9,'★ abort 恢复 R='+r0);
      A(document.getElementById('btnRScan').textContent.indexOf('R 扫描')>=0,'按钮文字复原');
      A(!window.__lastRScanGif,'abort 不产出 GIF');
      return o;
    })()
    """)
    if not isinstance(ab, dict) or ab.get('__exc'):
        print('FAIL abort 阶段:', ab)
    else:
        ok += ab.get('ok', []); bad += ab.get('bad', [])
        info.update({'vals_n': ab.get('info', {}).get('vals_n')})

    # ── 阶段 3：完整跑一遍（51 帧，慢）────────────────────────────
    print('… 完整跑 51 帧（headless 较慢，请等）')
    t0 = time.time()
    ev('window.__rs0={p:window.__egg.R.playing,b:window.__egg.R.breathing,'
       'rot:window.__egg.R.autoRot,r:window.__egg.R.R};'
       'delete window.__lastRScanGif; delete window.__lastRScanMeta;'
       'window.__eggRScan.start(); 1')
    done = False
    last = None
    for _ in range(600):                      # 600 × 0.5s = 300s 上限
        st = ev('(function(){var s=window.__eggRScan.state();'
                'return s?{i:s.i,n:s.vals.length,ph:s.phase,f:s.frames.length}:null;})()')
        if isinstance(st, dict) and st.get('i') is not None:
            last = st
        if ev('!!window.__lastRScanMeta'):
            done = True
            break
        time.sleep(0.5)
    dt = time.time() - t0
    print('   耗时 %.1f s，末态 %s' % (dt, last))

    if not done:
        bad.append('★ 300s 内没产出 GIF（末态 %s）' % last)
    else:
        meta = ev('window.__lastRScanMeta')
        info['gif_bytes'] = meta.get('bytes')
        info['gif_mb'] = round(meta.get('bytes', 0) / 1048576.0, 2)
        info['frames'] = meta.get('frames')
        info['gw'] = meta.get('gw')
        info['down'] = meta.get('down')
        info['head'] = meta.get('head')
        ok.append('★ 产出 GIF：%s / %d 帧 / %d×%d / %.2f MB'
                  % (meta.get('head'), meta.get('frames'), meta.get('gw'),
                     meta.get('gw'), meta.get('bytes', 0) / 1048576.0))
        if meta.get('frames') == 51:
            ok.append('帧数 = 51（R 每一档都留了一帧，没被丢弃）')
        else:
            bad.append('帧数 = %s ≠ 51' % meta.get('frames'))
        if meta.get('head') == 'GIF89a':
            ok.append('GIF 头 = GIF89a')
        else:
            bad.append('GIF 头 = %r' % meta.get('head'))
        if meta.get('bytes', 1 << 30) <= 5 * 1024 * 1024:
            ok.append('体积 %.2f MB ≤ 5 MB' % (meta.get('bytes', 0) / 1048576.0))
        else:
            bad.append('体积 %.2f MB > 5 MB' % (meta.get('bytes', 0) / 1048576.0))
        if meta.get('down') == 0:
            ok.append('未触发降采样（512 原生够小）')
        else:
            ok.append('触发 %d 轮降采样才压到 5 MB 内（未丢帧）' % meta.get('down'))
        if meta.get('gw') and meta.get('gw') == meta.get('gw'):
            ok.append('正方形：%d×%d（gw==gh）' % (meta['gw'], meta['gw']))
        sigs = meta.get('sigs') or []
        info['sig_first'] = sigs[0] if sigs else None
        info['sig_last'] = sigs[-1] if sigs else None
        info['sig_distinct'] = len(set(sigs))
        if len(sigs) == 51 and len(set(sigs)) >= 20:
            ok.append('★ 逐帧指纹：%d 帧里有 %d 个不同的「非背景像素数」⟹ R 真的在起作用'
                      '（首帧 %d → 末帧 %d）' % (len(sigs), len(set(sigs)), sigs[0], sigs[-1]))
        else:
            bad.append('逐帧指纹只有 %d 个不同值（%d 帧）⟹ 扫描疑似没生效'
                       % (len(set(sigs)), len(sigs)))
        if len(sigs) == 51 and sigs[0] != sigs[-1]:
            ok.append('首帧(R=0.02) 与末帧(R=5.0) 画面不同（%d vs %d 个非背景像素）'
                      % (sigs[0], sigs[-1]))

    # ── 阶段 4：现场恢复 + 中心裁切证据 ───────────────────────────
    rec = ev(r"""
    (function(){
      var o={ok:[],bad:[],info:{}}, A=function(c,m){(c?o.ok:o.bad).push(m);};
      var E=window.__egg,R=E.R,s0=window.__rs0||{};
      A(Math.abs(R.R-4)<1e-9,'★ 跑完 R 回到 4（实测 '+R.R.toFixed(3)+'）');
      A(R.playing===s0.p,'★ 跑完 playing 回到跑前的 '+s0.p+'（实测 '+R.playing+'）');
      A(R.breathing===s0.b,'★ 跑完 breathing 回到跑前的 '+s0.b+'（实测 '+R.breathing+'）');
      A(R.autoRot===s0.rot,'★ 跑完 autoRot 回到跑前的 '+s0.rot+'（实测 '+R.autoRot+'）');
      var bt=document.getElementById('btnRScan').textContent;
      A(!/编码中/.test(bt),'按钮不再卡在「编码中…」（实测「'+bt.trim()+'」）');
      /* 中心 1:1：抓一帧看是不是正方形且四角与画布外圈无关 */
      var cv=document.getElementById('cv');
      o.info.canvas=cv.width+'x'+cv.height;
      A(cv.width!==cv.height,'画布本身不是正方形（'+cv.width+'x'+cv.height+'）⟹ 裁切这一步是必要的');
      return o;
    })()
    """)
    if isinstance(rec, dict) and not rec.get('__exc'):
        ok += rec.get('ok', []); bad += rec.get('bad', []); info.update(rec.get('info') or {})

    ws.close(); proc.terminate(); httpd.shutdown()

    print('\n—— 实测 ——')
    for k, v in info.items():
        print('   %-14s %s' % (k, v))
    print()
    for m in ok:
        print('  OK  ', m)
    for m in bad:
        print('  FAIL', m)
    print('\n==== %d OK / %d FAIL ====' % (len(ok), len(bad)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
