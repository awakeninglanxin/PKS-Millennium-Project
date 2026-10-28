# -*- coding: utf-8 -*-
"""逐格 dump 等差数列列举 与 两张设计表"""
import xlrd
BASE = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟'
wb = xlrd.open_workbook(BASE + '/等差数列 seg与igv组合.xls')
sh = wb.sheet_by_name('等差数列列举')
print('dims', sh.nrows, sh.ncols)
def colL(c):
    s=''
    c+=1
    while c: c,r=divmod(c-1,26); s=chr(65+r)+s
    return s
for r in range(min(46, sh.nrows)):
    cells=[]
    for c in range(sh.ncols):
        v=sh.cell_value(r,c)
        if v!='' and v is not None:
            if isinstance(v,float) and v==int(v): v=int(v)
            cells.append('%s=%s'%(colL(c),v))
    if cells: print('R%-3d %s'%(r+1,' | '.join(cells)))
print()
# 统计 D 列非空行数
nd = sum(1 for r in range(1, sh.nrows) if sh.cell_value(r,3)!='')
print('D 列(第1项)非空行数:', nd)
# 统计 J/K/L 列的取值组合
from collections import Counter
cc=Counter()
for r in range(1, sh.nrows):
    t=tuple(sh.cell_value(r,c) for c in (9,10,11))
    if any(x!='' for x in t): cc[t]+=1
print('J/K/L 组合分布 前20:', cc.most_common(20))
