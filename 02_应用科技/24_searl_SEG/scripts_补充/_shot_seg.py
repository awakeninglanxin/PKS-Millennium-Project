# -*- coding: utf-8 -*-
"""_shot_seg.py —— 截 SEG 数据窗里指定的一段，供人工核对排版
用法: python _shot_seg.py [段号 1..6] [tag] [可选的 law 参数，仅第 6 段用]
"""
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _cdp import CDP  # noqa

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    idx = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    tag = sys.argv[2] if len(sys.argv) > 2 else ('v941_seg%d' % idx)
    law = sys.argv[3] if len(sys.argv) > 3 else None
    port, cdp = free_port(), free_port()
    h = partial(SimpleHTTPRequestHandler, directory=ROOT)
    httpd = ThreadingHTTPServer(('127.0.0.1', port), h)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_seg_prof')
    proc = subprocess.Popen(
        [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
         '--no-default-browser-check', '--hide-scrollbars',
         '--remote-debugging-port=%d' % cdp, '--window-size=1400,900',
         '--user-data-dir=' + prof, 'http://127.0.0.1:%d/%s' % (port, PAGE)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ws = None
        for _ in range(90):
            try:
                raw = urllib.request.urlopen('http://127.0.0.1:%d/json/list' % cdp, timeout=1).read()
                for t in json.loads(raw):
                    if t.get('type') == 'page' and t.get('url', '') != 'about:blank':
                        ws = t['webSocketDebuggerUrl']; break
            except Exception:
                pass
            if ws:
                break
            time.sleep(0.25)
        if not ws:
            print('no cdp'); return 2
        c = CDP(ws)
        time.sleep(3.4)
        c.ev("(function(){var p=document.getElementById('panel');"
             "if(p&&getComputedStyle(p).display==='none'){var b=document.getElementById('tog');if(b)b.click();}"
             "return 1;})()")
        time.sleep(1.2)
        # 收起控件区，只留目标段展开
        c.ev("(function(){var d=document.querySelectorAll('#sresB details.segp');"
             "if(d.length&&d[0].open)d[0].open=false;return 1;})()")
        time.sleep(0.6)
        c.ev("(function(){var ds=document.querySelectorAll('#sout details.segd');"
             "for(var i=0;i<ds.length;i++)ds[i].open=(i===%d);return ds.length;})()" % (idx - 1))
        time.sleep(0.5)
        if law:
            c.ev("(function(){var s=document.getElementById('selVlaw');"
                 "if(s){s.value='%s';s.dispatchEvent(new Event('change',{bubbles:true}));}"
                 "return 1;})()" % law)
            time.sleep(0.9)
        c.ev("(function(){var ds=document.querySelectorAll('#sout details.segd');"
             "var e=ds[%d]; if(e)e.scrollIntoView({block:'start'}); return 1;})()" % (idx - 1))
        time.sleep(0.9)
        rect = c.ev("(function(){var ds=document.querySelectorAll('#sout details.segd');"
                    "var e=ds[%d];var r=e.getBoundingClientRect();"
                    "var pr=document.getElementById('sres').getBoundingClientRect();"
                    "var top=Math.max(r.top,pr.top+2),bot=Math.min(r.bottom,Math.min(innerHeight,pr.bottom));"
                    "return {x:Math.max(0,pr.left),y:Math.max(0,top),"
                    "width:Math.min(pr.width,innerWidth),height:Math.max(0,bot-top)};})()" % (idx - 1))
        print('rect', rect)
        out = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_generic', tag + '.png')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        p = c.shot(out, clip=rect, scale=2)
        print('shot ->', p)
        try:
            c.call('Browser.close', {})
        except Exception:
            pass
        c.close()
        return 0
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        httpd.shutdown()


if __name__ == '__main__':
    sys.exit(main())
