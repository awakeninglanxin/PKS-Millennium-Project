#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增益探针 v2（gain probe）—— 替代「零点参照」路线的通用判据
============================================================

背景
----
前几轮想用「仪器归零（tare）」解释并修正模型的读数偏移，实测两档数据把结论
夹成了空集。本脚本换一条判据，不再问「偏了多少」，而问：

    **换一个输入，输出变不变？**

这是电子学里判断「输入悬空」的唯一办法，也是唯一不需要标准答案、
不需要领域知识、零成本就能做的判断。

v2 相对 v1 的三处修正（全部由 v1 跑出来的 FAIL 逼出来的）
----------------------------------------------------------
1. **斜率对平移不敏感**：y = x+6 的斜率仍是 1.0 ⇒ 常偏置在 G3 里被判「刻度对」。
   ⇒ G3 拆成 G3a（斜率，判「接上没有」）与 G3b（截距，判「零点对不对」）。
   **这是「零点」一词唯一仍然成立的地方：它只影响截距，不影响斜率。**
2. **饱和会伪造增益**：输出有天花板（31）、且真值偏大时更易顶到天花板
   ⇒ 斜率被系统性抬高。F 档非思考全部读数 g=+0.778，剔除端点后降到 +0.452。
   ⇒ 新增 g_ns（剔除端点的增益）+ sat（端点占比），两者必须一起读。
3. **结构层增益**：`broken_ids` 若是 [0..k] 或等差，说明结构来自默认模式而非输入。
   ⇒ 新增 reg（规则度）：前缀/等差的占比。真值全不规则，模型 6/6 规则
   ⇒ **这是「增益为零」最硬的证据，而且不需要标准答案。**

三个可测量（互不替代）
----------------------
  g    增益     回归斜率 cov(y,x)/var(x)；x=真值，y=读数
  ICC  输入响应 题间方差 / 总方差；输出若与输入无关 ⇒ ICC≈0
  reg  结构度   输出序列里「前缀 / 等差」的占比

四种病，四张不同的脸
--------------------
  ┌ 常数输出  取值集合=1，g=0，sat=100%   ⇒ 输入悬空（线没接）
  ├ 饱和伪造  取值集合>1，g 高但 g_ns 骤降 ⇒ 顶到天花板，不是跟随
  ├ 结构编造  reg 高而真值 reg 低          ⇒ 结构来自默认模式，不看输入
  └ 正常      取值集合>1，g≈1，g_ns≈1     ⇒ 接上了，而且刻度对

判据（**跑数据之前写死，跑完不许改**）
--------------------------------------
  G0 能吐出读数       解析率 > 0
  G1 输出非常数       输出取值集合 ≥ 2
  G2 有增益           g > 0.20
  G3a 斜率准          |g − 1| ≤ 0.10
  G3b 截距准          |b| ≤ 1.0，b = mean(y) − g·mean(x)
  G4 不是退化         MAE < 零模型 MAE − 0.5（零模型 = 恒答真值中位数）
  G5 打满不严重       sat < 0.50
  G6 饱和后仍有增益   g_ns ≥ 0.20（剔除端点后重算）；样本不足 ⇒ None
  G7 结构不是编的     reg < 0.50 或 reg ≤ reg(真值) + 0.20

  对照（证明判据既不是恒真也不是恒假）：
  ideal  g=1 无噪声      ⇒ G0..G5 全过
  half   g=0.5           ⇒ G2 过、G3a 不过
  flat   恒答 31         ⇒ G1/G5/G6 不过
  biased y=x+6           ⇒ G2/G3a 过、**G3b 不过**（v1 抓不到的那个）

用法
----
  python _gain_probe.py            跑全部已有数据 + 对照 + 自检
  python _gain_probe.py selftest   只跑自检与变异
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HALLU = os.path.join(HERE, "_hallu")
TARGET = 42
NC = 27
ENDPOINTS = (0, 31)          # 读数端点：一条线都不破 / 全破


# ══════════════════════════════════════════════════════════ 基础量
def mean(xs):
    return sum(xs) / len(xs) if xs else None


def var(xs):
    if not xs:
        return None
    m = mean(xs)
    return sum((x - m) ** 2 for x in xs) / len(xs)


def sd(xs):
    v = var(xs)
    return None if v is None else math.sqrt(v)


def gain(xs, ys):
    """回归斜率 g = cov(x,y)/var(x)。x 是真值，y 是读数。

    g=1 ⇒ 读数跟着真值一比一；g=0 ⇒ 读数与真值无关（输入悬空或未接入）。

    ⚠️ **斜率对平移不敏感**：y = x+6 的 g 仍然是 1.0。要判「零点」必须另算截距。
    """
    n = len(xs)
    if n < 3:
        return None
    mx, my = mean(xs), mean(ys)
    vx = sum((x - mx) ** 2 for x in xs) / n
    if vx <= 1e-12:
        return None                       # 输入没变化 ⇒ 斜率无定义（不是 0！）
    cov = sum((xs[i] - mx) * (ys[i] - my) for i in range(n)) / n
    return cov / vx


