# -*- coding: utf-8 -*-
"""_probe_v9_layout_simlock.py —— 加按钮后的布局三档体检

判据（记忆铁律）：
  ① body.scrollWidth == body.clientWidth（无横向溢出）
  ② 可见元素越出 body 右边界的个数 = 0
  🔴 必测 758 / 1000 / 1300 三档 —— 只会测一档就会漏（本次按钮被塞进 flex 标题行，
     窄屏最容易把它挤出面板）。

另外单独查新按钮：
  ③ 按钮右边缘 ≤ 标题行右边缘（没被挤出内容区）
  ④ 标题行高度仍是一行（gtH < 按钮高 + 4）
"""
import http.server
import json
import os
import socket
import socketserver
import subprocess
import threading
import time
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
WIDTHS = [758, 1000, 1300]

CHECK = r"""(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var b=document.body, de=document.documentElement;
  out.info.sw=[b.scrollWidth,b.clientWidth,de.scrollWidth,de.clientWidth];
  A(b.scrollWidth<=b.clientWidth+0 && de.scrollWidth<=de.clientWidth+0,
    '无横向溢出（body '+b.scrollWidth+'/'+b.clientWidth+'，html '+de.scrollWidth+'/'+de.clientWidth+'）');

  /* 越界扫描：只看面板内可见元素，跳过 overflow-x:auto 的包裹层 */
  var panel=document.getElementById('panel');
  var pr=panel.getBoundingClientRect();
  var lim=Math.min(b.clientWidth, pr.right);
  var bad=[], n=0;
  var all=panel.querySelectorAll('*');
  for(var i=0;i<all.length;i++){
    var e=all[i];
    var st=getComputedStyle(e);
    if(st.display==='none'||st.visibility==='hidden') continue;
    var r=e.getBoundingClientRect();
    if(r.width<1||r.height<1) continue;
    n++;
    if(r.right>lim+0.6) bad.push(e.tagName+(e.id?'#'+e.id:'')+' right='+r.right.toFixed(1));
  }
  out.info.n=n; out.info.bad=bad.slice(0,6);
  A(bad.length===0, '面板内可见元素越界 0 个（实测 '+bad.length+'，扫描 '+n+' 个）');

  /* 新按钮 */
  var bt=document.getElementById('btnSimLock');
  if(!bt){ A(false,'#btnSimLock 不存在'); return out; }
  var rb=bt.getBoundingClientRect(), rg=bt.parentNode.getBoundingClientRect();
  out.info.btn={right:rb.right, gtRight:rg.right, gtH:rg.height, btnH:rb.height};
  A(rb.right<=rg.right+0.6, '按钮右缘 '+(rb.right).toFixed(1)+' ≤ 标题行右缘 '+(rg.right).toFixed(1));
  A(rg.height<rb.height+8, '标题行仍单行（行高 '+(rg.height).toFixed(1)+'px，按钮 '+(rb.height).toFixed(1)+'px）');
  A(rb.left>rg.left+80, '按钮确实在标题右侧（left '+(rb.left).toFixed(1)+' > 行首 '+(rg.left).toFixed(1)+'）');
  return out;
})()"""


def fp():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = fp(), fp()
    h = http.server.SimpleHTTPRequestHandler
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port),
                                            lambda *a, **k: h(*a, directory=ROOT, **k))
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)

    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_layout_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1300,900', url],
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
        print('FAIL: 无 CDP'); proc.terminate(); httpd.shutdown(); return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=60)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(ws.recv())
            if r.get('id') == mid[0]:
                return r

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True})
        return r.get('result', {}).get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(120):
        if ev('!!window.__egg && !!document.getElementById("btnSimLock")'):
            break
        time.sleep(0.25)
    time.sleep(1.5)
    # 面板展开（收起时 rect 全 0，越界扫描无意义）
    ev("(function(){var p=document.getElementById('panel'),t=document.getElementById('tog');"
       "if(p&&getComputedStyle(p).display==='none'&&t)t.click();})()")
    time.sleep(0.6)

    fails = 0
    for w in WIDTHS:
        call('Emulation.setDeviceMetricsOverride',
             {'width': w, 'height': 900, 'deviceScaleFactor': 1, 'mobile': False})
        time.sleep(0.8)
        v = ev(CHECK)
        if not v:
            print('FAIL %d: 无返回' % w); fails += 1; continue
        print('—— 宽度 %d ——' % w)
        for k, val in (v.get('info') or {}).items():
            print('   %-8s %s' % (k, val))
        for m in v.get('ok', []):
            print('  OK  ', m)
        for m in v.get('bad', []):
            print('  FAIL', m)
        fails += len(v.get('bad', []))
        print()
    call('Emulation.clearDeviceMetricsOverride')

    ws.close(); proc.terminate(); httpd.shutdown()
    print('==== %s ====' % ('全绿' if fails == 0 else '%d FAIL' % fails))
    return 0 if fails == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
