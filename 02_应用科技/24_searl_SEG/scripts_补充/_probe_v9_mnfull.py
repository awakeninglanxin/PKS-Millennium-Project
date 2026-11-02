# -*- coding: utf-8 -*-
"""_probe_v9_mnfull.py —— v9.29【MN_FULL】单周期环验收（老师 2026-11-02 18:34）

七件事：
 ① 复选框存在、默认不勾、卡片默认不出现「单周期环」字样
 ② m=0 时勾选 ⟹ 自动取 m = round(τ/T_ρ)（夹 1..12），MN.on 变 true
 ③ 俯仰锁 90°、方位 0、平移 0、自转停、滑条同步
 ④ 严格正俯视判据：z 轴屏幕投影 = |cos(90°)| ≈ 6.1e-17（等轴测时是 0.816）
 ⑤ 实测：勾选后轨迹**绕 1 圈**（0.999~1.001）且瓣尖数 ≈ m
 ⑥ 取消勾选 ⟹ 视角逐项还原（el / az / zoom / pan / autoRot）
 ⑦ m 拉回 0 ⟹ 复选框自动弹起、视角还原
"""
import functools, http.server, json, os, socket, socketserver, subprocess, threading, time
import urllib.parse, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'

JS = r"""
(async function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){(c?out.ok:out.bad).push(m);}
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var R=E.R; R.breathing=false; R.autoRot=false;
  /* 🔴 与「初值分布」解耦（2026-11-02 20:2x）：
       v9.38 起默认档改为 0 = 赤道薄盘。薄盘种子贴在 ρ=0（极轴）与 z=0（赤道面）
       这两个**精确不变流形**上 ⟹ 粒子只能沿生成元走直线，方位向根本不绕 ⟹
       实测绕圈 30.3（应 1）、T_ρ 0.044 s（无物理意义）、瓣尖 0。
       m 芒要看的是方位向 m 重花纹，「能不能绕起来」是前提 ⟹ 探针自己钉死 2（双锥）。
       实测：不钉死时 21 OK / 4 FAIL；钉死后 25 OK / 0 FAIL（HEAD 双锥默认时同样 25/0）。 */
  if(E.seedMode()!==2) E.setSeedMode(2);
  var wait=function(ms){return new Promise(function(r){setTimeout(r,ms);});};
  function $(id){return document.getElementById(id);}
  function setS(id,v){var e=$(id);if(!e)return;e.value=v;
    e.dispatchEvent(new Event('input',{bubbles:true}));}
  function zProj(){return Math.abs(Math.cos(R.el*Math.PI/180));}

  /* ───────── ① 存在性 / 默认态 ───────── */
  var ck=$('ckMnFull');
  A(!!ck && ck.type==='checkbox', '① 复选框 #ckMnFull 存在');
  A(!!$('hFull'), '① 说明块 #hFull 存在');
  A(ck && !ck.checked, '① 默认不勾选');
  A($('mnCard').textContent.indexOf('单周期环')<0, '① 默认卡片里没有「单周期环」字样');

  /* 先把 m 归零，并记下原始视角 */
  E.setMn(0);
  setS('sR',0.04); setS('sJ',0); setS('sRC',0); setS('sNP',1);
  await wait(900);
  var R0={el:R.el,az:(function(){return 0;})(),zoom:R.zoom,panX:R.panX,panY:R.panY,
          autoRot:!!R.autoRot,span:R.span};
  out.info.before={el:R0.el,zoom:R0.zoom,panX:R0.panX,panY:R0.panY,span:R0.span,
                   zProj:zProj()};
  A(zProj()>0.7, '① 初始视角是等轴测（|cos(el)|='+zProj().toFixed(4)+' ≠ 0）');

  /* ───────── ②③④ 勾选 ───────── */
  ck.checked=true; ck.dispatchEvent(new Event('change',{bubbles:true}));
  await wait(1200);
  var q=E.mn();
  A(q.on===true, '② 勾选后 m 芒已接管（MN.on=true）');
  A(q.m>=1 && q.m<=12, '② 自动选的 m = '+q.m+' 落在 1..12');
  var guess=Math.max(1,Math.min(12,Math.round(R0.span/(q.T>0?q.T:3.179))));
  A(Math.abs(q.m-guess)<=1, '② m 与 round(τ/T_ρ) 一致（涨前 '+R0.span.toFixed(2)
    +'s / T_ρ '+q.T.toFixed(3)+'s ⟹ '+guess+'，实测 '+q.m+'）');
  A(Math.abs(R.el-90)<1e-9, '③ 俯仰锁 90°（实测 '+R.el+'）');
  A(Math.abs((R.panX||0))<1e-9 && Math.abs((R.panY||0))<1e-9, '③ 平移已清零');
  A(!R.autoRot, '③ 自转已停');
  A($('sEL') && Math.abs(parseFloat($('sEL').value)-90)<0.51, '③ #sEL 滑条同步到 90（'
    +($('sEL')?$('sEL').value:'缺')+'）');
  A(zProj()<1e-12, '④ 严格正俯视：z 轴屏幕投影 |cos90°| = '+zProj().toExponential(2)+'（<1e-12）');
  A($('mnCard').textContent.indexOf('单周期环')>=0, '③ 卡片出现「单周期环」状态行');

  /* ───────── ⑤ 实测绕圈 ───────── */
  var tr=E.trajOf(0), n=tr.length, phi=0, peaks=0, pr=null, prd=null;
  var prev=Math.atan2(tr[0][1],tr[0][0]);
  for(var i=1;i<n;i++){
    var a=Math.atan2(tr[i][1],tr[i][0]), da=a-prev;
    while(da> Math.PI)da-=2*Math.PI; while(da<-Math.PI)da+=2*Math.PI;
    phi+=da; prev=a;
    var rr=Math.hypot(tr[i][0],tr[i][1]);
    if(prd!==null&&prd>0&&rr-pr<0)peaks++;
    prd=rr-pr; pr=rr;
  }
  var turns=phi/(2*Math.PI);
  out.info.after={turns:turns,pts:n,peaks:peaks,extAt:q.extAt,m:q.m,el:R.el};
  A(Math.abs(turns-1)<2e-3, '⑤ 轨迹实测绕圈 = '+turns.toFixed(4)+'（=1，容差 2e-3）');
  A(Math.abs(peaks-q.m)<=1, '⑤ 实测瓣尖 '+peaks+' ≈ m='+q.m+'（首尾各算一次⟹+1 可接受）');
  A(q.extAt===q.m, '⑤ 标定窗口内瓣尖 extAt='+q.extAt+' = m');

  /* ───────── ⑥ 取消勾选 ⟹ 还原 ───────── */
  ck.checked=false; ck.dispatchEvent(new Event('change',{bubbles:true}));
  await wait(700);
  A(Math.abs(R.el-R0.el)<0.51, '⑥ 俯仰还原到 '+R0.el.toFixed(0)+'（实测 '+R.el+'）');
  A(Math.abs(R.zoom-R0.zoom)<1e-9, '⑥ 缩放还原（'+R.zoom+'）');
  A(Math.abs(R.panX-R0.panX)<1e-9 && Math.abs(R.panY-R0.panY)<1e-9, '⑥ 平移还原');
  A(zProj()>0.7, '⑥ 回到等轴测（|cos|='+zProj().toFixed(4)+'）');
  A($('mnCard').textContent.indexOf('单周期环')<0, '⑥ 卡片状态行已撤');

  /* ───────── ⑦ m 回 0 ⟹ 复选框自动弹起 ───────── */
  ck.checked=true; ck.dispatchEvent(new Event('change',{bubbles:true}));
  await wait(900);
  A(ck.checked===true, '⑦ 再次勾上（进 m 芒）');
  setS('sMN',0);                     /* 老师把 m 拉回 0 */
  await wait(900);
  A(ck.checked===false, '⑦ m→0 时复选框自动弹起');
  A(Math.abs(R.el-R0.el)<0.51, '⑦ 视角也跟着还原（'+R.el.toFixed(0)+'°）');

  return out;
})()
"""

