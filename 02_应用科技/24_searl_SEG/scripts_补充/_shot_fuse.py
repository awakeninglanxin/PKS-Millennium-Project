# -*- coding: utf-8 -*-
"""_shot_fuse.py —— 给「正典 / 归档页」各拍一张首屏图（融合收口证据）

用法: python _shot_fuse.py
输出: %TEMP%/_shot_generic/fuse_canon.png、fuse_arch.png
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

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _cdp import CDP  # noqa: E402

CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OUTDIR = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_generic')


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def shot(page, tag):
    port, cdp = free_port(), free_port()
    h = partial(SimpleHTTPRequestHandler, directory=HERE)
    httpd = ThreadingHTTPServer(('127.0.0.1', port), h)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_fuse_prof')
    proc = subprocess.Popen(
        [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
         '--no-default-browser-check', '--hide-scrollbars',
         '--remote-debugging-port=%d' % cdp, '--window-size=1400,940',
         '--user-data-dir=' + prof, 'http://127.0.0.1:%d/%s' % (port, page)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ws = None
        for _ in range(90):
            try:
                raw = urllib.request.urlopen('http://127.0.0.1:%d/json/list' % cdp, timeout=1).read()
                for t in json.loads(raw):
                    if t.get('type') == 'page' and t.get('url', '') != 'about:blank':
                        ws = t['webSocketDebuggerUrl']
                        break
            except Exception:
                pass
            if ws:
                break
            time.sleep(0.25)
        if not ws:
            print('no cdp')
            return 2
        c = CDP(ws)
        time.sleep(2.8)
        os.makedirs(OUTDIR, exist_ok=True)
        out = os.path.join(OUTDIR, tag + '.png')
        p = c.shot(out)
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
    shot('seg_orbit_spin.html', 'fuse_canon')
    shot('seg_orbit_spin%E5%8E%9F%E7%89%88.html', 'fuse_arch')
