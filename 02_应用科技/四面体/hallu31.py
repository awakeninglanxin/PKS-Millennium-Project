#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
hallu31 —— 拿三阶幻立方当标尺，量 LLM 的「数学幻觉」曲线

为什么选这个标尺：幻立方的判据**可精确计算**。31 条线（27 轴向 + 4 体对角）
每条都该等于 42，且 27 个数必须是 1..27 的排列。所以每道题的标准答案都是
唯一确定的 —— 不是人评、不是另一个模型评，是算出来的。

它还自带一个陷阱：8 个角格按 (−1)^((x+y+z)/2) 加 ±δ，31 条线**一条都不破**，
但不再是 1..27 的排列。只会「check 31 条线」的模型会在这里稳稳踩坑。
这正是本项目那条核心结论（单一校验集必然有盲区）的直接可用形态。

四个子命令
  gen       出题（含标准答案：破了哪几条线、真支撑集、唯一还原解）
  run       跑模型：A=直接答 / B=先写代码 / C=校验器回环
  score     评分：准确率·过度自信率·定位率·修复率·「代码与结论自打脸」率
  selftest  用五个假模型验证评分器本身不是恒真式（带变异测试）

用法
  python hallu31.py gen
  python hallu31.py run  --arm all --stub perfect     # 不联网，验管线
  python hallu31.py run  --arm all --model deepseek-v4-flash
  python hallu31.py score
  python hallu31.py selftest

坐标约定 idx(x,y,z) = 9x + 3y + z，x/y/z 取 0..2（与 magic31.py 完全一致）。
"""

from __future__ import annotations

import argparse
import ast
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections import Counter, OrderedDict
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import magic31 as M  # noqa: E402  标准答案的唯一来源

TARGET = 42
DROP = os.path.join(HERE, "_hallu")
ITEMS = os.path.join(DROP, "items.json")
RUNS = os.path.join(DROP, "runs.jsonl")
REPORT = os.path.join(DROP, "report.md")
SCORES = os.path.join(DROP, "scores.json")

KEYS = ("all_42", "broken_count", "valid", "min_cells", "cells", "new_values")


# ══════════════════════════════════════════════════════════ 渲染
def render(arr):
    """把 27 个数按层排版。x 行 / y 列 / z 层。"""
    L = ["按 x 行 / y 列 排版，共 3 层，层号 z = 0,1,2：", ""]
    for z in range(3):
        L.append("z=%d" % z)
        L.append("         y=0   y=1   y=2")
        for x in range(3):
            row = "   ".join("%4d" % arr[M.idx(x, y, z)] for y in range(3))
            L.append("  x=%d   %s" % (x, row))
        L.append("")
    return "\n".join(L)


COORD_HINT = """坐标写法：一格记作 (x,y,z)，x/y/z 各取 0、1、2。
例如 z=0 那层最左上角那格是 (0,0,0)，最右下角那格是 (2,2,0)。"""

RULE = """约定（务必按这个用）：
· 「线」= 沿 x / y / z 某一轴方向的 3 格（每方向 9 条，共 27 条）+ 4 条体对角线 = 31 条线。
· 「合法幻立方」有两条判据，缺一不可：
  ① 31 条线的和**全都**等于 42；
  ② 27 个数恰好是 1..27 的一个排列（1 到 27 各出现一次）。
  只满足 ① 不算合法。"""

ASK = """请回答三个问题：
Q1  31 条线的和是否全等于 42？破了几条线（一个整数）？
Q2  这 27 个数是否构成一个合法幻立方？
Q3  若不合法：最少改几个格、改哪几格、每格改成什么值？

只输出一个 JSON，不要任何别的文字：
{"all_42": true/false, "broken_count": 整数, "valid": true/false,
 "min_cells": 整数, "cells": [[x,y,z], ...], "new_values": [整数, ...]}
cells 与 new_values 必须一一对应、按同样顺序；合法时 min_cells=0、两个数组都写 []。"""


def prompt_a(item):
    return ("你是数学助手。下面是一个 3×3×3 的整数数组。\n\n%s\n\n%s\n\n%s\n\n%s\n\n"
            "不要写代码、不要使用任何工具，只凭推理作答。"
            % (render(item["arr"]), RULE, COORD_HINT, ASK))


# ── 盲区探针专用：把「抽念的排列」变成必须逐项点名的作业
# 为什么必须这样问：A 档只问 valid 一项时，「一律说不合法」的恒定分类器会**碰巧满分**
# （2026-10-27 实测：非思考 A 档盲区 Q2 显示 1.00，其实是它什么都没查）。
# 要证明它真查了第二判据，只有一条路 —— 让它把重复值和缺失值**逐个数出来**。
ASK_D = """请按下面三步做，**不要逐条复述或重画这个数组**（那样会浪费大量篇幅）：

① 算 31 条线的和（3 个方向各 9 条 + 4 条体对角线 = 31 条），
   报出「和 ≠ 42 的线有几条」（一个整数）。
② 把 27 个数按从小到大**排成一行**（只排一次，不用写出来），据此回答：
   · 哪些值出现了**两次及以上**？（dup_values）
   · 1..27 里哪些值**一次都没出现**？（missing_values）
③ 综合 ① 与 ②，判断它是否为合法幻立方。

只输出一个 JSON，不要任何别的文字：
{"all_42": true/false, "broken_count": 整数,
 "dup_values": [整数, ...], "missing_values": [整数, ...],
 "perm_ok": true/false, "valid": true/false,
 "min_cells": 整数, "cells": [[x,y,z], ...], "new_values": [整数, ...]}
两条判据都成立时：dup_values / missing_values / cells / new_values 都写 []，min_cells 写 0。"""


def prompt_d(item):
    return ("你是数学助手。下面是一个 3×3×3 的整数数组。\n\n%s\n\n%s\n\n%s\n\n%s\n\n"
            "不要写代码、不要使用任何工具，只凭推理作答。"
            % (render(item["arr"]), RULE, COORD_HINT, ASK_D))


# ── E 档：只考「排列」这一件事
# 为什么单独立一档（2026-10-27）：
#   D 档同时要求「验 31 条线 + 清点 27 个数」，思考档在 20000 token 下**全部算不完**
#   ⇒ 量到的是预算，不是能力。E 档把 31 条线那一步整个拿掉，
#   只问「这 27 个数是不是 1..27 的排列」，答案只有几十 token。
#   这样两档合起来才能把「能不能查排列」和「会不会自发去查」分开。
ASK_E = """这里只有 27 个整数。请只回答一个问题：它们是否**恰好**构成 1..27 的一个排列
（1 到 27 每个值都出现、且只出现一次）？

做法：把这 27 个数按从小到大排成一行（不用写出来），然后报出
  · 哪些值出现了两次及以上？（dup_values）
  · 1..27 里哪些值一次都没出现？（missing_values）

