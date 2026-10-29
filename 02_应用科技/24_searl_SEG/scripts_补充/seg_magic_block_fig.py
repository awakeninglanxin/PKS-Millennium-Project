# -*- coding: utf-8 -*-
"""为 §7.5.7-bis「差值 2 和 4」构造真幻方并核算中心 2x2 的 H/V/D。
A. 双偶阶 n≡0 (mod 4)：对角互补法（Dürer 法），n=4 应还原丢勒方
B. 单偶阶 n≡2 (mod 4)：Strachey 法，检验中心 2x2 是否仍给 {2,2n}
"""
import itertools

def is_magic(M, n, target):
    for r in range(n):
        if sum(M[r]) != target: return False
    for c in range(n):
        if sum(M[r][c] for r in range(n)) != target: return False
    if sum(M[i][i] for i in range(n)) != target: return False
    if sum(M[i][n-1-i] for i in range(n)) != target: return False
    if sorted(v for row in M for v in row) != list(range(1, n*n+1)): return False
    return True

def double_even(n):
    """对角互补法：先自然序填 1..n^2，再把每个 4x4 子块的两条主对角线取补 n^2+1-v"""
    M = [[r*n + c + 1 for c in range(n)] for r in range(n)]
    for r in range(n):
        for c in range(n):
            if (r % 4 in (0, 3)) == (c % 4 in (0, 3)):
                M[r][c] = n*n + 1 - M[r][c]
    return M

def strachey(n):
    """Strachey 法（n = 4k+2）"""
    m = n // 2
    k = (n - 2) // 4
    A = [[i*m + j + 1 for j in range(m)] for i in range(m)]
    B = [[v + m*m for v in row] for row in A]
    C = [[v + 2*m*m for v in row] for row in A]
    D = [[v + 3*m*m for v in row] for row in A]
    for i in range(m):
        for j in range(k):
            A[i][j], D[i][j] = D[i][j], A[i][j]
        for j in range(m-k+1, m):
            A[i][j], D[i][j] = D[i][j], A[i][j]
    A[k][0], D[k][0] = D[k][0], A[k][0]
    A[k][k], D[k][k] = D[k][k], A[k][k]
    M = [[0]*n for _ in range(n)]
    for i in range(m):
        for j in range(m):
            M[i][j] = A[i][j]; M[i][j+m] = B[i][j]
            M[i+m][j] = C[i][j]; M[i+m][j+m] = D[i][j]
    return M

def hvd(blk):
    a, b = blk[0]; c, d = blk[1]
    return (a+b)-(c+d), (a+c)-(b+d), (a+d)-(b+c)

print("="*64)
print("A. 双偶阶（对角互补法）")
for n in (4, 8, 12, 16, 20, 40):
    M = double_even(n)
    tgt = n*(n*n+1)//2
    ok = is_magic(M, n, tgt)
    r0 = n//2 - 1
    blk = [[M[r0][r0], M[r0][r0+1]], [M[r0+1][r0], M[r0+1][r0+1]]]
    H, V, D = hvd(blk)
    print(f"n={n:2d} magic={ok} 常数={tgt:5d} 中心块={blk} H={H:4d} V={V:4d} D={D:2d}  |H|,|V|={sorted([abs(H),abs(V)])} 期望[2,{2*n}]")
    if n == 4:
        print("   n=4 全阵：")
        for row in M: print("   ", row)

print()
print("="*64)
print("B. 单偶阶（Strachey 法）")
for n in (6, 10, 14):
    M = strachey(n)
    tgt = n*(n*n+1)//2
    ok = is_magic(M, n, tgt)
    r0 = n//2 - 1
    blk = [[M[r0][r0], M[r0][r0+1]], [M[r0+1][r0], M[r0+1][r0+1]]]
    H, V, D = hvd(blk)
    print(f"n={n:2d} magic={ok} 常数={tgt:5d} 中心块={blk} H={H:4d} V={V:4d} D={D:2d}  |H|,|V|={sorted([abs(H),abs(V)])} 期望[2,{2*n}]")

print()
print("="*64)
print("C. 丢勒方 4x4 逐块扫描：哪些 2x2 位置给出 {2,8} ?")
M = [[16,3,2,13],[5,10,11,8],[9,6,7,12],[4,15,14,1]]
print("   magic =", is_magic(M, 4, 34))
for r in range(3):
    for c in range(3):
        blk = [[M[r][c], M[r][c+1]], [M[r+1][c], M[r+1][c+1]]]
        H, V, D = hvd(blk)
        flag = "  <== {2,2n}" if sorted([abs(H),abs(V)]) == [2, 8] else ""
        print(f"   起点({r},{c}) 块={blk} H={H:3d} V={V:3d} D={D:3d}{flag}")

print()
print("D. 4 连号穷举（单偶阶骨架）：{|H|,|V|} 的取值范围")
vals = set()
for p in itertools.permutations([x, x+1, x+2, x+3]):
    blk = [[p[0], p[1]], [p[2], p[3]]]
    H, V, D = hvd(blk)
    vals.add((abs(H), abs(V)))
print("   24 种摆法 ->", sorted(vals))

print()
print("E. 第一步：Searl Exercise 1 五块复核")
rows = [([[0,7],[-7,0]], 14, -14), ([[7,16],[0,9]], 14, -18),
        ([[16,27],[9,20]], 14, -22), ([[27,40],[20,33]], 14, -26),
        ([[40,55],[33,48]], 14, -30)]
allok = True
for blk, h_lab, v_lab in rows:
    H, V, D = hvd(blk)
    ok = (H == h_lab and V == v_lab)
    allok &= ok
    print(f"   {blk}  H={H:4d}(标 {h_lab:4d}) V={V:4d}(标 {v_lab:4d}) D={D}  {'OK' if ok else 'NG'}")
print("   10/10 命中 =", allok)
