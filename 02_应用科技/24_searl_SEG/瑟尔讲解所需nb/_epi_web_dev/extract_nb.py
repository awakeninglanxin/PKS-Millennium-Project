# -*- coding: utf-8 -*-
"""正规解析 Mathematica 文本 nb 的 Box 结构，还原可读代码"""
import re, sys

# ---------- 词法 ----------
TOKEN_RE = re.compile(r'''
    (?P<ws>\s+)
  | (?P<str>"(?:[^"\\]|\\.)*")
  | (?P<name>[A-Za-z0-9`$]+)
  | (?P<punct>[\[\]{},])
''', re.X)

def tokenize(s):
    toks = []
    i = 0
    n = len(s)
    while i < n:
        m = TOKEN_RE.match(s, i)
        if not m:
            # 未知字符，跳过
            i += 1
            continue
        kind = m.lastgroup
        val = m.group()
        if kind != 'ws':
            toks.append((kind, val))
        i = m.end()
    return toks

# ---------- 语法 ----------
class Parser:
    def __init__(self, toks):
        self.t = toks
        self.i = 0
    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)
    def next(self):
        v = self.peek(); self.i += 1; return v
    def parse_expr(self):
        k, v = self.next()
        if k == 'str':
            return ('str', v[1:-1])
        if k == 'name':
            nk, nv = self.peek()
            if nk == 'punct' and nv == '[':
                self.next()
                args = []
                while True:
                    k2, v2 = self.peek()
                    if k2 == 'punct' and v2 == ']':
                        self.next(); break
                    if k2 == 'punct' and v2 == ',':
                        self.next(); continue
                    args.append(self.parse_expr())
                return ('fn', v, args)
            return ('sym', v)
        if k == 'punct' and v == '{':
            args = []
            while True:
                k2, v2 = self.peek()
                if k2 == 'punct' and v2 == '}':
                    self.next(); break
                if k2 == 'punct' and v2 == ',':
                    self.next(); continue
                args.append(self.parse_expr())
            return ('list', args)
        return ('raw', str(v))

def parse(s):
    toks = tokenize(s)
    # 找到第一个顶层 Box[...] 或表达式
    p = Parser(toks)
    return p.parse_expr()

# ---------- 渲染 ----------
GREEK = {
    '\\[Omega]':'ω','\\[Alpha]':'α','\\[Theta]':'θ','\\[Pi]':'π','\\[Tau]':'τ',
    '\\[Phi]':'φ','\\[Lambda]':'λ','\\[Mu]':'μ','\\[Rho]':'ρ','\\[Sigma]':'σ',
    '\\[Delta]':'δ','\\[Gamma]':'γ','\\[CurlyPhi]':'φ','\\[CurlyEpsilon]':'ε',
    '\\[Epsilon]':'ε','\\[Beta]':'β','\\[Kappa]':'κ','\\[Zeta]':'ζ','\\[Eta]':'η',
    '\\[Nu]':'ν','\\[Xi]':'ξ','\\[Chi]':'χ','\\[Psi]':'ψ','\\[CapitalOmega]':'Ω',
    '\\[CapitalDelta]':'Δ','\\[CapitalSigma]':'Σ','\\[CapitalPhi]':'Φ',
    '\\[LeftRightArrow]':'↔','\\[Rule]':'->','\\[RuleDelayed]':':>',
    '\\[Equal]':'==','\\[NotEqual]':'!=','\\[Less]':'<','\\[Greater]':'>',
    '\\[GreaterEqual]':'>=','\\[LessEqual]':'<=','\\[Star]':'*','\\[Infinity]':'∞',
    '\\[InvisibleTimes]':'','\\[InvisibleApplication]':'','\\[Transpose]':'^T',
    '\\[Times]':'*','\\[Divide]':'/','\\[Implies]':'⇒',
    '\\[LongEqual]':'==','\\[Congruent]':'≡','\\[Proportional]':'∝',
    '\\[LeftArrow]':'←','\\[RightArrow]':'→','\\[Function]':'&',
    '\\[SpanFromLeft]':'','\\[SpanFromAbove]':'','\\[SpanFromBoth]':'',
    '\\[LessSlantEqual]':'<=','\\[GreaterSlantEqual]':'>=',
    '\\[LeftBeginningBracket]':'','\\[RightEndingBracket]':'',
    '\\[LeftCeiling]':'⌈','\\[RightCeiling]':'⌉',
    '\\[LeftFloor]':'⌊','\\[RightFloor]':'⌋',
    '\\[Degree]':'°','\\[Angstrom]':'Å','\\[Micro]':'μ',
}
def unmap(s):
    for k, v in GREEK.items():
        s = s.replace(k, v)
    s = re.sub(r'\\\[([A-Za-z]+)\]', r'[\1]', s)
    s = s.replace('\\"','"')
    return s

