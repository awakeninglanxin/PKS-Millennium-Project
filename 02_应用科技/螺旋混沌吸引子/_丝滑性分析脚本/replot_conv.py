# -*- coding: utf-8 -*-
"""用已保存的数值重绘收敛判别图（修正字形）"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.style.use("dark_background")
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

T = r"C:\Users\ThinkPad\AppData\Local\Temp"
dts = np.load(T + r"\conv_dts.npy")
od = np.load(T + r"\conv_od.npy")
nd = np.load(T + r"\conv_nd.npy")

fig, axes = plt.subplots(1, 2, figsize=(15.5, 6.0), dpi=140)
fig.patch.set_facecolor("black")

ax = axes[0]
ax.set_facecolor("#07070c")
ax.loglog(dts, od[:, 0], "o-", color="#ff2f5e", lw=2.4, ms=8, label="原版（硬 clip + 投影）  max")
ax.loglog(dts, od[:, 1], "s--", color="#ff8fa8", lw=1.6, ms=6, label="原版  p99.9")
ax.loglog(dts, nd[:, 0], "o-", color="#00d5ff", lw=2.4, ms=8, label="解析版（C∞）  max")
ax.loglog(dts, nd[:, 1], "s--", color="#7fe6ff", lw=1.6, ms=6, label="解析版  p99.9")
ax.loglog(dts, nd[0, 0] * (dts / dts[0]), ":", color="#ffd447", lw=1.8, label="斜率 1 参考线（转角正比于 dt）")

ax.axhline(od[:, 0].mean(), color="#ff2f5e", lw=1.0, ls=":", alpha=0.5)
ax.annotate("原版：与 dt 无关\n（46 ~ 76 度之间乱跳）\n=> 真折角，dt->0 也不消失",
            xy=(dts[3], od[3, 0]), xytext=(dts[1] * 1.05, 3.2), fontsize=9.5, color="#ff2f5e",
            arrowprops=dict(arrowstyle="->", color="#ff2f5e"))
ax.annotate("解析版：严格正比于 dt\n（收敛比 1.85 / 1.96 / 1.99）\n=> 纯离散残差，dt->0 时归零",
            xy=(dts[2], nd[2, 0]), xytext=(dts[0] * 0.40, 0.95), fontsize=9.5, color="#00d5ff",
            arrowprops=dict(arrowstyle="->", color="#00d5ff"))

ax.set_xlabel("RK4 步长  dt", fontsize=11)
ax.set_ylabel("单步转角（度，log）", fontsize=11)
ax.set_title("① 最大单步转角 随 dt 的收敛性\n判定：正比于 dt = 光滑；与 dt 无关 = 真折角",
             fontsize=12, fontweight="bold")
ax.grid(alpha=0.25, which="both")
ax.legend(fontsize=9, loc="upper right", framealpha=0.3)
ax.set_ylim(0.3, 160)

ax = axes[1]
ax.set_facecolor("#07070c")
items = ["sgn(z) 不连续\n(rho=0.05 处 vz 跳变)", "F 两端 clip 折角\n(钝端 ΔF′)",
         "F 两端 clip 折角\n(尖端 ΔF′)", "硬跳变次数\n(clip + 投影)"]
before = [12.106, 3.20, 2.03, 1011.0]
after = [3.07e-7, 2.15e-3, 7.87e-2, 0.0]
y = np.arange(len(items))[::-1]
ax.barh(y + 0.19, before, height=0.36, color="#ff2f5e", label="原版")
ax.barh(y - 0.19, np.maximum(after, 1e-8), height=0.36, color="#00d5ff", label="解析版（C∞）")
ax.set_yticks(y); ax.set_yticklabels(items, fontsize=9.5)
ax.set_xscale("log"); ax.set_xlim(1e-8, 5e3)
ax.set_xlabel("跳变 / 残差幅度（log）", fontsize=11)
ax.set_title("② 四处破绽的幅度：原版 vs 解析版\n（解析版 1e-7 / 1e-3 量级均为有限差分误差，非真跳变）",
             fontsize=12, fontweight="bold")
ax.grid(alpha=0.25, axis="x", which="both")
ax.legend(fontsize=9.5, loc="lower right", framealpha=0.3)
for yy, b, a in zip(y, before, after):
    ax.text(b * 1.25, yy + 0.19, "%.3g" % b, va="center", fontsize=8.5, color="#ff8fa8")
    ax.text(max(a, 1e-8) * 1.25, yy - 0.19, "%.3g" % a, va="center", fontsize=8.5, color="#7fe6ff")

plt.suptitle("黄金极限蛋外鞘吸引子  ·  丝滑性（C∞）判别报告", fontsize=14, fontweight="bold", y=1.01)
plt.tight_layout()
out = r"D:\AAA我的文件\螺旋混沌吸引子\黄金极限蛋外鞘_丝滑性判别.png"
plt.savefig(out, dpi=140, bbox_inches="tight", facecolor="black")
print("saved", out)
