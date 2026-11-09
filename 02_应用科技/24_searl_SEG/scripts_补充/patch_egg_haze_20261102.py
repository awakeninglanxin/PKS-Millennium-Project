# -*- coding: utf-8 -*-
"""v9.18：把「泛光」和「光雾」拆成两个独立开关，**光雾默认关**。

老师 2026-11-02：「泛光和光雾 是作为可选项，但光雾 不作为默认项打开。」

  · 泛光 bloom（1/3 缩小 ≈ 3 px 锐光）—— 让线本身发亮、交叉处成亮斑。默认 0.55。
  · 光雾 haze （1/10 缩小 ≈ 10 px 弥散）—— 整团化开成雾。**默认 0（关）**。

两者都是 `lighter` 叠回，只是模糊半径与权重不同；各自有滑条，0 即关闭。
"""
import hashlib
import os
import sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 '..', 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

A_OLD = """       /* v9.16 泛光强度：0 = 关（旧观感逐位不变）；0.4~0.7 像参考图的「流光」。 */
       bloom:0.55,"""
A_NEW = """       /* v9.16 泛光（1/3 缩小、≈3 px 锐光）：0 = 关；0.4~0.7 像参考图的「流光」。
          v9.18 光雾（1/10 缩小、≈10 px 弥散）单独一个开关，**默认 0 = 不打开**。 */
       bloom:0.55,haze:0,"""

B_OLD = """var _bcv=[null,null],_bcx=[null,null];
/* 两个尺度：1/3 ≈ 3px 锐光（让线本身发亮）；1/10 ≈ 10px 弥散（整团化开成光雾）。
   权重分开给：锐光负责「亮」，弥散负责「体积」；加起来观感最接近参考图的流光。 */
var BLOOM_DIV=[3,10], BLOOM_W=[0.60,0.46];
function bloomPass(amt){
  if(!(amt>0)||!W||!H) return;
  var lightish=document.body.classList.contains('light');
  for(var i=0;i<2;i++){
    var dv=BLOOM_DIV[i], wt=BLOOM_W[i]*(lightish?0.45:1);
    var a=amt*wt; if(a<=0.002) continue;"""

B_NEW = """var _bcv=[null,null],_bcx=[null,null];
/* 两个尺度、两个独立开关（v9.18，按老师要求拆开）：
     [0] 1/3 缩小 ≈ 3 px —— 泛光 bloom：线本身发亮、交叉成亮斑
     [1] 1/10 缩小 ≈ 10 px —— 光雾 haze：整团化开成雾（**默认关**）
   权重分开给：锐光负责「亮」，弥散负责「体积」。 */
var BLOOM_DIV=[3,10], BLOOM_W=[0.60,0.46];
function bloomPass(amt,haze){
  var lv=[amt||0,haze||0];
  if(!(lv[0]>0||lv[1]>0)||!W||!H) return;
  var lightish=document.body.classList.contains('light');
  for(var i=0;i<2;i++){
    var dv=BLOOM_DIV[i], wt=BLOOM_W[i]*(lightish?0.45:1);
    var a=lv[i]*wt; if(a<=0.002) continue;"""

C_OLD = """  bloomPass(R.bloom);"""
C_NEW = """  bloomPass(R.bloom,R.haze);"""

D_OLD = """      <div class="row">
        <div class="lab"><span>泛光 · 流光</span><span class="v" id="vBLM">0.55</span></div>
        <input type="range" id="sBLM" min="0" max="1.5" step="0.05" value="0.55">
        <div class="hint">把整幅缩到 1/3 再放大叠回（加色混合）⟹ 细线融合成有体积感的辉光。
          <b>0 = 关</b>（回到旧观感）。调大会让交叉处堆成亮斑，像参考图的「流光」。</div>
      </div>"""
D_NEW = """      <div class="row">
        <div class="lab"><span>泛光 · 流光</span><span class="v" id="vBLM">0.55</span></div>
        <input type="range" id="sBLM" min="0" max="1.5" step="0.05" value="0.55">
      </div>
      <div class="row">
        <div class="lab"><span>光雾 · 弥散</span><span class="v" id="vHZ">0</span></div>
        <input type="range" id="sHZ" min="0" max="1.5" step="0.05" value="0">
        <div class="hint"><b>泛光</b>把整幅缩到 1/3 再放大叠回（加色混合）⟹ 细线变亮、交叉处成亮斑（约 3 px）；
          <b>光雾</b>再缩到 1/10 叠一层（约 10 px）⟹ 整团化开成雾。两个都可单独关，
          <b>光雾默认 0（关）</b>。想更接近参考图那种大范围流光，就把光雾推到 0.4~0.6。</div>
      </div>"""

E_OLD = """bind('sBLM','vBLM','bloom',f2);"""
E_NEW = """bind('sBLM','vBLM','bloom',f2);
bind('sHZ','vHZ','haze',f2);"""


def main():
    dry = '--dry' in sys.argv
    d = open(P, 'rb').read().decode('utf-8')
    if 'R.haze' in d:
        print('ALREADY PATCHED — 幂等，未改动')
        return 0
    for name, old in (('A', A_OLD), ('B', B_OLD), ('C', C_OLD), ('D', D_OLD), ('E', E_OLD)):
        c = d.count(old)
        assert c == 1, 'anchor %s count=%d' % (name, c)
    b = d.replace(A_OLD, A_NEW).replace(B_OLD, B_NEW).replace(C_OLD, C_NEW) \
         .replace(D_OLD, D_NEW).replace(E_OLD, E_NEW).encode('utf-8')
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