def render(e, prec=0):
    if e is None: return ''
    tag = e[0]
    if tag == 'str':
        return unmap(e[1])
    if tag == 'sym':
        return e[1]
    if tag == 'raw':
        return e[1]
    if tag == 'list':
        return '{' + ', '.join(render(x) for x in e[1]) + '}'
    if tag == 'fn':
        f = e[1]; args = e[2]
        if f == 'RowBox':
            if len(args) == 1 and args[0][0] == 'list':
                return ''.join(render(x) for x in args[0][1])
            return ''.join(render(x) for x in args)
        if f == 'SuperscriptBox':
            base = render(args[0]); sup = render(args[1]) if len(args) > 1 else ''
            return '%s^%s' % (wrap(base, 3), wrap(sup, 4))
        if f == 'SubscriptBox':
            base = render(args[0]); sub = render(args[1]) if len(args) > 1 else ''
            return '%s_%s' % (wrap(base, 3), wrap(sub, 4))
        if f == 'SubsuperscriptBox':
            return '%s_%s^%s' % (wrap(render(args[0]),3), wrap(render(args[1]),4), wrap(render(args[2]),4))
        if f == 'FractionBox':
            return '(%s)/(%s)' % (render(args[0]), render(args[1]))
        if f == 'SqrtBox':
            return 'Sqrt[%s]' % render(args[0])
        if f == 'RadicalBox':
            return '(%s)^(1/%s)' % (render(args[0]), render(args[1]) if len(args)>1 else 'n')
        if f in ('OverscriptBox',):
            return 'OverBar(%s)' % render(args[0])
        if f in ('UnderscriptBox',):
            return 'UnderBar(%s)' % render(args[0])
        if f in ('UnderoverscriptBox',):
            return 'UnderOver(%s)' % render(args[0])
        if f in ('StyleBox','FormBox','AdjustmentBox','TagBox','TooltipBox','InterpretationBox','PaneBox','ItemBox','FrameBox','BoxData','TextData','GridBox'):
            if f == 'GridBox':
                rows = args[0][1] if args and args[0][0]=='list' else []
                out = []
                for r in rows:
                    cells = r[1] if r[0]=='list' else [r]
                    out.append(' | '.join(render(c) for c in cells))
                return '<<GRID>> ' + ' // '.join(out)
            if f in ('BoxData','TextData'):
                return ''.join(render(x) for x in args)
            if f == 'StyleBox' and len(args) >= 1:
                return render(args[0])
            if f == 'FormBox':
                return ''.join(render(x) for x in args)
            return ''.join(render(x) for x in args)
        # 其他 Box：普通函数
        return '%s[%s]' % (f, ', '.join(render(x) for x in args))
    return ''

def wrap(s, p):
    if len(s) <= 1: return s
    return s

# ---------- 主流程 ----------
def load(path):
    raw = open(path, 'rb').read()
    for enc in ('utf-8', 'gbk', 'latin-1'):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode('utf-8', 'replace')

def find_balanced(s, start):
    """s[start] == '['; 返回匹配的 ']' 下标"""
    depth = 0; i = start; in_str = False; esc = False
    while i < len(s):
        c = s[i]
        if in_str:
            if esc: esc = False
            elif c == '\\': esc = True
            elif c == '"': in_str = False
        else:
            if c == '"': in_str = True
            elif c == '[': depth += 1
            elif c == ']':
                depth -= 1
                if depth == 0: return i
        i += 1
    return -1

WANT = ('Input','Title','Section','Subsection','Subsubsection','Text',
        'Caption','Item','Subitem','Definition','InlineFormula','Code')

def immediate_cell(t, j):
    """j = 'Cell[' 起点；返回 (typ, content) —— 取第一个顶层 , "Type" 之前的内容"""
    br = t.find('[', j)
    if br < 0: return None
    depth = 0
    i = br
    n = len(t)
    in_str = False; esc = False
    while i < n:
        c = t[i]
        if in_str:
            if esc: esc = False
            elif c == '\\': esc = True
            elif c == '"': in_str = False
        else:
            if c == '"':
                in_str = True
            elif c in '[{(':
                depth += 1
            elif c in ']})':
                depth -= 1
                if depth == 0:
                    return None
            elif c == ',' and depth == 1:
                # 检查后面是否 ", "Type""
                m = re.match(r',\s*"([A-Za-z]+)"', t[i:])
                if m:
                    return (m.group(1), t[br+1:i])
        i += 1
    return None

def main():
    path = sys.argv[1]
    t = load(path)
    nb = t.find('Notebook[{')
    if nb >= 0:
        t = t[nb:]
    out = []
    seen = set()
    i = 0
    while True:
        j = t.find('Cell[', i)
        if j < 0: break
        r = immediate_cell(t, j)
        if r:
            typ, content = r
            if typ in WANT:
                key = (typ, content[:80])
                if key not in seen:
                    seen.add(key)
                    try:
                        s = render(parse(content))
                    except Exception as ex:
                        s = '<<parse error: %s>> %s' % (ex, content[:200])
                    if s.strip():
                        out.append((typ, s.strip()))
        i = j + 5
    for typ, s in out:
        print('=' * 72)
        print('[%s]' % typ)
        print(s)
    print()
    print('cells:', len(out))

if __name__ == '__main__':
    main()
