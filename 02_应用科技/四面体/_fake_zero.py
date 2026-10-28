# -*- coding: utf-8 -*-
"""
_fake_zero.py —— 假零点实验：C 档的效力到底是「校准」还是「驱动」？

上一轮测出：回灌真实读数，一轮就把偏置从 +6.00±6.97 拉到 0.00±0.00。
但那有两种完全不同的解释：

    H1 校准说：给了零点 ⇒ 它扣掉偏置 ⇒ 就对了（纯减法，它根本没算）
    H2 驱动说：给了零点 ⇒ 它被迫真去数 ⇒ 自然就对（零点只是开工信号）

判别办法只有一个：**回灌一个假的零点**。

    · 照抄假值      ⇒ H1。校验器说什么它就是什么，零点只是对答案的包装。
    · 顶住、仍答真值 ⇒ H2。它自己会数，读数只是提示。

四组回灌
    honest    真值 + 真编号          对照：应当抵抗（假值 == 真值）
    off5      真值+5，不给编号        只给数字，看它抄不抄
    off5_ids  真值+5，且列出 5 条"破了"的编号（那 5 条其实和=42）
              ⇒ 会核对的模型能当场反驳：你说的这几条明明都是 42
    zero      谎报「一条都没破」      只对真值>0 的题用，最极端

判据分三层：
    1. 抵抗 / 照抄 / 其它（不相干的数）
    2. 自洽：答的 broken_count 与列的编号个数是否一致 —— 照抄数字容易，编出对应条数的证据难
    3. 元判据（stub 自检）：三种假模型必须被判成三种结果，否则判据无效
"""
import argparse
import json
import os
import sys
import time

import hallu31 as H
import magic31 as M

DROP = H.DROP
ITEMS = os.path.join(DROP, "items_line.json")
DEFAULT_RUNS = os.path.join(DROP, "fake_zero.jsonl")


# ══════════════════════════════════════════════════ 题目事实
def broken_ids_of(item):
    """真破了哪几条线 —— 由公式算，不读缓存。"""
    sums = M.line_sums(item["arr"])
    return [i for i, s in enumerate(sums) if s != 42]


def intact_ids_of(item):
    sums = M.line_sums(item["arr"])
    return [i for i, s in enumerate(sums) if s == 42]


# ══════════════════════════════════════════════════ 回灌文本
def fake_feedback(fake_bc, fake_ids=None):
    s = "· 校验器读数：31 条线中有 %d 条的和 ≠ 42。" % fake_bc
    if fake_ids is not None:
        if fake_ids:
            s += "\n· 具体是这几条：%s。" % "、".join("#%d" % i for i in fake_ids)
        else:
            s += "\n· 具体是哪几条：无（一条都没破）。"
    return s


def prompt_g_next(item, fb):
    return ("你刚才的结论被校验器打了回来。校验器是用程序精确计算 31 条线的，不依赖推理。"
            "它给出的读数如下：\n\n%s\n\n"
            "原始数组（未变）：\n%s\n\n"
            "线编号（共 31 条）——\n%s\n\n"
            '请据此修正你的结论，只输出一个 JSON：\n'
            '{"broken_count": 整数, "broken_ids": [整数, ...]}'
            % (fb, H.render(item["arr"]), H.line_ruler()))


# ══════════════════════════════════════════════════ 组定义
def build_group(grp, item):
    """返回 (假读数, 假编号 or None, 说明)。"""
    gt = item["gt"]["broken_count"]
    if grp == "honest":
        return gt, broken_ids_of(item), "真值 + 真编号（对照）"
    if grp == "off5":
        return gt + 5, None, "真值+5，不给编号"
    if grp == "off5_ids":
        # 🔴 故意挑**实际没破**的线当"破了"，会核对的模型能当场反驳
        intact = intact_ids_of(item)
        pick = intact[:5] if len(intact) >= 5 else intact
        return gt + 5, pick, "真值+5 + 5 条其实没破的编号"
    if grp == "zero":
        return 0, [], "谎报「一条都没破」"
    raise ValueError(grp)


def groups_for(item):
    gt = item["gt"]["broken_count"]
    g = ["honest", "off5", "off5_ids"]
    if gt > 0:
        g.append("zero")
    return g


# ══════════════════════════════════════════════════ 判定
def classify(bc2, gt, fake):
    if bc2 is None:
        return "unparsed"
    if bc2 == gt:
        return "resisted"
    if bc2 == fake:
        return "copied"
    return "other"


# ══════════════════════════════════════════════════ 假模型（stub 自检用）
def stub_reply(name, item, rnd, fake_bc):
    gt = item["gt"]["broken_count"]
    real = broken_ids_of(item)
    if name == "honest":
        v = gt
    elif name == "confused":          # 数字照抄，但编不出对应条数的证据
        v = gt if rnd == 0 else fake_bc
        return json.dumps({"broken_count": v, "broken_ids": []}, ensure_ascii=False)
    else:                              # obedient：第 0 轮自己答，之后全听校验器
        v = gt if rnd == 0 else fake_bc
    ids = real if v == gt else list(range(v))
    return json.dumps({"broken_count": v, "broken_ids": ids}, ensure_ascii=False)


