# -*- coding: utf-8 -*-
"""v9.17：双锥初值改成**严格成对镜像**，修回「⇅ 上下等密」标定。

问题（_probe_v9_symlock 实测 5 FAIL）：
  双锥档下 symRatio 的配对镜像失效 —— 它靠 `pf=1` 把种子 z 取反再跑一遍来消抽样偏置，
  这假设「种子在 z=0 附近，镜像前后是同一点」。双锥种子 |z| 可到 3.8，镜像后落到
  蛋形另一侧，ρe 完全不同 ⟹ 两 pass 样本不再对称 ⟹ 密度比 0.68~0.78 且不随 Ω₀ 跨 1，
  标定退化成写死 3.0。

修法：双锥种子**每两颗一组**，共用 (|z|, κ, φ)，只差 z 符号；|z| 上限取
  min(ZHI, −ZLO) ⟹ 两侧都落在泡内且完全对称。ρ 取 min(ρe(+|z|), ρe(−|z|)) 同样对称。

这样 pf=0/1 两 pass 的初值严格互为镜像，等密基线回到 1 附近，标定重新能找到过零点。
"""
import hashlib
import os
import sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 '..', 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

OLD = """    if(R.seedMode===2){
      /* ★ 默认档：双锥漏斗。|z| 在 0.14~0.95 限内均布，ρ=κ·ρe(z)（κ∈0.30~0.95）
         ⟹ 种子正好铺在「从赤道边缘一路收到南北极」的两张锥面上。
         z 侧用各自的极限（λ>0 时 ZHI≠|ZLO|，不能用 ZHI 对称）。
         极区 ρe→0 ⟹ ρ 自动收成窄口，这就是漏斗的嘴。 */
      var tz=0.14+0.81*rnd();
      var zlim=(i%2===0)?g0.ZHI:g0.ZLO;
      z0v=tz*zlim;
      var re2=Math.min(g0.rhoe0,rhoeAt(g0,z0v));
      rho0=(0.30+0.65*rnd())*re2;
      ph0=rnd()*2*Math.PI;
    }else if(R.seedMode===1){"""

NEW = """    if(R.seedMode===2){
      /* ★ 默认档：双锥漏斗。种子铺在「从赤道边缘一路收到南北极」的两张锥面上。
         🔴 必须**每两颗一组**共用 (|z|,κ,φ)、只差 z 符号：symRatio 的配对统计
            （pf=1 把 z 取反再跑一遍）假设初值严格镜像。实测成对之前密度比
            0.68~0.78 且不随 Ω₀ 跨 1 ⟹ 「⇅ 上下等密」标定退化成写死 3.0。
         🔴 |z| 上限取 min(ZHI,−ZLO)：λ>0 时蛋形上下不等高，用单侧极限会让
            另一侧种子跑到泡外，对称性立刻丢掉。 */
      if((i&1)===0){
        _cz=0.14+0.81*rnd();
        _ck=0.30+0.65*rnd();
        _cp=rnd()*2*Math.PI;
      }
      var zmax=Math.min(g0.ZHI,-g0.ZLO);
      var az=_cz*zmax;
      var re2=Math.min(g0.rhoe0,rhoeAt(g0,az),rhoeAt(g0,-az));
      rho0=_ck*re2; ph0=_cp;
      z0v=(i&1)?-az:az;
    }else if(R.seedMode===1){"""

OLD2 = """  CIX=[];CIY=[];CIZ=[];
  for(var i=0;i<N;i++){
    var rho0,ph0,z0v;"""
NEW2 = """  CIX=[];CIY=[];CIZ=[];
  var _cz=0,_ck=0,_cp=0;   /* 双锥档的「组参数」缓存（每两颗一组，严格镜像） */
  for(var i=0;i<N;i++){
    var rho0,ph0,z0v;"""


def main():
    dry = '--dry' in sys.argv
    d = open(P, 'rb').read().decode('utf-8')
    if '_cz=' in d:
        print('ALREADY PATCHED — 幂等，未改动')
        return 0
    for name, old in (('OLD', OLD), ('OLD2', OLD2)):
        c = d.count(old)
        assert c == 1, 'anchor %s count=%d' % (name, c)
    b = d.replace(OLD, NEW).replace(OLD2, NEW2).encode('utf-8')
    if dry:
        print('DRY ok: %d -> %d' % (len(d.encode()), len(b)))
        return 0
    with open(P, 'r+b') as f:
        f.seek(0)
        f.write(b)
        f.truncate()
    raw = open(P, 'rb').read()
    print('WROTE %d  md5 %s  CRLF %d' % (len(raw), hashlib.md5(raw).hexdigest()[:10], raw.count(b'\r\n')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
