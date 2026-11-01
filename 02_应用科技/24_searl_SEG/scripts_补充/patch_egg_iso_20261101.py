# -*- coding: utf-8 -*-
"""patch_egg_iso_20261101.py —— 真等轴测（xyz 轴比 1:1:1）

老师 2026-11-01 晚：「你这个目前看起来没有设置 xyz 等轴比」。

实测（_probe_v9_axis.py，默认视角）：
    k = 48.90，|proj eX| = 48.82，|proj eY| = 28.53，|proj eZ| = 39.81
    ⟹ 轴比 1.000 : 0.581 : 0.815
  投影本身没问题：单位球投影半径恒为 k（rmax=1.000000·k）⟹ 正交、各向同性、没被 CSS 拉扁
  （cv.width/rect.width = cv.height/rect.height = 1.000000）。
  问题在**视角**：正交投影下三轴屏幕长度为
      |eX| = √(cos²az + sin²az·sin²el)
      |eY| = √(sin²az + cos²az·sin²el)
      |eZ| = |cos el|
  等轴测要求 **az = 45° 且 sin²el = 1/3（el = 35.2644°）**，此时三者都等于 √(2/3)。
  旧默认是 az = 0°（el 虽写着 35.264，但滑杆 step=0.5 会把它吸附成 35.5）
  ⟹ 单看俯仰「35.264=真等角」的标签是有误导性的：光有俯仰不够，方位也必须 45°。

改动：
  ① 默认方位 45° + 俯仰 35.2644°；「重置」「复位视角」都回等轴测
  ② #sEL step 0.5 → 0.001（否则 35.264 被吸附成 35.5，轴比差 2%）
  ③ 工具栏加「⚖ 等轴测」一键回位（拖歪了随时找回）
  ④ HUD 实时显示轴比 x:y:z，等于 1:1:1 时打 ✓ —— 可当场核对，不用信我
幂等：以 `ID="iso"` 与 `ISO_EL` 双闸门。
"""
import io
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
     r"/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")

A = []

# ① 常量 + 默认方位
A.append((
    "var az=0,tB=0,lamNow=0,seed=20261014;",
    "/* 等轴测（isometric）角：atan(1/√2) = 35.2644°。**必须配方位 45°** 才能让三根坐标轴\n"
    "   在屏幕上等长（各 √(2/3)）；只给俯仰 35.264° 而方位留在 0° 时轴比是 1 : 0.58 : 0.82，\n"
    "   看着就是「被压扁」的 —— 2026-11-01 老师指出「没有设置 xyz 等轴比」的真正原因。\n"
    "   |eX|=√(cos²az+sin²az sin²el)｜|eY|=√(sin²az+cos²az sin²el)｜|eZ|=|cos el| */\n"
    "var ISO_EL=35.264389682754654, ISO_AZ=45, ISO_AZR=Math.PI/4;\n"
    "var az=ISO_AZR,tB=0,lamNow=0,seed=20261014;"
))

# ② 复位视角回等轴测
A.append((
    "  if(what!=='pan'){R.el=35.264;az=0;setSlider('sEL',35.264);}",
    "  if(what!=='pan'){R.el=ISO_EL;az=ISO_AZR;setSlider('sEL',ISO_EL);setSlider('sAZ',ISO_AZ);}"
))

# ③ 「重置」按钮也回等轴测
A.append((
    "  seedStates(R.np,GEO?GEO:mkGeo(0,P.R),seed);tB=0;az=0;overEMA=-0.02;",
    "  seedStates(R.np,GEO?GEO:mkGeo(0,P.R),seed);tB=0;az=ISO_AZR;overEMA=-0.02;\n"
    "  setSlider('sAZ',ISO_AZ);"
))

# ④ 工具栏按钮
A.append((
    '    <button id="reset" class="gh">重置</button>\n',
    '    <button id="reset" class="gh">重置</button>\n'
    '    <button id="iso" class="gh" title="真等轴测：方位 45° + 俯仰 35.2644°。'
    '这时 x/y/z 三根轴在屏幕上等长（1:1:1），球投成圆、立方体三面一样大。'
    '拖歪了随时点这里回来（HUD 的「轴比」会显示三个数，都是 1.000 就是等轴测）。">⚖ 等轴测</button>\n'
))

# ⑤ 俯仰角滑杆：步长细到能落脚 35.264；标签说清「要配方位 45°」
A.append((
    '        <div class="lab"><span>俯仰角（35.264°=真等角，可负）</span><span class="v" id="vEL">35°</span></div>\n'
    '        <input type="range" id="sEL" min="-89" max="89" step="0.5" value="35.264">',
    '        <div class="lab"><span>俯仰角（等轴测 35.264°，需配方位 45°）</span><span class="v" id="vEL">35.264°</span></div>\n'
    '        <input type="range" id="sEL" min="-89" max="89" step="0.001" value="35.264389682754654">\n'
    '        <div class="hint">三轴屏幕长度 |eX|=√(cos²az+sin²az·sin²el)、|eY|=√(sin²az+cos²az·sin²el)、|eZ|=|cos el|。\n'
    '          <b>只有 az=45° 且 el=35.2644° 时三者才相等</b>（=√(2/3)）；方位留 0° 时是 1 : 0.58 : 0.82。\n'
    '          实时轴比看画面左上 HUD 的「轴比 x:y:z」。</div>'
))

