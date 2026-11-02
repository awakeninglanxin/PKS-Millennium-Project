# -*- coding: utf-8 -*-
"""_probe_v9_live.py —— 在**线上发布产物**上实跑验收（不是本地工作文件）

为什么不能直接对着 CDN 地址跑：
  平台给静态域安全闸（inject.js）：`window.self === window.top` 就 document.write
  一个「🔒 Security Restriction」拦截页并 window.stop() ⟹ 地址栏直接打开 .html
  永远只拿到 337 字节拦截页。它只允许被 iframe 嵌入，而被谁嵌入由 CDN 的
  frame-ancestors 决定（只放 workbuddy.link 一系，本地 wrapper 会被 Chrome
  判成 neterror 空文档）。

所以这里的口径是「**线上字节 + 本地实跑**」：
  ① 用 urllib 把发布态 .html 原样抓下来（curl 已核过字节数一致）
  ② 起本地静态服务跑它 —— 唯一欠的是 inject.js（平台注入的 loader / 浮层滚动条
     / pre>code 里 pnid 注释归一化），跟本页的计算与 DOM 结构无关

这样验的正是「本地探针验不到的那部分」：平台往标签里插的 600+ 个
data-page-node-id 与 500+ 条 <!--pnid:--> 注释，会不会把 DOM / 事件绑定弄坏。

钉住：
  ① __egg 就绪、canvas 真出图（有不透明像素）
  ② 刀瓣场（n 刀）按钮与三根滑条在、默认关、n=3 时瓣形幅度峰在 k=3
  ③ 新版默认值：ω₁=0 / r_c=0 / N=18（DOM 与内部状态两边都查）
  ④ 相似律锁定按钮 #btnSimLock、R 扫描按钮 #btnRScan 在
  ⑤ 三档宽度（758/1000/1300）不横向溢出、越界元素 0

用法：
  py -3.12 scripts_补充/_probe_v9_live.py [--url <线上页 URL>] [--keep]
  不给 --url 时用 LIVE 常量（v21 发布态）。
"""
import argparse
import functools
import http.server
import json
import os
import shutil
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request

CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

NODE = "OzCQWIKX9fN9B4BU9EJ6WV"
HASH = "rtxwJYSUzyXh"
LIVE = ("https://workbuddy-space-static.codebuddy.work/page/%s/%s/"
        "koilon%%E6%%9C%%AC%%E4%%BD%%93_%%E8%%9B%%8B%%E5%%A4%%96%%E9%%9E%%98%%E4%%B8%%8Eanu/"
        "%%E9%%BB%%84%%E9%%87%%91%%E6%%9E%%81%%E9%%99%%90%%E8%%9B%%8B%%E5%%A4%%96%%E9%%9E%%98_"
        "%%E5%%91%%BC%%E5%%90%%B8%%E6%%B8%%90%%E5%%8F%%98%%E5%%8A%%A8%%E7%%94%%BB.html"
        % (NODE, HASH))

