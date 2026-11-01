# -*- coding: utf-8 -*-
"""_probe_v9_simlock.py —— 「相似律锁定」标题行按钮 + 三入口一致性

钉住五件事：
  ① 按钮 #btnSimLock 挂在「外鞘尺度」标题行里，文字/高亮与 R.simLock 一致
  ② R=4 时 simS()=1（两种模式等价，s=1）
  ③ R=8 ⇒ s=2：J×2、Ω₀×2^1.5、RC/RJ×2、EPSA×4（万能公式逐项）
  ④ 按钮关掉 ⇒ 不再缩放（绝对物理语义：涡旋芯 RJ 不跟着放大），勾选框同步松开
  ⑤ 三条入口（按钮 / #ckSim 勾选框 / __egg.setSimLock）行为完全一致

🔴 一律带 ?symlock=0：等密默认开会每帧写 P.OM0，把 ③④ 的 Ω₀ 断言全搅乱。
   本节不复用 defaults 探针的断言，只借它的 CDP 骨架。

用法：py -3.12 scripts_补充/_probe_v9_simlock.py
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

PROBE = r"""
(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var R=E.R, P=E.P;
  function setR(v){var s=document.getElementById('sR'); s.value=v; s.dispatchEvent(new Event('input'));}

  var btn=document.getElementById('btnSimLock'), ck=document.getElementById('ckSim');

  /* ① 按钮存在，且就在「外鞘尺度」标题行里 */
  A(!!btn, '标题行按钮 #btnSimLock 存在');
  if(!btn) return out;
  var gt=btn.parentNode;
  A(gt && String(gt.className).indexOf('gt')>=0, '按钮挂在 class="gt" 的标题行内');
  A(/外鞘尺度/.test(gt?gt.textContent:''), '同一行文字仍是「外鞘尺度…」');
  A(btn.textContent.indexOf('相似律锁定')>=0, '按钮文字含「相似律锁定」（实测「'+btn.textContent.trim()+'」）');

  /* ② 默认：开，且与勾选框一致；R=4 ⇒ s=1 */
  A(R.simLock===true, 'simLock 默认 true');
  A(!!ck && ck.checked===true, '勾选框 #ckSim 默认勾上');
  A(/开/.test(btn.textContent), '按钮显示「开」');
  A(String(btn.className).indexOf('on')>=0, '按钮带 on 高亮');
  A(Math.abs(E.simS()-1)<1e-12, 'R=4 时 simS()=1（实测 '+E.simS()+'）');

  /* ③ R=8 ⇒ s=2，万能公式逐项 */
  var j0=R.J, om0=R.OM0, rc0=R.RC, rj0=R.RJ;
  setR(8);
  var s=E.simS();
  out.info.s_at_R8=s; out.info.J=P.J; out.info.OM0=P.OM0;
  A(Math.abs(s-2)<1e-9, 'R=8 时 s=2（实测 '+s+'）');
  A(Math.abs(P.J-j0*2)<1e-9, 'J 跟随 ×2（'+P.J.toFixed(4)+'）');
  A(Math.abs(P.OM0-om0*Math.pow(2,1.5))<1e-9, 'Ω₀ 跟随 ×2^1.5（'+P.OM0.toFixed(4)+'）');
  A(Math.abs(P.RC-rc0*2)<1e-9, 'RC 跟随 ×2（'+P.RC.toFixed(6)+'）');
  A(Math.abs(P.RJ-rj0*2)<1e-9, 'RJ 跟随 ×2（'+P.RJ.toFixed(6)+'）');
  A(Math.abs(P.EPSA-4e-6)<1e-15, 'EPSA 跟随 ×2²=4（'+P.EPSA.toExponential(3)+'）');

  /* ③-b 提示口径：#hSim 在关掉时不能再说「形态应与 R=4 相同」 */
  var hs=document.getElementById('hSim');
  var tOn=hs?hs.textContent:'';
  A(/形态应与 R=4 相同/.test(tOn), '开 + R=8：提示说「形态应与 R=4 相同」');
  A(!/相似律已关/.test(tOn), '开的时候不出现「相似律已关」');

  /* ④ 按钮关掉 ⇒ 绝对物理语义（不缩放），勾选框同步松开 */
  btn.click();
  A(R.simLock===false, '点击按钮后 simLock=false');
  A(!!ck && ck.checked===false, '勾选框同步松开');
  A(/关/.test(btn.textContent), '按钮显示「关」');
  A(String(btn.className).indexOf('on')<0, '按钮去掉 on 高亮');
  A(Math.abs(P.J-j0)<1e-9, '关后 J 回到基准（'+P.J.toFixed(4)+'）而不是 ×2');
  A(Math.abs(P.OM0-om0)<1e-9, '关后 Ω₀ 回到基准（'+P.OM0.toFixed(4)+'）');
  A(Math.abs(P.RJ-rj0)<1e-9, '关后 RJ 不再 ×2（涡旋芯是绝对长度，不随容器放大）');
  var tOff=hs?hs.textContent:'';
  A(/相似律已关/.test(tOff), '关 + R=8：提示改口说「相似律已关 … 形态随 R 变」');
  A(!/形态应与 R=4 相同/.test(tOff), '关的时候不再说「形态应与 R=4 相同」（口径错已修）');
  A(!/s = R\/4 = 1\.0000/.test(tOff), '关 + R=8：不再印「s = R/4 = 1.0000」（8/4≠1 自相矛盾）');
  A(/不缩放（s ≡ 1/.test(tOff), '关 + R=8：首行改说「不缩放（s ≡ 1，与 R 无关）」');

  /* ⑤ 再点回来 */
  btn.click();
  A(R.simLock===true && !!ck && ck.checked===true, '再点一次 ⇒ 开、勾选框同步勾上');
  A(Math.abs(P.J-j0*2)<1e-9, '开回来 J 又 ×2');
  A(Math.abs(P.OM0-om0*Math.pow(2,1.5))<1e-9, '开回来 Ω₀ 又 ×2^1.5');

  /* ⑥ 反向同步：勾选框 → 按钮文字 */
  ck.checked=false; ck.dispatchEvent(new Event('change'));
  A(R.simLock===false && /关/.test(btn.textContent), '从勾选框关掉 ⇒ 按钮文字同步为「关」');
  ck.checked=true; ck.dispatchEvent(new Event('change'));
  A(R.simLock===true && /开/.test(btn.textContent), '从勾选框打开 ⇒ 按钮文字同步为「开」');

  /* ⑦ 探针 API 走同一个入口 */
  E.setSimLock(false);
  A(R.simLock===false && /关/.test(btn.textContent) && ck.checked===false,
    'API setSimLock(false) 也同步按钮与勾选框');
  E.setSimLock(true);
  A(R.simLock===true && Math.abs(P.J-j0*2)<1e-9, 'API setSimLock(true) 恢复缩放');

  /* 收尾 */
  setR(4);
  A(Math.abs(P.R-4)<1e-9 && Math.abs(P.J-j0)<1e-9, '收尾 R 回 4、J 回基准');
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

    profile = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_simlock_%d' % cdp)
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
    ws = websocket.create_connection(ws_url, timeout=60)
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
        r = call('Runtime.evaluate',
                 {'expression': '!!window.__egg && !!document.getElementById("btnSimLock")',
                  'returnByValue': True})
        if r.get('result', {}).get('result', {}).get('value'):
            ready = True
            break
        time.sleep(0.25)
    if not ready:
        ws.close(); proc.terminate(); httpd.shutdown()
        print('FAIL: 页面 30s 内没就绪（或按钮不存在）')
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
