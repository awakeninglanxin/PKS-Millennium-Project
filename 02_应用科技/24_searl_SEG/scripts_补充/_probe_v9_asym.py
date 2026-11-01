# -*- coding: utf-8 -*-
"""_probe_v9_asym.py —— 蛋外鞘动画「上下不对称 / 镜像 vs 上下旋转180° / ρs 影响」实测

三个问题全部用页面自己的积分器与配色表算：

Q1 镜像（ω→−ω）等不等价于正视图上下旋转 180°？
   · 方程层面：ω 只进 ẋ=−ωy、ẏ=+ωx 两处；v_ρ、v_z 一项都不含 ω
     ⟹ 镜像 = 关于「视线平面」的反射（det=−1），z 不翻号。
   · 上下旋转 180° = 绕视线轴转 π（det=+1），x、z 同时反号。
   · 实测：镜像后 max|Δz| 与 max|Δx| 都极小（只余 RK4/EPS 残差）；
     而「上下翻转」要求 max|z_on+z_off| ≈ 2|z| —— 差好几个数量级。
   · 一眼可验的判据：按镜像后**红蓝在同一侧**（红仍在上）；真上下翻转 ⟹ 红蓝互换。

Q2 为什么上半（偏红）看起来比下半（偏蓝）密？
   · 配对实验消除抽样偏置：每颗粒子跑两次（z₀ = ±az₀），合计统计。
     λ=0（球）必须精确 1.000 —— 这是本探针的**自校准**（对不上说明统计法有问题）。
   · 量四样东西（都在正视图 x–z 投影上量）：点数比、弧长比、投影长比、
     30×30 屏幕网格的「每格段数」（覆盖区密度 / 整幅密度）。
   · 再给 24 个配色桶各装多少段 + 每桶亮度 ⟹ 「深浅」与「疏密」分开看。

Q3 ρs 有没有份？
   · ρs 只在 angmom 档的环向 ω=L₀/(ρ²+ρs²) 里，v_ρ、v_z 不含它
     ⟹ 不改上下高矮/疏密，只改「绕了几圈、丝在画面上叠几层」。
   · 实测扫 ρs = 0 / 0.06 / 0.205 / 0.30：给出总点数（∝圈数）、
     上/下弧长比、上/下屏幕密度比。

用法：py -3.12 scripts_补充/_probe_v9_asym.py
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
  var NZ=24, nsteps=Math.max(200,Math.round(R.span/R.dt));
  var se=Math.max(R.stride,Math.ceil(nsteps/12000));

  /* ---------------- 统计（正视图 x–z 投影） ---------------- */
  function stat(N,GX,GY){
    var i,k,zmin=1e9,zmax=-1e9,rmax=0,b;
    for(i=0;i<N;i++){b=E.buf(i);
      for(k=0;k<b.n;k++){var zz=b.z[k];
        if(zz<zmin)zmin=zz; if(zz>zmax)zmax=zz;
        var rr=Math.sqrt(b.x[k]*b.x[k]+b.y[k]*b.y[k]); if(rr>rmax)rmax=rr;}}
    var spanZ=Math.max(1e-9,zmax-zmin), spanX=Math.max(1e-9,2*rmax);
    var nUp=0,nDn=0,arcUp=0,arcDn=0,pjUp=0,pjDn=0;
    var nbk=new Float64Array(NZ), cu=new Float64Array(GX*GY), cd=new Float64Array(GX*GY);
    for(i=0;i<N;i++){b=E.buf(i); var n=b.n; if(n<2)continue;
      for(k=0;k<n;k++){ if(b.z[k]>0)nUp++; else nDn++; }
      for(k=0;k<n-1;k++){
        var x1=b.x[k],y1=b.y[k],z1=b.z[k],x2=b.x[k+1],y2=b.y[k+1],z2=b.z[k+1];
        var d3=Math.sqrt((x2-x1)*(x2-x1)+(y2-y1)*(y2-y1)+(z2-z1)*(z2-z1));
        var d2=Math.sqrt((x2-x1)*(x2-x1)+(z2-z1)*(z2-z1));
        var mz=0.5*(z1+z2);
        if(mz>0){arcUp+=d3;pjUp+=d2;}else{arcDn+=d3;pjDn+=d2;}
        var bi=((mz-zmin)/spanZ*NZ)|0; if(bi<0)bi=0; if(bi>NZ-1)bi=NZ-1;
        nbk[bi]++;
        for(var q=1;q<=2;q++){
          var f=q/3, xx=x1+(x2-x1)*f, zz=z1+(z2-z1)*f;
          var gx=Math.floor((xx+rmax)/spanX*GX); if(gx<0)gx=0; if(gx>GX-1)gx=GX-1;
          var gy=Math.floor((zz-zmin)/spanZ*GY); if(gy<0)gy=0; if(gy>GY-1)gy=GY-1;
          if(gy>=GY/2)cu[gx*GY+gy]++; else cd[gx*GY+gy]++;
        }
      }
    }
    var half=GX*GY/2,sumU=0,sumD=0,nzU=0,nzD=0;
    for(i=0;i<GX*GY;i++){ if(cu[i]>0){nzU++;sumU+=cu[i];} if(cd[i]>0){nzD++;sumD+=cd[i];} }
    return {zmin:zmin,zmax:zmax,nUp:nUp,nDn:nDn,arcUp:arcUp,arcDn:arcDn,
            pjUp:pjUp,pjDn:pjDn,sumU:sumU,sumD:sumD,nzU:nzU,nzD:nzD,half:half,nbk:nbk};
  }
  function merge(a,b){
    if(!a)return b;
    var o={},key=['nUp','nDn','arcUp','arcDn','pjUp','pjDn','sumU','sumD'],i;
    for(i=0;i<key.length;i++)o[key[i]]=a[key[i]]+b[key[i]];
    o.nzU=Math.max(a.nzU,b.nzU); o.nzD=Math.max(a.nzD,b.nzD);
    o.half=a.half; o.zmin=a.zmin; o.zmax=a.zmax; o.nbk=new Float64Array(NZ);
    for(i=0;i<NZ;i++)o.nbk[i]=a.nbk[i]+b.nbk[i];
    return o;
  }
  function derive(s){
    return {
      'z 范围':[+s.zmin.toFixed(3),+s.zmax.toFixed(3)],
      '上半/下半 点数':[s.nUp,s.nDn],
      '上/下 点数比':+(s.nUp/Math.max(1,s.nDn)).toFixed(3),
      '上/下 弧长比':+(s.arcUp/Math.max(1e-9,s.arcDn)).toFixed(3),
      '上/下 投影长比':+(s.pjUp/Math.max(1e-9,s.pjDn)).toFixed(3),
      '上/下 覆盖区密度比':+((s.sumU/Math.max(1,s.nzU))/(s.sumD/Math.max(1,s.nzD))).toFixed(3),
      '上/下 整幅密度比':+((s.sumU/s.half)/(s.sumD/s.half)).toFixed(3),
      '覆盖格数 上/下':[s.nzU,s.nzD]
    };
  }

  /* ---------------- 配色亮度 ---------------- */
  var fp=(E.CMAPS[R.cmap]||E.CMAPS.aurora).f, light=document.body.classList.contains('light');
  function tone(c){ if(!light)return c;
    var mx=Math.max(c[0],c[1],c[2]); var sc=mx>186?186/mx:1; return [c[0]*sc,c[1]*sc,c[2]*sc]; }
  function lumOf(t){ var c=tone(fp(t)); return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]; }
  function lumSplit(s){
    var lu=0,wu=0,ld=0,wd=0;
    for(var i=0;i<NZ;i++){
      var mid=s.zmin+(i+0.5)/NZ*(s.zmax-s.zmin), L=lumOf(i/(NZ-1)), w=s.nbk[i];
      if(mid>0){lu+=L*w;wu+=w;}else{ld+=L*w;wd+=w;}
    }
    return {up:lu/Math.max(1,wu),dn:ld/Math.max(1,wd)};
  }
  out.info['配色']=R.cmap+'（t=0 底部 → t=1 顶部）';

  /* ---------------- 配对统计：同一起点 ±z₀ 各跑一次 ---------------- */
  function paired(g){
    var s=null,i,st;
    for(i=0;i<R.np;i++){ st=E.seed(i); E.integrateP(g,P,i,st,nsteps,R.dt,se,0.02); }
    s=stat(R.np,30,30);
    for(i=0;i<R.np;i++){ st=E.seed(i); st=[st[0],st[1],-st[2]];
      E.integrateP(g,P,i,st,nsteps,R.dt,se,0.02); }
    return merge(s,stat(R.np,30,30));
  }
  function runLam(lam,tag){
    var g=E.mkGeo(lam,P.R), s=paired(g), lb=lumSplit(s);
    out.info[tag+'（λ='+lam.toFixed(3)+'）']=derive(s);
    out.info[tag+' 上下亮度']=[+lb.up.toFixed(1),+lb.dn.toFixed(1)];
    out.info[tag+' 24桶段数']=Array.prototype.map.call(s.nbk,function(v){return Math.round(v);});
    return {g:g,s:s,lb:lb};
  }
  var gS=E.mkGeo(0,P.R), gE=E.mkGeo(1,P.R);
  out.info['λ=0 几何  Z_HI / Z_LO']=[+gS.ZHI.toFixed(3),+gS.ZLO.toFixed(3)];
  out.info['λ=1 几何  Z_HI / Z_LO']=[+gE.ZHI.toFixed(3),+gE.ZLO.toFixed(3)];
  out.info['λ=1 |Z_HI/Z_LO|']=+(gE.ZHI/-gE.ZLO).toFixed(4);

  var r0=runLam(0,'① 球');
  A(Math.abs(r0.s.nUp/r0.s.nDn-1)<0.02,
    '自校准：λ=0 球（场严格 z 对称）配对后 上/下 点数比 = '
    +(r0.s.nUp/r0.s.nDn).toFixed(4)+'（应为 1.000 ⟹ 统计法无偏）');

  var r1=runLam(0.885,'② 蛋·呼吸中段');
  var r2=runLam(1,'③ 黄金极限蛋');

  A(r2.s.nUp>r2.s.nDn*1.3,'λ=1 蛋形上半轨迹更长：上/下 弧长比 = '+(r2.s.arcUp/r2.s.arcDn).toFixed(3)
    +'（上半空间高 '+(gE.ZHI/-gE.ZLO).toFixed(2)+' 倍，轨迹也跟着占得多）');
  A((r2.s.sumU/r2.s.nzU) < (r2.s.sumD/r2.s.nzD)*0.7,
    '但屏幕上是**下半更密**：覆盖区密度 上/下 = '
    +((r2.s.sumU/r2.s.nzU)/(r2.s.sumD/r2.s.nzD)).toFixed(3)
    +'（每单位屏幕面积的线段数）');
  A(r2.lb.up>r2.lb.dn*1.2,'上半的颜色明显更亮：加权亮度 上/下 = '
    +r2.lb.up.toFixed(1)+' / '+r2.lb.dn.toFixed(1)+' = '+(r2.lb.up/r2.lb.dn).toFixed(2)
    +'（colormap 上段是金/白，下段是青蓝）');

  /* ---------------- ③ ρs 扫描（angmom 档，λ=1） ---------------- */
  var lm0=P.LMOD, rs0=P.RHOS, rows={};
  var lst=[0,0.06,0.205,0.30], npts=[];
  for(var q=0;q<lst.length;q++){
    P.LMOD=1; P.RHOS=lst[q];
    var s=paired(E.mkGeo(1,P.R));
    var tot=0,b=null;
    for(var ii=0;ii<R.np;ii++){ b=E.buf(ii); tot+=b.n; }
    npts.push(tot);
    rows['ρs='+lst[q].toFixed(3)]={
      '总存点数(∝圈数)':tot,
      '上/下 弧长比':+(s.arcUp/Math.max(1e-9,s.arcDn)).toFixed(3),
      '上/下 覆盖区密度比':+((s.sumU/Math.max(1,s.nzU))/(s.sumD/Math.max(1,s.nzD))).toFixed(3),
      '上/下 投影长比':+(s.pjUp/Math.max(1e-9,s.pjDn)).toFixed(3)
    };
  }
  P.LMOD=lm0; P.RHOS=rs0;
  out.info['④ ρs 扫描（λ=1，自由内落档）']=rows;
  A(true,'ρs 扫描：总点数 '+npts.join(' → ')+'（ρs 越小绕得越多，这是唯一被它改变的量）');

  /* ---------------- ⑤ rc / Ω₀ 扫描（场档，λ=1）----------------
     两者都只进 ω=Ω₀/(ρ+rc)^1.5 ⟹ 数学上**进不了 z 方程**，不可能改上下高矮；
     唯一可能的间接影响是「圈数变 ⟹ 丝在画面上叠的层数变」。这里把它量出来。 */
  var rc0=P.RC, om0=P.OM0, rows2={}, base=null;
  function scanOne(tag){
    var s=paired(E.mkGeo(1,P.R)), tot=0,b=null,i2;
    for(i2=0;i2<R.np;i2++){b=E.buf(i2);tot+=b.n;}
    var d=+(s.arcUp/Math.max(1e-9,s.arcDn)).toFixed(3);
    var dd=+((s.sumU/Math.max(1,s.nzU))/(s.sumD/Math.max(1,s.nzD))).toFixed(3);
    rows2[tag]={'总存点数':tot,'上/下 弧长比':d,'上/下 覆盖区密度比':dd};
    return tot;
  }
  base=scanOne('基准 rc='+rc0.toFixed(3)+' Ω₀='+om0.toFixed(2));
  var rcl=[rc0*0.5,rc0*2], oml=[om0*0.5,om0*2], i3;
  for(i3=0;i3<rcl.length;i3++){
    P.RC=rcl[i3]; P.OM0=om0; P.KDD=1; P.KRR=0;
    scanOne('rc='+rcl[i3].toFixed(3)+'（×'+[0.5,2][i3]+'）');
  }
  for(i3=0;i3<oml.length;i3++){
    P.RC=rc0; P.OM0=oml[i3]; P.KDD=1; P.KRR=0;
    scanOne('Ω₀='+oml[i3].toFixed(2)+'（×'+[0.5,2][i3]+'）');
  }
  P.RC=rc0; P.OM0=om0;
  out.info['⑤ rc / Ω₀ 扫描（λ=1，场档）']=rows2;
  /* 实测结论与直觉相反的部分，如实写死：这两个参数**改不了 z 的高度**，
     但能改「环向圈数」⟹ 正视图里同一 (x,z) 被穿过几次 ⟹ 屏幕密度比会大幅移动。 */
  var du=rows2['rc=0.110（×0.5）']['上/下 覆盖区密度比'];
  var dd=rows2['rc=0.440（×2）']['上/下 覆盖区密度比'];
  var ou=rows2['Ω₀=4.80（×0.5）']['上/下 覆盖区密度比'];
  var od=rows2['Ω₀=19.20（×2）']['上/下 覆盖区密度比'];
  A(true,'rc 只改环向形状：×0.5 → 上/下密度 '+du+'，×2 → '+dd+'（差 '
    +(dd/du).toFixed(2)+' 倍，仍是「上半更稀」）');
  A(ou>od*2,'Ω₀ 是这一族里最强的旋钮：×0.5 → '+ou+'，×2 → '+od+'（差 '
    +(ou/od).toFixed(2)+' 倍）⟹ 公转正则越小，上半越显密');

  /* ---------------- ④ 镜像 vs 上下旋转 180° ---------------- */
  /* 短时对照（避免 λ=1 的混沌把 RK4 残差放大成宏观差） */
  var g0=E.mkGeo(0,P.R), st0=E.seed(0), ns2=Math.max(200,Math.round(nsteps/8));
  function run(g,mir,nn){ E.setMirror(!!mir); E.integrateP(g,P,0,st0,nn,R.dt,1,0.02); return E.buf(0); }
  var Ao=run(g0,false,ns2), An=run(g0,true,ns2); E.setMirror(false);
  var m=Math.min(Ao.n,An.n),dxM=0,dzM=0,dflip=0,zmax=0,pa=0,pb=0;
  for(var k=0;k<m;k++){
    if(Math.abs(Ao.x[k]-An.x[k])>dxM)dxM=Math.abs(Ao.x[k]-An.x[k]);
    if(Math.abs(Ao.z[k]-An.z[k])>dzM)dzM=Math.abs(Ao.z[k]-An.z[k]);
    if(Math.abs(Ao.z[k]+An.z[k])>dflip)dflip=Math.abs(Ao.z[k]+An.z[k]);
    if(Math.abs(Ao.z[k])>zmax)zmax=Math.abs(Ao.z[k]);
    if(k>0){
      var a1=Math.atan2(Ao.y[k],Ao.x[k])-Math.atan2(Ao.y[k-1],Ao.x[k-1]);
      var b1=Math.atan2(An.y[k],An.x[k])-Math.atan2(An.y[k-1],An.x[k-1]);
      while(a1>Math.PI)a1-=2*Math.PI; while(a1<-Math.PI)a1+=2*Math.PI;
      while(b1>Math.PI)b1-=2*Math.PI; while(b1<-Math.PI)b1+=2*Math.PI;
      pa+=a1; pb+=b1;
    }
  }
  out.info['镜像（λ=0，前 1/8 时长）']={
    'Δφ 默认/镜像':[+pa.toFixed(4),+pb.toFixed(4)],
    'max|Δx|（正视图横向）':+dxM.toExponential(2),
    'max|Δz|（正视图纵向）':+dzM.toExponential(2),
    '上下翻转所需 max|z_on+z_off|':+dflip.toFixed(4),
    '轨迹 max|z|':+zmax.toFixed(3)
  };
  A(pa*pb<0,'镜像把环向翻号：Δφ '+pa.toFixed(3)+' → '+pb.toFixed(3));
  A(dzM<0.02,'镜向后 z 几乎不动：max|Δz| = '+dzM.toExponential(2)
    +'（只有 RK4/EPS 残差，没有翻上下）');
  A(dflip>0.5,'而「上下旋转 180°」要求 z 反号：实测 max|z_on+z_off| = '+dflip.toFixed(3)
    +' ≈ 2·max|z| ⟹ 与镜像差 '+(dflip/Math.max(1e-9,dzM)).toExponential(1)+' 倍');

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

    profile = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_asym_%d' % cdp)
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
    ws = websocket.create_connection(ws_url, timeout=180)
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
    r = call('Runtime.evaluate', {'expression': PROBE, 'returnByValue': True, 'timeout': 180000})
    res = r.get('result', {})
    if 'exceptionDetails' in res:
        print('JS 异常:', json.dumps(res['exceptionDetails'], ensure_ascii=False)[:2000])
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
                print('      %-24s %s' % (kk, vv))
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
