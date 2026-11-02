# -*- coding: utf-8 -*-
"""_patch_v931_mship.py —— v9.31：SEG 窗加「整机质量 M」输入（2026-11-02）
铁律：r+b / seek(0) / write / truncate；每处 assert count==1；--dry 先看计数。
"""
import hashlib
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
     r"/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")

# 1) HTML：阶数 m 之后加「整机 M」滑条
OLD1 = ('''            <input type="range" id="sSMO" min="0" max="12" step="1" value="0">
            <span class="sv" id="vSMO">0 阶</span>
''')
NEW1 = ('''            <input type="range" id="sSMO" min="0" max="12" step="1" value="0">
            <span class="sv" id="vSMO">0 阶</span>
            <span class="k2" title="整机质量 = 三环机械 19.5 kg + 电源/杜瓦/工质。加速度 F/M 一律按整机算">M总</span>
            <input type="range" id="sSMS" min="19.5" max="2000" step="0.5" value="19.5">
            <span class="sv" id="vSMS">19.5 kg</span>
''')

# 2) SEG 状态加 mship
OLD2 = "var SEG={rout:0.9,B0:2.0,e:0.02,m:0,mech:'C',cur:'doc'};"
NEW2 = "var SEG={rout:0.9,B0:2.0,e:0.02,m:0,mech:'C',cur:'doc',mship:19.5};"

# 3) segCalc：Mring / Mtot 分离
OLD3 = ("  o.Mtot=K.MS[0]+K.MS[1]+K.MS[2];\n"
        "  o.pRatio=o.p[0]/o.p[2];\n"
        "  o.Fsum=Fsum;\n"
        "  o.share=[K.MS[0]/o.Mtot,K.MS[1]/o.Mtot,K.MS[2]/o.Mtot];")
NEW3 = ("  /* v9.31：三环机械质量（结构本身）与整机质量（含电源/杜瓦/工质）必须分开。\n"
        "     加速度 F/M 只认整机；环质量占比只认三环。混用会把 a 报大一个量级。 */\n"
        "  o.Mring=K.MS[0]+K.MS[1]+K.MS[2];\n"
        "  o.Mtot=Math.max(o.Mring,SEG.mship);\n"
        "  o.Madd=o.Mtot-o.Mring;\n"
        "  o.pRatio=o.p[0]/o.p[2];\n"
        "  o.Fsum=Fsum;\n"
        "  o.share=[K.MS[0]/o.Mring,K.MS[1]/o.Mring,K.MS[2]/o.Mring];")

# 4) 加速度行：显示当前整机质量
OLD4 = ("  h+='<div class=\"wr\"><span class=\"k\">加速度 F/M（M=19.5 kg）</span><span class=\"v\">'"
        "+segF(o.a,0)+' m/s² = '+segF(o.ag,1)+' g</span></div>';")
NEW4 = ("  h+='<div class=\"wr\"><span class=\"k\">加速度 F/M（M='+segF(o.Mtot,1)+' kg 整机）</span>"
        "<span class=\"v\">'+segF(o.a,0)+' m/s² = '+segF(o.ag,1)+' g</span></div>';")

# 5) warn 改成动态口径
OLD5 = ("  h+='<div class=\"sub warn\">⚠ 加速度只按三环机械质量 19.5 kg 算，不含电源/杜瓦/工质；'\n"
        "    +'10³~10⁴ m/s² 的量级说明元宝那组推力数没做质量预算，实物必须先给整机质量。</div>';")
NEW5 = ("  h+='<div class=\"sub warn\">⚠ 加速度按<b>整机 '+segF(o.Mtot,1)+' kg</b> 算：三环机械 '+segF(o.Mring,2)\n"
        "    +' kg，其余 '+segF(o.Madd,2)+' kg 是电源/杜瓦/工质（上方「M总」滑条可改）。'\n"
        "    +'元宝那组 10³~10⁴ m/s² 是<b>只除三环 19.5 kg</b> 得来的，做不得数。</div>';")

# 6) 整机质量行
OLD6 = "  h+='<div class=\"wr\"><span class=\"k\">整机质量（三环）</span><span class=\"v\">'+segF(o.Mtot,2)+' kg</span></div>';"
NEW6 = ("  h+='<div class=\"wr\"><span class=\"k\">三环 '+segF(o.Mring,2)+' + 附加 '+segF(o.Madd,2)+' kg</span>"
        "<span class=\"v\">= 整机 '+segF(o.Mtot,1)+' kg</span></div>';")

# 7) 绑定
OLD7 = "segBind('sSMO','vSMO','m',function(x){return Math.round(x)+' 阶';});"
NEW7 = ("segBind('sSMO','vSMO','m',function(x){return Math.round(x)+' 阶';});\n"
        "segBind('sSMS','vSMS','mship',function(x){return x.toFixed(1)+' kg';});")

PAIRS = [(OLD1, NEW1, 'HTML 滑条'), (OLD2, NEW2, 'SEG.mship'), (OLD3, NEW3, 'segCalc Mring'),
         (OLD4, NEW4, '加速度行'), (OLD5, NEW5, 'warn'), (OLD6, NEW6, '整机质量行'),
         (OLD7, NEW7, 'segBind')]

def main():
    dry = '--dry' in sys.argv
    b = open(P, 'rb').read()
    print('BEFORE %d B  md5 %s' % (len(b), hashlib.md5(b).hexdigest()[:10]))
    s = b.decode('utf-8')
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
    assert out.count(b'\r') == b.count(b'\r'), 'CR 数变了'
    f = open(P, 'r+b')
    f.seek(0); f.write(out); f.truncate(); f.close()
    nb = open(P, 'rb').read()
    print('AFTER  %d B  md5 %s  CR %d' % (len(nb), hashlib.md5(nb).hexdigest()[:10], nb.count(b'\r')))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
