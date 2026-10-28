# -*- coding: utf-8 -*-
"""
独立复算: 用推导出的充要条件重建"幻方团呈现"表, 与 xlsm 实际结果逐行对比。
判据: S 可被阶数 n 共享  <=>  (S - n(n^2-1)/2) 能被 n 整除 且 >= 0
"""
import re, zipfile
import numpy as np

F = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟/searl真理表指定阶数筛选程序.xlsm'
z = zipfile.ZipFile(F)

# ---------- 1. 读取实际表 ----------
ss = z.read('xl/sharedStrings.xml').decode('utf-8')
shared = [''.join(re.findall(r'<t[^>]*>(.*?)</t>', s, re.S))
          for s in re.findall(r'<si>(.*?)</si>', ss, re.S)]

def colnum(ref):
    m = re.match(r'([A-Z]+)', ref); n = 0
    for ch in m.group(1): n = n*26 + (ord(ch)-64)
    return n

xml = z.read('xl/worksheets/sheet2.xml').decode('utf-8')
cells = {}
for rm in re.finditer(r'<row[^>]*r="(\d+)"[^>]*>(.*?)</row>', xml, re.S):
    r = int(rm.group(1))
    for cm in re.finditer(r'<c r="([A-Z]+\d+)"([^>]*?)(?:/>|>(.*?)</c>)', rm.group(2), re.S):
        ref, attrs, inner = cm.group(1), cm.group(2), cm.group(3) or ''
        t = re.search(r't="([^"]+)"', attrs); typ = t.group(1) if t else 'n'
        if typ == 's':
            v = re.search(r'<v>(.*?)</v>', inner, re.S)
            val = shared[int(v.group(1))] if v else ''
        elif typ == 'inlineStr':
            val = ''.join(re.findall(r'<t[^>]*>(.*?)</t>', inner, re.S))
        else:
            v = re.search(r'<v>(.*?)</v>', inner, re.S); val = v.group(1) if v else ''
        if val != '': cells[(r, colnum(ref))] = val

actual = []
r = 4
while (r, 4) in cells and (r, 5) in cells:
    orders = []
    for c in range(6, 14):
        if (r, c) in cells:
            orders.append(int(float(cells[(r, c)])))
    actual.append((int(float(cells[(r, 4)])), int(float(cells[(r, 5)])), orders))
    r += 1
print('xlsm 实际表行数 =', len(actual), ' (声明总数 1566)')
print('前 3 行:', actual[:3])

# ---------- 2. 公式复算 ----------
A, B, C, D, E = 3, 55, 12, 80000, 8
T = {n: n*(n*n-1)//2 for n in range(A, B+1)}

def orders_of(S, lo=A, hi=B):
    out = []
    for n in range(lo, hi+1):
        if S < T[n]: continue
        if (S - T[n]) % n == 0: out.append(n)
    return out

recon = []
for S in range(C, D+1):
    o = orders_of(S)
    if len(o) == E: recon.append((S, o))

print('公式复算行数 =', len(recon))
print('公式前 3 行:', recon[:3])
print()
print('序数 | xlsm幻和 | 公式幻和 | xlsm阶数 | 公式阶数 | 一致?')
ok = True
for k in range(min(len(actual), len(recon), 20)):
    i1, s1, o1 = actual[k]
    s2, o2 = recon[k]
    same = (s1 == s2 and o1 == o2)
    ok &= same
    print('%4d | %8d | %8d | %-26s | %-26s | %s' % (i1, s1, s2, ','.join(map(str,o1)), ','.join(map(str,o2)), 'OK' if same else 'X'))
print()
print('前20行完全一致:', ok)
print('整表一致:', len(actual) == len(recon) and all(a[1] == b[0] and a[2] == b[1] for a, b in zip(actual, recon)))

# ---------- 3. 4410 专项 ----------
print()
print('=== 4410 的 8 个阶数逐个验算 ===')
for n in [3,4,5,7,9,12,15,20]:
    a = (4410 - T[n]) // n
    print('  n=%-3d T_n=%-6d (4410-T_n)/n = %-6d  起数 a = %d  => %d 个连续整数 %d..%d 的标准幻方，每行和 = %d'
          % (n, T[n], (4410-T[n])//n, a, n*n, a, a+n*n-1, 4410))
print()
print('=== 反例: 为什么 6 和 10 不行(4410) ===')
for n in [6, 8, 10, 11, 13, 14, 16, 18]:
    q, rem = divmod(4410 - T[n], n)
    print('  n=%-3d T_n=%-6d (4410-T_n) mod n = %d  -> %s  (S/n = %s)'
          % (n, T[n], rem, '不可' if rem else '可', (4410-T[n])/n))
