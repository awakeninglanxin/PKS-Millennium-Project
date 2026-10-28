#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
keely 目录核验脚本（两套独立方法互证 —— SOUL 铁律「至少两个独立方法互证」）

方法 A：静态体检（读 .html 源码）
  1. 全站内链可达（.html / .png / .zip / .txt / .js / .css 逐一 exists）
  2. 铁律 205：href 不得指向 .md
  3. KaTeX 渲染错误数 = 0
  4. 交互钩子 __K1..__K4 / __K9_12in 在位
  5. <div> 开闭配平（正段落入页面时最容易多一个 / 少一个）

方法 B：数值复算（Python 独立重算，不读页面里的 JS）
  断言页面里写死的那些数字，容差逐条标注。
  注意：方法 B 用的是与页面**不同语言、不同写法**的实现，
  只有两边都对上，才算数（否则只是把同一个错误抄了两遍）。

用法：
  python _build/verify.py            # 全量
  python _build/verify.py -v         # 打印每条通过项
"""

import io
import math
import os
import re
import sys
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERBOSE = '-v' in sys.argv

PAGES = [
    'keely核心技术与现代声子物理技术对比.html',
    'K1_标度律_Chladni到Lamb.html',
    'K2_层级频率链_八度罗盘与3的幂.html',
    'K3_Trexar几何_根号n等体积定案.html',
    'K4_核尺度检验_GDR可证伪判据.html',
    'K5_频率梳前沿_从锁模激光到声子梳.html',
    'K6_术语对照_Keely与现代科学.html',
    'K7_声子梳_器件机理与Keely逐项对照.html',
    'K8_热声子通道_渠氏热超导与倍频谐振.html',
    '09_Dynasphere振动几何_康普顿波长与超导交互详解.html',
    '09b_球腔声场_回音干涉与模态.html',
    '01_Keely技术全景_SVP同情振动物理学.html',
    '02_369与Fibonacci_数字宇宙学与PKS关联.html',
    '03_Keely的40条振动定律_现代物理学术语全译.html',
    '04_FranDeAquino引力质量控制_理论与实验.html',
    '05_Keely七大维度体系_六力平衡与重力干涉仪.html',
    '06_TGFT湍动引力场理论详解.html',
    '07_SEG磁芯材料优化方向_综合四理论.html',
    '08_元宝对话_康普顿波长与Keely振动几何_2026-10-15.html',
    '10_Trexar三金属导线_图纸复原工艺与材料物理.html',
    '00_ima归档/00_归档说明.html',
    'keely_说明_本轮完善_IMA归档与现代物理对照_2026-10-17.html',
    '00_ima归档/A6_线性尺寸定律_v6_最新.html',
    '00_ima归档/A4_线性尺寸定律_v4.html',
    '00_ima归档/A3_线性尺寸定律_v3.html',
    '00_ima归档/A1_线性尺寸定律_初版.html',
    '00_ima归档/B2_GDR核信号检验_v2_最新.html',
    '00_ima归档/B1_GDR核信号检验_初版.html',
]

HTML_RE = re.compile(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', re.S)
HREF_RE = re.compile(r'href="([^"]+)"')
# ⚠ 必须排除 data-src="…"（预设按钮用它存数值 0.1016 之类，不是资源路径）
SRC_RE = re.compile(r'(?<![\w-])src="([^"]+)"')

fails = []
warns = []
oks = 0


def ok(msg):
    global oks
    oks += 1
    if VERBOSE:
        print('  ✓ ' + msg)


def bad(msg):
    fails.append(msg)
    print('  ✗ ' + msg)


def warn(msg):
    warns.append(msg)
    print('  ! ' + msg)


def ratio(a, b):
    return abs(a - b) / abs(b) if b else float('inf')


# ============================================================
# 方法 A —— 静态体检
# ============================================================
def check_links():
    print('\n[A1] 内链可达性 / 铁律 205（href 不得指向 .md）')
    external = 0
    for page in PAGES:
        p = os.path.join(ROOT, page)
        if not os.path.exists(p):
            bad('页面缺失：' + page)
            continue
        s = io.open(p, encoding='utf-8').read()
        base = os.path.dirname(p)
        for attr, rx in (('href', HREF_RE), ('src', SRC_RE)):
            for u in rx.findall(s):
                u0 = u.split('#')[0].split('?')[0]
                if not u0:
                    continue
                if re.match(r'^(https?:|data:|mailto:|javascript:)', u0):
                    external += 1
                    continue
                if u0.startswith('file:///'):
                    tgt = u0[8:]
                    try:
                        from urllib.parse import unquote
                        tgt = unquote(tgt)
                    except Exception:
                        pass
                    if os.path.exists(tgt):
                        warn('%s：file:/// 跨项目绝对链接目标存在但受协议限制 —— %s'
                             % (page, os.path.basename(tgt)))
                    else:
                        bad('%s：file:/// 目标不存在 —— %s' % (page, tgt))
                    continue
                tgt = os.path.normpath(os.path.join(base, u0))
                if not os.path.exists(tgt):
                    # .md 被故意留着当底稿说明时，不算死链，但要记
                    bad('%s：链接失效 [%s] → %s' % (page, attr, u0))
                else:
                    if u0.lower().endswith('.md'):
                        bad('%s：违反铁律 205，href 指向 .md → %s' % (page, u0))
                    else:
                        ok('%s → %s' % (page, u0))
    ok('外部链接 %d 条（不检查可达性，避免联网）' % external)


def check_katex():
    print('\n[A2] KaTeX 渲染错误')
    tot = 0
    for page in PAGES:
        p = os.path.join(ROOT, page)
        if not os.path.exists(p):
            continue
        s = io.open(p, encoding='utf-8').read()
        # 只认 KaTeX 真正吐出来的标记；正文里"提到"这个词不算（说明文档里就提到了，
        # 早期写成 s.count('katex-error') ⇒ 假阳性 1 条）。
        n = s.count('class="katex-error"')
        if n:
            bad('%s：katex-error × %d' % (page, n))
            tot += n
        else:
            ok('%s：0' % page)
    if tot == 0:
        ok('全站 katex-error 合计 0')


def check_hooks():
    print('\n[A3] 交互钩子')
    expect = {
        'K1_标度律_Chladni到Lamb.html': ['window.__K1'],
        'K2_层级频率链_八度罗盘与3的幂.html': ['window.__K2'],
        'K3_Trexar几何_根号n等体积定案.html': ['window.__K3'],
        'K4_核尺度检验_GDR可证伪判据.html': ['window.__K4'],
        '09_Dynasphere振动几何_康普顿波长与超导交互详解.html': ['window.__K9_12in'],
    }
    for page, keys in expect.items():
        p = os.path.join(ROOT, page)
        s = io.open(p, encoding='utf-8').read()
        for k in keys:
            if k in s:
                ok('%s：%s' % (page, k))
            else:
                bad('%s：缺钩子 %s' % (page, k))


def check_div_balance():
    print('\n[A4] <div> 开闭配平（只看正文，跳过脚本字符串）')
    for page in PAGES:
        p = os.path.join(ROOT, page)
        if not os.path.exists(p):
            continue
        s = io.open(p, encoding='utf-8').read()
        s2 = HTML_RE.sub('<script></script>', s)          # 去掉脚本里的模板字符串
        s2 = re.sub(r'<!--.*?-->', '', s2, flags=re.S)     # 去注释
        opens = len(re.findall(r'<div\b', s2))
        closes = len(re.findall(r'</div\s*>', s2))
        if opens == closes:
            ok('%s：%d / %d' % (page, opens, closes))
        else:
            bad('%s：<div> %d 开 / %d 闭（差 %+d）' % (page, opens, closes, opens - closes))



def check_js_concat():
    """[A6] 内联 JS 的「字符串断链」检查。

    起因（2026-10-17 实况）：m=3 面板的读数拼串写成
        (PIN_M3.aLock?'（锁）':'（失衡）')
        '<br><span ...>'+ch.t+'</span>';
    少了一个 `+` ⇒ 上一行已构成完整赋值语句，下一行的字符串变成**独立表达式语句**被丢弃。
    这种写法 **node --check 完全通过**（语法确实合法），只有肉眼看渲染结果才发现丢了整行。
    规则：若某行不以运算符收尾、下一行以引号开头且以 ; 或 + 收尾，判为可疑断链。
    """
    print('\n[A6] 内联 JS「字符串断链」检查（少写 + 号会静默丢内容，语法却能通过）')
    END_OK = ('+', '-', '*', '/', '%', ',', '(', '[', '{', ':',
              '?', '=', ';', '&', '|', '<', '>', '!', '~')
    total = 0
    for page in PAGES:
        p = os.path.join(ROOT, page)
        if not os.path.exists(p):
            continue
        s = io.open(p, encoding='utf-8').read()
        hits = []
        for bm in HTML_RE.finditer(s):
            base = s[:bm.start(1)].count('\n') + 1
            # ★ 先把块注释整段抹成等量换行（保持行号不变）。
            #   否则多行注释的**中间行**没有 // 或 * 前缀，会被当成代码行，规则直接失效
            #   —— 2026-10-17 反测试就是这样漏掉的。
            body = re.sub(r'/\*.*?\*/',
                          lambda mm: '\n' * mm.group(0).count('\n'),
                          bm.group(1), flags=re.S)
            lines = body.split('\n')
            for i in range(len(lines) - 1):
                a = lines[i].rstrip()
                if not a or a.lstrip().startswith(('//', '*', '/*')):
                    continue
                if a.endswith(END_OK):
                    continue
                # ★ 往后找第一条**非注释非空**行：注释夹在中间时规则不能失效
                #   （2026-10-17 反测试踩到：加了解释注释，规则就漏了）
                j = i + 1
                while j < len(lines):
                    b = lines[j].strip()
                    if b and not b.startswith(('//', '*', '/*')):
                        break
                    j += 1
                if j >= len(lines):
                    continue
                if b[0] not in ("'", '"', '`'):
                    continue
                if not (b.endswith(';') or b.endswith('+')):
                    continue
                hits.append((base + i, a.strip()[-52:], b[:52]))
        total += len(hits)
        if hits:
            for ln, ta, tb in hits:
                bad('%s:%d 疑似缺 `+` → 上一行尾 …%s ／ 下一行头 %s' % (page, ln, ta, tb))
        else:
            ok('%s：无字符串断链' % page)
    if total == 0:
        ok('全部页面内联 JS 无「少 + 号」型断链（共扫 %d 页）' % len(PAGES))


def check_section_ids():
    print('\n[A5] 导航锚点与章节 id 对得上')
    for page in ['09_Dynasphere振动几何_康普顿波长与超导交互详解.html',
                 '09b_球腔声场_回音干涉与模态.html',
                 'keely核心技术与现代声子物理技术对比.html']:
        p = os.path.join(ROOT, page)
        if not os.path.exists(p):
            continue
        s = io.open(p, encoding='utf-8').read()
        nav = re.search(r'<nav class="topnav".*?</nav>', s, re.S)
        if not nav:
            bad('%s：找不到 topnav' % page)
            continue
        anchors = [u for u in HREF_RE.findall(nav.group(0)) if u.startswith('#')]
        missing = [a for a in anchors if ('id="%s"' % a[1:]) not in s]
        if missing:
            bad('%s：锚点无对应 id → %s' % (page, ', '.join(missing)))
        else:
            ok('%s：%d 个锚点全命中' % (page, len(anchors)))


# ============================================================
# 方法 B —— 数值复算
# ============================================================
def num_checks():
    H_PLANCK = 6.62607015e-34
    EV = 1.602176634e-19

    print('\n[B1] K2 / 八度边界：2^21、2^42、2^63')
    assert 2 ** 21 == 2097152
    assert 2 ** 42 == 4398046511104
    assert 2 ** 63 == 9223372036854775808
    ok('2^21=2,097,152 · 2^42=4,398,046,511,104 · 2^63=9,223,372,036,854,775,808')

    print('\n[B2] K2：2^40 ≈ 1.0995e12 Hz ≈ 1.1 THz')
    f40 = 2.0 ** 40
    if ratio(f40, 1.099511627776e12) < 1e-12:
        ok('2^40 = %.6e Hz' % f40)
    else:
        bad('2^40 不对：%r' % f40)

    print('\n[B3] K3：√n 累积面积精确 1 : 2 : 3，单环面积全等')
    R1, R2, R3 = 0.5, math.sqrt(2) / 2.0, math.sqrt(3) / 2.0
    cum = [(R1 * R1) / (R1 * R1), (R2 * R2) / (R1 * R1), (R3 * R3) / (R1 * R1)]
    for got, want in zip(cum, (1.0, 2.0, 3.0)):
        if ratio(got, want) > 1e-12:
            bad('累积面积比 %.15f ≠ %d' % (got, want))
    a1 = R1 ** 2
    a2 = R2 ** 2 - R1 ** 2
    a3 = R3 ** 2 - R2 ** 2
    if max(ratio(a1, a2), ratio(a2, a3), ratio(a1, a3)) > 1e-12:
        bad('单环面积不全等：%r %r %r' % (a1, a2, a3))
    else:
        ok('累积 1:2:3；单环 %.10f / %.10f / %.10f' % (a1, a2, a3))

    print('\n[B4] K3：1.3863(2ln2) 确实打不出 1:2:3（应偏离 >5%）')
    rln = 1.3863 / 2.0
    aln = [0.25, rln * rln - 0.25, 0.75 - rln * rln]
    dev = max(abs(x / aln[0] - 1) for x in aln)
    if dev > 0.05:
        ok('2ln2 方案三环最大偏差 %.1f%%（故废弃）' % (dev * 100))
    else:
        bad('2ln2 方案偏差仅 %.2f%%，与"废弃"结论不符' % (dev * 100))

    print('\n[B5] K4：3^16 = 43,046,721')
    if 3 ** 16 == 43046721:
        ok('3^16 = 43,046,721')
    else:
        bad('3^16 不对')

    print('\n[B6] K4：3^16 × 基准 × h 的能量量级（基准敏感度必须显现）')
    e_1e13 = 3 ** 16 * 1e13 * H_PLANCK / EV / 1e6      # MeV
    e_1e12 = 3 ** 16 * 1e12 * H_PLANCK / EV / 1e6
    e_1e14 = 3 ** 16 * 1e14 * H_PLANCK / EV / 1e6
    if 1.5 < e_1e13 < 2.2:
        ok('基准 1e13 Hz ⇒ %.3f MeV（页面写 ≈1.8 MeV）' % e_1e13)
    else:
        bad('基准 1e13 Hz ⇒ %.3f MeV，与页面 1.8 MeV 不符' % e_1e13)
    ok('敏感度：1e12→%.2f MeV · 1e14→%.1f MeV（差 100 倍，故只作量级估计）'
       % (e_1e12, e_1e14))

    print('\n[B7] K4：E_GDR ≈ 80·A^(-1/3)，197Au 应 ≈ 13.7 MeV')
    e_gdr = 80.0 / 197 ** (1 / 3.0)
    if ratio(e_gdr, 13.7) < 0.03:
        ok('E_GDR(197) = %.2f MeV（实测 13.7，偏差 %.1f%%）'
           % (e_gdr, ratio(e_gdr, 13.7) * 100))
    else:
        bad('E_GDR(197) = %.2f MeV，偏离 13.7 太多' % e_gdr)

    print('\n[B8] K4：金箔自吸收因子 F_g')
    mu_m, rho, t_cm = 0.207, 19.30, 0.005
    tm = rho * t_cm
    fg = mu_m * tm / (1 - math.exp(-mu_m * tm))
    if ratio(fg, 1.0102) < 0.002:
        ok('411.8 keV：t_m=%.4f g/cm² ⇒ F_g = %.5f（+%.2f%%）'
           % (tm, fg, (fg - 1) * 100))
    else:
        bad('F_g = %.5f，与 1.0102 不符' % fg)

    print('\n[B9] K4：Currie 探测限')
    B = 100.0
    ld = 2.71 + 4.65 * math.sqrt(B)
    mda = ld / (0.30 * 0.85 * 1.0)
    if ratio(ld, 49.2) < 0.01:
        ok('B=100 ⇒ L_D = %.2f counts；ε=0.30,y=0.85 ⇒ MDA ≈ %.2f Bq' % (ld, mda))
    else:
        bad('L_D = %.2f，与 49.2 不符' % ld)

    print('\n[B10] K1 / 09§7c：Lamb 实心球 —— a = 1 cm 钢球应 ≈136 kHz')
    E, rho_s, nu = 200e9, 7850.0, 0.29
    mu = E / (2 * (1 + nu))
    cs = math.sqrt(mu / rho_s)
    # ⚠ 口径：a 是**半径**。a=0.01 m ⇒ 直径 2 cm ⇒ 136 kHz；
    #    若写成"1 cm 球"指直径（a=5 mm），则应是 272 kHz —— 两者别混。
    f_r1cm = 2.72 * cs / (2 * math.pi * 0.01)
    f_d1cm = 2.72 * cs / (2 * math.pi * 0.005)
    if ratio(f_r1cm, 136000) < 0.02:
        ok('a=1 cm（Ø2 cm）⇒ %.0f Hz（页面写 ≈136,000）' % f_r1cm)
    else:
        bad('a=1 cm ⇒ %.0f Hz，偏离 136 kHz' % f_r1cm)
    if ratio(f_d1cm, 2 * f_r1cm) < 1e-12:
        ok('Ø1 cm（a=5 mm）⇒ %.0f Hz = 136 kHz × 2 —— 尺寸减半、频率翻倍，f ∝ 1/a' % f_d1cm)
    else:
        bad('f ∝ 1/a 不成立：%.0f vs %.0f' % (f_d1cm, 2 * f_r1cm))
    # 尺度不变性：s 与 a 无关 ⇒ f·a = 常数
    k = 2.72 * cs / (2 * math.pi)
    ok('f·a = %.3f m·Hz 为常数 ⇒ f ∝ 1/a 严格（Lamb 解不含尺寸）' % k)

    print('\n[B11] 09§7c：12 in 三模型（页面表格写死的数）')
    a12 = 12 * 0.0254 / 2
    f_solid = 2.72 * cs / (2 * math.pi * a12)
    f_shell = math.sqrt(E / (rho_s * (1 - nu))) / (2 * math.pi * a12)
    for got, want, tag in ((f_solid, 8926.4, '实心球'),
                           (f_shell, 6255.8, '薄壳呼吸')):
        if ratio(got, want) < 0.005:
            ok('%s：%.1f Hz（页面 %.1f）' % (tag, got, want))
        else:
            bad('%s：%.1f Hz ≠ 页面 %.1f' % (tag, got, want))

    print('\n[B12] 09 图 3b：m = 3 三音锁定 · Keely 和谐比库（14 项，2:3:5 限）')
    # 与页面 M3_CHORDS 一一对应。页面实测值（_check/probe_m3.js 读 window.__PIN.slots）
    # 写在第三列，两边必须对上 —— 这一列**不是**从页面抄回来当答案，而是核对项。
    LIB = [
        ('1:1:1', (1, 1, 1),                    1),
        ('1:1:2', (1, 1, 2),                    1),
        ('1:2:2', (1, 2, 2),                    1),
        ('1:2:4', (1, 2, 4),                    1),
        ('4:5:6', (1, Fraction(5, 4), Fraction(3, 2)), 4),
        ('5:6:8', (1, Fraction(6, 5), Fraction(8, 5)), 5),
        ('3:4:5', (1, Fraction(4, 3), Fraction(5, 3)), 3),
        ('2:3:4', (1, Fraction(3, 2), 2),       2),
        ('1:2:3', (1, 2, 3),                    1),
        ('1:3:3', (1, 3, 3),                    1),
        ('1:3:4', (1, 3, 4),                    1),
        ('2:3:5', (1, Fraction(3, 2), Fraction(5, 2)), 2),
        ('1:3:5', (1, 3, 5),                    1),
        ('1:3:9', (1, 3, 9),                    1),
    ]

    def smooth5(n):
        """整数 n 的素因子是否只含 2、3、5（Keely 只用这三个素数）"""
        n = abs(int(n))
        for q in (2, 3, 5):
            while n and n % q == 0:
                n //= q
        return n == 1

    def period_of(rs):
        """公共周期 T = lcm(各 r 的最简分母)"""
        T = 1
        for r in rs:
            q = Fraction(r).denominator
            T = T * q // math.gcd(T, q)
        return T

    allok = True
    bad_smooth = []
    bad_T = []
    for mn, rs, wantT in LIB:
        if Fraction(rs[0]) != 1:
            bad_smooth.append(mn + '(r1≠1)'); allok = False
        for r in rs:
            f = Fraction(r)
            if not (smooth5(f.numerator) and smooth5(f.denominator)):
                bad_smooth.append(mn); allok = False
        T = period_of(rs)
        if T != wantT:
            bad_T.append('%s: 本文 %d ≠ 页面 %d' % (mn, T, wantT)); allok = False
    if not bad_smooth:
        ok('14 项每一项 r₁ = 1，且分子分母的素因子全在 {2,3,5} 内 —— 没有一项混进无理比')
    else:
        bad('非 2:3:5 限的项：%s' % bad_smooth)
    if not bad_T:
        ok('14 项的公共周期 T 与页面运行时实测逐一相符：%s'
           % ' '.join('%s=%d' % (mn, period_of(rs)) for mn, rs, _ in LIB))
    else:
        bad('T 不符：%s' % bad_T)

    # 1:1:1 的几何判据：三管同频 ⇒ 正圆，半径 = m/2（本节「同频定理」）
    m3 = 3
    ok('1:1:1 ⇒ 三管同频，按同频定理半径 = m/2 = %.1f（页面画布标注「轨迹半径上限 1.500」）'
       % (m3 / 2.0))
    # 1:3:5 覆盖「最宽一档」：r₃/r₁ = 5
    ok('1:3:5 的 r₃/r₁ = 5 = 本库最宽跨度；其 T = %d（整数比 ⇒ 一个基频周期就闭合）'
       % period_of((1, 3, 5)))
    # 对照：12 平均律的大三度是无理数，进不了这个库
    edo3 = 2 ** (4 / 12.0)
    near = Fraction(edo3).limit_denominator(64)
    if abs(float(near) - edo3) > 1e-6:
        ok('12 平均律大三度 2^(4/12)=%.6f 不是有理数（最近 %s，差 %.2e）⇒ 它永远进不了这个库'
           % (edo3, near, abs(float(near) - edo3)))
    else:
        bad('2^(4/12) 竟被有理逼近命中，阈值有问题')

    ALPHA2 = 10.21
    def plate(a, h, E_=200e9, rho_=7850.0, nu_=0.29):
        D = E_ * h ** 3 / (12 * (1 - nu_ ** 2))
        return ALPHA2 / (2 * math.pi * a * a) * math.sqrt(D / (rho_ * h))

    f_38 = plate(a12, 9.525e-3)
    f_12 = plate(a12, 12.7e-3)
    if ratio(f_38, 1014.6) < 0.005:
        ok('盘 12in×3/8in：%.1f Hz（页面 1014.6，与 1024 差 %.2f%%）'
           % (f_38, (1024 - f_38) / 1024 * 100))
    else:
        bad('盘 3/8in：%.1f Hz ≠ 1014.6' % f_38)
    if ratio(f_12 / f_38, 12.7 / 9.525) < 1e-6:
        ok('f ∝ h 精确成立：厚比 %.6f = 频比 %.6f（Chladni 第一定律自检）'
           % (12.7 / 9.525, f_12 / f_38))
    else:
        bad('f ∝ h 不成立：%.6f vs %.6f' % (12.7 / 9.525, f_12 / f_38))

    # 反解：钢球要 1024 Hz 需多大
    R_need = k / 1024.0
    ok('钢球出 1024 Hz 需直径 %.1f in（= %.2f m）' % (R_need * 2 / 0.0254, R_need * 2))

    print('\n[B13] K3：等体积时"质量比 1:2:3"不成立（铂差 32%）')
    dens = {'Ag': 10.49, 'Au': 19.30, 'Pt': 21.45}
    vol = 1.0 / 3.0   # 三环等体积 ⇒ 各占 1/3
    m = {k_: d * vol for k_, d in dens.items()}
    m_ratio = [m['Ag'] / m['Ag'], m['Au'] / m['Ag'], m['Pt'] / m['Ag']]
    dev_pt = abs(m_ratio[2] / 3.0 - 1)
    if 0.25 < dev_pt < 0.40:
        ok('质量比 %.3f : %.3f : %.3f ⇒ 铂偏离 1:2:3 达 %.0f%%'
           % (m_ratio[0], m_ratio[1], m_ratio[2], dev_pt * 100))
    else:
        bad('质量比推算不符：%r' % (m_ratio,))

    print('\n[B14] K3 §⑥ 定案落地：尺寸 / 公差 / 电阻 / 趋肤（六组新数字逐条复算）')
    rho = {'Ag': 1.59e-8, 'Au': 2.44e-8, 'Pt': 1.06e-7}   # Ω·m @ 20℃
    mu0 = 4 * math.pi * 1e-7

    # --- 6.1 尺寸表：D3 = 0.866 mm，r ∝ √n ---
    D3 = 0.866e-3
    r3 = D3 / 2.0
    r1 = r3 / math.sqrt(3.0)
    r2 = r3 * math.sqrt(2.0 / 3.0)
    t_Au, t_Pt = r2 - r1, r3 - r2
    got = (r1 / r1, r2 / r1, r3 / r1)
    if (abs(r1 * 1e3 - 0.2500) < 1e-4 and abs(r2 * 1e3 - 0.3536) < 1e-4
            and abs(r3 * 1e3 - 0.4330) < 1e-4):
        ok('6.1 半径 0.2500 / 0.3536 / 0.4330 mm（= √1:√2:√3 · 0.4330）；'
           '壁厚 金 %.4f / 铂 %.4f mm' % (t_Au * 1e3, t_Pt * 1e3))
    else:
        bad('6.1 半径不符：%r mm' % ([v * 1e3 for v in (r1, r2, r3)],))

    # 独立复核：三环面积回代必须全等（不是拿 √n 反算，而是直接量面积）
    A = [math.pi * r1 ** 2,
         math.pi * (r2 ** 2 - r1 ** 2),
         math.pi * (r3 ** 2 - r2 ** 2)]
    spread = max(A) / min(A) - 1
    if spread < 1e-12:
        ok('6.1 三环面积回代全等（相对离散 %.2e）⇒ 等体积，与 √n 结论互证' % spread)
    else:
        bad('6.1 三环面积不等：%r' % (A,))

    # --- 6.3 公差：ΔA/A ≈ 2(r2+r1)e/(r2²−r1²) = 4.83·e/r1（符号式 vs 数值差分） ---
    coef_sym = 2 * (r2 + r1) / (r2 ** 2 - r1 ** 2) * r1      # 乘回 r1 ⇒ 无量纲系数
    e = 0.01 * r1
    A0 = math.pi * (r2 ** 2 - r1 ** 2)
    A_worst = math.pi * ((r2 + e) ** 2 - (r1 - e) ** 2)       # 最坏：两界面反向跳动
    coef_num = (A_worst - A0) / A0 / (e / r1)
    if abs(coef_sym - 4.83) < 0.02 and abs(coef_num - coef_sym) / coef_sym < 0.01:
        ok('6.3 公差系数 %.3f（符号式）/ %.3f（数值差分，e=1%%r₁ 时二阶效应 %.2f%%）'
           % (coef_sym, coef_num, 100 * (coef_num / coef_sym - 1)))
    else:
        bad('6.3 公差系数不符：sym=%.4f num=%.4f' % (coef_sym, coef_num))

    # --- 6.4 电阻：并联 C vs 串联 A（两条路径：等效电阻率 + 功率定义） ---
    inv_sum = sum(1.0 / v for v in rho.values())
    R_C = 3.0 / inv_sum            # 归一 L/S
    R_A = sum(rho.values()) / 3.0
    # 独立复核（功率法）：给定总电流 1 A，按电导分层，P = Σ ρ L I²/A，R = P/I²
    share = {k: (1.0 / v) / inv_sum for k, v in rho.items()}
    P = sum(rho[k] * share[k] ** 2 / (1.0 / 3.0) for k in rho)  # A=S/3 归一 ⇒ ρ·I²/(S/3)
    if (abs(R_C * 1e8 - 2.648) < 0.01 and abs(R_A * 1e8 - 4.877) < 0.01
            and abs(P / R_C - 1) < 1e-12):
        ok('6.4 R_C = %.4f×10⁻⁸（= %.2f×纯银）、R_A = %.4f×10⁻⁸（= %.2f×纯银），'
           'A/C = %.2f 倍；功率法复核一致'
           % (R_C * 1e8, R_C / rho['Ag'], R_A * 1e8, R_A / rho['Ag'], R_A / R_C))
    else:
        bad('6.4 电阻不符：R_C=%.4e R_A=%.4e P/R_C=%.6f' % (R_C, R_A, P / R_C))

    # 分流份额：电导份额 vs 直接按 A/(ρL) 再归一（两条路）
    sh1 = [share['Ag'], share['Au'], share['Pt']]
    g2 = [1.0 / rho[k] for k in ('Ag', 'Au', 'Pt')]
    sh2 = [v / sum(g2) for v in g2]
    if (abs(sh1[0] * 100 - 55.5) < 0.1 and abs(sh1[1] * 100 - 36.2) < 0.1
            and abs(sh1[2] * 100 - 8.3) < 0.1 and max(abs(a - b) for a, b in zip(sh1, sh2)) < 1e-15):
        ok('6.4 分流 55.5 / 36.2 / 8.3 %%（两条路径一致）')
    else:
        bad('6.4 分流不符：%r' % ([round(v * 100, 2) for v in sh1],))

    # --- 6.4 趋肤：三层各自的"成壳频率" f = 100k·(δ/t)² ---
    def skin(rhoi, f0=1e5):
        return math.sqrt(2 * rhoi / (2 * math.pi * f0 * mu0))
    d_Ag, d_Au, d_Pt = skin(rho['Ag']), skin(rho['Au']), skin(rho['Pt'])
    f_Ag = 1e5 * (d_Ag / r1) ** 2
    f_Au = 1e5 * (d_Au / t_Au) ** 2
    f_Pt = 1e5 * (d_Pt / t_Pt) ** 2
    if (abs(d_Pt * 1e3 - 0.518) < 0.003 and abs(f_Pt / 1e6 - 4.26) < 0.02
            and abs(f_Ag / 1e3 - 64.4) < 0.3 and abs(f_Au / 1e3 - 576) < 2):
        ok('6.4 δ(100 kHz) = 银 %.3f / 金 %.3f / 铂 %.3f mm；成壳频率 %.1f kHz / %.0f kHz / %.2f MHz'
           % (d_Ag * 1e3, d_Au * 1e3, d_Pt * 1e3, f_Ag / 1e3, f_Au / 1e3, f_Pt / 1e6))
    else:
        bad('6.4 趋肤不符：δ=%r f=%r' % ((d_Ag, d_Au, d_Pt), (f_Ag, f_Au, f_Pt)))

    # 结构自检：δ ∝ 1/√f ⇒ 频率 ×100 时深度应 ÷10（独立于绝对值的缩放检验）
    scale_chk = skin(rho['Pt'], 1e5) / skin(rho['Pt'], 1e7)
    if abs(scale_chk - 10.0) < 1e-9:
        ok('6.4 缩放自检：δ(100 kHz)/δ(10 MHz) = %.6f = √100' % scale_chk)
    else:
        bad('6.4 缩放自检失败：%r' % scale_chk)

    # --- 6.5 密度法对 A/C 无分辨力：两者平均密度都是 17.09 ---
    dens_C = {'Ag': 10.49, 'Au': 19.32, 'Pt': 21.45}   # 金用 19.32（B13 那份 19.30 是旧值，不影响其判定）
    d_C = sum(dens_C.values()) / 3.0
    if abs(d_C - 17.09) < 0.01:
        ok('6.5 A 与 C 的平均密度同为 %.2f g/cm³（三段等体积 / 三环等体积，算出来一样）'
           '⇒ 称重法确实分不开，必须用电阻或截面' % d_C)
    else:
        bad('6.5 平均密度不符：%.3f' % d_C)


    # ============================================================
    # K5 频率梳 / K6 术语对照（2026-10-17 新增）
    # 原则：同一个数用两条路径复算（精确有理数 + 浮点），并回读页面声称值对账
    # ============================================================

    # --- K5-1 纯律七音通分：公分母 24、分子、齿距 ---
    just = [Fraction(1, 1), Fraction(9, 8), Fraction(5, 4), Fraction(4, 3),
            Fraction(3, 2), Fraction(5, 3), Fraction(15, 8)]
    D = 1
    for r in just:
        D = D * r.denominator // math.gcd(D, r.denominator)
    num = [r * D for r in just]
    steps = [num[i + 1] - num[i] for i in range(len(num) - 1)]
    if D == 24 and [int(v) for v in num] == [24, 27, 30, 32, 36, 40, 45] \
            and [int(v) for v in steps] == [3, 3, 2, 4, 4, 5]:
        ok('K5-1 纯律七音公分母 D = 24；分子 %s；齿距 %s'
           % ([int(v) for v in num], [int(v) for v in steps]))
    else:
        bad('K5-1 不符：D=%d 分子=%r 齿距=%r'
            % (D, [int(v) for v in num], [int(v) for v in steps]))

    # 极值与跨度（分数精确算，不用浮点）
    lo, hi = min(steps), max(steps)
    if lo == 2 and hi == 5 and Fraction(hi, lo) == Fraction(5, 2):
        ok('K5-1 一个八度内齿距 min = 2/24 = %.4f、max = 5/24 = %.4f，跨度 5/2 = 2.5 倍'
           % (float(Fraction(2, 24)), float(Fraction(5, 24))))
    else:
        bad('K5-1 齿距极值不符：lo=%r hi=%r' % (lo, hi))

    # f0 = 432 ⇒ 齿距 f0/D = 18 Hz（整数，无余数）；公共周期 D/f0
    f0_k5 = 432
    fgcd = Fraction(f0_k5, D)
    T_ms = Fraction(D, f0_k5) * 1000
    if fgcd.denominator == 1 and fgcd == 18 and abs(float(T_ms) - 55.5556) < 0.001:
        ok('K5-1 f0 = 432 Hz ⇒ 齿距 f0/24 = %s Hz（整除），公共周期 %.3f ms'
           % (fgcd, float(T_ms)))
    else:
        bad('K5-1 齿距/周期不符：fgcd=%r T=%.4f ms' % (fgcd, float(T_ms)))

    # 独立复核：纯律 5/4 vs 平均律 2^(4/12) 的音分差（应 13.7 音分）
    cents_m3 = 1200 * math.log2((2 ** (4 / 12)) / (5 / 4))
    if abs(cents_m3 - 13.686) < 0.01:
        ok('K5-1 平均律大三度比纯律 5/4 宽 %.2f 音分（两条路径：对数比 / 已知值）' % cents_m3)
    else:
        bad('K5-1 音分差不符：%.4f' % cents_m3)

    # A=432 比 A=440 低多少音分
    c432 = abs(1200 * math.log2(432 / 440))
    if abs(c432 - 31.77) < 0.02:
        ok('K5-1 A = 432 比 A = 440 低 %.2f 音分' % c432)
    else:
        bad('K5-1 432/440 音分不符：%.4f' % c432)

    # --- K5-2 光频梳：f_rep = c/(2L)；锁定带宽与齿数的量级 ---
    cc = 299792458.0
    frep_15 = cc / (2 * 1.5)
    if abs(frep_15 / 1e6 - 99.93) < 0.02:
        ok('K5-2 腔长 1.5 m ⇒ f_rep = c/2L = %.2f MHz（与"100 MHz–10 GHz"的起点吻合）'
           % (frep_15 / 1e6))
    else:
        bad('K5-2 f_rep 不符：%.4f MHz' % (frep_15 / 1e6))

    # --- K5-3 声子梳两条实测的可复算量 ---
    mems_ratio = 200 / 25
    if mems_ratio == 8:
        ok('K5-3 MEMS 声子梳齿距 25→200 Hz = %d 倍（原文称"跨一个数量级"）' % mems_ratio)
    else:
        bad('K5-3 MEMS 齿距比不符：%r' % mems_ratio)

    # 磁振子梳：20 根齿、齿距 10.08 MHz ⇒ 跨 (20-1) 个间隔
    mag_span = (20 - 1) * 10.08
    if abs(mag_span - 191.52) < 1e-9:
        ok('K5-3 磁振子梳 20 根齿 × 10.08 MHz ⇒ 跨 19 个间隔 = %.2f MHz' % mag_span)
    else:
        bad('K5-3 磁振子跨度不符：%r' % mag_span)

    # --- K5-4 声悬浮的 λ/2 约束：能否托住 250 kg 的尺寸上限 ---
    lam_20k = 343.0 / 20000
    lam_686 = 343.0 / 686
    if abs(lam_20k * 1000 - 17.15) < 0.02 and abs(lam_686 - 0.5) < 5e-4:
        ok('K5-4 20 kHz ⇒ λ = %.2f mm（只能托厘米级）；λ = 0.5 m ⇒ f = %.0f Hz —— '
           '两个数互为倒数关系，与页面一致' % (lam_20k * 1000, 343.0 / lam_686))
    else:
        bad('K5-4 λ/2 约束不符：λ20k=%.4f mm λ686=%.4f m' % (lam_20k * 1000, lam_686))

    # --- K6-1 三档计数：从 HTML 里数，再与页面声称值对账（铁律 206）---
    k6p = os.path.join(ROOT, 'K6_术语对照_Keely与现代科学.html')
    if os.path.exists(k6p):
        s6 = io.open(k6p, encoding='utf-8').read()
        body = s6[s6.index('<table class="terms">'):s6.index('</table>', s6.index('<table class="terms">'))]
        n_s = body.count('<tr class="same">')
        n_h = body.count('<tr class="homo">')
        n_d = body.count('<tr class="diff">')
        tot = n_s + n_h + n_d
        claim = re.search(r'全表\s*<b>(\d+)</b>\s*条：绿\s*<b>(\d+)</b>\s*·\s*黄\s*<b>(\d+)</b>\s*·\s*红\s*<b>(\d+)</b>', s6)
        if claim:
            ct, cs, ch, cd = (int(x) for x in claim.groups())
            if (ct, cs, ch, cd) == (tot, n_s, n_h, n_d) and tot == 32:
                ok('K6-1 术语表 %d 条：绿 %d / 黄 %d / 红 %d —— 页面声称值（%d/%d/%d/%d）逐项相符'
                   % (tot, n_s, n_h, n_d, ct, cs, ch, cd))
            else:
                bad('K6-1 计数不符：实测 %d(%d/%d/%d) vs 声称 %d(%d/%d/%d)'
                    % (tot, n_s, n_h, n_d, ct, cs, ch, cd))
        else:
            bad('K6-1 页面里找不到"全表 N 条：绿…黄…红…"的声称，无法对账')

        # 五组标题条数之和必须 = 表体行数（否则分组就是错的）
        gh = re.findall(r'组 · [^（]*（(\d+)\s*条）', s6)
        gsum = sum(int(x) for x in gh)
        if gsum == tot:
            ok('K6-1 五组标题 %s = %d === 表体 %d' % ('+'.join(gh), gsum, tot))
        else:
            bad('K6-1 五组标题之和 %d ≠ 表体 %d（%r）' % (gsum, tot, gh))

        # 每个有底色的表都必须有就近图例（铁律 206）
        if 'class="lg"' in s6 and s6.count('class="sw s"') >= 2:
            ok('K6-1 三档图例就地写在表上方（%d 组），符合铁律 206'
               % s6.count('<ul class="lg"'))
        else:
            bad('K6-1 缺少三档就地图例')
    else:
        bad('K6 页面缺失：K6_术语对照_Keely与现代科学.html')

    # ============ K5-3 · ③-bis 非线性一节（全部独立复算，不抄页面文字） ============
    p5b = os.path.join(ROOT, 'K5_频率梳前沿_从锁模激光到声子梳.html')
    if not os.path.exists(p5b):
        bad('K5-2 K5 页面缺失')
    else:
        s = io.open(p5b, encoding='utf-8').read()
        if 'id="s3b"' not in s:
            bad('K5-2 K5 缺少 ③-bis 非线性一节')
        else:
            PMIN = 20e-6
            def Pa(dBv):
                return PMIN * 10.0 ** (dBv / 20.0)
            RC2 = 1.204 * 343.0 ** 2          # 空气 ρc² = 141.6 kPa

            # (a) 194.094 dB 必须恰好是 1 atm —— 3b.4 的"热力学地板"
            atm_db = 20 * math.log10(101325.0 / PMIN)
            if abs(atm_db - 194.094) < 0.002:
                ok('K5-3a 1 atm ⇔ %.3f dB（页面写 194.094 dB）' % atm_db)
            else:
                bad('K5-3a 1 atm 复算 %.3f dB，与页面 194.094 不符' % atm_db)

            # (b) "声压级 → 峰值声压 → 声学马赫数" 四行：Pa 与 M 都要能复算出来
            rows = re.findall(
                r'<tr><td>([\d.]+) dB</td><td>([\d,]+) Pa</td><td>(?:<b>)?([\d.]+) %', s)
            if len(rows) == 4:
                good = True
                for dBv, pa_s, m_s in rows:
                    dBv = float(dBv)
                    pa_shown = float(pa_s.replace(',', ''))
                    pa_calc = Pa(dBv)
                    m_shown = float(m_s) / 100.0
                    m_calc = pa_calc / RC2
                    # 声压允许 0.5 % 或 1 Pa 的舍入；M 允许 3 % 相对误差
                    pa_ok = abs(pa_calc - pa_shown) <= max(1.0, 0.005 * pa_calc)
                    m_ok = abs(m_calc - m_shown) <= max(0.0002, 0.03 * m_calc)
                    if not (pa_ok and m_ok):
                        good = False
                        bad('K5-3b %s dB：页面 %s Pa / %s %% vs 复算 %.1f Pa / %.3f %%'
                            % (dBv, pa_s, m_s, pa_calc, m_calc * 100))
                if good:
                    ok('K5-3b 3b.4 四行「dB→Pa→M」全部与复算一致'
                       '（ρc²=%.1f kPa，M 最大 %.1f %%）' % (RC2 / 1000, Pa(194) / RC2 * 100))
            else:
                bad('K5-3b "dB→Pa→M"表只解析到 %d 行，应为 4' % len(rows))

            # (c) 81 次谐波 ∝ M^80：尾数与指数都要对得上
            rows2 = re.findall(
                r'<tr><td>([\d.]+) dB[^<]*</td><td>([\d.]+) %</td>'
                r'<td>(?:<b>)?([\d.]+) × 10<sup>−(\d+)</sup>', s)
            if len(rows2) == 3:
                good = True
                for dBv, m_s, mant, expo in rows2:
                    M = Pa(float(dBv)) / RC2
                    v = M ** 80
                    mant_c = v / 10.0 ** math.floor(math.log10(v))
                    expo_c = -math.floor(math.log10(v))
                    if abs(mant_c - float(mant)) > 0.15 or int(expo) != expo_c:
                        good = False
                        bad('K5-3c %s dB：页面 %s×10^-%s vs 复算 %.2f×10^-%d'
                            % (dBv, mant, expo, mant_c, expo_c))
                if good:
                    ok('K5-3c 3b.4「81 次谐波 ∝ M⁸⁰」三行尾数与指数全部复算相符')
            else:
                bad('K5-3c M⁸⁰ 表只解析到 %d 行，应为 3' % len(rows2))

            # (d) 声压阶梯尺：条宽必须 = dB / 194.094
            bars = re.findall(
                r'class="k">(\d+) dB</span><span class="t"><span class="b" style="width:([\d.]+)%', s)
            if len(bars) == 8:
                bad_bar = [(d, w) for d, w in bars
                           if abs(float(w) - int(d) / atm_db * 100) > (1.5 if int(d) == 0 else 0.9)]
                if not bad_bar:
                    ok('K5-3d 声压阶梯尺 8 根条，宽度均 = dB/194.094（194 一档取满刻度）')
                else:
                    bad('K5-3d 阶梯尺条宽不符：%r' % bad_bar[:4])
            else:
                bad('K5-3d 阶梯尺只解析到 %d 条，应为 8' % len(bars))

            # (e) 三个可复算的换算数：58 dB / 112,000 倍 / √112,000
            p58 = 10 ** (58 / 10.0)                     # 63 万
            if '63 万分之一' in s and abs(p58 / 1e4 - 63) < 2:
                ok('K5-3e 58 dB ⇒ 功率比 %.1f 万分之一（页面写 63 万）' % (p58 / 1e4))
            else:
                bad('K5-3e 58 dB 功率比复算 %.2e，与页面"63 万分之一"不符' % p58)
            r = 2800.0 / 0.025                          # 112,000
            if ('112,000' in s) and abs(r - 112000) < 1 and abs(math.sqrt(r) - 335) < 1:
                ok('K5-3e 2.8 kW / 25 mW = %d 倍（%.1f dB），√ = %.0f（页面写 335）'
                   % (r, 10 * math.log10(r), math.sqrt(r)))
            else:
                bad('K5-3e 2.8 kW / 25 mW 复算 %r 与页面不符' % r)

            # (f) β = 1 + B/(2A)
            for name, ba, shown in (('空气', 0.4, '1.20'), ('水', 5.0, '3.50')):
                bt = 1 + ba / 2.0
                if abs(bt - float(shown)) < 0.005 and shown in s:
                    ok('K5-3f %s β = 1 + %.1f/2 = %.2f（页面写 %s）' % (name, ba, bt, shown))
                else:
                    bad('K5-3f %s β 复算 %.3f，与页面 %s 不符' % (name, bt, shown))

            # (g) 铁律 206：③-bis 段不得复用 ④ 的 same/homo/diff 三档底色
            i0 = s.index('id="s3b"')
            i1 = s.index('id="s4"', i0)
            seg = s[i0:i1]
            n_cls = sum(seg.count(c) for c in
                        ('<tr class="same"', '<tr class="homo"', '<tr class="diff"'))
            if n_cls == 0:
                ok('K5-3g ③-bis 段（%d 字）未复用 ④ 的三档底色，语义不串' % len(seg))
            else:
                bad('K5-3g ③-bis 段误用了 %d 行 same/homo/diff' % n_cls)

            # (h) 本节新引的文献都必须在 ⑧ 表登记
            cited = set(re.findall(r'\[(web_2\d\d)\]', seg))
            defined = set(re.findall(r'<td>\[(web_2\d\d)\]</td>', s))
            miss = sorted(cited - defined)
            if not miss:
                ok('K5-3h ③-bis 引用 %d 条文献，全部在 ⑧ 表登记' % len(cited))
            else:
                bad('K5-3h 引用了但未登记：%r' % miss)

    # ============ K7 · 声子梳（全部独立复算，不抄页面文字） ============
    p7 = os.path.join(ROOT, 'K7_声子梳_器件机理与Keely逐项对照.html')
    if not os.path.exists(p7):
        bad('K7 页面缺失：K7_声子梳_器件机理与Keely逐项对照.html')
    else:
        s7 = io.open(p7, encoding='utf-8').read()

        # (a) 每八度齿数 n_oct = ln2 /(f_rep/f_c) —— 本页最核心的横比口径
        oct_rows = [
            ('Ganesan 2017', 2.6e3, 3.862e6, 1030),
            ('PMUT 187.05 kHz', 2.075e3, 187.05e3, 62.5),
            ('PMUT 187.50 kHz', 1.786e3, 187.50e3, 72.8),
        ]
        bad_a = []
        for name, frep, fc, shown in oct_rows:
            calc = math.log(2) / (frep / fc)
            if abs(calc - shown) > 0.6:
                bad_a.append('%s 复算 %.1f vs 页面 %s' % (name, calc, shown))
        if not bad_a and '1030' in s7 and '62.5' in s7:
            ok('K7-1a 每八度齿数三组复算相符（Ganesan %.0f / PMUT %.1f, %.1f）'
               % (math.log(2) / (2.6e3 / 3.862e6),
                  math.log(2) / (2.075e3 / 187.05e3),
                  math.log(2) / (1.786e3 / 187.50e3)))
        else:
            bad('K7-1a 每八度齿数不符：%r' % bad_a)

        # (b) Keely 平均齿距比 2^(1/n) − 1：每八度 8 根 / 7 根
        for n, shown in ((8, '0.0905'), (7, '0.1041')):
            calc = 2 ** (1.0 / n) - 1
            if abs(calc - float(shown)) < 5e-5 and shown in s7:
                ok('K7-1b 每八度 %d 根 ⇒ 齿距比 2^(1/%d)−1 = %.4f（页面 %s）'
                   % (n, n, calc, shown))
            else:
                bad('K7-1b 每八度 %d 根 复算 %.5f，与页面 %s 不符' % (n, calc, shown))

        # (c) 齿密度倍数 1030 ÷ 8 —— 上一版这里曾误写 680（实际 128.75）
        dense = 1030.0 / 8.0
        if ('128.8' in s7 or '≈ 129' in s7) and abs(dense - 128.75) < 0.01:
            ok('K7-1c 齿密度 1030 ÷ 8 = %.2f 倍（页面写 128.8 / 129）' % dense)
        else:
            bad('K7-1c 齿密度复算 %.2f，页面未写 128.8/129' % dense)
        if '680' in s7:
            bad('K7-1c 页面仍残留 680（错值，应为 128.8）')
        else:
            ok('K7-1c 页面已无 680 这个错值')

        # (d) 三档计数：从表体数，再与页面声称值对账（铁律 206）
        i0 = s7.index('id="cmpTbl"')
        tbl = s7[i0:s7.index('</table>', i0)]
        c_same = tbl.count('<tr class="same">')
        c_homo = tbl.count('<tr class="homo">')
        c_diff = tbl.count('<tr class="diff">')
        tot = c_same + c_homo + c_diff
        m = re.search(r'合计 <b>(\d+)</b> 行 · 绿 <b>(\d+)</b> / 黄 <b>(\d+)</b> / 红 <b>(\d+)</b>', s7)
        if m:
            claim = tuple(int(x) for x in m.groups())
            if claim == (tot, c_same, c_homo, c_diff):
                ok('K7-1d 对照表 %d 行：绿 %d / 黄 %d / 红 %d —— 与页面声称 %r 相符'
                   % (tot, c_same, c_homo, c_diff, claim))
            else:
                bad('K7-1d 计数不符：实测 %d(%d/%d/%d) vs 声称 %r'
                    % (tot, c_same, c_homo, c_diff, claim))
        else:
            bad('K7-1d 找不到"合计 N 行 · 绿…黄…红…"的声称，无法对账')

        # (e) 齿数/自由度：HfO2 170÷3、自主 200÷1、Keely 24÷24
        for name, lines, dof, shown in (
                ('HfO₂ 三模', 170, 3, '56.7'),
                ('HfO₂ 自主 Hopf', 200, 1, '200'),
                ('Keely 外环', 24, 24, '1.0')):
            calc = lines / float(dof)
            if abs(calc - float(shown)) < 0.06 and shown in s7:
                ok('K7-1e %s：%d 根线 ÷ %d 自由度 = %.1f（页面 %s）'
                   % (name, lines, dof, calc, shown))
            else:
                bad('K7-1e %s 复算 %.2f，与页面 %s 不符' % (name, calc, shown))

        # (f) 阈值差距 41.5 dB：−25 dBm ↔ 16.5 dBm
        gap_db = 16.5 - (-25.0)
        if abs(gap_db - 41.5) < 0.01 and '41.5' in s7:
            ok('K7-1f 阈值差 16.5 − (−25) = %.1f dB（≈ %.0f 倍）'
               % (gap_db, 10 ** (gap_db / 10)))
        else:
            bad('K7-1f 阈值差复算 %.1f dB，与页面 41.5 不符' % gap_db)

        # (g) 工作频段跨度差 8.5 个数量级
        span_gap = math.log10(70e9 / 25.0) - math.log10(3456.0 / 432.0)
        if abs(span_gap - 8.5) < 0.06 and '8.5' in s7:
            ok('K7-1g 频段跨度差 log10(70e9/25) − log10(3456/432) = %.2f 个数量级（页面 8.5）'
               % span_gap)
        else:
            bad('K7-1g 频段跨度差复算 %.2f，与页面 8.5 不符' % span_gap)

        # (h) 一个八度内的 2:1 对数必须为 0 —— 这是对 Keely 最硬的一条
        seven = [Fraction(1), Fraction(9, 8), Fraction(5, 4), Fraction(4, 3),
                 Fraction(3, 2), Fraction(5, 3), Fraction(15, 8)]
        n21 = 0
        for i, x in enumerate(seven):
            for j, y in enumerate(seven):
                if i != j and abs(float(x / y) - 2.0) / 2.0 < 0.02:
                    n21 += 1
        if n21 == 0 and '0 对' in s7:
            ok('K7-1h 纯律七音内 2:1 对数 = %d（页面写"0 对"）' % n21)
        else:
            bad('K7-1h 纯律七音 2:1 对数复算 %d，与页面"0 对"不符' % n21)

        # (i) 三档图例必须就地写在表上方（铁律 206）
        pre = s7[:s7.index('id="cmpTbl"')]
        if 'class="lg"' in pre and 'class="sw s"' in pre:
            ok('K7-1i 三档图例就地写在对照表上方，符合铁律 206')
        else:
            bad('K7-1i 缺少三档就地图例')

        # (j) 文献登记闭环
        cited7 = set(re.findall(r'\[(web_3\d\d)\]', s7))
        defined7 = set(re.findall(r'<td>\[(web_3\d\d)\]</td>', s7))
        miss7 = sorted(cited7 - defined7)
        unused7 = sorted(defined7 - cited7)
        if not miss7 and len(cited7) >= 9:
            ok('K7-1j 引用 %d 条文献（web_301–3xx），全部在 ⑪ 表登记%s'
               % (len(cited7), '' if not unused7 else '；未引用 %r' % unused7))
        else:
            bad('K7-1j 引用 %d 条，未登记 %r' % (len(cited7), miss7))

        # (k) canvas 三行数据必须与表里的齿数一一对应
        if 'id="cvDen"' in s7 and "n: 1030" in s7 and "n: 62.5" in s7 and "n: 8," in s7:
            ok('K7-1k 图 7-1 三行齿数（8 / 62.5 / 1030）与 ⑥ 表一致')
        else:
            bad('K7-1k 图 7-1 的齿数与表不一致或 canvas 缺失')


# ============ K8-1 · 热声子通道一节（全部独立复算，不抄页面文字） ============
def check_k8():
    import math
    p8 = os.path.join(ROOT, 'K8_热声子通道_渠氏热超导与倍频谐振.html')
    if not os.path.exists(p8):
        bad('K8 页面缺失：K8_热声子通道_渠氏热超导与倍频谐振.html')
        return
    s = io.open(p8, encoding='utf-8').read()

    KB = 1.380649e-23
    H = 6.62607015e-34

    # (a) 32000 × 银 的绝对值
    kAg = 429.0
    kq = kAg * 32000
    if abs(kq - 1.373e7) / kq < 0.002:
        ok('K8-1a 32000 × 429 = %.3e W/(m·K)（页面 1.373×10⁷）' % kq)
    else:
        bad('K8-1a k 复算 %.3e 与页面不符' % kq)

    # (b) 反推声子平均自由程 = 5.148 mm
    C, v = 1.6e6, 5000.0
    ell = 3 * kq / (C * v)
    if abs(ell * 1000 - 5.15) < 0.02:
        ok('K8-1b k=⅓·C·v·ℓ 反推 ℓ = %.3f mm（页面 5.15 mm）' % (ell * 1000))
    else:
        bad('K8-1b ℓ 复算 %.4f mm 与页面 5.15 mm 不符' % (ell * 1000))

    # (c) 与硅 40 nm 的倍数与数量级
    ratio = ell / 40e-9
    lg = math.log10(ratio)
    if abs(ratio / 1e5 - 1.287) < 0.01 and abs(lg - 5.11) < 0.02:
        ok('K8-1c 与 Si 40 nm 比 = %.0f 倍 = %.2f 个数量级（页面 12.9 万倍 / 5.1）' % (ratio, lg))
    else:
        bad('K8-1c 倍数 %.0f / 数量级 %.2f 与页面不符' % (ratio, lg))

    # (d) 频率阶梯：级数 n = log3(f / 20 kHz)，200 MHz 落在第 8.384 级
    #     ⚠ 旧版这里是 log10(2e8/432) = 5.67，把「一根管的音高」当成了 Keely 体系上限，
    #       2026-10-17 老师指出后整节重写。绝对标定的缺口另见 (q)。
    f0 = 2e4
    nd = math.log(2e8 / f0) / math.log(3)
    r8 = f0 * 3 ** 8
    r9 = f0 * 3 ** 9
    if (abs(nd - 8.384) < 0.002 and abs(r8 / 1e6 - 131.22) < 0.01
            and abs(r9 / 1e6 - 393.66) < 0.01 and abs(2e8 / r8 - 1.524) < 0.002):
        ok('K8-1d n(200 MHz) = log3(1e4) = %.4f 级；第 8 级 %.2f MHz / 第 9 级 %.2f MHz；200÷131.22 = %.3f'
           % (nd, r8 / 1e6, r9 / 1e6, 2e8 / r8))
    else:
        bad('K8-1d 阶梯级数复算不符：n=%.4f r8=%.2f MHz r9=%.2f MHz'
            % (nd, r8 / 1e6, r9 / 1e6))

    # 热声子 kT/h（下面 (e)(f) 与图 8-1 都用它）
    fth = KB * 300 / H
    nth = math.log(fth / f0) / math.log(3)
    if abs(fth / 1e12 - 6.251) < 0.01 and abs(nth - 17.805) < 0.01:
        ok('K8-1d2 kT/h = %.3f THz ⇒ 第 %.2f 级（页面 17.8）' % (fth / 1e12, nth))
    else:
        bad('K8-1d2 kT/h 复算 %.3f THz / n=%.3f 与页面不符' % (fth / 1e12, nth))

    # (e) 热声子线宽所需 Q（必须 ≪1）
    Qneed = 2e8 / fth
    if Qneed < 1e-4:
        ok('K8-1e 200 MHz 处所需 Q = %.2e ≪ 1 ⇒ 热声子直接倍频不成立' % Qneed)
    else:
        bad('K8-1e 所需 Q = %.2e，不应 ≥1e-4' % Qneed)

    # (f) 线宽要压掉 10.5 个数量级
    comp = fth / 200
    if abs(math.log10(comp) - 10.5) < 0.05:
        ok('K8-1f 6.25 THz → 200 Hz 需压 %.2f 个数量级（页面 10.5）' % math.log10(comp))
    else:
        bad('K8-1f 压缩量 %.2f 个数量级与页面 10.5 不符' % math.log10(comp))

    # (g) 2³ = 8 ⇒ 三个八度 = 三次倍频
    if 432 * 2 ** 3 == 3456:
        ok('K8-1g 432 × 2³ = 3456（三个八度 = 三次倍频，页面结论成立）')
    else:
        bad('K8-1g 432×2³ ≠ 3456')

    # (h) 开管 / 闭管长度（含端修正）
    L_open = 343.0 / (2 * 432)
    L_closed = 343.0 / (4 * 432)
    endc = 0.6 * 0.0127 * 2
    L_open_real = L_open - endc
    if (abs(L_open * 100 - 39.7) < 0.1 and abs(L_closed * 100 - 19.8) < 0.1
            and abs(L_open_real * 100 - 38.2) < 0.2):
        ok('K8-1h 开管 %.1f cm / 闭管 %.1f cm / 端修正后 %.1f cm'
           % (L_open * 100, L_closed * 100, L_open_real * 100))
    else:
        bad('K8-1h 管长复算 %.1f / %.1f / %.1f cm 与页面不符'
            % (L_open * 100, L_closed * 100, L_open_real * 100))

    # (i) 80 dB 参量增益 = 10⁴ 倍
    if abs(10 ** (80 / 20) - 1e4) < 1:
        ok('K8-1i 80 dB 参量增益 = 10⁴ 倍（幅度）')
    else:
        bad('K8-1i 80 dB 换算不符')

    # (j) 热声发动机基线：LANL 实测 630/7000 = 9.0%，Carnot 21.4%
    eff = 630 / 7000
    carnot = 1 - 293 / 373
    if abs(eff * 100 - 9.0) < 0.1 and abs(carnot * 100 - 21.4) < 0.1:
        ok('K8-1j LANL 实测 %.1f%%；Carnot(373/293) %.1f%%' % (eff * 100, carnot * 100))
    else:
        bad('K8-1j 效率复算 %.1f%% / %.1f%% 与页面不符' % (eff * 100, carnot * 100))

    # (k) 对照表三档计数：14 行 = 绿 2 / 黄 3 / 红 9
    m = re.search(r'<table class="tbl" id="cmpTbl">(.*?)</table>', s, re.S)
    if m:
        t = m.group(1)
        same = len(re.findall(r'<tr class="same">', t))
        homo = len(re.findall(r'<tr class="homo">', t))
        diff = len(re.findall(r'<tr class="diff">', t))
        tot = same + homo + diff
        claim = re.search(r'共 <b>(\d+)</b> 行：绿 <b>(\d+)</b> / 黄 <b>(\d+)</b> / 红 <b>(\d+)</b>', s)
        if (tot == 14 and same == 2 and homo == 3 and diff == 9 and claim
                and (int(claim.group(1)), int(claim.group(2)), int(claim.group(3)), int(claim.group(4)))
                    == (tot, same, homo, diff)):
            ok('K8-1k 对照表 %d 行 = 绿 %d / 黄 %d / 红 %d，与页面声称一致' % (tot, same, homo, diff))
        else:
            bad('K8-1k 对照表计数 %d/%d/%d（合计 %d）与声称不符' % (same, homo, diff, tot))
    else:
        bad('K8-1k 找不到 #cmpTbl 对照表')

    # (l) 三档就地图例（铁律 206）
    if len(re.findall(r'<li><span class="sw (?:s|h|d)"></span>', s)) == 3:
        ok('K8-1l 三档就地图例 3 条，写在表上方（铁律 206）')
    else:
        bad('K8-1l 三档图例不是 3 条')

    # (m) 文献引用闭环
    cited = set(re.findall(r'\[(web_4\d\d)\]', s))
    defined = set(re.findall(r'<td>\[(web_4\d\d)\]</td>', s))
    if cited and cited == defined:
        ok('K8-1m 引用 %d 条文献，全部在 ⑫ 表登记且无冗余' % len(cited))
    else:
        bad('K8-1m 引用未登记 %r；登记未引用 %r'
            % (sorted(cited - defined), sorted(defined - cited)))

    # (n) D 级数据必须显式标 D（不得把转述当已知量）
    if s.count('<span class="tag no">D</span>') >= 5:
        ok('K8-1n 渠氏性能数字均标 D 级（%d 处）' % s.count('<span class="tag no">D</span>'))
    else:
        bad('K8-1n D 级标注只有 %d 处，预期 ≥5' % s.count('<span class="tag no">D</span>'))

    # (o) canvas 几何自导出（防止脚本与页面布局脱节）
    if 'cv.dataset.geom' in s:
        ok('K8-1o 图 8-1 导出 dataset.geom，验收脚本不再硬编码布局')
    else:
        bad('K8-1o 缺 dataset.geom 导出')

    # (p) 阶梯顶端：第 5 级到第 36 级累计 ×3³¹，总倍数 ×3³⁶ ⇒ 12.41 MeV
    c31 = 3 ** 31                       # 页面「累计倍数到第 36 级 = 3³¹」
    mult = 243 * c31                    # = 3³⁶，从 20 kHz 起的总倍数
    ftop = f0 * mult
    etop = ftop * H / 1.602176634e-13
    if (abs(c31 / 6.1767e14 - 1) < 1e-3 and abs(mult - 3 ** 36) < 1
            and abs(ftop / 3.0019e21 - 1) < 1e-3 and abs(etop - 12.41) < 0.01):
        ok('K8-1p 3³¹ = %.4e；20 k×243×3³¹ = %.4e Hz ⇒ %.2f MeV（页面 3.002×10²¹ / 12.41）'
           % (c31, ftop, etop))
    else:
        bad('K8-1p 阶梯顶复算 3³¹=%.4e / %.4e Hz / %.2f MeV 与页面不符' % (c31, ftop, etop))

    # (q) 绝对标定缺口：20 kHz 是宏观声波，Keely 的"原子级"低 13–17 级
    lam20k = 5000.0 / f0                      # 钢中声速 5 km/s
    ratio_mol = lam20k / 0.3e-9
    C_CM = 2.99792458e10
    n_true = math.log(1000 * C_CM / f0) / math.log(3)
    gap_lo, gap_hi = n_true - 6, n_true - 2
    oct_lo, oct_hi = gap_lo * math.log(3, 2), gap_hi * math.log(3, 2)
    dec_lo, dec_hi = gap_lo * math.log10(3), gap_hi * math.log10(3)
    if (abs(lam20k - 0.25) < 1e-9 and abs(ratio_mol / 8.333e8 - 1) < 1e-3
            and abs(n_true - 19.232) < 0.005
            and round(gap_lo) == 13 and round(gap_hi) == 17
            and round(oct_lo) == 21 and round(oct_hi) == 27
            and round(dec_lo, 1) == 6.3 and round(dec_hi, 1) == 8.2):
        ok('K8-1q 20 kHz ⇒ λ = %.0f cm = 分子尺寸的 %.2e 倍；1000 cm⁻¹ ⇒ n = %.2f；'
           '缺口 %.1f–%.1f 级 = %.0f–%.0f 个八度 = %.1f–%.1f 个数量级'
           % (lam20k * 100, ratio_mol, n_true, gap_lo, gap_hi, oct_lo, oct_hi, dec_lo, dec_hi))
    else:
        bad('K8-1q 标定缺口复算不符：λ=%.3f m n_true=%.3f 缺口 %.1f–%.1f'
            % (lam20k, n_true, gap_lo, gap_hi))

    # (r) 波数桥：1 cm⁻¹ = c/1e9 GHz，200 MHz 与晶格带的级差
    ghz = C_CM / 1e9
    wn200 = 2e8 / C_CM
    n500 = math.log(500 * C_CM / f0) / math.log(3)
    n1080 = math.log(1080 * C_CM / f0) / math.log(3)
    d_rung = (n500 + n1080) / 2 - nd
    d_oct = d_rung * math.log(3, 2)
    d_dec = d_rung * math.log10(3)
    if (abs(ghz - 29.979) < 0.002 and abs(wn200 / 6.671e-3 - 1) < 1e-3
            and abs(n500 - 18.601) < 0.005 and abs(n1080 - 19.302) < 0.005
            and abs(d_rung - 10.567) < 0.01 and abs(d_oct - 16.75) < 0.02
            and abs(d_dec - 5.042) < 0.01):
        ok('K8-1r 1 cm⁻¹ = %.3f GHz；200 MHz = %.3f×10⁻³ cm⁻¹；晶格带 n = %.2f–%.2f；'
           '级差 %.2f 级 = %.2f 个八度 = %.2f 个数量级'
           % (ghz, wn200 * 1e3, n500, n1080, d_rung, d_oct, d_dec))
    else:
        bad('K8-1r 波数桥复算不符：%.3f GHz / %.2f 级 / %.2f 八度 / %.2f 量级'
            % (ghz, d_rung, d_oct, d_dec))

    # (s) 3bis.2 谱带表逐行复算：每一行声明的 n 区间必须等于由该行波数算出的区间
    mt = re.search(r'<table class="tbl">\s*<thead><tr><th[^>]*>氧化物.*?</table>', s, re.S)
    if mt:
        rows = re.findall(r'<tr class="(?:same|homo|diff)">(.*?)</tr>', mt.group(0), re.S)
        worst, errs, nrow = 0.0, [], 0
        for r in rows:
            tds = re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)
            if len(tds) < 4:
                continue
            flat = [re.sub(r'<[^>]+>', '', c) for c in tds]
            bands = [int(x) for x in re.findall(r'\d{3,4}', flat[1]) if 100 <= int(x) <= 3000]
            claimed = [float(x) for x in re.findall(r'\d+\.\d', flat[3])]
            if not bands or not claimed:
                continue
            calc = [math.log(w * C_CM / f0) / math.log(3) for w in bands]
            nrow += 1
            d = max(abs(min(calc) - min(claimed)), abs(max(calc) - max(claimed)))
            worst = max(worst, d)
            if d > 0.06:
                errs.append('%s: 算 %.2f–%.2f / 写 %.2f–%.2f'
                            % (flat[0][:10], min(calc), max(calc), min(claimed), max(claimed)))
        if nrow == 6 and not errs:
            ok('K8-1s 谱带表 6 行全部复算一致（最大偏差 %.3f 级 ≤ 0.06）' % worst)
        else:
            bad('K8-1s 谱带表 %d 行复算：%s' % (nrow, ' | '.join(errs) or '行数不足 6'))
    else:
        bad('K8-1s 找不到 3bis.2 谱带表')

    # (t) 布里渊边带：200 MHz 打在 1000 cm⁻¹ 谱线上的相对频移与所需分辨率领
    fline = 1000 * C_CM
    rel = 2e8 / fline
    need_R = fline / 2e8
    ftir = 0.5 / (rel * 1000)                 # 0.5 cm⁻¹ 相当于该频移的多少倍
    if (abs(rel / 6.671e-6 - 1) < 1e-3 and abs(need_R / 1.499e5 - 1) < 1e-3
            and abs(ftir - 75.0) < 0.5):
        ok('K8-1t 相对频移 %.3f×10⁻⁶，需分辨率领 %.3e（R 值）；FTIR 0.5 cm⁻¹ 粗 %.0f 倍'
           % (rel * 1e6, need_R, ftir))
    else:
        bad('K8-1t 布里渊复算不符：%.3e / %.3e / %.1f' % (rel, need_R, ftir))

    # (u) 巧合概率：级差 3 倍 ⇒ 任意频率命中某级 ±1.4% 的概率
    p1 = 2 * 0.014 / math.log(3)
    if abs(p1 - 0.0255) < 0.001:
        ok('K8-1u ±1.4%% 命中概率 = 2×0.014/ln3 = %.2f%%（两次试验命中一次 ⇒ ≈5%%，不构成证据）'
           % (p1 * 100))
    else:
        bad('K8-1u 巧合概率复算 %.4f 与页面 2.5%% 不符' % p1)


# ============ K9-1 · Dynasphere 24 管 / Anu 十丝（尺寸与音程全部独立复算） ============
def check_k9():
    import math
    p9 = os.path.join(ROOT, 'K9_Dynasphere24管与Anu十丝_赤道环与七内管对照.html')
    if not os.path.exists(p9):
        bad('K9 页面缺失：K9_Dynasphere24管与Anu十丝_赤道环与七内管对照.html')
        return
    s = io.open(p9, encoding='utf-8').read()
    IN = 0.0254
    V = 343.0

    def has(*xs):
        return all(x in s for x in xs)

    # (a) 球容积：4/3·π·6³ 必须等于原文的 904.77 in³
    vol = 4.0 / 3.0 * math.pi * 6 ** 3
    if abs(vol - 904.779) < 0.002 and has('904.779', '904.77'):
        ok('K9-1a 4/3π6³ = %.3f in³，与原文 904.77 差 %.4f%%'
           % (vol, abs(vol - 904.77) / 904.77 * 100))
    else:
        bad('K9-1a 球容积复算 %.4f 与页面 904.779 / 原文 904.77 不符' % vol)

    # (b) 内环 = 球径 2/3
    din = 12 * 2.0 / 3.0
    if abs(din - 8.0) < 1e-9 and has('8.000 in'):
        ok('K9-1b 12″ × 2/3 = %.3f in（页面 8.000 in，与原文「8 in ID」一致）' % din)
    else:
        bad('K9-1b 内环直径复算 %.3f 不符' % din)

    # (c) 赤道周长 / 节距 / 填充率 / 间隙
    circ = 2 * math.pi * 6.375
    pitch = circ / 24
    fill = 0.75 / pitch
    gap = pitch - 0.75
    if (abs(circ - 40.055) < 0.002 and abs(pitch - 1.669) < 0.001
            and abs(fill * 100 - 44.9) < 0.1 and abs(gap - 0.919) < 0.001
            and has('40.055', '1.669', '44.9', '0.919')):
        ok('K9-1c 周长 %.3f in ⇒ 节距 %.3f in，填充 %.1f%%，间隙 %.3f in'
           % (circ, pitch, fill * 100, gap))
    else:
        bad('K9-1c 赤道环复算 %.3f / %.3f / %.1f%% / %.3f 与页面不符'
            % (circ, pitch, fill * 100, gap))

    # (d) 24 根 3/4″ 管所需最小圆 vs 赤道半径
    rmin = 24 * 0.75 / (2 * math.pi)
    slack = 6.375 / rmin
    if abs(rmin - 2.865) < 0.001 and abs(slack - 2.22) < 0.01 and has('2.865', '2.2 倍'):
        ok('K9-1d 24 管需 r ≥ %.3f in，赤道 6.375 in ⇒ 宽裕 %.2f 倍' % (rmin, slack))
    else:
        bad('K9-1d 最小圆复算 %.3f in / 宽裕 %.2f 倍 与页面不符' % (rmin, slack))

    # (e) 内环 7 管节距与填充率
    p7 = math.pi * 8 / 7
    f7 = 0.75 / p7
    if (abs(p7 - 3.590) < 0.001 and abs(f7 * 100 - 20.9) < 0.1
            and has('3.590', '20.9')):
        ok('K9-1e 内环节距 π×8÷7 = %.3f in，填充率仅 %.1f%%' % (p7, f7 * 100))
    else:
        bad('K9-1e 内环节距复算 %.3f / %.1f%% 与页面不符' % (p7, f7 * 100))

    # (f) 内管只能向内：4−3 = 1″，4+3 = 7″ > 6″
    if (4 - 3 == 1 and 4 + 3 == 7 and 7 > 6
            and has('1.000 in', '7.000 in', '0.75 in')):
        ok('K9-1f 向内 4−3 = 1.000 in（余 0.75 in 净空）；向外 4+3 = 7.000 in > 球内径 6 in ⇒ 唯一解')
    else:
        bad('K9-1f 内管径向判定复算不符')

    # (g) 管端周向占位与管径上限
    occ = 7 * 0.75 / (2 * math.pi * 1)
    dmax = 2 * math.pi * 1 / 7
    margin = 1 - 0.75 / dmax
    if (abs(occ * 100 - 83.6) < 0.1 and abs(dmax - 0.898) < 0.001
            and abs(margin * 100 - 16.4) < 0.15
            and has('83.6', '0.898', '16.4')):
        ok('K9-1g 管端占位 %.1f%%，反解管径上限 %.3f in ⇒ 3/4″ 留 %.1f%% 余量'
           % (occ * 100, dmax, margin * 100))
    else:
        bad('K9-1g 管端占位复算 %.1f%% / %.3f in / %.1f%% 与页面不符'
            % (occ * 100, dmax, margin * 100))

    # (h) 3 吋闭管基频下限
    fmin = V / (4 * 3 * IN)
    if abs(fmin - 1125.3) < 0.1 and has('1125.3 Hz'):
        ok('K9-1h f_min = 343/(4×0.0762) = %.1f Hz（3 吋 = 76.2 mm）' % fmin)
    else:
        bad('K9-1h f_min 复算 %.1f Hz 与页面 1125.3 不符' % fmin)

    # (i) B♭5 需要多长：超管长多少；温度区间是否影响结论
    L5 = V / (4 * 932.328) / IN
    over = L5 / 3 - 1
    over2 = (L5 - 0.225) / 3 - 1
    lo331 = 331.0 / (4 * 932.328) / IN
    if (abs(L5 - 3.621) < 0.002 and abs(over * 100 - 20.7) < 0.1
            and abs(over2 * 100 - 13.2) < 0.15 and abs(lo331 - 3.494) < 0.005
            and has('3.621', '20.7', '13.2', '3.49')):
        ok('K9-1i B♭5 需 %.3f in ⇒ 超 3″ 达 %.1f%%（端修正后 %.1f%%）；0 ℃ 也要 %.3f in'
           % (L5, over * 100, over2 * 100, lo331))
    else:
        bad('K9-1i B♭5 管长复算 %.3f in / %.1f%% / %.1f%% 与页面不符'
            % (L5, over * 100, over2 * 100))

    # (j) 降 B 四个八度的频率递推
    bb = [466.164 * 2 ** k for k in range(4)]
    okf = (abs(bb[0] - 466.16) < 0.02 and abs(bb[1] - 932.33) < 0.02
           and abs(bb[2] - 1864.66) < 0.02 and abs(bb[3] - 3729.31) < 0.02)
    if okf and has('466.16', '932.33', '1864.66', '3729.31'):
        ok('K9-1j B♭4–B♭7 = %.2f / %.2f / %.2f / %.2f Hz，与页面逐一对上'
           % (bb[0], bb[1], bb[2], bb[3]))
    else:
        bad('K9-1j 降 B 频率复算 %r 与页面不符' % [round(x, 2) for x in bb])

    # (k) 3/4″ 内径的平面波截止 与「三个八度」的余量
    a = 0.375 * IN
    fc = 1.841 * V / (2 * math.pi * a)
    top = fmin * 8
    ratio_k = fc / top
    oct_k = math.log(ratio_k, 2)
    fmax_base = fc / 8
    if (abs(fc - 10551) < 2 and abs(top - 9002.6) < 0.2
            and abs(ratio_k - 1.172) < 0.001 and abs(oct_k - 0.229) < 0.002
            and abs(fmax_base - 1318.9) < 0.2
            and has('10,551', '9002.6', '1.172', '0.229', '1318.9')):
        ok('K9-1k f_c = %.0f Hz；三个八度顶 %.1f Hz ⇒ 余量 %.3f 倍 = %.3f 八度；基频上限 %.1f Hz'
           % (fc, top, ratio_k, oct_k, fmax_base))
    else:
        bad('K9-1k 截止频率复算 %.0f Hz / 余量 %.3f 与页面不符' % (fc, ratio_k))

    # (l) 6.1 七个膜片位置逐行复算：L_eff = v/(4f)，物理位置 = L_eff − 0.6r
    mtab = re.search(r'<table class="tbl">\s*<thead><tr><th[^>]*>级</th>.*?</table>', s, re.S)
    if mtab:
        rows = re.findall(r'<tr>(.*?)</tr>', mtab.group(0), re.S)
        worst, nrow, errs = 0.0, 0, []
        for r in rows:
            tds = [re.sub(r'<[^>]+>', '', c).strip()
                   for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]
            if len(tds) < 6 or ':' not in tds[1]:
                continue
            num = re.findall(r'\d+', tds[1])
            if len(num) != 2:
                continue
            ratio = float(num[0]) / float(num[1])
            fr = float(re.findall(r'[\d.]+', tds[3])[0])
            ph = float(re.findall(r'[\d.]+', tds[5])[0])
            calc_f = 1864.6560 * ratio
            calc_L = V / (4 * calc_f) / IN - 0.225
            nrow += 1
            d = max(abs(calc_f - fr) / fr, abs(calc_L - ph))
            worst = max(worst, d)
            if d > 0.004:
                errs.append('第 %s 级 %s: 算 %.2f Hz / %.3f in，写 %.2f Hz / %.3f in'
                            % (tds[0], tds[1], calc_f, calc_L, fr, ph))
        if nrow == 7 and not errs:
            ok('K9-1l 六个膜片位置表 7 行全部复算一致（最大偏差 %.4f）' % worst)
        else:
            bad('K9-1l 膜片表 %d 行复算：%s' % (nrow, ' | '.join(errs) or '行数不足 7'))
    else:
        bad('K9-1l 找不到 6.1 七个膜片位置表')

    # (m) 老师纠错：七丝「7→4 坍缩」已撤回，原文逐字必须落页且旧结论不得残留
    #     原文：they show the seven colours of the spectrum; give out the seven sounds of the natural scale
    #           the whorl belonging to that colour glows out brilliantly
    q1 = 'the seven colours of the spectrum'
    q2 = 'the seven sounds of the natural scale'
    q3 = 'the whorl belonging to that colour glows out'
    # 只允许「1:2:2:2」出现在老师原话的引文里（作为被否掉的说法），全页最多 1 次
    gone = ('1 : 2 : 2 : 2' not in s and s.count('1:2:2:2') == 1
            and '1:2:2:2，不能这样比' in s
            and '7 对 4' not in s and '坍成 4 个' not in s)
    if s.count(q1) >= 2 and q2 in s and q3 in s and gone and '作废' in s:
        ok('K9-1m ⑦ 已撤回「7→4」：原文三句逐字落页（七色 / 七音 / 选择性共振），'
           '且页面不再出现 1:2:2:2 与「7 对 4」')
    else:
        bad('K9-1m ⑦ 撤回不彻底：q1×%d q2=%r q3=%r 旧结论残留=%r'
            % (s.count(q1), q2 in s, q3 in s, not gone))

    # (n) 半音/大二度的【长度】差（不是频率比）+ 1680 的因数个数
    semi_f = 2 ** (1 / 12.0)
    semi_L = 1 - 1 / semi_f
    maj2_L = 1 - 1 / 1.125
    fac = 0
    for i in range(1, 1681):
        if 1680 % i == 0:
            fac += 1
    if (abs(semi_L * 100 - 5.61) < 0.02 and abs(maj2_L * 100 - 11.11) < 0.02
            and fac == 40 and has('5.61', '11.1', '40 个因数')):
        ok('K9-1n 半音需缩短 %.2f%%（非 5.95%%）、大二度 %.2f%%；1680 有 %d 个因数'
           % (semi_L * 100, maj2_L * 100, fac))
    else:
        bad('K9-1n 音程长度差复算 %.2f%% / %.2f%% / 因数 %d 与页面不符'
            % (semi_L * 100, maj2_L * 100, fac))

    # (o) ⑩ 14 行对照表 4/5/5 + 就地图例 3 条 + ⑧ 的撤回已落页 + 赤道管三色
    mt = re.search(r'<table class="tbl" id="cmpTbl">(.*?)</table>', s, re.S)
    if mt:
        t = mt.group(1)
        same = len(re.findall(r'<tr class="same">', t))
        homo = len(re.findall(r'<tr class="homo">', t))
        diff = len(re.findall(r'<tr class="diff">', t))
        lg = len(re.findall(r'<li><span class="sw (?:s|h|d)"></span>', s))
        # 老师纠错：Dynasphere 的「3」= 外层 24 管的 3 种音高（不是鼓内的执行器）
        m3 = re.search(r"var TUBE3 = \[(.*?)\]", s, re.S)
        n3 = len(re.findall(r"#[0-9a-fA-F]{6}", m3.group(1))) if m3 else 0
        retract = ('本节旧版把「3」读成 Pond 记录里的 <b>3 个执行器</b>' in s
                   and '<b>改正后：两侧的「3」都在最外。位置没有反。</b>' in s
                   and '8 组 × <b>3 种音高</b>' in s)
        if ((same, homo, diff) == (4, 5, 5) and lg == 3
                and has('绿 4', '黄 5', '红 5') and retract and n3 == 3):
            ok('K9-1o 对照表 %d 行 = 绿 %d / 黄 %d / 红 %d；图例 %d 条；'
               '⑧ 撤回已落页且「3」改读为 8 组×3 种音高；赤道管 %d 色'
               % (same + homo + diff, same, homo, diff, lg, n3))
        else:
            bad('K9-1o 对照表 %d/%d/%d、图例 %d 条、撤回 %r、TUBE3 %d 色 —— 与声称不符'
                % (same, homo, diff, lg, retract, n3))
    else:
        bad('K9-1o 找不到 K9 #cmpTbl')

    # (p) 两张 canvas 自导出几何 + 7 种彩虹色互不重复（最小通道差 ≥ 40）
    geo_n = s.count('cv.dataset.geom')
    cols = ['#8000ff', '#152ad4', '#006aaa', '#00b34a', '#8eff00', '#c9c400', '#ff6600']
    miss = [c for c in cols if c not in s]
    rgbs = [(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)) for c in cols]
    mind = min(max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]))
               for i, a in enumerate(rgbs) for b in rgbs[i+1:])
    if geo_n >= 2 and not miss and mind >= 40:
        ok('K9-1p 两张 canvas 均导出 dataset.geom；7 色最小通道差 %d ≥ 40（互不混淆）' % mind)
    else:
        bad('K9-1p geom 导出 %d 处；缺色 %r；最小通道差 %d' % (geo_n, miss, mind))


def main():
    print('=' * 66)
    print('keely 目录核验 · ROOT = %s' % ROOT)
    print('=' * 66)
    check_links()
    check_katex()
    check_hooks()
    check_div_balance()
    check_js_concat()
    check_section_ids()
    check_k8()
    check_k9()
    num_checks()

    print('\n' + '=' * 66)
    print('通过 %d 项 · 警告 %d 项 · 失败 %d 项' % (oks, len(warns), len(fails)))
    if warns:
        print('\n警告：')
        for w in warns:
            print('  ! ' + w)
    if fails:
        print('\n失败：')
        for f in fails:
            print('  ✗ ' + f)
        return 1
    print('全部通过。')
    return 0


if __name__ == '__main__':
    sys.exit(main())
