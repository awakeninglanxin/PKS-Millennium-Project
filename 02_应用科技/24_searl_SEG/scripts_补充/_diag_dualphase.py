# -*- coding: utf-8 -*-
"""_diag_dualphase.py —— 双线相位差 Δφ 该取多少？扫出来看，不猜

老师 2026-11-02 新要求：相位差不应固定 90°，应「自动适应得到」，目标是让两族
合并成一个场 v₊ + v₋ = 2v_C；并且开「刀瓣场 · n 刀分化」后这个相位差会变。

先厘清一件事（否则目标函数写错方向）：
    同一点上 v₊ + v₋ ≡ 2v_C 是**恒等式**（v_σ = σ(v−v_C)+v_C）。
    所以"错位"改变的不是同点的和，而是「A 族在 φ 处的速度」与「B 族在 φ+Δφ 处、
    再转回 φ 的速度」之间的差。两个可测的量：
      D(Δφ) = ⟨|u − v₋(同点)|⟩                —— 离"完美合并成 2v_C"有多远（越小越好）
      S(Δφ) = ⟨|v₊ + u|⟩ / ⟨|v₊ + v₋|⟩         —— 合并后场强 / 理论下限 2|v_C|（越接近 1 越好）
    u = Rot(−Δφ)·v₋(Rot(Δφ)x)。

本脚本对四组参数各扫 72 档 Δφ（5°），并在 4 个时刻上取平均（谐波带 t）：
    A 默认（EPS=0.055，blade off）
    B EPS=0（纯可积核，谐波全关）—— 判定"平线"是否由谐波造成
    C 刀瓣开 n=3（BL=0.30）
    D 刀瓣开 n=4 / n=5
"""
import functools
import http.server
import json
import math
import os
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.request
import urllib.parse

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