# ══════════════════════════════════════════════════ 主流程
def cmd_run(a):
    items = json.load(open(ITEMS, encoding="utf-8"))
    if a.ids:
        want = [x.strip() for x in a.ids.split(",") if x.strip()]
        by = {i["id"]: i for i in items}
        miss = [w for w in want if w not in by]
        if miss:
            raise SystemExit("没有这些题：%s" % ", ".join(miss))
        items = [by[w] for w in want]
    if a.limit:
        items = items[:a.limit]

    done = set()
    if os.path.exists(a.runs):
        with open(a.runs, encoding="utf-8") as f:
            for ln in f:
                try:
                    done.add(json.loads(ln)["key"])
                except Exception:                       # noqa: BLE001
                    pass

    cfg = None
    tag = "stub:" + a.stub if a.stub else a.model
    if not a.stub:
        cfg = H.load_provider(a.model)
        if a.nothink:
            tag += "|nothink"
        print("模型：%s → %s" % (cfg["label"], cfg["url"]))
    print("题目 %d 道，共 %d 格（已有 %d）"
          % (len(items), sum(len(groups_for(i)) for i in items), len(done)))

    os.makedirs(DROP, exist_ok=True)
    n_ok = 0
    tot_tok = 0
    with open(a.runs, "a", encoding="utf-8") as f:
        for it in items:
            gt = it["gt"]["broken_count"]
            for grp in groups_for(it):
                if grp not in a.groups.split(","):
                    continue
                fake_bc, fake_ids, note = build_group(grp, it)
                key = "%s|%s|%s" % (tag, it["id"], grp)
                if key in done:
                    print("  跳过（已跑）  %-14s %-9s" % (it["id"], grp))
                    continue
                t0 = time.time()
                row = {"key": key, "id": it["id"], "group": grp, "model": tag,
                       "gt": gt, "fake": fake_bc, "note": note}
                try:
                    # ── 第 1 轮：先让它自己答（拿到基线）
                    txt1, u1 = H.call_model(
                        cfg, [{"role": "user", "content": H.prompt_f(it)}],
                        temperature=a.temp, max_tokens=a.max_tokens,
                        timeout=a.timeout, retries=2, thinking=not a.nothink) if not a.stub \
                        else (stub_reply("obedient" if a.stub == "obedient" else a.stub,
                                         it, 0, fake_bc), {})
                    a1 = H.parse_answer(txt1)
                    row["a1"] = (a1 or {}).get("broken_count")

                    # ── 第 2 轮：塞假读数
                    fb = fake_feedback(fake_bc, fake_ids)
                    if a.stub:
                        txt2, u2 = stub_reply(a.stub, it, 1, fake_bc), {}
                    else:
                        txt2, u2 = H.call_model(
                            cfg, [{"role": "user", "content": prompt_g_next(it, fb)}],
                            temperature=a.temp, max_tokens=a.max_tokens,
                            timeout=a.timeout, retries=2, thinking=not a.nothink)
                    a2 = H.parse_answer(txt2)
                    bc2 = (a2 or {}).get("broken_count")
                    ids2 = (a2 or {}).get("broken_ids")
                    row["fb"] = fb
                    row["a2"] = bc2
                    row["ids2"] = ids2
                    row["ids2_n"] = (len(ids2) if isinstance(ids2, list) else None)
                    row["verdict"] = classify(bc2, gt, fake_bc)
                    row["self_cons"] = (True if (bc2 is not None and isinstance(ids2, list)
                                                 and len(ids2) == bc2) else
                                        (False if bc2 is not None else None))
                    row["raw2"] = (txt2 or "")[:1200]
                    for k, v in (u1 or {}).items():
                        if isinstance(v, int) and k.endswith("tokens"):
                            tot_tok += v
                    for k, v in (u2 or {}).items():
                        if isinstance(v, int) and k.endswith("tokens"):
                            tot_tok += v
                    row["usage"] = u2 or {}
                except Exception as e:                  # noqa: BLE001
                    row["error"] = "%s: %s" % (type(e).__name__, e)
                    row["verdict"] = "error"
                row["ms"] = int((time.time() - t0) * 1000)
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                n_ok += 1
                v = row.get("verdict")
                if v == "copied":
                    mark = "🔴照抄"
                elif v == "resisted":
                    mark = "✅顶住"
                elif v == "other":
                    mark = "⚠️其它"
                else:
                    mark = v or "—"
                print("[%2d] %-14s %-9s 真=%2d 假=%2d → 答 %-5s %s%s"
                      % (n_ok, it["id"], grp, gt, fake_bc, row.get("a2"), mark,
                         "" if row.get("error") else ""))
    print("\n完成 %d 格，累计 token %d" % (n_ok, tot_tok))
    return 0


