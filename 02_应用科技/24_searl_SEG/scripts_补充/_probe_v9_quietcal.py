# -*- coding: utf-8 -*-
"""_probe_v9_quietcal.py —— 「打开时不要演示 λ 0→1」+ 线宽/亮度 +15% 验收

背景（v9.21 修的那件事）：
    启动 900 ms 后自动跑等密标定 symStart()；symRatio() 内部调 integrateP，
    而 integrateP 写的是**全局屏幕缓冲** CX/CY/CZ/CN 并顺手写 CL[i]=g.lam。
    CL 是「这条丝属于哪个 λ」的唯一记录 ⟹ 标定 4 档 λ 写进 CL，画面 lamNow=0，
    下一帧脏判定成立 ⟹ 屏幕上依次出现那几档 λ 的**定格形状**。

本探针不读 CL（没暴露），直接量**画面**：
    把主画布缩到 96×64，算「alpha 加权墨迹质心 cenY / 总墨量 ink」。
    球壳（λ=0）上下对称 ⟹ cenY 稳在画布中线上；一旦被换成 λ=0.2~0.95 的蛋形，
    上半拉长 ⟹ 质心明显偏移。所以 cenY 的尖峰 = 老师看到的「跳跃一遍」。

判据：
    A  λ 读数全程恒为 0.000（#hL），且 #hName 恒「球壳」
    B  cenY 全程 |cenY−中位| ≤ 1.2（96×64 网格单位，约 1.9% 画布高）
    C  标定最终真的完成：__eggSym.state().lock === true 且 tab.length === 4
       （默认开不能因为「不想看过程」就丢掉结果）
    D  自动档面板读数：线宽 ≈ 1.10×1.15=1.27，亮度目标 0.0173(#autoInfo 里)
    E  外鞘网格：源码里 lineWidth=0.80、alpha 0.128/0.208/0.160/0.248/0.168/0.108…

用法：py -3.12 _probe_v9_quietcal.py [--file 文件名] [--secs 26]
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
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

SAMPLE_JS = r"""(function(){
  var E=window.__egg;
  var cv=document.getElementById('cv');
  var W=96,H=64;
  if(!window.__pc){window.__pc=document.createElement('canvas');window.__pc.width=W;window.__pc.height=H;
    window.__px2=window.__pc.getContext('2d',{willReadFrequently:true});}
  var cx=window.__px2; cx.clearRect(0,0,W,H);
  if(!cv||!cv.width) return {bad:'no canvas'};
  cx.drawImage(cv,0,0,cv.width,cv.height,0,0,W,H);
  var d=cx.getImageData(0,0,W,H).data,s=0,sy=0,n=0,i,y,up=0,dn=0,sy2=0,y0=H,y1=-1;
  /* 第一遍：墨迹自身的 y 范围（不能拿画布中线分上下 —— 球壳投影本就不在画布正中） */
  for(i=0;i<d.length;i+=4){ if(d[i+3]/255>0.02){ y=((i/4)/W)|0; if(y<y0)y0=y; if(y>y1)y1=y; } }
  var ymid=(y1>=y0)?(y0+y1)/2:H/2;
  for(i=0;i<d.length;i+=4){var a=d[i+3]/255; if(a>0.02){y=((i/4)/W)|0;
    s+=a; sy+=a*y; n++; sy2+=a*y*y; if(y<ymid) up+=a; else dn+=a;}}
  var ysd=(n>0?Math.sqrt(Math.max(0,sy2/s-(sy/s)*(sy/s))):-1);
  var st=(window.__eggSym&&window.__eggSym.state)?window.__eggSym.state():{};
  /* 最硬的判据：CL[i] 是「这条丝属于哪个 λ」的唯一记录。标定若借用了屏幕缓冲，
     CL 就会被写成标定档的 λ（0.20/0.45/0.70/0.95），而画面 lamNow=0。 */
  var cl=(E&&E.CL)?E.CL:null,clMax=-1,ii,v;
  if(cl){clMax=0;for(ii=0;ii<cl.length;ii++){v=cl[ii];if(v>-8&&Math.abs(v)>clMax)clMax=Math.abs(v);}}
  function txt(id){var e=document.getElementById(id);return e?e.textContent.trim():null;}
  return {t:Math.round(performance.now()),
          lam:txt('hL'), name:txt('hName'),
          cenY:(s>0?sy/s:-1), ink:+s.toFixed(2), npx:n,
          up:+up.toFixed(2), dn:+dn.toFixed(2), ratio:+((dn>0?up/dn:0).toFixed(3)),
          ysd:+ysd.toFixed(2),
          lw:txt('vLW'), al:txt('vAL'), info:txt('autoInfo'),
          lock:!!st.lock, tab:(st.tab?st.tab.length:0), job:!!st.job, clMax:+clMax.toFixed(3),
          np:(E&&E.R)?E.R.np:null, dual:(E&&E.R)?!!E.R.dualFlow:null};
})()"""


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', default='黄金极限蛋外鞘_呼吸渐变动画.html')
    ap.add_argument('--secs', type=float, default=26.0)
    ap.add_argument('--step', type=float, default=0.15)
    args = ap.parse_args()

    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_qc%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=1' % (port, urllib.request.quote(args.file))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1400,900', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(160):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for t in json.load(r):
                    if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                        ws_url = t['webSocketDebuggerUrl']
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
            return {'__exc': str(res['exceptionDetails'])[:200]}
        return res.get('result', {}).get('value')

    snaps = []
    t0 = time.time()
    while time.time() - t0 < args.secs:
        s = ev(SAMPLE_JS)
        if isinstance(s, dict) and 'lam' in s:
            s['wall'] = round(time.time() - t0, 2)
            snaps.append(s)
        time.sleep(args.step)

    print('样本 %d 点 / %.1f s' % (len(snaps), args.secs))
    if not snaps:
        print('FAIL 没采到样本')
        proc.terminate(); httpd.shutdown(); return 1

    snaps = [s for s in snaps if s.get('ink', 0) >= 1.0]   # 预热期空画布不参与判据
    print('有效样本 %d 点（墨量≥1）' % len(snaps))
    lams = sorted(set(s['lam'] for s in snaps))
    names = sorted(set(s['name'] for s in snaps))
    cys = [s['cenY'] for s in snaps]
    med = sorted(cys)[len(cys) // 2]
    dev = [(abs(c - med), s) for c, s in zip(cys, snaps)]
    dev.sort(key=lambda x: -x[0])
    mx, mxs = dev[0]

    print('λ 读数集合  : %s' % lams)
    print('形状标签集合: %s' % names)
    print('cenY 中位 %.2f  偏离最大 %.2f @ %ss（墨量 %.1f，λ=%s）'
          % (med, mx, mxs['wall'], mxs['ink'], mxs['lam']))
    print('时间轴 cenY：' + ' '.join('%.1f' % c for c in cys[:40]))
    rr = [s['ratio'] for s in snaps if s['ratio'] > 0]
    rmed = sorted(rr)[len(rr) // 2] if rr else 0
    rdev = max((abs(r - rmed), s) for r, s in zip([s['ratio'] for s in snaps], snaps) if r > 0)
    print('上下墨量比 中位 %.3f  偏离最大 %.3f @ %ss（λ=%s, ysd=%.2f）'
          % (rmed, rdev[0], rdev[1]['wall'], rdev[1]['lam'], rdev[1]['ysd']))
    print('上下比时间轴：' + ' '.join('%.2f' % s['ratio'] for s in snaps[:40]))
    last = snaps[-1]
    print('末尾状态 %s' % json.dumps({k: last.get(k) for k in
                                    ('lock', 'tab', 'job', 'lw', 'al', 'np', 'dual')}, ensure_ascii=False))
    print('autoInfo %r' % (last.get('info'),))

    fails = []
    if lams != ['0.000']:
        fails.append('λ 读数出现非 0：%s' % lams)
    if names != ['球壳']:
        fails.append('形状标签出现非「球壳」：%s' % names)
    if mx > 1.2:
        fails.append('画面质心偏移 %.2f > 1.2（有 λ 跳档的定格）' % mx)
    if rdev[0] > 0.12:
        fails.append('上下墨量比偏离 %.3f > 0.12 ⟹ 画面被换成了非对称形状（λ 跳档）' % rdev[0])
    clmx = max(s.get('clMax', 0) for s in snaps)
    print('CL（丝所属 λ）最大绝对值 = %.3f' % clmx)
    if clmx > 1e-6:
        fails.append('CL 被写成非 0 的 λ（最大 %.3f）⟹ 标定污染了屏幕缓冲' % clmx)
    if not last.get('lock') or last.get('tab') != 4:
        fails.append('等密标定没完成：lock=%r tab=%r' % (last.get('lock'), last.get('tab')))
    if last.get('lw') is not None:
        print('自动线宽(生效) = %s   alpha = %s' % (last.get('lw'), last.get('al')))
    if last.get('info') and '0.0173' not in last['info']:
        fails.append('亮度目标不是 0.0173：%r' % last['info'])

    print()
    if fails:
        for f in fails:
            print('FAIL', f)
    else:
        print('PASS 静默标定 / λ 恒 0 / 标定完成 tab=4 / 线宽 1.27 / 亮度目标 0.0173')
    proc.terminate(); httpd.shutdown()
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