# ⑥ 俯仰角标签格式：整数会丢掉 35.264
A.append((
    "bind('sEL','vEL','el',function(x){return Math.round(x)+'°'});",
    "bind('sEL','vEL','el',function(x){var y=Math.round(x*1000)/1000;return y+'°';});"
))

# ⑦ HUD 加轴比读数
A.append((
    '      <div><span class="k">方位</span> <b id="hAZ">0°</b> <span class="k">· 平移</span> <b id="hPan">0,0</b> <span class="k">px · 视角</span> <b id="hZoom">1.00×</b> <span class="k">（Shift+拖动＝平移）</span></div>',
    '      <div><span class="k">方位</span> <b id="hAZ">0°</b> <span class="k">· 轴比 x:y:z</span> <b id="hAx">—</b> <span class="k">· 平移</span> <b id="hPan">0,0</b> <span class="k">px · 视角</span> <b id="hZoom">1.00×</b> <span class="k">（Shift+拖动＝平移）</span></div>'
))

# ⑧ syncAZ 里刷新轴比 + 三轴/等轴测函数
A.append((
    "  var h=document.getElementById('hAZ');\n"
    "  if(h&&h.textContent!==vs)h.textContent=vs;\n"
    "}",
    "  var h=document.getElementById('hAZ');\n"
    "  if(h&&h.textContent!==vs)h.textContent=vs;\n"
    "  var ax=document.getElementById('hAx');\n"
    "  if(ax){var at=axisText(); if(ax.innerHTML!==at)ax.innerHTML=at;}\n"
    "}\n"
    "/* 三根坐标轴在屏幕上的长度（正交投影，未乘 k；以最大值归一） */\n"
    "function axisTriple(){\n"
    "  var e=R.el*Math.PI/180,se=Math.sin(e),ce=Math.cos(e),ca=Math.cos(az),sa=Math.sin(az);\n"
    "  return [Math.sqrt(ca*ca+sa*sa*se*se),Math.sqrt(sa*sa+ca*ca*se*se),Math.abs(ce)];\n"
    "}\n"
    "function axisText(){\n"
    "  var t=axisTriple(),m=Math.max(t[0],t[1],t[2]),u=function(x){return (x/m).toFixed(3);};\n"
    "  var iso=Math.abs(t[0]-t[1])<2e-3&&Math.abs(t[0]-t[2])<2e-3;\n"
    "  return u(t[0])+' : '+u(t[1])+' : '+u(t[2])+(iso?' <b class=\"eq\">✓ 等轴测</b>':'');\n"
    "}\n"
    "function setIso(){\n"
    "  R.el=ISO_EL; az=ISO_AZR; R.panX=0; R.panY=0; R.zoom=1;\n"
    "  setSlider('sEL',ISO_EL); setSlider('sAZ',ISO_AZ);\n"
    "  /* 自转会让视角漂出等轴测 ⟹ 点这个按钮就把它停掉（按钮文字同步） */\n"
    "  if(R.autoRot){ R.autoRot=false; var b=document.getElementById('btnRotP');\n"
    "    if(b){b.className='gh';b.textContent='自转 关';} }\n"
    "  syncPan(); syncAZ(); fillView();\n"
    "}"
))

# ⑨ 挂按钮
A.append((
    "document.getElementById('btnZen').onclick=function(){resetView('view');};",
    "document.getElementById('iso').onclick=setIso;\n"
    "document.getElementById('btnZen').onclick=function(){resetView('view');};"
))


def main():
    dry = '--dry' in sys.argv
    raw = io.open(P, 'rb').read()
    if b'ISO_EL=35.264389682754654' in raw:
        print('already patched (ISO_EL found) -> skip')
        return 0
    t = raw.decode('utf-8')
    for i, (old, new) in enumerate(A, 1):
        c = t.count(old)
        print('  anchor %d: count=%d' % (i, c))
        assert c == 1, 'anchor %d count=%d != 1' % (i, c)
        t = t.replace(old, new, 1)
    out = t.encode('utf-8')
    print('dry=%s  %d -> %d bytes (%+d)' % (dry, len(raw), len(out), len(out) - len(raw)))
    if dry:
        return 0
    with io.open(P, 'r+b') as f:
        f.seek(0)
        f.write(out)
        f.truncate()
    print('written')
    return 0


if __name__ == '__main__':
    sys.exit(main())
