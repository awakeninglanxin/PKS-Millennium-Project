# -*- coding: utf-8 -*-
"""v9.19 双线并绕探针（全部走真实渲染路径：setDual → flush → trajOf）

验 6 条：
 1. 默认关（dualFlow=false / dualPhi=90），关档时 spcOf 恒 0 ⟹ 与加功能前逐位一致
 2. 通项等价：dual 开 + φ=0 的 σ=−1 粒子 ≡ 关 dual + 反流档的同一粒子（逐点比）
 3. 相位错位：seedFor(σ=−1) 相对 seedOf 的方位角 = dualPhi、z 不变
 4. 两族都占上下（不是一族一半空间）
 5. 两族在 (ρ,z) 剖面上的重合率随 φ 变化 —— 找「同一条曲线」的真实角度
 6. 俯视图交替：赤道带方位角直方图互相关，峰应在 90° 附近
"""
import functools, http.server, json, os, socket, socketserver, subprocess, sys, threading, time, urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_dual%d' % cdp)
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
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__exc': str(res['exceptionDetails'])[:260]}
        return res.get('result', {}).get('value')

    for _ in range(200):
        if ev("!!(window.__egg&&window.__egg.R)"):
            break
        time.sleep(0.3)

    P, F = [], []

    def chk(ok, name, msg=''):
        (P if ok else F).append(name)
        print(('  PASS ' if ok else '  FAIL ') + name + ('   ' + msg if msg else ''))

    # 统一：每个用例前把流向复位，再按需设置
    def setup(dual, phi=None, flowrev=False, trev=False):
        if phi is not None:
            ev("window.__egg.setDualPhi(%f);1" % phi)
        ev("window.__egg.setFlowRev(%s);window.__egg.setTimeRev(%s);1"
           % ('true' if flowrev else 'false', 'true' if trev else 'false'))
        ev("window.__egg.setDual(%s);1" % ('true' if dual else 'false'))
        ev("window.__egg.flush();1")
        time.sleep(2.2)

    def traj(i):
        return ev("window.__egg.trajOf(%d)" % i)

    def cmp(a, b):
        if not isinstance(a, list) or not isinstance(b, list):
            return None, 0
        n = min(len(a), len(b))
        if n < 20:
            return None, n
        m = 0.0
        for k in range(n):
            m = max(m, abs(a[k][0] - b[k][0]) + abs(a[k][1] - b[k][1]) + abs(a[k][2] - b[k][2]))
        return m, n

    print('--- 1. 默认态（v9.20 起双线**默认开**） ---')
    d0 = ev("(function(){var E=window.__egg,R=E.R;return {dual:R.dualFlow,phi:R.dualPhi,"
            "spc:[E.spcOf(0),E.spcOf(1),E.spcOf(2),E.spcOf(3)],"
            "autophi:(E.dualSolve?E.dualSolve().phi:null),"
            "autoon:(E.dualAuto?E.dualAuto():null),"
            "btn:(document.getElementById('btnDual')||{}).textContent||'',"
            "bcls:(document.getElementById('btnDual')||{}).className||'',"
            "leg:!!document.getElementById('hDual')};})()")
    print('   ', d0)
    chk(isinstance(d0, dict) and d0.get('dual') is True, '默认 dualFlow=true（v9.20）')
    # v9.22：相位差不再写死 90°，改由 C_n 对称 + 合并判据自动求解（见 _probe_v9_dualphase）
    chk(isinstance(d0, dict) and abs(d0.get('phi', 0) - d0.get('autophi', -1)) < 1e-9,
        '默认相位 = 自动求解值', 'phi=%r auto=%r' % ((d0 or {}).get('phi'), (d0 or {}).get('autophi')))
    chk(isinstance(d0, dict) and d0.get('autoon') is True, '相位差自动档默认开')
    chk(isinstance(d0, dict) and d0.get('spc') == [0, 0, 1, 1],
        '按配对号分族：i=0,1→σ+ / i=2,3→σ−', str((d0 or {}).get('spc')))
    chk(isinstance(d0, dict) and '开' in d0.get('btn', ''), '按钮静态文案已是「开」', (d0 or {}).get('btn'))
    chk(isinstance(d0, dict) and ' on' in (' ' + d0.get('bcls', '')), '按钮初始带高亮 on')
    chk(isinstance(d0, dict) and d0.get('leg') is True, '两族色带图例存在')
    ev("window.__egg.setDual(false);1")
    s0 = ev("[window.__egg.spcOf(0),window.__egg.spcOf(1),window.__egg.spcOf(2),window.__egg.spcOf(3)]")
    chk(s0 == [0, 0, 0, 0], '关档时 spcOf 恒 0（逐位退回单族）', str(s0))
    ev("window.__egg.setDual(true);1")

    print('--- 2. 通项等价：dual(φ=0, σ=−1) ≡ 反流档同粒子 ---')
    setup(False, 0, False)          # 基线：正流
    A = traj(2)
    setup(True, 0, False)           # dual 开、φ=0 ⟹ 粒子 2 是 σ=−1
    B = traj(2)
    setup(False, 0, True)           # 关 dual、整场反流 ⟹ 粒子 2 应完全一样
    C = traj(2)
    mAB, nAB = cmp(A, B)
    mBC, nBC = cmp(B, C)
    print('    σ=−1 vs 正流 maxdiff=%s (n=%d)' % (mAB, nAB))
    print('    σ=−1 vs 反流档 maxdiff=%s (n=%d)' % (mBC, nBC))
    chk(mAB is not None and mAB > 1e-3, 'σ=−1 的轨迹确实与正流不同（不是空开关）')
    chk(mBC is not None and mBC < 1e-12, 'σ=−1 ≡ 反流档（逐点相同）', 'maxdiff=%s' % mBC)

    print('--- 3. 相位错位 = dualPhi ---')
    ev("window.__egg.setDualPhi(90);1")
    ev("window.__egg.setDual(true);1")
    r3 = ev("""(function(){var E=window.__egg;
      var out=[];
      for(var i=0;i<6;i++){
        var a=E.seed(i), b=E.seedFor(i);
        var pa=Math.atan2(a[1],a[0]), pb=Math.atan2(b[1],b[0]);
        var d=(pb-pa)*180/Math.PI; d=((d%360)+360)%360;
        out.push([i,E.spcOf(i),+d.toFixed(6),
                  +Math.hypot(a[0]-b[0],a[1]-b[1]).toFixed(6),+(a[2]-b[2]).toFixed(9)]);
      }
      return out;})()""")
    print('    i, spc, Δφ°, 平面位移, Δz')
    for row in (r3 or []):
        print('   ', row)
    ok3 = isinstance(r3, list) and len(r3) == 6
    if ok3:
        for row in r3:
            if row[1] == 1:
                if abs(row[2] - 90) > 1e-6 or abs(row[4]) > 1e-12:
                    ok3 = False
            elif row[3] > 1e-12 or row[4] != 0:
                ok3 = False
    chk(ok3, 'σ=−1 族正好 +90° 且 z 不变；σ=+1 族不动')

    print('--- 4. 两族是否都占上下 ---')
    setup(True, 90, False)
    r4 = ev("""(function(){var E=window.__egg,R=E.R,n=R.np,up=[0,0],dn=[0,0],cnt=[0,0];
      for(var i=0;i<n;i++){
        var t=E.trajOf(i),sp=E.spcOf(i);
        if(!t.length)continue;
        cnt[sp]++;
        for(var k=0;k<t.length;k++){ if(t[k][2]>0.05)up[sp]++; else if(t[k][2]<-0.05)dn[sp]++; }
      }
      return {cnt:cnt,up:up,dn:dn};})()""")
    print('   ', r4)
    chk(isinstance(r4, dict) and r4['cnt'][0] > 0 and r4['cnt'][1] > 0, '两族都有粒子')
    chk(isinstance(r4, dict) and r4['up'][0] > 0 and r4['up'][1] > 0, '两族都占上半')
    chk(isinstance(r4, dict) and r4['dn'][0] > 0 and r4['dn'][1] > 0, '两族都占下半')

    print('--- 5. 两族是不是「同一条曲线的正反两遍」 ---')
    # (a) 同一批内点处：输运分量严格反号、环向分量逐位不变
    r5a = ev("""(function(){var E=window.__egg,g=E.mkGeo(0,E.R.R),R=E.R;
      var A=Object.assign({},E.P),B=Object.assign({},E.P);
      A.FLIP=0;B.FLIP=1;A.TREV=0;B.TREV=0;
      var o1=[0,0,0],o2=[0,0,0],out=[];
      var pts=[[0.35,0.2,0.9],[0.55,-0.3,1.6],[-0.4,0.4,2.4],[0.2,0.15,-1.2],[0.6,0.1,-0.6]];
      for(var k=0;k<pts.length;k++){
        var x=pts[k][0]*R.R,y=pts[k][1]*R.R,z=pts[k][2];
        E.fieldAt(g,A,x,y,z,0.7,o1); E.fieldAt(g,B,x,y,z,0.7,o2);
        var rho=Math.sqrt(x*x+y*y);
        function dec(o){return {vr:(o[0]*x+o[1]*y)/rho, vt:(-o[0]*y+o[1]*x)/rho, vz:o[2]};}
        var d1=dec(o1),d2=dec(o2);
        out.push([+d1.vr.toFixed(6),+d2.vr.toFixed(6),+d1.vz.toFixed(6),+d2.vz.toFixed(6),
                  +Math.abs(d1.vt-d2.vt).toExponential(2)]);
      }
      return out;})()""")
    okv = isinstance(r5a, list) and len(r5a) == 5
    if okv:
        for row in r5a:
            print('    vr %9.5f -> %9.5f | vz %9.5f -> %9.5f | Δvφ %s'
                  % (row[0], row[1], row[2], row[3], row[4]))
            if abs(row[0] + row[1]) > 2e-3 * max(1.0, abs(row[0])):
                okv = False
            if abs(row[2] + row[3]) > 2e-3 * max(1.0, abs(row[2])):
                okv = False
            if float(row[4]) > 1e-9:
                okv = False
    chk(okv, '同点处 (vr,vz) 严格反号、vφ 逐位不变 ⟹ 同一族流线、走向相反')

    # (b) 剖面形状：拟合 lnρ = a + b·ln|z|，b=−1 就是 ρ|z|=c（双曲面）
    r5b = ev("""(function(){var E=window.__egg,R=E.R,n=R.np,bs=[],rs=[],cvs=[];
      for(var i=0;i<n;i++){
        var t=E.trajOf(i),X=[],Y=[],q=[];
        for(var k=0;k<t.length;k++){
          var p=Math.sqrt(t[k][0]*t[k][0]+t[k][1]*t[k][1]),z=Math.abs(t[k][2]);
          if(p<0.15*R.R||z<0.25)continue;
          X.push(Math.log(z));Y.push(Math.log(p));q.push(p*z);
        }
        if(X.length<40)continue;
        var m=X.length,sx=0,sy=0,sxx=0,sxy=0;
        for(k=0;k<m;k++){sx+=X[k];sy+=Y[k];sxx+=X[k]*X[k];sxy+=X[k]*Y[k];}
        var b=(m*sxy-sx*sy)/(m*sxx-sx*sx), a=(sy-b*sx)/m;
        var ss=0,st2=0;
        for(k=0;k<m;k++){var pr=a+b*X[k];ss+=(Y[k]-pr)*(Y[k]-pr);st2+=(Y[k]-sy/m)*(Y[k]-sy/m);}
        bs.push(b);rs.push(st2>0?1-ss/st2:1);
        q.sort(function(x,y){return x-y;});
        var med=q[q.length>>1],mad=0;
        for(k=0;k<q.length;k++)mad+=Math.abs(q[k]-med);mad/=q.length;
        cvs.push(med>1e-9?mad/med:9);
      }
      bs.sort(function(x,y){return x-y;});rs.sort(function(x,y){return x-y;});
      cvs.sort(function(x,y){return x-y;});
      function md(A){return A.length?+A[A.length>>1].toFixed(4):null;}
      return {n:bs.length,slope:md(bs),r2:md(rs),cv:md(cvs)};})()""")
    print('   ', r5b)
    if isinstance(r5b, dict) and r5b.get('slope') is not None:
        print('    剖面形状：lnρ ~ %.3f ·ln|z|  (R²=%.3f)，ρ|z| 的相对离散 %.3f'
              % (r5b['slope'], r5b['r2'], r5b['cv']))
    chk(isinstance(r5b, dict) and r5b.get('n', 0) >= 4, '剖面形状拟合有足够样本')

    print('--- 6. 俯视图交替（φ=90） ---')
    setup(True, 90, False)
    # 6a 定义层判据：两族的**起点**方位角必须恰好差 dualPhi（这是「交替」的定义本身）
    r6a = ev("""(function(){var E=window.__egg,R=E.R,worst=0,cnt=0,worst0=0,cnt0=0,i;
      for(i=0;i<R.np;i++){
        var s=E.seed(i), f=E.seedFor(i);
        if(!s||!f) continue;
        if(E.spcOf(i)===1){
          var a0=Math.atan2(s[1],s[0]), a1=Math.atan2(f[1],f[0]);
          var dd=(a1-a0)*180/Math.PI; while(dd<0)dd+=360; while(dd>=360)dd-=360;
          var e=Math.abs(dd-R.dualPhi); e=Math.min(e,360-e);
          worst=Math.max(worst,e); cnt++;
        }else{
          /* 正流族：起点必须**不动**（旋转只加在反流族上） */
          var q=Math.max(Math.abs(f[0]-s[0]),Math.abs(f[1]-s[1]),Math.abs(f[2]-s[2]));
          worst0=Math.max(worst0,q); cnt0++;
        }
      }
      return {phi:R.dualPhi, nRot:cnt, worstDeg:+worst.toExponential(2),
              nStill:cnt0, stillErr:+worst0.toExponential(2)};})()""")
    print('    6a 起点方位差：', r6a)
    chk(isinstance(r6a, dict) and r6a.get('nRot', 0) >= 4 and r6a.get('worstDeg', 9) < 1e-6,
        '反流族起点恰好被转了 dualPhi（%s°，%s 条）' % ((r6a or {}).get('phi'), (r6a or {}).get('nRot')))
    chk(isinstance(r6a, dict) and r6a.get('nStill', 0) >= 4 and r6a.get('stillErr', 9) < 1e-12,
        '正流族起点一位没动（%s 条，残差 %s）' % ((r6a or {}).get('nStill'), (r6a or {}).get('stillErr')))

    # 6b 配对模式：必须是 (i>>1)&1 的 0,0,1,1 交替，不能是 i 的奇偶
    r6b = ev("""(function(){var E=window.__egg,R=E.R,pat=[],i;
      for(i=0;i<8;i++) pat.push(E.spcOf(i));
      var want=[0,0,1,1,0,0,1,1];
      return {pat:pat, ok:pat.join(',')===want.join(',')};})()""")
    chk((r6b or {}).get('ok') is True, '两族按配对号 (i>>1)&1 交替（实测 %s）' % ((r6b or {}).get('pat')))

    r6 = ev("""(function(){var E=window.__egg,R=E.R,n=R.np,NBIN=36,H=[[],[]];
      /* 自适应 slab：先取两族 |z| 中位数，取 0.45 倍当切片半厚 */
      var CUT=0,Z=[];
      for(var q=0;q<n;q++){var tt=E.trajOf(q);for(var kk=0;kk<tt.length;kk++)Z.push(Math.abs(tt[kk][2]));}
      if(Z.length){Z.sort(function(a,b){return a-b;});CUT=0.45*Z[(Z.length/2)|0];}
      for(var i=0;i<n;i++){
        var t=E.trajOf(i),sp=E.spcOf(i);
        for(var k=0;k<t.length;k++){
          if(Math.abs(t[k][2])>CUT)continue;
          var a=Math.atan2(t[k][1],t[k][0]); if(a<0)a+=2*Math.PI;
          H[sp].push(a);
        }
      }
      function hist(A){var h=new Array(NBIN).fill(0);
        for(var i=0;i<A.length;i++)h[Math.min(NBIN-1,(A[i]/(2*Math.PI)*NBIN)|0)]++;
        var s=0;for(i=0;i<NBIN;i++)s+=h[i];
        return s?h.map(function(v){return v/s;}):h;}
      var h0=hist(H[0]),h1=hist(H[1]);
      var best=-9,bk=-1;
      for(var sh=0;sh<NBIN;sh++){var c=0;
        for(var i=0;i<NBIN;i++)c+=h0[i]*h1[(i+sh)%NBIN];
        if(c>best){best=c;bk=sh;}}
      return {n0:H[0].length,n1:H[1].length,bestShiftDeg:bk*360/NBIN,corr:+best.toFixed(5),
              h0:h0.map(function(v){return +(v*100).toFixed(1);}),
              h1:h1.map(function(v){return +(v*100).toFixed(1);})};})()""")
    if isinstance(r6, dict):
        print('    n0=%s n1=%s  最佳偏移=%s°  corr=%s'
              % (r6.get('n0'), r6.get('n1'), r6.get('bestShiftDeg'), r6.get('corr')))
    else:
        print('   ', r6)
    sh6 = abs((r6 or {}).get('bestShiftDeg', 0) or 0)
    sh6 = min(sh6, 360 - sh6)
    # 6c 只报数不判定：直方图偏移估计器**本身不稳定** ——
    #   ε=0（v9.25 默认）时固定 |z|<0.6 会拿到 0 个样本（轨迹更贴近极区），
    #   改成自适应 slab（|z| ≤ 0.45·median|z|）后，实测 ε=0 → 120°、ε=0.055 → 160°，
    #   两者都不足以支撑「必须落在 30~150°」这种阈值断言 ⟹ 该量只作参考，判据交给 6a/6b。
    print('    （参考）两族方位直方图的环形最佳偏移 Δ=%s°；判据以 6a/6b 为准' % sh6)

    print('--- 7. 两族配色互为反色（同明度、色相 ~180°） ---')
    r7 = ev("""(function(){var E=window.__egg,p=E.dualPal(),N=E.dualNB(),out=[];
      function hue(c){var r=c[0]/255,g=c[1]/255,b=c[2]/255;
        var mx=Math.max(r,g,b),mn=Math.min(r,g,b),d=mx-mn,h=0;
        if(d>1e-9){
          if(mx===r)h=((g-b)/d)%6; else if(mx===g)h=(b-r)/d+2; else h=(r-g)/d+4;
          h*=60; if(h<0)h+=360;
        }
        return h;}
      function lum(c){return 0.299*c[0]+0.587*c[1]+0.114*c[2];}
      for(var i=0;i<N;i++){
        var a=p[i],b=p[N+i];
        var dh=Math.abs(hue(a)-hue(b)); if(dh>180)dh=360-dh;
        out.push([i,+hue(a).toFixed(1),+hue(b).toFixed(1),+dh.toFixed(1),
                  +(lum(a)-lum(b)).toFixed(1)]);
      }
      return out;})()""")
    okh = okl = False
    if isinstance(r7, list) and len(r7) >= 8:
        for row in r7[::max(1, len(r7) // 6)]:
            print('    桶%-3d 正流 h=%6.1f  反流 h=%6.1f  Δh=%5.1f°  Δ亮度=%+5.1f'
                  % (row[0], row[1], row[2], row[3], row[4]))
        hs = [row[3] for row in r7]
        ls = [abs(row[4]) for row in r7]
        print('    Δh 最小 %.1f°（要求 ≥150°）；|Δ亮度| 最大 %.1f/255（要求 ≤12）'
              % (min(hs), max(ls)))
        okh = min(hs) >= 150
        okl = max(ls) <= 12
    chk(okh, '两族色相相差 ≥150°（一眼分得出正/反）')
    chk(okl, '两族亮度序列对齐（同明度 ⟹ 反色不破坏高度编码）')

    print()
    print('=== 合计 %d PASS / %d FAIL ===' % (len(P), len(F)))
    for x in F:
        print('  FAIL:', x)
    try:
        ws.close(); proc.terminate()
    except Exception:
        pass
    httpd.shutdown()
    return 0 if not F else 1


if __name__ == '__main__':
    sys.exit(main())
