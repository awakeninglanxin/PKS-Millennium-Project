# -*- coding: utf-8 -*-
"""_probe_links.py —— 蛋外鞘页面「📚 关联站点」4 条链接的可用性验收（2026-11-02）

为什么要自建 http.server：内置预览面板的**服务根 = 页面所在目录**，相对路径里的 `..`
会按 RFC 3986 在根处被截断（`/../a` → `/a`）⟹ 凡指向根外的链接必 404。
所以这里把 **koilon 目录本身当根** 起服务，等价于预览面板的规则 —— 这是本地 file://
双击「能开」却掩盖不了的真问题。

判据（每条都要 200 且不是空壳）：
  ① 4 个 a.nl 的 href 全部 HTTP 200
  ② 目标页的实际正文长度 > 200 字符（防「200 但白屏」）
  ③ Milnor：css/style.css + 6 个 js 全部 200（原缺 ⟹ 打开无样式无脚本）
  ④ 时空弯曲镜像：index + 7 子页 + assets/css/site.css 200
  ⑤ 真点击 4 条链接，检查落地页 title / 正文（不是只 fetch）
"""
import functools
import http.server
import json
import os
import socketserver
import subprocess
import threading
import time
import urllib.parse
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'


def free_port():
    import socket
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(root, port):
    h = functools.partial(Quiet, directory=root)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', port), h)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def http_status(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'probe'})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, len(r.read())
    except urllib.error.HTTPError as e:
        return e.code, 0
    except Exception as e:
        return str(e)[:40], 0


