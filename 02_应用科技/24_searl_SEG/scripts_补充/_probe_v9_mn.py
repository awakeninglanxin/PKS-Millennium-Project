# -*- coding: utf-8 -*-
"""_probe_v9_mn.py —— v9.27【m 芒通项】验收（老师 2026-11-02）

验收六件事：
 ① 默认 m=0：不接管、τ/Ω₀ 滑条可手调、卡片是灰的
 ② m=7：T_ρ 现测（不写死 3.179）、τ=7·T_ρ、Ω₀=2πk/C、两根滑条变 disabled、双线/呼吸自动关
 ③ 通项强判据：**Ω₀(panel) × m = 常数** ⟺ 每瓣都转 360/m 度（m 只改"均匀铺满"的份数）
 ④ 独立核验：另起一次积分数 ρ 极值个数，必须 ≈ m（瓣数不是靠公式自证）
 ⑤ 独立性：T_ρ 与 R、Ω₀ 无关（§1.4 解耦），与 J / σ 有关
 ⑥ m=0 回落：τ/Ω₀ 恢复手调值、双线/呼吸复原、disabled 解除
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
import urllib.parse
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'

JS = r"""
(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){(c?out.ok:out.bad).push(m);}
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var R=E.R, P=E.P;
  R.playing=false; R.breathing=false; R.autoRot=false;
  function setS(id,v){var e=document.getElementById(id);e.value=v;
    e.dispatchEvent(new Event('input',{bubbles:true}));}
  function $(id){return document.getElementById(id);}

  /* ───────── ① 默认 m=0 ───────── */
  A($('sMN') && parseFloat($('sMN').min)===0 && parseFloat($('sMN').max)===12
      && parseFloat($('sMN').step)===1, '#sMN 量程 0~12 步长 1（实测 '
      +($('sMN')?$('sMN').min+'~'+$('sMN').max+'/'+$('sMN').step:'缺')+'）');
  A($('mnCard').className.indexOf('dim')>=0, '默认卡片是灰的（未接管）');
  A(!$('sSP').disabled && !$('sOM').disabled, '默认 τ/Ω₀ 两根滑条可手调');
  A(E.mn().on===false, '默认 E.mn().on=false');

  /* τ 滑条量程必须与 MN_LO/MN_HI 一致 */
  A(parseFloat($('sSP').min)===2 && parseFloat($('sSP').max)===48,
    '#sSP 量程放开到 2~48（实测 '+$('sSP').min+'~'+$('sSP').max+'）');

  /* ───────── ② m=7 ───────── */
  var span0=R.span, om0=R.OM0, dual0=R.dualFlow;
  var t0=Date.now();
  setS('sMN',7);
  var ms=Date.now()-t0;
  var s7=E.mn();
  out.info.m7=s7;
  A(s7.on===true && s7.m===7, '★ m=7 已接管（on='+s7.on+' m='+s7.m+'，标定 '+ms+' ms）');
  A(s7.T>3.0 && s7.T<3.4, 'T_ρ 现测在 3.0~3.4 s（实测 '+s7.T.toFixed(4)+'，与旧实测 3.179 同量级）');
  A(Math.abs(s7.span - 7*s7.T)<1e-6, 'τ = 7·T_ρ = '+s7.span.toFixed(3)+' s');
  A(Math.abs(R.span - s7.span)<1e-6, 'R.span 已被写成 '+R.span.toFixed(3)+' s');
  A(Math.abs(R.OM0 - s7.panelOm)<1e-6, 'R.OM0 已被写成 '+R.OM0.toFixed(4));
  A(s7.panelOm>0 && s7.panelOm<24, 'Ω₀ 落在滑条量程 (0,24) 内');
  A($('sSP').disabled && $('sOM').disabled, '★ τ/Ω₀ 两根滑条已 disabled（m 接管）');
  A($('mnCard').className.indexOf('dim')<0, '卡片由灰转红（接管中）');
  A($('mnCard').innerHTML.indexOf('自动接管')>=0, '卡片写明「自动接管」');
  A($('mnCard').innerHTML.indexOf('双线并绕')>=0 && $('mnCard').innerHTML.indexOf('呼吸')>=0,
    '卡片标红了两项被自动关掉的东西');
  A(/^\d+ · /.test($('vMN').textContent), '读数显示 m（实测「'+$('vMN').textContent+'」）');

  /* 双线 / 呼吸必须已被关掉 */
  A(R.dualFlow===false, '双线并绕已自动关（原 '+dual0+'）');
  A(R.breathing===false, '呼吸已自动停');
  A(/关/.test($('btnDual').textContent), 'btnDual 文案同步为「关」');

  /* ───────── ③ 通项强判据：Ω₀·m = 常数 ───────── */
  var prod=[], spans=[], rowM=[];
  for(var m=1;m<=12;m++){
    setS('sMN',m);
    var q=E.mn();
    rowM.push({m:m,on:q.on,T:q.T,span:q.span,om:q.panelOm,ext:q.extAt});
    if(q.on){ prod.push(q.panelOm*m); spans.push(q.span); }
  }
  out.info.rows=rowM;
  A(prod.length===12, '★ m=1…12 十二档全部标定成功（'+prod.length+'/12）');
  if(prod.length===12){
    var pmin=Math.min.apply(null,prod), pmax=Math.max.apply(null,prod);
    out.info.prod=[pmin,pmax,(pmax-pmin)/pmin];
    A((pmax-pmin)/pmin < 0.06,
      '★ 通项判据 Ω₀·m = 常数：'+pmin.toFixed(4)+' ~ '+pmax.toFixed(4)
      +'（相对散布 '+((pmax-pmin)/pmin*100).toFixed(2)+'% < 6%）⟹ 每瓣都转 360/m 度');
    /* τ 必须严格 ∝ m */
    var ratio=[]; for(var i=0;i<rowM.length;i++) ratio.push(rowM[i].span/rowM[i].m);
    var rmin=Math.min.apply(null,ratio), rmax=Math.max.apply(null,ratio);
    out.info.Trho=[rmin,rmax];
    A((rmax-rmin)/rmin < 0.06,
      '★ 通项判据 τ/m = T_ρ 恒定：'+rmin.toFixed(4)+' ~ '+rmax.toFixed(4)+' s（相对散布 '
      +((rmax-rmin)/rmin*100).toFixed(2)+'%）');
    /* 量程都不越界 */
    var spanOK=true, omOK=true;
    for(var i2=0;i2<rowM.length;i2++){
      if(rowM[i2].span<2-1e-9||rowM[i2].span>48+1e-9) spanOK=false;
      if(rowM[i2].om<0||rowM[i2].om>24) omOK=false;
    }
    A(spanOK, 'm=1…12 的 τ 全部落在 2~48 s 量程内（m=1 最小、m=12 最大）');
    A(omOK, 'm=1…12 的 Ω₀ 全部落在 0~24 量程内');
  }

  /* ───────── ④ 独立核验：直接数 ρ 极值 ───────── */
  setS('sMN',7);
  var s7b=E.mn();
  (function(){
    var g=E.mkGeo(0,P.R), st=E.seedFor?E.seedFor(0):null;
    if(!st){ st=[E.R?0:0,0,0]; }
    var dt=Math.min(R.dt,2.2e-3), n=Math.round(s7b.span/dt);
    var st2=[st[0],st[1],st[2]];
    var pr=Math.sqrt(st2[0]*st2[0]+st2[1]*st2[1]), pd=null, cnt=0, last=-99;
    for(var i=0;i<n;i++){
      E.rk4(g,P,st2,i*dt,dt);
      var rho=Math.sqrt(st2[0]*st2[0]+st2[1]*st2[1]), dr=rho-pr;
      if(pd!==null && i-last>10 && ((pd>0&&dr<=0)||(pd<0&&dr>=0))){ cnt++; last=i; }
      pd=dr; pr=rho;
    }
    out.info.indep=cnt;
    out.info.indep_bra = +(cnt/2).toFixed(2);
    A(cnt/2>=6 && cnt/2<=8,
      '★ 独立复算：τ='+s7b.span.toFixed(2)+' s 内 ρ 极大 '+Math.ceil(cnt/2)+' 个 ⟹ 瓣尖 ≈ '
      +(cnt/2).toFixed(1)+'（目标 7，容差 ±1 是起点相位决定的，不是公式自证）');
  })();

  /* ───────── ⑤ T_ρ 的依赖关系 ───────── */
  setS('sMN',7); var sB=E.mn(); var Tbase=sB.T;
  out.info.Tbad=sB.Tbad;
  A(Math.abs(sB.Tbad/sB.T-1)>0.2,
    '★ 「2×不分类型相邻间隔」这个错算法给 '+sB.Tbad.toFixed(3)+' s，真值 '+sB.T.toFixed(3)
    +' s（偏差 '+((sB.Tbad/sB.T-1)*100).toFixed(0)+'%，方向随样本奇偶翻转）⟹ T_ρ 必须按**同类**极值取；'
    +'我第一版就是踩了这个坑（4.47 s，比真值大 41%）');
  setS('sR',0.08); E.mnApply(true); var TR=E.mn().T;
  A(Math.abs(TR-Tbase)/Tbase<0.01, 'T_ρ 与 R 无关：R=4→0.08 时 '+Tbase.toFixed(4)+'→'
    +TR.toFixed(4)+'（相对 '+(Math.abs(TR-Tbase)/Tbase*100).toFixed(3)+'% < 1%，相似律自相似）');
  setS('sR',4); E.mnApply(true);
  setS('sSG',0.5); E.mnApply(true); var Tsg=E.mn().T;
  out.info.T_sg=Tsg;
  A(Math.abs(Tsg-Tbase)/Tbase>0.02, 'T_ρ 依赖 σ（子午场变了）：σ=1 时 '+Tbase.toFixed(4)
    +' s → σ=0.5 时 '+Tsg.toFixed(4)+' s（差 '+((Tsg-Tbase)/Tbase*100).toFixed(1)
    +'%）⟹ 必须现测，不能写死 3.179');
  setS('sSG',1); E.mnApply(true); var Tback=E.mn().T;
  A(Math.abs(Tback-Tbase)<1e-6, '参数复原后 T_ρ 回到 '+Tback.toFixed(4)+'（标定可重复）');

  /* ───────── ⑥ m=0 回落 ───────── */
  setS('sMN',0);
  A(E.mn().on===false, 'm=0 ⟹ 解除接管');
  A(!$('sSP').disabled && !$('sOM').disabled, 'τ/Ω₀ 滑条解除 disabled');
  A($('mnCard').className.indexOf('dim')>=0, '卡片回到灰色');
  A(Math.abs(R.span-span0)<1e-6, 'τ 恢复手调值 '+span0.toFixed(2)+' s（实测 '+R.span.toFixed(2)+'）');
  A(Math.abs(R.OM0-om0)<1e-6, 'Ω₀ 恢复手调值 '+om0.toFixed(2)+'（实测 '+R.OM0.toFixed(2)+'）');
  A(R.dualFlow===dual0, '双线并绕状态恢复（'+dual0+'）');
  return out;
})()
"""


def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_mn%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(PAGE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1600,1000',
                             '--force-device-scale-factor=1', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for tab in json.load(r):
                    if tab.get('type') == 'page':
                        ws_url = tab['webSocketDebuggerUrl']
            if ws_url:
                break
        except Exception:
            pass
        time.sleep(0.2)
    import websocket
    ws = websocket.create_connection(ws_url, timeout=600)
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
            return {'__err': (res['exceptionDetails'].get('exception') or {}).get('description')}
        return res.get('result', {}).get('value')

    errs = []
    call('Runtime.enable')
    call('Log.enable')
    for _ in range(400):
        if ev("!!(window.__egg && window.__egg.R && window.__egg.mn)"):
            break
        time.sleep(0.15)
    # 预热必须结束
    for _ in range(300):
        w = ev("(function(){var w=document.getElementById('warm');return w?w.style.display:'';})()")
        if w in ('none', ''):
            break
        time.sleep(0.3)
    time.sleep(1.0)

    r = ev(JS)
    if not isinstance(r, dict):
        print('JS 返回异常：', r)
        proc.terminate()
        return 1
    if 'fatal' in r or '__err' in r:
        print('FATAL:', r.get('fatal') or r.get('__err')); proc.terminate(); return 1
    for m in r.get('ok', []):
        print('  OK   ' + m)
    for m in r.get('bad', []):
        print('  FAIL ' + m)
    info = r.get('info', {})
    if 'rows' in info:
        print('\n  m=1…12 明细（T_ρ / τ / Ω₀ / 实测极值数）：')
        for q in info['rows']:
            print('    m=%-2d on=%-5s T=%.4f  τ=%6.2f  Ω₀=%8.4f  极值=%d  Ω₀·m=%.4f'
                  % (q['m'], q['on'], q['T'], q['span'], q['om'], q.get('ext', -1), q['om'] * q['m']))
    print('\n  %d OK / %d FAIL' % (len(r.get('ok', [])), len(r.get('bad', []))))
    print('  info:', json.dumps({k: v for k, v in info.items() if k != 'rows'}, ensure_ascii=False))
    proc.terminate()
    return 0 if not r.get('bad') else 1


if __name__ == '__main__':
    raise SystemExit(main())