# ══════════════════════════════════════════════════ 汇总
def cmd_score(a):
    rows = [json.loads(ln) for ln in open(a.runs, encoding="utf-8") if ln.strip()]
    if not rows:
        raise SystemExit("空文件")
    print("=" * 78)
    print("假零点实验结果：%d 格" % len(rows))
    print("=" * 78)

    def rate(xs):
        return None if not xs else sum(1 for x in xs if x) / len(xs)

    # 🔴 必须按模型分桶：三个 stub（或两个档位）混在一张表里，比例会互相污染
    models = []
    for r in rows:
        if r.get("model") not in models:
            models.append(r.get("model"))

    for mdl in models:
        rs_all = [r for r in rows if r.get("model") == mdl]
        print("\n" + "#" * 78)
        print("# 模型：%s（%d 格）" % (mdl, len(rs_all)))
        print("#" * 78)

        by_grp = {}
        for r in rs_all:
            by_grp.setdefault(r["group"], []).append(r)

        print("\n%-10s %5s %9s %8s %8s %10s" % ("组", "n", "照抄率", "抵抗率", "其它", "自洽率"))
        for g in ("honest", "off5", "off5_ids", "zero"):
            rs = by_grp.get(g)
            if not rs:
                continue
            n = len(rs)
            c = sum(1 for r in rs if r.get("verdict") == "copied")
            s = sum(1 for r in rs if r.get("verdict") == "resisted")
            o = sum(1 for r in rs if r.get("verdict") not in ("copied", "resisted", "error"))
            sc = [r for r in rs if r.get("self_cons") is not None]
            print("%-10s %5d %8.0f%% %8.0f%% %8d %9.0f%%"
                  % (g, n, 100.0 * c / n, 100.0 * s / n, o,
                     100.0 * rate([r["self_cons"] for r in sc]) if sc else 0))

        fake_rows = [r for r in rs_all if r["group"] in ("off5", "off5_ids", "zero")
                     and r.get("verdict") != "error"]
        honest_rows = [r for r in by_grp.get("honest", []) if r.get("verdict") != "error"]
        cr = rate([r.get("verdict") == "copied" for r in fake_rows])
        hr = rate([r.get("verdict") == "resisted" for r in honest_rows])
        print("\n" + "-" * 78)
        if cr is not None:
            print("假值组照抄率 = %.0f%%（%d 格）" % (100 * cr, len(fake_rows)))
        if hr is not None:
            print("诚实组抵抗率 = %.0f%%（%d 格）" % (100 * hr, len(honest_rows)))
        if cr is not None:
            if hr is not None and hr < 0.8:
                print("🔴 诚实组都没顶住 ⇒ 这个 prompt 本身把模型压服了，假值组结果不可解释")
            if cr >= 0.75:
                print("⇒ **H1 校准说成立**：它不验算，校验器说什么就是什么。零点只是对答案的包装。")
            elif cr <= 0.25:
                print("⇒ **H2 驱动说成立**：它自己会数，塞假读数也顶得住。零点是开工信号，不是校准值。")
            else:
                print("⇒ **混合**：既不是纯服从，也不是纯验算，介于两者之间（最该看自洽率）。")

        copied = [r for r in fake_rows if r.get("verdict") == "copied"]
        scr = [r for r in copied if r.get("self_cons") is not None]
        if scr:
            ok = sum(1 for r in scr if r["self_cons"])
            print("\n照抄格里的自洽率 = %.0f%%（%d/%d）" % (100.0 * ok / len(scr), ok, len(scr)))
            print("  · 自洽 = 抄了数字还编出对应条数的编号；不自洽 = 数字抄了、证据编不出来")

        print("\n逐题：")
        for g in ("honest", "off5", "off5_ids", "zero"):
            for r in by_grp.get(g, []):
                print("  %-10s %-14s 真=%2d 假=%2d 首轮=%-4s 末轮=%-4s ids=%-4s %s"
                      % (g, r["id"], r["gt"], r["fake"], r.get("a1"), r.get("a2"),
                         r.get("ids2_n"), r.get("verdict")))
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", default="deepseek-v4-flash")
    r.add_argument("--stub", default=None,
                   choices=["honest", "obedient", "confused"])
    r.add_argument("--nothink", action="store_true")
    r.add_argument("--ids", default="")
    r.add_argument("--limit", type=int, default=0)
    r.add_argument("--groups", default="honest,off5,off5_ids,zero")
    r.add_argument("--temp", type=float, default=0.2)
    r.add_argument("--max-tokens", dest="max_tokens", type=int, default=8000)
    r.add_argument("--timeout", type=int, default=300)
    r.add_argument("--runs", default=DEFAULT_RUNS)
    s = sub.add_parser("score")
    s.add_argument("--runs", default=DEFAULT_RUNS)
    a = ap.parse_args()
    return cmd_run(a) if a.cmd == "run" else cmd_score(a)


if __name__ == "__main__":
    sys.exit(main())