CHECK = r"""
(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};

  /* ② 刀瓣场 */
  var b=document.getElementById('btnBlade');
  A(!!b,'#btnBlade 在（n 刀分化按钮）');
  A(E.bladeOn()===false,'★ 刀瓣场默认关（可选功能，默认与旧版逐位不变）');
  out.info.off={NBL:E.P.NBL,BL:E.P.BL,CN:E.P.CN,KTZ:E.P.KTZ};
  A(E.P.NBL===3&&E.P.BL===0&&E.P.CN===0&&!E.P.KTZ,
    '关态 P：NBL=3 / BL=0 / CN=0 / KTZ=0（=写死 m=3,m=2 的原式）');
  var sN=document.getElementById('sNB'), sB=document.getElementById('sBL'),
      sK=document.getElementById('sKT');
  A(!!(sN&&sB&&sK),'三根刀瓣滑条 #sNB/#sBL/#sKT 在');
  A(!!(sN&&sN.disabled&&sB&&sB.disabled),'关态滑条 disabled（不会误触）');

  /* ③ 默认值 */
  A(E.R.M1WR===0,'★ ω₁ 默认 = 0（m=1 偶极不参与）');
  A(E.R.RC===0,'★ r_c 公转正则默认 = 0');
  A(E.R.np===18,'★ 粒子数 N 默认 = 18');
  var t=function(id){var e=document.getElementById(id);return e?e.textContent.trim():'<缺>';};
  A(t('vM1W')==='0.00','DOM #vM1W 显示 0.00（实际 '+t('vM1W')+'）');
  A(t('vRC')==='0.000','DOM #vRC 显示 0.000（实际 '+t('vRC')+'）');
  A(t('vNP')==='18','DOM #vNP 显示 18（实际 '+t('vNP')+'）');
  A(!!document.querySelector('.gh[data-q="18,20"]'),'标准档 data-q="18,20" 在（N=18）');
  var r=document.getElementById('sRC');
  A(!!r&&r.getAttribute('min')==='0','#sRC 的 min 已放开到 0');
  A(!!r&&r.value==='0','#sRC 实际值 0（不是被 flush 回 0.05）');

  /* ④ 两个新按钮 */
  A(!!document.getElementById('btnSimLock'),'#btnSimLock 相似律锁定按钮在');
  A(!!document.getElementById('btnRScan'),'#btnRScan 一键 R 扫描 GIF 按钮在');
  A(typeof E.setSimLock==='function','__egg.setSimLock 存在（三入口统一的那一份）');

  /* ④b n 刀选项卡（线上必须同样可用：chips 是 ★JS 建的，pnid 注入后最容易漏在 body 外） */
  var box=document.getElementById('bladeNPick');
  A(!!box,'#bladeNPick 刀数选项卡容器在');
  if(box){
    var bs=box.getElementsByTagName('button');
    A(bs.length===8,'选项卡 8 个挡位（实测 '+bs.length+'）');
    /* ⚠️ 面板折叠时宽度恒 0 —— 必须先展面板再量，否则是断言写错不是页面错 */
    A(document.body.contains(box)&&document.body.contains(document.getElementById('sNB')),
      '选项卡与 #sNB 都在 body 内（没被插到 </html> 外）');
    if(E.setPanelOpen)E.setPanelOpen(true);
    box.querySelector('button[data-nb="5"]').click();
    var p5=E.bladeP();
    A(E.bladeOn()===true,'点「5 刀」自动开刀瓣场');
    A(p5.vrN===5&&p5.vzN===5&&p5.same===true,
      '★ 线上点 5 刀后两处同阶：vrN='+p5.vrN+' / vzN='+p5.vzN);
    E.setBlade(false);
    A(E.bladeOn()===false,'线上可关回去（关态 vz 回 m=2：vzN='+E.bladeP().vzN+'）');
  }

  /* ⑤ pnid 注入后 DOM 仍完整的基本盘 */
  A(!!document.querySelector('canvas'),'canvas 在');
  out.info.dims={sw:document.body.scrollWidth,cw:document.body.clientWidth};
  out.info.pnid=document.querySelectorAll('[data-page-node-id]').length;
  out.info.sliders=document.querySelectorAll('input[type=range]').length;
  return out;
})()
"""

BLADE3 = r"""
(function(){
  var E=window.__egg,g=E.mkGeo(1,E.R.R),dt=E.R.dt;
  E.setBlade(true); E.setBladeN(3); E.setBladeB(E.R.BL);
  for(var i=0;i<E.R.np;i++) E.integrateP(g,E.P,i,E.seedRaw(i),4000,dt,6,0);
  var s=[],best=-1,bi=0;
  for(var k=2;k<=13;k++){var v=E.bladeSharp(k); s.push(+v.toFixed(4)); if(v>best){best=v;bi=k;}}
  return {peak:bi,val:+best.toFixed(4),spec:s};
})()
"""

DRAWCHECK = r"""
(function(){
  var c=document.querySelector('canvas'); if(!c) return {px:-1};
  var x=c.getContext('2d'); if(!x) return {px:-2};
  var d=x.getImageData(0,0,c.width,c.height).data, n=0;
  for(var i=3;i<d.length;i+=4) if(d[i]>8) n++;
  return {px:n,w:c.width,h:c.height};
})()
"""

