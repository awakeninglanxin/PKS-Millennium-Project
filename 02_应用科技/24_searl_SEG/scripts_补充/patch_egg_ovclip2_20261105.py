# -*- coding: utf-8 -*-
"""patch_egg_ovclip2_20261105.py —— 越界段「截到壳壁」而不是整段丢掉。

第一版（patch_egg_ovclip）是「任一端在壳外就不画这一段」，线会停在**离壳壁还有一段**
的地方（因为一步跨 0.68R，前一个点在壳内很深处），视觉上是「线断在半空」。
改成：跨壳的那一段沿 3D 线段二分求交点，画到交点为止 —— 线正好抵住壳壁。
两端都在壳外的段仍然整段不画。

🔴 计数与填充必须**逐条对齐**：只有「两端都在外」才 skip，其余每个 j3 恰好写 1 段。
"""
import io, hashlib, os

SRC = '黄金极限蛋外鞘_呼吸渐变动画.html'
out = io.open(SRC, encoding='utf-8', newline='').read()
n0 = len(out)

PAIRS = []

# ① 投影阶段多带三组 3D 引用（截交点要在 3D 里二分，不能用屏幕坐标近似）
PAIRS.append((
"    pStart.push(np2);pLen.push(n);pOvf.push(OVF[i]);",
"    pStart.push(np2);pLen.push(n);pOvf.push(OVF[i]);\n    pBx.push(bx);pBy.push(by);pBz.push(bz);"))

PAIRS.append((
"  var np2=0, pStart=[], pLen=[], pOvf=[], nSkip=0, nOut=0, Lsum=0, qx=0, qy=0;",
"  var np2=0, pStart=[], pLen=[], pOvf=[], pBx=[], pBy=[], pBz=[], nSkip=0, nOut=0, Lsum=0, qx=0, qy=0;"))

# ② 计数：只有「两端都在壳外」才整段不要
PAIRS.append((
"""      /* ★ v9.49 越界段裁剪：任一端在壳外就不画这一段 */
      if(ov0[jj])nOut++;
      if(R.ovClip&&(ov0[jj]||ov0[jj+1])){nSkip++;continue;}""",
"""      /* ★ v9.49 越界段：只把「两端都在壳外」的整段丢掉；
         一端在内一端的（跨界段）保留，填充时会截到壳壁交点 ⇒ 计数与填充一一对应 */
      if(ov0[jj])nOut++;
      if(R.ovClip&&ov0[jj]&&ov0[jj+1]){nSkip++;continue;}"""))

# ③ 填充：跨界段二分求交、截到壳壁
PAIRS.append((
"""      if(R.ovClip&&(ov1[j3]||ov1[j3+1]))continue;
      var idx=s1+j3, b6=pB[idx], o4=cur[b6];
      seg[o4]=pX[idx];seg[o4+1]=pY[idx];seg[o4+2]=pX[idx+1];seg[o4+3]=pY[idx+1];
      cur[b6]=o4+4;""",
"""      var idx=s1+j3, b6=pB[idx], o4=cur[b6];
      var Ax1=pX[idx],Ay1=pY[idx],Bx1=pX[idx+1],By1=pY[idx+1];
      if(R.ovClip&&ov1[j3]&&ov1[j3+1])continue;      /* 两端都在壳外：整段不画 */
      if(R.ovClip&&(ov1[j3]!==ov1[j3+1])){
        /* 跨界段：沿 3D 线段二分找 ρ−ρe(z)=0 的那个点，把端点换成它 */
        var BX=pBx[p2],BY=pBy[p2],BZ=pBz[p2];
        var xa=BX[j3],ya=BY[j3],za=BZ[j3],xb=BX[j3+1],yb=BY[j3+1],zb=BZ[j3+1];
        /* 二分不变量：tOut 处 f>0（在壳外）、tIn 处 f<0（在壳内） */
        var tOut=(ov1[j3]?0:1), tIn=(ov1[j3]?1:0), tm, Xm, Ym, Zm, fm;
        for(var bi=0;bi<14;bi++){
          tm=(tOut+tIn)*0.5;
          Xm=xa+(xb-xa)*tm; Ym=ya+(yb-ya)*tm; Zm=za+(zb-za)*tm;
          fm=Math.sqrt(Xm*Xm+Ym*Ym)-rhoeAt(g,Zm);
          if(fm>0)tOut=tm; else tIn=tm;
        }
        var ts=(tOut+tIn)*0.5;
        var cxp=xa+(xb-xa)*ts, cyp=ya+(yb-ya)*ts, czp=za+(zb-za)*ts;
        var px1=cxp*caz-cyp*saz, py1=cxp*saz+cyp*caz;
        var sx0=ox+k*px1+sec*(py1*cel+czp*sel), sy0=oy-k*(czp*cel-py1*sel);
        if(ov1[j3]){Bx1=sx0;By1=sy0;}else{Ax1=sx0;Ay1=sy0;}
      }
      seg[o4]=Ax1;seg[o4+1]=Ay1;seg[o4+2]=Bx1;seg[o4+3]=By1;
      cur[b6]=o4+4;"""))

for a, b in PAIRS:
    c = out.count(a)
    assert c == 1, '锚点出现 %d 次（应 1）: %r' % (c, a[:60])

new = out
for a, b in PAIRS:
    new = new.replace(a, b)
assert new != out
assert '\r' not in new
assert new.count('pBx.push(bx)') == 1
assert new.count('var BX=pBx[p2]') == 1

tmp = SRC + '.tmp'
io.open(tmp, 'w', encoding='utf-8', newline='').write(new)
assert io.open(tmp, encoding='utf-8', newline='').read() == new
with io.open(SRC, 'w', encoding='utf-8', newline='') as f:
    f.write(new)
print('chars %d -> %d' % (n0, len(new)))
print('md5', hashlib.md5(new.encode('utf-8')).hexdigest()[:12])
os.remove(tmp)
