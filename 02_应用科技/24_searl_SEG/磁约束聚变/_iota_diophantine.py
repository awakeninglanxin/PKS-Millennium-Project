# -*- coding: utf-8 -*-
"""
真实装置的 ι 剖面 · 丢番图（有理面）分析
=========================================

为什么写它
----------
`07_SEG_Anu_仿星器_关联地图.md` 的桥 A 说：SEG 的 gcd(定子,滚筒)=1 与仿星器的
"ι 避开低阶有理数"是同一条数学。但此前只能用玩具场演示。

2026-10-08 归档到 Zenodo 8344200 后，**第一次拿到了真实装置的 VMEC 平衡文件**
（`_归档下载/zenodo/8344200_Zenodo_repo/Zenodo_repo/configs/wout_*.nc`），
于是桥 A 可以直接在**真实装置数据**上算。

做什么
------
读 VMEC `wout_*.nc` 的 `iotas`（旋转变换 ι 剖面），
扫描 ι(s) 在半径方向**跨过哪些低阶有理数 m/n**，并给出：
  - 该有理面的归一化半径 s
  - 分母 n（＝共振阶数，n 越小越危险）
  - 局部剪切 dι/ds（剪切大 ⇒ 磁岛宽度 ~ 1/√(n·dι/ds) 被压窄）

物理背景
--------
- 有理面 ι = m/n：磁力线绕 n 圈环向后闭合 ⇒ 与线圈误差场共振 ⇒ **撕出磁岛**。
- 有理面上还会出现 J ~ 1/x 型奇异平行电流（物理上不成立）。
- 故工程设计原则是：**让 ι 剖面避开低阶有理数，或让剪切足够大**。
- 数学上等价于丢番图条件 |ι − m/n| > C/n^μ（KAM 型）。

用法
----
    python _iota_diophantine.py
    python _iota_diophantine.py --maxden 16
"""
import argparse
import os
from fractions import Fraction
from math import gcd

import numpy as np

try:
    from scipy.io import netcdf_file
except ImportError:      # pragma: no cover
    netcdf_file = None

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, "_归档下载", "zenodo", "8344200_Zenodo_repo",
                   "Zenodo_repo", "configs")

DEVICES = [
    ("wout_HSX.nc", "HSX（Helically Symmetric Experiment，威斯康星大学·真实运行装置）"),
    ("wout_precise_QA.nc", "precise QA（准轴对称优化构型）"),
    ("wout_precise_QH.nc", "precise QH（准螺旋对称优化构型）"),
]


def read_iota(path):
    """返回 (s, iota)，s 为归一化环向磁通（0=轴心，1=边界）。

    ⚠️ 坑（2026-10-08 踩过，会毁掉整个分析）：
    VMEC 的 `iotas`（半网格）**第一个元素是轴心占位值 0.0，不是真实 ι**。
    若不去掉，ι 会被误读成"从 0 爬到 1.05"，于是所有有理面都被算到 s≈0.0005、
    剪切算出 1059 这种荒谬值。**优先用 `iotaf`（全网格，干净）**，
    没有时才回退 `iotas` 并丢弃首元素。
    """
    with netcdf_file(path, "r", mmap=False) as d:
        if "iotaf" in d.variables:
            raw = np.asarray(d.variables["iotaf"].data, dtype=float)
            tag = "iotaf（全网格）"
        else:
            raw = np.asarray(d.variables["iotas"].data, dtype=float)
            raw = raw[1:]                    # 丢掉轴心占位 0
            tag = "iotas（半网格，已去首点）"
    # ⚠️ 坑2：有的 wout 轴心处是 NaN（如 precise_QA 的 iotaf[0]），
    #    不滤掉会让后续 floor() 直接抛 ValueError。
    good = np.isfinite(raw)
    if not good.all():
        tag += f"，已滤掉 {int((~good).sum())} 个非有限值"
    io = raw[good]
    ns = len(io)
    s = np.linspace(0.0, 1.0, ns)
    return s, io, tag


def rational_crossings(s, iota, maxden=12):
    """找出 ι(s) 跨过的所有 m/n（1 ≤ n ≤ maxden，m/n 在值域内）。"""
    lo, hi = min(iota.min(), iota.max()), max(iota.min(), iota.max())
    hits = []
    for n in range(1, maxden + 1):
        mlo = int(np.floor(lo * n)) - 1
        mhi = int(np.ceil(hi * n)) + 1
        for m in range(mlo, mhi + 1):
            if gcd(abs(m), n) != 1:
                continue          # 只要既约分数：2/2 与 1/1 是同一个面，别重复计
            q = m / n
            if not (lo < q < hi):
                continue
            # 找 ι − q 的变号点（线性插值定位）
            diff = iota - q
            sign_change = np.where(np.sign(diff[:-1]) * np.sign(diff[1:]) < 0)[0]
            for i in sign_change:
                f = diff[i] / (diff[i] - diff[i + 1])
                s_hit = s[i] + f * (s[i + 1] - s[i])
                # 局部剪切
                if 0 < i < len(s) - 2:
                    shear = (iota[i + 1] - iota[i - 1]) / (s[i + 1] - s[i - 1])
                else:
                    shear = (iota[1] - iota[0]) / (s[1] - s[0])
                hits.append(dict(m=m, n=n, q=q, s=s_hit, shear=shear))
    hits.sort(key=lambda h: (h["n"], h["s"]))
    return hits


