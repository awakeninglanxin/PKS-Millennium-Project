# -*- coding: utf-8 -*-
"""
_zero_point.py —— 把「AI 的零点」当仪器指标来测。

老师的问题：AI 是不是因为缺少「归零这个零点参照」才出幻觉？

要回答它，必须先测一个量：
    偏置 bias = 它的读数 − 真值
    · mean(bias)  = 系统误差（可去皮 tare 修正）
    · std(bias)   = 零点漂移（tare 修不了，只能闭环伺服）

仪器学的硬规矩：**只有偏置稳定（std ≈ 0）才能开环去皮。**
偏置乱跳的仪器，你把首次读数当零点扣掉，等于把噪声写进偏置里。

数据来源（都是已跑过的，不再花钱）：
    dsF.jsonl     思考档 · 8 题 · 只验 31 条线
    dsF_nt.jsonl  非思考档 · 8 题 × 3 采样 = 24 次
    dsC2_nt.jsonl 非思考档 · C 档回环 · 首轮 vs 末轮（闭环零位伺服）
"""
import json
import math
import os
import sys

DROP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hallu")

_fails = []
_nchk = [0]


def chk(cond, label, detail=""):
    """🔴 参数顺序固定 (条件, 标签, 细节)。写反会把标签印成 true。"""
    _nchk[0] += 1
    if not cond:
        _fails.append(label)
        print("  FAIL  %s   %s" % (label, detail))
    else:
        print("  ok    %s   %s" % (label, detail))


def load_items(name):
    p = os.path.join(DROP, name)
    with open(p, encoding="utf-8") as f:
        return {i["id"]: i for i in json.load(f)}


