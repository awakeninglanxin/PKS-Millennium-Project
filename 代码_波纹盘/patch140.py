# -*- coding: utf-8 -*-
"""补丁140（师示 2026-12-11 18:29）：改 sin 相位后左侧 3D 不即时更新的根因修复。
根因：3D 母线来源 egg86Bus() 与¼弧读数 egg87Read() 的缓存 key 都不含 EQQ_SHIFT，
      而 eggPt(t,...,tri=false,...) 的 sin 外盘带 shift ⇒ 改相位只更新了剖面 skel（补丁135），
      3D 曲面缓存命中旧母线，「按当前轮廓生成左侧 3D」按钮也只是 profSync+rebuild 在旧缓存上重建，按钮白点。
修法：两处缓存 key 都加 EQQ_SHIFT —— 改相位即失效，A3 根因递归，一处修复全链条受益。
幂等：以 '补丁140' 标记判重。
"""
import io

P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(P, encoding='utf-8').read()

if '补丁140' in s:
    print('SKIP: 补丁140 已存在')
else:
    # ① egg86Bus 缓存 key（3D 母线 / 小窗 / 子午截面共用）
    old1 = "  var key = [EQQ_BT, EQQ_BS, EQQ_KT, EQQ_KS, EGG_C, EQQ_A, EQQ_D].join('|');"
    new1 = ("  /* 补丁140：加 EQQ_SHIFT —— sin 外盘相位进 eggPt，缓存必须随之失效，"
            "否则改相位只更新剖面、左侧 3D 曲面与「按当前轮廓生成」按钮都拿旧母线。 */\n"
            "  var key = [EQQ_BT, EQQ_BS, EQQ_KT, EQQ_KS, EGG_C, EQQ_A, EQQ_D, EQQ_SHIFT].join('|');")
    assert s.count(old1) == 1, ('egg86Bus key anchor', s.count(old1))
    s = s.replace(old1, new1)

    # ② egg87Read 缓存 key（¼弧读数，同源校验）
    old2 = "  var key = [EQQ_BT,EQQ_BS,EQQ_KT,EQQ_KS,EGG_C,EQQ_A,EQQ_D,P.Dmm].join('|');"
    new2 = ("  /* 补丁140：同上，相位变化时¼弧缝/齿高读数也重算，保持与 3D 同源。 */\n"
            "  var key = [EQQ_BT,EQQ_BS,EQQ_KT,EQQ_KS,EGG_C,EQQ_A,EQQ_D,P.Dmm,EQQ_SHIFT].join('|');")
    assert s.count(old2) == 1, ('egg87Read key anchor', s.count(old2))
    s = s.replace(old2, new2)

    # ③ 末尾补一条 print 便于生成日志核对
    marker = "# ===== 补丁135（师示 2026-12-11 14:54"
    note = ("# ===== 补丁140（师示 2026-12-11 18:29）：sin 相位改后左侧 3D 即时更新 =====\n"
            "# 根因：egg86Bus / egg87Read 缓存 key 漏了 EQQ_SHIFT；改相位只更新剖面 skel，\n"
            "#       3D 母线与「按当前轮廓生成左侧 3D」按钮都吃旧缓存。两处 key 加 EQQ_SHIFT。\n"
            "# ===== 补丁140 end =====\n")
    assert s.count(marker) == 1, ('marker', s.count(marker))
    s = s.replace(marker, note + marker)

    io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
    print('OK: 补丁140 应用完成，两处缓存 key 加 EQQ_SHIFT')
