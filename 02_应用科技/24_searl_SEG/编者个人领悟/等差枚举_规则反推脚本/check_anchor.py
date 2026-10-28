# -*- coding: utf-8 -*-
"""核对 8万以内 表的锚点列 A/B 与池 465"""
import xlrd, csv, io
BASE = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟'
wb = xlrd.open_workbook(BASE + '/等差数列 seg与igv组合.xls')
sh = wb.sheet_by_name('8万以内')
print('dims', sh.nrows, sh.ncols)
A,B,C,D,E,F,G,H = 0,1,2,3,4,5,6,7
print('A 列最大(索引末值):', max(sh.cell_value(r,A) for r in range(1,sh.nrows) if sh.cell_value(r,A)!=''))
print('A 列前10:', [sh.cell_value(r,A) for r in range(1,11)])
print()
valsB=[sh.cell_value(r,B) for r in range(1,sh.nrows) if sh.cell_value(r,B)!='']
print('B 列非空 %d 个, 前15: %s'%(len(valsB), valsB[:15]))
print('B 列是否升序:', all(valsB[i]<=valsB[i+1] for i in range(len(valsB)-1)))
print('B 列 max:', max(valsB), ' min:', min(valsB))
print()
# 与池对比
A0,B0,C0,D0 = 3,55,12,80000
T={n:n*(n*n-1)//2 for n in range(A0,B0+1)}
def NN(S): return frozenset(n for n in range(A0,B0+1) if S>=T[n] and (S-T[n])%n==0)
pool34=[S for S in range(C0,D0+1) if len(NN(S))==8 and {3,4}<=NN(S)]
print('计算池 L8∩含{3,4} 大小:', len(pool34))
print('池前15:', pool34[:15])
print('B 列集合 == 计算池:', set(int(x) for x in valsB)==set(pool34))
print('B 列是否就是计算池(顺序):', [int(x) for x in valsB]==pool34)
cb=set(int(x) for x in valsB)
print('B 缺少:', sorted(set(pool34)-cb)[:10], ' B 多出:', sorted(cb-set(pool34))[:10])
print()
print('--- D/E/F/G 与 seg.csv 对照 ---')
raw=open(BASE+'/seg.csv','rb').read().decode('gbk')
csvrows=[tuple(int(x) for x in r) for r in list(csv.reader(io.StringIO(raw)))[1:] if r and r[0].strip()]
shrows=[]
for r in range(1,sh.nrows):
    d,e,f,g = sh.cell_value(r,D),sh.cell_value(r,E),sh.cell_value(r,F),sh.cell_value(r,G)
    if d!='' and e!='' and f!='':
        shrows.append((int(d),int(e),int(f),int(g)))
print('表内 AP 行 %d  seg.csv %d'%(len(shrows), len(csvrows)))
print('前5行表:', shrows[:5])
print('前5行csv:', [t[:4] for t in csvrows[:5]])
print('完全一致(含公差):', shrows==[t[:4] for t in csvrows])
# 末尾对照
print('末5行表:', shrows[-5:])
print('末5行csv:', [t[:4] for t in csvrows[-5:]])
