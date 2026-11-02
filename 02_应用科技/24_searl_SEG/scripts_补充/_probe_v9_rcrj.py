# -*- coding: utf-8 -*-
"""_probe_v9_rcrj.py —— v9.26 量程改造验收（老师 2026-11-02）

验收四件事：
 ① sRC 上限 0.6 → 6；sRJ 下限 0.05 → 0、默认 0.17 → 0.1（读数/双入口/R/P 一致）
 ② RC=6：场有限、ω 严格 = Ω₀/(ρ+r_c)^1.5（比 RC=0 慢 18.52 倍）、轨迹有界
 ③ 🔴 RJ=0：场处处有限（不是 NaN）、射流**精确关掉**（与 J=0 逐位相同）、轨迹不发散
 ④ 相似律：RC/RJ 都是长度量纲，面板 6 在 R=0.04（s=0.01）时实际生效 0.06
 ⑤ 显示层：ρmin/r_J 在 RJ=0 时印 '∞' 而不是 'Infinity'
"""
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
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'

JS = r"""
(function(){
  var out={ok:[],bad:[]};
  function A(c,m){(c?out.ok:out.bad).push(m);}
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var R=E.R, P=E.P;
  R.playing=false; R.breathing=false; R.autoRot=false;
  function setS(id,v){var e=document.getElementById(id);e.value=v;
    e.dispatchEvent(new Event('input',{bubbles:true}));}
  function g(){return E.mkGeo(R.manualLam||0,P.R);}

  /* ───────── ① 量程与默认值 ───────── */
  var sRC=document.getElementById('sRC'), sRJ=document.getElementById('sRJ');
  A(parseFloat(sRC.max)===6, '#sRC max = 6（实测 '+sRC.max+'）');
  A(parseFloat(sRC.min)===0, '#sRC min 仍为 0');
  A(parseFloat(sRJ.min)===0, '★ #sRJ min = 0（实测 '+sRJ.min+'，旧值 0.05）');
  A(Math.abs(parseFloat(sRJ.value)-0.1)<1e-12, '#sRJ 默认 value = 0.1（实测 '+sRJ.value+'）');
  A(document.getElementById('vRJ').textContent==='0.100',
    '#vRJ 读数 0.100（实测 '+document.getElementById('vRJ').textContent+'）');
  A(Math.abs(R.RJ-0.1)<1e-12, '★ R.RJ 默认 0.1（实测 '+R.RJ+'）');
  A(Math.abs(P.RJ-0.1)<1e-12, 'P.RJ 生效值 0.1（R=4 ⟹ s=1 不缩放）');

  /* ───────── ② RC = 6 ───────── */
  setS('sRC',6);
  A(Math.abs(R.RC-6)<1e-12, 'R.RC = 6（实测 '+R.RC+'）');
  A(Math.abs(P.RC-6)<1e-9, 'P.RC 生效值 6（s=1）');
  A(document.getElementById('vRC').textContent==='6.000',
    '#vRC 读数 6.000（实测 '+document.getElementById('vRC').textContent+'）');

  var gg=g(), o=[0,0,0], finite=true, amax=0;
  for(var i=0;i<240;i++){
    var rr=0.05+2.6*i/240, zz=-1.6+3.2*((i*37)%240)/240;
    E.fieldAt(gg,P,rr,1e-9,zz,0,o);
    if(!isFinite(o[0])||!isFinite(o[1])||!isFinite(o[2])){finite=false;break;}
    amax=Math.max(amax,Math.abs(o[0]),Math.abs(o[1]),Math.abs(o[2]));
  }
  A(finite, 'RC=6 全场扫描 240 点全部有限（max|v| = '+amax.toFixed(3)+'）');

  /* ω = (x·vy − y·vx)/ρ² ；解析 w = Ω₀/(ρ+r_c)^1.5（KDD=1,KRR=0） */
  function wOf(rho,z){
    var X=rho, Y=1e-9;
    E.fieldAt(gg,P,X,Y,z,0,o);
    return (X*o[1]-Y*o[0])/(X*X+Y*Y);
  }
  var w6=wOf(1.0,0.3), wAna6=P.OM0/Math.pow(1.0+P.RC,1.5);
  A(Math.abs(w6-wAna6)/wAna6<1e-9, 'RC=6 时 ω 解析吻合（实测 '+w6.toFixed(9)+' vs '+wAna6.toFixed(9)+'）');
  setS('sRC',0);
  var w0=wOf(1.0,0.3), wAna0=P.OM0/Math.pow(1.0+P.RC,1.5);
  A(Math.abs(w0-wAna0)/wAna0<1e-9, 'RC=0 时 ω 解析吻合（'+w0.toFixed(6)+'）');
  A(Math.abs(w0/w6-Math.pow(7,1.5))<1e-6, '★ RC 6→0 的 ω 比值 = 7^1.5 = '+Math.pow(7,1.5).toFixed(3)+
    '（实测 '+(w0/w6).toFixed(3)+' ⟹ 只变环向快慢，不改剖面）');

  /* 有界性：RC=6 跑 3000 步 */
  setS('sRC',6);
  var st=E.seed(0).slice(), rmax=0, okInt=true;
  for(var k=0;k<3000;k++){
    E.rk4(g(),P,st,0,2.2e-3);
    if(!isFinite(st[0])||!isFinite(st[1])||!isFinite(st[2])){okInt=false;break;}
    rmax=Math.max(rmax,Math.hypot(st[0],st[1]));
  }
  A(okInt && rmax<50, 'RC=6 积分 3000 步有界、无 NaN（ρmax = '+rmax.toFixed(4)+'，R='+P.R.toFixed(2)+'）');
  setS('sRC',0);

  /* ───────── ③ RJ = 0（关键：除零） ───────── */
  setS('sRJ',0);
  A(Math.abs(R.RJ)<1e-15, 'R.RJ = 0（实测 '+R.RJ+'）');
  A(Math.abs(P.RJ)<1e-15, 'P.RJ 生效值 0');

  var gg2=g(), bad=0, worst=0, vmax=0;
  for(var i2=0;i2<400;i2++){
    var r2=0.0+2.8*(i2%40)/40, z2=-1.8+3.6*Math.floor(i2/40)/10;
    E.fieldAt(gg2,P,r2,1e-12,z2,0,o);
    if(!isFinite(o[0])||!isFinite(o[1])||!isFinite(o[2])){bad++;continue;}
    vmax=Math.max(vmax,Math.abs(o[0]),Math.abs(o[1]),Math.abs(o[2]));
  }
  A(bad===0, '★ RJ=0：400 点（含 ρ=0 轴上的点）无一 NaN/Inf ⟹ 除零已挡住（max|v|='+vmax.toFixed(3)+'）');

  /* 射流精确关掉：RJ=0 & J=19.8  ≡  J=0 & RJ=0.1（逐位） */
  var pts=[[0.3,0.2,0.4],[1.1,-0.7,0.9],[0.02,0.03,-0.5],[2.0,1.4,1.2],[0.0,1e-12,0.7],[0.8,0.8,-1.1]];
  var keepJ=P.J, keepRJ=P.RJ, mx=0;
  var va=[];
  P.RJ=0; P.J=19.8;
  for(var q=0;q<pts.length;q++){E.fieldAt(gg2,P,pts[q][0],pts[q][1],pts[q][2],0,o);va.push([o[0],o[1],o[2]]);}
  P.RJ=0.1; P.J=0;
  var vb=[];
  for(var q2=0;q2<pts.length;q2++){E.fieldAt(gg2,P,pts[q2][0],pts[q2][1],pts[q2][2],0,o);vb.push([o[0],o[1],o[2]]);}
  for(var q3=0;q3<va.length;q3++) for(var c=0;c<3;c++) mx=Math.max(mx,Math.abs(va[q3][c]-vb[q3][c]));
  P.J=keepJ; P.RJ=keepRJ;
  A(mx<1e-12, '★ RJ=0 的场 ≡ 关射流场的逐点值（6 点 max|Δ| = '+mx.toExponential(2)+'）');

  /* 轨迹：RJ=0 & J=19.8 vs J=0 —— 3000 步逐位一致 */
  var sA=E.seed(0).slice(), sB=E.seed(0).slice(), dmx=0, okN=true;
  P.RJ=0; P.J=19.8;
  for(var k2=0;k2<3000;k2++) E.rk4(gg2,P,sA,0,2.2e-3);
  P.J=0; P.RJ=0.1;
  for(var k3=0;k3<3000;k3++) E.rk4(gg2,P,sB,0,2.2e-3);
  for(var c2=0;c2<3;c2++){
    if(!isFinite(sA[c2])) okN=false;
    dmx=Math.max(dmx,Math.abs(sA[c2]-sB[c2]));
  }
  P.J=keepJ; P.RJ=keepRJ;
  A(okN, 'RJ=0 时积分 3000 步不出 NaN');
  A(dmx<1e-15, '★ RJ=0 的轨迹 ≡ J=0 的轨迹（3000 步 max|Δ| = '+dmx.toExponential(2)+'）');

  /* ───────── ④ 相似律：长度量纲 ×s ───────── */
  var sR=document.getElementById('sR');
  setS('sRC',6); setS('sRJ',0.1); setS('sR',0.04);
  A(Math.abs(P.RC-0.06)<1e-9, 'R=0.04（s=0.01）时面板 RC=6 实际生效 0.06（实测 '+P.RC.toFixed(4)+'）');
  A(Math.abs(P.RJ-0.001)<1e-9, '同档面板 RJ=0.1 实际生效 0.001（实测 '+P.RJ.toFixed(5)+'）');
  setS('sR',4);
  A(Math.abs(P.RC-6)<1e-9 && Math.abs(P.RJ-0.1)<1e-9, 'R 回 4 后 RC/RJ 复原（6 / 0.1）');

  /* ───────── ⑤ 显示层 ───────── */
  A(typeof E.rjrel==='function', 'rjrel 格式化函数已导出（__egg.rjrel）');
  A(E.rjrel(Infinity)==='∞', 'ρmin/r_J = ∞ 时印「∞」（实测 '+E.rjrel(Infinity)+'）');
  A(E.rjrel(2.3456)==='2.35', '正常值仍印两位小数（'+E.rjrel(2.3456)+'）');
  return out;
})()
"""


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_rcrj_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1400,900', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(150):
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
        proc.terminate(); httpd.shutdown(); print('FAIL CDP'); return 1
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
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__exc': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:600]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(200):
        if ev('!!window.__egg && !!window.__egg.P && !!document.getElementById("sRJ")'):
            break
        time.sleep(0.25)
    else:
        print('FAIL 页面没就绪'); return 1

    r = ev(JS)
    if not isinstance(r, dict) or '__exc' in r:
        print('JS 异常：', r); ws.close(); proc.terminate(); httpd.shutdown(); return 1
    ok, bad = r.get('ok', []), r.get('bad', [])
    if 'fatal' in r:
        bad.append(r['fatal'])

    # ⑤ HUD「实际生效」要等一帧才刷新 ⟹ 单独一步、等一下再读
    ev("(function(){var e=document.getElementById('sRC');e.value=6;"
       "e.dispatchEvent(new Event('input',{bubbles:true}));return 1;})()")
    time.sleep(1.2)
    hud = ev("document.getElementById('hSim').innerHTML") or ''
    if isinstance(hud, str) and 'r<sub>c</sub> = 6.0000' in hud and 'r<sub>J</sub> = 0.1000' in hud:
        ok.append('HUD「实际生效」同步印 r_c = 6.0000 / r_J = 0.1000')
    else:
        bad.append('HUD 没同步（%s）' % (str(hud)[:160]))
    ev("(function(){var e=document.getElementById('sRC');e.value=0;"
       "e.dispatchEvent(new Event('input',{bubbles:true}));return 1;})()")

    for m in ok:
        print('  OK   ' + m)
    for m in bad:
        print('  FAIL ' + m)
    print('=' * 70)
    print('%d OK / %d FAIL' % (len(ok), len(bad)))
    ws.close(); proc.terminate(); httpd.shutdown()
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
