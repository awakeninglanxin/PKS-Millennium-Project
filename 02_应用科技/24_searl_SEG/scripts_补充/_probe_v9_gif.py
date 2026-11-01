# -*- coding: utf-8 -*-
"""_probe_v9_gif.py —— 蛋外鞘「导出 GIF」功能验证

两级验证：
  ① 单元：用假帧调 window.__eggGif.build()，把字节 b64 传回，**用 PIL 真解码**
     —— 检查 GIF89a 魔数、尺寸、帧数、每帧延时、像素非空。LZW 写错 PIL 会直接抛错。
  ② 端到端：真调 gifStart()，等一个呼吸周期，取 window.__lastGif 的体积与帧数，
     并断言 < 5 MB。

用法：py -3.12 scripts_补充/_probe_v9_gif.py
"""
import base64
import functools
import http.server
import io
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
# 默认「上下等密」是开的；探针要拿未被接管的 Ω₀，必须显式关掉（页面读 ?symlock=0）
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

UNIT = r"""
(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var G=window.__eggGif;
  if(!G) return {fatal:'__eggGif 未就绪'};
  var GW=64,GH=48,NF=3,i,j,p,frames=[];
  for(i=0;i<NF;i++){
    var f=new Uint8Array(GW*GH);
    for(j=0;j<GH;j++)for(p=0;p<GW;p++){
      var v=(p*(i+1)+j*2)%256;
      f[j*GW+p]=((p+i*20)<GW/3)?1:(v>>4);   /* 左三分之一纯色块 + 右侧渐变 */
    }
    frames.push(f);
  }
  var dly=[10,20,30];
  var bytes=G.build(frames,GW,GH,dly);
  var s='',CH=8192;
  for(i=0;i<bytes.length;i+=CH){
    s+=String.fromCharCode.apply(null,bytes.subarray(i,Math.min(i+CH,bytes.length)));
  }
  out.info['单元 GIF 体积']=bytes.length;
  out.info['头 6 字节']=String.fromCharCode(bytes[0],bytes[1],bytes[2],bytes[3],bytes[4],bytes[5]);
  return {ok:out.ok,bad:out.bad,info:out.info,b64:btoa(s),
          gw:GW,gh:GH,nf:NF};
})()
"""

E2E_START = r"""
(function(){
  if(!window.__eggGif) return 'no-api';
  window.__lastGif=null;
  window.__eggGif.start();
  return window.__eggGif.state()?'started':'no-state';
})()
"""

E2E_POLL = r"""
(function(){
  var s=window.__eggGif.state();
  return {rec:!!s, frames:s?s.frames.length:0, gif:window.__lastGif?window.__lastGif.length:0};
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
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_gif_%d' % cdp)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1400,900',
                             'http://127.0.0.1:%d/%s' % (port, PAGE)],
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
    ws = websocket.create_connection(ws_url, timeout=600)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(ws.recv())
            if r.get('id') == mid[0]:
                return r

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'timeout': 600000})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:800]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    ok = False
    for _ in range(200):
        if ev('!!window.__egg && !!window.__eggGif'):
            ok = True; break
        time.sleep(0.25)
    if not ok:
        ws.close(); proc.terminate(); httpd.shutdown()
        print('FAIL: 40s 内 __egg/__eggGif 未就绪'); return 1
    time.sleep(1.5)

    fails = []
    print('—— ① 单元：JS 编码 → PIL 解码 ——')
    u = ev(UNIT)
    if not u or u.get('__err') or u.get('fatal'):
        print('  JS 异常:', u)
        ws.close(); proc.terminate(); httpd.shutdown(); return 1
    print('  体积 %s B  头 %r' % (u['info']['单元 GIF 体积'], u['info']['头 6 字节']))
    raw = base64.b64decode(u['b64'])
    _dump = os.path.join(os.environ.get('TEMP', 'C:/tmp'), 'unit.gif')
    open(_dump, 'wb').write(raw)
    print('  已存 %s (%d B)' % (_dump, len(raw)))
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(raw))
        n = getattr(im, 'n_frames', 1)
        print('  PIL: %s %s  帧数=%d' % (im.format, im.size, n))
        import numpy as np
        im.seek(0)
        a0 = np.array(im.convert('RGB'))
        nz = int((a0.sum(axis=2) > 12).sum())
        print('  第 0 帧非黑像素 = %d / %d' % (nz, a0.shape[0] * a0.shape[1]))
        durs = []
        for k in range(n):
            im.seek(k)
            durs.append(im.info.get('duration'))
        print('  各帧延时(ms) =', durs)
        assert raw[:6] == b'GIF89a', '魔数不对'
        assert im.size == (u['gw'], u['gh']), '尺寸不对 %s' % (im.size,)
        assert n == u['nf'], '帧数不对 %d != %d' % (n, u['nf'])
        assert nz > 100, '首帧几乎全黑（%d 个非黑像素）⟹ LZW/索引映射有问题' % nz
        assert abs((durs[0] or 0) - 100) <= 20, '首帧延时不对 %s' % durs[0]
        print('  OK   单元 GIF 可被 PIL 完整解码：%d 帧，尺寸 %s，首帧 %d 个非黑像素' % (n, im.size, nz))
    except Exception as e:
        fails.append('单元解码失败: %s' % e)
        print('  FAIL', e)

    print()
    print('—— ② 端到端：真跑一个呼吸周期 ——')
    st = ev('window.__egg.R.tb')
    print('  呼吸周期 T =', st, 's')
    r = ev(E2E_START)
    print('  启动:', r)
    t0 = time.time()
    got = None
    while time.time() - t0 < 90:
        s = ev(E2E_POLL)
        if isinstance(s, dict):
            if not s['rec'] and s['gif']:
                got = s; break
            if s['frames']:
                print('    …已录 %d 帧' % s['frames'], flush=True)
        time.sleep(2.0)
    if got:
        mb = got['gif'] / 1048576.0
        print('  完成：%d 帧，%.2f MB' % (got['frames'], mb))
        if mb > 5.0:
            fails.append('端到端 GIF %.2f MB 超过 5 MB' % mb)
        else:
            print('  OK   端到端 GIF %.2f MB ≤ 5 MB（%d 帧）' % (mb, got['frames']))
    else:
        fails.append('90s 内没产出 GIF')
        print('  FAIL 超时')

    ws.close(); proc.terminate(); httpd.shutdown()
    print()
    for m in fails:
        print('  FAIL', m)
    print('==== %d FAIL ====' % len(fails))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
