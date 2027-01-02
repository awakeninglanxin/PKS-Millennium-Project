# Banchoff 克莱因瓶（Banchoff’s Klein Bottle） —— 网页版使用与原理说明

> 复刻自 `球内驻波模拟动态实时图BanchoffsKleinBottle.nb`，单文件、零外部依赖，浏览器直接打开。

## 一、数学与复刻要点

x=(cos(u/c)cos(u/b))(a+cos v)+(sin(u/b)sin v)cos v；y=(sin(u/c)cos(u/b))(a+cos v)+(sin(u/b)sin v)cos v；z=−sin(u/b)(a+cos v)+cos(u/b)sin v cos v

原版 ParametricPlot3D 逐字复刻；黄金基准用复指数螺旋形式独立互验。

## 二、参数与操作

| 参数 | 范围 | 默认 | 说明 |
|---|---|---|---|
| `a` | 1 ~ 10 | 3 | 参数 a |
| `b` | 1 ~ 5 | 2 | 参数 b |
| `c` | 1 ~ 5 | 1 | 参数 c |

预设按钮一键切到原版/典型参数；「播放」推进动画进度（默认不循环）；
「底色」切换白/深，「线框」切换着色/线框；GIF 文件名含全部变参，保证命名单射性。

## 三、验收

- 独立黄金基准 `ref.py`（与网页 `math.js` 不同算法）+ 桩测 + 真机在线对拍
- 逐像素 z-buffer + 四点 Neutral 柔光（3D 页）：消除画家算法误遮挡与 Lambert 背光死黑
- 独立 GIF 解码器逐帧核验（唯一帧、无空帧、非背景占比）