def main():
    port = free_port()
    httpd = serve(ROOT, port)
    base = 'http://127.0.0.1:%d/' % port
    url = base + urllib.parse.quote(PAGE)

    ok, bad = [], []

    def ck(cond, label):
        (ok if cond else bad).append(label)

    # ── ① 4 条 href 的 HTTP 状态（用 Python 直连，不靠页面）
    print('=' * 78)
    print('① 关联站点 4 条链接 HTTP 实测（服务根 = koilon 目录，等价预览面板规则）')
    hrefs = ['aizawa.html',
             'AAA_Anu七级螺旋主界面.html',
             '时空弯曲不同模型表达/index.html',
             'AAA_Milnor28主界面.html']
    for h in hrefs:
        st, n = http_status(base + urllib.parse.quote(h))
        print('  %-40s %s  %8d B' % (h, st, n))
        ck(st == 200 and n > 5000, '① %s ⟹ HTTP %s · %d B' % (h, st, n))

    # ── ③ Milnor 依赖
    print('\n② Milnor 静态依赖（原缺 ⟹ 裸 HTML）')
    for rel in ['css/style.css', 'js/app.js', 'js/camera.js', 'js/data.js',
                'js/dense.js', 'js/geometry.js', 'js/quaternion.js']:
        st, n = http_status(base + rel)
        print('  %-30s %s  %8d B' % (rel, st, n))
        ck(st == 200 and n > 500, '② Milnor 依赖 %s ⟹ %s · %d B' % (rel, st, n))

    # ── ④ 时空弯曲镜像
    print('\n③ 时空弯曲镜像（8 页 + assets）')
    subs = ['index.html', '01_spacetime_six_models.html', '02_warp_bubble_scanner.html',
            '03_pks_timescape_gyro.html', '04_anu_to_nucleus.html', '05_quark_anu.html',
            '06_seven_realms_koilon_to_cell.html', '07_magnetic_charge_lo_shu.html',
            'assets/css/site.css']
    for rel in subs:
        p = '时空弯曲不同模型表达/' + rel
        st, n = http_status(base + urllib.parse.quote(p))
        print('  %-46s %s  %8d B' % (rel, st, n))
        ck(st == 200 and n > 500, '③ 镜像 %s ⟹ %s · %d B' % (rel, st, n))

    # ── ⑤ 浏览器真点击
    profile = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_links_prof')
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--remote-debugging-port=0',
                             '--user-data-dir=' + profile, url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(60):
        try:
            with urllib.request.urlopen('http://127.0.0.1:0/json', timeout=1):
                pass
        except Exception:
            pass
        # 端口写在 profile 的 DevToolsActivePort 里
        fp = os.path.join(profile, 'DevToolsActivePort')
        if os.path.exists(fp):
            try:
                lines = open(fp).read().strip().split('\n')
                pt = int(lines[0])
                for t in json.loads(urllib.request.urlopen(
                        'http://127.0.0.1:%d/json' % pt, timeout=2).read()):
                    if t.get('type') == 'page':
                        ws_url = t['webSocketDebuggerUrl']
                if ws_url:
                    break
            except Exception:
                pass
        time.sleep(0.3)
    if not ws_url:
        print('\nFAIL 没拿到 CDP')
        httpd.shutdown()
        return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=120)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True,
                                      'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__exc': str(res['exceptionDetails'])[:400]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(160):
        if ev('!!window.__egg'):
            break
        time.sleep(0.25)
    ck(bool(ev('!!window.__egg')), '⑤ 蛋外鞘页面本身正常启动（__egg 就绪）')

    # 收集 4 条 href 与文本
    links = ev('''(function(){
      var out=[], a=document.querySelectorAll('a.nl');
      for(var i=0;i<a.length;i++){ var r=a[i].getBoundingClientRect();
        out.push({t:a[i].textContent.trim(), h:a[i].getAttribute('href'),
                  x:Math.round(r.x+r.width/2), y:Math.round(r.y+r.height/2),
                  w:Math.round(r.width), hh:Math.round(r.height)}); }
      return out;})()''')
    print('\n④ 页面内 a.nl 实际读取')
    for L in links:
        print('  %-30s href=%-46s %dx%d' % (L['t'][:28], L['h'], L['w'], L['hh']))

    # 逐条：在同页 fetch 该 href 并量长度
    print('\n⑤ 逐条 fetch（页面内，同源同根）')
    res = ev('''(async function(){
      var out=[], a=document.querySelectorAll('a.nl');
      for(var i=0;i<a.length;i++){
        var h=a[i].getAttribute('href');
        try{ var r=await fetch(h,{cache:'no-store'});
             var t=await r.text();
             out.push({h:h, st:r.status, n:t.length,
                       title:(t.match(/<title>([^<]*)<\\/title>/)||[])[1]||''});
        }catch(e){ out.push({h:h, st:'ERR', n:0, title:String(e).slice(0,60)}); }
      }
      return out;})()''')
    for q in res:
        print('  %-46s %s  %8d B  %s' % (q['h'], q['st'], q['n'], q['title'][:34]))
        ck(q['st'] == 200 and q['n'] > 2000,
           '⑤ fetch %s ⟹ %s · %d B' % (q['h'], q['st'], q['n']))

    # 真点击：先点 Milnor，再点时空弯曲（最容易坏的两条），回退后点另两条
    def click_and_read(idx):
        ev('(function(){document.querySelectorAll("a.nl")[%d].click();})()' % idx)
        time.sleep(2.2)
        q = ev('({url:location.href, title:document.title,'
               ' n:(document.body?document.body.innerText.length:0)})')
        return q

    print('\n⑥ 真点击（每条点完重置回主页面）')
    for idx, name in ((3, 'Milnor 2⁸'), (2, '时空弯曲 8 页'), (0, 'aizawa'), (1, 'Anu 七级螺旋')):
        q = click_and_read(idx)
        print('  %-14s → %s | title=%s | 正文 %d 字' %
              (name, q.get('url', '?')[:64], q.get('title', '')[:26], q.get('n', 0)))
        ck(q.get('n', 0) > 200, '⑥ 点击「%s」落地页有正文（%d 字）' % (name, q.get('n', 0)))
        ev('location.href=%s' % json.dumps(url))
        for _ in range(60):
            if ev('!!window.__egg'):
                break
            time.sleep(0.25)
        time.sleep(0.4)

    ws.close()
    proc.terminate()
    httpd.shutdown()

    print('\n' + '=' * 78)
    print('OK / FAIL = %d / %d' % (len(ok), len(bad)))
    if bad:
        for b in bad:
            print('  FAIL', b)
    else:
        print('  全通过 ✅')
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
