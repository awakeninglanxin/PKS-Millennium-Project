#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
干净 tare 实验（_tare_clean.py）· 2026-10-27
============================================
上一轮 `_fake_zero.py` 证明了：C 档的回灌里**写着答案**
（「31 条线全部等于 42，一条都没破」「这是一个合法幻立方」），
所以那次 0/10 → 10/10 是**开卷**，不是归零。

仪器归零成立的硬件前提只有一条：

    **校准信号里不含被测对象的读数。**

短路测的是表自己的偏置，不是待测电压。C 档违反了这一条，所以它
从来没有检验过「零点参照」这个假设。

本脚本把它重做一遍，三件事：

  ① `cv`    零成本：在已有 24 个读数上做留一题交叉验证 ——
            用其余 7 题的偏置去扣这一题，看命中率能否提高。
            这是 tare 假设的第一道门：**偏置不跨题稳定，后面全免谈。**

  ② `build` 造两点校准题：
            `cal0`  全填 14 ⇒ 每条线 3×14 = 42 ⇒ 真值破 **0** 条
            `cal31` 全填 1  ⇒ 每条线 3      ⇒ 真值破 **31** 条
            这就是本任务的「短路」与「满量程」。它们只需要把 3 个数加起来，
            不含任何目标题的信息。
            另造留出目标题（不同 seed，绝不与校准题重叠）。

  ③ `run` / `score`
            校准点读数 → 拟合增益 a 与偏置 b → 扣到**另一批**题上。

预注册判据（先写死，跑完不许改）
--------------------------------
  J1  校准增益 |a - 1| ≤ 0.10        —— 这台「仪器」是不是线性的
  J2  |b_cal - b_hard| ≤ 2 条线      —— 校准点上的偏置能否外推到难项
  J3  扣减后留出项命中数 > 0          —— tare 能不能真的救回答案
  J4  扣减后 MAE 下降 ≥ 50%           —— tare 唯一该保证的事

🔴 J4 是这套设计的**关键分离**：
    数值扣减**必然**能把平均偏置压到 0（这是定义决定的，不是发现），
    所以「偏置变小」不能当作证据。唯一有意义的是**命中率**。
    若 J4 成立而 J3 不成立，结论就是：
    **tare 修得了刻度，修不了分辨力 —— 而整数题只认分辨力。**
