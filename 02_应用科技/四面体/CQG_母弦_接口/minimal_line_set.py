# -*- coding: utf-8 -*-
"""
逆向贪心：母弦 31 条线 d=8。最少要保留几条线，d 还能是 8？
若远少于 31，说明「位置杠杆」是免费的 —— 同样的保护，更少的检查动作。
"""
import json, sys, time
from phi_positions_and_tradeoff import ALL31, min_distance, CELLS

def prune_greedy(lines, target, verbose=True):
    keep = list(range(len(lines)))
    t0 = time.time()
    changed = True
    while changed:
        changed = False
        for i in list(keep):
            trial = [keep[j] for j in range(len(keep)) if keep[j] != i]
            if not trial:
                continue
            d, _, _ = min_distance([lines[j] for j in trial])
            if d == target:
                keep = trial
                changed = True
                if verbose:
                    print("  删掉 #%d → 剩 %d 条，d 仍 = %s (%.1fs)"
                          % (i, len(keep), d, time.time() - t0), file=sys.stderr)
                break
    return keep


if __name__ == "__main__":
    # 先确认基准
    d0, _, r0 = min_distance(ALL31)
    print("基准：31 条，秩 %d，d = %s" % (r0, d0))
    keep = prune_greedy(ALL31, d0)
    print("\n最少保留 %d 条（原 31 条，省 %.0f%%），d 仍 = %d"
          % (len(keep), 100 * (1 - len(keep) / 31), d0))
    print("保留的线：")
    for j in keep:
        print("   #%-2d %s" % (j, ALL31[j]))

    # 再问：能不能用更少的线达到更高？试 d=∞（满秩 27）
    print("\n试图用最少线达到满秩（d=∞）……")
    keep2 = prune_greedy(ALL31, "inf")

    # 极小性验证：从保 d 的极小集里再拿掉任意一条，d 是否必然掉下去
    # 贪心退出条件本身就蕴含这一点，但「蕴含」不等于「验过」，这里逐条实测
    print("\n极小性验证：从 %d 条里逐条再删一次……" % len(keep))
    drop = {}
    for i in keep:
        trial = [j for j in keep if j != i]
        dd, _, _ = min_distance([ALL31[j] for j in trial])
        drop[i] = dd
        print("   删 #%-2d → d = %s" % (i, dd))
    all_smaller = all(v != d0 for v in drop.values())
    print("   全部掉下 %s ? %s" % (d0, all_smaller))
    if not all_smaller:
        print("   !!! 极小集有误：存在可再删而 d 不变的线", file=sys.stderr)

    out = {
        "基准": {"线数": 31, "d": d0, "秩": r0},
        "保 d 不变的最少线数": len(keep),
        "保 d 集合的秩": min_distance([ALL31[j] for j in keep])[2],
        "保留线编号": keep,
        "保留线内容": [[CELLS[c] for c in ALL31[j]] for j in keep],
        "满秩最少线数": len(keep2),
        "满秩保留编号": keep2,
        "极小性": {
            "说明": "从保 d 集中再删任意一条，d 都掉到基准以下 ⇒ 该集在贪心意义下极小（全局最小未证）",
            "逐条再删后的 d": drop,
            "全部小于基准 d": all_smaller,
        },
    }
    with open("minimal_line_set.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