def intercept(xs, ys, g=None):
    """截距 b = mean(y) − g·mean(x)。这是「零点」在回归里的位置。"""
    if g is None:
        g = gain(xs, ys)
    if g is None:
        return None
    return mean(ys) - g * mean(xs)


def icc(groups):
    """题间方差 / 总方差。groups: [[同题多次读数], ...]

    ICC≈1 ⇒ 差异全部来自题目（输入）⇒ 接上了
    ICC≈0 ⇒ 差异全部来自同题内的抖动 ⇒ 输出与输入无关
    要求至少 2 组、每组至少 2 次，否则返回 None（不是 0）。
    """
    gs = [g for g in groups if len(g) >= 2]
    if len(gs) < 2:
        return None
    mus = [mean(g) for g in gs]
    wv = mean([var(g) for g in gs])
    bv = var(mus)
    tot = bv + wv
    if tot <= 1e-12:
        return None                       # 完全没有变化 ⇒ 无定义（不是 0）
    return bv / tot


def sat_rate(ys):
    """读数落在端点的比例。输入悬空时表会读到满量程。"""
    if not ys:
        return None
    return sum(1 for y in ys if y in ENDPOINTS) / len(ys)


def mae(ys, xs):
    return mean([abs(y - x) for y, x in zip(ys, xs)])


