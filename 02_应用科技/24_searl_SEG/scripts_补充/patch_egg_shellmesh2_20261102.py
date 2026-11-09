#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patch_egg_shellmesh2_20261102.py  —  v9.14b（把 shellPass 换成「近方形格 + 一条对角线」版）

为什么要改参数：球半径 R=4、高 2R=8 ⟹ 赤道周长 25.1。
  原 NR=34 / NM=12 ⟹ 格宽 2.09、格高 0.235（宽高比 8.9 : 1）—— 对角线几乎水平，
  看着像一堆横向折线，不像三角网格。
  取 NR = 0.319·NM 时格近方形 ⟹ 对角线约 45°，三角格才立起来：
    NM=36 → NR=12（格宽 0.697 / 格高 0.667）
本轮先写成「可实时调」的 R.shellNR / R.shellNM 便于肉眼比稿，比完再钉死。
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

MARK = '/* 外鞘轮廓（解析 ρe(z)）：34 纬圈 + 12 经线 + 12 条斜向之字折线（每格一条对角线）'
i0 = d.find(MARK)
assert i0 >= 0, '找不到 v9.14 版 shellPass 头注释'
i1 = d.find('\n}\n', i0) + 3
assert i1 > 3, '找不到 shellPass 函数尾'

NEW_FN = r'''/* 外鞘轮廓（解析 ρe(z)）：纬圈 + 经线 + 斜向之字折线（每格一条对角线）⟹ 三角形网格。
   🔴 格子的宽高比要和球半径配：赤道周长 2πR、总高 2R（λ=0），
      NM 条经线 / NR 条纬圈 ⟹ 格宽 2πR/NM、格高 2R/NR。
      想让它看起来像三角网格，必须 2π/NM ≈ 2/NR ⟹ NR ≈ 0.318·NM。
      默认 NM=36 / NR=12（格宽 0.697R / 格高 0.667R，对角线约 45°）。
      早期试过 NR=34 / NM=12 ⟹ 格宽高比 8.9:1，对角线几近水平，读不出三角形。
   红青下按眼别重投一遍。 */
function shellPass(A,sgn,rgb){
  if(!R.showShell)return;
  var g=A.g,caz=A.caz,saz=A.saz,cel=A.cel,sel=A.sel,ox=A.ox,oy=A.oy,k=A.k;
  var sec=anaSec(sgn,k),j,ii,th,th2,re,zz;
  var NR=(R.shellNR|0)||12, NM=(R.shellNM|0)||36, NPHI=64, NZ=32;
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
  /* —— 对角线（三角化）：第 i 列之字穿行，逐段 = 相邻两纬圈那一格的对角线 —— */
  ctx.strokeStyle=rgb?('rgba('+rgb+',0.11)')
    :(A.light?'rgba(30,90,150,0.22)':'rgba(120,190,255,0.145)');
  var dth=6.2831853/NM;
  for(ii=0;ii<NM;ii++){
    ctx.beginPath();
    for(j=0;j<NR;j++){
      th2=ii*dth+(j%2?dth:0);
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
if DRY:
    print('[dry] 未写盘')
else:
    with open(P, 'r+b') as f:
        f.seek(0); f.write(b); f.truncate()
    print('[ok] 已写盘', P)
