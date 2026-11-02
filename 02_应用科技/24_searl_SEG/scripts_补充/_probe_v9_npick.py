# -*- coding: utf-8 -*-
"""_probe_v9_npick.py —— 「n 刀」可调选项卡 + 两处同阶

钉住六件事：
  ① #bladeNPick 有 8 个挡位（2/3/4/5/6/8/10/12 刀），文案与 data-nb 对得上
  ② 初始（未开）：8 个全带 dim，只有 n=3 带 on（唯一选中）
  ③ 点挡位 = 自动开刀瓣场（不用先找总开关）⟹ 滑条解禁、按钮文字变「开」
  ④ 🔴 两处同阶：点完 n 后 P.CN=1、bladeP().vrN === vzN === n、same=true
     并且用 fieldAt 实测 F(R_{2π/n}x) = R_{2π/n}F(x)（误差 <1e-9）
     —— 这是「vr 和 vz 同阶」最硬的证据，不是看文字标签
  ⑤ 关掉面板 ⟹ vz 回写死的 m=2（vzN=2、same=false），chips 变 dim 但仍标当前 n
  ⑥ 三档宽度下 chips 不越界

用法：py -3.12 scripts_补充/_probe_v9_npick.py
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
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

HEAD = r"""
(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var box=document.getElementById('bladeNPick');
  A(!!box,'容器 #bladeNPick 存在');
  if(!box) return out;

  /* ① 挡位数与文案 */
  var bs=box.getElementsByTagName('button');
  A(bs.length===8,'挡位按钮 8 个（实测 '+bs.length+'）');
  var want=[2,3,4,5,6,8,10,12], txtOk=true, dOk=true, i;
  for(i=0;i<bs.length&&i<8;i++){
    if((bs[i].getAttribute('data-nb')|0)!==want[i]) dOk=false;
    if(bs[i].textContent.replace(/\s/g,'')!==(want[i]+'刀')) txtOk=false;
  }
  A(dOk,'data-nb 依次 = 2/3/4/5/6/8/10/12');
  A(txtOk,'按钮文案依次 = 「2 刀 … 12 刀」');

  /* ② 初始态 */
  var onN=box.querySelectorAll('button.on').length;
  var dimN=box.querySelectorAll('button.dim').length;
  A(E.bladeOn()===false,'初始刀瓣场仍关（默认关，不做偷跑）');
  A(onN===1,'初始只有 1 个挡位高亮（实测 '+onN+'）');
  A(box.querySelector('button.on').getAttribute('data-nb')==='3','初始高亮在 3 刀（当前 NBL=3）');
  A(dimN===8,'初始 8 个挡位全带 dim（关态提示，实测 '+dimN+'）');
  out.info.init={on:onN,dim:dimN};

  /* 等变检验工具：F(R_θ x) 是否等于 R_θ F(x) */
  function rot(maxErr,n){
    var g=E.mkGeo(1,E.R.R), o=[0,0,0], q=[0,0,0], t=0.43;
    var th=2*Math.PI/n, c=Math.cos(th), s=Math.sin(th), worst=0, rho, cs, sn, xx, yy;
    for(var k=0;k<7;k++){
      var x=0.28+0.13*k, y=-0.22+0.09*k, z=0.13*k-0.3;
      E.fieldAt(g,E.P,x,y,z,t,o);
      xx=c*x-s*y; yy=s*x+c*y;
      E.fieldAt(g,E.P,xx,yy,z,t,q);
      var e1=Math.abs(q[0]-(c*o[0]-s*o[1]));
      var e2=Math.abs(q[1]-(s*o[0]+c*o[1]));
      var e3=Math.abs(q[2]-o[2]);
      var d=Math.max(e1,e2,e3); if(d>worst)worst=d;
    }
    return worst;
  }

  /* ③④ 逐个点挡位 */
  var plan=[5,2,3,4,6,8,12], ev={};
  for(i=0;i<plan.length;i++){
    var n=plan[i], b=box.querySelector('button[data-nb="'+n+'"]');
    b.click();
    var p=E.bladeP();
    var e=rot(1e-9,n); ev[n]=e;
    A(E.bladeOn()===true,'点「'+n+' 刀」后 bladeOn=true（自动开，不用先找总开关）');
    A(document.getElementById('btnBlade').textContent.indexOf('开')>=0,'n='+n+' 后总开关文字含「开」');
    A(document.getElementById('sNB').disabled===false,'n='+n+' 后刀数滑条已解禁');
    A(document.getElementById('vNB').textContent===String(n),'n='+n+' 后标签读数='+document.getElementById('vNB').textContent);
    A(p.CN===1,'n='+n+' 后 P.CN=1（vz 走 n 阶，不再走 m=2）');
    A(p.vrN===n&&p.vzN===n,'★ n='+n+' 两处同阶：vrN='+p.vrN+' / vzN='+p.vzN);
    A(p.same===true,'★ n='+n+' bladeP().same=true');
    A(e<1e-9,'★ n='+n+' 实测 F(R x)=R F(x)，最大误差 '+e.toExponential(2));
    var bl=box.querySelectorAll('button.on').length;
    var hit=box.querySelector('button.on');
    A(bl===1&&hit&&(hit.getAttribute('data-nb')|0)===n,'n='+n+' 高亮唯一且落在该挡位（on='+bl+'）');
  }
  out.info.rot=ev;

  /* 挡位外的值（滑条手输 7）：不强行塞进挡位，chips 全部取消高亮 */
  E.setBladeN(7);
  var p7=E.bladeP();
  A(p7.vrN===7&&p7.vzN===7&&p7.same===true,'setBladeN(7) 仍同阶（vrN/vzN=7）');
  A(box.querySelectorAll('button.on').length===0,'n=7 不在挡位里 ⟹ 无按钮高亮（不撒谎）');
  A(document.getElementById('vNB').textContent==='7','n=7 时标签读数=7');

  /* ⑤ 关掉 */
  E.setBlade(false);
  var p0=E.bladeP();
  A(E.bladeOn()===false,'关回去 bladeOn=false');
  A(p0.CN===0&&p0.vzN===2,'关态 vz 回写死的 m=2（vzN='+p0.vzN+'、same='+p0.same+'）');
  A(box.querySelectorAll('button.dim').length===8,'关态 8 个挡位重新变 dim');
  A(box.querySelectorAll('button.on').length===0,'关态不高亮（n=7 不在挡位里）');

  /* 重新点一次确认可反复进出 */
  box.querySelector('button[data-nb="4"]').click();
  var p4=E.bladeP();
  A(E.bladeOn()===true&&p4.vrN===4&&p4.vzN===4&&rot(1e-9,4)<1e-9,'关 → 再点「4 刀」：同阶 4、等变误差 '+(rot(1e-9,4)).toExponential(2));
  return out;
})()
"""


def main():
    tmp = os.path.join(os.environ['TEMP'], '_npick')
    os.makedirs(tmp, exist_ok=True)

    def fp():
        s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

    port, cdp = fp(), fp()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)

    prof = os.path.join(os.environ['TEMP'], '_npickp_%d' % cdp)
    # ⚠️ 不要 urllib.quote：它会把 '?' '=' 也编码成 %3F/%3D ⟹ 变成文件名字符串，
    #    Chrome 自己会处理中文路径，直接拼就行（旧探针同此口径）。
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1400,900', url],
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
        if ev('!!window.__egg && !!window.__egg.pickBladeN'):
            break
        time.sleep(0.25)
    else:
        print('FAIL 页面没就绪（或没有 pickBladeN）'); return 1

    ev("""(function(){var R=window.__egg.R;R.playing=false;R.breathing=false;R.autoRot=false;
       R.manual=true;R.manualLam=1;return 1;})()""")
    ev("window.__egg.setPanelOpen&&window.__egg.setPanelOpen(true)")
    time.sleep(0.6)

    st = ev(HEAD)
    ok = list(st.get('ok', [])) if isinstance(st, dict) else []
    bad = list(st.get('bad', [])) if isinstance(st, dict) else []
    if isinstance(st, dict) and 'fatal' in st:
        bad.append(st['fatal'])
    if isinstance(st, dict) and 'info' in st:
        print('初始 on/dim：', st['info'].get('init'))
        if st['info'].get('rot'):
            print('等变最大误差：', {k: '%.2e' % v for k, v in st['info']['rot'].items()})

    # ⑥ 三档宽度
    for W in (758, 1000, 1300):
        call('Emulation.setDeviceMetricsOverride', {'width': W, 'height': 900,
                                                    'deviceScaleFactor': 1, 'mobile': False})
        time.sleep(0.45)
        geo = ev("""(function(){
          var pb=document.getElementById('panelBody'), box=document.getElementById('bladeNPick');
          var r=pb.getBoundingClientRect(), b=box.getBoundingClientRect();
          return {inb:(b.left>=r.left-1&&b.right<=r.right+1), bw:b.width,
                  sw:document.body.scrollWidth, cw:document.body.clientWidth};
        })()""")
        if isinstance(geo, dict) and geo.get('inb') and geo['sw'] <= geo['cw'] + 1:
            ok.append('布局 %d px：chips 在面板内（宽 %.0f）、页面无横向滚动' % (W, geo['bw']))
        else:
            bad.append('布局 %d px：chips 越界或页面横向滚动 %s' % (W, str(geo)[:160]))
    call('Emulation.clearDeviceMetricsOverride', {})

    print('=' * 72)
    for m in ok:
        print('  OK   ' + m)
    for m in bad:
        print('  FAIL ' + m)
    print('=' * 72)
    print('%d OK / %d FAIL' % (len(ok), len(bad)))
    ws.close(); proc.terminate(); httpd.shutdown()
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
