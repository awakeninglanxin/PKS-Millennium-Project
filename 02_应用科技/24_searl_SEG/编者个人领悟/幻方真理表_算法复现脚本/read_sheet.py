# -*- coding: utf-8 -*-
"""读取 xlsm 里指定 sheet 的单元格网格(共享字符串 + 内联字符串)"""
import zipfile, re, sys

F = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟/searl真理表指定阶数筛选程序.xlsm'
z = zipfile.ZipFile(F)

# 共享字符串
ss_xml = z.read('xl/sharedStrings.xml').decode('utf-8')
shared = []
for si in re.findall(r'<si>(.*?)</si>', ss_xml, re.S):
    shared.append(''.join(re.findall(r'<t[^>]*>(.*?)</t>', si, re.S)))

def colnum(ref):
    m = re.match(r'([A-Z]+)', ref)
    n = 0
    for ch in m.group(1):
        n = n * 26 + (ord(ch) - 64)
    return n

def read_sheet(path):
    xml = z.read(path).decode('utf-8')
    cells = {}
    maxr = maxc = 0
    for rm in re.finditer(r'<row[^>]*r="(\d+)"[^>]*>(.*?)</row>', xml, re.S):
        r = int(rm.group(1))
        for cm in re.finditer(r'<c r="([A-Z]+\d+)"([^>]*)>(.*?)</c>|<c r="([A-Z]+\d+)"([^>]*)/>', rm.group(2), re.S):
            ref = cm.group(1) or cm.group(4)
            attrs = cm.group(2) or cm.group(5) or ''
            inner = cm.group(3) or ''
            c = colnum(ref)
            t = re.search(r't="([^"]+)"', attrs)
            typ = t.group(1) if t else 'n'
            if typ == 's':
                v = re.search(r'<v>(.*?)</v>', inner, re.S)
                val = shared[int(v.group(1))] if v else ''
            elif typ == 'inlineStr':
                val = ''.join(re.findall(r'<t[^>]*>(.*?)</t>', inner, re.S))
            else:
                v = re.search(r'<v>(.*?)</v>', inner, re.S)
                val = v.group(1) if v else ''
            if val != '':
                cells[(r, c)] = val
                maxr = max(maxr, r); maxc = max(maxc, c)
    return cells, maxr, maxc

if __name__ == '__main__':
    sheet = sys.argv[1]
    r1, r2 = int(sys.argv[2]), int(sys.argv[3])
    c1, c2 = int(sys.argv[4]), int(sys.argv[5])
    cells, maxr, maxc = read_sheet(sheet)
    print('sheet=%s  非空单元格=%d  最大行=%d 最大列=%d' % (sheet, len(cells), maxr, maxc))
    names = {}
    for c in range(1, maxc + 1):
        lab = ''
        n = c
        while n:
            n, rem = divmod(n - 1, 26)
            lab = chr(65 + rem) + lab
        names[c] = lab
    for r in range(r1, r2 + 1):
        row = [(names.get(c, str(c)), cells[(r, c)]) for c in range(c1, c2 + 1) if (r, c) in cells]
        if row:
            print('R%-4d %s' % (r, ' | '.join('%s=%s' % (a, b) for a, b in row)))
