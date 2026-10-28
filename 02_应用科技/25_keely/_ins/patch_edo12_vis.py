# -*- coding: utf-8 -*-
"""图 3b：把「闭合误差」从读数变成画布上能看见的实物 ——
   画起点/终点两个点 + 连线；精确闭合档两点重合（不画），
   含无理音程时两点分开，虚线长度就是误差。"""
import io

P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/25_keely/09_Dynasphere振动几何_康普顿波长与超导交互详解.html'
NL = '\r\n'
s = io.open(P, encoding='utf-8', newline='').read()

def rep(tag, a, b):
    global s
    a = a.replace('\n', NL); b = b.replace('\n', NL)
    n = s.count(a)
    assert n == 1, '[%s] 锚点命中 %d 次' % (tag, n)
    s = s.replace(a, b, 1)
    print('  ✓ %-30s Δ%+d' % (tag, len(b) - len(a)))

rep('起终点分离可视化',
"""    /* 中心点 */
    c.fillStyle='#12161c'; c.beginPath(); c.arc(cx,cy,2.6,0,6.2832); c.fill();""",
"""    /* 中心点 */
    c.fillStyle='#12161c'; c.beginPath(); c.arc(cx,cy,2.6,0,6.2832); c.fill();
    /* ★ 起点 / 终点的分离量 = 闭合误差的【可见化】：
       精确闭合档（2:3:5 纯律）两点严格重合 ⇒ 只看到一个蓝点、不画连线；
       含无理音程（12 平均律 2^(s/12)）两点分开，橙色虚线的长度就是误差。
       这样"残差非零"不再只是一个数字，画布上直接看得见。 */
    var pS=pathAt(0), pE=pathAt(T);
    var xs=cx+pS[0]*sc, ys=cy-pS[1]*sc, xe=cx+pE[0]*sc, ye=cy-pE[1]*sc;
    var dPx=Math.hypot(xs-xe,ys-ye);
    if(dPx>2.5){
      c.strokeStyle='#b4531f'; c.lineWidth=1.7; c.setLineDash([5,4]);
      c.beginPath(); c.moveTo(xs,ys); c.lineTo(xe,ye); c.stroke(); c.setLineDash([]);
      c.fillStyle='#1b4f9c'; c.beginPath(); c.arc(xs,ys,3.8,0,6.2832); c.fill();
      c.fillStyle='#b4531f'; c.beginPath(); c.arc(xe,ye,3.8,0,6.2832); c.fill();
      c.textAlign='right'; c.font='11px Consolas,monospace'; c.fillStyle='#b4531f';
      c.fillText('● 起点 → ● 终点：不重合（误差 '+(dPx/sc).toFixed(4)+'）',W-pr,16);
    }else{
      c.textAlign='right'; c.font='11px Consolas,monospace'; c.fillStyle='#1b6b3a';
      c.fillText('● 起点 = 终点：精确闭合（误差 0）',W-pr,16);
    }""")

rep('正文补起终点说明',
"""    切换后读数立刻显示「闭合残差非零」——同一张图上可直接对比
    <b>2:3:5 纯律（残差 0）</b>与<b>12 平均律（残差非零）</b>的差别。""",
"""    切换后读数立刻显示「闭合残差非零」——同一张图上可直接对比
    <b>2:3:5 纯律（残差 0）</b>与<b>12 平均律（残差非零）</b>的差别。
    图上还会把<b>起点（蓝点）与终点（橙点）</b>标出来：精确闭合档两点严格重合（右上角写"精确闭合"），
    含无理音程时两点分开、中间那条<b>橙色虚线</b>的长度就是闭合误差 ⇒ 残差不再只是一个数字。""")

io.open(P, 'w', encoding='utf-8', newline='').write(s)
print('patched, codepoints =', len(s))
