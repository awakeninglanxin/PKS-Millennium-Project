# -*- coding: utf-8 -*-
"""为报告采集统计量 + 二次独立验证"""
import re, zipfile
from collections import Counter
from math import gcd

F = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟/searl真理表指定阶数筛选程序.xlsm'
z = zipfile.ZipFile(F)
ss = z.read('xl/sharedStrings.xml').decode('utf-8')
shared = [''.join(re.findall(r'<t[^>]*>(.*?)</t>', s, re.S))
          for s in re.findall(r'<si>(.*?)</si>', ss, re.S)]

def colnum(ref):
    m = re.match(r'([A-Z]+)', ref); n = 0
    for ch in m.group(1): n = n*26 + (ord(ch)-64)
    return n

def load(path):
    xml = z.read(path).decode('utf-8'); cells = {}
    for rm in re.finditer(r'<row[^>]*r="(\d+)"[^>]*>(.*?)</row>', xml, re.S):
        r = int(rm.group(1))
        for cm in re.finditer(r'<c r="([A-Z]+\d+)"([^>]*?)(?:/>|>(.*?)</c>)', rm.group(2), re.S):
            ref, attrs, inner = cm.group(1), cm.group(2), cm.group(3) or ''
            t = re.search(r't="([^"]+)"', attrs); typ = t.group(1) if t else 'n'
            if typ == 's':
                v = re.search(r'<v>(.*?)</v>', inner, re.S)
                val = shared[int(v.group(1))] if v else ''
            else:
                v = re.search(r'<v>(.*?)</v>', inner, re.S); val = v.group(1) if v else ''
            if val != '': cells[(r, colnum(ref))] = val
    return cells

c2 = load('xl/worksheets/sheet2.xml')

# 主表
main = []
r = 4
while (r, 4) in c2 and (r, 5) in c2:
    o = [int(float(c2[(r, c)])) for c in range(6, 14) if (r, c) in c2]
    main.append((int(float(c2[(r, 5)])), o)); r += 1
print('主表行数 =', len(main), ' 首幻和 =', main[0][0], ' 末幻和 =', main[-1][0])

# 第二表(指定阶数)
sec = []
r = 3
while (r, 19) in c2:
    o = [int(float(c2[(r, c)])) for c in range(20, 28) if (r, c) in c2]
    sec.append((int(float(c2[(r, 19)])), o)); r += 1
print('第二表行数 =', len(sec), ' 首行 =', sec[0] if sec else None)
print('第二表首5行:', sec[:5])

# --- 公式 ---
A, B, C, D, E = 3, 55, 12, 80000, 8
T = {n: n*(n*n-1)//2 for n in range(A, B+1)}
def orders_of(S):
    return [n for n in range(A, B+1) if S >= T[n] and (S-T[n]) % n == 0]

# 校验: 含指定阶数 {3,4,5} 的组合数
cnt167 = sum(1 for S in range(C, D+1)
             if len(orders_of(S)) == E and set([3,4,5]) <= set(orders_of(S)))
print('公式复算: 含{3,4,5}的8阶组合数 =', cnt167, '  (表内声明 167)')

# --- 统计 ---
print()
print('=== 统计 ===')
print('幻和范围: %d ~ %d' % (main[0][0], main[-1][0]))
contain3 = sum(1 for s, o in main if 3 in o)
print('含有阶数3的行数 = %d / %d  (占 %.1f%%)' % (contain3, len(main), 100*contain3/len(main)))
even_cnt = Counter()
for s, o in main:
    ev = [n for n in o if n % 2 == 0]
    even_cnt[len(ev)] += 1
print('每行中偶数阶个数分布 =', dict(sorted(even_cnt.items())))
print('每行中奇数阶个数分布 =', dict(sorted(Counter(len(o)-len([n for n in o if n%2==0]) for s,o in main).items())))

# 幻和差分
diff = Counter(main[i+1][0]-main[i][0] for i in range(len(main)-1))
print('相邻幻和最小间隔 =', min(diff), ' 最大间隔 =', max(diff))

# v2 判据自检
bad = 0
for s, o in main:
    ev = [n for n in o if n % 2 == 0]
    v2 = {n: (n & -n).bit_length()-1 for n in ev}
    if len(set(v2.values())) > 1: bad += 1
print('违反"偶数阶 v2 全等"判据的行数 =', bad, '(应为 0)')

# 模周期: 每组阶数的最小公倍数
def lcm(a, b): return a*b//gcd(a, b)
import functools
Ls = [functools.reduce(lcm, o) for s, o in main]
print('各组阶数 lcm: 最小 =', min(Ls), ' 最大 =', max(Ls), ' 中位 =', sorted(Ls)[len(Ls)//2])

# 4410 邻域
print()
print('=== 4410 前后各 3 行 ===')
for i, (s, o) in enumerate(main):
    if s == 4410:
        for j in range(max(0, i-3), min(len(main), i+4)):
            print('   序数%-5d 幻和%-8d 阶数%s %s' % (j+1, main[j][0], main[j][1], '  <== 4410' if main[j][0] == 4410 else ''))
        break
print()
print('=== 共享个数分布(全幻和域 12..80000, 用公式算) ===')
dist = Counter()
for S in range(C, D+1):
    dist[len(orders_of(S))] += 1
tot = sum(dist.values())
for k in sorted(dist):
    if k >= 4 or dist[k]:
        print('  共享 %2d 个阶数的幻和共 %7d 个 (%.4f%%)  %s' % (k, dist[k], 100*dist[k]/tot, '  <-- e=8, 程序提取的就是这一档' if k == 8 else ''))
print('  合计', tot)
