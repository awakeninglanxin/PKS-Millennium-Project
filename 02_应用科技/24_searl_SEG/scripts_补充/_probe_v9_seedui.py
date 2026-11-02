# -*- coding: utf-8 -*-
"""_tmp_check_seedui.py —— 一次性核对「初值分布」默认档的 UI 三要素"""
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _cdp import CDP

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    hd = functools.partial(Quiet, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', port), hd)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    dport = port + 1
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_chkseed_prof_%d' % os.getpid())
    url = 'http://127.0.0.1:%d/%s' % (port, urllib.parse.quote(PAGE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--remote-debugging-port=%d' % dport, '--user-data-dir=' + prof,
                             '--window-size=1400,900', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws = None
    for _ in range(120):
        try:
            for t in json.loads(urllib.request.urlopen('http://127.0.0.1:%d/json/list' % dport, timeout=1).read()):
                if t.get('type') == 'page' and t.get('url', '').startswith('http'):
                    ws = t['webSocketDebuggerUrl']
            if ws:
                break
        except Exception:
            pass
        time.sleep(0.25)
    if not ws:
        print('FAIL CDP'); proc.terminate(); httpd.shutdown(); return 1

    c = CDP(ws)
    for _ in range(120):
        if c.ev('!!(window.__egg && window.__egg.seedMode)'):
            break
        time.sleep(0.25)
    time.sleep(1.0)

    o = c.ev(r'''(function(){
      var v=document.getElementById('vSeedF');
      var box=document.getElementById('seedSeg');
      var bs=box?box.getElementsByTagName('button'):[];
      var arr=[];
      for(var i=0;i<bs.length;i++)
        arr.push({i:i, sm:bs[i].getAttribute('data-sm'), txt:bs[i].textContent.trim(),
                  cls:bs[i].className});
      return {label:v?v.textContent:null, btns:arr,
              state:__egg.seedMode(),
              firstSeed:(__egg.seed(0)||[]).slice(0,3),
              maxAbsZ:(function(){var m=0;
                for(var q=0;q<__egg.R.np;q++){var s=__egg.seed(q);if(s&&Math.abs(s[2])>m)m=Math.abs(s[2]);}
                return m;})(),
              maxAbsRho:(function(){var m=0;
                for(var q=0;q<__egg.R.np;q++){var s=__egg.seed(q);if(s){var r=Math.sqrt(s[0]*s[0]+s[1]*s[1]);if(r>m)m=r;}}
                return m;})()};
    })()''')
    print(json.dumps(o, ensure_ascii=False, indent=1))

    ok = fail = 0
    def chk(n, c_, d=''):
        nonlocal ok, fail
        if c_:
            ok += 1; print('  OK   %s%s' % (n, (' | ' + str(d)) if d != '' else ''))
        else:
            fail += 1; print('  FAIL %s%s' % (n, (' | ' + str(d)) if d != '' else ''))

    btns = o.get('btns') or []
    chk('label 显示「赤道薄盘」', o.get('label') == '赤道薄盘', o.get('label'))
    chk('R.seedMode == 0', o.get('state') == 0, o.get('state'))
    chk('按钮共 3 个', len(btns) == 3, len(btns))
    if btns:
        chk('第 1 个按钮是「赤道薄盘」', btns[0].get('txt') == '赤道薄盘', btns[0].get('txt'))
        on = [b for b in btns if 'on' in (b.get('cls') or '').split()]
        chk('只有一个按钮高亮', len(on) == 1, '%d 个' % len(on))
        chk('高亮的是「赤道薄盘」(data-sm=0)',
            len(on) == 1 and on[0].get('sm') == '0',
            on[0].get('sm') if on else None)
    print('  [info] 首个种子 = %r' % (o.get('firstSeed'),))
    print('  [info] 全部种子 max|z| = %r ／ max|ρ| = %r' % (o.get('maxAbsZ'), o.get('maxAbsRho')))
    mz = o.get('maxAbsZ')
    mr = o.get('maxAbsRho') or 0
    # 薄盘档：z 只占泡高 6%（含小的 az0 偏移），ρ 可铺到 0.80·ρe₀
    chk('薄盘档 max|z| 很小（< 0.15）', mz is not None and mz < 0.15, mz)
    chk('薄盘档 ρ 能铺开（max|ρ| > 1）', mr > 1.0, mr)
    chk('薄盘档 z/ρ 比 < 0.1（确实是「盘」不是「锥」',
        mz is not None and mr > 0 and (mz / mr) < 0.1, (mz / mr) if mr else None)

    print()
    print('结果: %d OK / %d FAIL' % (ok, fail))

    # ---- 顺手留一张「初值分布」那一行的裁剪图（老师要求能看就真看）----
    try:
        # 🔴 #panel 默认 display:none（要点「⚙ 参数面板」才展开）⟹ 不点开就截图只会拿到全黑。
        c.ev("(function(){var p=document.getElementById('panel');"
             "if(p && getComputedStyle(p).display==='none'){"
             "var t=document.getElementById('tog'); if(t) t.click();} return 1;})()")
        time.sleep(0.8)
        c.ev("(function(){var b=document.getElementById('seedSeg');"
             "if(b){b.scrollIntoView({block:'center'});}return 1;})()")
        time.sleep(0.6)
        rect = c.ev("(function(){var b=document.getElementById('seedSeg');"
                    "if(!b)return null;var r=b.getBoundingClientRect();"
                    "var lab=b.previousElementSibling?b.previousElementSibling.getBoundingClientRect():r;"
                    "return {x:Math.max(0,r.left-8),y:Math.max(0,lab.top-10),"
                    "width:Math.min(520,r.width+16),height:(r.bottom-lab.top)+20};})()")
        out = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_shot_generic', 'v938_seedrow.png')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        # ⚠️ CDP.shot(clip=…) 会开 captureBeyondViewport ⟹ clip 按**页面**坐标解释，
        #    而本页左栏是内部滚动容器（body 不滚）⟹ 视口坐标拿到的是别处的黑区。
        #    这里显式 captureBeyondViewport=False，clip 按**视口**坐标，才是 rect 的语义。
        r2 = c.send('Page.captureScreenshot',
                    {'format': 'png', 'clip': dict(rect, scale=2),
                     'captureBeyondViewport': False})
        d = r2.get('data')
        if d:
            import base64 as _b64
            open(out, 'wb').write(_b64.b64decode(d))
            print('  [shot] %s   rect=%s' % (out, rect))
        else:
            print('  [shot] FAILED rect=%s' % (rect,))
    except Exception as e:
        print('  [shot] 跳过：%s' % e)

    c.call('Browser.close', {})
    c.close()
    proc.terminate(); httpd.shutdown()
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
