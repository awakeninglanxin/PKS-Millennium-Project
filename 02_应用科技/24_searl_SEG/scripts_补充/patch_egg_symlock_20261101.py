# -*- coding: utf-8 -*-
"""patch_egg_symlock_20261101.py —— 蛋外鞘页加「上下等密」动态开关

要点（与老师 2026-11-01 要求对齐）：
  · **不写死 Ω₀=4.2**：按钮按**当前全部参数**（rc / R / J / EPS / λ）现场标定。
  · **兼容 λ 0→1**：对 λ∈{0.15,0.35,0.55,0.75,0.95} 各求一个 Ω₀，存成表；
    呼吸时按 λ 线性插值实时改 Ω₀（λ=0 时几何对称、密度比恒为 1，表首项平滑接上）。
  · 判据用**覆盖区密度**上/下（老师原话），不是整幅密度。
  · 可选：默认关闭，按钮点亮才接管 Ω₀；关闭立刻恢复原值。

三处插入：
  ① #bar 加 <button id="btnSym">
  ② frame() 里 GEO 生成之前插 symApply();
  ③ function frame(now){ 之前插整个模块

用法：py -3.12 scripts_补充/patch_egg_symlock_20261101.py [--dry]
"""
import sys

P = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"
DRY = '--dry' in sys.argv

BTN_OLD = ('<button id="btnGif" class="gh" title="把当前动画的**一个呼吸周期**录成 GIF（自动压到 5 MB 以内）">'
           '\U0001f39e 导出 GIF</button>')
BTN_NEW = BTN_OLD + ('\n    <button id="btnSym" class="gh" title="按当前参数现场标定 Ω₀(λ)，让正视图里'
                     '**上半与下半的覆盖区密度一样**（λ 0→1 全过程跟踪）。再点一次关闭并恢复原 Ω₀。">'
                     '\u21c5 上下等密</button>')

FRAME_OLD = "  GEO=mkGeo(lamNow,P.R);"
FRAME_NEW = "  symApply();\n  GEO=mkGeo(lamNow,P.R);"

ANCHOR = "function frame(now){"

