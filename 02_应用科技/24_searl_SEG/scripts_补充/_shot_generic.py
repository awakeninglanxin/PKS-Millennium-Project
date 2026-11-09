# -*- coding: utf-8 -*-
"""_shot_generic.py —— 通用整页截图 + 诊断（纯 stdlib，2026-11-02）
用法: python _shot_generic.py <ROOT> <relpage> <outname> [wait_ms] [w] [h] [expr_js_file]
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
import urllib.parse
import urllib.request

from _cdp import CDP

CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_generic')
os.makedirs(OUT, exist_ok=True)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(root):
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    hd = functools.partial(Quiet, directory=root)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', port), hd)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def chrome(url, w, h, port_tag=0, user_agent=None):
    """user_agent: 传入则覆盖默认 UA。
    发布态 CDN 会按 HeadlessChrome UA 返回「Security Restriction」拦截页，
    直连线上截图时必须伪装成普通 Chrome。"""
    profile = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shotg_prof_%d_%d' % (os.getpid(), port_tag))
    args = [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
            '--hide-scrollbars', '--window-size=%d,%d' % (w, h),
            '--remote-debugging-port=0', '--user-data-dir=' + profile]
    if user_agent:
        args.append('--user-agent=' + user_agent)
    args.append(url)
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(150):
        fp = os.path.join(profile, 'DevToolsActivePort')
        if os.path.exists(fp):
            try:
                pt = int(open(fp).read().strip().split('\n')[0])
                for t in json.loads(urllib.request.urlopen(
                        'http://127.0.0.1:%d/json' % pt, timeout=2).read()):
                    if t.get('type') == 'page' and t.get('url', '').startswith('http'):
                        ws_url = t['webSocketDebuggerUrl']
                if ws_url:
                    break
            except Exception:
                pass
        time.sleep(0.1)
    return proc, ws_url


DIAG = r'''(()=>{
  const o={title:document.title};
  o.bodyW=document.body.scrollWidth; o.cliW=document.documentElement.clientWidth;
  o.over=[...document.querySelectorAll('body *')].filter(e=>{
     const r=e.getBoundingClientRect(); return r.width>2&&(r.right>o.cliW+1||r.left<-1);
  }).slice(0,6).map(e=>e.tagName+'#'+(e.id||'')+'.'+(e.className||'')+'@'+Math.round(e.getBoundingClientRect().left)+','+Math.round(e.getBoundingClientRect().right));
  o.canvases=[...document.querySelectorAll('canvas')].map(c=>{const r=c.getBoundingClientRect();
     return c.id+':'+c.width+'x'+c.height+'|css '+Math.round(r.width)+'x'+Math.round(r.height);});
  o.selects=[...document.querySelectorAll('select')].map(s=>s.id+'('+s.options.length+')');
  o.text=(document.body.innerText||'').length;
  return JSON.stringify(o);
})()'''


def main():
    root, page, outname = sys.argv[1], sys.argv[2], sys.argv[3]
    wait_ms = int(sys.argv[4]) if len(sys.argv) > 4 else 2600
    w = int(sys.argv[5]) if len(sys.argv) > 5 else 1500
    h = int(sys.argv[6]) if len(sys.argv) > 6 else 980
    httpd, port = serve(root)
    url = 'http://127.0.0.1:%d/%s' % (port, urllib.parse.quote(page, safe='#'))
    proc, ws_url = chrome(url, w, h)
    if not ws_url:
        print('NO CDP'); proc.kill(); httpd.shutdown(); return 1
    c = CDP(ws_url)
    c.send('Runtime.enable'); c.send('Page.enable')
    time.sleep(wait_ms / 1000.0)
    scrolled = False
    if len(sys.argv) > 7:
        expr = open(sys.argv[7], encoding='utf-8').read()
        print('EVAL ->', json.dumps(c.ev(expr), ensure_ascii=False)[:600])
        time.sleep(0.9)
        scrolled = True
    print('DIAG', c.ev(DIAG))
    p = os.path.join(OUT, outname + '.png')
    # ⚠ 有滚动脚本时必须截**视口**：clip 是页面坐标，captureBeyondViewport=True
    # 会把画面拉回页面顶部，滚了也白滚（2026-11-02 踩过）。
    print('SHOT', c.shot(p) if scrolled else c.shot(p, {'x': 0, 'y': 0, 'width': w, 'height': h}, 1))
    c.close(); proc.kill(); httpd.shutdown()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
