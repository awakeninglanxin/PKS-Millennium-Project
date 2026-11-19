# -*- coding: utf-8 -*-
"""可靠的取景测定：低 zoom 下量物体像素包围盒 -> 反推刚好放得下的 zoom。
   原理：正交投影下缩放比与 zoom 成正比，故 bbox 尺寸 ∝ zoom。"""
import importlib.util, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC = r"D:\AAA我的文件\螺旋混沌吸引子\halo_egg_morph.py"
spec = importlib.util.spec_from_file_location("mm", SRC)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

ZC, L = 1.6806, 6.0215
RECT = dict(left=0.005, right=0.995, top=0.90, bottom=0.02)
DPI = 100
FIGSZ = 8.6

m.M.set(0.0); X0, Y0, Z0 = m.integrate()
m.M.set(0.5); X5, Y5, Z5 = m.integrate()
m.M.set(1.0); X1, Y1, Z1 = m.integrate()

def shot(X, Y, Z, zoom):
    fig = plt.figure(figsize=(FIGSZ, FIGSZ), dpi=DPI)
    fig.patch.set_facecolor("black")
    ax = fig.add_subplot(111, projection="3d"); ax.set_facecolor("black")
    ax.set_xlim(-L, L); ax.set_ylim(-L, L); ax.set_zlim(ZC - L, ZC + L)
    ax.set_box_aspect((1, 1, 1), zoom=zoom)
    ax.set_proj_type("ortho"); ax.view_init(elev=m.ELEV_ISO, azim=45.0)
    ax.set_axis_off()
    m.egg_shell(ax); m.trajectories(ax, X, Y, Z, Z[0] > 0); m.disc(ax); m.core(ax)
    fig.subplots_adjust(**RECT)
    fig.canvas.draw()
    b = np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()
    plt.close(fig)
    return b

W = H = int(FIGSZ * DPI)
# 坐标区像素矩形（figure 坐标 -> 像素, y 轴向下）
AX_X0, AX_X1 = RECT["left"] * W, RECT["right"] * W
AX_Y0, AX_Y1 = (1 - RECT["top"]) * H, (1 - RECT["bottom"]) * H
ax_ctr = (0.5 * (AX_X0 + AX_X1), 0.5 * (AX_Y0 + AX_Y1))
print("坐标区像素: x[%.0f,%.0f] y[%.0f,%.0f]  中心=(%.0f,%.0f)"
      % (AX_X0, AX_X1, AX_Y0, AX_Y1, *ax_ctr))

z0 = 1.0
print("\nλ      bbox@zoom1(w×h)        半宽/半高      反推 zoom(留白 4%)")
best = 9.9
for tag, (X, Y, Z) in (("λ=0.0 球", (X0, Y0, Z0)), ("λ=0.5 中", (X5, Y5, Z5)), ("λ=1.0 蛋", (X1, Y1, Z1))):
    b = shot(X, Y, Z, z0)
    g = b.max(axis=2) > 26
    ys, xs = np.nonzero(g)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    # 相对坐标区中心的半宽/半高（像素）
    hw = max(abs(x0 - ax_ctr[0]), abs(x1 - ax_ctr[0])) / z0
    hh = max(abs(y0 - ax_ctr[1]), abs(y1 - ax_ctr[1])) / z0
    avail_hw = 0.5 * (AX_X1 - AX_X0)
    avail_hh = 0.5 * (AX_Y1 - AX_Y0)
    z_fit = min(avail_hw / hw, avail_hh / hh) * 0.96
    best = min(best, z_fit)
    print("%-8s %4d×%-4d            hw=%.1f hh=%.1f   %.3f"
          % (tag, x1 - x0 + 1, y1 - y0 + 1, hw, hh, z_fit))
print("\n全局安全 ZOOM = %.3f   -> 采用 %.2f" % (best, round(best, 2)))
print("坐标区可用半宽=%.1f 半高=%.1f 像素" % (avail_hw, avail_hh))
