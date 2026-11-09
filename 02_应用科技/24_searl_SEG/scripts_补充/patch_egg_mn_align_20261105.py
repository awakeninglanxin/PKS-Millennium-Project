# -*- coding: utf-8 -*-
"""patch_egg_mn_align_20261105.py —— v9.45 收尾：画面那条线 = 标定那条轨道

两件事：
 ① 「单周期环」把粒子数收到 1 ⟹ 画面只有第 0 颗种子。若标定用的起点不是它，
    屏幕上那条线与 m 个瓣对不上 —— 看起来就是「标定成功了但没有芒」。
    这里在 N≤2 时把第 0 颗挪到标定起点（改的是**起点**，不是场）。
 ② 失败信息点名「时钟反向」：反向档下轨迹从种子点单向逃逸、子午面根本没有周期，
    这时给「把 J 挪一挪」的建议是误导。
"""
import io
import os
import shutil

SRC = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"

REPL = []

# ① 失败信息点名 timeRev
REPL.append((
"""  if(!list.length) return {ok:false,nCand:cands.length,W:W,
    why:'试了 '+cands.length+' 条候选轨道（单条最长 '+W.toFixed(0)+' s），没有一条完成两个完整振荡 —— '
       +'这个参数组合下子午面根本不振荡（不是算法问题，请把 J / σ / 刀瓣这几个决定子午场的量挪一挪）'};""",
"""  if(!list.length) return {ok:false,nCand:cands.length,W:W,
    why:'试了 '+cands.length+' 条候选轨道（单条最长 '+W.toFixed(0)+' s），没有一条完成两个完整振荡 —— '
       +(R.timeRev
         ? '<b>「时钟反向」开着</b>：反向档下轨迹从种子点<b>单向逃逸</b>（不再回到起点附近），'
          +'子午面根本没有振荡周期，m 芒无从谈起。把它关掉再试。'
         : '这个参数组合下子午面不振荡（不是算法问题，请把 J / σ / 刀瓣这几个决定子午场的量挪一挪）')};"""))

# ② np≤2 时把第 0 颗种子挪到标定起点
REPL.append((
"""  applySim(); markDirty(); updLoops();
  MN.key=mnSig();          /* 🔴 必须在 applySim 之后重算：Ω₀ 一写回，P.OM0 就变了，""",
"""  applySim(); markDirty(); updLoops();
  /* v9.45【画面与标定对齐】：粒子数 ≤2 时（「单周期环」会把 N 收到 1）画面只剩第 0 颗，
     若标定的起点不是它，屏幕上那条线与 m 个瓣就对不上 —— 看起来就是「成功了但没有芒」。
     这里把第 0 颗挪到标定起点：改的是**起点**，不动场、不动其它参数。 */
  if((R.np|0)<=2 && r.survey && r.survey.ok && r.survey.st){
    var s0=seedOf(0), sx=r.survey.st;
    var d2=(s0[0]-sx[0])*(s0[0]-sx[0])+(s0[1]-sx[1])*(s0[1]-sx[1])+(s0[2]-sx[2])*(s0[2]-sx[2]);
    if(d2>1e-14){
      CIX[0]=sx[0]; CIY[0]=sx[1]; CIZ[0]=sx[2];
      applySim(); markDirty();
    }
  }
  MN.key=mnSig();          /* 🔴 必须在 applySim 之后重算：Ω₀ 一写回，P.OM0 就变了，"""))

# ③ 单周期环的 m 取值优先用 survey 实测 T
REPL.append((
"""      var T=(MN.T>0?MN.T:MN_T0);
      m=Math.max(1,Math.min(12,Math.round((R.span||T)/T)));""",
"""      var T=(MN.T>0?MN.T:((MN.survey&&MN.survey.T>0)?MN.survey.T:MN_T0));
      m=Math.max(1,Math.min(12,Math.round((R.span||T)/T)));"""))

s = io.open(SRC, 'r', encoding='utf-8').read()
orig = len(s)
out = s
for k, (a, b) in enumerate(REPL, 1):
    cnt = out.count(a)
    assert cnt == 1, ('REPL#%d 命中 %d 次' % (k, cnt), a[:60])
    out = out.replace(a, b, 1)
for k, (a, b) in enumerate(REPL, 1):
    assert b in out, ('新串缺失 #%d' % k)
assert len(out) > orig

TMP = SRC + '.tmp'
io.open(TMP, 'w', encoding='utf-8', newline='\n').write(out)
chk = io.open(TMP, 'r', encoding='utf-8').read()
assert chk == out
for feat in ['画面与标定对齐', '单向逃逸', 'MN.survey&&MN.survey.T>0']:
    assert feat in chk, feat
shutil.copyfile(TMP, SRC)
os.remove(TMP)
print('ok  %d -> %d chars (delta %+d)' % (orig, len(out), len(out) - orig))
print('bytes', os.path.getsize(SRC))
