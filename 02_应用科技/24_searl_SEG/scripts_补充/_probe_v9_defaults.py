# -*- coding: utf-8 -*-
"""_probe_v9_defaults.py —— 蛋外鞘动画「默认值」回归探针

钉住四件事（都是「页面一打开就该是这样」）：
  ① 外鞘半径 R 默认 4：滑块 value / 标签文字 / R.R / P.R 四处一致
  ② 三个可选档默认全关：镜像反向、轨迹种子、自由内落；LMOD=0、KDD=1（场档）
  ③ 默认下粒子种子是有限数（R 若早于 bind 读取会变 NaN，这里直接抓）
  ④ R 改 6 再改回 4，P.R 与几何跟着变、且回得来

用法：py -3.12 scripts_补充/_probe_v9_defaults.py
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
# 默认「上下等密」是开的；探针要拿未被接管的 Ω₀，必须显式关掉（页面读 ?symlock=0）
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

PROBE = r"""
(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var R=E.R, P=E.P;

  /* ① R 默认 4 */
  var sl=document.getElementById('sR'), lb=document.getElementById('vR');
  out.info={slider:sl?sl.value:null, label:lb?lb.textContent:null,
            R_R:R.R, P_R:P.R};
  A(sl && parseFloat(sl.value)===4, '滑块 sR 默认 4（实测 '+ (sl?sl.value:'?') +'）');
  A(lb && /^4\.00$/.test(lb.textContent.trim()), '标签显示 4.00（实测 '+(lb?lb.textContent.trim():'?')+'）');
  A(R.R===4, '状态量 R.R 默认 4（显式默认，不靠滑块 HTML）实测 '+R.R);
  A(P.R===4, '生效参数 P.R 默认 4，实测 '+P.R);

  /* ② 三个可选档默认关 */
  A(E.mirrorOn()===false, '镜像反向默认关');
  A(E.P.MIRROR===undefined || E.P.MIRROR===1, 'P.MIRROR 默认未翻（' + E.P.MIRROR + '）');
  A(E.seedOrbOn()===false, '轨迹种子默认「普通流线」');
  /* 2026-11-01 起**需求反转**：老师要求「自由内落档（L 守恒）开」作为网页默认设置。
     所以这里断言的是「默认开」，与旧版相反 —— 不是页面回退。 */
  A(E.angmOn()===true, '自由内落档默认开（2026-11-01 起）');
  A(P.LMOD===1, 'LMOD 默认 1（走 L 守恒环向）实测 '+P.LMOD);
  A((document.getElementById('btnAngM')||{}).className.indexOf('on')>=0,
    '按钮「自由内落档（L 守恒） 开」带 on 高亮');
  A(getComputedStyle(document.getElementById('rowRhoS')).display!=='none',
    'ρs 软芯半径那一行默认可见');
  A(P.KDD===1 && P.KRR===0, '差动档 KDD=1 / KRR=0 实测 '+P.KDD+' / '+P.KRR);
  A(document.getElementById('btnMirror'), '面板里已有「镜像反向」按钮');

  /* ③ 种子有限 */
  var bad=0, i, st;
  for(i=0;i<R.np;i++){
    st=E.seed(i);
    if(!isFinite(st[0])||!isFinite(st[1])||!isFinite(st[2])) bad++;
  }
  out.info.nanSeeds=bad; out.info.np=R.np;
  A(bad===0, '全部 '+R.np+' 个粒子种子都是有限数（无 NaN）');
  A(Math.abs(R.np-28)<1e-9, '粒子数默认 28，实测 '+R.np);

  /* ④ R 改 6 再改回 4 */
  function setR(v){
    var s2=document.getElementById('sR');
    s2.value=v; s2.dispatchEvent(new Event('input'));
  }
  var r0=P.R;
  setR(6);
  var p6=P.R, j6=P.J;
  setR(4);
  out.info.rt={p6:p6, j6:j6, back:P.R};
  A(Math.abs(p6-6)<1e-9, '拖到 6 后 P.R = '+p6);
  A(Math.abs(p6/r0-6/4)<1e-9, '相似律：R 由 4→6 时 P.R 同步 ×1.5');
  A(Math.abs(P.R-4)<1e-9, '拖回 4 后 P.R = '+P.R);
  return out;
})()
"""


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def main():
    port = free_port()
    cdp = free_port()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)

    profile = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_def_%d' % cdp)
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
                        break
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
    ws = websocket.create_connection(ws_url, timeout=40)
    mid = [0]

    def call(method, params=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    call('Runtime.enable')
    ready = False
    for _ in range(120):
        r = call('Runtime.evaluate', {'expression': '!!window.__egg && !!document.getElementById("sR")',
                                      'returnByValue': True})
        if r.get('result', {}).get('result', {}).get('value'):
            ready = True
            break
        time.sleep(0.25)
    if not ready:
        ws.close(); proc.terminate(); httpd.shutdown()
        print('FAIL: 页面 30s 内没就绪')
        return 1

    time.sleep(1.2)
    r = call('Runtime.evaluate', {'expression': PROBE, 'returnByValue': True})
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        print('JS 异常:', json.dumps(res['exceptionDetails'], ensure_ascii=False)[:1200])
        ws.close(); proc.terminate(); httpd.shutdown()
        return 1
    val = res.get('result', {}).get('value')
    ws.close(); proc.terminate(); httpd.shutdown()

    if not val:
        print('FAIL: 探针无返回值')
        return 1
    if val.get('fatal'):
        print('FAIL:', val['fatal'])
        return 1

    print('—— 实测 ——')
    for k, v in (val.get('info') or {}).items():
        print('   %-10s %s' % (k, v))
    print()
    for m in val.get('ok', []):
        print('  OK  ', m)
    for m in val.get('bad', []):
        print('  FAIL', m)
    print()
    print('==== %d OK / %d FAIL ====' % (len(val.get('ok', [])), len(val.get('bad', []))))
    return 0 if not val.get('bad') else 1


if __name__ == '__main__':
    sys.exit(main())