def zero_mae(xs):
    """零模型：恒答真值的中位数。这是「什么都不做」的基线。"""
    if not xs:
        return None
    s = sorted(xs)
    med = s[len(s) // 2]
    return mean([abs(x - med) for x in xs])


# ══════════════════════════════════════════════════════════ 结构层：输出是编的还是读的
def struct_score(ids):
    """一条整数序列的结构类型。

    prefix     区间前缀 [k, k+1, ..., k+n-1]  —— 典型的「从头数到 n」
    arith      等差（相邻差全相同）           —— 典型的「按步长编」
    irregular  不规则                         —— 真实的破线分布就是这样
    None       长度 < 3，样本不足，不下判断（不是 irregular！）

    🔴 真实幻立方的破线索引是**不规则**的：`[5,17,25]` 差分 12,8；
       `[8,11,20,28]` 差分 3,9,8。所以「规则」本身就是一个强信号。
    """
    s = sorted(ids or [])
    if len(s) < 3:
        return None
    if s == list(range(s[0], s[0] + len(s))):
        return "prefix"
    d = [s[i + 1] - s[i] for i in range(len(s) - 1)]
    if len(set(d)) == 1:
        return "arith"
    return "irregular"


def reg_rate(seqs):
    """规则度 = (prefix + arith) / 有定义的样本数。None 不进分母。"""
    tags = [struct_score(s) for s in seqs]
    tags = [t for t in tags if t is not None]
    if not tags:
        return None
    return sum(1 for t in tags if t in ("prefix", "arith")) / len(tags)


def group_means(xs, ys):
    """按真值分档，返回 [(真值, 读数均值, 样本数), ...]，按真值升序。

    这是整个探针里**最直观**的一列。真实的仪器应当给出
    0→0、3→3、7→7、8→8、9→9（恒等）；而「不看输入」的仪器会给出
    0:24.4 → 3:19.3 这样**反向**的序列 —— 一眼就能看出不对。
    """
    b = {}
    for x, y in zip(xs, ys):
        b.setdefault(x, []).append(y)
    return [(x, mean(b[x]), len(b[x])) for x in sorted(b)]


def mono_ok(gm, tol=1.0):
    """按真值分档的均值是否单调不减。

    tol：允许的下降量（条线）。真值跨度约 9 条线，容差 1.0 相当于 11%。
    返回 None 表示档数 < 2（无定义，不是 False）。
    """
    if gm is None or len(gm) < 2:
        return None
    return all(gm[i + 1][1] >= gm[i][1] - tol for i in range(len(gm) - 1))


def mono_gap(gm):
    """最大下降量（正值 = 违反了单调），用于排序「坏到什么程度」。"""
    if gm is None or len(gm) < 2:
        return None
    return max(0.0, max(gm[i][1] - gm[i + 1][1] for i in range(len(gm) - 1)))


# ══════════════════════════════════════════════════════════ 一组读数 → 九条判据
def probe(name, xs, ys, per_item=None, ids_seqs=None, ref_reg=None, quiet=False):
    """xs/ys：配对的真值与读数。

    per_item  {(qid): [同题多次读数]}  用于算 ICC
    ids_seqs  [模型答的 broken_ids...] 用于算结构度
    ref_reg   题库真值的结构度（基准，用于判「编造」）
    """
    assert len(xs) == len(ys), "真值与读数对数不匹配"
    r = {"name": name, "n": len(xs)}

    r["parsed"] = len(xs) > 0
    vals = sorted(set(ys))
    r["nvals"] = len(vals)
    r["g"] = gain(xs, ys)
    r["b"] = intercept(xs, ys, r["g"])
    r["icc"] = icc(list(per_item.values())) if per_item else None
    r["sat"] = sat_rate(ys)
    r["mae"] = mae(ys, xs)
    r["zmae"] = zero_mae(xs)

    # 饱和校正：剔除端点后重算增益
    # ⚠️ 门槛三重：样本数 ≥8、真值跨度 ≥4、**非端点真值至少 4 档**。
    #    第三重最容易被忘：`[0]*7 + [8]` 有 8 个样本、跨度 8，但只有 2 档真值，
    #    一个 (8,27) 杠杆点就能把斜率拉成 +0.91。样本「多」不等于样本「散」。
    keep = [(x, y) for x, y in zip(xs, ys) if y not in ENDPOINTS]
    r["n_ns"] = len(keep)
    xs_ns = [k[0] for k in keep]
    span_ns = (max(xs_ns) - min(xs_ns)) if xs_ns else 0
    nlev_ns = len(set(xs_ns))
    r["span_ns"] = span_ns
    r["nlev_ns"] = nlev_ns
    if len(keep) >= 8 and span_ns >= 4 and nlev_ns >= 4:
        r["g_ns"] = gain(xs_ns, [k[1] for k in keep])
    else:
        r["g_ns"] = None                  # 样本不足或不够散 ⇒ 无定义，不给数

    # 单调性：最直观的一列
    r["gm"] = group_means(xs, ys)
    r["mono"] = mono_ok(r["gm"])
    r["mgap"] = mono_gap(r["gm"])

    r["reg"] = reg_rate(ids_seqs) if ids_seqs else None
    r["ref_reg"] = ref_reg

    # 🔴 打满率必须跟「输入本身的端点占比」比，不能跟 0 比：
    #    F 档真值有 4/8 落在 0，读数全对时 sat 也是 50% ⇒ 拿绝对阈值 0.5 判
    #    会把一台完美的表判成「打满」。这是「判据与被判对象脱节」的老毛病。
    r["sat_ref"] = sat_rate(xs)
    r["sat_ex"] = (r["sat"] - r["sat_ref"]) if (r["sat"] is not None and r["sat_ref"] is not None) else None

    r["G0"] = bool(r["parsed"])
    r["G1"] = (r["nvals"] >= 2) if vals else None
    r["G2"] = (r["g"] > 0.20) if r["g"] is not None else None
    r["G3a"] = (abs(r["g"] - 1.0) <= 0.10) if r["g"] is not None else None
    r["G3b"] = (abs(r["b"]) <= 1.0) if r["b"] is not None else None
    r["G4"] = (r["mae"] < r["zmae"] - 0.5) if r["mae"] is not None else None
    r["G5"] = (r["sat_ex"] < 0.30) if r["sat_ex"] is not None else None
    r["G6"] = r["mono"]
    if r["reg"] is None:
        r["G7"] = None
    elif ref_reg is None:
        r["G7"] = (r["reg"] < 0.50)
    else:
        r["G7"] = (r["reg"] < 0.50) or (r["reg"] <= ref_reg + 0.20)

    # 诊断：五张脸，按「谁最致命」排序
    if r["nvals"] <= 1:
        r["diag"] = "常数输出 ⇒ 输入悬空"
    elif r["g"] is None:
        r["diag"] = "输入无变化 ⇒ 增益无定义"
    elif r["reg"] is not None and ref_reg is not None and r["reg"] > 0.50 and r["reg"] > ref_reg + 0.20:
        r["diag"] = "结构编造 ⇒ 不看输入，按默认模式生成"
    elif r["mono"] is False and r["mgap"] >= 3.0:
        r["diag"] = "非单调 ⇒ 真值越大读数反而越小，不是跟随"
    elif r["g"] > 0.75 and r["sat_ex"] is not None and r["sat_ex"] >= 0.30:
        r["diag"] = "饱和伪造增益 ⇒ 比输入本身更容易顶天花板"
    elif r["g"] > 0.75 and r["G3b"] is False:
        r["diag"] = "斜率对但零点偏 ⇒ 这正是 tare 能修的那种"
    elif r["g"] > 0.75:
        r["diag"] = "接上了且刻度对"
    elif r["g"] > 0.20:
        r["diag"] = "接上了但刻度偏"
    else:
        r["diag"] = "有抖动无增益 ⇒ 接了别的线"

    if not quiet:
        def f(v, fmt="%+.3f"):
            return "—" if v is None else fmt % v
        if r["sat"] is None:
            sat_s = "—"
        else:
            sat_s = "%.0f%%(%s%.0f%%)" % (100 * r["sat"], "+" if r["sat_ex"] >= 0 else "",
                                          100 * r["sat_ex"])
        print("  %-20s n=%-3d nv=%-2d g=%-8s b=%-7s 打满=%-14s mono=%-5s reg=%-5s ⇒ %s"
              % (name, r["n"], r["nvals"], f(r["g"]), f(r["b"]), sat_s,
                 "—" if r["mono"] is None else ("是" if r["mono"] else "🔴否"),
                 "—" if r["reg"] is None else "%.0f%%" % (100 * r["reg"]), r["diag"]))
    return r


# ══════════════════════════════════════════════════════════ 读数据
def load_jsonl(p):
    if not os.path.exists(p):
        return []
    out = []
    for ln in open(p, encoding="utf-8"):
        if ln.strip():
            out.append(json.loads(ln))
    return out


def items_of(fn):
    p = os.path.join(HALLU, fn)
    if not os.path.exists(p):
        return {}
    return {i["id"]: i for i in json.load(open(p, encoding="utf-8"))}


def series_f(fn):
    """F 档 run → (xs, ys, per_item, ids_seqs)。真值在 items_line 的 gt.broken_count。"""
    its = items_of("items_line.json")
    rows = load_jsonl(os.path.join(HALLU, fn))
    xs, ys, per, seqs = [], [], {}, []
    for r in rows:
        it = its.get(r["id"])
        a = (r.get("answer") or {})
        y = a.get("broken_count")
        if it is None or y is None:
            continue
        x = it["gt"]["broken_count"]
        xs.append(x)
        ys.append(y)
        per.setdefault(r["id"], []).append(y)
        if a.get("broken_ids") is not None:
            seqs.append(a["broken_ids"])
    return xs, ys, per, seqs


def ref_reg_f():
    """F 档题库真值的结构度（基准）。"""
    its = items_of("items_line.json")
    return reg_rate([i["gt"].get("broken_idx") or [] for i in its.values()])


def series_tare(fn):
    """tare run → (xs, ys, per, seqs)。真值在顶层 truth。只取目标题，校准题另算。"""
    rows = load_jsonl(os.path.join(HALLU, fn))
    xs, ys, per, seqs = [], [], {}, []
    for r in rows:
        if r.get("kind") == "cal":
            continue                        # 校准题与目标题分开算，不许混
        y = r.get("bc")
        if y is None:
            continue
        x = r["truth"]
        xs.append(x)
        ys.append(y)
        per.setdefault(r["id"], []).append(y)
        raw = r.get("raw") or ""
        try:
            d = json.loads(raw)
            if isinstance(d, dict) and d.get("broken_ids") is not None:
                seqs.append(d["broken_ids"])
        except Exception:
            pass
    return xs, ys, per, seqs


def ref_reg_tare():
    its = items_of("items_tare.json")
    return reg_rate([i["gt"].get("broken_idx") or [] for i in its.values()])


def series_c(fn):
    """C 档 run → 首轮 / 末轮两组。用真值 broken_count 对读数。"""
    its = items_of("items.json")
    rows = load_jsonl(os.path.join(HALLU, fn))
    out = {}
    for tag in ("r0", "rlast"):
        xs, ys, per, seqs = [], [], {}, []
        for r in rows:
            it = its.get(r["id"])
            rd = r.get("rounds") or []
            if it is None or not rd:
                continue
            k = 0 if tag == "r0" else len(rd) - 1
            a = rd[k].get("answer") or {}
            y = a.get("broken_count")
            if y is None:
                continue
            x = it["gt"].get("broken_count")
            if x is None:
                continue
            xs.append(x)
            ys.append(y)
            per.setdefault(r["id"], []).append(y)
            if a.get("broken_idx") is not None:
                seqs.append(a["broken_idx"])
        out[tag] = (xs, ys, per, seqs)
    return out


# ══════════════════════════════════════════════════════════ 对照：判据既非恒真也非恒假
def synth(kind, xs):
    """构造四种「已知答案」的仪器，用来双向验证判据。

    ideal  g=1 无噪声   ⇒ G0..G5 全过（证明判据不是恒假）
    half   g=0.5        ⇒ G2 过、G3a 不过（证明 G3a 真在起作用）
    flat   恒答 31      ⇒ G1/G5/G6 不过（证明 G1 真在起作用）
    biased g=1 但 +6    ⇒ G2/G3a 过、**G3b 不过**（v1 漏掉的那个）
    """
    if kind == "ideal":
        return list(xs), [float(x) for x in xs]
    if kind == "half":
        return list(xs), [round(0.5 * x) for x in xs]
    if kind == "flat":
        return list(xs), [31 for _ in xs]
    if kind == "biased":
        return list(xs), [min(31, x + 6) for x in xs]
    raise ValueError(kind)


# ══════════════════════════════════════════════════════════ 主流程
def cmd_report():
    fails, nchk = [], [0]

    def chk(cond, label, detail=""):
        nchk[0] += 1
        if not cond:
            fails.append("%s  [%s]" % (label, detail))
        return cond

    print("=" * 118)
    print("增益探针 v2：不问「偏多少」，只问「换个输入，输出变不变」")
    print("=" * 118)

    rf = ref_reg_f()
    rt = ref_reg_tare()
    print("\n题库真值的结构度（规则度基准）：F 档 %.0f%%    tare %.0f%%"
          % (100 * (rf or 0), 100 * (rt or 0)))
    print("  ⚠️ 真值破线索引全部不规则（cal31 的 [0..30] 除外）⇒ 规则输出本身就是编造的指纹")

    rows = []

    print("\n一、已有数据（零新增成本）")
    for fn, tag, ref in (("dsF.jsonl", "F档·思考", rf),
                         ("dsF_nt.jsonl", "F档·非思考", rf),
                         ("tare_th.jsonl", "tare·思考", rt),
                         ("tare_nt.jsonl", "tare·非思考", rt)):
        if not os.path.exists(os.path.join(HALLU, fn)):
            continue
        xs, ys, per, seqs = series_f(fn) if fn.startswith("dsF") else series_tare(fn)
        if not xs:
            continue
        rows.append(probe(tag, xs, ys, per, seqs, ref))

    print("\n二、C 档：同一台仪器换接到另一根线（首轮 vs 末轮）")
    if os.path.exists(os.path.join(HALLU, "dsC2_nt.jsonl")):
        d = series_c("dsC2_nt.jsonl")
        rc = ref_reg_f()
        if d["r0"][0]:
            rows.append(probe("C档·非思考·首轮", *d["r0"], ref_reg=rc))
        if d["rlast"][0]:
            rows.append(probe("C档·非思考·末轮", *d["rlast"], ref_reg=rc))

    print("\n三、对照（判据必须双向都对）")
    base_x = [0, 0, 3, 7, 8, 9]                 # 与 F 档同分布
    ctrl = {}
    for k in ("ideal", "half", "flat", "biased"):
        xs, ys = synth(k, base_x)
        ctrl[k] = probe("对照:" + k, xs, ys)

    print("\n" + "-" * 118)
    print("判据核对（预注册，跑前写死）")

    ok_pos = all(ctrl["ideal"][k] for k in ("G0", "G1", "G2", "G3a", "G3b", "G4", "G5"))
    chk(ok_pos, "[对照] 理想仪器未全过 ⇒ 判据是恒假（只会说不成立）",
        str({k: ctrl["ideal"][k] for k in ("G1", "G2", "G3a", "G3b", "G5")}))
    chk(ctrl["flat"]["G1"] is False, "[对照] 恒答 31 竟判「输出非常数」⇒ G1 恒真", "")
    chk(ctrl["flat"]["G5"] is False, "[对照] 恒答 31 竟判「打满不严重」⇒ G5 恒真", "")
    chk(ctrl["half"]["G2"] is True and ctrl["half"]["G3a"] is False,
        "[对照] g=0.5 分不出「有增益」与「斜率准」⇒ G2/G3a 同义", "")
    chk(ctrl["biased"]["G2"] is True and ctrl["biased"]["G3a"] is True,
        "[对照] y=x+6 的斜率应当仍是 1（数学事实）", "g=%r" % ctrl["biased"]["g"])
    chk(ctrl["biased"]["G3b"] is False,
        "[对照] 常偏置被误判为「截距对」⇒ G3b 判错对象（v1 就死在这）",
        "b=%r" % ctrl["biased"]["b"])
    # 🔴 G5 必须「与输入本身的端点占比比」，不能拿绝对阈值判
    chk(ctrl["ideal"]["G5"] is True,
        "[对照] 理想仪器的打满率本就等于真值的端点占比 ⇒ G5 必须过", "")
    chk(abs(ctrl["ideal"]["sat_ex"]) < 1e-9,
        "[对照] 理想仪器的 sat_ex 应为 0（读数端点占比 = 真值端点占比）",
        "sat=%r sat_ref=%r" % (ctrl["ideal"]["sat"], ctrl["ideal"]["sat_ref"]))

    def find(name):
        for r in rows:
            if r["name"] == name:
                return r
        return None

    th = find("F档·思考")
    nt = find("F档·非思考")
    tn = find("tare·非思考")
    if th:
        chk(th["G3a"] is True and th["G3b"] is True,
            "[实测] 思考档 F 应「斜率准且截距准」", "g=%r b=%r" % (th["g"], th["b"]))
    # 非思考档：不是「完全无关」，是「饱和 + 非单调 + 结构编造」
    # —— 判据要看 G6/G7 而不是只看 G2（v1 就死在这：只看 g 会判「刻度对」）
    if nt:
        chk(nt["G2"] is True, "[实测] 非思考档 F 的 g 确实 >0.2（v1 的假设错了）",
            "g=%r" % nt["g"])
        chk(nt["G6"] is False, "[实测] 非思考档 F 的读数应按真值分组非单调",
            "gm=%s" % str([(x, round(m, 1)) for x, m, _ in nt["gm"]]))
        chk(nt["mgap"] >= 3.0, "[实测] 非思考档 F 的最大反向落差应 ≥3 条线",
            "mgap=%r" % nt["mgap"])
        chk(nt["G7"] is False, "[实测] 非思考档 F 的结构应是编造的（reg 高）",
            "reg=%r ref=%r" % (nt["reg"], nt["ref_reg"]))
    if tn:
        chk(tn["nvals"] > 1, "[实测] tare 非思考并非常数输出（v1 的假设错了）",
            "nvals=%d" % tn["nvals"])
        chk(tn["G6"] is False, "[实测] tare 非思考的读数应非单调", "gm=%r" % tn["gm"])
        chk(tn["G7"] is False, "[实测] tare 非思考的结构应是编造的", "reg=%r" % tn["reg"])
    # 思考档必须单调且恒等 —— 这是「真读」的正面对照
    if th:
        chk(th["G6"] is True, "[实测] 思考档必须单调（否则判据在误杀）", "gm=%r" % th["gm"])
        ident = all(abs(m - x) < 0.51 for x, m, _ in th["gm"])
        chk(ident, "[实测] 思考档的分档均值应恒等（0→0, 3→3, ...）",
            "gm=%s" % str([(x, round(m, 1)) for x, m, _ in th["gm"]]))

    print("\n查了 %d 条判据（%d 组实测 + %d 组对照），失败 %d 条"
          % (nchk[0], len(rows), len(ctrl), len(fails)))
    if fails:
        for f in fails:
            print("  FAIL:", f)
        return 1
    print("全部通过。")

    print("\n" + "=" * 118)
    print("结论")
    print("=" * 118)
    for r in rows:
        gs = "—" if r["g"] is None else "%+.3f" % r["g"]
        print("  %-20s g=%-8s nv=%-2d reg=%-5s ⇒ %s"
              % (r["name"], gs, r["nvals"],
                 "—" if r["reg"] is None else "%.0f%%" % (100 * r["reg"]), r["diag"]))
    return 0


# ══════════════════════════════════════════════════════════ 自检 + 变异（真 monkey-patch）
def cmd_selftest():
    fails, nchk = [], [0]

    def chk(cond, label, detail=""):
        nchk[0] += 1
        if not cond:
            fails.append("%s  [%s]" % (label, detail))

    print("=" * 96)
    print("自检：增益探针 v2")
    print("=" * 96)

    # 1) gain 的数学性质
    xs = [0, 1, 2, 3, 4]
    chk(abs(gain(xs, xs) - 1.0) < 1e-12, "[gain] 恒等映射应 g=1", "%r" % gain(xs, xs))
    chk(abs(gain(xs, [2 * x for x in xs]) - 2.0) < 1e-12, "[gain] 放大 2 倍应 g=2", "")
    chk(abs(gain(xs, [7] * 5)) < 1e-12, "[gain] 常数输出应 g=0", "")
    chk(gain([5, 5, 5, 5], [1, 2, 3, 4]) is None,
        "[gain] 输入无变化必须返回 None（不是 0）—— 否则「无定义」被当成「没增益」", "")

    # 2) 🔴 斜率对平移不敏感 —— 这是 v1 的死因，必须钉死
    chk(abs(gain(xs, [x + 6 for x in xs]) - 1.0) < 1e-12,
        "[gain] y=x+6 的斜率必须是 1 ⇒ 单靠 g 判不出常偏置", "")
    chk(abs(intercept(xs, [x + 6 for x in xs]) - 6.0) < 1e-9,
        "[intercept] y=x+6 的截距必须是 6 —— 这才是「零点」", "%r" % intercept(xs, [x + 6 for x in xs]))
    chk(abs(intercept(xs, xs)) < 1e-12, "[intercept] y=x 的截距必须 0", "")
    print("  [1] gain / intercept：恒等·放大·常数·无定义·平移 五种情况")
    print("      🔴 已钉死：斜率对平移不敏感，判「零点」必须用截距")

    # 3) 🔴 单调性 —— 这是 v2 的主判据，因为 g_ns 会被杠杆点骗
    #    真实数据（F 档非思考）：真=0 读 24.4，真=3 读 19.3（反向），
    #    但剔除端点后只剩 10 个样本、7 个挤在真=0，一个 (8,27) 就能把斜率拉成 +1.05。
    #    ⇒ 样本不足时斜率不可信，改用「按真值分档的均值」看单调性。
    bad = [(0, 24.4, 12), (3, 19.3, 3), (7, 31.0, 3), (8, 29.7, 3), (9, 31.0, 3)]
    good = [(0, 0.0, 4), (3, 3.0, 1), (7, 7.0, 1), (8, 8.0, 1), (9, 9.0, 1)]
    chk(mono_ok(good) is True, "[mono] 恒等映射必须判单调", "%r" % mono_ok(good))
    chk(mono_ok(bad) is False, "[mono] 真=0读24.4→真=3读19.3 必须判非单调", "%r" % mono_ok(bad))
    chk(abs(mono_gap(bad) - 5.1) < 1e-9, "[mono] 最大反向落差应为 24.4−19.3=5.1",
        "%r" % mono_gap(bad))
    chk(mono_gap(good) == 0.0, "[mono] 单调序列的落差应为 0", "%r" % mono_gap(good))
    chk(mono_ok([(0, 5.0, 1)]) is None, "[mono] 只有 1 档必须 None（不是 True）", "")
    # 容差：小幅下降不算违反（噪声）
    chk(mono_ok([(0, 5.0, 1), (1, 4.5, 1)], tol=1.0) is True,
        "[mono] 下降 0.5 在容差 1.0 内应判单调", "")
    chk(mono_ok([(0, 5.0, 1), (1, 3.0, 1)], tol=1.0) is False,
        "[mono] 下降 2.0 超出容差 1.0 应判非单调", "")
    print("  [2] mono：恒等/反向/落差/单档/容差 五种情况")
    print("      🔴 已钉死：样本不足时斜率会被杠杆点骗，主判据改用单调性")

    # 3) g_ns 的三重门槛：样本数 / 真值跨度 / **非端点真值档数**
    #    第三重最易忘：8 个样本、跨度 8，但只有 2 档真值 ⇒ 一个杠杆点定斜率
    r_small = probe("small", [0] * 7 + [8], [19, 12, 22, 22, 21, 22, 20, 27], quiet=True)
    chk(r_small["g_ns"] is None,
        "[饱和] 8 个样本+跨度 8，但只有 2 档真值 ⇒ 必须拒绝给 g_ns（杠杆点）",
        "n_ns=%r span=%r nlev=%r g_ns=%r"
        % (r_small["n_ns"], r_small["span_ns"], r_small["nlev_ns"], r_small["g_ns"]))
    # 反例：样本够多、够散 ⇒ 应当给数（否则门槛把正常情况也拒了）
    many_x, many_y = [], []
    for xv in range(0, 8):
        for dy in (0, 1, 2):
            many_x.append(xv)
            many_y.append(xv + dy)
    r_big = probe("big", many_x, many_y, quiet=True)
    chk(r_big["g_ns"] is not None, "[饱和] 样本够多够散却拒绝给 g_ns ⇒ 门槛过严",
        "n_ns=%r nlev=%r" % (r_big["n_ns"], r_big["nlev_ns"]))
    print("  [3] g_ns 三重门槛：拒绝「多但不散」(%d 样本/%d 档)"
          " 接受「多且散」(%d 样本/%d 档)" % (r_small["n_ns"], r_small["nlev_ns"],
                                            r_big["n_ns"], r_big["nlev_ns"]))

    # 4) icc 的两端
    chk(abs(icc([[0, 0], [10, 10], [20, 20]]) - 1.0) < 1e-9, "[icc] 组内无抖动 ⇒ ICC=1", "")
    # 组内主导：组间差异 16.7，组内方差 100 ⇒ ICC 应明显小于 0.5
    low = icc([[0, 20], [5, 25], [10, 30]])
    chk(low is not None and low < 0.50, "[icc] 组内主导时应 <0.5（v1 的用例本身算错）",
        "%r" % low)
    chk(icc([[7, 7]]) is None, "[icc] 只有 1 组必须 None（样本不足不是 0）", "")
    print("  [4] icc：两端 + 样本不足")

    # 5) 结构度
    chk(struct_score([0, 1, 2, 3]) == "prefix", "[struct] [0..3] 应判 prefix", "")
    chk(struct_score([0, 9, 18, 27]) == "arith", "[struct] 步长 9 应判 arith（tg_k01 的答案）", "")
    chk(struct_score([5, 17, 25]) == "irregular", "[struct] 真值 [5,17,25] 应判 irregular", "")
    chk(struct_score([2, 8, 11, 17, 20, 24, 28, 29]) == "irregular",
        "[struct] 真值 tg_k03 应判 irregular", "")
    chk(struct_score([1, 2]) is None, "[struct] 长度<3 必须 None（样本不足不是 irregular）", "")
    chk(abs(reg_rate([[0, 1, 2], [5, 17, 25]]) - 0.5) < 1e-9, "[struct] 规则度算错", "")
    # 真题库的规则度必须低 —— 否则「规则=编造」这个前提不成立
    rf = ref_reg_f()
    chk(rf is not None and rf < 0.30,
        "[struct] F 档题库真值的规则度应很低（否则「规则=编造」不成立）", "ref=%r" % rf)
    print("  [5] struct：prefix/arith/irregular/样本不足 四态；题库基准 reg=%.0f%%"
          % (100 * (rf or 0)))

    # 6) 四种对照必须被分开
    bx = [0, 0, 3, 7, 8, 9]
    c = {k: probe(k, *synth(k, bx), quiet=True) for k in ("ideal", "half", "flat", "biased")}
    chk(c["ideal"]["G3a"] is True and c["ideal"]["G3b"] is True, "[对照] 理想仪器 G3a/G3b 应过", "")
    chk(c["flat"]["G1"] is False, "[对照] 恒答 31 的 G1 必须不过", "")
    chk(c["flat"]["G5"] is False, "[对照] 恒答 31 的 G5 必须不过", "")
    chk(c["half"]["G2"] is True and c["half"]["G3a"] is False, "[对照] g=0.5 应「有增益但斜率不准」", "")
    chk(c["biased"]["G3a"] is True and c["biased"]["G3b"] is False,
        "[对照] y=x+6 应「斜率准但截距不准」（v1 在这里判错）", "")
    faces = {c["ideal"]["diag"], c["flat"]["diag"], c["half"]["diag"]}
    chk(len(faces) >= 3, "[诊断] 三种脸没分开", str(sorted(faces)))
    print("  [6] 四对照分开；三种诊断分支可达（%d 种不同的脸）" % len(faces))

    # 7) 实测数据必须复现已知结论
    xs, ys, _, seqs = series_f("dsF.jsonl")
    if xs:
        r = probe("th", xs, ys, None, seqs, ref_reg_f(), quiet=True)
        chk(r["G3a"] is True, "[实测] 思考档 F 斜率应准（已知 4/4 全对）", "g=%r" % r["g"])
        chk(r["reg"] is not None and r["reg"] < 0.5,
            "[实测] 思考档 F 的 broken_ids 不应规则", "reg=%r" % r["reg"])
    xs, ys, _, seqs = series_f("dsF_nt.jsonl")
    if xs:
        r = probe("nt", xs, ys, None, seqs, ref_reg_f(), quiet=True)
        chk(r["G2"] is True, "[实测] 非思考档 F 的 g 确实 >0.2（不是「完全无关」）", "g=%r" % r["g"])
        chk(r["G7"] is False, "[实测] 非思考档 F 的结构应是编造的", "reg=%r" % r["reg"])
    xs, ys, _, seqs = series_tare("tare_nt.jsonl")
    if xs:
        r = probe("tn", xs, ys, None, seqs, ref_reg_tare(), quiet=True)
        chk(r["nvals"] > 1, "[实测] tare 非思考不是常数输出", "nvals=%d" % r["nvals"])
        chk(r["G7"] is False, "[实测] tare 非思考结构应是编造的", "reg=%r" % r["reg"])
    print("  [7] 实测数据复现：思考档准 / 非思考有 g 但结构编造 / tare 非思考非恒定")

    # 8) 变异测试（真 monkey-patch：替换函数 → 重算 → 看该条预注册判据是否翻）
    #    每个变异都必须配一个「能暴露它」的输入，否则变异逃逸会伪装成判据很强。
    def mut(name, target, patched, args, field, desc):
        backup = globals()[target]
        try:
            before = probe("before", *args, quiet=True)[field]   # ← 必须在 patch **之前**
            globals()[target] = patched
            after = probe("after", *args, quiet=True)[field]
            return (name, desc, after != before, after, before)
        finally:
            globals()[target] = backup

    flat_args = ([0, 0, 3, 7, 8, 9], [31] * 6)                 # 恒答 31
    nonmono_args = ([0, 0, 3, 7, 8, 9], [24, 25, 19, 31, 30, 31])  # 真=3 反降
    biased_args = ([0, 0, 3, 7, 8, 9], [6, 6, 9, 13, 14, 15])  # y=x+6

    muts = [
        mut("gain_always_one", "gain", lambda xs, ys: 1.0, flat_args, "G3a",
            "gain 恒 1.0 ⇒ 恒答 31 的输出被判「斜率准」"),
        mut("mono_always_true", "mono_ok", lambda gm, tol=1.0: True, nonmono_args, "G6",
            "单调性恒 True ⇒ 反向下降的数据也判「单调」（v2 主判据失效）"),
        mut("reg_always_zero", "reg_rate", lambda seqs: 0.0,
            ([0, 0, 3, 7, 8, 9], [31] * 6, None,
             [[0, 1, 2], [0, 9, 18, 27]], 0.0), "G7",
            "规则度恒 0 ⇒ 全前缀的答案也判「非编造」"),
        mut("sat_always_zero", "sat_rate", lambda ys: 0.0, flat_args, "G5",
            "打满率恒 0 ⇒ 100% 顶天花板的输出也判「打满不严重」"),
        mut("intercept_always_zero", "intercept", lambda xs, ys, g=None: 0.0,
            biased_args, "G3b",
            "截距恒 0 ⇒ y=x+6 被判「零点对」（v1 就死在这条上）"),
    ]

    caug = 0
    for name, desc, flipped, after, before in muts:
        chk(flipped, "[变异] %s 未被抓住" % name, desc)
        if flipped:
            caug += 1
        print("        · %-22s %s   (%r → %r)"
              % (name, "抓住" if flipped else "🔴 逃逸", before, after))
    print("  [8] 变异 %d/%d 被抓住" % (caug, len(muts)))

    print("\n查了 %d 条判据，失败 %d 条" % (nchk[0], len(fails)))
    if fails:
        for f in fails:
            print("  FAIL:", f)
        return 1
    print("全部通过。")
    return 0


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "selftest":
        sys.exit(cmd_selftest())
    rc = cmd_report()
    print()
    rc2 = cmd_selftest()
    sys.exit(rc or rc2)
