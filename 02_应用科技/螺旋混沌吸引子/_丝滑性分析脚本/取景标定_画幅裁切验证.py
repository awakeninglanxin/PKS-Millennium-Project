# -*- coding: utf-8 -*-
"""验证器：按真实画幅几何渲染，检查内容是否触到"坐标区边界"（触及=被裁）。
   同时输出每个面板的可用半宽/半高 与 内容实测半宽/半高 的余量。"""
import importlib.util, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC = r"D:\AAA我的文件\螺旋混沌吸引子\halo_egg_morph.py"
spec = importlib.util.spec_from_file_location("mm", SRC)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

STATES = {}
for lam in (0.0, 0.5, 1.0):
    m.M.set(lam); STATES[lam] = m.integrate()

def build(figsize, dpi, adjust, ncols):
    fig = plt.figure(figsize=figsize, dpi=dpi); fig.patch.set_facecolor("black")
    axes = []
    for n, lam in enumerate(sorted(STATES)):
        X, Y, Z = STATES[lam]
        ax = fig.add_subplot(1, ncols, n + 1, projection="3d"); ax.set_facecolor("black")
        m.render(ax, X, Y, Z, Z[0] > 0, 45.0)
        axes.append(ax)
    fig.subplots_adjust(**adjust)
    return fig, axes

def check(tag, figsize, dpi, adjust, ncols=3):
    fig, axes = build(figsize, dpi, adjust, ncols)
    fig.canvas.draw()
    buf = np.asarray(fig.canvas.buffer_rgba())[..., :3]
    g = buf.max(axis=2)
    print("\n=== %s  figsize=%s dpi=%d" % (tag, figsize, dpi))
    for ax, lam in zip(axes, sorted(STATES)):
        bb = ax.get_window_extent()
        H, W = g.shape
        x0, x1 = int(bb.x0) + 2, int(bb.x1) - 2
        y0, y1 = H - int(bb.y1) + 2, H - int(bb.y0) - 2      # 像素 y 向下
        pad = 3
        sub = g[max(y0, 0):y1, max(x0, 0):x1]
        edges = [sub[:pad, :].max(), sub[-pad:, :].max(),
                 sub[:, :pad].max(), sub[:, -pad:].max()]
        # 内容 bbox（相对坐标区中心）
        gs = sub > 26
        ys, xs = np.nonzero(gs)
        cx, cy = sub.shape[1] / 2, sub.shape[0] / 2
        hw = max(abs(xs.min() - cx), abs(xs.max() - cx))
        hh = max(abs(ys.min() - cy), abs(ys.max() - cy))
        flag = "⚠️触边(疑裁切)" if max(edges) > 26 else "✅ 未触边"
        print("  λ=%.2f  坐标区 %dx%d  边亮点 max=%3d  %s   内容半宽 %.0f/%.0f(%.0f%%) 半高 %.0f/%.0f(%.0f%%)"
              % (lam, sub.shape[1], sub.shape[0], max(edges), flag,
                 hw, cx, 100 * hw / cx, hh, cy, 100 * hh / cy))
    plt.close(fig)

check("主画幅(视频帧)", (8.6, 8.6), 140,
      dict(left=0.005, right=0.995, top=0.90, bottom=0.02), ncols=3)
check("三态对照(当前)", (24.0, 9.0), 120,
      dict(left=0.002, right=0.998, top=0.905, bottom=0.005, wspace=0.03), ncols=3)
check("三态对照(方形面板)", (24.9, 9.0), 120,
      dict(left=0.002, right=0.998, top=0.905, bottom=0.005, wspace=0.03), ncols=3)
