# -*- coding: utf-8 -*-
"""
v9.19b 双线并绕 —— UI 层（按钮 + 相位滑条 + __egg 接口）

按钮放「⇄ 反流」「↺ 严格逆时」右边，第三个流向开关。
相位滑条放参数面板「光雾」下方（0~180°，默认 90°）。
"""
import sys, os, hashlib

MAIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                    'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

# ── 1. 按钮（跟在「严格逆时」后面，同一个 .presets 行） ───────────────────
BTN_OLD = '。想看「倒流但仍有界」请只用左边那个 ⇄ 反流。">↺ 严格逆时 · 关</button></div>'
BTN_NEW = ('。想看「倒流但仍有界」请只用左边那个 ⇄ 反流。">↺ 严格逆时 · 关</button>'
'<button class="gh" id="btnDual" title="双线并绕：同一结构里**同时**跑正流与反流两族粒子，'
'各占一半（i 奇偶分）。反流那族绕 z 整体偏 90°（俯视图可调）⟹ 手臂彼此错开、'
'一出一入交替，像特斯拉双线并绕（两线电流异向）。子午剖面里两族落在**同一条曲线**上，'
'只是一边走一边反向 ⟹ 轮廓更实、更干净。⚠ 这是「两族共存」，不是「场相加」：'
'v + (−v) ≡ 0。真正叠加的是密度 n = n₊ + n₋，各自被自己的场输运、彼此不作用。'
'默认关。">⇄⇄ 双线并绕 · 关</button></div>')

# ── 2. 相位滑条（插在「光雾」行之前） ────────────────────────────────────
SLD_OLD = """      <div class="row">
        <div class="lab"><span>光雾 · 弥散</span><span class="v" id="vHZ">0</span></div>"""
SLD_NEW = """      <div class="row">
        <div class="lab"><span>双线相位差</span><span class="v" id="vDP">90°</span></div>
        <input type="range" id="sDP" min="0" max="180" step="5" value="90">
        <div class="hint">只对「⇄⇄ 双线并绕」有效：反流那族绕 z 整体转过的角度。
          <b>90° 时两族的臂正好插在对方空档里</b>（一出一入最清楚）；0° 两族重合、看不出交替；
          180° 也不重合但会与「镜像档」混淆。转多少度都行 —— 环向速度 w 只依赖 ρ，
          所以两族的相对方位差<b>在运动中守恒</b>，不会自己并成一条。</div>
      </div>
      <div class="row">
        <div class="lab"><span>光雾 · 弥散</span><span class="v" id="vHZ">0</span></div>"""

# ── 3. bind 调用 ────────────────────────────────────────────────────────
BIND_OLD = "bind('sBLM','vBLM','bloom',f2);"
BIND_NEW = ("bind('sBLM','vBLM','bloom',f2);\n"
            "/* v9.19 双线相位差：改了要重算轨迹（桶号/相位都在积分里） */\n"
            "bind('sDP','vDP','dualPhi',function(v){return v.toFixed(0)+'\\u00b0';},function(){markDirty();});")

# ── 4. setDual + 按钮绑定（放在 setFlowRev 初始化之后） ───────────────────
FN_OLD = """setFlowRev(false);   /* 初始化：按钮文字 + P.FLIP=0 */"""
FN_NEW = """setFlowRev(false);   /* 初始化：按钮文字 + P.FLIP=0 */
/* v9.19 双线并绕唯一入口（按钮 / __egg 都走这里） */
function setDual(on){
  R.dualFlow=!!on;
  var b=document.getElementById('btnDual');
  if(b){b.textContent='⇄⇄ 双线并绕 · '+(R.dualFlow?'开':'关');
        b.className='gh'+(R.dualFlow?' on':'');}
  var h=document.getElementById('hDual');
  if(h)h.className='hint'+(R.dualFlow?'':' dim');
  markDirty();
}
var _duBtn=document.getElementById('btnDual');
if(_duBtn)_duBtn.onclick=function(){setDual(!R.dualFlow);};"""

# ── 5. __egg 暴露（探针用） ─────────────────────────────────────────────
API_OLD = "    setTimeRev:setTimeRev,timeRevOn:function(){return !!R.timeRev;},"
API_NEW = ("    setTimeRev:setTimeRev,timeRevOn:function(){return !!R.timeRev;},\n"
           "    /* 双线并绕：开关 / 相位 / 族别（0 正流,1 反流） */\n"
           "    setDual:setDual,dualOn:function(){return !!R.dualFlow;},\n"
           "    setDualPhi:function(v){setSlider('sDP',v);return R.dualPhi;},\n"
           "    dualPhi:function(){return R.dualPhi;},\n"
           "    spcOf:function(i){return (R.dualFlow&&(i&1))?1:0;},")

EDITS = [
    ('U1 按钮 btnDual', BTN_OLD, BTN_NEW),
    ('U2 相位滑条 sDP', SLD_OLD, SLD_NEW),
    ('U3 bind sDP', BIND_OLD, BIND_NEW),
    ('U4 setDual + 绑定', FN_OLD, FN_NEW),
    ('U5 __egg 接口', API_OLD, API_NEW),
]


def main():
    dry = '--dry' in sys.argv
    data = open(MAIN, 'rb').read()
    txt = data.decode('utf-8')
    if 'btnDual' in txt:
        print('[SKIP] 已经打过 v9.19b UI 补丁')
        return 0
    for name, old, new in EDITS:
        c = txt.count(old)
        if c != 1:
            print('[FAIL] %s：锚点命中 %d 次' % (name, c))
            return 2
        txt = txt.replace(old, new)
        print('[OK] %s' % name)
    out = txt.encode('utf-8')
    print('--- 体量 %d -> %d (+%d) ---' % (len(data), len(out), len(out) - len(data)))
    if dry:
        print('[DRY] 未写盘'); return 0
    with open(MAIN, 'r+b') as f:
        f.seek(0); f.write(out); f.truncate()
    chk = open(MAIN, 'rb').read()
    print('WROTE', len(chk), hashlib.md5(chk).hexdigest()[:10],
          'CRLF', chk.count(b'\r\n'), 'LF', chk.count(b'\n'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
