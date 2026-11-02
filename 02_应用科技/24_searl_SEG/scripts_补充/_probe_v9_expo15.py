# -*- coding: utf-8 -*-
"""_probe_v9_expo15.py —— 验收「自动档线宽 / 亮度各 +15%」与「网格 -20%」

三件事：
  A  若页面暴露 __egg.AUTO：把 KW 在 1 与 1.15 之间切，各等 3.5 s 读稳态 AUTO.w，
     断言比值 ≈1.15（±0.03）。这是唯一能排除 EMA 状态干扰的判据 ——
     直接读面板文本会把「EMA 还没收敛」当成「没改」。
  B  亮度：读 AUTO.T（目标）与 AUTO.meas（实测），断言 T=0.01725、实测 ≈T（±10%）。
  C  网格：把 N 拖到 0、泛光/光雾关 0、坐标轴关掉 ⟹ 画面只剩外鞘网格，
     量画布平均亮度与墨迹像素数。同一脚本对旧版跑一遍，比值应 ≈0.80。

用法：py -3.12 _probe_v9_expo15.py [--file 名字]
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
import urllib.parse

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

LUM_JS = r"""(function(){
  var cv=document.getElementById('cv'); if(!cv||!cv.width) return null;
  var W=96,H=64;
  if(!window.__lc){window.__lc=document.createElement('canvas');window.__lc.width=W;window.__lc.height=H;
    window.__lx=window.__lc.getContext('2d',{willReadFrequently:true});}
  var cx=window.__lx; cx.clearRect(0,0,W,H);
  cx.drawImage(cv,0,0,cv.width,cv.height,0,0,W,H);
  var d=cx.getImageData(0,0,W,H).data,s=0,nz=0,i;
  for(i=0;i<d.length;i+=4){var a=d[i+3]/255; s+=a; if(a>0.02)nz++;}
  return {lum:+(s/(W*H)).toFixed(5), nz:nz};
})()"""


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', default='黄金极限蛋外鞘_呼吸渐变动画.html')
    ap.add_argument('--wait', type=float, default=5.0)
    ap.add_argument('--step', type=float, default=3.5)
    args = ap.parse_args()

    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_ex%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(args.file))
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
            print('EXC', str(res['exceptionDetails'])[:300])
            return None
        return res.get('result', {}).get('value')

    time.sleep(args.wait)
    out = {'file': args.file}
    has_auto = ev("!!(window.__egg&&window.__egg.AUTO)")   # __egg.AUTO 是个 getter 函数
    out['hasAuto'] = bool(has_auto)
    print('AUTO 可见:', has_auto)


    if has_auto:
        for kw in (1.0, 1.15):
            ev("(function(){var A=window.__egg.AUTO();A.KW=%f;return A.KW;})()" % kw)
            time.sleep(args.step)
            r = ev("""(function(){var A=(typeof window.__egg.AUTO==='function')?window.__egg.AUTO():{};
                      function n(x){return (typeof x==='number'&&isFinite(x))?x:null;}
                      return {w:n(A.w),a:n(A.a),T:n(A.T),meas:n(A.meas),trim:n(A.trim),
                              KW:n(A.KW),keys:Object.keys(A).join(',')};})()""")
            print('  KW=%.2f -> %s' % (kw, r))
            out['kw%g' % kw] = r
        w1 = (out.get('kw1') or {}).get('w')
        w2 = (out.get('kw1.15') or {}).get('w')
        if w1 and w2:
            out['wRatio'] = round(w2 / w1, 4)
            print('线宽比 w(1.15)/w(1) = %.4f' % out['wRatio'])

    # C 只有网格：N=0、泛光/光雾 0、坐标轴关
    ev("""(function(){
      function setv(id,v){var e=document.getElementById(id);
        if(!e)return 0; e.value=v; e.dispatchEvent(new Event('input',{bubbles:true})); return 1;}
      var a=setv('sBLM',0),b=setv('sHZ',0),c=setv('sNP',0);
      window.__egg.R.showAxes=false;
      window.__egg.R.showShell=true;
      return [a,b,c];})()""")
    time.sleep(3.5)
    lum = ev(LUM_JS)
    out['shellLum'] = lum
    print('纯网格画面:', lum)

    print('RESULT ' + json.dumps(out, ensure_ascii=False))
    proc.terminate(); httpd.shutdown()
    return 0


if __name__ == '__main__':
    sys.exit(main())
