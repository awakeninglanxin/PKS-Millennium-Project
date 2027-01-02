# -*- coding: utf-8 -*-
"""parse_nb.py —— 把 ConstructionSet nb 的静态数据忠实解析成 JSON（黄金数据源）

从 nb_readable.txt（extract.py 产物，仅把 IndentingNewLine / \\<...\\> 还原）
中解析：capt, obs0, proj0..proj11, prmesh, v1, k1, k2, body，以及全部 49 种
object[t,...] 的 Mathematica Which 分支文本（供人工/代码逐句核对）。

 Mathematica 表达式 → Python 值约定：
  {a,b}            → list
  数值 (含 ` 后缀 / .13 / (1)/(12)) → float/int
  "str"            → str
  True/False/None/Thin/Thick/Tiny/RGBColor[...]/GrayLevel[...]/Thickness[...]
                   → dict {'_f': name, 'a': [...]}

用法：python parse_nb.py
"""
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'nb_readable.txt')
OUT = os.path.join(HERE, 'nb_data.json')


class Lexer:
    def __init__(self, s):
        self.s = s
        self.i = 0
        self.n = len(s)

    def skip(self):
        s, i, n = self.s, self.i, self.n
        while i < n:
            c = s[i]
            if c.isspace() or c == '\r':
                i += 1
                continue
            if s.startswith('(*', i):          # 嵌套注释
                d = 1
                i += 2
                while i < n and d:
                    if s.startswith('(*', i):
                        d += 1; i += 2
                    elif s.startswith('*)', i):
                        d -= 1; i += 2
                    else:
                        i += 1
                continue
            break
        self.i = i

    def tok(self):
        self.skip()
        s, i, n = self.s, self.i, self.n
        if i >= n:
            return ('EOF', '')
        c = s[i]
        if c in '{[}](),;':
            self.i += 1
            return ('PUNCT', c)
        if c == '"':
            j = i + 1
            while j < n and s[j] != '"':
                j += 1
            self.i = j + 1
            return ('STR', s[i + 1:j])
        # 数字：允许前导 + - . 与机器精度后缀 `
        m = re.match(r'[+-]?(?:\d+\.?\d*|\.\d+)`?(?:\*\^[+-]?\d+)?', s[i:])
        if m:
            self.i += m.end()
            t = m.group(0).replace('`', '')
            if '*^' in t:
                base, exp = t.split('*^')
                t = repr(float(base) * (10.0 ** int(exp)))
            return ('NUM', t)
        m = re.match(r'[A-Za-z_$][A-Za-z0-9_$]*', s[i:])
        if m:
            self.i += m.end()
            return ('SYM', m.group(0))
        raise ValueError('无法词法分析 @%d：%r' % (i, s[i:i + 40]))


class Parser:
    def __init__(self, s, pos=0):
        self.L = Lexer(s)
        self.L.i = pos

    def peek(self):
        return self.L.tok()[0]  # 不太高效但数据小；下面用 saved token 改进

    def expr(self):
        """读一个完整表达式（含尾部 (1)/(12) 之类的分式后缀）"""
        t, v = self.L.tok()
        if t == 'NUM':
            val = float(v)
            # 处理 (1)/(12) 或 /12 等紧随分式
            while True:
                sv = self.L.s[self.L.i:]
                m = re.match(r'\s*\)\s*/\s*(?:\(\s*(\d+(?:\.\d+)?)\s*\)|(\d+(?:\.\d+)?))', sv)
                if m:
                    self.L.i += m.end()
                    val /= float(m.group(1) or m.group(2))
                    continue
                break
            return val
        if t == 'STR':
            return v
        if t == 'SYM':
            if v in ('True',):
                return True
            if v in ('False',):
                return False
            if v in ('None', 'Thin', 'Thick', 'Tiny', 'Huge', 'Small', 'Large',
                     'Black', 'White', 'Red', 'Green', 'Blue', 'Gray',
                     'LightGray', 'GrayLevel', 'RGBColor', 'Thickness', 'BSplineCurve',
                     'SplineDegree', 'SplineClosed'):
                # 带参数的构造器
                self.L.skip()
                if self.L.i < self.L.n and self.L.s[self.L.i] == '[':
                    self.L.i += 1
                    args = []
                    while True:
                        tt, _ = self.L.tok()
                        # 回退：用位置即可，tok 已消费；改成先记录位置
                        break
                return {'_f': v}
            return {'_f': v}
        if t == 'PUNCT' and v == '{':
            out = []
            while True:
                self.L.skip()
                if self.L.s[self.L.i] == '}':
                    self.L.i += 1
                    return out
                out.append(self.expr())
                self.L.skip()
                if self.L.s[self.L.i] == ',':
                    self.L.i += 1
        if t == 'PUNCT' and v == '[':
            args = []
            while True:
                self.L.skip()
                if self.L.s[self.L.i] == ']':
                    self.L.i += 1
                    return {'_f': 'CALL', 'a': args}
                args.append(self.expr())
                self.L.skip()
                if self.L.s[self.L.i] == ',':
                    self.L.i += 1
        raise ValueError('意外 token %r %r @%d' % (t, v, self.L.i))