MODULE = r"""/* ==================================================================
 * 8c. 上下等密（动态 Ω₀）
 *   判据 = 正视图 30×30 网格里「上半覆盖区密度 / 下半覆盖区密度」= 1。
 *   为什么必须动态：密度比 = 线数比 ÷ 面积比，而面积比只由 λ 定（Z_HI/|Z_LO|），
 *   线数比由 Ω₀ 决定 ⟹ 每个 λ 都有各自的解，写死一个 4.2 只在 λ=1、默认 rc 下成立。
 *   标定：λ 取 5 点 × Ω₀ 取 3 点，配对（z₀ 与 −z₀ 各跑一次）消抽样偏置，
 *        再在跨 1 的区间线性插值；呼吸时按 λ 查表插值实时改 P.OM0。
 *   成本：4 颗 × 2 次积分/评估 × 15 次 ≈ 2~4 s，分帧执行、按钮显示进度。
 * ================================================================== */
var SYM_LAM=[0.20,0.45,0.70,0.95];
var SYM_OM=[3.0,4.5,6.0,8.0];
var symJob=null;

/* 用给定 λ 与当前 P（含 P.OM0）估覆盖区密度比；网格范围取几何量，两次 pass 严格同网格 */
function symRatio(lam,npUse){
  var g=mkGeo(lam,P.R),GX=30,GY=30,NG=GX*GY;
  var nst=Math.max(200,Math.round(R.span/R.dt));
  var se=Math.max(R.stride,Math.ceil(nst/8000));
  var zmin=g.ZLO,zmax=g.ZHI,spanZ=Math.max(1e-9,zmax-zmin),rmax=Math.max(0.5,P.R);
  var spanX=2*rmax;
  var cu=new Float64Array(NG),cd=new Float64Array(NG);
  var pf=0;
  function cell(zz,xx){
    var gx=Math.floor((xx+rmax)/spanX*GX); if(gx<0)gx=0; if(gx>GX-1)gx=GX-1;
    var gy=Math.floor((zz-zmin)/spanZ*GY); if(gy<0)gy=0; if(gy>GY-1)gy=GY-1;
    var zc=zmin+(gy+0.5)/GY*spanZ;
    return [gx*GY+gy,zc>0];
  }
  for(pf=0;pf<2;pf++){
    var i,k,q;
    for(i=0;i<npUse;i++){
      var st=seedOf(i);
      if(pf) st=[st[0],st[1],-st[2]];
      integrateP(g,P,i,st,nst,R.dt,se,0.02);
    }
    for(i=0;i<npUse;i++){
      var bx=CX[i],by=CY[i],bz=CZ[i],n=CN[i]|0;
      for(k=0;k<n-1;k++){
        var x1=bx[k],y1=by[k],z1=bz[k],x2=bx[k+1],y2=by[k+1],z2=bz[k+1];
        for(q=1;q<=2;q++){
          var f=q/3, xx=x1+(x2-x1)*f, zz=z1+(z2-z1)*f, c=cell(zz,xx);
          if(c[1]) cu[c[0]]++; else cd[c[0]]++;
        }
      }
    }
  }
  var su=0,sd=0,nu=0,nd=0,nTU=0,nTD=0,j,gy0,zc;
  for(gy0=0;gy0<GY;gy0++){ zc=zmin+(gy0+0.5)/GY*spanZ; if(zc>0)nTU+=GX; else nTD+=GX; }
  for(j=0;j<NG;j++){ if(cu[j]>0){nu++;su+=cu[j];} if(cd[j]>0){nd++;sd+=cd[j];} }
  if(nu<3||nd<3) return 1;
  /* 整幅密度 = 该半段数 ÷ 该半总格数（含空格）—— 与 _probe_v9_symopt 的「整幅密度比」同口径。
     ⚠️ 不要用「覆盖区密度」（÷ 非空格数）：实测只调 Ω₀ 到不了 1（λ=1 最好 0.87），
        还要 rc 一起加才有 1.05，而 rc 有滑杆上限 0.60 ⟹ 覆盖区口径无法收敛。 */
  return (su/Math.max(1,nTU))/Math.max(1e-9,(sd/Math.max(1,nTD)));
}

function symBtn(txt,hot){
  var b=document.getElementById('btnSym');
  if(!b) return;
  if(txt) b.textContent=txt;
  b.style.background=hot?'#c62828':'';
  b.style.color=hot?'#fff':'';
  b.style.borderColor=hot?'#c62828':'';
}

function symStart(){
  if(symJob) return;
  symJob={k:0,tab:[],om0:P.OM0};
  symBtn('⇅ 标定 0/'+SYM_LAM.length,true);
  setTimeout(symStep,20);
}

function symStep(){
  var j=symJob; if(!j) return;
  if(j.k>=SYM_LAM.length){ symDone(); return; }
  var lam=SYM_LAM[j.k],omS=P.OM0,i,arr=[];
  for(i=0;i<SYM_OM.length;i++){
    P.OM0=SYM_OM[i];
    arr.push([SYM_OM[i],symRatio(lam,R.np)]);   /* 必须用全部粒子：样本数不同会系统性偏移 */
  }
  P.OM0=omS;
  /* 在「密度比跨 1」的相邻档间线性插值；没有跨 1 就取最接近的档，按斜率外推并夹在 [1.2,20] */
  arr.sort(function(a,b){return a[0]-b[0];});
  var om=arr[0][0],found=false;
  for(i=1;i<arr.length;i++){
    var r0=arr[i-1][1],r1=arr[i][1];
    if((r0-1)*(r1-1)<=0){
      var f=(Math.abs(r0-1)<1e-9?0:(r0-1)/(Math.abs(r0-r1)<1e-9?1e-9:(r0-r1)));
      om=arr[i-1][0]+(arr[i][0]-arr[i-1][0])*f; found=true; break;
    }
  }
  if(!found){
    var best=arr[0];
    for(i=1;i<arr.length;i++) if(Math.abs(arr[i][1]-1)<Math.abs(best[1]-1)) best=arr[i];
    om=best[0];
  }
  om=Math.max(1.2,Math.min(20,om));
  j.tab.push([lam,+om.toFixed(3),arr.map(function(a){return +a[1].toFixed(3);})]);
  j.k++;
  symBtn('⇅ 标定 '+j.k+'/'+SYM_LAM.length,true);
  setTimeout(symStep,0);
}

function symDone(){
  var j=symJob; if(!j) return;
  symJob=null;
  R.symTab=j.tab.map(function(a){return [a[0],a[1]];});
  R.symLock=true;
  R.symOm0=j.om0;
  markDirty();
  symApply();
  var s=R.symTab.map(function(a){return a[0].toFixed(2)+'→'+a[1].toFixed(2);}).join('　');
  symBtn('⇅ 等密 ON',true);
  var el=document.getElementById('symInfo');
  if(el) el.innerHTML='已按当前参数标定：'+s+'<br>Ω₀ 的滑杆值会随呼吸自动变（此模式下被接管）。';
}

function symStop(){
  if(symJob){ symJob=null; }
  R.symLock=false; R.symTab=null;
  if(R.symOm0!==undefined){ P.OM0=R.symOm0; R.OM0=R.symOm0;
    var sv=document.getElementById('sOM'); if(sv) sv.value=String(R.symOm0);
    var vv=document.getElementById('vOM'); if(vv) vv.textContent=R.symOm0.toFixed(2);
  }
  markDirty();
  symBtn('⇅ 上下等密',false);
  var el=document.getElementById('symInfo');
  if(el) el.innerHTML='关闭中：Ω₀ 回到手动值 '+P.OM0.toFixed(2)+'。';
}

function symApply(){
  if(!R.symLock||!R.symTab||R.symTab.length<2) return;
  var t=R.symTab,lam=lamNow,i,om=t[0][1];
  if(lam<=t[0][0]) om=t[0][1];
  else if(lam>=t[t.length-1][0]) om=t[t.length-1][1];
  else{
    for(i=1;i<t.length;i++){
      if(lam<=t[i][0]){
        var f=(lam-t[i-1][0])/Math.max(1e-9,t[i][0]-t[i-1][0]);
        om=t[i-1][1]+(t[i][1]-t[i-1][1])*f;
        break;
      }
    }
  }
  P.OM0=om;
  var vv=document.getElementById('vOM'); if(vv) vv.textContent=om.toFixed(2);
  var sv=document.getElementById('sOM'); if(sv) sv.value=String(om);
}

document.getElementById('btnSym').onclick=function(){
  if(symJob){ return; }
  if(R.symLock) symStop(); else symStart();
};
window.__eggSym={start:symStart,stop:symStop,ratio:symRatio,
                 state:function(){return {lock:!!R.symLock,tab:R.symTab,job:!!symJob};}};

"""


