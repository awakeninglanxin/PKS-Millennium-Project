# -*- coding: utf-8 -*-
"""
瑟尔幻方真理表 —— 定理 4 闭式解与暴力法全量对撞

暴力法 : S 可被 n 共享 <=> (S - T_n) % n == 0 且 S >= T_n,  T_n = n(n^2-1)/2
闭式解 : N(S) = {奇数阶 n | n|S, T_n<=S}
              U {2^(v2(S)+1) * q | q 为 S 奇部之奇因子, T_n<=S}

用法: python closed_form.py [阶数下限] [阶数上限] [幻和下限] [幻和上限]
默认: 3 55 12 80000
"""
import sys

A = int(sys.argv[1]) if len(sys.argv) > 1 else 3
B = int(sys.argv[2]) if len(sys.argv) > 2 else 55
C = int(sys.argv[3]) if len(sys.argv) > 3 else 12
D = int(sys.argv[4]) if len(sys.argv) > 4 else 80000

T = {n: n * (n * n - 1) // 2 for n in range(A, B + 1)}


def brute(S):
    """定理 1 直接扫描"""
    return [n for n in range(A, B + 1) if S >= T[n] and (S - T[n]) % n == 0]


def closed(S):
    """定理 4 闭式解"""
    v = (S & -S).bit_length() - 1          # v2(S)
    odd = S >> v                           # S 的奇部
    res = [n for n in range(A, B + 1)
           if n % 2 == 1 and S % n == 0 and S >= T[n]]
    m = 1 << (v + 1)                       # 2^(v2+1)
    q = 1
    while m * q <= B:
        n = m * q
        if n >= A and odd % q == 0 and S >= T[n]:
            res.append(n)
        q += 2
    return sorted(res)


def main():
    bad = 0
    first = None
    for S in range(C, D + 1):
        b, c = brute(S), closed(S)
        if b != c:
            bad += 1
            if first is None:
                first = (S, b, c)
    print('区间 [%d, %d]  共 %d 个幻和' % (C, D, D - C + 1))
    print('暴力法 vs 闭式解  不一致数 = %d' % bad)
    if first:
        print('  首个不一致: S=%d 暴力=%s 闭式=%s' % first)
    print()
    for S in [2205, 2835, 2925, 4410, 69615]:
        if C <= S <= D:
            v = (S & -S).bit_length() - 1
            print('S=%-6d v2=%-2d 奇部=%-7d N(S)=%s' % (S, v, S >> v, closed(S)))


if __name__ == '__main__':
    main()