def diophantine_quality(iota, maxden=12):
    """
    每个半径格点到"最近的有理数 m/n（n ≤ maxden）"的距离，
    取全剖面最小值 —— 越小说明越贴近共振。
    返回 (最小距离, 出现位置 s, 那个有理数)
    """
    cands = sorted({Fraction(m, n).limit_denominator(maxden)
                    for n in range(1, maxden + 1)
                    for m in range(-40, 41)})
    cands = np.array([float(c) for c in cands])
    best = (np.inf, None, None)
    for i, val in enumerate(iota):
        d = np.abs(cands - val).min()
        if d < best[0]:
            j = int(np.abs(cands - val).argmin())
            best = (d, i / max(len(iota) - 1, 1), cands[j])
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--maxden", type=int, default=12, help="考虑到的最大分母（默认 12）")
    args = ap.parse_args()

    if netcdf_file is None:
        raise SystemExit("需要 scipy（pip install scipy）来读 NetCDF")

    print("=" * 78)
    print("真实装置 ι 剖面的有理面（磁岛风险点）扫描   分母上限 n ≤ %d" % args.maxden)
    print("=" * 78)

    for fn, human in DEVICES:
        p = os.path.join(CFG, fn)
        if not os.path.exists(p):
            print(f"\n[缺文件] {fn}  —— 需先下载 Zenodo 8344200 并解压")
            continue
        s, io, tag = read_iota(p)
        print(f"\n【{human}】  {fn}   [{tag}]")
        print(f"  ι 剖面：轴心 {io[0]:.4f}  →  边界 {io[-1]:.4f}"
              f"   跨度 {io[-1]-io[0]:+.4f}   格点 {len(io)}")
        hits = rational_crossings(s, io, maxden=args.maxden)
        low = [h for h in hits if h["n"] <= 6]
        print(f"  跨过有理面共 {len(hits)} 个（n ≤ {args.maxden}）；"
              f"其中 **低阶（n ≤ 6）{len(low)} 个**：")
        for h in low:
            print(f"     ι = {h['m']}/{h['n']} = {h['q']:.4f}"
                  f"   @ s = {h['s']:.4f}"
                  f"   剪切 dι/ds = {h['shear']:+.4f}")
        if not low:
            print("     （**无 n ≤ 6 的低阶有理面 —— 设计上已避开**）")
        d, s_at, frac = diophantine_quality(io, maxden=args.maxden)
        print(f"  丢番图距离：全剖面上离最近有理数的最小间距 = {d:.2e}"
              f"  @ s ≈ {s_at:.3f}（最近的数 ≈ {frac:.6f}）")

    print("\n" + "=" * 78)
    print("判读要点")
    print("-" * 78)
    print("1. **分母 n 越小越危险**：n=1、2 的有理面对应最低阶共振，磁岛最宽。")
    print("   ⇒ 实测三个构型**都没有 n ≤ 6 的有理面**，这不是巧合，是设计目标。")
    print("2. **三条不同的避开策略**（实测归纳）：")
    print("   - HSX：ι ≈ 1.035→1.099，**整条剖面抬到 1 以上**，绕开 1/1；跨度 0.064 有剪切；")
    print("   - precise QA：ι ≈ 0.423→0.416，**挤在 5/12 附近但只跨 2 个高阶面**；")
    print("   - precise QH：ι ≈ −1.2416→−1.2450，**跨度仅 0.0034**，n ≤ 20 一个有理面都不跨，")
    print("     离最近的 −5/4 还有 5.0e−03 —— 三者里最\"纯净\"。")
    print("3. 这与 `07` 桥 A 的 SEG 侧同构：**让绕数远离低阶可公度**，")
    print("   一边用 gcd=1 的离散手段，一边用 ι 剖面的连续手段。")
    print("   ⇒ 桥 A 现在不只是\"措辞相似\"，而是**在同一类真实装置上量到了同一个设计目标**。")
    print("4. ⚠️ 本脚本只读 VMEC 输出的 ι 剖面，**不算磁岛宽度、不做稳定性判断**；")
    print("   结论仅用于\"哪些半径值得重点看\"。")
    print("5. ⚠️ 两个数据坑（都踩过）：`iotas[0]` 是轴心占位 0（不是真值，会导致全盘错）；")
    print("   有的 wout 轴心是 NaN。故一律优先 `iotaf` + 滤非有限值。")
    print("=" * 78)


if __name__ == "__main__":
    main()
