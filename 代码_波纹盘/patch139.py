# -*- coding: utf-8 -*-
"""补丁139 v2（师示 2026-12-11）：全局 N_arm(#s_arm) ⇄ 蛋形独立臂数 EQQ_ARM(#eggEarm) 双向联动。
根因：两套变量隔离，蛋形 q 档 3D 母线读 EQQ_ARM，拖全局 N_arm 只改 P.arm 数字、几何不动。
v2 修正：v1 把监听直接绑在元素上，但 #s_arm 由 buildUI() 动态生成、IIFE 执行时还不存在 ⇒
         改用 document 级事件委托（捕获阶段 input），不依赖元素创建时机。
修法：两滑条镜像同一值；量程统一 0~16；linking 标志防递归；
      dispatch input 触发对方原有 handler → 几何真重建。
幂等：锚点命中!=1 即 SystemExit。所有 rep 在 write 之前。"""
import io

P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(P, encoding='utf-8').read()

def rep(old, new, tag):
    n = s.count(old)
    if n != 1:
        raise SystemExit('FAIL %s: anchor count=%d (need 1)' % (tag, n))
    return s.replace(old, new, 1)

# --- 139a: 蛋形臂数滑条量程 0~12 -> 0~16（与全局 N_arm 一致，联动不脱节） ---
_A = '<input id="eggEarm" type="range" min="0" max="12" step="1" value="0">'
_B = '<input id="eggEarm" type="range" min="0" max="16" step="1" value="0">'
s = rep(_A, _B, 'p139-max')

# --- 139b: document 级事件委托版联动（插在补丁110 eggEarm IIFE 之前即可，不依赖元素时机） ---
_ANCHOR = "  (function(){\n    var ea = document.getElementById('eggEarm');"
_IIFE = r'''  /* 补丁139 v2：全局 N_arm(#s_arm) ⇄ 蛋形独立臂数(#eggEarm) 双向联动。
     蛋形 3D 母线读 EQQ_ARM，必须把全局滑条值同步过去，否则蛋形档拖 N_arm 几何不动。
     用 document 捕获阶段事件委托：#s_arm 由 buildUI() 动态生成，元素级绑定会漏。
     dispatch input 触发对方原有 handler（buildUI / 补丁110），保证两边几何都真重建。 */
  (function(){
    var linking = false;
    function mirror(from, to, labId){
      if (linking || !from || !to) return;
      var v = +from.value;
      linking = true;
      to.value = v;
      var lab = document.getElementById(labId);
      if (lab) lab.textContent = String(v);
      try { to.dispatchEvent(new Event('input', {bubbles:true})); } catch (e){}
      linking = false;
    }
    document.addEventListener('input', function(ev){
      if (linking) return;
      var id = ev.target && ev.target.id;
      if (id === 's_arm')      mirror(ev.target, document.getElementById('eggEarm'), 'eggEarmv');
      else if (id === 'eggEarm') mirror(ev.target, document.getElementById('s_arm'), 'v_arm');
    }, true);
  })();
'''
s = rep(_ANCHOR, _IIFE + _ANCHOR, 'p139-link')

# --- 139c: 在 write 之前留运行日志 ---
_W = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
s = rep(_W,
    "print('  + 补丁139：N_arm ⇄ EQQ_ARM 双向联动（document委托/量程0~16/防递归/几何真同步）')\n" + _W,
    'p139-log')

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('OK patch139 v2 applied, %d chars' % len(s))