SCAN = r"""(function(){
  var E=window.__egg, P=E.P, R=E.R;
  var g=E.mkGeo(0,P.R);
  var out1=[0,0,0], out2=[0,0,0];
  var Z=[0.6,1.2,1.8,2.4], ET=[0.30,0.60,0.85], NP=12, ND=72, TS=[0.0,0.7,1.5,2.3];
  function rhoe(z){return E.rhoeAt(g,z);}
  /* 取 v₊ 与 v₋（FLIP 切换，每档回读确认；applySim 会换 P，这里不调 applySim ⟹ P 稳定） */
  function getv(flip,x,y,z,t,o){ P.FLIP=flip?1:0; return E.fieldAt(g,P,x,y,z,t,o); }
  function rot(v,a){var c=Math.cos(a),s=Math.sin(a);
    return [v[0]*c+v[1]*s, -v[0]*s+v[1]*c, v[2]];}   /* Rot(−a) */
  var res={};
  function scan(tag){
    var cur=[], best1e9=1e9, bestD=0, bestS=0, worstS=1e9;
    for(var d=0; d<ND; d++){
      var a=d*Math.PI*2/ND, num=0, den=0, dsum=0, dden=0;
      for(var ti=0; ti<TS.length; ti++){
        var t=TS[ti];
        for(var iz=0; iz<Z.length; iz++){
          var z=Z[iz], re=rhoe(z); if(!(re>0))continue;
          for(var ie=0; ie<ET.length; ie++){
            for(var ip=0; ip<NP; ip++){
              var phi=ip/NP*Math.PI*2, rho=ET[ie]*re;
              var x=rho*Math.cos(phi), y=rho*Math.sin(phi);
              var vp=getv(0,x,y,z,t,out1).slice();
              var vn0=getv(1,x,y,z,t,out2).slice();
              /* B 族在 φ+Δφ 处（起点整体转过 Δφ），取它自己的场，再转回 φ */
              var c=Math.cos(a), s=Math.sin(a);
              var x2=x*c-y*s, y2=x*s+y*c;
              var vn=getv(1,x2,y2,z,t,out2).slice();
              var u=rot(vn,a);
              var sx=vp[0]+u[0], sy=vp[1]+u[1], sz=vp[2]+u[2];
              num+=Math.sqrt(sx*sx+sy*sy+sz*sz);
              var ax=vp[0]+vn0[0], ay=vp[1]+vn0[1], az=vp[2]+vn0[2];
              den+=Math.sqrt(ax*ax+ay*ay+az*az);
              var ex=u[0]-vn0[0], ey=u[1]-vn0[1], ez=u[2]-vn0[2];
              dsum+=Math.sqrt(ex*ex+ey*ey+ez*ez);
              dden+=Math.sqrt(vn0[0]*vn0[0]+vn0[1]*vn0[1]+vn0[2]*vn0[2])+1e-12;
            }
          }
        }
      }
      var S=den>0?num/den:1, D=dsum/dden;
      cur.push([d*5, +S.toFixed(5), +D.toFixed(5)]);
      if(D<best1e9){best1e9=D;bestD=d*5;}
      if(S>bestS)bestS=S;
      if(S<worstS)worstS=S;
    }
    res[tag]={tab:cur, bestDphi:bestD, bestD:+best1e9.toFixed(5),
              Smin:+worstS.toFixed(5), Smax:+bestS.toFixed(5)};
    P.FLIP=0;
  }
  var bak={BL:P.BL,EPS:P.EPS,NBL:P.NBL,KTZ:P.KTZ,CN:P.CN};
  /* A 默认 */
  P.BL=0; P.NBL=3; scan('A_default');
  /* B 关谐波 */
  P.EPS=0; scan('B_noEPS');
  P.EPS=bak.EPS;
  /* C/D 刀瓣 */
  P.BL=0.30; P.NBL=3; scan('C_blade3');
  P.NBL=4; scan('D_blade4');
  P.NBL=5; scan('E_blade5');
  P.BL=bak.BL; P.NBL=bak.NBL; P.KTZ=bak.KTZ; P.CN=bak.CN; P.EPS=bak.EPS; P.FLIP=0;
  return res;
})()"""


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_dp%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (
        port, urllib.parse.quote('黄金极限蛋外鞘_呼吸渐变动画.html'))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1200,800', url],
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

    for _ in range(200):
        if call('Runtime.evaluate', {'expression': '!!(window.__egg&&window.__egg.P)',
                                     'returnByValue': True}).get('result', {}).get(
                'result', {}).get('value'):
            break
        time.sleep(0.1)
    r = call('Runtime.evaluate', {'expression': SCAN, 'returnByValue': True, 'timeout': 550000})
    res = r.get('result', {}).get('result', {}).get('value')
    if not isinstance(res, dict):
        print('采集失败', str(r)[:400])
        proc.terminate(); httpd.shutdown(); return 1

    names = {'A_default': 'A 默认（EPS=.055，无刀瓣）', 'B_noEPS': 'B EPS=0（谐波全关）',
             'C_blade3': 'C 刀瓣 n=3（BL=.30）', 'D_blade4': 'D 刀瓣 n=4', 'E_blade5': 'E 刀瓣 n=5'}
    print('%-28s %-10s %-10s %-10s %-10s' % ('配置', '最优Δφ', 'D最小', 'S范围', 'S峰数'))
    for k in ['A_default', 'B_noEPS', 'C_blade3', 'D_blade4', 'E_blade5']:
        v = res.get(k)
        if not v:
            continue
        tab = v['tab']
        S = [x[1] for x in tab]
        # 数峰：局部极大且高于均值 0.5%
        mu = sum(S) / len(S)
        peaks = [i for i in range(len(S)) if S[i] > S[i - 1] and S[i] >= S[(i + 1) % len(S)]
                 and S[i] > mu * 1.005]
        print('%-28s %-10s %-10s %-10s %-10s' % (
            names[k], '%d°' % v['bestDphi'], '%.5f' % v['bestD'],
            '%.5f~%.5f' % (v['Smin'], v['Smax']), '%d（%s）' % (
                len(peaks), ','.join(str(tab[i][0]) + '°' for i in peaks[:8]))))

    print('\nΔφ 曲线（S：越小越接近理论下限 2|v_C|；D：越小越接近"完美合并"）')
    print('%-6s %s' % ('Δφ', ' '.join('%6d' % k[0] for k in res['A_default']['tab'][::6])))
    for k in ['A_default', 'B_noEPS', 'C_blade3', 'D_blade4', 'E_blade5']:
        v = res.get(k)
        if not v:
            continue
        print('S %-22s %s' % (k[:22], ' '.join('%6.3f' % x[1] for x in v['tab'][::6])))
        print('D %-22s %s' % (k[:22], ' '.join('%6.3f' % x[2] for x in v['tab'][::6])))

    proc.terminate(); httpd.shutdown()
    return 0


if __name__ == '__main__':
    sys.exit(main())
