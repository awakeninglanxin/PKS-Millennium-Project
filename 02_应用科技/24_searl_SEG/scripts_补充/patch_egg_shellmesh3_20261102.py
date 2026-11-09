#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patch_egg_shellmesh3_20261102.py  —  v9.14 定稿（三角形网格）

设计要点（比稿结论，图在 %TEMP%\\_shot_meshcmp\\）
  ① 只有三条线族才出三角：纬圈 + 经线 + 每格一条对角线。
  ② 对角线必须走**同向螺旋** th=θ_i+j·Δθ：逐段恰是第 j 带第 i 列那一格的对角线，
     方向一致 ⟹ 眼睛读成三角网格。上下之字（±交替）会读成人字/羽毛纹，看不出三角。
  ③ 🔴 格子宽高比要和球体配对：赤道周长 2πR、总高 2R（λ=0）
     ⟹ 格宽 2πR/NM、格高 2R/NR；近等边要 NR ≈ 0.318·NM。
     原 NR=34/NM=12 的宽高比是 8.9:1，斜线几近水平 —— 这是我第一版失败的原因。
  ④ 定稿 NM=36 / NR=12（格宽 0.698R / 格高 0.667R），双族打叉(mode=2)太密，不用。
"""
import hashlib
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(BASE, '..', 'koilon本体_蛋外鞘与anu',
                                  '黄金极限蛋外鞘_呼吸渐变动画.html'))
DRY = '--dry' in sys.argv

d = open(P, 'rb').read().decode('utf-8')
md5_before = hashlib.md5(d.encode('utf-8')).hexdigest()[:10]

MARK = '/* 外鞘轮廓（解析 ρe(z)）：纬圈 + 经线 + 斜向之字折线'
i0 = d.find(MARK)
assert i0 >= 0, '找不到 shellPass 头注释'
i1 = d.find('\n}\n', i0) + 3
assert i1 > 3, '找不到 shellPass 函数尾'

NEW_FN = r'''/* 外鞘轮廓（解析 ρe(z)）：纬圈 + 经线 + 一族同向斜线（每格一条对角线）⟹ 三角形网格。
   · 三条线族才出三角：纬圈（横向环）× 经线（纵向弧）× 斜线（每格一条对角线）。
   · 斜线取**同向螺旋** th = θ_i + j·Δθ，不是上下之字：逐段恰是第 j 带第 i 列那一格的
     对角线、方向一致 ⟹ 读成三角网格；±交替之字会变成人字/羽毛纹，看不出三角。
   · 🔴 格子宽高比必须和球体配对：赤道周长 2πR、总高 2R（λ=0）⟹ 格宽 2πR/NM、格高 2R/NR，
     近等边要 NR ≈ 0.318·NM。默认 NM=36 / NR=12（格宽 0.698R / 格高 0.667R）。
     早期 NR=34/NM=12 的宽高比是 8.9:1，斜线几近水平，完全读不出三角形。
   红青下按眼别重投一遍。 */
function shellPass(A,sgn,rgb){
  if(!R.showShell)return;
  var g=A.g,caz=A.caz,saz=A.saz,cel=A.cel,sel=A.sel,ox=A.ox,oy=A.oy,k=A.k;
  var sec=anaSec(sgn,k),j,ii,th,th2,re,zz;
  var NR=12,NM=36,NPHI=64,NZ=32;
  var H=g.ZHI-g.ZLO;
  function proj(zq,thq,re2){        /* 柱坐标 → 屏幕（re2 传 0 则现算） */
    if(!re2)re2=rhoeAt(g,zq);
    var X=re2*Math.cos(thq),Y=re2*Math.sin(thq);
    var x1=X*caz-Y*saz,y1=X*saz+Y*caz;
    return [ox+k*x1+sec*(y1*cel+zq*sel),oy-k*(zq*cel-y1*sel)];
  }
  ctx.lineWidth=1;
  /* —— 纬圈（环向独立取 64 段，圆才不显棱角）—— */
  ctx.strokeStyle=rgb?('rgba('+rgb+',0.13)')
    :(A.light?'rgba(30,90,150,0.26)':'rgba(120,190,255,0.17)');
  for(j=0;j<NR;j++){
    zz=g.ZLO+(j+0.5)/NR*H; re=rhoeAt(g,zz);
    ctx.beginPath();
    for(ii=0;ii<=NPHI;ii++){
      var pt=proj(zz,ii/NPHI*6.2831853,re);
      if(ii===0)ctx.moveTo(pt[0],pt[1]);else ctx.lineTo(pt[0],pt[1]);
    }
    ctx.stroke();
  }
  /* —— 经线 —— */
  for(ii=0;ii<NM;ii++){
    th=ii/NM*6.2831853;ctx.beginPath();
    for(j=0;j<=NZ;j++){
      var p2=proj(g.ZLO+j/NZ*H,th,0);
      if(j===0)ctx.moveTo(p2[0],p2[1]);else ctx.lineTo(p2[0],p2[1]);
    }
    ctx.stroke();
  }
  /* —— 斜线（三角化）：第 i 列第 j 带的对角线，同向 ⟹ 三角网格 —— */
  ctx.strokeStyle=rgb?('rgba('+rgb+',0.11)')
    :(A.light?'rgba(30,90,150,0.22)':'rgba(120,190,255,0.145)');
  var dth=6.2831853/NM;
  for(ii=0;ii<NM;ii++){
    ctx.beginPath();
    for(j=0;j<NR;j++){
      th2=ii*dth+j*dth;
      var pd=proj(g.ZLO+(j+0.5)/NR*H,th2,0);
      if(j===0)ctx.moveTo(pd[0],pd[1]);else ctx.lineTo(pd[0],pd[1]);
    }
    ctx.stroke();
  }
}
'''

d = d[:i0] + NEW_FN + d[i1:]
b = d.encode('utf-8')
print('before md5', md5_before)
print('after  md5', hashlib.md5(b).hexdigest()[:10],
      '| bytes', len(b), '| LF', b.count(b'\n'), '| CRLF', b.count(b'\r\n'))
assert b.count(b'\r\n') == 0, 'CRLF 出现，中止'
assert 'shellNR' not in b.decode('utf-8'), '还残留比稿用的 R.shellNR 旋钮'
if DRY:
    print('[dry] 未写盘')
else:
    with open(P, 'r+b') as f:
        f.seek(0); f.write(b); f.truncate()
    print('[ok] 已写盘', P)
