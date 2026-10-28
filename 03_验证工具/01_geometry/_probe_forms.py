# -*- coding: utf-8 -*-
"""探测：6 种公式各自的分支到底长什么样（用于确定正确的取用方式）"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from egg_curve import EggParams, EggCurve
from egg_analytic import kE_GOLDEN
from egg_variations import EggVariationGenerator

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

PHI = (1 + np.sqrt(5)) / 2
KE = kE_GOLDEN
ep = EggParams(1.0, KE)
ec = EggCurve(ep)
print('z0=%.6f sin_a=%.6f cos_a=%.6f alpha=%.4f' % (ep.z0, ep.sin_a, ep.cos_a, np.degrees(ep.alpha)))
print('t_tip,t_blunt =', ec._find_t_roots())

phi = np.linspace(0, 2*np.pi, 2001)
xp, yp, xm, ym = ec.parametric_form(phi)
for nm, X, Y in [('plus', xp, yp), ('minus', xm, ym)]:
    fin = np.isfinite(X) & np.isfinite(Y)
    print(f'{nm}: finite {fin.sum()}/{len(X)}  x[{np.nanmin(X):.4f},{np.nanmax(X):.4f}] '
          f'y[{np.nanmin(Y):.4f},{np.nanmax(Y):.4f}]  |r|max={np.nanmax(np.hypot(X,Y)):.3f}')

g = EggVariationGenerator(num_points=2001)
t = np.linspace(0, 2*np.pi, 2001)
xb = g.x_func(t, PHI, 1/PHI)
yb = g.y_func(t, PHI, 1/PHI, 1.0, 1/PHI)
print('B raw: x[%.4f,%.4f] y[%.4f,%.4f]' % (xb.min(), xb.max(), yb.min(), yb.max()))

fig, axs = plt.subplots(2, 3, figsize=(16, 10))
ax = axs[0,0]; ax.plot(phi, xp, lw=1, label='x_plus'); ax.plot(phi, yp, lw=1, label='y_plus')
ax.set_title('A2 plus vs phi'); ax.legend(); ax.grid(alpha=.3); ax.set_ylim(-5,5)
ax = axs[0,1]
r = np.hypot(xp, yp); ax.plot(phi, r, lw=1, color='r'); ax.set_title('A2 |r|'); ax.grid(alpha=.3); ax.set_ylim(0,20)
ax = axs[0,2]; ax.plot(xp, yp, '.', ms=1); ax.set_title('A2 (x_plus,y_plus)'); ax.grid(alpha=.3); ax.set_aspect('equal')
ax = axs[1,0]; ax.plot(xm, ym, '.', ms=1, color='g'); ax.set_title('C (x_minus,y_minus)'); ax.grid(alpha=.3); ax.set_aspect('equal')
ax = axs[1,1]
xm2, ym2 = ym, -xm
ax.plot(xm2, ym2, '.', ms=1, color='m'); ax.set_title('C swap: x=y_m, y=-x_m'); ax.grid(alpha=.3); ax.set_aspect('equal')
ax = axs[1,2]; ax.plot(xb, -yb, '.', ms=1, color='b'); ax.set_title('B (x, -y)'); ax.grid(alpha=.3); ax.set_aspect('equal')
plt.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_probe_forms.png')
plt.savefig(out, dpi=110); print('saved', out)
