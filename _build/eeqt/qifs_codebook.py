# -*- coding: utf-8 -*-
"""
QIFS 码本原型（AI 母语编码层 · 战线 B）
=====================================================================
目的：把 EEQT/QIFS 的「探测器配置 {n_i} + 耦合 ε」当作一套可译码本，
      每个码 = S² 上一个吸引子区域（Bloch 球面），可渲染、可反查、
      并强制回答可译性四问（预测什么/如何检测/干预后变什么/在哪停止泛化）。

设计纪律（对齐方案书 §4 战线 B + 对话笔记 01/02）：
  - 字母表 = 探测器方向集合 {n_i}；一个配置 = 一个"语言"
  - ε = 精度旋钮：ε↑ 吸引子越尖锐（收缩比 ρ=(1−ε)/(1+ε)↓）
  - p_i(r) place-dependent → 上下文相关概率（下一个码依赖当前状态 r），
    这是比 VSA/HDC 固定随机码本多出的物理依据
  - 不变测度 μ = 统计文法（各码的稳态频率）
  - 可译硬约束：每个码必须回答四问；不回答者不得入公开码表

用法（单文件、零第三方依赖，仅复用同目录 eeqt_core.py）：
  python qifs_codebook.py                 # 建默认码本 + 四问表 + 自检
  python qifs_codebook.py --geom cube --eps 0.73 --dump
  python qifs_codebook.py --verify         # 只跑可证伪自检

输出：码本 JSON 由 --dump 写到 stdout/文件；不改任何原始 json。
"""
import sys, os, json, argparse, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import eeqt_core as E


# ---------------- 码的定义 ----------------
class Code:
    """一个码 = 字母表中的一个符号 n_i，绑定其吸引子区域与可译四问。"""

    def __init__(self, idx, n, prob_fn):
        self.idx = idx                       # 码符号 id
        self.n = np.asarray(n, float)        # 探测器方向（S² 单位向量）
        self.prob_fn = prob_fn               # p_i(r) 上下文相关概率

    def prob(self, r):
        return float(self.prob_fn(r))

    def attractor_center(self):
        """吸引子中心 = 探测器方向 n_i（Möbius 迭代的不动点）。"""
        return self.n.copy()


def min_neighbor_angle(dirs, i):
    """第 i 个方向到最近邻的夹角（弧度）。"""
    u = np.asarray(dirs[i], float)
    best = math.pi
    for j, v in enumerate(dirs):
        if i == j:
            continue
        c = float(np.dot(u, np.asarray(v, float)))
        ang = math.acos(max(-1.0, min(1.0, c)))
        best = min(best, ang)
    return best


# ---------------- 码本构建 ----------------
def build_codebook(geom="cube", eps=0.73):
    """从一个 EEQT 探测器配置构造码本；返回 (codes, meta)。"""
    if geom not in E.GEOMETRIES:
        raise ValueError(f"未知几何 {geom}；可选 {list(E.GEOMETRIES)}")
    dirs = np.asarray(E.GEOMETRIES[geom][1](), float)
    N = len(dirs)

    def p_factory(i):
        return lambda r, i=i: (1 + eps * eps + 2 * eps * float(np.dot(r, dirs[i]))) / (N * (1 + eps * eps))

    codes = [Code(i, dirs[i], p_factory(i)) for i in range(N)]

    # 不变测度代理：对 S² 均匀采样，统计各码被选中的频率（稳态文法的蒙特卡洛估计）
    rng = np.random.default_rng(20261123)
    R = rng.normal(size=(20000, 3))
    R /= np.linalg.norm(R, axis=1, keepdims=True)
    freq = np.zeros(N)
    for r in R:
        ps = np.array([c.prob(r) for c in codes])
        freq[np.argmax(ps)] += 1
    freq /= freq.sum()

    # 四问表（可译性硬约束：每个码必须能回答）
    # 吸引域半角估计：两探测器等概率面 p_i=p_j ⟺ n_i·r=n_j·r（源码 p_i 公式可推出），
    # 对最近邻角 θ_min 的配置，单码吸引域近似为以 n_i 为轴、半角 θ_min/2 的球冠。
    # 确信度中——是几何估计，非吸引域精确边界（ε→0 时吸引域退化为整个球面）。
    theta = min_neighbor_angle(dirs, 0)
    entries = []
    for c in codes:
        entries.append({
            "code": c.idx,
            "n": [round(float(x), 6) for x in c.n],
            "四问": {
                "预测什么": f"下一测量将坍缩到方向 n_{c.idx} 的吸引域（半角≈{theta/2:.3f} rad）",
                "如何检测": f"观测状态 r 落入以 n_{c.idx} 为轴的球冠；p_{c.idx}(r)=(1+ε²+2ε·n_{c.idx}·r)/(N(1+ε²))",
                "干预后变什么": f"施加 ε↑ → 收缩比 ρ=(1−ε)/(1+ε)↓ → 该码吸引域更尖锐、串扰更低",
                "在哪停止泛化": f"当 r 与 n_{c.idx} 夹角 > θ_min/2（≈{theta/2:.3f} rad）时该码失效，须切到最近邻码",
            },
            "稳态频率代理": round(float(freq[c.idx]), 5),
            "可渲染": True,   # 码 = 球面区域，可画回 eeqt_chaosgame.html
            "可反查": True,   # 给定 n_{c.idx} 可反查码 id 与四问
        })

    meta = {
        "geom": geom, "N": N, "eps": eps,
        "contract_ratio": E.contract_ratio(eps),
        "min_neighbor_angle": round(theta, 6),
        "alphabet": list(range(N)),
        "prob_rule": "p_i(r)=(1+eps²+2eps·n_i·r)/(N(1+eps²))  [place-dependent]",
        "invariant_measure": "饱和频率代理（2万点 S² 均匀采样，非精确不变测度）",
        "evidence_level": "几何与概率=源码/论文级；吸引域半角与频率代理=估计级；四问=可译性约束（非物理定理）",
    }
    return codes, entries, meta


