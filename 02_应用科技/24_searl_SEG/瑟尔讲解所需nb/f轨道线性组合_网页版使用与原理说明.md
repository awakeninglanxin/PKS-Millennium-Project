# 4f 轨道与实线性组合（Linear Combinations of f Orbitals） —— 网页版使用与原理说明

> 复刻自 `f轨道LinearCombinationsOfFOrbitals-author.nb`，单文件、零外部依赖，浏览器直接打开。

## 一、数学与复刻要点

|+m⟩ ± |−m⟩ = 实线性组合；m=0…3，蓝=Re>0、红=Re<0、绿=Im>0、棕=Im<0

AOFtn[3,"ml",m,θ,φ] 与 AOFtn[3,"lc",n,θ,φ] 逐字取自原版 Initialization；球面 r=|AOFtn|，四色按实部/虚部符号着色。

## 二、参数与操作

| 参数 | 范围 | 默认 | 说明 |
|---|---|---|---|
| `absm` | 0 ~ 3 | 1 | |m| |
| `sign` | 1,2 | 1 | 线性组合符号 |
| `part` | lc,ml | lc | 显示模式 |

预设按钮一键切到原版/典型参数；「播放」推进动画进度（默认不循环）；
「底色」切换白/深，「线框」切换着色/线框；GIF 文件名含全部变参，保证命名单射性。

## 三、验收

- 独立黄金基准 `ref.py`（与网页 `math.js` 不同算法）+ 桩测 + 真机在线对拍
- 逐像素 z-buffer + 四点 Neutral 柔光（3D 页）：消除画家算法误遮挡与 Lambert 背光死黑
- 独立 GIF 解码器逐帧核验（唯一帧、无空帧、非背景占比）
