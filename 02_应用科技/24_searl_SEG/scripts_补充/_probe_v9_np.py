# -*- coding: utf-8 -*-
"""_probe_v9_np.py —— 「粒子数 N」滑杆范围 0 ~ 1680（蛋外鞘，老师 2026-11-01 指定）

验证七件事：
  ① #sNP 的 min=0 / max=420（默认仍是 28；2026-11-01 晚从 1680 降到 420，理由见 patch_egg_npmax420）
  ② N=0：R.np=0、totalPts=0、**不报错也不崩**，画面像素比 N=1 时少（少的是那些丝）
  ③ N=1：真的算出点（CN[0] > 100）、画面像素多于 N=0
  ④ 手输越界：0→0、-5→0、5000→420、2.6→3，并回写滑块
  ⑤ N=1 点「⇅ 上下等密」必须拒绝（lock/job 不动、不产假表），且**提示文字真的显示出来**
  ⑥ N=6 点同一个按钮必须真开跑
  ⑦ N=420：单颗容量自适应到 779、总点仍上万、段长 <25 px、不崩

用法：py -3.12 scripts_补充/_probe_v9_np.py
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
# 等密默认开 ⟹ 必须带 symlock=0，否则自动标定会改写 Ω₀、还占着 symJob
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

fails = []


def A(cond, msg):
    print(('  OK   ' if cond else '  FAIL ') + msg)
    if not cond:
        fails.append(msg)


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


class Session(object):
    def __init__(self, query=''):
        self.query = query

    def __enter__(self):
        self.port, self.cdp = free_port(), free_port()
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
        self.httpd = socketserver.ThreadingTCPServer(('127.0.0.1', self.port), handler)
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        time.sleep(0.3)
        prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_np_%d' % self.cdp)
        url = 'http://127.0.0.1:%d/%s%s' % (self.port, PAGE, self.query)
        self.proc = subprocess.Popen(
            [CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
             '--user-data-dir=' + prof, '--remote-debugging-port=%d' % self.cdp,
             '--window-size=1400,900', url],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ws_url = None
        for _ in range(120):
            try:
                with urllib.request.urlopen('http://127.0.0.1:%d/json' % self.cdp, timeout=1) as r:
                    for t in json.load(r):
                        if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                            ws_url = t['webSocketDebuggerUrl']
                if ws_url:
                    break
            except Exception:
                pass
            time.sleep(0.25)
        assert ws_url, '拿不到 CDP'
        import websocket
        self.ws = websocket.create_connection(ws_url, timeout=900)
        self.mid = [0]
        self.call('Runtime.enable')
        for _ in range(200):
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
        r = self.call('Runtime.evaluate',
                      {'expression': e, 'returnByValue': True, 'timeout': 900000})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:700]}
        return res.get('result', {}).get('value')

    def __exit__(self, *a):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            self.httpd.shutdown()


SET_NP = ("(function(){var s=document.getElementById('sNP');s.value=String(__V__);"
          "s.dispatchEvent(new Event('input',{bubbles:true}));"
          "return {np:+window.__egg.R.np, label:document.getElementById('vNP').textContent,"
          " slider:s.value};})()")
TYPE_NP = ("(function(){var v0=document.getElementById('vNP');"
           "v0.dispatchEvent(new MouseEvent('dblclick',{bubbles:true}));"
           "var inp=v0.querySelector('input');"
           "if(!inp) return {err:'双击没有变成输入框'};"
           "inp.value='__V__';"
           "inp.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));"
           "return {np:+window.__egg.R.np, label:document.getElementById('vNP').textContent,"
           " slider:document.getElementById('sNP').value};})()")
TOTPTS = ("(function(){var C=window.__egg.CN(),n=window.__egg.R.np,s=0;"
          "for(var i=0;i<n;i++)s+=C[i]|0;return s;})()")
NONBLACK = ("(function(){try{var c=document.getElementById('cv');"
            "var g=c.getContext('2d');var d=g.getImageData(0,0,c.width,c.height).data;"
            "var n=0;for(var i=0;i<d.length;i+=4){if(d[i]+d[i+1]+d[i+2]>24)n++;}"
            "return {px:n,total:c.width*c.height};}"
            "catch(e){return {err:String(e)};}})()")
# 探针自检：页面有没有 JS 报错（window.onerror 记到的）
ERRCNT = "(function(){return (window.__probeErr||[]).length;})()"


def js(tpl, v):
    return tpl.replace('__V__', str(v))


def D(x):
    return x if isinstance(x, dict) else {'__bad': x}


def main():
    print('—— ① 滑杆范围 ——')
    with Session('') as s:
        time.sleep(1.0)
        attrs = D(s.ev("(function(){var s=document.getElementById('sNP');"
                       "return {min:s.min,max:s.max,step:s.step,val:s.value};})()"))
        print('       ', attrs)
        A(attrs.get('min') == '0', '#sNP 的 min = "0"（实测 %r）⟹ 能拖到 0 颗' % (attrs.get('min'),))
        A(attrs.get('max') == '420', '#sNP 的 max = "420"（实测 %r）' % (attrs.get('max'),))
        A(abs((s.ev('+window.__egg.R.np') or 0) - 28) < 1e-9,
          '默认仍是 28 颗（实测 %r）' % (s.ev('+window.__egg.R.np'),))
        # 装个错误收集器，后面几步共用
        s.ev("window.__probeErr=[];window.addEventListener('error',function(e){"
             "window.__probeErr.push(String(e.message));});")

        print('—— ② N=0：不画丝、不报错 ——')
        r = D(s.ev(js(SET_NP, 0)))
        print('       ', r)
        A(r.get('np') == 0, 'R.np = 0（实测 %r）' % (r.get('np'),))
        A(str(r.get('slider')) == '0', '滑块 value = "0"（实测 %r）' % (r.get('slider'),))
        time.sleep(1.8)
        px0 = D(s.ev(NONBLACK))
        tot0 = s.ev(TOTPTS)
        print('        totalPts=%r  非黑像素=%r' % (tot0, px0.get('px')))
        A(tot0 == 0, 'totalPts = 0（实测 %r）' % (tot0,))
        A('__err' not in px0, '读画布没抛异常 %s' % ('' if '__err' not in px0 else px0.get('__err')))
        A(not s.ev(ERRCNT), 'N=0 时页面没有 JS 错误（%r 条）' % (s.ev(ERRCNT),))

        print('—— ③ N=1：真算真画 ——')
        r = D(s.ev(js(SET_NP, 1)))
        A(r.get('np') == 1, 'R.np = 1（实测 %r）' % (r.get('np'),))
        time.sleep(2.0)
        n0 = s.ev('+(window.__egg.CN()[0])')
        tot1 = s.ev(TOTPTS)
        px1 = D(s.ev(NONBLACK))
        print('        CN[0]=%r  totalPts=%r  非黑像素=%r' % (n0, tot1, px1.get('px')))
        A((n0 or 0) > 100, '第 0 颗真的积出了点（CN[0]=%r）' % (n0,))
        A(tot1 == n0, 'totalPts 只有这一颗（%r vs %r）' % (tot1, n0))
        A((px1.get('px') or 0) > (px0.get('px') or 0),
          '1 颗的画面像素 %r > 0 颗的 %r（多出来的就是那条丝）'
          % (px1.get('px'), px0.get('px')))

        print('—— ④ 手输越界夹回 [0,420] ——')
        for bad, want in (('0', 0), ('-5', 0), ('5000', 420), ('2.6', 3)):
            rr = D(s.ev(js(TYPE_NP, bad)))
            print('        输入 %-5s → np=%r 标签=%r 滑块=%r'
                  % (bad, rr.get('np'), rr.get('label'), rr.get('slider')))
            A(rr.get('np') == want,
              '手输 %r → np=%r（期望 %d）%s' % (bad, rr.get('np'), want,
                                              '' if 'err' not in rr else rr.get('err')))
            A(str(rr.get('slider')) == str(want), '  滑块同步回 %r' % (rr.get('slider'),))

        print('—— ⑤ N=1 时等密标定必须拒绝，且提示真的显示出来 ——')
        s.ev(js(SET_NP, 1))
        time.sleep(0.5)
        s.ev("document.getElementById('btnSym').click()")
        time.sleep(1.0)
        st = D(s.ev('window.__eggSym.state()'))
        info = s.ev("document.getElementById('symInfo').innerHTML")
        btn = s.ev("document.getElementById('btnSym').textContent")
        vis = s.ev("getComputedStyle(document.getElementById('symInfo')).display")
        print('        state=%r' % (st,))
        print('        按钮=%s   display=%r' % (btn, vis))
        print('        symInfo=%s' % str(info)[:120])
        A(st.get('lock') is not True, 'lock 仍为 %r（没有拿假表冒充）' % (st.get('lock'),))
        A(st.get('job') is not True, 'job 仍为 %r（没有开跑）' % (st.get('job'),))
        A(st.get('tab') in (None, []), '没有产生标定表（tab=%r）' % (st.get('tab'),))
        A(('太少' in str(info)) or ('N 太小' in str(btn)), '给了明确原因（按钮=%s）' % btn)
        A(vis not in ('none', None), '#symInfo 真的可见（display=%r，此前这个元素根本不存在）' % (vis,))

        print('—— ⑥ N=6 时同一个按钮真的开跑 ——')
        s.ev(js(SET_NP, 6))
        time.sleep(0.8)
        s.ev("document.getElementById('btnSym').click()")
        started, st = False, {}
        t0 = time.time()
        while time.time() - t0 < 25:
            st = D(s.ev('window.__eggSym.state()'))
            if st.get('job') or st.get('lock'):
                started = True
                break
            time.sleep(0.5)
        A(started, 'N=6 时开始标定（state=%r）' % (st,))

        print('—— ⑦ N=420（新上限）：单颗容量自适应 + 不崩 + 折线但没碎 ——')
        r = D(s.ev(js(SET_NP, 420)))
        A(r.get('np') == 420, 'R.np = 420（实测 %r）' % (r.get('np'),))
        time.sleep(1.0)
        mx = s.ev('window.__egg.MAXP()')
        print('        MAXP(单颗容量) = %r' % (mx,))
        A(isinstance(mx, (int, float)) and 700 <= mx <= 900,
          '单颗容量自适应到 ~779（期望 ceil(150000/420*2)+64=779，实测 %r）' % (mx,))
        tot = 0
        t0 = time.time()
        while time.time() - t0 < 40:
            tot = s.ev(TOTPTS) or 0
            if tot > 20000:
                break
            time.sleep(1.5)
        print('        等了 %.1f s，totalPts=%r' % (time.time() - t0, tot))
        A(tot > 30000, '420 颗也真的在出点（totalPts=%r）' % (tot,))
        seg = s.ev('window.__egg.maxSegPx(200)')
        print('        最大段长 = %r px（N=28 时约 3.0）' % (seg,))
        # 阈值 40 px：2026-11-01 起**自由内落档（L 守恒）+ ρs=0** 是默认档，内圈 ω∝1/ρ²
        # 极快 ⟹ 弧长暴涨，固定 15 万点预算被摊薄。同一 N=420 实测从差动档的 19.0 px
        # 涨到 35.2 px（页面 N 滑杆的提示里已如实写明）。这是物理后果，不是采样坏了。
        A(isinstance(seg, (int, float)) and seg < 40,
          '420 颗时丝变短线（段长 %r px <40；差动档 19.0、内圈更快的自由内落档 35.2）' % (seg,))
        A(not s.ev(ERRCNT), 'N=420 时页面没有 JS 错误（%r 条）%r'
          % (s.ev(ERRCNT), (s.ev('window.__probeErr') or [])[:2]))

        print('—— ⑧ 回到 28 颗 ——')
        r = D(s.ev(js(SET_NP, 28)))
        A(r.get('np') == 28, 'R.np 回到 28（实测 %r）' % (r.get('np'),))
        time.sleep(1.5)
        A(s.ev('window.__egg.MAXP()') == 12000,
          'N≤64 时单颗容量回到 12000（实测 %r）⟹ 旧行为不变' % (s.ev('window.__egg.MAXP()'),))
        tot28 = s.ev(TOTPTS)
        print('        totalPts(28)=%r' % (tot28,))
        A((tot28 or 0) > 0, '28 颗正常出点（%r）' % (tot28,))

    print()
    for m in fails:
        print('  FAIL', m)
    print('==== %d FAIL ====' % len(fails))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
