# -*- coding: utf-8 -*-
"""patch_egg_simlock_btn_20261101.py —— 「外鞘尺度」标题行右侧加「相似律锁定」按钮

老师 2026-11-01 要求：在「外鞘尺度（把最大半径钉到 R）」标题右侧放一个可随时开/关的按钮。

背景：相似律锁定本来就存在（`R.simLock`，默认 true），但开关藏在「数值方案」组里一个
勾选框 `#ckSim` 的说明文字中间，很难找。这次把它提到 R 滑条那一组的标题行上。

做法（四处）：
  ① CSS  加 `.gt>button{flex:none;order:2}` —— .gt 是 display:flex，`::after` 那条横线是
     flex:1 的伪元素，让它留在前面、按钮 order:2 排最后 ⟹ 排版成「标题 —— 按钮」。
  ② HTML 标题行里插入 <button id="btnSimLock">
  ③ JS   把原来「勾选框专属」的 change 回调抽成全局 setSimLock(on)：
         按钮 / 勾选框 / 探针 API 三条入口共用它，避免两套逻辑分叉。
  ④ API  __egg.setSimLock 直接指向同一个函数（原来自己写了一份，行为略有出入）。

幂等：文件里已有 id="btnSimLock" 就报 ALREADY-DONE 并退出，不写盘。

用法（先 --dry）：
  py -3.12 scripts_补充/patch_egg_simlock_btn_20261101.py --file <html> --dry
"""
import argparse
import hashlib
import sys

PATCHES = []

# ── ① CSS ─────────────────────────────────────────────────────────────────
PATCHES.append((
    "CSS",
    ".gt .std{letter-spacing:0;color:var(--ink5)}\n",
    ".gt .std{letter-spacing:0;color:var(--ink5)}\n"
    "/* 标题行右侧的小按钮（如「相似律锁定」）：.gt 是 flex，::after 是 flex:1 的横线，\n"
    "   给按钮 order:2 ⟹ 排序变成 文字 → 横线 → 按钮，按钮自然落在最右端。 */\n"
    ".gt>button{flex:none;order:2;letter-spacing:0;font-size:10.5px;padding:2px 8px;margin-left:2px}\n",
))

# ── ② HTML ────────────────────────────────────────────────────────────────
# 🔴 锚点只取标题文字到 </div>，不含开标签：线上产物被平台注入
#    data-page-node-id="…"，开标签长得不一样（见 INDEX §28）。这样同一份补丁
#    既能打本地文件、也能打「下载下来的线上产物」。
PATCHES.append((
    "HTML",
    '外鞘尺度（把最大半径钉到 R）</div>\n',
    '外鞘尺度（把最大半径钉到 R）'
    '<button id="btnSimLock" class="gh" title="相似律锁定：开 ⇒ 改 R 只改画面大小'
    '（J×s、Ω₀×s^1.5、RC/RJ/SIG/Δtanh×s、EPSA×s²，s=R/4），形态自相似；'
    '关 ⇒ 绝对物理语义（涡旋芯 RJ/RC 不跟着变，容器 R 独立放大，R 大时会塌轴）。'
    'R=4 时两者等价（s=1），要改 R 才看得出差别。">相似律锁定 · 开</button></div>\n',
))

# ── ③ JS：抽成全局入口 ────────────────────────────────────────────────────
OLD_JS = """/* 相似律锁定：R → s·R 时把 J/Ω₀/RC/RJ/SIG/DTANH/EPSA 与断面、种子表一起按万能公式缩放。
   关掉 = 保持「绝对物理」语义（RJ/RC 是真涡旋芯，容器 R 独立变大）⇒ R≫4 会物理上塌轴。 */
(function(){var ck=document.getElementById('ckSim');if(!ck)return;
  ck.checked=R.simLock;
  ck.addEventListener('change',function(){
    R.simLock=!!this.checked;
    applySim();
    /* 断面与种子表都跟着 s 变 ⇒ 已解的闭合环全部作废，必须重搜重撒 */
    var g=mkGeo(lamNow,P.R);seedStates(R.np,g,seed);overEMA=-0.02;
    fillGeoTable();markDirty();});})();
"""

