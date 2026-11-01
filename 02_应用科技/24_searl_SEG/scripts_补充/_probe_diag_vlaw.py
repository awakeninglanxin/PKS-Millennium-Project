# -*- coding: utf-8 -*-
"""_probe_seg_vlaw.py —— seg_orbit_spin.html「三层速度律」探针

只读页面自己算出来的数，不重算公式。验证：
  ① 面板与读数表存在（5 行 × 7 列）
  ② ramp 档 rampProg=1 → ω 比 1 : 2.5 : 6.25（原行为未改）
  ③ p=2 档 ω 比逐位 = (ρ内/ρi)²，且外/内 = (ρ内/ρ外)²、方向为「内层快」
  ④ 判读文字与反算 p 正确
  ⑤ 「中层→几何中项」把 |ρ中/√(ρ内ρ外) − 1| 压到 <2%，且不动内外环
  ⑥ 三档都切换后无 JS 异常；面板无横向溢出

用法：py -3.12 scripts_补充/_probe_seg_vlaw.py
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

ROOT = os.path.dirname(os.path.abspath(__file__))
PAGE = "seg_orbit_spin.html"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

INSTALL = (
    "window.__errs=[];"
    "window.addEventListener('error',function(e){window.__errs.push(String(e.message||e));});"
    "window.addEventListener('unhandledrejection',function(e){window.__errs.push('rej:'+e.reason);});"
    "1"
)

PROBE = r"""
(function(){
  if(window.__diag){ 
    var o=[]; function snap(tag){var L=geo.layers;o.push(tag+': '+L.map(function(l){return l.num+'|BR'+l.BR.toFixed(2)+'|Br'+l.Br.toFixed(2)+'|orb'+l.orbit.toFixed(2);}).join('  '));}
    snap('before');
    document.getElementById('rn1').value=20; onRNChange(); snap('n=20');
    document.getElementById('rn1').value=17; onRNChange(); snap('n=17');
    document.getElementById('rn1').value=22; onRNChange(); snap('n=22');
    return {diag:o};
  }
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  function el(id){ return document.getElementById(id); }
  if(typeof geo==='undefined'||!geo||!geo.layers){ return {fatal:'geo 未就绪'}; }
  if(typeof layerSpeed!=='function'||typeof onVLawChange!=='function'){ return {fatal:'vLaw 函数未挂上'}; }

  var L=geo.layers, r=[L[0].orbit,L[1].orbit,L[2].orbit], n=[L[0].num,L[1].num,L[2].num];
  out.info.rho=r; out.info.num=n;

  /* ① 面板存在 */
  var sel=el('vLawSel'), tab=el('vLawTab');
  A(!!sel && !!tab, '速度律下拉 + 读数表都在');
  A(sel && sel.options.length===5, '下拉 5 档（ramp / p2 / p1.5 / p1 / p0），实测 '+ (sel?sel.options.length:'?'));
  var rows=tab?tab.querySelectorAll('table tr'):[];
  A(rows.length===5, '读数表 5 行 = 表头 + 4 个物理量，实测 '+rows.length);
  var tds=rows.length?rows[0].querySelectorAll('th,td').length:0;
  A(tds===7, '7 列（量 / 内 / 中 / 外 / 中内 / 外中 / 外内），实测 '+tds);

  /* ② ramp 档原行为 */
  onVLawChange('ramp'); rampProg=1;
  var wR=[0,1,2].map(function(i){return layerSpeed(i);});
  out.info.rampW=wR;
  A(Math.abs(wR[1]-2.5)<1e-9 && Math.abs(wR[2]-6.25)<1e-9,
    'ramp 档 rampProg=1 → ω 比 1 : 2.5 : 6.25，实测 '+wR.map(function(x){return x.toFixed(3);}).join(' : '));
  A(wR[2]>wR[0], 'ramp 档是外层快（与平方律方向相反）—— 原行为保留');

  /* ③ p=2 档 */
  onVLawChange('p2');
  var w2=[0,1,2].map(function(i){return layerSpeed(i);});
  var exp=[1,Math.pow(r[0]/r[1],2),Math.pow(r[0]/r[2],2)];
  out.info.p2W=w2; out.info.p2exp=exp;
  var err=0; for(var i=0;i<3;i++) err=Math.max(err,Math.abs(w2[i]-exp[i]));
  A(err<1e-12, 'p=2 档 ω 比逐位 = (ρ内/ρi)²（最大差 '+err.toExponential(2)+'）');
  A(w2[2]<w2[0], 'p=2 档是内层快：外/内 = '+ (w2[2]/w2[0]).toFixed(4));
  A(Math.abs(w2[2]-Math.pow(r[0]/r[2],2))<1e-12,
    '外/内 恰等于 (ρ内/ρ外)² = '+Math.pow(r[0]/r[2],2).toFixed(6));
  /* 三档的层速顺序 */
  onVLawChange('p1');
  var w1=[0,1,2].map(function(i){return layerSpeed(i);});
  out.info.p1W=w1;
  A(w1[1]>w1[2] && w1[1]<w1[0], 'p=1 档 ω 比单调但比 p=2 平缓：'+w1.map(function(x){return x.toFixed(4);}).join(' : '));
  onVLawChange('p0');
  var w0=[0,1,2].map(function(i){return layerSpeed(i);});
  A(Math.abs(w0[0]-1)<1e-12 && Math.abs(w0[1]-1)<1e-12 && Math.abs(w0[2]-1)<1e-12,
    'p=0 档三层全同速 = '+w0.map(function(x){return x.toFixed(4);}).join(' : '));
  onVLawChange('p15');
  var w15=[0,1,2].map(function(i){return layerSpeed(i);});
  A(w15[1]>w2[1] && w15[2]>w2[2], 'p=1.5 档比 p=2 平缓（ω 更大）：外 '+w15[2].toFixed(4)+' > '+w2[2].toFixed(4));

  /* ④ 判读文字与反算 p */
  onVLawChange('p2');
  var txt=tab.textContent;
  out.info.judge=txt.replace(/\s+/g,' ').slice(0,240);
  A(/内层快/.test(txt), '判读标出方向「内层快」');
  A(/反算 p = 2\.000/.test(txt), '反算 p = 2.000（从 ω 与 ρ 反推，不是直接显示档位）');
  A(/几何中项/.test(txt), '判读给出中层 vs 几何中项的偏差');
  var rowLab=[].map.call(tab.querySelectorAll('tr td.lab'),function(t){return t.textContent;});
  A(rowLab.length===4, '四行物理量都渲染了：'+rowLab.length);
  A(rowLab.join('|').indexOf('自转')>=0, '含「自转 ∝(n+1)ω」这一行（区分自转与公转）');

  /* ⑤ 中层 → 几何中项 */
  var b={r0:r[0], r2:r[2], r1:L[1].orbit, n1:L[1].num,
         dev:Math.abs(L[1].orbit/Math.sqrt(r[0]*r[2])-1)};
  setMiddleGeoMean();
  var gm=Math.sqrt(geo.layers[0].orbit*geo.layers[2].orbit);
  var dev=Math.abs(geo.layers[1].orbit/gm-1);
  out.info.gmB=b; out.info.gmAfter=geo.layers[1].orbit; out.info.gmTarget=gm;
  A(dev<b.dev, '中层→几何中项：偏差 '+(b.dev*100).toFixed(1)+'% → '+(dev*100).toFixed(1)+'%');
  A(dev<0.02, '偏差 < 2%（实测 '+(dev*100).toFixed(2)+'%）');
  A(geo.layers[1].num!==b.n1, '中层滚筒数确实改了：'+b.n1+' → '+geo.layers[1].num);
  A(Math.abs(geo.layers[0].orbit-b.r0)<1e-9, '内环半径没被动：'+geo.layers[0].orbit.toFixed(3));
  A(Math.abs(geo.layers[2].orbit-b.r2)<1e-9, '外环半径没被动：'+geo.layers[2].orbit.toFixed(3));
  /* 两级倍率此时应接近相等 */
  var q1=layerSpeed(1)/layerSpeed(0), q2=layerSpeed(2)/layerSpeed(1);
  A(Math.abs(q1/q2-1)<0.05, '两级倍率接近相等：'+q1.toFixed(4)+' / '+q2.toFixed(4)+
    '（差 '+(Math.abs(q1/q2-1)*100).toFixed(1)+'%）—— 这是「三层平方律」成立的必要条件');

  /* ⑥ 可见性与溢出 */
  var rc=sel.getBoundingClientRect();
  A(rc.width>40 && rc.height>8, '下拉在页面上真的可见（'+Math.round(rc.width)+'×'+Math.round(rc.height)+'）');
  var over=[], vw=document.documentElement.clientWidth, i2;
  var all=document.querySelectorAll('body *');
  for(i2=0;i2<all.length;i2++){
    var e2=all[i2], s2=getComputedStyle(e2);
    if(s2.display==='none'||s2.visibility==='hidden') continue;
    var r2=e2.getBoundingClientRect();
    if(r2.width>0 && r2.right>vw+1) over.push(e2.tagName+'.'+(e2.className||'')+':'+Math.round(r2.right));
  }
  out.info.vw=vw; out.info.over=over.slice(0,6);
  A(over.length===0, '横向溢出元素 0 个（视口 '+vw+'px）'+(over.length?(' → '+over.slice(0,3).join(' , ')):''));
  A(document.documentElement.scrollWidth<=vw+1,
    'scrollWidth '+document.documentElement.scrollWidth+' ≤ 视口 '+vw);

  /* 收尾：切回 ramp，读数不该再写「内层快」 */
  onVLawChange('ramp');
  A(!/内层快/.test(tab.textContent) || Math.abs(layerSpeed(2)-layerSpeed(0))<1e-9,
    '切回 ramp 后方向判读跟着变（不再恒为「内层快」）');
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

    profile = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_vlaw_%d' % cdp)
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
                        break
            if ws_url:
                break
        except Exception:
            pass
        time.sleep(0.25)

    if not ws_url:
        proc.terminate()
        httpd.shutdown()
        print('FAIL: 拿不到 CDP 页面目标')
        return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=40)
    mid = [0]

    def call(method, params=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    def ev(expr):
        r = call('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
        return r.get('result', {}).get('result', {}).get('value')

    call('Runtime.enable')
    time.sleep(0.5)
    ev(INSTALL)

    ready = False
    for _ in range(120):
        if ev('typeof geo!=="undefined" && !!geo && !!document.getElementById("vLawSel")'):
            ready = True
            break
        time.sleep(0.25)
    if not ready:
        d = ev('JSON.stringify({geo:typeof geo, sel:!!document.getElementById("vLawSel"),'
               'errs:(window.__errs||[]).slice(0,5)})')
        print('诊断:', d)
        ws.close(); proc.terminate(); httpd.shutdown()
        print('FAIL: 页面 30s 内没就绪')
        return 1

    time.sleep(1.2)
    r = call('Runtime.evaluate', {'expression': PROBE, 'returnByValue': True})
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        print('JS 异常:', json.dumps(res['exceptionDetails'], ensure_ascii=False)[:1500])
        ws.close(); proc.terminate(); httpd.shutdown()
        return 1
    val = res.get('result', {}).get('value')

    time.sleep(1.5)
    errs = ev('JSON.stringify((window.__errs||[]).slice(0,8))') or '[]'

    ws.close(); proc.terminate(); httpd.shutdown()

    if not val:
        print('FAIL: 探针无返回值')
        return 1
    if val.get('fatal'):
        print('FAIL:', val['fatal'])
        return 1

    info = val.get('info', {})
    print('—— 实测 ——')
    for k in ['rho', 'num', 'rampW', 'p2W', 'p1W', 'gmB', 'gmTarget', 'gmAfter', 'vw']:
        v = info.get(k)
        if isinstance(v, list):
            v = [round(x, 4) if isinstance(x, float) else x for x in v]
        print('   %-9s %s' % (k, v))
    print('   judge     %s' % (info.get('judge') or '')[:200])
    print()

    ok, bad = val.get('ok', []), val.get('bad', [])
    for m in ok:
        print('  OK  ', m)
    for m in bad:
        print('  FAIL', m)

    err_list = json.loads(errs)
    if err_list:
        bad = bad + ['页面 JS 异常: %s' % err_list[:3]]
        print('  FAIL  页面 JS 异常:', err_list[:3])
    else:
        ok = ok + ['全程无 JS 异常']
        print('  OK   全程无 JS 异常')

    print()
    print('==== %d OK / %d FAIL ====' % (len(ok), len(bad)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