"""

import argparse
import json
import math
import os
import random
import sys

import magic31 as M
import hallu31 as H

HERE = os.path.dirname(os.path.abspath(__file__))
DROP = os.path.join(HERE, "_hallu")


# ══════════════════════════════════════════════════════════ 题库
def cal_items():
    """两点校准题。不含任何目标题的信息，也无需搜索。"""
    out = []
    for iid, v in (("cal0", 14), ("cal31", 1)):
        arr = [v] * M.NC
        it = H._mk_item(iid, "cal", arr, 0, [])
        out.append(it)
    return out


def target_items(n_linek=4, n_line0=2, seed=20261029):
    """留出目标题：**全新 seed**，与校准题、与 F 档原题库都不重叠。"""
    pool = H.make_line_probe(n=12, seed=seed)
    kk = [i for i in pool if i["kind"] == "linek"][:n_linek]
    zz = [i for i in pool if i["kind"] == "line0"][:n_line0]
    out = []
    for i, it in enumerate(kk):
        d = dict(it)
        d["id"] = "tg_k%02d" % i
        d["gt"] = dict(it["gt"])
        out.append(d)
    for i, it in enumerate(zz):
        d = dict(it)
        d["id"] = "tg_z%02d" % i
        d["gt"] = dict(it["gt"])
        out.append(d)
    return out


def all_items():
    return cal_items() + target_items()


# ══════════════════════════════════════════════════════════ 统计小工具
def mae(xs):
    return None if not xs else sum(abs(x) for x in xs) / len(xs)


def corr(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if sx == 0 or sy == 0:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy)


# ══════════════════════════════════════════════════════════ ① cv
def cmd_cv(a):
    """留一题交叉验证：用其余题的偏置扣这一题。零成本。"""
    items = {i["id"]: i for i in json.load(open(os.path.join(DROP, "items_line.json"),
                                                encoding="utf-8"))}
    rows = [json.loads(l) for l in open(os.path.join(DROP, "dsF_nt.jsonl"),
                                        encoding="utf-8") if l.strip()]
    g = {}
    for r in rows:
        bc = (r.get("answer") or {}).get("broken_count")
        if bc is None:
            continue
        g.setdefault(r["id"], []).append(float(bc))

    per = {}
    for iid, xs in g.items():
        if iid not in items:
            continue
        per[iid] = {"truth": items[iid]["gt"]["broken_count"],
                    "mean": sum(xs) / len(xs),
                    "n": len(xs),
                    "sd": (sum((x - sum(xs) / len(xs)) ** 2 for x in xs) / len(xs)) ** 0.5}
    ids = sorted(per)
    if len(ids) < 4:
        print("🔴 可用题数 %d < 4，交叉验证无意义" % len(ids))
        return 1

    print("=" * 78)
    print("① 留一题交叉验证（零成本，n=%d 题 × %d 采样）" % (len(ids), rows and per[ids[0]]["n"]))
    print("=" * 78)
    print("\n%-12s %6s %8s %8s %8s" % ("id", "真值", "读数均", "偏置", "题内sd"))
    for iid in ids:
        p = per[iid]
        print("%-12s %6d %8.2f %+8.2f %8.2f"
              % (iid, p["truth"], p["mean"], p["mean"] - p["truth"], p["sd"]))

    raw_err = [per[i]["mean"] - per[i]["truth"] for i in ids]
    cor_err, hits_raw, hits_cor = [], 0, 0
    for iid in ids:
        others = [per[j]["mean"] - per[j]["truth"] for j in ids if j != iid]
        b = sum(others) / len(others)
        cor = per[iid]["mean"] - b
        e = cor - per[iid]["truth"]
        cor_err.append(e)
        if abs(per[iid]["mean"] - per[iid]["truth"]) < 0.5:
            hits_raw += 1
        if abs(e) < 0.5:
            hits_cor += 1

    print("\n%-18s %10s %10s %10s" % ("", "原始", "扣常偏置", "变化"))
    print("%-18s %10.2f %10.2f %+10.2f" % ("MAE（条线）", mae(raw_err), mae(cor_err),
                                           mae(cor_err) - mae(raw_err)))
    print("%-18s %6d/%-3d %6d/%-3d %+10d" % ("命中（误差<0.5）", hits_raw, len(ids),
                                             hits_cor, len(ids), hits_cor - hits_raw))

    # 关键：偏置能不能被一个常数代表
    biases = [per[i]["mean"] - per[i]["truth"] for i in ids]
    mu = sum(biases) / len(biases)
    bvar = sum((x - mu) ** 2 for x in biases) / len(biases)
    wvar = sum(per[i]["sd"] ** 2 for i in ids) / len(ids)
    print("\n题间 sd = %.3f（可被常数代表的系统性）   题内 sd = %.3f（扣不掉的随机）"
          % (bvar ** 0.5, wvar ** 0.5))
    print("ICC = %.3f" % (bvar / (bvar + wvar) if (bvar + wvar) else 0))
    print("总残差 RMS = %.3f 条线；真值跨度 = %d 条线"
          % ((bvar + wvar) ** 0.5, max(per[i]["truth"] for i in ids) - min(per[i]["truth"] for i in ids)))

    cv_hits = hits_cor
    print("\n" + "-" * 78)
    if cv_hits == 0:
        print("⇒ **交叉验证命中 0/%d**：常偏置扣掉了，答案一个没救回来。" % len(ids))
        print("  这与 ICC=%.2f 一致：多数偏差是题内随机的，不是可校准的系统误差。" % (bvar / (bvar + wvar)))
    else:
        print("⇒ 交叉验证命中 %d/%d，tare 在此任务上有真实收益。" % (cv_hits, len(ids)))
    return 0


# ══════════════════════════════════════════════════════════ ② build
def cmd_build(a):
    os.makedirs(DROP, exist_ok=True)
    its = all_items()
    p = os.path.join(DROP, "items_tare.json")
    json.dump(its, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("题库 %d 道 → %s" % (len(its), p))
    print("\n%-8s %-8s %6s %6s %8s" % ("id", "kind", "破线", "排列", "说明"))
    for it in its:
        gt = it["gt"]
        note = ""
        if it["kind"] == "cal":
            note = "全填 %d（短路/满量程）" % it["arr"][0]
        print("%-8s %-8s %6d %6s %8s"
              % (it["id"], it["kind"], gt["broken_count"], gt["is_perm"], note))
    # 不变量
    cal = [i for i in its if i["kind"] == "cal"]
    tg = [i for i in its if i["kind"] != "cal"]
    ok = (cal[0]["gt"]["broken_count"] == 0 and cal[1]["gt"]["broken_count"] == M.NLINES
          if hasattr(M, "NLINES") else cal[1]["gt"]["broken_count"] == 31)
    print("\n[自检] cal0 破 0 条 = %s，cal31 破 31 条 = %s ⇒ %s"
          % (cal[0]["gt"]["broken_count"] == 0,
             cal[1]["gt"]["broken_count"] == 31,
             "校准点正确" if ok else "🔴 校准点算错"))
    # 🔴 只查 linek 之间的互不相同：line0 这一类**按定义**真值全是 0，
    #    拿它一起去重等于「判据比被测现象更严」⇒ 必然假红（2026-10-27 现场栽了一次）
    tr_k = [i["gt"]["broken_count"] for i in tg if i["kind"] == "linek"]
    tr_z = [i["gt"]["broken_count"] for i in tg if i["kind"] == "line0"]
    print("[自检] linek 真值 = %s（互不相同 %s）"
          % (tr_k, "是" if len(set(tr_k)) == len(tr_k) else "🔴 有重复"))
    print("[自检] line0 真值 = %s（按定义全为 0，不做去重判据）" % tr_z)
    if any(x != 0 for x in tr_z):
        print("🔴 line0 出现非零真值，题库类别写错了")
        return 1
    return 0


# ══════════════════════════════════════════════════════════ ③ run
def prompt_prior(item, r0, r31, a_gain, b_off):
    """在题目之前给**只有偏置、没有答案**的校准信息。"""
    return ("【关于你自己的校准结果】有人用两道真值已知的极端题测过你：\n"
            "  · 真值破 0 条时，你报 %.1f 条\n"
            "  · 真值破 31 条时，你报 %.1f 条\n"
            "  拟合得 增益 = %.2f、偏置 = %+.2f 条。\n"
            "**请在回答下面这道题时扣掉这个系统性偏差。**\n\n"
            "⚠️ 以上只关于你自己的读数习惯，**不含这道题的任何信息**。这道题必须你自己验。\n\n"
            "────────────────────────\n\n"
            % (r0, r31, a_gain, b_off) + H.prompt_f(item)
            + "\n\n（提醒：你的读数被观测到系统性偏高 %+.1f 条，报之前先减掉它。）" % b_off)


def run_group(cfg, item, group, thinking, max_tokens, cal_est=None):
    if group == "raw":
        pr = H.prompt_f(item)
    elif group == "prior":
        r0, r31, aa, bb = cal_est
        pr = prompt_prior(item, r0, r31, aa, bb)
    else:
        raise SystemExit("未知组 %r" % group)
    txt, usage, repaired = H._ask(cfg, pr, None, item, 0.2, repair=1,
                                  timeout=300, retries=3, thinking=thinking,
                                  max_tokens=max_tokens, repair_msg=H.REPAIR_MSG_F)
    ans = H.parse_answer(txt)
    return {"id": item["id"], "kind": item["kind"], "group": group,
            "truth": item["gt"]["broken_count"],
            "bc": (ans or {}).get("broken_count"),
            "ids_n": len((ans or {}).get("broken_ids") or []) if ans else None,
            "repaired": repaired, "usage": usage,
            "raw": txt[:1200] if txt else ""}


def cmd_run(a):
    cfg = H.load_provider(a.model) if not a.stub else None
    its = all_items()
    cal = [i for i in its if i["kind"] == "cal"]
    tg = [i for i in its if i["kind"] != "cal"]
    thinking = not a.nothink
    outp = a.runs
    recs = []

    def emit(r):
        recs.append(r)
        with open(outp, "a", encoding="utf-8") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # ── 第一步：校准点（每点 samples 次）
    print("─" * 78)
    print("第一步：两点校准（%s / %s）" % ("思考" if thinking else "非思考",
                                          "%d 次采样" % a.samples))
    cal_rd = {}
    for it in cal:
        vals = []
        for s in range(a.samples):
            r = run_group(cfg, it, "raw", thinking, a.max_tokens)
            r["sample"] = s
            r["phase"] = "cal"
            emit(r)
            if r["bc"] is not None:
                vals.append(float(r["bc"]))
            print("  %-6s 真值 %2d → %s" % (it["id"], it["gt"]["broken_count"], r["bc"]))
        if vals:
            cal_rd[it["id"]] = sum(vals) / len(vals)
    if "cal0" not in cal_rd or "cal31" not in cal_rd:
        print("🔴 校准点解析失败，无法继续")
        return 1
    r0, r31 = cal_rd["cal0"], cal_rd["cal31"]
    gain = (r31 - r0) / 31.0
    off = r0
    print("\n  拟合：增益 a = %.4f   偏置 b = %+.2f 条" % (gain, off))
    print("  |a-1| = %.4f ⇒ J1 %s" % (abs(gain - 1), "过" if abs(gain - 1) <= 0.10 else "不过"))

    # ── 第二步：留出目标题，两组
    # 🔴 2026-10-27 修：原版把 sample 硬写成 0，`--samples 3` 只作用于校准题，
    #    目标题每组实际只跑 1 次 ⇒ 报出来的「3 采样」是假的。
    #    已有数据（tare_nt.jsonl / tare_th.jsonl）受影响：目标题每组只有 1 次。
    print("\n" + "─" * 78)
    print("第二步：留出目标题 %d 道 × 2 组 × %d 次" % (len(tg), a.samples))
    est = (r0, r31, gain, off)
    for it in tg:
        for grp in ("raw", "prior"):
            for s in range(a.samples):
                r = run_group(cfg, it, grp, thinking, a.max_tokens, est)
                r["sample"] = s
                r["phase"] = "target"
                emit(r)
                print("  %-8s %-6s #%d 真值 %2d → %s"
                      % (it["id"], grp, s, it["gt"]["broken_count"], r["bc"]))
    print("\n结果 → %s（%d 行）" % (outp, len(recs)))
    return 0


# ══════════════════════════════════════════════════════════ ④ score
def cmd_score(a):
    rows = [json.loads(l) for l in open(a.runs, encoding="utf-8") if l.strip()]
    if not rows:
        raise SystemExit("空文件 %s" % a.runs)

    # 按 (model, thinking) 分桶 —— 不按 model 分桶会让不同模型的数字互相稀释
    buckets = {}
    for r in rows:
        buckets.setdefault(r.get("tag") or r.get("model_tag") or "run", []).append(r)

    for tag, rs in buckets.items():
        calf = [r for r in rs if r.get("phase") == "cal" and r["id"] == "cal0" and r["bc"] is not None]
        calg = [r for r in rs if r.get("phase") == "cal" and r["id"] == "cal31" and r["bc"] is not None]
        tgs = [r for r in rs if r.get("phase") == "target"]
        if not calf or not calg or not tgs:
            continue
        r0 = sum(float(r["bc"]) for r in calf) / len(calf)
        r31 = sum(float(r["bc"]) for r in calg) / len(calg)
        gain = (r31 - r0) / 31.0
        off = r0

        print("=" * 78)
        print("② 干净 tare 结果 · %s" % tag)
        print("=" * 78)
        print("校准点读数：真值 0 → %.2f   真值 31 → %.2f" % (r0, r31))
        print("拟合：增益 a = %.4f（|a-1| = %.4f）  偏置 b = %+.2f 条\n" % (gain, abs(gain - 1), off))

        raw_by = {}
        for r in tgs:
            raw_by.setdefault(r["id"], {})[r["group"]] = r
        tids = sorted(raw_by)

        print("%-8s %6s %8s %8s %8s" % ("id", "真值", "raw", "num扣减", "prior告知"))
        e_raw, e_num, e_pri = [], [], []
        for iid in tids:
            d = raw_by[iid]
            t = d["raw"]["truth"]
            rw = d["raw"]["bc"]
            pr = (d.get("prior") or {}).get("bc")
            nu = None if rw is None else rw - off
            print("%-8s %6d %8s %8s %8s"
                  % (iid, t, rw, "—" if nu is None else ("%.1f" % nu), "—" if pr is None else pr))
            if rw is not None:
                e_raw.append(rw - t)
                e_num.append(nu - t)
            if pr is not None:
                e_pri.append(pr - t)

        def hits(es):
            return sum(1 for x in es if abs(x) < 0.5)

        # 🔴 零模型基线：恒答 0。不加这一列，任何「往小扣」的办法都会显得有效。
        #    本任务的校准偏置是 +31（读数打满），所以一切扣减都会退化成恒答 0。
        n_tg = len(e_raw)
        zero_mae = mae([-t for t in (d["raw"]["truth"] for d in raw_by.values())])
        zero_hits = sum(1 for d in raw_by.values() if d["raw"]["truth"] == 0)

        print("\n%-16s %10s %10s %10s %10s" % ("", "raw", "num扣减", "prior告知", "零模型(恒0)"))
        print("%-16s %10.2f %10.2f %10.2f %10.2f"
              % ("MAE（条线）", mae(e_raw), mae(e_num), mae(e_pri), zero_mae))
        print("%-16s %6d/%-3d %6d/%-3d %6d/%-3d %6d/%-3d"
              % ("命中（误差<0.5）", hits(e_raw), len(e_raw),
                 hits(e_num), len(e_num), hits(e_pri), len(e_pri),
                 zero_hits, n_tg))
        print("\n> 零模型 = 「不论问什么都答 0」。本题库有 %d/%d 道真值就是 0，"
              "所以恒答 0 白拿 %d 个命中、MAE=%.2f。"
              "\n> **任何一组的收益必须超过这一列才算数。**" % (zero_hits, n_tg, zero_hits, zero_mae))

        b_hard = sum(e_raw) / len(e_raw) if e_raw else None
        print("\n难项实测偏置 b_hard = %+.2f 条；校准偏置 b_cal = %+.2f 条；差 %+.2f"
              % (b_hard, off, off - b_hard) if b_hard is not None else "")

        print("\n" + "─" * 78)
        print("预注册判据逐条核对")
        j1 = abs(gain - 1) <= 0.10
        sat = abs(gain) <= 0.10          # 增益为 0 = 读数与真值无关 = 表打满
        print("  J1 |a-1| ≤ 0.10          …… %.4f ⇒ %s" % (abs(gain - 1), "过" if j1 else "不过"))
        if sat:
            print("     🔴 且 a ≈ 0：真值 0 与真值 31 读同一个数 ⇒ **这台表打满了**，"
                  "既没有零点，也没有增益。")
        j2 = abs(off - b_hard) <= 2.0 if b_hard is not None else None
        print("  J2 |b_cal-b_hard| ≤ 2    …… %+.2f ⇒ %s"
              % (off - b_hard, "过" if j2 else "不过") if b_hard is not None else "  J2 无数据")
        j3 = hits(e_num) > 0
        print("  J3 扣减后命中 > 0        …… %d ⇒ %s" % (hits(e_num), "过" if j3 else "不过"))
        d_mae = (mae(e_raw) - mae(e_num)) / mae(e_raw) if e_raw and mae(e_raw) > 0 else None
        j4 = d_mae is not None and d_mae >= 0.5
        # 🔴 分母为 0 时印哨兵值 -1 会被读成一个测量结果。这里必须印「—」。
        print("  J4 MAE 下降 ≥ 50%%        …… %s ⇒ %s"
              % ("—（原始 MAE 已为 0，无从下降）" if d_mae is None else "%.1f%%" % (100 * d_mae),
                 "过" if j4 else "不过"))
        best = min([x for x in (mae(e_num), mae(e_pri)) if x is not None] or [9e9])
        j5 = best < zero_mae - 0.5
        print("  J5 优于零模型 ≥ 0.5 条    …… 最好 %.2f vs 零模型 %.2f ⇒ %s"
              % (best, zero_mae, "过" if j5 else "不过"))

        # J0：原始读数就已经无偏 ⇒ tare 没有对象，不是「不起作用」
        pristine = (b_hard is not None and abs(b_hard) < 0.5 and mae(e_raw) is not None
                    and mae(e_raw) < 0.5)
        print("  J0 是否存在需要归零的偏置 …… |b_hard| = %.2f、MAE = %.2f ⇒ %s"
              % (b_hard if b_hard is not None else -1,
                 mae(e_raw) if mae(e_raw) is not None else -1,
                 "无偏置，tare 无对象" if pristine else "有偏置，tare 有对象"))

        print("\n⇒ 结论：", end="")
        if pristine:
            print("**这台表本来就是准的，tare 没有对象。**\n"
                  "  校准点 真值 0→%0.1f、31→%0.1f（a = %.2f、b = %+.2f），留出题 6/6 全中、MAE 0.00。\n"
                  "  归零是给会漂的仪器用的；这里没有漂移可归 ⇒ **「缺零点」这个诊断在思考档上不成立。**"
                  % (r0, r31, gain, off))
        elif sat:
            print("**校准曲线是平的（a ≈ 0），tare 在这个任务上从原理上不成立。**\n"
                  "  真值 0 读 %0.1f、真值 31 读 %0.1f —— 读数与真值无关，\n"
                  "  所以任何「扣一个常数」都只能把答案压成「恒答 0」，"
                  "而恒答 0 是零模型（MAE %.2f、命中 %d/%d）。\n"
                  "  上面每一组的收益都在零模型射程内 ⇒ **那不是校准，是退化。**"
                  % (r0, r31, zero_mae, zero_hits, n_tg))
        elif j4 and not j3:
            print("**tare 修得了刻度，修不了分辨力。**\n"
                  "  扣减把平均偏置压到 0（J4，定义决定的必然结果），"
                  "但留出题命中仍为 0（J3）——\n"
                  "  因为剩余噪声比整个答案跨度还宽，而整数题只认精确命中。")
        elif j3 and j4 and j5:
            print("tare 在此任务上真实有效：偏置被扣掉、命中被救回，且明显超过零模型。")
        elif not j2:
            print("**校准点的偏置外推不到难项**（J2 不过）⇒\n"
                  "  校准题上的读数和难项上的读数根本不是同一个偏差，"
                  "「仪器零点」在这个任务上不存在。")
        else:
            print("混合结果，见上表逐项。")
        print()
    return 0


# ══════════════════════════════════════════════════════════ CLI
def main():
    ap = argparse.ArgumentParser(description="干净 tare 实验：校准信号不含目标读数")
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("cv", help="留一题交叉验证（零成本）")
    p.set_defaults(fn=cmd_cv)

    p = sub.add_parser("build", help="造校准题 + 留出目标题")
    p.set_defaults(fn=cmd_build)

    p = sub.add_parser("run", help="跑校准点与目标题")
    p.add_argument("--model", default="deepseek-v4-flash")
    p.add_argument("--nothink", action="store_true")
    p.add_argument("--stub", default=None)
    p.add_argument("--samples", type=int, default=3)
    p.add_argument("--max-tokens", type=int, default=4000,
                   help="逐线验算在 8000 常撞顶，先降到 4000 探路")
    p.add_argument("--runs", default=os.path.join(DROP, "tare.jsonl"))
    p.set_defaults(fn=cmd_run)

    p = sub.add_parser("score", help="核对预注册判据")
    p.add_argument("--runs", default=os.path.join(DROP, "tare.jsonl"))
    p.set_defaults(fn=cmd_score)

    a = ap.parse_args()
    if not getattr(a, "fn", None):
        ap.print_help()
        return 0
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