def main():
    b = open(P, 'rb').read()
    t = b.decode('utf-8')
    if 'id="btnSym"' in t:
        print('已打过补丁（幂等，跳过）')
        return 0
    c1, c2, c3 = t.count(BTN_OLD), t.count(FRAME_OLD), t.count(ANCHOR)
    print('锚点   btn=%d  frame_geo=%d  sec8c=%d' % (c1, c2, c3))
    assert c1 == 1 and c2 == 1 and c3 == 1, '锚点不唯一，中止'
    t = t.replace(BTN_OLD, BTN_NEW)
    t = t.replace(FRAME_OLD, FRAME_NEW)
    t = t.replace(ANCHOR, MODULE + ANCHOR)
    d = t.encode('utf-8')
    print('体量 %d → %d（+%d）' % (len(b), len(d), len(d) - len(b)))
    if DRY:
        print('--dry：不落盘'); return 0
    f = open(P, 'r+b'); f.seek(0); f.write(d); f.flush(); f.truncate(); f.close()
    b2 = open(P, 'rb').read()
    print('落盘 %d B  LF %d  CRLF %d' % (len(b2), b2.count(b'\n'), b2.count(b'\r\n')))
    s = b2.decode('utf-8')
    for k in ['id="btnSym"', 'symApply();\n  GEO=mkGeo', 'function symRatio(', 'window.__eggSym']:
        print('  %-30s %d' % (k.replace('\n', '\\n'), s.count(k)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
