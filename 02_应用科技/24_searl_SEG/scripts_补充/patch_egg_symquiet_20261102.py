# -*- coding: utf-8 -*-
"""v9.15：把「⇅ 上下等密」的标定过程静默掉。

老师 2026-11-02 要求：「网页打开后不需要这个『标定 1/4』的变化」。
原行为：默认开等密 ⟹ 首帧后自动标定 4 个 λ 点，按钮一路红底显示
「⇅ 标定 0/4 → 4/4 → ⇅ 等密 ON」，打开就能看到红色闪烁。

改法：
  1. 加 SYM_VERBOSE=false 开关；symBtn 静默时**只切 on 态**，不改文案、
     不写红底内联样式 ⟹ 按钮恒为「⇅ 上下等密」，打开后不跳不变色。
  2. boot 里在自动标定之前先把按钮置成静态 on（避免「gh → gh on」这一下抖动）。
  3. 保留 --verbose 口子：以后想调试，把 SYM_VERBOSE 改 true 即可复原旧行为。

幂等：靠 SYM_VERBOSE 标记 + 断言每个锚点恰好 1 次。
"""
import hashlib
import os
import sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 '..', 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')

A_OLD = """function symBtn(txt,hot){
  var b=document.getElementById('btnSym');
  if(!b) return;
  if(txt) b.textContent=txt;"""

A_NEW = """/* 静默开关（v9.15）：老师要求打开网页时**不要看到「标定 k/4」的红底闪烁**。
   false ⟹ 按钮文案恒为「⇅ 上下等密」，只切 on 态；true ⟹ 恢复旧的进度显示。 */
var SYM_VERBOSE=false;
function symBtn(txt,hot){
  var b=document.getElementById('btnSym');
  if(!b) return;
  if(!SYM_VERBOSE){
    b.className='gh'+(hot?' on':'');
    b.style.background='';b.style.color='';b.style.borderColor='';
    return;
  }
  if(txt) b.textContent=txt;"""

B_OLD = """  if(SYM_DEF) setTimeout(function(){ if(!R.symLock&&!symJob) symStart(); },900);"""

B_NEW = """  /* 先把按钮置成静态「已开启」，再开始标定 ⟹ 打开时按钮不跳不变色（v9.15）。 */
  var _bs=document.getElementById('btnSym');
  if(_bs&&SYM_DEF){ _bs.className='gh on'; }
  if(SYM_DEF) setTimeout(function(){ if(!R.symLock&&!symJob) symStart(); },900);"""


def main():
    dry = '--dry' in sys.argv
    d = open(P, 'rb').read().decode('utf-8')
    if 'var SYM_VERBOSE=' in d:
        print('ALREADY PATCHED (SYM_VERBOSE found) — 幂等，未改动')
        return 0
    for name, old in (('A', A_OLD), ('B', B_OLD)):
        c = d.count(old)
        assert c == 1, 'anchor %s count=%d' % (name, c)
    d2 = d.replace(A_OLD, A_NEW).replace(B_OLD, B_NEW)
    assert d2.count('var SYM_VERBOSE=false;') == 1
    b = d2.encode('utf-8')
    if dry:
        print('DRY ok: %d -> %d bytes' % (len(d.encode()), len(b)))
        return 0
    with open(P, 'r+b') as f:
        f.seek(0)
        f.write(b)
        f.truncate()
    raw = open(P, 'rb').read()
    print('WROTE %d bytes  md5 %s  CRLF %d' % (len(raw), hashlib.md5(raw).hexdigest()[:10], raw.count(b'\r\n')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
