# -*- coding: utf-8 -*-
"""_shot_sres.py —— 截「SEG 三层磁压」窗（② 表），用于人工核对几何列
用法: python _shot_sres.py [rout] [tag]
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
    rout = sys.argv[1] if len(sys.argv) > 1 else '1.28'
    tag = sys.argv[2] if len(sys.argv) > 2 else ('v939_geo_' + rout.replace('.', ''))
    port, cdp = free_port(), free_port()
    h = partial(SimpleHTTPRequestHandler, directory=ROOT)
    httpd = ThreadingHTTPServer(('127.0.0.1', port), h)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_sres_prof')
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
        # 设 r_out + 展开 ②
        c.ev("(function(){var s=document.getElementById('sSRO');"
             "s.value='%s';s.dispatchEvent(new Event('input',{bubbles:true}));"
             "s.dispatchEvent(new Event('change',{bubbles:true}));"
             "var ds=document.querySelectorAll('#sout details.segd');"
             "if(ds.length>1&&!ds[1].open)ds[1].open=true;"
             "ds=document.querySelectorAll('#sresB details.segp');"
             "if(ds.length&&!ds[0].open)ds[0].open=true;return 1;})()" % rout)
        time.sleep(1.6)
        rect = c.ev("(function(){var e=document.getElementById('sres');"
                    "var r=e.getBoundingClientRect();"
                    "return {x:Math.max(0,r.left),y:Math.max(0,r.top),"
                    "width:Math.min(r.width,innerWidth),height:Math.min(r.height,innerHeight-r.top)};})()")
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
