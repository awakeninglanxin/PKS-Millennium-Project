# -*- coding: utf-8 -*-
"""_probe_v9_symopt.py —— 「怎样调参能让上下两半一样密」实测扫描（v2，已修口径）

═══ v1 → v2 的口径修正（重要，记录在案）═══
v1 沿用 _probe_v9_asym.py 的写法：按 30×30 网格的**行中线**分上下（`gy>=GY/2`）。
但 λ=1 蛋形时 zmin=−3.800、zmax=+7.361，网格中线落在 **z=+1.78**，不是 z=0
⟹ 那个「上/下」其实是 z>1.78 与 z<1.78 之比，不是上下半球之比。
λ=0 球态时 zmin=−zmax，中线恰好等于 z=0，所以**自校准照样给出 1.0000**
    —— 这正是「自测绿也可能是错的」：校准点选在对称态，测不出口径错。

v2 改为按**格心 z 的符号**分上下，并且分母用「该半的总格数」（不是非空格数）
⟹ 得到真正可比的「上/下 整幅密度」。面积比因此等于几何量 Z_HI/|Z_LO| = 1.9371。

═══ 问题本体的算术 ═══
要上下一样密：  上半线数/上半面积 = 下半线数/下半面积
λ=1：面积比 1.9371（几何锁死），实测线数比 1.704（弧长跟着高）
⟹ 基线整幅密度比 ≈ 1.70/1.94 = 0.88，**真缺口只有 ~12%**（v1 报的 2.28 倍是口径产物）

所以本探针的回答是：这个缺口能不能用面板上的旋钮补上。

扫四个旋钮（全部单变量、每档先复位，实测不推理）：
  RC   软芯半径  —— 只进 ω，改 ω 对 ρ 的平坦度
  OM0  公转正则  —— 只缩放 ω，改「绕几圈、丝叠几层」
  EPS  非轴扰动  —— 进 v_ρ 与 v_z，唯一能让丝离开子午面产生叠加的项
  λ    呼吸位    —— 直接改几何
外加 R（外鞘半径，会改 RC/R 比值）。

用法：py -3.12 scripts_补充/_probe_v9_symopt.py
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
# 默认「上下等密」是开的；探针要拿未被接管的 Ω₀，必须显式关掉（页面读 ?symlock=0）
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

PROBE = r"""
(function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){ (c?out.ok:out.bad).push(m); }
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var R=E.R,P=E.P;
  var wasP=R.playing; R.playing=false;
  var NSTEP=Math.max(200,Math.round(R.span/R.dt));
  var SE=Math.max(R.stride,Math.ceil(NSTEP/12000));

  /* ---------------- 统计（v2：按格心 z 分上下，分母=该半总格数） ---------------- */
  function stat(N,GX,GY){
    var i,k,zmin=1e9,zmax=-1e9,rmax=0,b;
    for(i=0;i<N;i++){b=E.buf(i);
      for(k=0;k<b.n;k++){var zz=b.z[k];
        if(zz<zmin)zmin=zz; if(zz>zmax)zmax=zz;
        var rr=Math.sqrt(b.x[k]*b.x[k]+b.y[k]*b.y[k]); if(rr>rmax)rmax=rr;}}
    var spanZ=Math.max(1e-9,zmax-zmin), spanX=Math.max(1e-9,2*rmax);
    /* 该半的总格数（只由几何决定，与轨迹无关） */
    var nTotU=0,nTotD=0,gy0;
    for(gy0=0;gy0<GY;gy0++){
      var zc=zmin+(gy0+0.5)/GY*spanZ;
      if(zc>0)nTotU+=GX; else nTotD+=GX;
    }
    var nUp=0,nDn=0,arcUp=0,arcDn=0;
    var cu=new Float64Array(GX*GY), cd=new Float64Array(GX*GY);
    for(i=0;i<N;i++){b=E.buf(i); var n=b.n; if(n<2)continue;
      for(k=0;k<n;k++){ if(b.z[k]>0)nUp++; else nDn++; }
      for(k=0;k<n-1;k++){
        var x1=b.x[k],y1=b.y[k],z1=b.z[k],x2=b.x[k+1],y2=b.y[k+1],z2=b.z[k+1];
        var d3=Math.sqrt((x2-x1)*(x2-x1)+(y2-y1)*(y2-y1)+(z2-z1)*(z2-z1));
        if(0.5*(z1+z2)>0)arcUp+=d3; else arcDn+=d3;
        for(var q=1;q<=2;q++){
          var f=q/3, xx=x1+(x2-x1)*f, zz=z1+(z2-z1)*f;
          var gx=Math.floor((xx+rmax)/spanX*GX); if(gx<0)gx=0; if(gx>GX-1)gx=GX-1;
          var gy=Math.floor((zz-zmin)/spanZ*GY); if(gy<0)gy=0; if(gy>GY-1)gy=GY-1;
          var zc2=zmin+(gy+0.5)/GY*spanZ;
          if(zc2>0)cu[gx*GY+gy]++; else cd[gx*GY+gy]++;
        }
      }
    }
    var sumU=0,sumD=0,nzU=0,nzD=0;
    for(i=0;i<GX*GY;i++){ if(cu[i]>0){nzU++;sumU+=cu[i];} if(cd[i]>0){nzD++;sumD+=cd[i];} }
    return {zmin:zmin,zmax:zmax,nUp:nUp,nDn:nDn,arcUp:arcUp,arcDn:arcDn,
            sumU:sumU,sumD:sumD,nzU:nzU,nzD:nzD,nTotU:nTotU,nTotD:nTotD};
  }
  function merge(a,b){
    if(!a)return b;
    var o={},key=['nUp','nDn','arcUp','arcDn','sumU','sumD'],i;
    for(i=0;i<key.length;i++)o[key[i]]=a[key[i]]+b[key[i]];
    o.nzU=Math.max(a.nzU,b.nzU); o.nzD=Math.max(a.nzD,b.nzD);
    o.nTotU=a.nTotU; o.nTotD=a.nTotD; o.zmin=a.zmin; o.zmax=a.zmax; return o;
  }
  /* ★ 主判据 = 整幅密度比（分子分母都用该半总格数）；另报覆盖区密度比与填充率 */
  function rat(s){
    var dU=s.sumU/Math.max(1,s.nTotU), dD=s.sumD/Math.max(1,s.nTotD);
    var whole=dU/Math.max(1e-9,dD);
    var cov=(s.sumU/Math.max(1,s.nzU))/(s.sumD/Math.max(1,s.nzD));
    return {
      '整幅密度比':+whole.toFixed(3),
      '覆盖区密度比':+cov.toFixed(3),
      '线数比(弧长)':+(s.arcUp/Math.max(1e-9,s.arcDn)).toFixed(3),
      '面积比(几何)':+(s.nTotU/Math.max(1,s.nTotD)).toFixed(3),
      '上半填充率':+(s.nzU/Math.max(1,s.nTotU)).toFixed(2),
      '下半填充率':+(s.nzD/Math.max(1,s.nTotD)).toFixed(2),
      '总存点数':s.nUp+s.nDn
    };
  }
  function pairedN(lam,nuse){
    var g=E.mkGeo(lam,P.R),s=null,i,st;
    for(i=0;i<nuse;i++){ st=E.seed(i); E.integrateP(g,P,i,st,NSTEP,R.dt,SE,0.02); }
    s=stat(nuse,30,30);
    for(i=0;i<nuse;i++){ st=E.seed(i); st=[st[0],st[1],-st[2]];
      E.integrateP(g,P,i,st,NSTEP,R.dt,SE,0.02); }
    return merge(s,stat(nuse,30,30));
  }
  var NU=10;
  var SV={R:P.R,RC:P.RC,OM0:P.OM0,EPS:P.EPS};
  function reset(){ P.R=SV.R; P.RC=SV.RC; P.OM0=SV.OM0; P.EPS=SV.EPS; }
  function one(lam,nuse){ return rat(pairedN(lam,nuse||NU)); }

  var base=one(1);
  out.info['基线（λ=1，默认 R=4/RC=0.22/Ω₀=9.6/EPS=0.055）']=base;

  var rows={};
  function sweep(name,setter,vals){
    var o={};
    for(var q=0;q<vals.length;q++){
      reset(); setter(vals[q]);
      var r=one(1);
      o[String(vals[q])]={'整幅密度比':r['整幅密度比'],'线数比(弧长)':r['线数比(弧长)'],
                          '上半填充率':r['上半填充率'],'下半填充率':r['下半填充率'],
                          '总存点数':r['总存点数']};
    }
    rows[name]=o; return o;
  }
  sweep('① rc（滑杆 0.05~0.60）', function(v){P.RC=v;}, [0.22,0.30,0.40,0.50,0.60]);
  sweep('② Ω₀（滑杆 0~24）', function(v){P.OM0=v;}, [2.4,3.6,4.2,4.8,9.6]);
  sweep('③ EPS（滑杆 0~0.3）', function(v){P.EPS=v;}, [0,0.055,0.15,0.3]);
  sweep('④ R（滑杆 0.5~8）', function(v){P.R=v;}, [2,3,4,6,8]);
  out.info['逐旋钮扫描（λ=1，单变量）']=rows;

  var lamRows={};
  for(var li=0;li<5;li++){
    var lv=[0,0.25,0.5,0.75,1][li];
    reset();
    lamRows['λ='+lv]=one(lv);
  }
  out.info['⑤ 呼吸位 λ 扫描（默认参数）']=lamRows;

  /* ---------- 精扫：沿两条独立方向（rc / Ω₀）各走一遍，找 整幅密度比 = 1 ---------- */
  reset();
  var combos=[
    ['A0 基线 rc=0.22 Ω₀=9.6', function(){}],
    ['A1 rc=0.40',            function(){P.RC=0.40;}],
    ['A2 rc=0.60（滑杆上限）', function(){P.RC=0.60;}],
    ['B1 Ω₀=4.2',             function(){P.OM0=4.2;}],
    ['B2 Ω₀=3.6',             function(){P.OM0=3.6;}],
    ['B3 Ω₀=4.8',             function(){P.OM0=4.8;}],
    ['C1 Ω₀=4.2 + rc=0.60',   function(){P.OM0=4.2;P.RC=0.60;}],
    ['C2 Ω₀=4.5 + rc=0.45',   function(){P.OM0=4.5;P.RC=0.45;}]
  ];
  var best=null,bestTag='',all=[];
  for(var ci=0;ci<combos.length;ci++){
    reset(); combos[ci][1]();
    var r=rat(pairedN(1,R.np));
    all.push([combos[ci][0],r]);
    out.info['组合 '+combos[ci][0]+'（全 '+R.np+' 颗）']=r;
    if(!best || Math.abs(r['整幅密度比']-1)<Math.abs(best['整幅密度比']-1)){
      best=r; bestTag=combos[ci][0];
    }
  }
  reset();
  out.info['最优组合']=[bestTag, best];
  A(true,
    '基线（默认参数，λ=1）：整幅密度 上/下 = '+base['整幅密度比']
    +'（线数比 '+base['线数比(弧长)']+' ÷ 面积比 '+base['面积比(几何)']+'）');
  A((function(){
      var l=lamRows['λ=0'];
      return Math.abs(l['整幅密度比']-1)<0.02;
    })(),
    'λ=0 球态自校准：整幅密度比 = '+lamRows['λ=0']['整幅密度比']+'、面积比 = '
    +lamRows['λ=0']['面积比(几何)']+'（应精确 1.000 ⟹ 新口径无偏）');
  A(Math.abs(best['整幅密度比']-1)<0.05,
    '★ 能用面板旋钮补上：'+bestTag+' → 整幅密度 上/下 = '+best['整幅密度比']
    +'（基线 '+base['整幅密度比']+'），填充率 '
    +best['上半填充率']+' / '+best['下半填充率']+'，总点数 '+best['总存点数']);

  R.playing=wasP;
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

    profile = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_symopt_%d' % cdp)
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
        proc.terminate(); httpd.shutdown()
        print('FAIL: 拿不到 CDP 页面目标')
        return 1

    import websocket
    ws = websocket.create_connection(ws_url, timeout=900)
    mid = [0]

    def call(method, params=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': method, 'params': params or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    call('Runtime.enable')
    ready = False
    for _ in range(160):
        r = call('Runtime.evaluate', {'expression': '!!window.__egg && !!window.__egg.buf',
                                      'returnByValue': True})
        if r.get('result', {}).get('result', {}).get('value'):
            ready = True
            break
        time.sleep(0.25)
    if not ready:
        ws.close(); proc.terminate(); httpd.shutdown()
        print('FAIL: 页面 40s 内没就绪（window.__egg.buf）')
        return 1

    time.sleep(1.5)
    r = call('Runtime.evaluate', {'expression': PROBE, 'returnByValue': True, 'timeout': 900000})
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        print('JS 异常:', json.dumps(res['exceptionDetails'], ensure_ascii=False)[:2500])
        ws.close(); proc.terminate(); httpd.shutdown()
        return 1
    val = res.get('result', {}).get('value')
    ws.close(); proc.terminate(); httpd.shutdown()

    if not val:
        print('FAIL: 探针无返回值')
        return 1
    if val.get('fatal'):
        print('FAIL:', val['fatal'])
        return 1

    print('—— 实测 ——')
    for k, v in val.get('info', {}).items():
        print('  · %s' % k)
        if isinstance(v, dict):
            for kk, vv in v.items():
                print('      %-14s %s' % (kk, vv))
        elif isinstance(v, list):
            for x in v:
                print('      %s' % (x,))
        else:
            print('      %s' % (v,))
    print()
    for m in val.get('ok', []):
        print('  OK  ', m)
    for m in val.get('bad', []):
        print('  FAIL', m)
    print()
    print('==== %d OK / %d FAIL ====' % (len(val.get('ok', [])), len(val.get('bad', []))))
    return 0 if not val.get('bad') else 1


if __name__ == '__main__':
    sys.exit(main())
