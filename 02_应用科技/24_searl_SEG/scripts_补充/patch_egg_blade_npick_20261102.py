# -*- coding: utf-8 -*-
"""刀瓣场：加「n 刀」可调选项卡（快选挡位），并把「两处同阶」显式化。

改 7 处：
  ① HTML  rowNB 的滑块后插 <div id="bladeNPick">（chips 由 JS 生成）
  ② CSS   加 button.gh.dim（关态时挡位整体淡一档，但仍看得出当前 n）
  ③ JS    新增 BLADE_PICK / syncBladeChips / setBladeN（提成顶层函数）
  ④ JS    setBlade 末尾同步 chips
  ⑤ JS    pickBladeN：点挡位 = 自动开刀瓣场 + 切 n（唯一入口）
  ⑥ JS    bladeP() 增加 vrN / vzN / same（让探针能断言「同阶」）
  ⑦ JS    HUD 显示「vr 阶 / vz 阶 ⟹ 同阶 ✓ C_n 等变」

用法：python patch_egg_blade_npick_20261102.py [--file <路径>] [--dry]
"""
import argparse, hashlib, io, os, sys

DEF = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"

A_ROW = ('        <input type="range" id="sNB" min="2" max="12" step="1" value="3" disabled>')

A_ADD = A_ROW + '''
        <div class="presets" id="bladeNPick" title="点一下直接切到 n 刀（会自动打开刀瓣场，并让 vr / vz 两处同阶）"></div>'''

C_CSS_OLD = 'button.gh.on{background:var(--acc2);border-color:var(--acc2);color:#fff;box-shadow:none}'
C_CSS_NEW = C_CSS_OLD + '''
button.gh.dim{opacity:.5}'''

JS_ANCHOR = "var _blBtn=document.getElementById('btnBlade');"

JS_NEW = r'''/* ── n 刀快选挡位（选项卡）────────────────────────────────────────────
   🔴 唯一入口：pickBladeN → setBlade(true) + setBladeN(n)。
      三个入口各写一套是 2026-11-01 相似律锁定踩过的坑，这里不再犯第二次。 */
var BLADE_PICK=[2,3,4,5,6,8,10,12];
function setBladeN(n){
  R.NBL=Math.max(2,Math.min(12,Math.round(n)));
  var s=document.getElementById('sNB'); if(s)s.value=String(R.NBL);
  var v=document.getElementById('vNB'); if(v)v.textContent=String(R.NBL);
  syncBladeChips();
  applySim();markDirty();
}
function syncBladeChips(){
  var box=document.getElementById('bladeNPick'); if(!box)return;
  var i,btns=box.getElementsByTagName('button');
  for(i=0;i<btns.length;i++){
    var nb=btns[i].getAttribute('data-nb')|0;
    btns[i].className='gh'+((nb===(R.NBL|0))?' on':'')+(R.bladeOn?'':' dim');
  }
}
function pickBladeN(n){
  n=Math.max(2,Math.min(12,Math.round(n)));
  if(!R.bladeOn)setBlade(true);   /* 选 n 刀 = 明确要用这个功能 */
  setBladeN(n);
}
(function(){
  var box=document.getElementById('bladeNPick'); if(!box)return;
  var i,b;
  for(i=0;i<BLADE_PICK.length;i++){
    b=document.createElement('button');
    b.className='gh'; b.setAttribute('data-nb',String(BLADE_PICK[i]));
    b.textContent=BLADE_PICK[i]+' 刀';
    b.onclick=function(){pickBladeN(this.getAttribute('data-nb')|0);};
    box.appendChild(b);
  }
  syncBladeChips();
})();
'''

# ③ __egg 里的内联 setBladeN → 指向顶层函数
E_EGG_OLD = ("    setBlade:setBlade,setBladeN:function(n){R.NBL=Math.max(2,Math.min(12,Math.round(n)));"
             "var s=document.getElementById('sNB');if(s)s.value=String(R.NBL);"
             "var v=document.getElementById('vNB');if(v)v.textContent=String(R.NBL);"
             "applySim();markDirty();},")
E_EGG_NEW = "    setBlade:setBlade,setBladeN:setBladeN,pickBladeN:pickBladeN,"

