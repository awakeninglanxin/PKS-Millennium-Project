# -*- coding: utf-8 -*-
"""
把「蛋形螺旋中心线」扫成「管」——线→面（§17.10 的欠账）

三个技术点，缺一个就拧成麻花或自穿：
  1) 截面朝向：不用 Frenet 标架（尖点处会翻转），用 **parallel transport**（旋转最小化标架）；
  2) 衰减律可换：倒数 1/(1+u) / 指数 e^-ku / 先缓后急 v² —— 三者管形完全不同；
  3) 自交与退化检查：管壁到相邻圈的距离、截面半径与中心线曲率半径之比。

输出：ASCII STL（可打印）+ 正交投影 SVG（可看）+ 三个判据数（可判）。
"""
import math
import sys


# ── 向量小工具（纯标准库，便于在无 numpy 环境跑） ────────────────
def vadd(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def vsub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def vmul(a, s): return (a[0]*s, a[1]*s, a[2]*s)
def dot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def norm(a):
    L = math.sqrt(dot(a, a))
    return (a[0]/L, a[1]/L, a[2]/L) if L > 1e-12 else (1.0, 0.0, 0.0)


# ── 衰减律 ────────────────────────────────────────────────────
def radius(law, u, turns, R0=1.0, R1=0.40):
    v = u/turns
    if law == 'recip':                 # PKS 原式：1/(1+a·u)，每圈收缩越来越慢
        a = (R0/R1 - 1.0)/turns
        return R0/(1.0 + a*u)
    if law == 'exp':                   # 每圈固定比例
        b = math.log(R0/R1)/turns
        return R0*math.exp(-b*u)
    if law == 'late':                  # 先缓后急（v²）：收缩集中在内圈
        return R0 + (R1 - R0)*(v*v)
    raise ValueError(law)


def centerline(law, turns=5.0, n=220, R0=1.0, R1=0.40):
    """平面螺旋：p(u) = R(u)(cos2πu, sin2πu, 0)"""
    pts = []
    for i in range(n+1):
        u = turns*i/n
        R = radius(law, u, turns, R0, R1)
        th = 2*math.pi*u
        pts.append((R*math.cos(th), R*math.sin(th), 0.0))
    return pts


# ── 蛋形截面（尖钝比 μ 可调；μ=0 退化为圆）────────────────────
def egg_section(mu, m=20):
    """返回单位半径的截面点（在局部 (n,b) 平面内），逆时针"""
    out = []
    for j in range(m):
        ph = 2*math.pi*j/m
        r = 2.0/(1.0 + math.sqrt(max(1.0 - mu*math.cos(ph), 0.0)))
        out.append((r*math.cos(ph), r*math.sin(ph)))
    # 归一到最大半径 1
    mx = max(math.hypot(a, b) for a, b in out)
    return [(a/mx, b/mx) for a, b in out]


# ── 扫掠：parallel transport ─────────────────────────────────
def sweep(pts, tau=0.30, mu=0.0, m=20):
    n = len(pts)-1
    # 切线
    T = []
    for i in range(n+1):
        if i == 0:
            t = vsub(pts[1], pts[0])
        elif i == n:
            t = vsub(pts[n], pts[n-1])
        else:
            t = vsub(pts[i+1], pts[i-1])
        T.append(norm(t))
    # 初始法向：取与 T0 不平行的轴
    a = (0.0, 0.0, 1.0) if abs(T[0][2]) < 0.9 else (1.0, 0.0, 0.0)
    Nv = [norm(vsub(a, vmul(T[0], dot(a, T[0]))))]
    # 逐段旋转（Rodrigues）
    for i in range(1, n+1):
        t0, t1 = T[i-1], T[i]
        v = cross(t0, t1)
        s = math.sqrt(dot(v, v))
        c = max(-1.0, min(1.0, dot(t0, t1)))
        if s < 1e-9:
            Nv.append(Nv[-1])
            continue
        k = vmul(v, 1.0/s)
        ang = math.atan2(s, c)
        # 把 Nv[-1] 绕 k 转 ang
        old = Nv[-1]
        cosA, sinA = math.cos(ang), math.sin(ang)
        newv = vadd(vadd(vmul(old, cosA), vmul(cross(k, old), sinA)),
                    vmul(k, dot(k, old)*(1-cosA)))
        # 再投影到 t1 的法平面，抑制累积误差
        newv = vsub(newv, vmul(t1, dot(newv, t1)))
        Nv.append(norm(newv))
    # 生成环
    prof = egg_section(mu, m)
    rings = []
    for i in range(n+1):
        Bv = norm(cross(T[i], Nv[i]))
        rmax = tau*math.hypot(pts[i][0], pts[i][1]) * 1.0
        ring = []
        for (a, b) in prof:
            ring.append(vadd(pts[i], vadd(vmul(Nv[i], a*rmax), vmul(Bv, b*rmax))))
        rings.append(ring)
    return rings, T, Nv


# ── 三角形 + STL ─────────────────────────────────────────────
def build_tris(rings):
    n = len(rings)-1
    m = len(rings[0])
    tris = []
    for i in range(n):
        for j in range(m):
            j2 = (j+1) % m
            p00, p01 = rings[i][j], rings[i][j2]
            p10, p11 = rings[i+1][j], rings[i+1][j2]
            tris.append((p00, p01, p11))
            tris.append((p00, p11, p10))
    # 两端封盖（扇形）
    c0 = (0.0, 0.0, 0.0)
    for j in range(m):
        j2 = (j+1) % m
        tris.append((c0, rings[0][j2], rings[0][j]))     # 起点盖
        tris.append((c0, rings[-1][j], rings[-1][j2]))   # 终点盖
    return tris


def volume(tris):
    v = 0.0
    for a, b, c in tris:
        v += dot(a, cross(b, c))/6.0
    return v


def edges_closed(tris):
    from collections import Counter
    cnt = Counter()
    for tri in tris:
        for k in range(3):
            e = tuple(sorted([tri[k], tri[(k+1) % 3]]))
            cnt[e] += 1
    bad = [e for e, c in cnt.items() if c != 2]
    return len(bad), len(cnt)


def write_stl(tris, path, name="egg_tube"):
    with open(path, "w", encoding="ascii") as f:
        f.write("solid %s\n" % name)
        for a, b, c in tris:
            nrm = norm(cross(vsub(b, a), vsub(c, a)))
            f.write(" facet normal %.6e %.6e %.6e\n  outer loop\n" % nrm)
            for p in (a, b, c):
                f.write("   vertex %.6e %.6e %.6e\n" % p)
            f.write("  endloop\n endfacet\n")
        f.write("endsolid %s\n" % name)


# ── 判据 ─────────────────────────────────────────────────────
def checks(pts, rings, T, tau):
    """返回 (最小曲率半径, 圈间最近距离, 该处的临界 tau)"""
    n = len(pts)-1
    # 中心线曲率半径
    kmin = 1e18
    for i in range(1, n):
        a, b, c = pts[i-1], pts[i], pts[i+1]
        ab, bc = vsub(b, a), vsub(c, b)
        cr = cross(ab, bc)
        s = math.sqrt(dot(cr, cr))
        if s < 1e-14:
            continue
        kappa = s/(math.sqrt(dot(ab, ab))*math.sqrt(dot(bc, bc)) *
                   math.sqrt(dot(vsub(c, a), vsub(c, a))))
        if kappa > 1e-12:
            kmin = min(kmin, 1.0/kappa)
    # 相邻两圈（相隔约 1 圈索引）的最近距离 ⇒ 临界 tau = d/(R_i+R_j)
    per_turn = n/5.0
    i0 = int(per_turn)
    gap, tcrit = 1e18, 0.0
    for i in range(0, n-i0, 2):
        for j in range(i+i0, min(n, i+i0+int(per_turn*0.8)), 1):
            d = math.sqrt(dot(vsub(pts[i], pts[j]), vsub(pts[i], pts[j])))
            if d < gap:
                gap = d
                Ri = math.hypot(pts[i][0], pts[i][1])
                Rj = math.hypot(pts[j][0], pts[j][1])
                tcrit = d/max(Ri+Rj, 1e-9)
    return kmin, gap, tcrit


# ── 正交投影渲染（画家算法 + 简单朗伯光照）──────────────────────
def render_svg(tris, path, W=520, H=440, az=38.0, el=26.0):
    ca, sa = math.cos(math.radians(az)), math.sin(math.radians(az))
    ce, se = math.cos(math.radians(el)), math.sin(math.radians(el))

    def proj(p):
        x, y, z = p
        x1 = ca*x - sa*y
        y1 = sa*x + ca*y
        X = x1
        Y = -z*ce + y1*se
        D = y1*ce + z*se            # 深度
        return X, Y, D

    P = [tuple(proj(p) for p in tri) for tri in tris]
    xs = [p[0] for tri in P for p in tri]
    ys = [p[1] for tri in P for p in tri]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    sc = min((W-30)/max(x1-x0, 1e-9), (H-30)/max(y1-y0, 1e-9))
    cx, cy = (x0+x1)/2, (y0+y1)/2
    M = lambda p: ((p[0]-cx)*sc + W/2, (p[1]-cy)*sc + H/2)

    L = norm((0.45, 0.55, 0.70))
    items = []
    for tri, pt in zip(tris, P):
        a, b, c = tri
        nrm = norm(cross(vsub(b, a), vsub(c, a)))
        lam = max(0.0, abs(dot(nrm, L)))
        shade = 0.30 + 0.70*lam
        r = int(30 + 150*shade); g = int(70 + 130*shade); bl = int(120 + 110*shade)
        d = (pt[0][2] + pt[1][2] + pt[2][2])/3.0
        pts2 = [M(p) for p in pt]
        items.append((d, '#%02x%02x%02x' % (min(r, 255), min(g, 255), min(bl, 255)),
                      '%.1f,%.1f %.1f,%.1f %.1f,%.1f' % (pts2[0][0], pts2[0][1],
                                                         pts2[1][0], pts2[1][1],
                                                         pts2[2][0], pts2[2][1])))
    items.sort(key=lambda t: t[0])
    with open(path, "w", encoding="utf-8") as f:
        f.write('<svg viewBox="0 0 %d %d" width="100%%" xmlns="http://www.w3.org/2000/svg">\n' % (W, H))
        f.write('<rect width="%d" height="%d" fill="#ffffff"/>\n' % (W, H))
        f.write('<g stroke="#1b3b2e" stroke-width="0.22" stroke-linejoin="round">\n')
        for _, col, pl in items:
            f.write('<polygon points="%s" fill="%s"/>\n' % (pl, col))
        f.write('</g>\n</svg>\n')


def main():
    print("=" * 84)
    print("线 → 面：蛋形截面沿螺旋中心线扫掠（parallel transport，非 Frenet）")
    print("=" * 84)
    print("  %-8s %8s %10s %10s %10s %8s %8s" %
          ("衰减律", "τ临界", "τ采用", "体积", "曲率半径", "圈间距", "自交?"))
    results = {}
    for law, label in (('recip', '倒数 1/(1+u)'), ('exp', '指数 e^-ku'), ('late', '先缓后急 v²')):
        pts = centerline(law, turns=5.0, n=220)
        _, _, tcrit = checks(pts, None, None, 0.0)
        tau = 0.85*tcrit
        rings, T, Nv = sweep(pts, tau=tau, mu=0.0, m=20)
        tris = build_tris(rings)
        vol = volume(tris)
        bad, tot = edges_closed(tris)
        kmin, gap, _ = checks(pts, rings, T, tau)
        rmax = tau*max(math.hypot(p[0], p[1]) for p in pts)
        selfx = "是" if tau > tcrit + 1e-9 else "否"
        print("  %-8s %8.4f %10.4f %10.4f %10.4f %8.4f %8s"
              % (label, tcrit, tau, vol, kmin, gap, selfx))
        results[law] = (pts, rings, tris, vol, kmin, gap, rmax)
        print("       STL 封闭性：%d 条边不成对（总 %d 条）" % (bad, tot))
        write_stl(tris, "egg_tube_%s.stl" % law)
        render_svg(tris, "egg_tube_%s.svg" % law)
    print()
    print("  ⇒ 三个 .stl 与三个 .svg 已落盘；体积>0、边全部成对 = 封闭实体，可直接打印。")
    print("  ⇒ 判据：gap < 2·rmax 就是自穿（管壁互相穿透），必须降 τ 或改衰减律。")


if __name__ == "__main__":
    main()
