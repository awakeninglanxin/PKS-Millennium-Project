# -*- coding: utf-8 -*-
"""_patch_v933_designfix.py —— v9.33：设计模式三处修（2026-11-02）

探针 _probe_v9_design 抓出来的真问题（不是断言太严）：
  ① 方案模式把 SEG.rout 改成实算外径（0.30~0.70），**切回「手动」时不恢复** ⟹
     F₁ 从 206.8 kN 变成 1257.4 kN（∝1/r²，r 被留在 0.36）。必须记住进入前的 r_out。
  ② 面板没写质量单位。方案 1 算出 12.74/8.82/14.70 kg，方案 7/8/9 却是 0.50/0.80/1.20 kg
     —— 因为 seg_orbit_spin 的 massOverrides 默认 [500,800,1200] 单位是 **g**，
     与几何不自洽（500 g 的环壁厚不到 1 mm）。要把这句话印在面板上，不能装作没看见。
"""
import hashlib
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
     r"/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")

OLD1 = """var SEGD={mode:0,Yr:2,nFac:1,Br0:0,gap:1.0,eF:2.4,kF:1.2,k2:1.0,"""
NEW1 = """var SEGD={mode:0,_r0:0.9,Yr:2,nFac:1,Br0:0,gap:1.0,eF:2.4,kF:1.2,k2:1.0,"""
assert OLD1 in open(P, encoding='utf-8').read(), '锚点1'

OLD2 = """  if(c)c.addEventListener('change',function(){
    SEGD.mode=parseInt(c.value,10)||0;
    /* 方案模式下三层半径不再是 r_out/3、2/3、1 ⟹ 把 r_out 滑条同步成实算外径，
       否则用户会以为滑条还在管事（实际已由方案接管）。 */
    if(SEGD.mode>0){var g=segGeom();SEG.rout=g.r[2];"""
NEW2 = """  if(c)c.addEventListener('change',function(){
    var was=SEGD.mode;
    SEGD.mode=parseInt(c.value,10)||0;
    /* 🔴 进方案前先记住手动的 r_out，切回「手动」必须还原 ——
       否则 r 被留在方案给的 0.36 m，F₁ ∝ 1/r² 会从 206.8 kN 虚涨到 1257 kN（v9.33 修）。 */
    if(was===0&&SEGD.mode>0){SEGD._r0=SEG.rout;}
    if(SEGD.mode>0){var g=segGeom();SEG.rout=g.r[2];"""
assert OLD2 in open(P, encoding='utf-8').read(), '锚点2'

OLD3 = """    }else{
      var s2=document.getElementById('sSRO');
      if(s2){s2.disabled=false;s2.title='外环半径；内/中/外 = r_out/3、2r_out/3、r_out';}
    }
    segUpd();});"""
NEW3 = """    }else{
      SEG.rout=SEGD._r0;
      var s2=document.getElementById('sSRO'),v2=document.getElementById('vSRO');
      if(s2){s2.disabled=false;s2.value=String(SEG.rout.toFixed(2));
             s2.title='外环半径；内/中/外 = r_out/3、2r_out/3、r_out';}
      if(v2){v2.textContent=SEG.rout.toFixed(2)+' m';}
    }
    segUpd();});"""
assert OLD3 in open(P, encoding='utf-8').read(), '锚点3'

OLD4 = """      else if(k==='mode'){SEGD.mode=(v|0);
        var c=document.getElementById('selSDes');if(c)c.value=String(SEGD.mode);
        var s3=document.getElementById('sSRO'),v3=document.getElementById('vSRO');
        if(SEGD.mode>0){SEG.rout=segGeom().r[2];
          if(s3){s3.disabled=true;}
          if(v3){v3.textContent=SEG.rout.toFixed(2)+' m';}
        }else if(s3){s3.disabled=false;}
        segUpd();}"""
NEW4 = """      else if(k==='mode'){
        var was=SEGD.mode;SEGD.mode=(v|0);
        var c=document.getElementById('selSDes');if(c)c.value=String(SEGD.mode);
        var s3=document.getElementById('sSRO'),v3=document.getElementById('vSRO');
        if(was===0&&SEGD.mode>0){SEGD._r0=SEG.rout;}
        if(SEGD.mode>0){SEG.rout=segGeom().r[2];
          if(s3){s3.disabled=true;}
          if(v3){v3.textContent=SEG.rout.toFixed(2)+' m';}
        }else{
          SEG.rout=SEGD._r0;
          if(s3){s3.disabled=false;s3.value=String(SEG.rout.toFixed(2));}
          if(v3){v3.textContent=SEG.rout.toFixed(2)+' m';}
        }
        segUpd();}"""
assert OLD4 in open(P, encoding='utf-8').read(), '锚点4'

OLD5 = """    h+='<div class="sub">几何由<b>方案 '+SEGD.mode+'</b> 求解：滚筒数 '+o.N.join(' / ')
      +' · 定子极数 '+o.G.poles.join(' / ')+'（方案 9 时 = 质量数）· 密度 ρ='
      +SEGD.rho.toFixed(2)+' g/cm³。</div>';"""
NEW5 = """    h+='<div class="sub">几何由<b>方案 '+SEGD.mode+'</b> 求解：滚筒数 '+o.N.join(' / ')
      +' · 定子极数 '+o.G.poles.join(' / ')+'（方案 9 时 = 质量数）· 密度 ρ='
      +SEGD.rho.toFixed(2)+' g/cm³。</div>';
    h+='<div class="sub warn">⚠ 方案 7/8/9 的质量是 seg_orbit_spin 的默认值 '
      +SEGD.m[0]+'/'+SEGD.m[1]+'/'+SEGD.m[2]+' <b>g</b>（不是 kg）⟹ 折算成 '
      +segF(o.M[0],2)+'/'+segF(o.M[1],2)+'/'+segF(o.M[2],2)+' kg，'
      +'与方案 1 按几何算出的十几 kg 差两个量级。那组默认值本身与几何不自洽'
      +'（500 g 的环壁厚不到 1 mm），要当真就得先把 m 改成 kg 量级。</div>';"""
assert OLD5 in open(P, encoding='utf-8').read(), '锚点5'

PAIRS = [(OLD1, NEW1, '_r0'), (OLD2, NEW2, '下拉绑定'), (OLD3, NEW3, '恢复手动'),
         (OLD4, NEW4, 'setSeg mode'), (OLD5, NEW5, '单位说明')]


def main():
    dry = '--dry' in sys.argv
    b = open(P, 'rb').read()
    s = b.decode('utf-8')
    print('BEFORE %d B  md5 %s' % (len(b), hashlib.md5(b).hexdigest()[:10]))
    ok = True
    for old, new, tag in PAIRS:
        c = s.count(old)
        print('  [%s] count=%d %s' % (tag, c, 'OK' if c == 1 else '✗ ABORT'))
        if c != 1:
            ok = False
    if not ok or dry:
        print('DRY / ABORT —— 未写盘')
        return 1
    for old, new, tag in PAIRS:
        s = s.replace(old, new, 1)
    out = s.encode('utf-8')
    assert out.count(b'\r') == b.count(b'\r')
    f = open(P, 'r+b')
    f.seek(0); f.write(out); f.truncate(); f.close()
    nb = open(P, 'rb').read()
    print('AFTER  %d B  md5 %s  </html> %d' %
          (len(nb), hashlib.md5(nb).hexdigest()[:10], nb.decode('utf-8').count('</html>')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
