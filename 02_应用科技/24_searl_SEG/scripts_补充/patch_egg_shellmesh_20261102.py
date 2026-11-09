#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patch_egg_shellmesh_20261102.py  —  v9.14
老师要求：「网页默认开启泡壁三角形网格状」

三处改动（全部字节级写入，幂等，--dry 可预演）：
  ① R.showShell 默认 false → true
  ② 按钮 #shl 初始文案/样式 "外鞘轮廓 关" → "外鞘轮廓 开"（加 on 类）
  ③ shellPass()：34 纬圈 + 8 经线（四边形网格）→ 34 纬圈 + 12 经线 + 12 条
     斜向之字折线（每个四边格走一条对角线）⟹ 网格呈三角形。
     折线在经度列 i 内上下振荡：段 (L_j,θ_i)→(L_{j+1},θ_{i+1}) 与
     (L_j,θ_{i+1})→(L_{j+1},θ_i) 交替，逐段恰是相邻两纬圈那一格的对角线。
"""
import hashlib
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(BASE, '..', 'koilon本体_蛋外鞘与anu',
                 '黄金极限蛋外鞘_呼吸渐变动画.html')
P = os.path.normpath(P)

DRY = '--dry' in sys.argv


def rep_one(d, old, new, tag):
    n = d.count(old)
    assert n == 1, '[%s] 锚点计数 %d != 1' % (tag, n)
    return d.replace(old, new)


d = open(P, 'rb').read().decode('utf-8')
md5_before = hashlib.md5(d.encode('utf-8')).hexdigest()[:10]

# ---------- ① 默认开 ----------
d = rep_one(d,
            'showProf:true,showShell:false,showGlow:true,showAxes:false,',
            'showProf:true,showShell:true,showGlow:true,showAxes:false,',
            'default-on')

# ---------- ② 按钮初始态 ----------
d = rep_one(d,
            '<button class="gh" id="shl">外鞘轮廓 关</button>',
            '<button class="gh on" id="shl">外鞘轮廓 开</button>',
            'btn-initial')

# ---------- ③ shellPass 换成三角网格 ----------
MARK_OLD = '/* 外鞘轮廓（解析 ρe(z)）：34 条纬圈 + 8 条经线。红青下按眼别重投一遍。 */'
MARK_NEW = '/* 外鞘轮廓（解析 ρe(z)）：34 纬圈 + 12 经线 + 12 条斜向之字折线（每格一条对角线）\n   ⟹ 网格呈三角形。红青下按眼别重投一遍。 */'

i0 = d.find(MARK_OLD)
assert i0 >= 0, '找不到 shellPass 头注释'
i1 = d.find('\n}\n', i0)          # shellPass 函数体结束
assert i1 > 0, '找不到 shellPass 函数尾'
i1 += 3                           # 带上 '\n}\n'

NEW_FN = r'''/* 外鞘轮廓（解析 ρe(z)）：34 纬圈 + 12 经线 + 12 条斜向之字折线（每格一条对角线）
   ⟹ 网格呈三角形。红青下按眼别重投一遍。 */
function shellPass(A,sgn,rgb){
  if(!R.showShell)return;
  var g=A.g,caz=A.caz,saz=A.saz,cel=A.cel,sel=A.sel,ox=A.ox,oy=A.oy,k=A.k;
  var sec=anaSec(sgn,k),j,ii,th,re,zz;
  var NR=34,NPHI=48,NM=12;
  var H=g.ZHI-g.ZLO;
  function proj(zq,thq,re2){        /* 柱坐标 → 屏幕（re2 传 0 则现算） */
    if(!re2)re2=rhoeAt(g,zq);
    var X=re2*Math.cos(thq),Y=re2*Math.sin(thq);
    var x1=X*caz-Y*saz,y1=X*saz+Y*caz;
    return [ox+k*x1+sec*(y1*cel+zq*sel),oy-k*(zq*cel-y1*sel)];
  }
  ctx.lineWidth=1;
  /* —— 纬圈（环向保持 48 段，圆才不显棱角）—— */
  ctx.strokeStyle=rgb?('rgba('+rgb+',0.15)')
    :(A.light?'rgba(30,90,150,0.30)':'rgba(120,190,255,0.20)');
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
    for(j=0;j<=60;j++){
      var p2=proj(g.ZLO+j/60*H,th,0);
      if(j===0)ctx.moveTo(p2[0],p2[1]);else ctx.lineTo(p2[0],p2[1]);
    }
    ctx.stroke();
  }
  /* —— 对角线（三角化）：第 i 列之字穿行，逐段 = 相邻两纬圈那一格的对角线 —— */
  ctx.strokeStyle=rgb?('rgba('+rgb+',0.10)')
    :(A.light?'rgba(30,90,150,0.20)':'rgba(120,190,255,0.13)');
  var dth=6.2831853/NM;
  for(ii=0;ii<NM;ii++){
    ctx.beginPath();
    for(j=0;j<NR;j++){
      var pd=proj(g.ZLO+(j+0.5)/NR*H,ii*dth+(j%2?dth:0),0);
      if(j===0)ctx.moveTo(pd[0],pd[1]);else ctx.lineTo(pd[0],pd[1]);
    }
    ctx.stroke();
  }
}
'''

d = d[:i0] + NEW_FN + d[i1:]

# ---------- 落盘 ----------
b = d.encode('utf-8')
print('before md5', md5_before)
print('after  md5', hashlib.md5(b).hexdigest()[:10],
      '| bytes', len(b), '| LF', b.count(b'\n'), '| CRLF', b.count(b'\r\n'))
if b.count(b'\r\n'):
    raise SystemExit('CRLF 出现，中止（本页必须 LF）')
if DRY:
    print('[dry] 未写盘')
else:
    with open(P, 'r+b') as f:
        f.seek(0)
        f.write(b)
        f.truncate()
    print('[ok] 已写盘', P)
