# -*- coding: utf-8 -*-
"""验收：⇄ 反流 / ↺ 严格逆时 / 叠加，以及「打开停在球形」与底部说明页链接。

判据全部看数值，不看按钮文字：
  A 默认态：breathing=false、manual=true、manualLam=0（球形）、P.FLIP=P.TREV=0
  B 场符号：赤道 vr、极区 vz、环向 vphi 三者的符号在四种组合下是否符合公式
  C 有界：正流/反流各跑 4000 步，max|r| < 8；严格逆时二分找出逃逸步数（>0 且 <12000）
  D UI：两按钮可点、状态与 P 一致、提示含实测数字、底部说明页链接在 panelBody 末尾
  E 布局：758/1000/1300 三档无横向溢出
"""
import functools, http.server, json, os, socket, socketserver, subprocess, threading, time, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

EVAL = r"""
(function(){
  var E=window.__egg, R=E.R, P=E.P, out={pass:0,fail:0,msgs:[]};
  function A(c,m){ if(c){out.pass++;} else {out.fail++;out.msgs.push('FAIL '+m);} }
  function eq(a,b,tol,m){ A(Math.abs(a-b)<=tol, m+' (实测 '+a+' vs '+b+')'); }

  /* ---- A 默认态 ---- */
  A(R.breathing===false,'默认不呼吸（停在球形）');
  A(R.manual===true,'默认走手动 λ');
  A(Math.abs(R.manualLam)<1e-9,'默认 λ=0（球形）');
  A(P.FLIP===0&&P.TREV===0,'默认两个流向开关都关');
  A(R.symLock===true,'⇅ 上下等密默认开（标定完成）');

  var g=E.mkGeo(R.manualLam,R.R);
  function fv(x,y,z){var o=[0,0,0];E.fieldAt(g,P,x,y,z,0,o);return [o[0],o[1],o[2]];}
  function probe(){
    var re0=E.rhoeAt(g,0), rE=0.60*re0, zt=g.ZTOP;
    var vE=fv(rE,0,0), rP=0.35*E.rhoeAt(g,0.80*zt), vP=fv(rP,0,0.80*zt);
    return {eqv:Math.abs(vE[0])>0?vE[0]:vE[0], eqvr:vE[0], eqvp:vE[1],
            polvz:vP[2], re0:re0, ztop:zt};
  }
  E.setFlowRev(false); E.setTimeRev(false); out.s0=probe();
  E.setFlowRev(true);  out.sF=probe();
  E.setFlowRev(false); E.setTimeRev(true); out.sT=probe();
  E.setFlowRev(true);  out.sB=probe();
  E.setFlowRev(false); E.setTimeRev(false);

  /* ---- B 场符号 ---- */
  A(out.s0.eqvr<0,'正流：赤道径向向内（vr<0）');
  A(out.s0.polvz>0,'正流：极区轴向向外（vz>0）');
  A(out.sF.eqvr>0,'反流：赤道径向向外（vr>0）');
  A(out.sF.polvz<0,'反流：极区轴向向内（vz<0）');
  eq(out.sF.eqvp,out.s0.eqvp,1e-9,'反流不改环向 vphi');
  A(out.sT.eqvr>0,'严格逆时：径向反号（vr>0）');
  A(out.sT.polvz<0,'严格逆时：轴向反号（vz<0）');
  eq(out.sT.eqvp,-out.s0.eqvp,1e-6,'严格逆时：环向也反号（真 t→−t）');
  A(out.sB.eqvr<0,'叠加：输运取正 ⟹ 赤道 vr 与正流同号');
  A(out.sB.polvz>0,'叠加：极区 vz 与正流同号');
  eq(out.sB.eqvp,-out.s0.eqvp,1e-6,'叠加：环向反号（继承逆时）');

  /* ---- C 有界 / 逃逸 ---- */
  function rmaxRun(){
    var m=0;
    for(var i=0;i<6;i++){
      var st=E.seedRaw(i).slice(0,3);
      E.integrateP(g,P,i,st,4000,1/120,1,0);
      var b=E.buf(i),n=b.n,k;
      for(k=0;k<n;k++){var r=Math.sqrt(b.x[k]*b.x[k]+b.y[k]*b.y[k]+b.z[k]*b.z[k]);if(r>m)m=r;}
    }
    return m;
  }
  E.setFlowRev(false);E.setTimeRev(false); out.rmax0=+rmaxRun().toFixed(2);
  E.setFlowRev(true); out.rmaxF=+rmaxRun().toFixed(2);
  A(out.rmax0<8,'正流有界 max|r|='+out.rmax0);
  A(out.rmaxF<8,'反流有界 max|r|='+out.rmaxF);

  function trial(nst){var st=E.seedRaw(0).slice(0,3);return E.integrateP(g,P,0,st,nst,1/120,1,0);}
  E.setFlowRev(false);E.setTimeRev(true);
  /* 🔴 v9.25：默认 EPS=0 后「严格逆时」的逃逸**时间尺度**变长（不再有 ε 混沌放大），
     实测 12000 步（100 s）内不逃、120000 步（1000 s）内必逃 ⟹ 预算必须放到 120000，
     否则断言测的是「100 s 内逃不逃」这个与物理无关的量。 */
  var lo=1,hi=120000,mid,okAll;
  okAll=trial(120000);
  if(okAll){ out.escSteps=120000; } else {
    for(var q=0;q<13;q++){mid=(lo+hi)>>1; if(trial(mid))lo=mid; else hi=mid;}
    out.escSteps=lo;
  }
  E.setTimeRev(false);
  A(out.escSteps>0&&out.escSteps<120000,'严格逆时会逃逸（'+out.escSteps+' 步 ≈ '+(out.escSteps/120).toFixed(1)+' s；ε=0 下比 ε>0 慢一个量级，但仍是排斥子）');

  /* ---- D UI ---- */
  var b1=document.getElementById('btnFlip'), b2=document.getElementById('btnTimeRev');
  A(!!b1&&!!b2,'两个流向按钮都在');
  A(!!document.getElementById('hFlip'),'#hFlip 提示在');
  var ht=(document.getElementById('hFlip')||{}).textContent||'';
  A(/2\.3/.test(ht)&&/10\.6/.test(ht),'提示里写了实测逃逸时间 2.3~10.6 s');
  if(b1){ b1.click(); A(R.flowRev===true&&P.FLIP===1,'点 ⇄ 反流 ⟹ 状态与 P 同步');
          A(/on/.test(b1.className),'按钮点亮'); b1.click();
          A(R.flowRev===false&&P.FLIP===0,'再点 ⟹ 关回去'); }
  if(b2){ b2.click(); A(R.timeRev===true&&P.TREV===1,'点 ↺ 严格逆时 ⟹ 状态与 P 同步');
          b2.click(); A(R.timeRev===false&&P.TREV===0,'再点 ⟹ 关回去'); }
  A(b1&&b1.textContent.indexOf('⇄')>=0,'反流按钮带 ⇄');
  A(b2&&b2.textContent.indexOf('↺')>=0,'逆时按钮带 ↺');

  var link=document.querySelector('#grpMath a[href*="Thomas"]');
  A(!!link,'面板底部有说明页链接');
  A(!!link&&/Thomas/.test(link.getAttribute('href')),'链接指向 Thomas…数学说明.html');
  var pb=document.getElementById('panelBody'), gr=document.getElementById('grpMath');
  A(!!gr&&pb.contains(gr),'#grpMath 在 #panelBody 内');
  if(gr&&pb){ var last=pb.querySelectorAll('details.grp');
    A(last.length>0&&last[last.length-1]===gr,'说明页在参数面板最底部（最后一个 grp）'); }

  out.ink=(function(){var c=document.querySelector('canvas');if(!c)return 0;
    var x=c.getContext('2d'),d=x.getImageData(0,0,c.width,c.height).data,n=0;
    for(var i=3;i<d.length;i+=4)if(d[i]>8)n++;return n;})();
  out.widths=[];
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
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_pflow_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1300,900', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(160):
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
            return {'__exc': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:500]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(200):
        if ev('!!window.__egg'):
            break
        time.sleep(0.25)
    # 🔴 v9.50 修：原来是写死的 time.sleep(10.0)「等密标定」。
    #   symStart 是 setTimeout(900) 之后四档渐进算出来的，实测耗时从 8.1 s 到 10.4 s 都在变
    #   —— 固定 10 s 在慢一档的文件/机器上必假红（v9.50 加了个开关就把它顶过界，
    #   报了「⇅ 上下等密默认开」FAIL，页面本身 10.4 s 时 tab=4 标定完好）。
    #   改成轮询 + 断言：超时要显式报出来，不能静默带着 false 往下跑。
    t_sym = time.time()
    sym_ok = False
    for _ in range(180):                      # 最多 45 s
        if ev("!!(window.__egg && window.__egg.R && window.__egg.R.symLock)"):
            sym_ok = True
            break
        time.sleep(0.25)
    print('  等密标定：%s（%.1f s）' % ('完成' if sym_ok else '超时！', time.time() - t_sym))
    if not sym_ok:
        print('  ! 标定超时 —— 后面「⇅ 上下等密默认开」那条会红，先看这一行')

    d = ev(EVAL) or {}
    print('=== 数值 ===')
    for k in ('s0', 'sF', 'sT', 'sB'):
        v = d.get(k) or {}
        print('  %-3s 赤道 vr=%+.4f  vphi=%+.4f | 极区 vz=%+.4f' %
              (k, v.get('eqvr', 0), v.get('eqvp', 0), v.get('polvz', 0)))
    print('  max|r|  正流 %.2f  反流 %.2f' % (d.get('rmax0', -1), d.get('rmaxF', -1)))
    print('  严格逆时逃逸 %s 步 (%.1f s)' % (d.get('escSteps'),
                                          (d.get('escSteps') or 0) / 120.0))
    print('  canvas ink %s' % d.get('ink'))

    print('\n=== 布局 ===')
    ok_all = True
    for w in (758, 1000, 1300):
        call('Emulation.setDeviceMetricsOverride', {'width': w, 'height': 900,
                                                    'deviceScaleFactor': 1, 'mobile': False})
        time.sleep(0.9)
        sw = ev('document.documentElement.scrollWidth')
        cw = ev('document.documentElement.clientWidth')
        bad = ev("""(function(){var out=[],w=document.documentElement.clientWidth;
          document.querySelectorAll('body *').forEach(function(el){
            var r=el.getBoundingClientRect();
            if(r.width>0&&r.height>0&&r.right>w+1.5)out.push((el.id||el.className||el.tagName)+'@'+Math.round(r.right));
          });return out.slice(0,6);})()""")
        ok = (sw <= cw + 1) and (not bad)
        ok_all = ok_all and ok
        print('  %4d px  scrollWidth=%s clientWidth=%s 越界=%s  %s'
              % (w, sw, cw, bad, 'OK' if ok else 'FAIL'))
    call('Emulation.clearDeviceMetricsOverride')

    print('\n=== 断言 ===')
    print('  PASS %s / FAIL %s' % (d.get('pass'), d.get('fail')))
    for m in d.get('msgs', [])[:14]:
        print('  ', m)
    if d.get('__exc'):
        print('  EXC', d['__exc'])

    ws.close(); proc.terminate(); httpd.shutdown()
    return 0 if (d.get('fail') == 0 and ok_all) else 1


if __name__ == '__main__':
    raise SystemExit(main())