def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

def main():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h); httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start(); time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_pmf%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(PAGE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1500,950',
                             '--force-device-scale-factor=1', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for tab in json.load(r):
                    if tab.get('type') == 'page': ws_url = tab['webSocketDebuggerUrl']
            if ws_url: break
        except Exception: pass
        time.sleep(0.2)
    import websocket
    ws = websocket.create_connection(ws_url, timeout=900); mid = [0]
    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]: return msg
    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': (res['exceptionDetails'].get('exception') or {}).get('description')}
        return res.get('result', {}).get('value')

    for _ in range(400):
        if ev("!!(window.__egg && window.__egg.R && window.__egg.mn)"): break
        time.sleep(0.15)
    for _ in range(400):
        w = ev("(function(){var w=document.getElementById('warm');return w?w.style.display:'';})()")
        if w in ('none', ''): break
        time.sleep(0.3)
    time.sleep(1.2)
    r = ev(JS)
    if not isinstance(r, dict):
        print('FATAL: 返回非对象', r); proc.terminate(); return
    if r.get('fatal') or r.get('__err'):
        print('FATAL:', r.get('fatal') or r.get('__err')); proc.terminate(); return
    for s in r['ok']:
        print('  OK   ', s)
    for s in r['bad']:
        print('  FAIL ', s)
    print(json.dumps(r.get('info', {}), ensure_ascii=False))
    print('%d OK / %d FAIL' % (len(r['ok']), len(r['bad'])))
    proc.terminate()

if __name__ == '__main__':
    main()