NEW_JS = """/* 相似律锁定：R → s·R 时把 J/Ω₀/RC/RJ/SIG/DTANH/EPSA 与断面、种子表一起按万能公式缩放。
   关掉 = 保持「绝对物理」语义（RJ/RC 是真涡旋芯，容器 R 独立变大）⇒ R≫4 会物理上塌轴。
   🔴 三条入口共用下面这一个函数：面板标题右侧按钮 #btnSimLock、数值组里的勾选框 #ckSim、
      探针 API __egg.setSimLock。以前按钮不存在、API 又自己写了一份（少了重解几何那步），
      同一个开关两套行为 —— 这次合并掉。 */
function setSimLock(on){
  on=!!on;
  var changed=(R.simLock!==on);
  R.simLock=on;
  var ck=document.getElementById('ckSim'); if(ck) ck.checked=on;
  var b=document.getElementById('btnSimLock');
  if(b){
    b.textContent='相似律锁定 · '+(on?'开':'关');
    if(on) b.classList.add('on'); else b.classList.remove('on');
  }
  if(!changed) return;            /* 初始化调用只同步外观，不做无谓的重解重撒 */
  applySim();
  /* 断面与种子表都跟着 s 变 ⇒ 已解的闭合环全部作废，必须重搜重撒 */
  var g=mkGeo(lamNow,P.R);seedStates(R.np,g,seed);overEMA=-0.02;
  fillGeoTable();markDirty();
}
(function(){
  setSimLock(R.simLock);          /* 先把按钮外观与 R.simLock 对齐（含预设里已关的情形） */
  var ck=document.getElementById('ckSim');
  if(ck) ck.addEventListener('change',function(){setSimLock(this.checked);});
  var b=document.getElementById('btnSimLock');
  if(b) b.onclick=function(){setSimLock(!R.simLock);};
})();
"""
PATCHES.append(("JS", OLD_JS, NEW_JS))

# ── ④ API ────────────────────────────────────────────────────────────────
OLD_API = """    setSimLock:function(on){R.simLock=!!on;var c=document.getElementById('ckSim');
      if(c)c.checked=R.simLock;applySim();
      var g=mkGeo(lamNow,P.R);seedStates(R.np,g,seed);overEMA=-0.02;fillGeoTable();markDirty();},
"""
NEW_API = """    setSimLock:setSimLock,   /* 与面板按钮、勾选框共用同一入口（行为不可能再分叉） */
"""
PATCHES.append(("API", OLD_API, NEW_API))

MARK = 'id="btnSimLock"'.encode("utf-8")


def stats(tag, b):
    print("%-8s %10d B  LF=%d  CRLF=%d  md5=%s"
          % (tag, len(b), b.count(b"\n"), b.count(b"\r\n"),
             hashlib.md5(b).hexdigest()[:10]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    with open(a.file, "rb") as f:
        b = f.read()
    stats("改动前", b)

    if b.count(MARK) > 0:
        print("ALREADY-DONE：文件里已有 id=\"btnSimLock\"，无需再打补丁")
        return 0

    nb = b
    for name, old, new in PATCHES:
        o, n = old.encode("utf-8"), new.encode("utf-8")
        c = nb.count(o)
        print("  锚点[%s] 命中 %d 处（必须 = 1）" % (name, c))
        if c != 1:
            print("FAIL：锚点[%s] 不唯一或不存在，拒绝写盘。先 Read 目标段落核对缩进/引号。" % name)
            return 2
        nb = nb.replace(o, n, 1)

    stats("改动后", nb)
    print("体积变化 %+d B" % (len(nb) - len(b)))

    if a.dry:
        print("[dry] 未写入")
        return 0
    with open(a.file, "r+b") as f:
        f.seek(0)
        f.write(nb)
        f.truncate()
    # 落盘后从磁盘读回再量一次（不吃内存里的副本）
    with open(a.file, "rb") as f:
        back = f.read()
    stats("已落盘", back)
    assert back == nb, "落盘内容与内存不一致（写盘被截断？）"
    return 0


if __name__ == "__main__":
    sys.exit(main())