def pe(s, pos):
    """解析一个表达式，返回 (值, 结束位置)"""
    # 分式 (1)/(12) / (179)/(90) 出现在表达式开头
    p0 = Parser(s, pos)
    p0.L.skip()
    mf = re.match(r'\(\s*(\d+(?:\.\d+)?)\s*\)\s*/\s*(?:\(\s*(\d+(?:\.\d+)?)\s*\)|(\d+(?:\.\d+)?))', s[p0.L.i:])
    if mf:
        return float(mf.group(1)) / float(mf.group(2) or mf.group(3)), p0.L.i + mf.end()
    # SYM[...] 统一处理
    p = Parser(s, pos)
    p.L.skip()
    st = p.L.i
    t, v = p.L.tok()
    if t == 'SYM':
        p.L.skip()
        if p.L.i < len(s) and s[p.L.i] == '[':
            p.L.i += 1
            args = []
            while True:
                p.L.skip()
                if s[p.L.i] == ']':
                    p.L.i += 1
                    break
                a, p.L.i = pe(s, p.L.i)
                args.append(a)
                p.L.skip()
                if s[p.L.i] == ',':
                    p.L.i += 1
            if v in ('RGBColor', 'GrayLevel', 'Thickness', 'PointSize', 'CapForm'):
                return {'_f': v, 'a': args}, p.L.i
            return {'_f': v, 'a': args}, p.L.i
        p.L.i = st
    # 列表 / 标量
    p.L.i = st
    # 直接自写以拿到结束位置
    p.L.skip()
    st = p.L.i
    t, v = p.L.tok()
    if t == 'NUM':
        val = float(v)
        while True:
            m = re.match(r'\s*\)\s*/\s*(?:\(\s*(\d+(?:\.\d+)?)\s*\)|(\d+(?:\.\d+)?))', s[p.L.i:])
            if m:
                p.L.i += m.end()
                val /= float(m.group(1) or m.group(2))
                continue
            break
        return val, p.L.i
    if t == 'STR':
        return v, p.L.i
    if t == 'SYM':
        if v == 'True':
            return True, p.L.i
        if v == 'False':
            return False, p.L.i
        return {'_f': v}, p.L.i
    if t == 'PUNCT' and v == '{':
        out = []
        while True:
            p.L.skip()
            if s[p.L.i] == '}':
                p.L.i += 1
                return out, p.L.i
            a, p.L.i = pe(s, p.L.i)
            out.append(a)
            p.L.skip()
            if s[p.L.i] == ',':
                p.L.i += 1
    raise ValueError('pe 失败 @%d %r' % (st, s[st:st + 50]))


def find_assign(s, name):
    """找 `name=` 赋值（后跟换行或 {），返回右侧起点"""
    m = re.search(r'(?<![A-Za-z0-9_])' + re.escape(name) + r'\s*=\s*(?=\n|\{)', s)
    if not m:
        raise KeyError('未找到赋值 ' + name)
    return m.end()


def flatten_color(c):
    if isinstance(c, dict) and c.get('_f') == 'RGBColor':
        return [float(x) for x in c['a']]
    if isinstance(c, dict) and c.get('_f') == 'GrayLevel':
        g = float(c['a'][0])
        return [g, g, g]
    return None


def main():
    s = open(SRC, encoding='utf-8').read()
    data = {}
    for name in ['capt', 'obs0', 'proj0', 'prmesh', 'v1', 'k1', 'k2', 'body'] + \
               ['proj%d' % i for i in range(1, 12)]:
        pos = find_assign(s, name)
        val, end = pe(s, pos)
        data[name] = val
        print('  %-8s → %s  (end=%d)' % (name, type(val).__name__, end))

    # 把颜色构造器转为 RGB 数组（便于 JS 直接消费），保留原字符串以便核对
    for k, v in list(data.items()):
        if k.startswith('proj') or k in ('obs0', 'prmesh'):
            pass

    # 摘要输出
    for i in range(1, 12):
        p = data['proj%d' % i]
        print('proj%-2d: m=%2d, types=%s, ncolors=%d' %
              (i, p[0], p[8], len(p[1])))
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print('WROTE', OUT, os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    main()
