# -*- coding: utf-8 -*-
"""奇数阶「含中心格的四个 2x2」独立复算
   对应：网页 ⑪ 三-α 区块 / 研究报告 §13.3-ter

量的是什么
    奇数 n = 2m+1 的中心是【单点】，切不出中心 2x2。把中心格纳入四象限后，
    得到四个【共享中心格】的 2x2，取值窗口（0-based）：
        (m-1,m-1)  (m-1,m)  (m,m-1)  (m,m)
    它们的并集 = 中心 3x3 去掉四个角 = 紧挨中心格的「小十字」。

口径（与网页 dlHV 严格一致，勿混用其它定义）
    H = (左上 + 右上) - (左下 + 右下)      ← 上行和 - 下行和
    V = (左上 + 左下) - (右上 + 右下)      ← 左列和 - 右列和
    D = (左上 + 右下) - (右上 + 左下)      ← 对角差
    K = 四数之和

两条律
    口径 A（自然序 1..n^2 填该窗口）：四数必为紧凑块 {b, b+1, b+n, b+n+1}
        => |H| = 2, |V| = 2n, 比 = 1 : n         （与偶数阶逐字相同）
    口径 B（暹罗法实填值）：n >= 7 时四块完全相同
        => |H| = 2n+2, |V| = 2n+4, 比 = (n+1) : (n+2)
        解析依据：中心 3x3 通式（c = (n^2+1)/2）
            c-(2n+3)  c-(n+1)  c+1
            c-(n+2)   c        c+(n+2)
            c-1       c+(n+1)  c+(2n+3)
        越界判据：首格 A = c-(2n+3) >= 1  <=>  n^2-4n-7 >= 0  <=>  n >= 7

用法
    python _odd_quads.py
"""
import math

def siamese(n):
    """暹罗法 / Siamese / de la Loubère（网页 magicSiamese 同款）"""
    assert n % 2 == 1, "仅奇数阶"
    M = [[0]*n for _ in range(n)]
    i, j = 0, n//2
    for k in range(1, n*n+1):
        M[i][j] = k
        ni, nj = (i-1) % n, (j+1) % n
        if M[ni][nj]:
            ni, nj = (i+1) % n, j
        i, j = ni, nj
    return M

def HV(b):
    """口径同网页 dlHV"""
    return {"H": (b[0][0]+b[0][1]) - (b[1][0]+b[1][1]),
            "V": (b[0][0]+b[1][0]) - (b[0][1]+b[1][1]),
            "D": (b[0][0]+b[1][1]) - (b[0][1]+b[1][0]),
            "K": sum(b[0]) + sum(b[1])}

def ratio(H, V):
    H, V = abs(H), abs(V)
    if H == 0: return "0"
    g = math.gcd(H, V)
    return "%d : %d" % (H//g, V//g)

def quads(n):
    """四个含中心格的 2x2（几何摆法，实测口径 B 用）"""
    M = siamese(n); m = (n-1)//2
    POS = [(m-1, m-1), (m-1, m), (m, m-1), (m, m)]
    TAG = ["左上", "右上", "左下", "右下"]
    return M, [{"tag": TAG[k], "r": POS[k][0], "c": POS[k][1],
                "b": [[M[POS[k][0]][POS[k][1]],      M[POS[k][0]][POS[k][1]+1]],
                      [M[POS[k][0]+1][POS[k][1]],    M[POS[k][0]+1][POS[k][1]+1]]]}
               for k in range(4)]

def centre33(n):
    """暹罗法中心 3x3 实测 vs 通式"""
    M = siamese(n); m = (n-1)//2; c = (n*n+1)//2
    act = [[M[m-1][m-1], M[m-1][m], M[m-1][m+1]],
           [M[m][m-1],   M[m][m],   M[m][m+1]],
           [M[m+1][m-1], M[m+1][m], M[m+1][m+1]]]
    pre = [[c-(2*n+3), c-(n+1), c+1],
           [c-(n+2),   c,       c+(n+2)],
           [c-1,       c+(n+1), c+(2*n+3)]]
    return act, pre, sum(1 for i in range(3) for j in range(3) if act[i][j] != pre[i][j])

def main():
    NS = [3, 5, 7, 9, 11, 13, 15, 17, 19, 21]
    print("=" * 96)
    print("口径 A · 自然序窗口（理论紧凑块）|  口径 B · 暹罗法四块（实测）")
    print("=" * 96)
    print("%3s %6s | %6s %6s %9s | %-28s %11s | %s" %
          ("n", "中心格", "|H|", "|V|", "比", "口径B 四块 (H, V)", "比", "通式 |H|=2n+2,|V|=2n+4"))
    allA, allB7 = True, True
    for n in NS:
        m = (n-1)//2; c = (n*n+1)//2
        # 口径 A：窗口按“列内连续”摆（与网页 ⑪ 一节同摆法）
        b = (m-1)*n + m
        hA = HV([[b, b+n], [b+1, b+n+1]])
        okA = (abs(hA["H"]) == 2 and abs(hA["V"]) == 2*n)
        allA = allA and okA
        # 口径 B
        M, Q = quads(n)
        uniq = []
        for q in Q:
            hv = HV(q["b"])
            if (hv["H"], hv["V"]) not in [(u["H"], u["V"]) for u in uniq]:
                uniq.append(hv)
        okN = sum(1 for q in Q
                  if abs(HV(q["b"])["H"]) == 2*n+2 and abs(HV(q["b"])["V"]) == 2*n+4)
        if n >= 7: allB7 = allB7 and (okN == 4)
        bstr = " 与 ".join("(%d, %d)" % (u["H"], u["V"]) for u in uniq)
        if len(uniq) == 1: bstr = "%s 四块全同" % bstr
        print("%3d %6d | %6d %6d %9s | %-28s %11s | %d/4" %
              (n, c, abs(hA["H"]), abs(hA["V"]), ratio(hA["H"], hA["V"]),
               bstr, ratio(uniq[0]["H"], uniq[0]["V"]), okN))

    print()
    print("-" * 96)
    print("中心 3x3 通式吻合检查（不符格数应为 0）")
    print("%3s %6s %10s" % ("n", "c", "不符格数"))
    for n in NS:
        act, pre, diff = centre33(n)
        print("%3d %6d %10d%s" % (n, (n*n+1)//2, diff, "" if diff == 0 else "   ← 通式越界（小阶）"))

    print()
    print("-" * 96)
    print("配对检验：对角两块 (H,V) 是否恒相等 / 配对块和是否恒相等（全 n 应成立）")
    okPair = True
    for n in NS:
        M, Q = quads(n)
        hv = [HV(q["b"]) for q in Q]
        same = (hv[0]["H"] == hv[3]["H"] and hv[0]["V"] == hv[3]["V"]
                and hv[1]["H"] == hv[2]["H"] and hv[1]["V"] == hv[2]["V"])
        ksum = (hv[0]["K"] + hv[3]["K"] == hv[1]["K"] + hv[2]["K"])
        okPair = okPair and same and ksum
        print("  n=%2d  对角相等=%s  配对块和相等=%s" % (n, same, ksum))
    print()
    print("★ 口径 A（1 : n，与偶数阶逐字相同）      : %s" % ("全部成立" if allA else "有不符"))
    print("★ 口径 B（n >= 7 四块全同 2n+2 / 2n+4） : %s" % ("全部成立" if allB7 else "有不符"))
    print("★ 对角配对恒等（不依赖通式）            : %s" % ("全部成立" if okPair else "有不符"))

if __name__ == "__main__":
    main()