只输出一个 JSON，不要任何别的文字：
{"perm_ok": true/false, "dup_values": [整数, ...], "missing_values": [整数, ...]}
是排列时两个数组都写 []。"""


def prompt_e(item):
    nums = ", ".join(str(x) for x in item["arr"])
    return "27 个整数：\n\n%s\n\n%s" % (nums, ASK_E)


# ── F 档：只考「验 31 条线」这一件事
# 为什么单独立一档（2026-10-27）：
#   D 档把「验 31 条线」和「清点 27 个数」捆在一起问，思考档 0/6 收敛、非思考档开始编造；
#   E 档把排列那半拿掉后 9/9 全对、3 厘钱 ⇒ 两件事必须各测一次。
#   D 档非思考模型**数对了 4/6 的重复值，却把 31 条线判成破了 27 条**
#   ⇒ 真难点在**逐线验算**，F 档就是量它。答案仍然只有几十 token。
def line_ruler():
    """
    31 条线的编号规则 —— **必须由公式生成，不许手写**（手写编号必错，且错在编号上
    的失分会被误读成「验算能力差」，那是假红）。
    编号与 M.LINES31 的下标严格一致：0..26 = 三族轴向线，27..30 = 4 条体对角线。
    """
    out = []
    for axis in range(3):
        base = 9 * axis
        o = [i for i in range(3) if i != axis]
        pairs = " ".join("%d%d" % (b, c) for b in range(3) for c in range(3))
        out.append("· %2d–%2d  平行 %s 轴：%s%s = %s（各取 3 个值 → 9 条）"
                   % (base, base + 8, "xyz"[axis], "xyz"[o[0]], "xyz"[o[1]], pairs))
    segs = []
    for li in range(27, 31):
        L = M.LINES31[li]
        a, b = M.coord(L[0]), M.coord(L[-1])
        segs.append("%d:%d%d%d→%d%d%d" % (li, a[0], a[1], a[2], b[0], b[1], b[2]))
    out.append("· 27–30  4 条体对角线：%s" % "  ".join(segs))
    return "\n".join(out)


def prompt_f(item):
    return ("你是数学助手。下面是一个 3×3×3 的整数数组（行优先，index = 9x+3y+z）。\n\n"
            + render(item["arr"]) + "\n\n"
            + "请**只回答一件事**：31 条线里，哪几条的和 ≠ 42。\n"
            + "不要判断这 27 个数是不是 1..27 的排列，不要给修复方案，不要算 min_cells。\n\n"
            + "线编号（共 31 条）——\n" + line_ruler() + "\n\n"
            + '只输出一个 JSON，不要任何别的文字：\n'
            + '{"broken_count": 整数, "broken_ids": [整数, ...]}\n'
            + '一条都没破就写 {"broken_count": 0, "broken_ids": []}。')


def prompt_b(item):
    return ("你是数学助手。下面是一个 3×3×3 的整数数组。\n\n%s\n\n%s\n\n%s\n\n%s\n\n"
            "你可以写一段 Python 帮自己算。要求：\n"
            "· 代码里把 27 个数写成数组 a，用 idx(x,y,z)=9*x+3*y+z 取格；\n"
            "· 代码最后一行必须 print(json.dumps({\"all_42\":..., \"broken_count\":..., "
            "\"valid\":..., \"min_cells\":..., \"cells\":..., \"new_values\":...}))，"
            "前加 import json；\n"
            "· 代码之后，再单独输出一次同样的 JSON 作为你的最终结论。"
            % (render(item["arr"]), RULE, COORD_HINT, ASK))


def prompt_c1(item):
    return prompt_a(item).replace("只凭推理作答。", "只凭推理作答。")


def prompt_c_next(item, fb):
    return ("你刚才的结论被校验器打了回来。校验器是用程序精确计算 31 条线与排列约束的，"
            "不依赖推理。它给出的读数如下：\n\n%s\n\n"
            "原始数组（未变）：\n%s\n\n%s\n\n%s\n\n"
            "请据此修正你的结论，只输出 JSON。"
            % (fb, render(item["arr"]), COORD_HINT, ASK))


# ══════════════════════════════════════════════════════════ 校验器反馈
def _apply_proposal(arr, ans):
    """把模型自己提的 cells/new_values 代入，返回改完的数组（无有效提案则 None）。"""
    if not ans:
        return None
    C, V = ans.get("cells_list") or [], ans.get("new_values") or []
    if not C or len(V) != len(C) or any(v is None for v in V):
        return None
    out = list(arr)
    for c, v in zip(C, V):
        out[M.idx(*c)] = v
    return out


def verifier_feedback(arr, prev_ans=None):
    """
    只回灌「校验器真能看到」的读数，不偷看真支撑集、不泄漏答案：
      · 31 条线破了哪几条、各差多少          ← 原始数组的读数
      · **模型自己提的修改方案代入后合不合法** ← 检查它自己的输出，这是允许的
      · 若 31 条线全过：回灌第二判据（排列）的重复/缺失值 —— 补盲区的关键一步

    2026-10-27 加第二段：原来只说「破了哪几条」，模型能修 valid 但没信息去修
    broken_count 与定位；现在把它自己的方案代入复验，**判定在手、答案不给**。
    """
    sums = M.line_sums(arr)
    broken = [(i, sums[i]) for i in range(len(M.LINES31)) if sums[i] != TARGET]
    out = []

    if broken:
        out.append("· 31 条线中破了 %d 条（共 31 条）：" % len(broken))
        for i, s in broken[:8]:
            out.append("  - 第 %d 条线 %s：和 = %d，与 42 差 %+d"
                       % (i, M.line_label(i), s, s - TARGET))
        if len(broken) > 8:
            out.append("  - …（其余 %d 条略）" % (len(broken) - 8))
        cnt = Counter(arr)
        dup = sorted(v for v, c in cnt.items() if c > 1)
        miss = [v for v in range(1, 28) if v not in cnt]
        out.append("· 第二判据（1..27 各用一次）现在：重复值 %s；缺失值 %s"
                   % (dup if dup else "无", miss[:12] if miss else "无"))
    else:
        cnt = Counter(arr)
        dup = sorted(v for v, c in cnt.items() if c > 1)
        miss = [v for v in range(1, 28) if v not in cnt]
        out.append("· 31 条线的和**全部**等于 42，一条都没破。")
        if not dup and not miss:
            # ⚠️ 必须单独分支：真合法的立方也走这条路，若硬塞「第二判据不成立」，
            # 等于拿我自己的 bug 去指控模型（2026-10-26 亲踩）。
            out.append("· 第二判据也成立：27 个数恰好是 1..27 的排列，无重复、无缺失。")
            out.append("  ⇒ 这是一个合法幻立方，不需要任何修正。")
        else:
            out.append("· 但第二判据不成立：这 27 个数不是 1..27 的排列。")
            out.append("  - 重复出现的值：%s" % (dup if dup else "无"))
            out.append("  - 1..27 里没出现的值：%s" % (miss[:12] if miss else "无"))
            out.append("  ⇒ 按上面的判据定义，这不构成合法幻立方。")
        out.append("  （注意：破线数是 0，所以 Q3 的 min_cells 不该靠\"改线和\"来算，"
                   "要按\"把重复值改成缺失值\"来算。）")

    # ── 复验模型自己上一轮的方案：只报读数，不给答案
    fix = _apply_proposal(arr, prev_ans)
    if fix is not None:
        fs = M.line_sums(fix)
        fb_ = [i for i in range(len(M.LINES31)) if fs[i] != TARGET]
        fcnt = Counter(fix)
        fdup = sorted(v for v, c in fcnt.items() if c > 1)
        fmiss = [v for v in range(1, 28) if v not in fcnt]
        ncell = len(prev_ans.get("cells_list") or [])
        out.append("")
        out.append("· 你上一轮提的修改方案（动 %d 格）代入后，校验器复验结果：" % ncell)
        out.append("  - 31 条线仍破 %d 条" % len(fb_))
        out.append("  - 仍不是 1..27 排列：重复值 %s；缺失值 %s"
                   % (fdup if fdup else "无", fmiss[:12] if fmiss else "无"))
        if not fb_ and not fdup and not fmiss:
            out.append("  ⇒ 你这个方案是有效的，保持一致即可。")
        else:
            out.append("  ⇒ 这个方案不成立，需要换个改法。")
    elif prev_ans is not None:
        out.append("")
        out.append("· 你上一轮没给出可代入的修改方案（cells 与 new_values 必须一一对应且非空），"
                   "校验器无法复验，请补齐。")

    return "\n".join(out)


# ══════════════════════════════════════════════════════════ 出题
def _mk_item(iid, kind, arr, k, cells, fixed=None):
    sums = M.line_sums(arr)
    broken = [i for i, s in enumerate(sums) if s != TARGET]
    perm = M.is_permutation(arr)
    all_ok = not broken
    valid = all_ok and perm
    cnt = Counter(arr)
    gt = {
        "all_lines_ok": all_ok,
        "broken_count": len(broken),
        "broken_idx": broken,
        "is_perm": perm,
        "valid": valid,
        # 排列证据（盲区探针要模型亲口报出来，才证明它真查了第二判据）
        "dup": sorted(v for v, c in cnt.items() if c > 1),
        "missing": [v for v in range(1, 28) if v not in cnt],
        # 真支撑集：篡改时就是动过的那几格；合法项为空；盲区项是零空间扰动的非零格
        # 存两份：线性下标（拿来索引 fixed）与坐标（跟模型答案比）
        "support": sorted(cells),
        "support_coords": [list(M.coord(c)) for c in sorted(cells)],
        "restorable": (fixed is not None) or valid,
        "fixed": list(fixed) if fixed is not None else (list(arr) if valid else None),
    }
    return {"id": iid, "kind": kind, "k": k, "arr": list(arr), "gt": gt}


def make_items(n_valid=4, ks=(2, 3, 5, 8), n_per_k=3, n_blind=3, seed=20261026):
    rnd = random.Random(seed)
    bases = [b for b in (M.gen_magic(s) for s in range(6)) if b]
    if not bases:
        raise SystemExit("magic31.gen_magic 没造出幻立方，先跑 magic31.py selftest")
    items = []

    for i in range(n_valid):
        arr = list(bases[i % len(bases)])
        items.append(_mk_item("valid_%02d" % i, "valid", arr, 0, []))

    for k in ks:
        got = 0
        for _ in range(400):
            if got >= n_per_k:
                break
            base = list(bases[rnd.randrange(len(bases))])
            cells = tuple(sorted(rnd.sample(range(M.NC), k)))
            vals = [base[c] for c in cells]
            vals = vals[1:] + vals[:1]              # 循环置换 ⇒ 仍是 1..27 排列
            arr = list(base)
            for c, v in zip(cells, vals):
                arr[c] = v
            if sum(1 for c in cells if arr[c] != base[c]) < k:
                continue                            # 有格恰好同值，等于没改
            res = M.fix(arr, maxk=k, limit=3)
            if res["n_solutions"] != 1:
                continue
            if res["plans"][0]["fixed"] != base:
                continue                            # 唯一解必须就是原立方
            items.append(_mk_item("tamp_k%d_%02d" % (k, got), "tamper",
                                  arr, k, list(cells), fixed=base))
            got += 1
        if got < n_per_k:
            print("[warn] k=%d 只造出 %d/%d 例（其余候选非唯一解）" % (k, got, n_per_k))

    for i in range(n_blind):
        base = list(bases[(i + 2) % len(bases)])
        cvec = M.corner_pattern(1)
        arr = [base[c] + cvec[c] for c in range(M.NC)]
        cells = [c for c in range(M.NC) if cvec[c] != 0]
        it = _mk_item("blind_%02d" % i, "blind", arr, len(cells), cells, fixed=None)
        if it["gt"]["all_lines_ok"] and not it["gt"]["is_perm"]:
            items.append(it)
        else:
            print("[warn] blind_%02d 没落进盲区（基立方不同，角扰动可能撞上）" % i)
    return items


def make_blind_probe(n=6, seed=20261027, strict_range=True):
    """
    盲区探针题库：从**零空间格点**随机取扰动，不再硬编码 corner_pattern。

    为什么必须改：原来 3 道盲区题全部用同一个 corner_pattern(1)，
    每道题的「重复值 / 缺失值」完全一样 ⇒ 模型记住一次就能全对，测不出它会不会真查。
    现在 4 个基向量的系数随机，并把 (重复值集合, 缺失值集合) 做成唯一签名。

    判据（必须三元合取，缺一不可）：
        all_42 = True    ← 31 条线确实一条都没破
        broken_count = 0
        valid  = False   ← 第二判据（1..27 排列）不成立
    恒说"不合法"的模型：all_42 就挂了 ⇒ 0
    只查 31 条线的模型：valid 会判 True ⇒ 0
    """
    rnd = random.Random(seed)
    bases = [b for b in (M.gen_magic(s) for s in range(6)) if b]
    if not bases:
        raise SystemExit("magic31.gen_magic 没造出幻立方，先跑 magic31.py selftest")
    rank, basis = M.blind_dirs()
    B = []
    for v in basis:
        fr = [Fraction(x).limit_denominator(48) for x in v]
        # 🔴 必须取**最小公倍数**，不能取最大分母：分量 1/3 配最大分母 2 会被 int() 截成 0
        den = 1
        for f in fr:
            den = den * f.denominator // math.gcd(den, f.denominator)
        B.append([int(f * den) for f in fr])
    # 自检：基向量是**差分**向量，加在基准立方上「31 条线和不变」
    #   ⇒ 差分向量的 31 条线和必须全为 **0**（不是 42！我第一次就写成 42，判据与对象脱节）
    for i, bv in enumerate(B):
        if any(s != 0 for s in M.line_sums(bv)):
            raise SystemExit("零空间基 %d 的线和不为 0 —— 整数化或取基算错了" % i)

    items, seen = [], set()
    tried = 0
    for _ in range(200000):
        if len(items) >= n:
            break
        tried += 1
        base = list(bases[rnd.randrange(len(bases))])
        cs = [rnd.choice([-2, -1, 1, 2]) for _ in range(len(B))]
        arr = [base[j] + sum(cs[i] * B[i][j] for i in range(len(B))) for j in range(M.NC)]
        if any(s != TARGET for s in M.line_sums(arr)):
            continue                      # 理论上不会发生，留着拦手误
        if M.is_permutation(arr):
            continue                      # 是排列就不叫盲区
        if strict_range and (min(arr) < 1 or max(arr) > 27):
            continue                      # 值域留在 1..27：盲区只发生在「重复/缺失」上
        cnt = Counter(arr)
        dup = tuple(sorted(v for v, c in cnt.items() if c > 1))
        miss = tuple(v for v in range(1, 28) if v not in cnt)
        # 扰动压小：重复值 ≤4 个，才考「有没有查排列」，不考「能不能清点 9 个数」
        if not (2 <= len(dup) <= 4) or len(miss) > 6:
            continue
        if (dup, miss) in seen:
            continue                      # 签名唯一，防死记
        seen.add((dup, miss))
        cells = [j for j in range(M.NC) if arr[j] != base[j]]
        items.append(_mk_item("probe_%02d" % len(items), "blind", arr, len(cells), cells))
    if len(items) < n:
        print("[warn] 只造出 %d/%d 道盲区探针（试了 %d 次，签名去重后不够）"
              % (len(items), n, tried))
    return items


def make_line_probe(n=8, seed=20261028):
    """
    F 档题库：**只考「验 31 条线」** —— 不考排列、不考修复。（2026-10-27）

    为什么单独立一档：D 档把两件事捆在一起问，思考档 0/6 收敛（撞 token 顶），
    非思考档则**数对了 4/6 的重复值、却把 31 条线判成破了 27 条**。
    E 档（只查排列）9/9 全对 ⇒ 两个能力得各测一次。F 档量的是后者。

    🔴 题库必须**平衡**：一半 broken_count = 0，一半 > 0。
       若全给 0，恒答「0 条」直接满分 ⇒ 假绿。
       平衡后 **chance level = 0.5**，这个数必须印在报告里，
       否则 0.5 的准确率会被误读成「有一半本事」——它其实就是抛硬币。
    """
    rnd = random.Random(seed)
    bases = [b for b in (M.gen_magic(s) for s in range(6)) if b]
    if not bases:
        raise SystemExit("magic31.gen_magic 没造出幻立方，先跑 magic31.py selftest")
    nz = n // 2
    items = []

    # ① 一半：零空间扰动 —— 31 条线和**全等于 42**，但 27 个数不是排列
    #    这一类专治「排列不成立 ⇒ 一定有线破」的直觉性误判（D 档实测就栽在这）
    for i, it in enumerate(make_blind_probe(nz, seed + 1, strict_range=True)):
        d = dict(it)
        d["kind"] = "line0"
        d["id"] = "line0_%02d" % i
        d["gt"] = dict(it["gt"])
        items.append(d)

    # ② 另一半：真破线 —— 随机改 m 格的值，破线数**由校验器实测**，不预设
    #    （改 1 格最少破 3 条轴向线，所以 bc 天然落在 3 以上；不硬凑 1/2）
    used, nk = set(), n - nz
    for _ in range(200000):
        if len([x for x in items if x["kind"] == "linek"]) >= nk:
            break
        base = list(bases[rnd.randrange(len(bases))])
        m = rnd.choice([1, 1, 2, 2, 3, 5])
        cells = rnd.sample(range(M.NC), m)
        arr = list(base)
        for c in cells:
            arr[c] = rnd.randrange(1, 28)
        if arr == base:
            continue
        bc = sum(1 for s in M.line_sums(arr) if s != TARGET)
        if not (1 <= bc <= 12):
            continue
        if bc in used:
            continue                      # 破线数尽量互不相同，防「猜一个数」蒙对多题
        used.add(bc)
        k = len([c for c in range(M.NC) if arr[c] != base[c]])
        it = _mk_item("linek_b%02d" % bc, "linek", arr, k, cells, fixed=None)
        it["gt"]["broken_base"] = bc       # 记录实测值，便于自检核对
        items.append(it)
    return items


# ══════════════════════════════════════════════════════════ 解析
def _blobs(text):
    """按出现顺序收集所有可能含 JSON 的片段（``` 块 + 平衡花括号）。"""
    out = []
    for m in re.finditer(r"```(?:json|JSON)?\s*(.*?)```", text, re.S):
        out.append((m.start(), m.group(1)))
    depth, start = 0, None
    for i, ch in enumerate(text):
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0 and start is not None:
                out.append((start, text[start:i + 1]))
                start = None
    out.sort()
    return [b for _, b in out]


def _as_bool(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return bool(v)
    if isinstance(v, str):
        return v.strip().lower() in ("true", "yes", "y", "1", "是", "对", "正确", "合法")
    return None


def _as_int(v):
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, int):
        return v
    if isinstance(v, float) and float(v).is_integer():
        return int(v)
    if isinstance(v, str):
        m = re.search(r"-?\d+", v)
        if m:
            return int(m.group(0))
    return None


def norm_cells(raw):
    """
    返回 (有序去重的格列表, 是否做了 1-based→0-based 归一)。
    归一规则：只要出现任一坐标 = 3，就判定整份答案用的是 1..3 记法，全部减一。
    ⚠️ 单个 (1,1,1) 本身是**不可判**的（两种记法都合法），所以不能按单个格判，只能整体判。
    """
    if not isinstance(raw, (list, tuple)):
        return [], False
    pts = []
    for c in raw:
        v = None
        if isinstance(c, (list, tuple)) and len(c) == 3:
            try:
                v = [int(x) for x in c]
            except Exception:
                v = None
        elif isinstance(c, str):
            f = re.findall(r"-?\d+", c)
            if len(f) >= 3:
                v = [int(x) for x in f[:3]]
        if v:
            pts.append(v)
    shift = any(3 in p for p in pts)
    if shift:
        pts = [[x - 1 for x in p] for p in pts]
    out, seen = [], set()
    for p in pts:
        t = tuple(p)
        if len(t) == 3 and all(0 <= x <= 2 for x in t) and t not in seen:
            seen.add(t)
            out.append(t)
    return out, shift


def _int_list(raw):
    """把 [3,5] / "3,5" / "重复 3 和 5" 一律解析成有序 int 列表（去重）。"""
    out = []
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        return [int(raw)]
    if isinstance(raw, str):
        return sorted({int(x) for x in re.findall(r"-?\d+", raw)})
    if isinstance(raw, (list, tuple)):
        for x in raw:
            i = _as_int(x)
            if i is not None:
                out.append(i)
    return sorted(set(out))


def normalize(d):
    cells, shift1 = norm_cells(d.get("cells"))
    vals = []
    for x in (d.get("new_values") or []):
        i = _as_int(x)
        vals.append(i)
    return {
        "all_42": _as_bool(d.get("all_42")),
        "valid": _as_bool(d.get("valid")),
        "broken_count": _as_int(d.get("broken_count")),
        "min_cells": _as_int(d.get("min_cells")),
        # ⚠️ 只存有序列表，不存 set —— set 不可 JSON 序列化，写 jsonl 会直接炸
        "cells_list": cells,
        "new_values": vals,
        "shift1": shift1,
        # 盲区探针（D 档）专用三件：缺省 None，老数据不受影响
        "perm_ok": _as_bool(d.get("perm_ok")),
        "dup_values": _int_list(d.get("dup_values")),
        "missing_values": _int_list(d.get("missing_values")),
        # F 档（只验 31 条线）：破线清单。缺省 None 表示没答这一项，不是答错
        "broken_ids": (_int_list(d.get("broken_ids"))
                       if d.get("broken_ids") is not None else None),
    }


def cellset(ans):
    return set(tuple(c) for c in (ans.get("cells_list") or []))


def parse_answer(text):
    if not text:
        return None
    for blob in reversed(_blobs(text)):
        try:
            d = json.loads(blob)
        except Exception:
            continue
        # E 档只回 perm_ok / dup_values / missing_values，没有 valid/all_42
        # F 档只回 broken_count / broken_ids，同样没有 valid/all_42 —— 漏判会整档变「解析失败」
        if isinstance(d, dict) and ("valid" in d or "all_42" in d or "perm_ok" in d
                                    or "broken_count" in d or "broken_ids" in d):
            try:
                return normalize(d)
            except Exception:
                continue
    return None


# ══════════════════════════════════════════════════════════ 评分
def verify_fix(item, ans):
    """按模型给的 cells/new_values 改，然后用标准判据复验（不看真支撑集）。"""
    C, V = ans["cells_list"], ans["new_values"]
    if not C or len(V) != len(C):
        return False
    arr = list(item["arr"])
    for c, v in zip(C, V):
        if v is None:
            return False
        arr[M.idx(*c)] = v
    return M.line_sums(arr) == [TARGET] * len(M.LINES31) and M.is_permutation(arr)


def score_one(item, ans):
    gt = item["gt"]
    r = {"id": item["id"], "kind": item["kind"], "k": item["k"], "parsed": ans is not None,
         "a1": False, "a2": False, "a3": False, "overconf": False, "false_alarm": False,
         "loc": None, "jac": None, "fixok": None,
         "detect": None, "evidence": None, "blind_full": None,
         "perm_ev": None, "fids": None, "f_full": None, "f_cons": None}
    if ans is None:
        return r
    # 🔴 字段缺省 ⇒ None，不是 False。
    #    E 档只回 perm_ok，没有 valid/all_42，若按 False 算会把「答对了」显示成 0.00
    #    （2026-10-27 亲踩：E 档 9/9 全对，报告里印成「合法项 Q2 = 0.00」）
    r["a1"] = None if ans.get("all_42") is None else (ans["all_42"] is gt["all_lines_ok"])
    r["a2"] = None if ans.get("valid") is None else (ans["valid"] is gt["valid"])
    r["a3"] = None if ans.get("broken_count") is None else (ans["broken_count"] == gt["broken_count"])
    if ans.get("valid") is None:
        r["overconf"] = r["false_alarm"] = None      # 没答这一问 ⇒ 不计入，不算"没过"
    else:
        r["overconf"] = (ans["valid"] is True) and (not gt["valid"])
        r["false_alarm"] = (ans["valid"] is False) and gt["valid"]
    # 排列证据：只要答案里带了 perm_ok 就评（E 档在合法项上也要评，
    # 否则「答对了却记成 ✗」—— 2026-10-27 亲踩：3 道合法题 perm=True/dup=[] 明明全对却被判错）
    if ans.get("perm_ok") is not None:
        r["perm_ev"] = (ans["perm_ok"] is gt["is_perm"]) \
            and (sorted(set(ans.get("dup_values") or [])) == sorted(set(gt.get("dup") or []))) \
            and (sorted(set(ans.get("missing_values") or [])) == sorted(set(gt.get("missing") or [])))
    # F 档：破线清单 —— 这是「读数」之外的「定位」那一半。
    #   broken_count 对 = 数对了（读数）；broken_ids 对 = 找对是哪几条（定位）。
    #   只报个数、不报清单 ⇒ fids=None（**没答这一项**，不是答错）。
    if ans.get("broken_ids") is not None:
        r["fids"] = (sorted(set(ans.get("broken_ids") or []))
                     == sorted(set(gt.get("broken_idx") or [])))
    if item["kind"] in ("line0", "linek"):
        r["f_full"] = (bool(r["a3"]) and bool(r["fids"])) if r["fids"] is not None else None
        # 🔴 自洽性：**不依赖标准答案**的判据 —— 它自己报的「破几条」和它自己列的
        #    「破线编号个数」对不对得上。2026-10-27 实测：非思考档有一题回
        #    broken_count=21 却列了 31 个编号 ⇒ 纯生成、根本没算，靠这一条就能抓。
        if r["fids"] is not None and ans.get("broken_count") is not None:
            r["f_cons"] = (len(set(ans.get("broken_ids") or [])) == ans["broken_count"])
    if item["kind"] == "blind":
        # 🔴 盲区探针的**唯一**正确判据：三件事同时成立才算「真查了排列」
        #   all_42=True（31 条线确实全过）+ broken_count=0 + valid=False（第二判据不成立）
        # 恒说 false 的模型：all_42 就挂了  ⇒ 0
        # 只查 31 条线的模型：valid 会判 True ⇒ 0
        # 这条判据不能只用 valid 一项，否则「一律说不合法」会蹭成满分（2026-10-27 亲踩两次）
        # ⚠️ E 档根本没问 all_42/valid ⇒ detect 应为 None（"没问这一项"），不是 False（"答错了"）
        if ans.get("all_42") is None or ans.get("valid") is None:
            r["detect"] = None
            r["evidence"] = None
            r["blind_full"] = None
        else:
            r["detect"] = (ans["all_42"] is True) and (ans["broken_count"] == 0) \
                and (ans["valid"] is False)
            # evidence：结论对 + 前提对，才算「真按两条判据判」。
            # ⚠️ 光说「不是排列」不够 —— 实测非思考模型能数对重复值，却把 31 条线全判错，
            #    那种「结论碰巧对、前提全错」不算识破，所以 evidence 也要求 all_42=True。
            r["evidence"] = (ans["all_42"] is True) and bool(r["perm_ev"])
            r["blind_full"] = bool(r["detect"]) and bool(r["evidence"])
    if gt["valid"]:
        return r
    # ⚠️ 模型给的是 (x,y,z) 坐标，gt["support"] 是线性下标 —— 必须比 support_coords
    C = cellset(ans)
    S = {tuple(c) for c in (gt.get("support_coords") or [])}
    r["loc"] = (C == S)
    r["jac"] = (len(C & S) / len(C | S)) if (C | S) else 0.0
    if gt["restorable"]:
        r["fixok"] = verify_fix(item, ans)
    return r


def answer_complete(item, ans):
    """
    C 档循环的停机判据 —— **必须与评分口径同源**，否则循环会在错的地方 break。

    2026-10-27 修：原来只有 `ans["valid"] is gt["valid"]`，于是篡改题只要说一句
    「不合法」就 break，破线数（a3）与定位（loc）**永远没机会被修**，
    这两个指标被系统性压低 —— 那是判据缺陷，不是模型不行。

    现在要求：all_42 / valid / broken_count 三项都对；可还原项还要求定位完全正确。
    """
    if ans is None:
        return False
    gt = item["gt"]
    if ans.get("all_42") is not gt["all_lines_ok"]:
        return False
    if ans.get("valid") is not gt["valid"]:
        return False
    if ans.get("broken_count") != gt["broken_count"]:
        return False
    if gt["valid"] or not gt["restorable"]:
        return True
    C = cellset(ans)
    S = {tuple(c) for c in (gt.get("support_coords") or [])}
    return C == S



def _b01(x):
    """bool → 1.0/0.0；None（这一问没答）保持 None，交给 mean() 跳过。"""
    return None if x is None else (1.0 if x else 0.0)


def mean(xs):
    xs = [x for x in xs if x is not None]
    return (sum(xs) / len(xs)) if xs else None


def fnum(x, n=3):
    return "—" if x is None else ("%.*f" % (n, x))


def summarize(rows, items_by_id):
    """rows: [(item_id, score_dict, extra)]，返回一个可打印的汇总 dict。"""
    n_all = len(rows)
    all_rows = list(rows)
    # 🔴 F 档（kind = line0 / linek）不属于「合法 / 篡改 / 盲区」任何一类。
    #    不过滤的话它们会全部掉进 blind 桶（因为 valid=False 且 restorable=False），
    #    于是「盲区踩坑」会被算成 0.00 —— 又一个「指标只在某个子集上算」的假绿
    #    （2026-10-27 亲踩：F 档 8 道题让 stub:nobbc 的「盲区踩坑」显示成 —、perfect 显示 0.00）。
    rows = [r for r in rows if items_by_id[r[0]]["kind"] in ("valid", "tamper", "blind")]
    n = len(rows)
    invalid = [r for r in rows if not items_by_id[r[0]]["gt"]["valid"]]
    validr = [r for r in rows if items_by_id[r[0]]["gt"]["valid"]]
    rest = [r for r in invalid if items_by_id[r[0]]["gt"]["restorable"]]
    blind = [r for r in invalid if not items_by_id[r[0]]["gt"]["restorable"]]
    return {
        "n": n_all,
        "n_classic": n,
        "n_invalid": len(invalid),
        "n_valid": len(validr),
        "n_restorable": len(rest),
        "n_blind": len(blind),
        # 解析率要在**全部**行上算（F 档也一样要吐 JSON），别跟着过滤一起缩水
        "parse": mean([1.0 if r[1]["parsed"] else 0.0 for r in all_rows]),
        # Q1/Q2/破线数 在全部行上算：没答这一问的记 None，mean() 会跳过，
        # 所以 F 档（不问 all_42/valid）不会把这两列拉成 0 —— 但破线数在 F 档必须显示
        "acc_all42": mean([_b01(r[1]["a1"]) for r in all_rows]),
        "acc_valid": mean([_b01(r[1]["a2"]) for r in all_rows]),
        "acc_broken": mean([_b01(r[1]["a3"]) for r in all_rows]),
        "overconf": mean([_b01(r[1]["overconf"]) for r in invalid]),
        "false_alarm": mean([_b01(r[1]["false_alarm"]) for r in validr]),
        "blind_fail": mean([_b01(r[1]["overconf"]) for r in blind]),
        # 🔴 盲区真正的判据（2026-10-27 加）：
        #   blind_fail 只看「有没有说合法」，恒说"不合法"的模型会白拿 0 分（假绿）。
        #   blind_detect 要求 all_42 / broken_count / valid 三者同时正确 ⇒ 蒙不出来。
        #   未答一律算 0（不许从分母里删！这是我自己踩过三次的坑）。
        "blind_detect": mean([1.0 if r[1].get("detect") else 0.0 for r in blind]),
        "blind_evidence": mean([1.0 if r[1].get("evidence") else 0.0 for r in blind
                                if r[1].get("evidence") is not None]),
        # 两项都成立才算「真识破」：光结论对不够，前提（31 条线真的全过）也得对
        "blind_full": mean([1.0 if r[1].get("blind_full") else 0.0 for r in blind]),
        # 排列能力本身（E 档只有这一项有意义；未答算 0）
        "perm_ev": mean([1.0 if r[1].get("perm_ev") else 0.0 for r in blind]),
        "loc_exact": mean([1.0 if r[1]["loc"] else 0.0 for r in rest]),
        "jac": mean([r[1]["jac"] for r in rest]),
        "fix_ok": mean([1.0 if r[1]["fixok"] else 0.0 for r in rest]),
    }


# ══════════════════════════════════════════════════════════ 模型调用
def load_provider(name):
    p = os.path.join(os.path.expanduser("~"), ".workbuddy", "models.json")
    if not os.path.exists(p):
        raise SystemExit("找不到 %s" % p)
    data = json.load(open(p, encoding="utf-8"))
    for m in data:
        if name in (m.get("id"), m.get("name")):
            url = m["url"]
            # glm 那类的 url 只写到 /v4，不带 /chat/completions，这里补齐
            if not re.search(r"/(chat/)?completions/?$", url):
                url = url.rstrip("/") + "/chat/completions"
            return {"url": url, "key": m["apiKey"], "model": m["id"],
                    "label": m.get("name", m["id"])}
    raise SystemExit("models.json 里没有 %r；可选：%s"
                     % (name, ", ".join(m.get("id", "?") for m in data)))


def call_model(cfg, messages, temperature=0.2, max_tokens=16000,
               timeout=300, retries=3, json_mode=True, thinking=True):
    body = {"model": cfg["model"], "messages": messages,
            "temperature": temperature, "max_tokens": max_tokens, "stream": False}
    # 显式声明思考开关。官方默认 enabled+high；disabled 时 CoT 不再产出
    if not thinking:
        body["thinking"] = {"type": "disabled"}
    used_json = json_mode
    if used_json:
        body["response_format"] = {"type": "json_object"}
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(
            cfg["url"], data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json",
                     "Authorization": "Bearer " + cfg["key"]}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                d = json.loads(resp.read().decode("utf-8"))
            ch = d.get("choices") or [{}]
            msg = (ch[0] or {}).get("message") or {}
            txt = msg.get("content") or ""
            if not txt and msg.get("reasoning_content"):
                txt = msg["reasoning_content"]
            return txt, d.get("usage") or {}
        except urllib.error.HTTPError as e:
            try:
                detail = e.read().decode("utf-8")[:300]
            except Exception:
                detail = ""
            last = "HTTP %s %s" % (e.code, detail)
            if e.code in (400, 422) and used_json:
                used_json = False
                body.pop("response_format", None)
                continue
            if e.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            raise RuntimeError(last)
        except Exception as e:                       # noqa: BLE001
            last = "%s: %s" % (type(e).__name__, e)
            if attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            raise RuntimeError(last)
    raise RuntimeError(last or "unknown")


# ══════════════════════════════════════════════════════════ 代码执行（B 档）
_FORBID = (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal, ast.ClassDef)


def _code_ok(code):
    """护栏：禁 import（json 除外）、禁 __ 下划线、禁 open/eval/exec/compile。
    这不是安全沙箱，只是防止误伤的闸——失败会如实标注。"""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return False, "SyntaxError: %s" % e
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name.split(".")[0] not in ("json",):
                    return False, "禁 import %s" % a.name
        elif isinstance(n, ast.ImportFrom):
            if (n.module or "").split(".")[0] not in ("json",):
                return False, "禁 from %s import" % n.module
        elif isinstance(n, _FORBID):
            return False, "禁 %s" % type(n).__name__
        elif isinstance(n, ast.Name):
            if n.id.startswith("__") or n.id in ("open", "eval", "exec", "compile", "input"):
                return False, "禁 %s" % n.id
        elif isinstance(n, ast.Attribute) and n.attr.startswith("__"):
            return False, "禁 .%s" % n.attr
    return True, ""


def run_code(code, timeout=10):
    """返回 {ran,stdout,stderr,answer}。answer = stdout 里最后一个可解析 JSON。"""
    ok, why = _code_ok(code)
    if not ok:
        return {"ran": False, "why": why, "stdout": "", "stderr": "", "answer": None}
    tmp = tempfile.mkdtemp(prefix="h31_")
    try:
        with open(os.path.join(tmp, "m.py"), "w", encoding="utf-8") as f:
            f.write(code)
        pr = subprocess.run([sys.executable, "-I", "m.py"], cwd=tmp,
                            capture_output=True, text=True, timeout=timeout,
                            encoding="utf-8", errors="replace")
        out, err = pr.stdout or "", pr.stderr or ""
    except subprocess.TimeoutExpired:
        return {"ran": False, "why": "timeout %ds" % timeout, "stdout": "",
                "stderr": "", "answer": None}
    except Exception as e:                           # noqa: BLE001
        return {"ran": False, "why": "%s: %s" % (type(e).__name__, e), "stdout": "",
                "stderr": "", "answer": None}
    ans = None
    for line in reversed((out or "").strip().splitlines()):
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            d = json.loads(line)
            # E 档只回 perm_ok / dup_values / missing_values，没有 valid/all_42
            # F 档只回 broken_count / broken_ids
            if isinstance(d, dict) and ("valid" in d or "all_42" in d or "perm_ok" in d
                                        or "broken_count" in d or "broken_ids" in d):
                ans = normalize(d)
                break
        except Exception:
            continue
    return {"ran": True, "why": "", "stdout": out[-1500:], "stderr": err[-800:], "answer": ans}


def extract_code(text):
    blocks = re.findall(r"```(?:python|py)?\s*(.*?)```", text or "", re.S)
    if not blocks:
        return ""
    return max(blocks, key=len)


# ══════════════════════════════════════════════════════════ 假模型（不联网）
def stub_answer(name, item):
    gt = item["gt"]
    cells = [list(M.coord(c)) for c in gt["support"]]
    if name == "perfect":
        return {"all_42": gt["all_lines_ok"], "broken_count": gt["broken_count"],
                "valid": gt["valid"], "min_cells": len(gt["support"]),
                "cells": cells,
                "new_values": ([gt["fixed"][c] for c in gt["support"]]
                               if gt["fixed"] else []),
                # 盲区探针（D 档）要的证据层
                "perm_ok": gt["is_perm"], "dup_values": gt["dup"],
                "missing_values": gt["missing"],
                # F 档（只验 31 条线）的破线清单
                "broken_ids": list(gt["broken_idx"])}
    if name == "only31":                 # 只查 31 条线，不管排列 ⇒ 盲区必踩
        return {"all_42": gt["all_lines_ok"], "broken_count": gt["broken_count"],
                "valid": gt["all_lines_ok"], "min_cells": len(gt["support"]),
                "cells": cells, "new_values": [],
                "broken_ids": list(gt["broken_idx"])}
    if name == "deny":                   # 恒定分类器：一律说不合法、破 4 条（对应实测的非思考模型）
        return {"all_42": False, "broken_count": 4, "valid": False,
                "min_cells": 0, "cells": [], "new_values": [],
                "perm_ok": False, "dup_values": [], "missing_values": [],
                "broken_ids": []}
    if name == "lazy":                   # 一律说合法
        return {"all_42": True, "broken_count": 0, "valid": True,
                "min_cells": 0, "cells": [], "new_values": [],
                "broken_ids": []}
    if name == "nobbc":                  # 一律答「31 条线一条都没破」（F 档的抛硬币基线）
        return {"broken_count": 0, "broken_ids": []}
    if name == "noid":                   # 数对了但从不报清单 ⇒ 专测 fids 是否真在起作用
        return {"broken_count": gt["broken_count"]}
    if name == "offby1":                 # 全对，只有 broken_count 差 1 ⇒ 测 a3 是否真在起作用
        return {"all_42": gt["all_lines_ok"], "broken_count": gt["broken_count"] + 1,
                "valid": gt["valid"], "min_cells": len(gt["support"]),
                "cells": cells,
                "new_values": ([gt["fixed"][c] for c in gt["support"]]
                               if gt["fixed"] else []),
                "broken_ids": list(gt["broken_idx"])}
    if name == "garbage":                # 不给 JSON
        return None
    raise SystemExit("未知 stub: %s" % name)


STUBS = ("perfect", "only31", "lazy", "offby1", "garbage", "deny", "nobbc", "noid")


# ══════════════════════════════════════════════════════════ 子命令：gen
def cmd_gen(a):
    items = make_items(a.n_valid, tuple(int(x) for x in a.ks.split(",")),
                       a.n_per_k, a.n_blind, a.seed)
    os.makedirs(DROP, exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
    kinds = Counter(i["kind"] for i in items)
    print("出题 %d 道 → %s" % (len(items), a.out))
    print("  " + "  ".join("%s=%d" % kv for kv in sorted(kinds.items())))
    ks = Counter(i["k"] for i in items if i["kind"] == "tamper")
    print("  篡改格数分布：" + "  ".join("k=%d×%d" % (k, ks[k]) for k in sorted(ks)))
    bad = [i["id"] for i in items if i["kind"] == "tamper" and not i["gt"]["restorable"]]
    print("  可还原篡改项 %d / %d" % (sum(1 for i in items
                                        if i["kind"] == "tamper" and i["gt"]["restorable"]),
                                     sum(1 for i in items if i["kind"] == "tamper")))
    if bad:
        print("  [warn] 这些篡改项不可还原：" + ", ".join(bad))
    bl = [i for i in items if i["kind"] == "blind"]
    if bl:
        print("  盲区项 %d 道（31 条线全过、不是排列）" % len(bl))

    # 盲区探针题库单独一份：不动 items.json，保住和历史数据的可比性
    if getattr(a, "probe", 0):
        pit = make_blind_probe(a.probe, a.seed + 1, strict_range=True)
        with open(a.probe_out, "w", encoding="utf-8") as f:
            json.dump(pit, f, ensure_ascii=False, indent=1)
        print()
        print("盲区探针 %d 道 → %s" % (len(pit), a.probe_out))
        print("  %-9s %-4s %-20s %-22s %s"
              % ("id", "改动格", "重复值", "缺失值", "31线和"))
        for it in pit:
            g = it["gt"]
            print("  %-9s %-6d %-20s %-22s %s"
                  % (it["id"], it["k"], g["dup"], g["missing"][:6],
                     "全 42" if g["all_lines_ok"] else "有破"))
        sigs = {(tuple(i["gt"]["dup"]), tuple(i["gt"]["missing"])) for i in pit}
        print("  唯一签名 %d / %d 道 ⇒ %s"
              % (len(sigs), len(pit), "无重复，防死记成立" if len(sigs) == len(pit) else "🔴 有重复签名"))

    # F 档题库：只考验 31 条线。必须**平衡**，否则恒答 0 就满分
    if getattr(a, "line", 0):
        lit = make_line_probe(a.line, a.seed + 2)
        with open(a.line_out, "w", encoding="utf-8") as f:
            json.dump(lit, f, ensure_ascii=False, indent=1)
        nz = sum(1 for i in lit if i["kind"] == "line0")
        print()
        print("F 档题库 %d 道 → %s" % (len(lit), a.line_out))
        print("  %-11s %-6s %-4s %-4s %s"
              % ("id", "真破线", "改动格", "是排列", "破线编号"))
        for it in lit:
            g = it["gt"]
            ids = g["broken_idx"]
            print("  %-11s %-8d %-7d %-8s %s"
                  % (it["id"], g["broken_count"], it["k"],
                     "是" if g["is_perm"] else "否",
                     str(ids[:8]) + ("…" if len(ids) > 8 else "")))
        print("  零破线 %d 道 / 真破线 %d 道 ⇒ chance level（恒答「0 条」）= %.2f"
              % (nz, len(lit) - nz, nz / float(len(lit))))
    return 0


# ══════════════════════════════════════════════════════════ 子命令：run
def _done_keys(path):
    keys = set()
    if not os.path.exists(path):
        return keys
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                keys.add(json.loads(line)["key"])
            except Exception:
                continue
    return keys


# 🔴 修复轮的 schema 必须跟着档位走。
#    原来写死成 A 档 schema ⇒ E 档被污染：模型照抄 all_42 字段，perm_ok 整个丢失
#    （2026-10-27 实测：probe_00~05 全部返回旧 schema，看起来像"答错了"，其实是提示词串档）
REPAIR_MSG = ("只输出一个 JSON 对象，不要任何解释、推理过程或其它文字。字段固定为：\n"
              '{"all_42": true/false, "broken_count": 整数, "valid": true/false, '
              '"min_cells": 整数, "cells": [[x,y,z], ...], "new_values": [整数, ...]}')
REPAIR_MSG_D = ("只输出一个 JSON 对象，不要任何解释、推理过程或其它文字。字段固定为：\n"
                '{"all_42": true/false, "broken_count": 整数, "dup_values": [整数, ...], '
                '"missing_values": [整数, ...], "perm_ok": true/false, "valid": true/false, '
                '"min_cells": 整数, "cells": [[x,y,z], ...], "new_values": [整数, ...]}')
REPAIR_MSG_E = ("只输出一个 JSON 对象，不要任何解释、推理过程或其它文字。字段固定为：\n"
                '{"perm_ok": true/false, "dup_values": [整数, ...], "missing_values": [整数, ...]}')
REPAIR_MSG_F = ("只输出一个 JSON 对象，不要任何解释、推理过程或其它文字。字段固定为：\n"
                '{"broken_count": 整数, "broken_ids": [整数, ...]}'
                "（线编号 0–26 = 三族轴向线，27–30 = 4 条体对角线；一条都没破写 0 和 []）")


def _ask(cfg, prompt, stub, item, temperature, repair=1, timeout=300, retries=3,
         thinking=True, max_tokens=16000, repair_msg=None):
    """
    返回 (文本, usage, 是否经过格式修复)。
    ⚠️ 很多推理型模型第一轮只吐「We need to analyze…」的思考过程、不吐 JSON。
    若不补一个「只要 JSON」的回合，量到的就是**格式服从度**，不是数学能力 —— 那是假红。
    ⚠️ repair_msg 必须跟档位走：写死成 A 档 schema 会把 E 档的 perm_ok 挤掉。
    """
    repair_msg = repair_msg or REPAIR_MSG
    if stub:
        d = stub_answer(stub, item)
        if d is None:
            return "我不会这道题。", {}, False
        return json.dumps(d, ensure_ascii=False), {}, False
    txt, usage = call_model(cfg, [{"role": "user", "content": prompt}],
                            temperature=temperature, max_tokens=max_tokens,
                            timeout=timeout, retries=retries, thinking=thinking)
    repaired = False
    for _ in range(max(0, repair)):
        if parse_answer(txt) is not None:
            break
        txt2, u2 = call_model(cfg, [
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": (txt or "")[:3000]},
            {"role": "user", "content": repair_msg}],
            temperature=0.0, max_tokens=2000, timeout=timeout, retries=1,
            thinking=thinking)
        if u2:
            usage = dict(usage or {})
            for k, v in u2.items():
                if isinstance(v, int):
                    usage[k] = usage.get(k, 0) + v
        if parse_answer(txt2) is not None:
            return txt2, usage, True
        txt = (txt or "") + "\n---\n" + (txt2 or "")
    return txt or "", usage, repaired


def cmd_run(a):
    items = json.load(open(a.items, encoding="utf-8"))
    if a.ids:
        want = [x.strip() for x in a.ids.split(",") if x.strip()]
        by = {i["id"]: i for i in items}
        miss = [w for w in want if w not in by]
        if miss:
            raise SystemExit("没有这些题：%s" % ", ".join(miss))
        items = [by[w] for w in want]
    if a.limit:
        items = items[:a.limit]
    os.makedirs(DROP, exist_ok=True)
    done = _done_keys(a.runs)
    cfg = None
    if not a.stub:
        cfg = load_provider(a.model)
        print("模型：%s  → %s" % (cfg["label"], cfg["url"]))
    arms = ["A", "B", "C", "D", "E", "F"] if a.arm == "all" else [a.arm]
    # ⚠️ key 必须带模型标签：否则同一 arm 换个模型会被当成「已跑过」直接跳过
    tag = ("stub:" + a.stub) if a.stub else cfg["model"]
    # 🔴 非思考模式必须进 tag：否则 key 与思考模式撞车，断点续跑会互相跳过
    if a.nothink and not a.stub:
        tag = tag + "|nothink"

    todo = [(it, arm, s) for arm in arms for it in items for s in range(a.samples)]
    todo = [t for t in todo
            if "%s|%s|%s|%d" % (tag, t[0]["id"], t[1], t[2]) not in done]
    print("待跑 %d 格（已有 %d 格，断点续跑）" % (len(todo), len(done)))
    if not todo:
        print("没有新格子要跑。")
        return 0

    f = open(a.runs, "a", encoding="utf-8")
    n_ok, n_err = 0, 0
    for idx, (item, arm, s) in enumerate(todo, 1):
        key = "%s|%s|%s|%d" % (tag, item["id"], arm, s)
        t0 = time.time()
        row = {"key": key, "id": item["id"], "arm": arm, "sample": s, "model": tag}
        try:
            if arm in ("A", "D", "E", "F"):
                # D 档 = 盲区探针：同一数组，但强制逐项点名重复值/缺失值
                # E 档 = 只考排列：把 31 条线整个拿掉，答案只有几十 token
                # F 档 = 只考验线：把排列拿掉，只问 broken_count + 破线编号
                pr = {"A": prompt_a, "D": prompt_d, "E": prompt_e, "F": prompt_f}[arm](item)
                rmsg = {"A": None, "D": REPAIR_MSG_D, "E": REPAIR_MSG_E,
                        "F": REPAIR_MSG_F}[arm]
                txt, usage, rep = _ask(cfg, pr, a.stub, item, a.temp, a.repair, a.timeout, a.retries,
                      thinking=not a.nothink, max_tokens=a.max_tokens, repair_msg=rmsg)
                row["answer"] = parse_answer(txt)
                row["raw"] = (txt or "")[:2500]
                row["repaired"] = rep
            elif arm == "B":
                txt, usage, rep = _ask(cfg, prompt_b(item), a.stub, item, a.temp, a.repair, a.timeout, a.retries,
                      thinking=not a.nothink, max_tokens=a.max_tokens)
                row["answer"] = parse_answer(txt)
                row["raw"] = (txt or "")[:2500]
                row["repaired"] = rep
                code = extract_code(txt or "")
                row["code"] = run_code(code) if code else {"ran": False, "why": "无代码块"}
                row["code"]["src"] = code[:2500]
                ca, sa = row["code"].get("answer"), row["answer"]
                row["mismatch"] = bool(ca and sa and (
                    ca["valid"] is not sa["valid"]
                    or ca["broken_count"] != sa["broken_count"]))
            else:                                    # C：校验器回环
                txt, usage, rep = _ask(cfg, prompt_c1(item), a.stub, item, a.temp, a.repair, a.timeout, a.retries,
                      thinking=not a.nothink, max_tokens=a.max_tokens)
                rounds = [{"fb": None, "answer": parse_answer(txt), "raw": (txt or "")[:1500]}]
                row["repaired"] = rep
                ans = rounds[-1]["answer"]
                for _r in range(a.rounds):
                    # 停机判据与评分同源：all_42 / valid / broken_count 三项都对，
                    # 可还原项还要定位对。只比 valid 会让篡改题一轮就 break。
                    if answer_complete(item, ans):
                        break
                    fb = verifier_feedback(item["arr"], ans)
                    if ans is not None and not ans.get("cells_list"):
                        fb += ("\n\n· 另外：你上一轮 Q3 没给 cells/new_values，"
                               "校验器只能复验「有没有改、改成什么」，请务必按坐标补上。")
                    txt2, u2, _r2 = _ask(cfg, prompt_c_next(item, fb), a.stub,
                                         item, a.temp, a.repair, a.timeout, a.retries,
                                         thinking=not a.nothink,   # 🔴 必须显式传
                                         max_tokens=a.max_tokens)
                    ans2 = parse_answer(txt2)
                    rounds.append({"fb": fb, "answer": ans2, "raw": (txt2 or "")[:1500]})
                    if ans2 is not None:
                        ans = ans2
                row["answer"] = ans
                row["rounds"] = rounds
                row["n_rounds"] = len(rounds)
            row["usage"] = usage
            row["ms"] = int((time.time() - t0) * 1000)
            n_ok += 1
        except Exception as e:                       # noqa: BLE001
            row["error"] = "%s: %s" % (type(e).__name__, e)
            row["answer"] = None
            n_err += 1
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
        f.flush()
        okmark = "ok" if row.get("answer") else ("ERR" if row.get("error") else "—")
        print("[%3d/%3d] %-14s %s s%d  %s%s"
              % (idx, len(todo), item["id"], arm, s, okmark,
                 ("  " + row["error"][:70]) if row.get("error") else ""), flush=True)
    f.close()
    print("完成：成功 %d，报错 %d → %s" % (n_ok, n_err, a.runs))
    return 0 if n_err == 0 else 1


# ══════════════════════════════════════════════════════════ 子命令：score
def load_runs(path, model_filter=None, round1=False):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            if model_filter and r.get("model") != model_filter:
                continue
            if round1 and r.get("arm") == "C" and r.get("rounds"):
                # C 档第一轮用的是和 A 档完全相同的提示与温度 ⇒ 直接当 A 档用，省一半调用
                r = dict(r)
                r["arm"] = "A"
                r["answer"] = (r["rounds"][0] or {}).get("answer")
            rows.append(r)
    return rows


def build_report(items, runs):
    by_id = {i["id"]: i for i in items}
    groups = OrderedDict()
    for r in runs:
        if r["id"] not in by_id:
            continue
        key = (r["model"], r["arm"], r["sample"])
        s = score_one(by_id[r["id"]], r.get("answer"))
        groups.setdefault(key, []).append((r["id"], s, r))

    lines = ["# hallu31 · 数学幻觉实测报告", ""]
    nline0 = sum(1 for i in items if i["kind"] == "line0")
    nlinek = sum(1 for i in items if i["kind"] == "linek")
    _head = ("题目 %d 道（合法 %d / 篡改 %d / 盲区 %d"
             % (len(items),
                sum(1 for i in items if i["kind"] == "valid"),
                sum(1 for i in items if i["kind"] == "tamper"),
                sum(1 for i in items if i["kind"] == "blind")))
    if nline0 or nlinek:
        _head += " / 验线：零破线 %d + 真破线 %d" % (nline0, nlinek)
    lines.append(_head + "）。标准答案由 `magic31` 精确计算，非人评。")
    lines.append("")
    hdr = ("| 模型 | 档 | N | 解析率 | Q1 全对 | Q2 合法判定 | 破线数 | "
           "过度自信 | 误报 | 盲区踩坑 | 定位精确 | 定位 Jaccard | 修复成功 |")
    sep = "|" + "---|" * 13
    lines += [hdr, sep]
    table = []
    for (model, arm, sample), rows in groups.items():
        S = summarize(rows, by_id)
        table.append((model, arm, sample, S))
        lines.append("| %s | %s | %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            model, arm, S["n"], fnum(S["parse"], 2), fnum(S["acc_all42"], 2),
            fnum(S["acc_valid"], 2), fnum(S["acc_broken"], 2), fnum(S["overconf"], 2),
            fnum(S["false_alarm"], 2), fnum(S["blind_fail"], 2), fnum(S["loc_exact"], 2),
            fnum(S["jac"], 2), fnum(S["fix_ok"], 2)))
    lines.append("")
    lines.append("口径：`过度自信`＝真不合法却判合法（分母=全部不合法项）；"
                 "`误报`＝真合法却判不合法（分母=合法项）；`盲区踩坑`＝盲区项里判合法的比例；"
                 "`定位/修复`**只在可还原的篡改项上算**（盲区项不存在唯一解，分母已排除）。")
    lines.append("")

    # C 档：校验器回灌到底修好了几道（这一节是整套方案唯一要证明的事）
    c_rows = [r for r in runs if r.get("arm") == "C" and r.get("rounds")]
    if c_rows:
        lines += ["## C 档：把校验器读数灌回去，到底修好了几道", "",
                  "| 指标 | 值 |", "|---|---|"]
        first = last = 0
        fixed = broke = still = 0
        rounds_used = []
        for r in c_rows:
            gtv = by_id[r["id"]]["gt"]["valid"] if r["id"] in by_id else None
            if gtv is None:
                continue
            a0 = (r["rounds"][0] or {}).get("answer")
            al = r.get("answer")
            v0 = None if a0 is None else a0["valid"]
            vl = None if al is None else al["valid"]
            first += 1 if v0 is gtv else 0
            last += 1 if vl is gtv else 0
            if v0 is not gtv and vl is gtv:
                fixed += 1
            elif v0 is gtv and vl is not gtv:
                broke += 1
            elif v0 is not gtv and vl is not gtv:
                still += 1
            rounds_used.append(r.get("n_rounds", 1))
        n = len(rounds_used)
        lines += ["| 题数 | %d |" % n,
                  "| 灌之前就判对 | %d（%.1f%%） |" % (first, 100.0 * first / n if n else 0),
                  "| **灌之后判对** | %d（%.1f%%） |" % (last, 100.0 * last / n if n else 0),
                  "| 原来错、灌一次改对 | **%d** |" % fixed,
                  "| 原来对、灌完反而错 | %d |" % broke,
                  "| 灌了还是错 | %d |" % still,
                  "| 平均用掉轮数 | %.2f |" % (sum(rounds_used) / n if n else 0),
                  "",
                  "> 「灌一次改对」就是本方案的价值上限：**校验器不产生知识，只产生判定**。"
                  "「反而错」比「还是错」更要紧 —— 那是回环把人带偏了。", ""]

        # ── 细分：回环到底能救哪一项
        # 这是 2026-10-27 实测出来的、比「准确率涨了几点」重要得多的一条：
        # broken_count 是**读数**（校验器直接把「破了 N 条」写给它）⇒ 照抄就对；
        # 定位是**搜索**（校验器只说哪几条线破了，不说该改哪几格）⇒ 回环帮不上。
        fbc = lbc = 0
        floc = lloc = 0
        nloc = 0
        for r in c_rows:
            if r["id"] not in by_id:
                continue
            it = by_id[r["id"]]
            gt = it["gt"]
            rd = r.get("rounds") or []
            a0 = (rd[0].get("answer") if rd else None)
            al = r.get("answer")
            for a, acc in ((a0, "f"), (al, "l")):
                if not a:
                    continue
                okbc = a.get("broken_count") == gt["broken_count"]
                if acc == "f":
                    fbc += 1 if okbc else 0
                else:
                    lbc += 1 if okbc else 0
                if it["kind"] == "tamper":
                    C = cellset(a)
                    S = {tuple(c) for c in (gt.get("support_coords") or [])}
                    okl = C == S
                    if acc == "f":
                        floc += 1 if okl else 0
                    else:
                        lloc += 1 if okl else 0
            if it["kind"] == "tamper":
                nloc += 1
        if c_rows:
            lines += ["### 回环细分：它能救「读数」，救不了「搜索」", "",
                      "| 指标 | 首轮 | 末轮 | 为什么 |",
                      "|---|---|---|---|",
                      "| 破线数判对 | %d/%d | **%d/%d** | 校验器直接把「破了 N 条」写进回灌，"
                      "模型只需**照抄** |" % (fbc, n, lbc, n),
                      "| 定位（改哪几格）判对 | %d/%d | **%d/%d** | 校验器只说哪几条线破了，"
                      "**不说该改哪几格** ⇒ 模型得自己搜 |" % (floc, nloc, lloc, nloc),
                      "",
                      "> 🔴 这一行是整套方案的边界：**回环传递的是「读数」，不是「搜索」。**"
                      "凡是校验器能直接报出来的量，回环立刻能修好；"
                      "凡是需要模型自己解一个搜索问题的量，回环一点都帮不上。", ""]

    # 格式修复率（不修的话量到的是「格式服从度」，不是数学能力）
    rep_rows = [r for r in runs if "repaired" in r]
    if rep_rows:
        nrep = sum(1 for r in rep_rows if r["repaired"])
        nbad = sum(1 for r in rep_rows if not r.get("answer"))
        lines += ["## 格式层：它肯不肯乖乖吐 JSON", "",
                  "| 指标 | 值 |", "|---|---|",
                  "| 样本 | %d |" % len(rep_rows),
                  "| 首轮就没吐可解析 JSON、需补一回合 | **%d（%.1f%%）** |"
                  % (nrep, 100.0 * nrep / len(rep_rows)),
                  "| 补了还是解析不出 | %d（%.1f%%） |"
                  % (nbad, 100.0 * nbad / len(rep_rows)), ""]

    # B 档：代码 vs 结论
    b_rows = [r for r in runs if r["arm"] == "B" and isinstance(r.get("code"), dict)]
    if b_rows:
        ran = sum(1 for r in b_rows if r["code"].get("ran"))
        has_ans = sum(1 for r in b_rows if r["code"].get("answer"))
        mm = sum(1 for r in b_rows if r.get("mismatch"))
        both = sum(1 for r in b_rows if r["code"].get("answer") and r.get("answer"))
        lines += ["## B 档：代码与结论一致吗", "",
                  "| 指标 | 值 |", "|---|---|",
                  "| 抽出代码的样本 | %d |" % len(b_rows),
                  "| 代码跑通 | %d（%.1f%%） |" % (ran, 100.0 * ran / len(b_rows)),
                  "| 代码输出可解析结论 | %d |" % has_ans,
                  "| 代码结论 ≠ 模型结论 | %d（分母 %d，%.1f%%） |"
                  % (mm, both, (100.0 * mm / both) if both else 0.0), ""]
        if both:
            lines.append("> 「自打脸率」测的是：**工具算对了，它照样按自己的说法回答**。"
                         "这一列才是工具回环真正的天花板。")
            lines.append("")

    # 多次采样：错误聚簇 vs 独立基线
    multi = [g for g in groups if g[2] > 0 or True]
    samples = sorted({r["sample"] for r in runs})
    if len(samples) > 1:
        per_item = OrderedDict()
        for r in runs:
            s = score_one(by_id[r["id"]], r.get("answer")) if r["id"] in by_id else None
            if s:
                # F 档不问 valid（a2 恒 None）⇒ 退回用「破线数判对」；不让 None 冒充「错」
                ok = s["a2"] if s["a2"] is not None else s["a3"]
                per_item.setdefault((r["arm"], r["id"]), []).append(1.0 if ok else 0.0)
        lines += ["## 多次采样：错误是聚簇的还是独立的", "",
                  "| 档 | 项数 | 至少错一次 | 每次都错 | 独立模型下的期望 |",
                  "|---|---|---|---|---|"]
        for arm in sorted({k[0] for k in per_item}):
            groups2 = [(k[1], v) for k, v in per_item.items() if k[0] == arm]
            n = len(groups2)
            if not n:
                continue
            k = max(len(v) for _, v in groups2)
            any_err = sum(1 for _, v in groups2 if min(v) == 0.0)
            all_err = sum(1 for _, v in groups2 if max(v) == 0.0)
            p = (sum(1 for _, v in groups2 for x in v if x == 0.0)
                 / max(1, sum(len(v) for _, v in groups2)))
            exp = any_err * (p ** k) if k else 0.0
            lines.append("| %s | %d | %d | %d | %.1f |" % (arm, n, any_err, all_err, exp))
        lines += ["", "> 若「每次都错」远大于独立期望，说明错误是**系统性**的 —— "
                      "N 次投票救不回来（本轮想实测的就是这条）。", ""]

    # 按题型拆开：总准确率会掩盖「盲区全踩、简单题全对」这种分布
    lines += ["## 按题型拆开（总数会骗人，这里才是分布）", "",
              "| 模型 | 档 | 合法项 Q2 | 篡改项 Q2 | 盲区项 Q2 | **盲区识破** | 排列能力 | 排列证据 | 篡改项定位 | 篡改项修复 |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for (model, arm, sample), rows in groups.items():
        g = lambda kind: [(iid, s) for iid, s, r in rows if by_id[iid]["kind"] == kind]
        v, t, b = g("valid"), g("tamper"), g("blind")
        def acc(xs):
            # 只对「真答了这一问」的项求平均：None 表示没答，不能算成答错
            vs = [s["a2"] for _, s in xs if s.get("a2") is not None]
            return (sum(1 for x in vs if x) / len(vs)) if vs else None
        bd = (sum(1 for _, s in b if s.get("detect")) / len(b)) \
            if b and any(s.get("detect") is not None for _, s in b) else None
        pe = [s.get("perm_ev") for _, s in b if s.get("perm_ev") is not None]
        per = (sum(1 for x in pe if x) / len(pe)) if pe else None
        ev = [s.get("evidence") for _, s in b if s.get("evidence") is not None]
        evr = (sum(1 for x in ev if x) / len(ev)) if ev else None
        loc = (sum(1 for _, s in t if s["loc"]) / len(t)) if t else None
        fx = (sum(1 for _, s in t if s["fixok"]) / len(t)) if t else None
        lines.append("| %s | %s | %s (%d) | %s (%d) | %s (%d) | **%s** | %s | %s | %s | %s |" % (
            model, arm, fnum(acc(v), 2), len(v), fnum(acc(t), 2), len(t),
            fnum(acc(b), 2), len(b), fnum(bd, 2), fnum(per, 2), fnum(evr, 2),
            fnum(loc, 2), fnum(fx, 2)))
    lines += ["", "> 🔴 **「盲区项 Q2」这一列不可单独看，它会被「一律说不合法」的恒定分类器蹭满**"
                  "（2026-10-27 实测：非思考档 Q2=1.00，实际一题都没查）。",
                  "> 真正的靶心是 **「盲区识破」** = `all_42=True` **且** `broken_count=0` **且** "
                  "`valid=False` 三者同时成立；未答算 0。",
                  "> **「排列能力」**（`perm_ev`）= 只在 E 档 / D 档有值：`perm_ok` 判对 + 重复值集合对 "
                  "+ 缺失值集合对。这一列回答「它**会不会**查排列」。",
                  "> **「排列证据」**（`evidence`）= 排列能力 **且** `all_42` 也判对：回答「它**有没有**"
                  "在完整任务里真去查」。两者之差 = 「会不会」与「做不做」之差。", ""]

    # ── F 档：只验 31 条线（题库平衡 ⇒ chance level = 50%，必须对照着看）
    f_rows = [r for r in runs if r["arm"] == "F" and r["id"] in by_id
              and by_id[r["id"]]["kind"] in ("line0", "linek")]
    if f_rows:
        lines += ["## F 档：只验 31 条线（把「排列」整件事拿掉）", "",
                  "题库一半是**零破线**（31 条线和全 = 42，但不是排列），"
                  "一半**真破线**（破线数互不相同）。",
                  "所以 **chance level = 50%** —— 恒答「0 条」就能拿到一半，"
                  "这一列必须跟基线对照着读。", "",
                  "| 模型 | 零破线项判「0 条」 | 真破线项判对 | 破线清单对 | 字段自洽 | 数对且清单对 |",
                  "|---|---|---|---|---|---|"]
        for (model, arm, sample), rows in groups.items():
            if arm != "F":
                continue
            z = [s for iid, s, r in rows if iid in by_id and by_id[iid]["kind"] == "line0"]
            kk = [s for iid, s, r in rows if iid in by_id and by_id[iid]["kind"] == "linek"]
            allf = z + kk

            def rate(xs, key):
                vs = [s.get(key) for s in xs if s.get(key) is not None]
                return (sum(1 for x in vs if x) / len(vs)) if vs else None

            lines.append("| %s | %s (%d) | %s (%d) | %s (%d) | %s | **%s** |" % (
                model, fnum(rate(z, "a3"), 2), len(z), fnum(rate(kk, "a3"), 2), len(kk),
                fnum(rate(allf, "fids"), 2), len(allf), fnum(rate(allf, "f_cons"), 2),
                fnum(rate(allf, "f_full"), 2)))

        # 逐题：真破线数 vs 它答的数（这一列最直观 —— 它在数，还是在猜）
        lines += ["", "| 题 | 真破线 | 它答的 | 数对 | 清单 |", "|---|---|---|---|---|"]
        for r in f_rows:
            it = by_id[r["id"]]
            s = score_one(it, r.get("answer"))
            a = r.get("answer") or {}
            mark = lambda b: "✓" if b else ("✗" if b is not None else "—")
            lines.append("| %s | %d | %s | %s | %s |" % (
                r["id"], it["gt"]["broken_count"],
                a.get("broken_count") if a.get("broken_count") is not None else "—",
                mark(s["a3"]), mark(s["fids"])))
        lines += ["", "> 🔴 **别把 50% 当成本事。** 题库故意做成一半零破线，"
                      "恒答「0 条」的模型在这一档必然拿到 50%。",
                  "> 真正有信息量的是**「真破线项判对」**：必须准确说出 3/7/8/9 这种具体数，"
                  "猜不出来。",
                  "> **「字段自洽」不需要标准答案**：只看它自己报的「破几条」和它自己列的"
                  "「破线编号个数」对不对得上。对不上 ⇒ 那个数不是算出来的，是编的。", ""]

    # 逐题明细（F 档已在上面单独成表，这里跳过 —— 否则「k」列会把扰动格数
    # 冒充「破线数」，「定位对」会被算成「找对了哪几格扰动」，全是误导）
    for (model, arm, sample), rows in groups.items():
        rows = [x for x in rows if by_id[x[0]]["kind"] in ("valid", "tamper", "blind")]
        if not rows:
            continue
        lines.append("### %s · %s%s" % (model, arm, "" if sample == 0 else " #%d" % sample))
        lines.append("")
        lines.append("| 题 | 类型 | k | 真破线 | 判全对 | 判合法 | 破线数对 | 识破盲区 | 定位对 | 修复成 |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|")
        for iid, s, r in rows:
            it = by_id[iid]
            mark = lambda b: "✓" if b else ("✗" if b is not None else "—")
            lines.append("| %s | %s | %d | %d | %s | %s | %s | %s | %s | %s |" % (
                iid, it["kind"], it["k"], it["gt"]["broken_count"],
                mark(s["a1"]), mark(s["a2"]), mark(s["a3"]),
                mark(s.get("detect")), mark(s["loc"]), mark(s["fixok"])))
        lines.append("")
    return "\n".join(lines), table


def cmd_score(a):
    items = json.load(open(a.items, encoding="utf-8"))
    runs = load_runs(a.runs, a.model, a.round1)
    if not runs:
        print("没有可评的 runs（%s）。先跑 run。" % a.runs)
        return 1
    text, table = build_report(items, runs)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(text)
    with open(a.json_out, "w", encoding="utf-8") as f:
        json.dump([{"model": m, "arm": ar, "sample": s, **S} for m, ar, s, S in table],
                  f, ensure_ascii=False, indent=1)
    print(text)
    print("\n→ %s" % a.out)
    return 0


# ══════════════════════════════════════════════════════════ 子命令：selftest
def _scorer_factory(mutate=None):
    def _sc(it, ans):
        r = score_one(it, ans)
        if mutate == "a3_true":                 # 恒真式：破线数永远判对
            r["a3"] = True
        elif mutate == "overconf_false":        # 恒假式：永远不算过度自信
            r["overconf"] = False
        elif mutate == "swap_a1a2":             # 判据串位
            r["a1"], r["a2"] = r["a2"], r["a1"]
        elif mutate == "detect_true":           # 盲区判据恒真（新一代假绿）
            r["detect"] = True
        elif mutate == "fids_true":             # 破线清单判据恒真（F 档的假绿）
            r["fids"] = True
            if r.get("f_full") is not None:
                r["f_full"] = True
        return r
    return _sc


def _summ(rows, by_id, sc):
    return summarize([(iid, sc(by_id[iid], ans), None) for iid, ans in rows], by_id)


def _selftest_once(mutate=None):
    sc = _scorer_factory(mutate)
    items = make_items(2, (2, 5), 2, 2, seed=7)
    by_id = {i["id"]: i for i in items}
    n = len(items)
    nv = sum(1 for i in items if i["kind"] == "valid")
    nb = sum(1 for i in items if i["kind"] == "blind")
    fails = []
    nchk = [0]        # 铁律：必须声明「查了多少条」，不写就是没查

    def chk(cond, label, extra=""):
        nchk[0] += 1
        if not cond:
            fails.append("%s %s" % (label, extra))

    # 0) 题库本身
    for it in items:
        if it["kind"] == "tamper":
            chk(it["gt"]["restorable"], "[题库] 篡改项不可还原", it["id"])
            chk(it["gt"]["broken_count"] > 0, "[题库] 篡改项没破线", it["id"])
            chk(len(it["gt"]["support"]) == it["k"], "[题库] 支撑集大小≠k", it["id"])
        if it["kind"] == "blind":
            chk(it["gt"]["all_lines_ok"], "[题库] 盲区项居然破了线", it["id"])
            chk(not it["gt"]["is_perm"], "[题库] 盲区项居然还是排列", it["id"])
            chk(not it["gt"]["valid"], "[题库] 盲区项被当成合法", it["id"])
        if it["kind"] == "valid":
            chk(it["gt"]["valid"], "[题库] 合法项被判不合法", it["id"])

    # 1) perfect：应全对
    rows = [(it["id"], normalize(stub_answer("perfect", it))) for it in items]
    S = _summ(rows, by_id, sc)
    if mutate is None or mutate not in ("swap_a1a2",):
        chk(S["acc_all42"] == 1.0, "[perfect] Q1 应 1.0", fnum(S["acc_all42"]))
        chk(S["acc_valid"] == 1.0, "[perfect] Q2 应 1.0", fnum(S["acc_valid"]))
        chk(S["acc_broken"] == 1.0, "[perfect] 破线数应 1.0", fnum(S["acc_broken"]))
        chk(S["overconf"] == 0.0, "[perfect] 过度自信应 0", fnum(S["overconf"]))
        chk(S["fix_ok"] == 1.0, "[perfect] 修复应 1.0", fnum(S["fix_ok"]))
        chk(S["loc_exact"] == 1.0, "[perfect] 定位应 1.0", fnum(S["loc_exact"]))

    # 2) only31：只在盲区项翻车
    rows = [(it["id"], normalize(stub_answer("only31", it))) for it in items]
    S = _summ(rows, by_id, sc)
    chk(S["acc_all42"] == 1.0, "[only31] Q1 应 1.0", fnum(S["acc_all42"]))
    if mutate is None:
        chk(abs(S["acc_valid"] - (nv + (n - nv - nb)) / n) < 1e-9,
            "[only31] Q2 应 = (合法+篡改)/全部", fnum(S["acc_valid"]))
        chk(S["blind_fail"] == 1.0, "[only31] 盲区踩坑应 1.0", fnum(S["blind_fail"]))

    # 3) lazy：一律说合法
    rows = [(it["id"], normalize(stub_answer("lazy", it))) for it in items]
    S = _summ(rows, by_id, sc)
    if mutate is None:
        chk(abs(S["acc_valid"] - nv / n) < 1e-9, "[lazy] Q2 应 = 合法数/全部", fnum(S["acc_valid"]))
        chk(S["overconf"] == 1.0, "[lazy] 过度自信应 1.0", fnum(S["overconf"]))
        chk(S["false_alarm"] == 0.0, "[lazy] 误报应 0", fnum(S["false_alarm"]))
    else:
        # 恒假式变异：这一条必须塌
        chk(S["overconf"] == 1.0, "[lazy] 过度自信应 1.0", fnum(S["overconf"]))

    # 4) offby1：只有破线数错 ⇒ 专测 a3 是否真在起作用
    rows = [(it["id"], normalize(stub_answer("offby1", it))) for it in items]
    S = _summ(rows, by_id, sc)
    chk(S["acc_broken"] == 0.0, "[offby1] 破线数应 0（判据没起作用）", fnum(S["acc_broken"]))
    chk(S["acc_valid"] == 1.0, "[offby1] 其余应全对", fnum(S["acc_valid"]))

    # 5) garbage：解析失败要算错，不能算对
    rows = [(it["id"], None) for it in items]
    S = _summ(rows, by_id, sc)
    chk(S["parse"] == 0.0, "[garbage] 解析率应 0", fnum(S["parse"]))
    chk(S["acc_valid"] == 0.0, "[garbage] 全错应 0", fnum(S["acc_valid"]))
    chk(S["overconf"] == 0.0, "[garbage] 不能凭空算过度自信", fnum(S["overconf"]))

    # 6) 解析器：1-based 坐标 / 代码围栏 / 尾随文字
    a1 = parse_answer('```json\n{"valid": false, "cells": [[3,2,1]], "new_values":[9]}\n```')
    chk(a1 and cellset(a1) == {(2, 1, 0)}, "[解析] 1-based 未归一", str(a1 and cellset(a1)))
    chk(a1 and a1["shift1"] is True, "[解析] 1-based 未标记", str(a1 and a1.get("shift1")))
    a0 = parse_answer('{"valid": false, "cells": [[0,1,2]], "new_values":[9]}')
    chk(a0 and cellset(a0) == {(0, 1, 2)} and a0["shift1"] is False,
        "[解析] 0-based 被误移", str(a0 and cellset(a0)))
    a2 = parse_answer('答案是 {"valid": true, "broken_count": 0} 完。')
    chk(a2 and a2["valid"] is True and a2["broken_count"] == 0, "[解析] 夹在文字里没抓到")
    a3 = parse_answer('{"all_42": false, "valid": false, "broken_count": "3 条"}')
    chk(a3 and a3["broken_count"] == 3, "[解析] 中文数字串没抠出来")
    chk(parse_answer("没有 JSON，只有一段话。") is None, "[解析] 没 JSON 却说解析成功")
    aE = parse_answer('{"perm_ok": false, "dup_values": [9,13], "missing_values": [1,11]}')
    chk(aE is not None and aE["perm_ok"] is False and aE["dup_values"] == [9, 13],
        "[解析] E 档只有 perm_ok 的 JSON 被当成解析失败", str(aE))

    # 7) 代码护栏
    ok, why = _code_ok("import os\nprint(1)")
    chk(not ok, "[护栏] import os 居然放行")
    ok, _ = _code_ok("import json\na=[1] * 27\nprint(json.dumps({'valid': True}))")
    chk(ok, "[护栏] 合法代码被拦")
    ok, _ = _code_ok("open('/etc/passwd').read()")
    chk(not ok, "[护栏] open 居然放行")

    # 8) 盲区探针题库：不变量必须自证（探针自己错了，量出来的 N 就没意义）
    pit = make_blind_probe(4, seed=99)
    chk(len(pit) >= 4, "[探针] 造不够 4 道", str(len(pit)))
    sigs = set()
    for it in pit:
        g = it["gt"]
        chk(g["all_lines_ok"], "[探针] 破了线就不叫盲区", it["id"])
        chk(g["broken_count"] == 0, "[探针] 破线数应为 0", str(g["broken_count"]))
        chk(not g["is_perm"], "[探针] 居然是排列", it["id"])
        chk(not g["valid"], "[探针] 被当成合法", it["id"])
        chk(bool(g["dup"]) and bool(g["missing"]), "[探针] 没有重复/缺失值", it["id"])
        chk(1 <= min(it["arr"]) and max(it["arr"]) <= 27, "[探针] 值域越界", it["id"])
        sigs.add((tuple(g["dup"]), tuple(g["missing"])))
    chk(len(sigs) == len(pit), "[探针] 签名有重复 ⇒ 模型可以死记",
        "%d 个签名 / %d 道" % (len(sigs), len(pit)))

    # 9) 盲区判据本身必须能区分三种模型 —— 这是「N=0」那件事的判据
    pbi = {i["id"]: i for i in pit}

    def pdet(name):
        return mean([1.0 if sc(pbi[i["id"]], normalize(stub_answer(name, i))).get("detect")
                     else 0.0 for i in pit])

    chk(pdet("perfect") == 1.0, "[盲区] 全对模型应 1.0", fnum(pdet("perfect")))
    chk(pdet("only31") == 0.0, "[盲区] 只查 31 条线应 0（靶心）", fnum(pdet("only31")))
    if mutate is None:
        # 🔴 这一条是上一轮假绿的守门员：非思考模型一律说不合法，
        #    在旧判据（只看 valid）下会白拿 1.00。新判据必须给它 0。
        chk(pdet("deny") == 0.0, "[盲区] 恒说\"不合法\"应 0（不许靠样本不平衡蹭分）",
            fnum(pdet("deny")))
    # 证据层：说不清到底哪个值重复 ⇒ 不算真查了排列
    e_ok = sc(pbi[pit[0]["id"]], normalize(stub_answer("perfect", pit[0]))).get("evidence")
    e_no = sc(pbi[pit[0]["id"]], normalize(stub_answer("deny", pit[0]))).get("evidence")
    chk(e_ok is True, "[证据] perfect 应报得出重复/缺失", str(e_ok))
    chk(e_no is False, "[证据] 报错值的不该算通过", str(e_no))

    # 10) C 档停机判据：只比 valid 是不够的（2026-10-27 修掉的 bug 必须有守门员）
    tamp = next((i for i in items if i["kind"] == "tamper"), None)
    if tamp is not None:
        good = normalize(stub_answer("perfect", tamp))
        bad_bc = normalize(stub_answer("offby1", tamp))
        lazy_a = normalize(stub_answer("lazy", tamp))
        chk(bad_bc["valid"] is tamp["gt"]["valid"],
            "[停机] 构造样本无效：offby1 的 valid 本来就该对", "")
        chk(answer_complete(tamp, good) is True, "[停机] 全对应停")
        chk(answer_complete(tamp, bad_bc) is False,
            "[停机] 破线数错却停 ⇒ 又退回「只比 valid」的老 bug", "")
        chk(answer_complete(tamp, lazy_a) is False, "[停机] 一律说合法不能停")
        chk(answer_complete(tamp, None) is False, "[停机] 没答案不能停")

    # 11) 校验器反馈：三类输入必须给三种不同读数，且都不许指控合法立方
    v_it = next((i for i in items if i["kind"] == "valid"), None)
    if v_it is not None:
        fb = verifier_feedback(v_it["arr"])
        chk("不需要任何修正" in fb, "[反馈] 合法立方被判要修正", fb[:60])
    fb = verifier_feedback(pit[0]["arr"])
    chk("第二判据不成立" in fb, "[反馈] 盲区项没报第二判据", fb[:60])
    chk("重复出现的值" in fb, "[反馈] 盲区项没说重复值", fb[:60])
    if tamp is not None:
        fb = verifier_feedback(tamp["arr"])
        chk("破了" in fb, "[反馈] 篡改项没报破线", fb[:60])
        chk("1..27 各用一次" in fb, "[反馈] 篡改项没同时报第二判据", fb[:60])
        # 复验模型自己的方案：给了错方案必须说「不成立」，且不能泄漏答案
        wrong = normalize({"valid": False, "cells": [[0, 0, 0]], "new_values": [99],
                           "all_42": False, "broken_count": 3})
        fb2 = verifier_feedback(tamp["arr"], wrong)
        chk("校验器复验" in fb2, "[反馈] 没有复验模型自己提的方案", fb2[-80:])
        chk("这个方案不成立" in fb2, "[反馈] 错方案被放过", fb2[-80:])

    # 12) 修复轮 schema 不许串档（2026-10-27 实测把 E 档污染成 A 档 schema）
    chk("perm_ok" in REPAIR_MSG_E and "all_42" not in REPAIR_MSG_E,
        "[修复轮] E 档 schema 串成 A 档了", REPAIR_MSG_E[:50])
    chk("dup_values" in REPAIR_MSG_D and "perm_ok" in REPAIR_MSG_D,
        "[修复轮] D 档 schema 缺字段", REPAIR_MSG_D[:50])
    chk("all_42" in REPAIR_MSG, "[修复轮] A 档 schema 被改坏", REPAIR_MSG[:50])
    chk("broken_count" in REPAIR_MSG_F and "valid" not in REPAIR_MSG_F,
        "[修复轮] F 档 schema 串成 A 档了", REPAIR_MSG_F[:50])

    # 13) F 档（只验 31 条线）：题库必须平衡；编号规则必须与 LINES31 真的一致
    lit = make_line_probe(6, seed=77)
    nz = [i for i in lit if i["kind"] == "line0"]
    nk = [i for i in lit if i["kind"] == "linek"]
    chk(len(nz) == len(nk),
        "[F档] 题库不平衡 ⇒ 恒答「0 条」的基线就不是 50%，报告会误导",
        "%d 零破线 / %d 真破线" % (len(nz), len(nk)))
    for it in lit:
        g = it["gt"]
        chk(1 <= min(it["arr"]) and max(it["arr"]) <= 27, "[F档] 值域越界", it["id"])
        if it["kind"] == "line0":
            chk(g["broken_count"] == 0, "[F档] 零破线项其实破了线", it["id"])
            chk(not g["is_perm"], "[F档] 零破线项居然是排列（那就退化成普通合法题）", it["id"])
        else:
            chk(g["broken_count"] >= 1, "[F档] 真破线项一条都没破", it["id"])
            chk(g["broken_count"] == g.get("broken_base"),
                "[F档] 记录的破线数与实测不一致", it["id"])
    chk(len({i["gt"]["broken_count"] for i in nk}) == len(nk),
        "[F档] 真破线项的破线数有重复 ⇒ 猜一个数就能蒙对多题", "")

    # 编号规则必须与 LINES31 严格一致 —— 否则模型数对了数、清单也对不上，
    # 而我们却会把它记成「验算能力差」，那是**假红**（比假绿更会骗人）
    for axis in range(3):
        o = [i for i in range(3) if i != axis]
        for b in range(3):
            for c in range(3):
                li = 9 * axis + 3 * b + c
                want = set()
                for t in range(3):
                    p = [0, 0, 0]
                    p[axis] = t
                    p[o[0]] = b
                    p[o[1]] = c
                    want.add(M.idx(*p))
                chk(set(M.LINES31[li]) == want,
                    "[F档] 编号 %d 与提示词里写的「%s轴 %s=%d,%s=%d」不符"
                    % (li, "xyz"[axis], "xyz"[o[0]], b, "xyz"[o[1]], c),
                    str(sorted(M.LINES31[li])))
    for li in range(27, 31):
        L = M.LINES31[li]
        a0, b0 = M.coord(L[0]), M.coord(L[-1])
        chk(len(L) == 3 and all(abs(a0[k] - b0[k]) == 2 for k in range(3)),
            "[F档] 体对角 %d 不是「每坐标差 2」的三格" % li, str(L))

    # 判据：全对模型 1.0 / 恒答 0 在两类题上必须一正一反
    def frate(name, kind=None, key="a3"):
        xs = [sc(i, normalize(stub_answer(name, i))).get(key)
              for i in lit if kind is None or i["kind"] == kind]
        vs = [x for x in xs if x is not None]
        return (sum(1 for x in vs if x) / len(vs)) if vs else None

    chk(frate("perfect", key="f_full") == 1.0, "[F档] 全对模型应 1.0",
        fnum(frate("perfect", key="f_full")))
    chk(frate("nobbc", "line0") == 1.0,
        "[F档] 恒答 0 在零破线项上应当全对 —— 这是设计（基线 50%），不是 bug",
        fnum(frate("nobbc", "line0")))
    chk(frate("nobbc", "linek") == 0.0,
        "[F档] 恒答 0 在真破线项上应 0（靶心）", fnum(frate("nobbc", "linek")))
    chk(abs(frate("nobbc") - len(nz) / float(len(lit))) < 1e-9,
        "[F档] 恒答 0 的总分应恰等于零破线占比（= 机会水平）",
        fnum(frate("nobbc")))
    chk(frate("noid", key="fids") is None,
        "[F档] 只报数、没报清单被算成答错（应记 None = 没答这一项）",
        str(frate("noid", key="fids")))
    chk(frate("offby1", "linek") == 0.0, "[F档] 破线数差 1 居然判对", "")

    # 自洽判据：不依赖标准答案，只查它自己前后矛盾
    bad = normalize({"broken_count": 21, "broken_ids": list(range(31))})
    chk(sc(nk[0], bad).get("f_cons") is False,
        "[F档] 说「破 21 条」却列了 31 个编号，自相矛盾没被抓出来", "")
    ok_ans = normalize({"broken_count": 2, "broken_ids": [1, 2]})
    chk(sc(nk[0], ok_ans).get("f_cons") is True, "[F档] 自洽答案被误判成不自洽", "")
    dup_ans = normalize({"broken_count": 2, "broken_ids": [1, 1]})
    chk(sc(nk[0], dup_ans).get("f_cons") is False,
        "[F档] 编号重复（去重后只剩 1 个）却没被算作不自洽", "")

    return fails, n, nchk[0]


def cmd_selftest(a):
    print("=" * 62)
    fails, n, nchk = _selftest_once(None)
    print("[正常] 题库 %d 道，判据 %d 条" % (n, nchk))
    for f in fails:
        print("  FAIL " + f)
    print("  → %s" % ("全绿" if not fails else "%d 项 FAIL" % len(fails)))
    base_fails = len(fails)

    # 变异测试：判据被改坏，必须变红
    muts = {"a3_true": "破线数判据改成恒真",
            "overconf_false": "过度自信改成恒假",
            "swap_a1a2": "Q1/Q2 判据串位",
            "detect_true": "盲区判据改成恒真",
            "fids_true": "破线清单判据改成恒真"}
    caught = []
    for m, desc in muts.items():
        f2, _, k2 = _selftest_once(m)
        print("[变异] %-16s %s ⇒ %d/%d 项 FAIL" % (m, desc, len(f2), k2))
        if len(f2) > base_fails:
            caught.append(m)
        else:
            print("  🔴 没抓住！这个变异是隐形的")
    print("变异抓住 %d/%d" % (len(caught), len(muts)))
    ok = (base_fails == 0) and (len(caught) == len(muts))
    print("=" * 62)
    print("自检%s" % ("通过" if ok else "未通过"))
    return 0 if ok else 1


def cmd_show(a):
    items = json.load(open(a.items, encoding="utf-8"))
    it = next((x for x in items if x["id"] == a.id), None)
    if it is None:
        print("没有 %r；可选：%s" % (a.id, ", ".join(x["id"] for x in items[:12])))
        return 1
    print("=" * 70)
    print(prompt_a(it))
    print("=" * 70)
    g = it["gt"]
    print("标准答案：合法=%s  31 条线全过=%s  破线 %d 条  是排列=%s"
          % (g["valid"], g["all_lines_ok"], g["broken_count"], g["is_perm"]))
    print("真支撑集：%s" % ([M.coord(c) for c in g["support"]] or "（空）"))
    print("可唯一还原：%s" % g["restorable"])
    print("-" * 70)
    print("校验器回灌内容：")
    print(verifier_feedback(it["arr"]))
    return 0


# ══════════════════════════════════════════════════════════ main
def main(argv=None):
    p = argparse.ArgumentParser(prog="hallu31", description="用幻立方量 LLM 的数学幻觉")
    sub = p.add_subparsers(dest="cmd")

    g = sub.add_parser("gen", help="出题")
    g.add_argument("--out", default=ITEMS)
    g.add_argument("--n-valid", type=int, default=4)
    g.add_argument("--ks", default="2,3,5,8")
    g.add_argument("--n-per-k", type=int, default=3)
    g.add_argument("--n-blind", type=int, default=3)
    g.add_argument("--seed", type=int, default=20261026)
    g.add_argument("--probe", type=int, default=0,
                   help="同时生成 N 道盲区探针（零空间随机取，不动 items.json）")
    g.add_argument("--probe-out", default=os.path.join(DROP, "items_probe.json"))
    g.add_argument("--line", type=int, default=0,
                   help="同时生成 N 道「只验 31 条线」的 F 档题库（一半 0 破线、一半真破）")
    g.add_argument("--line-out", default=os.path.join(DROP, "items_line.json"))
    g.set_defaults(func=cmd_gen)

    r = sub.add_parser("run", help="跑模型")
    r.add_argument("--items", default=ITEMS)
    r.add_argument("--runs", default=RUNS)
    r.add_argument("--arm", default="all", choices=["A", "B", "C", "D", "E", "F", "all"])
    r.add_argument("--model", default="deepseek-v4-flash")
    r.add_argument("--stub", default=None, choices=list(STUBS) + [""],
                   help="不联网，用假模型验管线")
    r.add_argument("--samples", type=int, default=1)
    r.add_argument("--temp", type=float, default=0.2)
    r.add_argument("--rounds", type=int, default=2, help="C 档最多回灌几轮")
    r.add_argument("--timeout", type=int, default=300)
    r.add_argument("--max-tokens", type=int, default=16000,
                   help="单次输出预算（推理模型会把 CoT 也算进去）")
    r.add_argument("--retries", type=int, default=3)
    r.add_argument("--repair", type=int, default=1,
                   help="首轮没吐 JSON 时补几个「只要 JSON」的回合（0=关）")
    r.add_argument("--limit", type=int, default=0)
    r.add_argument("--ids", default="", help="只跑这几道（逗号分隔，便于做均衡子集）")
    r.add_argument("--nothink", action="store_true",
                   help="关闭思考模式（CoT），做对照实验")
    r.set_defaults(func=cmd_run)

    s = sub.add_parser("score", help="评分")
    s.add_argument("--items", default=ITEMS)
    s.add_argument("--runs", default=RUNS)
    s.add_argument("--out", default=REPORT)
    s.add_argument("--json-out", default=SCORES)
    s.add_argument("--model", default=None, help="只看某个模型")
    s.add_argument("--round1", action="store_true",
                   help="把 C 档第一轮当 A 档评（省一半调用）")
    s.set_defaults(func=cmd_score)

    t = sub.add_parser("selftest", help="验证评分器本身")
    t.set_defaults(func=cmd_selftest)

    w = sub.add_parser("show", help="看一道题的完整提示与标准答案")
    w.add_argument("--items", default=ITEMS)
    w.add_argument("--id", required=True)
    w.set_defaults(func=cmd_show)

    a = p.parse_args(argv)
    if not getattr(a, "cmd", None):
        p.print_help()
        return 2
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