# ④ setBlade 末尾同步 chips
D_OLD = """  ['sNB','sKT','sBL'].forEach(function(id){
    var s=document.getElementById(id);
    if(s){s.disabled=!R.bladeOn;s.style.opacity=R.bladeOn?'':'0.45';}
  });
  applySim();markDirty();
}"""
D_NEW = """  ['sNB','sKT','sBL'].forEach(function(id){
    var s=document.getElementById(id);
    if(s){s.disabled=!R.bladeOn;s.style.opacity=R.bladeOn?'':'0.45';}
  });
  syncBladeChips();
  applySim();markDirty();
}"""

# ⑥ bladeP 增加同阶字段
F_OLD = ("    bladeP:function(){return {NBL:P.NBL,KTZ:P.KTZ,BL:P.BL,CN:P.CN,EPS:P.EPS};},"
         "fieldAt:fieldAt,")
F_NEW = ("    /* vrN/vzN/same：让探针能直接断言「两处同阶」。关态时 vz 仍是写死的 m=2，故 vzN=2。 */\n"
         "    bladeP:function(){var nb=(P.NBL|0)||3;\n"
         "      return {NBL:P.NBL,KTZ:P.KTZ,BL:P.BL,CN:P.CN,EPS:P.EPS,\n"
         "              vrN:nb,vzN:(P.CN?nb:2),same:!!P.CN};},fieldAt:fieldAt,")

# ⑦ HUD 显示两处阶数
G_OLD = """    +'（峰值恒落在 k=n ⟹ 刀数 = n；n 越大瓣越浅，这是几何必然）。';"""
G_NEW = """    +'（峰值恒落在 k=n ⟹ 刀数 = n；n 越大瓣越浅，这是几何必然）。'
    +'<br>vr 阶 = '+nb+'，vz 阶 = '+(P.CN?nb:2)
    +(P.CN?(' ⟹ <b>两处同阶 ✓ 整场 C<sub>'+nb+'</sub> 等变</b>')
          :'（关态：vz 仍是写死的 m=2，与 vr 的 m=3 不同阶）');"""


def one(s, old, new, tag):
    c = s.count(old)
    assert c == 1, '%s 锚点命中 %d 次（应为 1）' % (tag, c)
    return s.replace(old, new, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', default=DEF)
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()

    raw = open(a.file, 'rb').read()
    s = raw.decode('utf-8')
    b0, crlf0 = len(raw), raw.count(b'\r\n')
    print('原文件 %d B · CRLF %d · md5 %s' % (b0, crlf0, hashlib.md5(raw).hexdigest()[:10]))

    s = one(s, A_ROW, A_ADD, '① rowNB 插 chips 容器')
    s = one(s, C_CSS_OLD, C_CSS_NEW, '② CSS .gh.dim')
    s = one(s, JS_ANCHOR, JS_NEW + JS_ANCHOR, '③ 新增 setBladeN / syncBladeChips / pickBladeN')
    s = one(s, D_OLD, D_NEW, '④ setBlade 同步 chips')
    s = one(s, E_EGG_OLD, E_EGG_NEW, '⑤ __egg.setBladeN 指向顶层函数')
    s = one(s, F_OLD, F_NEW, '⑥ bladeP 加 vrN/vzN/same')
    s = one(s, G_OLD, G_NEW, '⑦ HUD 显示两处阶数')

    out = s.encode('utf-8')
    crlf1 = out.count(b'\r\n')
    assert crlf1 == crlf0, '换行被改动：%d → %d' % (crlf0, crlf1)
    # 位置自检：chips 容器必须在 body 内、在 </body> 之前
    i_chip = s.index('id="bladeNPick"')
    i_body = s.index('<body')
    i_end = s.index('</body>')
    assert i_body < i_chip < i_end, 'chips 容器不在 body 内！%d / %d / %d' % (i_body, i_chip, i_end)

    print('新文件 %d B（+%d）· CRLF %d · md5 %s' % (len(out), len(out) - b0, crlf1,
                                                   hashlib.md5(out).hexdigest()[:10]))
    print('chips 位置 %d ∈ (body %d, /body %d) ✓' % (i_chip, i_body, i_end))
    if a.dry:
        print('--dry 未落盘')
        return 0
    f = open(a.file, 'r+b'); f.seek(0); f.write(out); f.truncate(); f.close()
    after = open(a.file, 'rb').read()
    assert hashlib.md5(after).hexdigest() == hashlib.md5(out).hexdigest(), '落盘校验失败'
    print('已落盘', a.file)
    return 0


if __name__ == '__main__':
    sys.exit(main())
