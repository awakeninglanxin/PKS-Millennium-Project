# -*- coding: utf-8 -*-
"""patch_egg_dualphase2_20261102.py —— 修正「自动」在开机就被关掉

踩坑记录（实测）：第一版把「拖滑条 ⟹ 转手动」写在 `bind('sDP',...,after)` 里。
`bind()` 的最后一句是 `upd()` —— **故意直接调一次**，用来把滑条初值同步进 R。
于是开机那一刻 after 就跑了一遍，`R.dualAuto` 立刻变 false，
之后刀瓣 n 从 3 改到 4/5 时 `scheduleDualPhi()` 直接 return ⟹ 相位差永远停在 120°
（探针实测：n=4 期望 90 拿到 120，n=5 期望 72 拿到 120，而 `dualSolve()` 本身算的是对的）。

修法：after 只留 `markDirty()`；「转手动」交给 sDP 自己的 input 监听，
用 `e.isTrusted` 区分**真实用户拖动**与**程序派发**（`setSlider` 用 dispatchEvent，isTrusted=false）。
"""
import hashlib
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/"
     r"koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")

OLD = """/* v9.22：手动拖相位差 ⟹ 切到手动（不再自动覆盖）。想回自动点面板上的按钮。 */
bind('sDP','vDP','dualPhi',function(v){return v.toFixed(0)+'\\u00b0';},function(){
  if(R.dualAuto){R.dualAuto=false;var b=document.getElementById('btnDPA');
    if(b){b.className='gh';b.textContent='相位差 手动';}}
  markDirty();});"""

NEW = """/* v9.22【DUALPHI_AUTO_B】相位差：
   🔴 绝不能把「转手动」写进 bind 的 after —— `bind()` 末尾会**直接调一次 upd()** 做初始化同步，
     那一刻就把 R.dualAuto 关掉，之后刀瓣 n 变化时 scheduleDualPhi() 直接 return，
     相位差永远停在初始值（实测：n=4 该 90 拿到 120，n=5 该 72 拿到 120）。
   ⟹ after 只负责重算轨迹；「转手动」由下面的 input 监听独家负责，并用 e.isTrusted
      区分「真实用户拖动」和「程序派发」（setSlider 走 dispatchEvent ⟹ isTrusted=false）。 */
bind('sDP','vDP','dualPhi',function(v){return v.toFixed(0)+'\\u00b0';},function(){markDirty();});
(function(){
  var s=document.getElementById('sDP'); if(!s)return;
  s.addEventListener('input',function(e){
    if(!e.isTrusted)return;
    if(R.dualAuto){
      R.dualAuto=false;
      var b=document.getElementById('btnDPA');
      if(b){b.className='gh';b.textContent='相位差 手动';}
    }
  });
})();"""


def main():
    b = open(P, "rb").read()
    s = b.decode("utf-8")
    print("BEFORE %d B md5 %s" % (len(b), hashlib.md5(b).hexdigest()[:10]))
    if "DUALPHI_AUTO_B" in s:
        print("已修正过，退出")
        return 0
    n = s.count(OLD)
    print("锚点 count=%d" % n)
    if n != 1:
        print("锚点异常，未写入")
        return 1
    s = s.replace(OLD, NEW, 1)
    nb = s.encode("utf-8")
    assert "e.isTrusted" in s
    print("AFTER  %d B md5 %s" % (len(nb), hashlib.md5(nb).hexdigest()[:10]))
    with open(P, "r+b") as f:
        f.seek(0)
        f.write(nb)
        f.truncate()
    print("已写入")
    return 0


if __name__ == "__main__":
    sys.exit(main())