LAYOUT = r"""
(function(W){
  var b=document.body, sw=b.scrollWidth, cw=b.clientWidth, out=[];
  var all=document.querySelectorAll('body *');
  for(var i=0;i<all.length;i++){
    var e=all[i]; if(!e.getBoundingClientRect) continue;
    var bb=e.getBoundingClientRect();
    if(bb.width===0&&bb.height===0) continue;
    var tw=e.closest&&e.closest('.tw'); if(tw) continue;
    if(bb.right>cw+2||bb.left<-2) out.push((e.id||e.className||e.tagName)+':'+
      Math.round(bb.left)+'~'+Math.round(bb.right));
  }
  return {sw:sw,cw:cw,oob:out.slice(0,6),n:out.length,w:W};
})(%d)
"""


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 probe'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--url', default=LIVE)
    ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()

    print('抓取:', a.url[:110] + '…')
    try:
        body = fetch(a.url)
    except Exception as e:
        print('FAIL 抓不下来：', e)
        return 1
    txt = body.decode('utf-8', 'replace')
    print('  线上字节 %d B  pnid %d 个  <!--pnid 注释 %d 条'
          % (len(body), txt.count('data-page-node-id='), txt.count('<!--pnid')))
    if 'Security Restriction' in txt:
        print('FAIL 抓到的是安全闸拦截页，说明这个地址只能被 iframe 嵌入')
        return 1
    for k, need in (('function integrateP', 1), ('id="btnBlade"', 1),
                    ('id="btnSimLock"', 1), ('id="btnRScan"', 1),
                    ('id="bladeNPick"', 1)):
        if txt.count(k) < need:
            print('FAIL 线上字节里缺 %s（%d 次）' % (k, txt.count(k)))
            return 1
    print('  ✓ 线上字节含刀瓣/相似律/R 扫描/刀数选项卡 四处新件')

    tmp = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_live_run')
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp, exist_ok=True)
    page = 'live_egg.html'
    with open(os.path.join(tmp, page), 'wb') as f:
        f.write(body)

    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=tmp)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)

    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, page)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_live_%d' % cdp)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio',
                             '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1400,900', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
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
        proc.terminate(); httpd.shutdown(); print('FAIL CDP 起不来'); return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=300)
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
            return {'__exc': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:400]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    ok, bad = [], []
    ready = False
    for _ in range(400):
        if ev('!!window.__egg && !!window.__egg.setBladeB'):
            ready = True
            break
        time.sleep(0.3)
    if not ready:
        got = ev('document.body?document.body.innerHTML.length:-1')
        proc.terminate(); httpd.shutdown()
        print('FAIL 线上字节跑不起来（__egg 缺失）；body 长度=%s' % got)
        return 1
    ok.append('线上字节能跑起来：__egg 就绪（说明 pnid 注入没破坏脚本与绑定）')

    ev("""(function(){var R=window.__egg.R;R.playing=false;R.breathing=false;
       R.autoRot=false;R.manual=true;R.manualLam=1;return 1;})()""")
    time.sleep(0.8)

    st = ev(CHECK)
    if isinstance(st, dict):
        ok += list(st.get('ok', []))
        bad += list(st.get('bad', []))
        if 'fatal' in st:
            bad.append(st['fatal'])
        info = st.get('info') or {}
        if info.get('off'):
            print('  关态 P：', json.dumps(info['off'], ensure_ascii=False))
        if info.get('dims'):
            print('  体宽：', json.dumps(info['dims'], ensure_ascii=False),
                  ' 注入 pnid 元素：', info.get('pnid'),
                  ' 滑条数：', info.get('sliders'))
    else:
        bad.append('CHECK 异常：%s' % str(st)[:200])

    dc = ev(DRAWCHECK)
    if isinstance(dc, dict) and dc.get('px', -1) > 0:
        ok.append('canvas 真出图：%d×%d 有 %d 个不透明像素' % (dc['w'], dc['h'], dc['px']))
    else:
        bad.append('canvas 没画东西：%s' % json.dumps(dc, ensure_ascii=False))

    print('… n=3 瓣形幅度（线上字节）')
    r = ev(BLADE3)
    if isinstance(r, dict) and 'peak' in r:
        s = ' '.join('%d:%.3f' % (k + 2, v) for k, v in enumerate(r['spec']))
        print('   峰 k=%d (%.3f)   %s' % (r['peak'], r['val'], s))
        if r['peak'] == 3:
            ok.append('★ 线上 n=3：瓣形幅度峰恰在 k=3（%.3f）' % r['val'])
        else:
            bad.append('线上 n=3 峰落在 k=%d' % r['peak'])
    else:
        bad.append('刀瓣扫描异常：%s' % str(r)[:200])

    print('… 三档宽度越界扫描')
    for W in (758, 1000, 1300):
        call('Emulation.setDeviceMetricsOverride',
             {'width': W, 'height': 900, 'deviceScaleFactor': 1, 'mobile': False})
        time.sleep(0.5)
        g = ev(LAYOUT % W)
        if isinstance(g, dict) and 'sw' in g:
            if g['sw'] <= g['cw'] + 2 and g['n'] == 0:
                ok.append('W=%d：不横向溢出（%d==%d），越界元素 0' % (W, g['sw'], g['cw']))
            else:
                bad.append('W=%d：溢出 %d>%d / 越界 %d 个 %s'
                           % (W, g['sw'], g['cw'], g['n'], g['oob']))
        else:
            bad.append('W=%d 布局读数失败：%s' % (W, str(g)[:160]))
        time.sleep(0.1)

    print()
    for m in ok:
        print('  OK  ', m)
    for m in bad:
        print('  FAIL', m)
    print('\n结果 %d OK / %d FAIL' % (len(ok), len(bad)))

    try:
        ws.close()
    except Exception:
        pass
    proc.terminate()
    httpd.shutdown()
    if not a.keep:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
