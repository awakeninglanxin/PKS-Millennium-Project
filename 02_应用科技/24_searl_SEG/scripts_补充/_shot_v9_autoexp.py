# -*- coding: utf-8 -*-
"""_shot_v9_autoexp.py —— 自动曝光四档截图（稀疏 / 默认 / 稠密 / 小半径）

看的是：线宽真的随密度变了吗？密度变了之后整体亮度是不是还是一样？
输出到 %TEMP%\\_shot_ae\\
"""
import base64
import functools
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
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_ae')


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


class S(object):
    def __enter__(self):
        self.port, self.cdp = free_port(), free_port()
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
        self.httpd = socketserver.ThreadingTCPServer(('127.0.0.1', self.port), h)
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        time.sleep(0.3)
        prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_sh_ae_%d' % self.cdp)
        self.proc = subprocess.Popen(
            [CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
             '--user-data-dir=' + prof, '--remote-debugging-port=%d' % self.cdp,
             '--window-size=1400,900', 'http://127.0.0.1:%d/%s' % (self.port, PAGE)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ws = None
        for _ in range(120):
            try:
                with urllib.request.urlopen('http://127.0.0.1:%d/json' % self.cdp, timeout=1) as r:
                    for t in json.load(r):
                        if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                            ws = t['webSocketDebuggerUrl']
                if ws:
                    break
            except Exception:
                pass
            time.sleep(0.25)
        import websocket
        self.ws = websocket.create_connection(ws, timeout=300)
        self.mid = [0]
        self.call('Runtime.enable')
        self.call('Page.enable')
        for _ in range(160):
            if self.ev('!!window.__egg'):
                break
            time.sleep(0.25)
        return self

    def call(self, m, p=None):
        self.mid[0] += 1
        self.ws.send(json.dumps({'id': self.mid[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get('id') == self.mid[0]:
                return r

    def ev(self, e):
        r = self.call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'timeout': 120000})
        return r.get('result', {}).get('result', {}).get('value')

    def shot(self, name):
        r = self.call('Page.captureScreenshot', {'format': 'png'})
        d = r.get('result', {}).get('data')
        p = os.path.join(OUT, name + '.png')
        with open(p, 'wb') as f:
            f.write(base64.b64decode(d))
        print('   ->', p)

    def __exit__(self, *a):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            self.httpd.shutdown()


SET = """(function(o){var s=document.getElementById('sNP'),t=document.getElementById('sSP'),
r=document.getElementById('sR');
if(o.np!=null){s.value=o.np;s.dispatchEvent(new Event('input'));}
if(o.span!=null){t.value=o.span;t.dispatchEvent(new Event('input'));}
if(o.R!=null){r.value=o.R;r.dispatchEvent(new Event('input'));}
return true;})"""

INFO = """(function(){var A=window.__egg.AUTO();
return {w:+A.w.toFixed(2),a:+A.a.toFixed(2),trim:+A.trim.toFixed(2),
L:Math.round(A.L),lum:+(A.meas||0).toFixed(4)};})()"""


def main():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    with S() as s:
        s.ev("window.__egg.P.breathing=false;window.__egg.P.showAxes=false;true")
        cases = [('sparse_n14', dict(np=14, span=20, R=4), 8.0),
                 ('default_n28', dict(np=28, span=20, R=4), 8.0),
                 ('dense_n168', dict(np=168, span=20, R=4), 10.0),
                 ('dense_n420', dict(np=420, span=20, R=4), 12.0),
                 ('smallR_005', dict(np=28, span=20, R=0.05), 9.0),
                 ('autoOFF_n168', dict(np=168, span=20, R=4), 10.0)]
        for name, arg, wait in cases:
            if name == 'autoOFF_n168':
                s.ev('window.__egg.setAuto(false)')
            else:
                s.ev('window.__egg.setAuto(true)')
            s.ev(SET + '(%r)' % arg)
            time.sleep(wait)
            print('%-14s %r' % (name, s.ev(INFO)))
            s.shot(name)
        # 面板打开、滚到「线宽/亮度」那一组，拍一张给老师看控件
        s.ev("document.getElementById('tog').click();true")
        s.ev('window.__egg.setAuto(true)')
        time.sleep(1.0)
        s.ev(SET + '(%r)' % dict(np=168, span=20, R=4))
        time.sleep(10.0)
        s.ev("(function(){var e=document.getElementById('sLW');"
             "if(e)e.scrollIntoView({block:'center'});return true;})()")
        time.sleep(0.8)
        print('panel        %r' % s.ev(INFO))
        s.shot('panel_auto')
        print('输出目录:', OUT)


if __name__ == '__main__':
    main()