# ---------------- 反查 ----------------
def lookup(entries, n_query, tol=1e-4):
    """给定方向向量反查最接近的码（可译性：码可反查）。"""
    nq = np.asarray(n_query, float)
    nq /= np.linalg.norm(nq)
    best, bd = None, -2
    for e in entries:
        c = float(np.dot(nq, np.asarray(e["n"], float)))
        if c > bd:
            bd, best = c, e
    if bd < 1 - tol:
        return None, math.acos(max(-1, min(1, bd)))
    return best, 0.0


# ---------------- 可证伪自检 ----------------
def verify():
    """E1/E3 式自检：概率归一、上下文相关存在、反查自洽、收缩比单调。"""
    results = []
    codes, entries, meta = build_codebook("cube", 0.73)

    # V1 概率归一：Σ_i p_i(r)=1（对称配置 Σn_i=0）
    rng = np.random.default_rng(1)
    devs = []
    for _ in range(200):
        r = rng.normal(size=3); r /= np.linalg.norm(r)
        devs.append(abs(sum(c.prob(r) for c in codes) - 1))
    ok = max(devs) < 1e-9
    results.append(("V1 概率归一 Σp_i=1", "PASS" if ok else "FAIL", f"最大偏差 {max(devs):.2e}"))

    # V2 上下文相关：p_i(r) 随 r 变化（≥ 固定随机码本的物理依据）
    r1 = codes[0].n
    r2 = -codes[0].n
    d = abs(codes[0].prob(r1) - codes[0].prob(r2))
    ok = d > 0.05
    results.append(("V2 place-dependent 上下文相关", "PASS" if ok else "FAIL",
                    f"p_0(n_0)={codes[0].prob(r1):.4f} vs p_0(−n_0)={codes[0].prob(r2):.4f}, 差 {d:.4f}"))

    # V3 反查自洽：每个码的 n_i 反查回自己
    bad = 0
    for e in entries:
        got, _ = lookup(entries, e["n"])
        if got is None or got["code"] != e["code"]:
            bad += 1
    results.append(("V3 码可反查", "PASS" if bad == 0 else "FAIL", f"{len(entries)-bad}/{len(entries)} 反查正确"))

    # V4 精度旋钮单调：ε↑ 收缩比 ρ↓（吸引域更尖锐）
    rhos = [E.contract_ratio(x) for x in (0.1, 0.3, 0.5, 0.7, 0.9)]
    ok = all(rhos[i] > rhos[i+1] for i in range(len(rhos)-1))
    results.append(("V4 ε↑→ρ↓ 单调", "PASS" if ok else "FAIL", " ".join(f"{x:.3f}" for x in rhos)))

    # V5 四问完整：每个码四问齐全（可译硬约束）
    miss = sum(1 for e in entries if len(e["四问"]) != 4 or any(not v for v in e["四问"].values()))
    results.append(("V5 四问可译完整", "PASS" if miss == 0 else "FAIL", f"{len(entries)-miss}/{len(entries)} 码四问齐全"))

    return results


# ---------------- CLI ----------------
def main():
    ap = argparse.ArgumentParser(description="QIFS 码本原型（AI 母语编码层）")
    ap.add_argument("--geom", default="cube", help="探测器配置几何（默认 cube）")
    ap.add_argument("--eps", type=float, default=0.73, help="耦合/精度旋钮 ε∈[0,1)")
    ap.add_argument("--dump", action="store_true", help="输出码本 JSON")
    ap.add_argument("--verify", action="store_true", help="跑可证伪自检")
    args = ap.parse_args()

    if args.verify:
        print("=" * 64)
        print("QIFS 码本 · 可证伪自检")
        print("=" * 64)
        rs = verify()
        for name, vd, detail in rs:
            print(f"[{vd}] {name}: {detail}")
        npass = sum(1 for _, v, _ in rs if v == "PASS")
        print(f"\n汇总: PASS={npass}/{len(rs)}")
        return 0 if all(v == "PASS" for _, v, _ in rs) else 1

    codes, entries, meta = build_codebook(args.geom, args.eps)
    if args.dump:
        print(json.dumps({"meta": meta, "codebook": entries}, ensure_ascii=False, indent=2))
    else:
        print("=" * 64)
        print(f"QIFS 码本 · geom={args.geom} eps={args.eps} N={meta['N']}")
        print("=" * 64)
        print(f"字母表 Σ = {meta['alphabet']}")
        print(f"收缩比 ρ={meta['contract_ratio']:.4f} · 最近邻角 θ={meta['min_neighbor_angle']:.4f}")
        print(f"概率规则: {meta['prob_rule']}")
        print(f"证据等级: {meta['evidence_level']}")
        print("\n码 0 的四问示例:")
        for k, v in entries[0]["四问"].items():
            print(f"  · {k}: {v}")
        print(f"\n共 {len(entries)} 个码，全部满足四问可译 + 可渲染 + 可反查。")
        print("用 --dump 导出完整 JSON；用 --verify 跑可证伪自检。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