def load_runs(name):
    p = os.path.join(DROP, name)
    out = []
    with open(p, encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if ln:
                out.append(json.loads(ln))
    return out


# ══════════════════════════════════════════════════ 核心量
def bias_samples(runs, items, key="broken_count"):
    """返回 [(item_id, sample, 读数, 真值, 偏置)]，只取答得出的。"""
    rows = []
    for r in runs:
        it = items.get(r.get("id"))
        if it is None:
            continue
        gt = it.get("gt") or {}
        if gt.get(key) is None:
            continue
        a = (r.get("answer") or {}).get(key)
        if a is None:
            continue
        rows.append((r["id"], r.get("sample", 0), int(a), int(gt[key]), int(a) - int(gt[key])))
    return rows


def stats(rows, idx=4):
    """idx=4 → 统计【偏置】；idx=2 → 统计【读数】。两者必须分开印，
    混着印会得出「思考档读数全 0」这种假数（本轮踩过）。"""
    xs = [r[idx] for r in rows]
    n = len(xs)
    if n == 0:
        return None
    mu = sum(xs) / n
    var = sum((x - mu) ** 2 for x in xs) / n
    return {"n": n, "mean": mu, "sd": math.sqrt(var),
            "min": min(xs), "max": max(xs)}


def self_consistency(runs):
    """仪器自洽性：报的破线数 == 列出的编号个数？
    不自洽 ⇒ 它的读数和证据来自两套独立生成过程，等于仪表盘和传感器没接线。"""
    ok = tot = bad = 0
    for r in runs:
        a = r.get("answer") or {}
        bc, ids = a.get("broken_count"), a.get("broken_ids")
        if bc is None or ids is None:
            continue
        tot += 1
        if int(bc) == len(ids):
            ok += 1
        else:
            bad += 1
    return {"ok": ok, "bad": bad, "n": tot}


def repeatability(rows, idx_val=2):
    """同一题多次采样之间的一致性：组内标准差（仪器重复性）。"""
    groups = {}
    for it_id, smp, val, gt, b in rows:
        groups.setdefault(it_id, []).append(val)
    within = []
    for it_id, vs in groups.items():
        if len(vs) < 2:
            continue
        mu = sum(vs) / len(vs)
        within.append(math.sqrt(sum((v - mu) ** 2 for v in vs) / len(vs)))
    if not within:
        return None
    return {"k": len(within), "mean_sd": sum(within) / len(within),
            "max_sd": max(within)}


def can_tare(sd, tol=0.5):
    """开环去皮的门槛：偏置标准差必须 < tol（本例取 0.5 条线）。
    0.5 的理由：31 条线的整数答案，稳到「同一题重复测偏差不超过半条」才有意义。"""
    return sd is not None and sd < tol


# ══════════════════════════════════════════════════ 主流程
def main():
    items_line = load_items("items_line.json")
    items_main = load_items("items.json") if os.path.exists(
        os.path.join(DROP, "items.json")) else {}

    print("=" * 78)
    print("一、偏置与漂移：把 AI 当仪器测（数据全部来自已跑过的 run）")
    print("=" * 78)

    f_th = bias_samples(load_runs("dsF.jsonl"), items_line)
    f_nt = bias_samples(load_runs("dsF_nt.jsonl"), items_line)
    s_th, s_nt = stats(f_th), stats(f_nt)

    print("\n[思考档 · F 档 只验 31 条线]  n=%d" % s_th["n"])
    print("  读数范围 [%d, %d]" % (stats(f_th, 2)["min"], stats(f_th, 2)["max"]))
    print("  偏置 mean = %+.3f 条线   漂移 sd = %.3f   偏置范围 [%d, %d]"
          % (s_th["mean"], s_th["sd"], s_th["min"], s_th["max"]))

    print("\n[非思考档 · F 档]  8 题 × 3 采样 = n=%d" % s_nt["n"])
    print("  读数范围 [%d, %d]" % (stats(f_nt, 2)["min"], stats(f_nt, 2)["max"]))
    print("  偏置 mean = %+.3f 条线   漂移 sd = %.3f   偏置范围 [%d, %d]"
          % (s_nt["mean"], s_nt["sd"], s_nt["min"], s_nt["max"]))

    # 极端值占比：读数落在 0 或 31（边界）⇒ 它根本在取值域端点，不是在数
    n_edges = sum(1 for r in f_nt if r[2] in (0, 31))
    print("  读数落在端点 {0, 31} 的比例 = %d/%d = %.1f%%"
          % (n_edges, len(f_nt), 100.0 * n_edges / max(1, len(f_nt))))

    print("\n" + "=" * 78)
    print("二、判据（每条都能被变异抓住）")
    print("=" * 78)

    chk(s_th["sd"] == 0.0, "[零点] 思考档的零点居然在漂（8/8 全对应当 sd=0）",
        "sd=%.3f" % s_th["sd"])
    chk(can_tare(s_th["sd"]), "[去皮] 思考档按定义应可开环去皮", "sd=%.3f" % s_th["sd"])

    chk(s_nt["sd"] > 5.0, "[漂移] 非思考档零点不明显漂移 ⇒ 本报告前提不成立",
        "sd=%.2f 条线（%d 个样本）" % (s_nt["sd"], s_nt["n"]))
    chk(not can_tare(s_nt["sd"]), "[去皮] 🔴 判据说非思考档可开环去皮 ⇒ 判据失效",
        "sd=%.2f 远大于容差 0.5" % s_nt["sd"])

    rep = repeatability(f_nt)
    chk(rep is not None and rep["mean_sd"] > 3.0,
        "[重复性] 同题多次采样居然一致 ⇒ 那不是噪声，是稳定的错",
        "组内 sd 均值 %.2f、最大 %.2f（%d 题）"
        % ((rep["mean_sd"], rep["max_sd"], rep["k"]) if rep else (0, 0, 0)))

    chk(n_edges / max(1, len(f_nt)) > 0.4,
        "[饱和] 端点占比不够高 ⇒ 它可能真在算，不是取端值碰运气",
        "%d/%d = %.1f%%" % (n_edges, len(f_nt), 100.0 * n_edges / max(1, len(f_nt))))

    # ── 闭环：C 档每一轮回灌「现在破几条」= 零位伺服
    print("\n[闭环零位伺服 · C 档非思考] 每轮偏置是否收敛到 0")
    runs_c = load_runs("dsC2_nt.jsonl")
    items_all = dict(items_main)
    items_all.update(items_line)
    # 按轮次收集偏置（🔴 字段是 rounds: [{answer,raw,fb},...]，不是 round）
    by_round = {}
    for r in runs_c:
        it = items_all.get(r.get("id"))
        if it is None:
            continue
        gtbc = (it.get("gt") or {}).get("broken_count")
        if gtbc is None:
            continue
        for k, rd in enumerate(r.get("rounds") or []):
            a = (rd.get("answer") or {}).get("broken_count")
            if a is None:
                continue
            by_round.setdefault(k, []).append(int(a) - int(gtbc))

    if by_round:
        ks = sorted(by_round)
        for k in ks:
            st = stats([(None, 0, None, None, b) for b in by_round[k]])
            print("  第 %d 轮：n=%2d  偏置 mean=%+7.2f  sd=%6.2f"
                  % (k, st["n"], st["mean"], st["sd"]))
        b_first = by_round[ks[0]]
        b_last = by_round[ks[-1]]
        m0 = sum(abs(x) for x in b_first) / len(b_first)
        m1 = sum(abs(x) for x in b_last) / len(b_last)
        print("  平均 |偏置|：首轮 %.2f → 末轮 %.2f 条线（%.1f%% 被伺服消掉）"
              % (m0, m1, 100.0 * (1 - m1 / m0) if m0 else 0))
        chk(m1 < 0.5, "[伺服] 末轮平均|偏置|未收敛到 0 ⇒ 闭环没修好零点", "%.2f" % m1)
        chk(m0 > 3.0, "[伺服] 首轮偏置本来就小 ⇒ 修的不是零点，是本就会做", "%.2f" % m0)
        chk(m1 < m0 / 2.0, "[伺服] 末轮偏置没减半 ⇒ 回灌没起作用", "%.2f→%.2f" % (m0, m1))
    else:
        chk(False, "[伺服] 没解析出任何轮次偏置", "dsC2_nt.jsonl")

    # ── 仪器自洽性
    print("\n[自洽性] 报的破线数 == 列出的编号个数？")
    for name in ("dsF.jsonl", "dsF_nt.jsonl"):
        sc = self_consistency(load_runs(name))
        print("  %-14s 自洽 %d / %d（不自洽 %d）"
              % (name, sc["ok"], sc["n"], sc["bad"]))
        if name == "dsF_nt.jsonl":
            chk(sc["bad"] > 0, "[自洽] 非思考档居然全自洽 ⇒ 它可能在真数，不是瞎填",
                "%d 条不自洽" % sc["bad"])

    print("\n" + "=" * 78)
    print("判据：%d 条，失败 %d 条" % (_nchk[0], len(_fails)))
    print("=" * 78)
    if _fails:
        for f in _fails:
            print("  🔴 " + f)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
