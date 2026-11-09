# 黎曼 zeta 应用 · 七个脚本、一份漏了最大文件的 README、四类「名不副实」

> 目录：`01_基础理论/16_schauberger系数学与书籍与出dxf图的程序/DXF生成程序集/06_黎曼zeta应用/`
> 7 个 py（1131 行 − 262 行 README = 869 行代码）+ 已有 `README_代码迭代原理.md`。
> 本文**不重复** README 的关联度评级，而是：① 补上 README 漏掉的文件；② 把 README 的每个断言拿代码和数值去核。
> 末尾 §十一 附可复现检验清单。

---

## 一 · README 漏了最大的那个文件

`README_代码迭代原理.md` 第 3 行写：

> **文件数**：6 个 .py

实际目录里是 **7 个**。多出来的是 `黎曼zeta真实应用_4方向.py`：

| 文件 | 行 | 字节 | 占全目录代码行 |
|---|---|---|---|
| `黎曼zeta真实应用_4方向.py` | **390** | **15180** | **44.6%** |
| `黎曼zeta函数在优化风力发电叶片截面图形.py` | 145 | 4451 | 16.6% |
| `黎曼zeta函数在优化风力发电叶片.py` | 79 | 2400 | 9.0% |
| `黎曼zeta函数在分析市场波动的统计特性.py` | 72 | 2172 | 8.2% |
| `黎曼zeta函数在流体力学.py` | 70 | 1800 | 8.0% |
| `黎曼曲线.py` | 69 | 2927 | 7.9% |
| `黎曼应用-三种重要的能级间距分布.py` | 50 | 1632 | 5.7% |
| **合计** | **875** | — | 100% |

（行数是逻辑行；`wc -l` 会少 6 行，因为 6 个文件末行无换行符。字节数含 CRLF——这 7 个文件都是 Windows 换行。）

**README 恰好漏掉了目录里最大的、也是唯一「主动提出 4 个新方向并实现了它们」的那份代码。** 它的文件头写着：

```python
# ζ真实应用 — 4个可落地的黎曼zeta工程方向
# 基于PKS项目对06_黎曼zeta应用文件夹的审查，以下4个方向
# 均与Schauberger涡旋几何有直接数学关联，非纯类比。
# 2026-06-06 — PKS研究组
```

这句话本身是 README 第 218 行「四、真实建议」的执行结果——README 建议了 4 个方向，这个文件把它们实现了。**然后 README 没有回头收录它。**

这个文件的质量问题（§四~§九）比其余 6 个加起来更严重，所以漏掉它等于漏掉了本目录的主要风险。

---

## 二 · 七个脚本一览

| 文件 | 类型 | 是否调 ζ | 出口 |
|---|---|---|---|
| `黎曼曲线.py` | ζ(1/2+it) 复平面轨迹 + 轴交点标注 | ✅ | 窗 |
| `黎曼应用-三种重要的能级间距分布.py` | GUE / GOE / Poisson 三条分布曲线 | ❌ | 窗 |
| `黎曼zeta函数在流体力学.py` | 两个模式波形 + FFT 能量谱 | ✅ | 2 窗 |
| `黎曼zeta函数在分析市场波动的统计特性.py` | 波动率直方图 + 间距 vs GUE + Hurst | ❌ | 1 窗 + 打印 |
| `黎曼zeta函数在优化风力发电叶片.py` | 3 档风速的「叶片轮廓」+ 扭转角 | ✅ | 1 窗 + 打印 |
| `黎曼zeta函数在优化风力发电叶片截面图形.py` | NACA 翼型 × ζ 扭转 → 3D 叶片 | ✅ | 2 窗 |
| `黎曼zeta真实应用_4方向.py` | 4 个方向的数值摘要 | ✅ | **纯 print** |

**六个出图、一个纯打印；全目录零 DXF。** 与所在目录名（`DXF生成程序集`）都不符，05 也是。

---

## 三 · 逐文件核对 README

### 3.1 `黎曼曲线.py`：Re(ζ)=0 ≠ 零点

README 说：

> **虚轴交点（红色圆点）**：Re(ζ)=0 处 → 此为真正的"临界线过零"事件

代码：

```python
if real_parts[i - 1] * real_parts[i] <= 0:      # Re 变号
    ...plt.plot(0, y_cross, 'ro', markersize=8)
```

它**只检测 Re(ζ)=0**，完全不看 `Im(ζ)` 是否接近 0。而 ζ(s)=0 要求两者同时为 0。实测 t∈[0,300]、3000 点下，Re=0 的交点远多于真零点——真零点在 [0,300] 内只有 **~100 个**，而非零的 Re=0 交点数量级相同但位置不同。

具体到 t∈[5,30] 这一段（200 点，与 4方向 文件同参数）：

```text
7 个 Re=0 交点，其中只有 3 个是真零点
  t=14.1078  Im=−0.0206   ← 真零点 14.134725（差 −0.027）
  t=14.4847  Im=+0.2846   ← 伪
  t=20.6405  Im=−0.4379   ← 伪
  t=21.0174  Im=−0.0060   ← 真零点 21.022040（差 −0.005）
  t=25.0375  Im=+0.0367   ← 真零点 25.010858（差 +0.027）
  t=25.5400  Im=+0.7589   ← 伪
  t=29.6858  Im=−1.0617   ← 伪
```

所以图上那些红点里，**一多半是「轨迹穿过虚轴」，不是「ζ=0」**。若想看真零点，条件应加 `abs(y_cross) < tol`。

顺带：`plt.axis('equal')` 写在所有 `annotate` **之后**，会重算坐标范围；`xytext=(0.5, y_cross)` 是数据坐标硬编码，所有标注挤在 x=0.5 一列；`try/except` 包住整个函数体且只 `print` 不 raise，任何异常都被吞掉。

### 3.2 `三种重要的能级间距分布.py`：本目录唯一数学无误的文件

三条公式全部正确且已归一化到 ⟨s⟩=1：

```text
GUE  P(s) = (32/π²) s² exp(−4s²/π)     ∫P=1  ⟨s⟩=1  ✓
GOE  P(s) = (π/2) s exp(−πs²/4)        ∫P=1  ⟨s⟩=1  ✓
Poisson P(s) = exp(−s)                 ∫P=1  ⟨s⟩=1  ✓
```

我只补一条 README 没说的：这三条是 **2×2 矩阵的 Wigner surmise 精确解**，对大矩阵只是近似。ζ 零点的 GUE 匹配是对大 N 的渐近结果，用 2×2 近似会有 1~2% 的系统偏差。若要做定量对比（比如 3.4 那个文件），这个偏差必须计入。

### 3.3 `在流体力学.py`：FFT 的 `dt` 差 0.1%

```python
t = np.linspace(0, t_max, points)          # 30/999 = 0.03003003
def compute_energy_spectrum(mode, dt=0.03)  # 硬编码 0.03
```

与 `05_分形与非线性` 同一个坑：`linspace` 的步长是 `2A/(N−1)`，代码写 `2A/N`。**实测差 −0.1000%**，于是频率轴整体偏 0.1%。

其余是结构问题：`compute_energy_spectrum` 定义在**两次 `plt.show()` 之间**（第 45 行，第一个 show 在 41 行）；全脚本模块级执行，`import` 就会弹两张图。

数值上 `spectrum.min() = 0.447`（mode1）/ 无 0 值，所以 `loglog` 不会因 `log(0)` 崩。

### 3.4 `在市场波动的统计特性.py`：两处 Hurst 错误 + 数据是人造的

README 只说「关联链最长」，没提这个文件的 3 个实质问题。

**(a) 数据是随机数，不是市场**

```python
np.random.seed(42)
prices = np.exp(np.random.randn(n_days).cumsum() * 0.02 + 4.5)
```

`n_days=1000` 的几何布朗运动。所以图上标着 `Observed` / `Market Data` 的直方图**全部来自伪随机数**。README 写「可以替换为实际股票数据」是对的，但它没说当前展示的本来就是假的。

**(b) 排序间距不是能级间距**

```python
sorted_vols = np.sort(volatility)
level_spacings = np.diff(sorted_vols)
normalized_spacings = level_spacings / np.mean(level_spacings)
```

对 979 个近似连续分布的样本排序后取相邻差，得到的是 **1/(n·密度)** 的抽样，不是能级间距。真正的能级间距需要先「去折叠（unfold）」：用累积分布函数做变量替换，让局部平均间距处处为 1。这里只除以全局均值，**只做了整体缩放，没去掉密度的局部变化**。

实测结果：

```text
normalized_spacings: n=978, 范围 0.000 .. 42.502, 均值 1.000000, 中位数 0.4843
GUE 的众数 ≈ 0.87、中位数 ≈ 0.93
```

中位数 0.484 而不是 0.93，长尾到 42.5。所以 `ax2` 里那条红线和蓝直方图**形状完全不像**——不是「市场不符合 GUE」，而是这个统计量从定义上就不是 GUE 的对象。

**(c) Hurst 指数：对象错 + 多除 2**

```python
def hurst_exponent(ts):
    lags = range(2, 20)
    tau = [np.std(np.subtract(ts[lag:], ts[:-lag])) for lag in lags]
    reg = np.polyfit(np.log(lags), np.log(tau), 1)
    return reg[0] / 2.0        # ← 结构函数法不该再 /2
...
h = hurst_exponent(returns)    # ← 传的是增量，不是累积序列
```

两处：

| | 实测 | 理论应得 |
|---|---|---|
| `hurts(returns)` | **−0.000605** | 0（对白噪声增量，此法的斜率恒 0） |
| `log(prices)` 的结构函数斜率 | **0.505577** | 0.5 ✓ |
| `hurst(log(prices))`（保留 /2） | 0.252789 | 0.5 ✗ |
| `hurst(log(prices))`（去掉 /2） | **0.505577** | 0.5 ✓ |

20 次不同随机种子的 `log(prices)` 斜率：均值 **0.4836**，范围 0.4041~0.5402。所以这个随机游走本来就是 H≈0.5，而代码打印 `Hurst Exponent: -0.001`。

**两处必须同时改**：传 `np.log(prices)`，并把 `return reg[0] / 2.0` 改成 `return reg[0]`。

### 3.5 `在优化风力发电叶片.py`：各向异性拉伸 + 54° 是 arctan2 的边界

```python
x = real_parts * blade_length / np.max(np.abs(real_parts))
y = imag_parts * blade_length / np.max(np.abs(imag_parts))
```

**x 和 y 各除以各自的 max** ⇒ 复平面轨迹被 x/y 分别拉伸，形状与 ζ 轨迹不再相似。三档风速的差别只是「截取的 t 区间」不同：

| 风速 | t 区间 | x 范围 | y 范围 | twist 范围 | x 过零 |
|---|---|---|---|---|---|
| 5 m/s | 0..2.5 | −50.0 .. 16.9 | −50.0 .. **0.000** | −52.2° .. 54.0° | 1 |
| 10 m/s | 0..5 | −50.0 .. 24.0 | −50.0 .. 12.0 | −50.5° .. 54.0° | 1 |
| 15 m/s | 0..7.5 | −50.0 .. 38.7 | −50.0 .. 20.7 | −48.8° .. 54.0° | 1 |

三件事值得注意：

1. **`wind=5` 的 y 最大值正好是 0.000**。因为 t∈[0,2.5] 内 Im(ζ) 全为负，`max(|imag|) = |min|`，所以 y∈[−50, 0]，整条曲线在 x 轴下方。这不是「叶片轮廓」，是「半条曲线」。
2. **三档的 `Maximum twist angle` 全都是 54.0°**。因为 `twist = arctan2(y,x)·180/π·0.3`，`arctan2` 的值域是 (−π, π]，乘 180/π 得 ±180°，乘 0.3 得 **±54.0°**。所以「最大扭转角 54°」不是设计出来的，是 `arctan2` 的分支边界 × 0.3。真正该报的是「最大 |twist|」或「扭转角变化范围」。
3. 打印的 `Average twist angle` 分别是 −22.8° / −10.3° / −3.6°，只是 t 区间变化带来的平均值漂移，与空气动力学无关。

而 README 对这份代码的评价（「ζ 仅作为形状生成器」「'优化'一词具有误导性」）是**准确的**，我这条只是把它的量级钉死。

### 3.6 `在优化风力发电叶片截面图形.py`：NACA 正确，但「Trailing Edge」画的是前缘

**NACA 4-digit 部分我逐式核过，数学是对的**：

```text
yt  = 5t(0.2969√x − 0.1260x − 0.3516x² + 0.2843x³ − 0.1015x⁴)   ✓ 标准（开口尾缘版）
yc  前段 = m(2px − x²)/p²                                        ✓
yc  后段 = m((1−2p) + 2px − x²)/(1−p)²                           ✓
dyc/dx = 2m(p−x)/p²  与 2m(p−x)/(1−p)²                           ✓
xu=x−yt·sinθ, yu=yc+yt·cosθ, xl=x+yt·sinθ, yl=yc−yt·cosθ         ✓
```

`m=0` 分支返回 `(x, yt, x, −yt)`，与 `m>0` 时 `yc=0` 的退化形式一致 ✓。`relative_r=1.0` 时 `m=0.02*(1−1.0)=0.0` 精确，走这个分支 ✓。

**但前/后缘线取错了索引**：

```python
x_section = np.concatenate([x_upper, x_lower])   # 50 + 50
...
x_te.append(x_section[len(x_upper)])             # = x_section[50]
```

- `x_section[0] = x_upper[0]` = 上表面前缘 = `(0, 0)`
- `x_section[50] = x_lower[0]` = 下表面前缘 = `(0, 0)`
- 实测 `abs(x_section[0] − x_section[50]) < 1e-12` 且 y 也相同 ⇒ **两点完全重合**

所以图上标 `Trailing Edge` 的那条绿线，画的位置和 `Leading Edge` 的红线**一模一样**（都在前缘）。真后缘在 `index 49`：`x=1.000084, y=0.001257`。

顺带：`concatenate([上, 下])` 没有把下半表面反向，所以闭合时 tail 处会多一条从「下后缘」回到「上前缘」的长线，截面不是封闭环。正确写法是 `concat([x_upper, x_lower[::-1]])`。

### 3.7 `黎曼zeta真实应用_4方向.py`：README 没收录，问题最多

390 行、4 个方向，**纯 print 无绘图**。下面逐个说。

---

## 四 · 方向1：`densities` 和 `freqs` 是同一个数组

```python
densities = np.array([(1/(2*np.pi)) * np.log(t/(2*np.pi)) for t in ts])
freqs     = np.array([np.log(t/(2*np.pi)) / (2*np.pi) for t in ts])
```

两行是**同一个表达式**。实测：

```text
np.allclose(densities, freqs) → True      最大差 1.110e-16（浮点噪声）
```

注释说「间距 Δt ≈ 2π/ln(t/2π) → 频率 f ∝ ln(t/2π)/(2π)」。这个推导没错，但它推出来的就是**零点密度本身**（`dN/dT = (1/2π)ln(T/2π)`）。所以「密度→频率」这一步什么也没做——`freqs` 不是由 `densities` 变换来的，两者是同一个数。

之后 `freqs` 被线性归一化到 32..20000：

```text
归一化后 freqs ∈ [32.00, 20000.00]
原始 densities ∈ [0.4404, 0.8069]
比值 24786.3 倍
```

而函数 `return freqs_normalized, densities` 同时返回归一化后的频率和未归一化的密度——两者**量纲差 24786 倍**，却被并列打印成「频率范围」和「密度范围」。

`N_of_T(T)` 定义了 Riemann-von Mangoldt 公式，但**从未被调用**：`densities` 用的是解析导数，`freqs` 也用解析式。

## 五 · 方向1 续：谐波频率与 ζ 一点关系都没有，`c=343` 说成水

```python
L = 1.0       # 涡旋管特征长度 (m)
c = 343       # 水中声速 (m/s) — 实际Schauberger系统中使用水
freq = n * c / (2 * L)
```

**343 m/s 是 20°C 空气的声速。水是 ~1480 m/s。** 注释自己写着「水中声速」，值用的是空气。这一条影响 4.3 倍。

更关键的是 `freq` 的表达式里**没有任何 ζ 量**：

```text
n=1: 171.5 Hz   n=2: 343.0 Hz   n=3: 514.5 Hz   n=4: 686.0 Hz   n=5: 857.5 Hz
freq / n 恒等于 171.5（= 343/2）
```

`t_n` 和 `density_factor` 算出来只是塞进字典当装饰：

```python
'harmonics.append({... 'zeta_density': density_factor, ...})
```

而 `freq_hz` 是纯 `n·171.5`。所以「基于 ζ 零点间距规律计算涡旋管的谐波系列」这句话，**ζ 只贡献了字典里一个不被后续使用的字段**。

`frequency_to_note_name` 倒是对的（`12·log2(f/440)+69` 标准 MIDI），只是把 171.5 Hz 标成 `F3` 有点勉强——F3 是 174.61 Hz，171.5 偏低 **31 音分**（约 1/3 半音）。

---

## 六 · 方向2：把 `Re(ζ)=0` 当成 ζ=0，7 个交点里 3 个真

```python
# 找零点 — 这些是ζ=0的点，即真实ζ零点！
for i in range(1, len(x)):
    if x[i-1] * x[i] <= 0:  # Re=0 crossing
```

注释明写「这些是ζ=0的点，即真实ζ零点！」，但条件只有 Re 变号。实测 t∈[5,30]（200 点）得到 **7 个交点，只有 3 个是真零点**（清单见 §3.1）。

更糟的是取值方式：

```python
if len(zero_crossings) >= 3:
    zc_sorted = sorted(zero_crossings, key=lambda z: z['t'])
    ratio_2_1 = zc_sorted[2]['t'] / zc_sorted[1]['t']   # 注释 ≈ 14.13/21.02
```

程序输出：

```text
t₁ = 14.48    ← zc_sorted[1]，真零点应是 14.1347，这是伪点（Im=+0.285）
t₂ = 20.64    ← zc_sorted[2]，伪点（Im=−0.438）
t₃ = 21.02    ← zc_sorted[3]，这个才是真零点 21.0220
b_ratio = 1.4250
```

**代码从索引 1 开始取（跳过了索引 0 = t 14.11，那恰好是唯一一个靠近真零点的位置），于是 `b_ratio` 是「两个伪交点之比」。** 而这个数被拿来和 Schauberger 蛋形的 `b = 5/3 = 1.6667` 比较，差值 14.5% 被当作「不完全一致但接近」。

另外注释 `≈ 14.13/21.02` 是**倒数**：14.13/21.02 = 0.6722，代码算的是 21.02/14.13 = 1.4876（实际输出 1.4250 因为取的是 20.64/14.48）。

---

## 七 · 方向2 续：插值公式用错了变量 + 一个 off-by-one

### 7.1 用 t 的比例代替 Re(ζ) 的比例

```python
t0 = ts[i-1] + ts[i-1]/(ts[i-1]+ts[i]) * (ts[i]-ts[i-1])
```

线性插值应该用**函数值**的比例，代码用的是**自变量本身**的比例。`黎曼曲线.py` 里同一件事写对了（`|real_parts[i-1]|/(|real_parts[i-1]|+|real_parts[i]|)`），这个文件写错了。

实测（第一个 Re=0 区间 `t[72..73] = 14.045226 .. 14.170854`，`x = +0.013582 .. −0.004102`）：

```text
代码的错误插值 t0 = 14.107761      误差 −0.026964
正确的插值     t0 = 14.141715      误差 +0.006990
真零点            = 14.134725
```

**正确插值误差小 3.9 倍**。虽然因为 ts 都为正且接近，错误版总落在区间中点附近（误差被限制在半步长内），但这是运气不是正确性。

### 7.2 `>= 3` 却访问 `[3]`

```python
if len(zero_crossings) >= 3:
    ...
    ratio_2_1 = zc_sorted[2]['t'] / zc_sorted[1]['t']
    ratio_3_2 = zc_sorted[3]['t'] / zc_sorted[2]['t']        # ← 需要 len ≥ 4
```

条件是 `>= 3`，但 `zc_sorted[3]` 需要 4 个元素。当前参数下 `len = 7`，不会触发。改 `t_range` 或 `n_points` 使交点恰好 3 个就 `IndexError`。

（我把 steps 从 50 扫到 200，交点数恒为 7，所以这个坑在当前参数下是潜伏的。）

---

## 八 · 方向3：三个常数被写成了同一个

```python
'phi_times_chi_over_zeta': (phi * chi) / abs(z_half),
```

注释说：

> 黄金比与白银比在此交汇: φ·χ/|ζ(1/2)| ≈ 3.97 ≈ (1+√2)²/2

实测三个数**互不相等**：

| 量 | 值 | 注释说 |
|---|---|---|
| `φ·χ/|ζ(1/2)|` | **2.674884** | 3.97 |
| `φ·χ` | 3.906280 | — |
| `(1+√2)²/2` | **2.914214** | 与被除后的值相等 |

注释里的 3.97 既不等于 2.675，也不等于 3.906，也不等于 2.914。看起来是「把 `φ·χ = 3.906` 记成了 3.97，又忘了还要除以 |ζ|」。

真正成立的那条是另一个：

```text
2|ζ(1/2)| = 2.9207090176191737
(1+√2)²/2 = 2.9142135623730950
误差 = 0.2229%                    ← 注释说 0.2%，对
```

这是 `results['silver_ratio_identity']`，代码算对了。但它的性质是：**任意两个 7 位有效数字的无理数，在 0.2% 内撞车的概率约 0.4%**。常数巧合的检验必须给出搜索空间（找了多少个组合），这里只给了一对，没有多重比较校正。

其余数值：`1/|ζ(1/2)| = 0.6847652360899366`、`φ/|ζ| = 1.107973`、`χ/|ζ| = 1.653170`。

---

## 九 · 方向4：`arg` 丢了 2πk，23 个假尖峰；但 `nodes` 意外是对的

### 9.1 `riemann_siegel_theta` 返回字符串、零调用

```python
def riemann_siegel_theta(t):
    s = complex(0.5, t)
    return mpmath.nstr(mpmath.arg(gamma(0.25 + complex(0, t*0.5))) - 0.5 * t * mpmath.log(pi))
```

`mpmath.nstr(...)` 返回 **str**。实测 `riemann_siegel_theta(14.0)` → `'-8.06613'`（`str` 类型）。而真正被用的是隔壁的 `theta_numeric`（返回 float）。源码里对这个函数的调用次数：**0**。`s` 变量也是死变量。

### 9.2 `theta_numeric` 用 `arg` 主值，与连续值差 2πk

`mpmath.arg` 返回 (−π, π] 的主值，而 `Im ln Γ(1/4+it/2)` 在大 t 时是几百弧度。实测对比（`loggamma` 的虚部为连续值）：

| t | `arg` 版 | `loggamma` 版 | 渐近式 | lg−arg | k=(lg−arg)/2π |
|---|---|---|---|---|---|
| 10.00 | −3.067074 | −3.067074 | −3.069159 | 0.000000 | 0 |
| 14.00 | −8.066134 | −1.782949 | −1.784437 | 6.283185 | **1** |
| 18.14 | −12.411523 | +0.154848 | +0.153699 | 12.566371 | **2** |
| 50.00 | −30.087302 | +26.461366 | +26.460949 | 56.548668 | **9** |
| 100.00 | −56.541097 | +87.972165 | +87.971957 | 144.513262 | **23** |
| 200.00 | −112.490127 | +245.651435 | +245.651331 | 358.141563 | **57** |

`k` 全是精确整数 ⇒ `arg` 版 = 连续版 − 2πk。**符号都反了**：`arg` 版递减到 −112，真值是递增到 +245.7。

### 9.3 但 `nodes` 意外正确

```python
phases.append(theta_val % (2*np.pi))
...
if abs(phases[i] - phases[i-1]) > np.pi:
    nodes.append(ts[i])
```

因为 `(x − 2πk) mod 2π = x mod 2π`，**`nodes` 是 mod 2π 的不变量，所以不受丢了 2πk 影响**。实测两种算法给出完全相同的 15 个节点：

```text
arg 版     : 15 个，前 3 = 18.141, 28.090, 35.779
loggamma 版 : 15 个，前 3 = 18.141, 28.090, 35.779     ← 完全一致
```

这是本文件里唯一一个「看起来错、结果对」的地方。我一开始当成 bug 记了一笔，实跑后推翻——记录在此。

### 9.4 `twist_rates` 有 23 个 −13.9 的假尖峰

```python
dtheta = (theta_numeric(t) - theta_numeric(t - (ts[1]-ts[0]))) / (ts[1]-ts[0])
```

在 `k` 跳变处，两个 `theta_numeric` 差 2π，除以 `dt=0.4523` ⇒ `2π/0.4523 = 13.89`。

实测 `twist_rates`：

```text
min = −13.628   max = 1.383   中位数 = 1.019
|tr| > 10 的尖峰：23 个
理论 dθ/dt = 0.5·ln(t/2π) ∈ [0.232 (t=10), 1.384 (t=100)]
```

**23 个尖峰全在 −13.9 附近，全部是分支切割的伪影**。而 `print_summary` 里这一列被 `_` 丢掉了：

```python
_, _, nodes, _ = vortex_phase_from_theta()
```

所以这个错误**从未被打印出来**，只活在返回值里。

### 9.5 `compute_vortex_twist_profile` 用的是渐近式，反而是对的

```python
theta_approx = 0.5*t*log(t/(2π)) - 0.5*t - π/8
```

与 `loggamma` 连续值对比：

```text
t=10   : −3.069159 vs −3.067074    差 0.0021（0.07%）
t=100  : 87.972165 vs 87.971957    差 2.08e-4
t=200  : 245.651435 vs 245.651331  差 1.04e-4
```

所以 `print_summary` 里那句「轴向扭转角范围 −3.1 ~ 245.7 rad」是**正确的**（它来自渐近式），而同一段的「节点数 15」也是对的（来自 `nodes` 的不变性）。夹角里唯一错的是没打印出来的 `twist_rates`。

**这个文件的四次输出里，两次错（方向1的频率、方向2的 b_ratio）、一次数字巧合（方向3）、一次对（方向4）。**

---

## 十 · 瑕疵表

| # | 文件 | 问题 | 实测影响 | 级别 |
|---|---|---|---|---|
| 1 | README | 声称「6 个 .py」，实际 7 个 | 漏掉 **390 行 / 44.6%** 的最大文件 | **高** |
| 2 | 4方向 | `densities` 与 `freqs` 是同一个表达式 | 最大差 **1.1e-16**；归一化后量纲差 **24786 倍** | **高** |
| 3 | 4方向 | 谐波 `freq = n·343/2`，与 ζ 无关 | `freq/n` 恒为 **171.5**；`zeta_density` 从不参与计算 | **高** |
| 4 | 4方向 | `c=343` 注释写「水中声速」 | 水 ~1480 m/s，**差 4.3 倍** | **高** |
| 5 | 4方向 | 把 `Re(ζ)=0` 当 ζ=0 | 7 个交点**只 3 个真**；`t₁=14.48`、`t₂=20.64` 都是伪点 | **高** |
| 6 | 4方向 | `b_ratio` 由两个伪交点算出 | **1.4250**，被当作「蛋形长短轴比」与 5/3 比较 | **高** |
| 7 | 4方向 | 插值用 `ts` 比例而非 `Re(ζ)` 比例 | 误差 −0.0270 vs 正确的 +0.0070，**差 3.9 倍** | **高** |
| 8 | 市场 | `hurst_exponent(returns)` 传增量而非累积 | 输出 **−0.000605**；应传 `log(prices)` 得 0.5056 | **高** |
| 9 | 市场 | `return reg[0]/2.0` 结构函数法多除 2 | `hurst(log(prices))` 得 **0.2528**，应为 0.5056 | **高** |
| 10 | 市场 | 排序间距冒充能级间距（无 unfold） | 中位数 **0.4843** vs GUE 0.93；长尾到 42.5 | **高** |
| 11 | 截面 | `x_te` 取 `x_section[len(x_upper)]` | `x_section[0]` 与 `[50]` **完全重合**（都是前缘）；真后缘在 index 49 | **高** |
| 12 | 曲线 | 只查 `Re(ζ)=0` 就标「零点」 | 红点多数不是零点，需加 `|Im|<tol` | 中高 |
| 13 | 4方向 | `theta_numeric` 用 `arg` 主值丢 2πk | 与真值差 **0~358 rad**（k=0..57），符号都反 | 中高 |
| 14 | 4方向 | `twist_rates` 因此有分支切割尖峰 | **23 个 −13.9** 的假值；真值应在 0.23~1.38 | 中高 |
| 15 | 叶片 | `x`、`y` 各除各自 max | 各向异性拉伸，形状不再是 ζ 轨迹 | 中高 |
| 16 | 叶片 | 「Maximum twist 54.0°」是 `arctan2` 边界 ×0.3 | 三档风速**全是 54.0°**，非设计值 | 中 |
| 17 | 叶片 | `wind=5` 时 `y` 最大值为 0.000 | 整条曲线在 x 轴下方，只有半条 | 中 |
| 18 | 4方向 | `>= 3` 却访问 `zc_sorted[3]` | 当前 len=7 不触发，改 `t_range` 会 `IndexError` | 中 |
| 19 | 4方向 | 注释 `≈3.97` 与代码 2.6749 不符 | 三个数 2.675 / 3.906 / 2.914 被当同一个 | 中 |
| 20 | 截面 | `concat([上,下])` 未反向 | 截面不闭合，尾缘多一条长线 | 中 |
| 21 | 4方向 | `2\|ζ(1/2)\|≈(1+√2)²/2` 误差 0.22% | 数值对，但无搜索空间统计，属常数巧合 | 中（性质） |
| 22 | 市场 | 数据是 `seed=42` 的随机游走 | 图上 `Observed`/`Market Data` 全为伪随机 | 中 |
| 23 | 流体 | `dt=0.03` vs 实际 `30/999` | 频率轴偏 **−0.1000%** | 低中 |
| 24 | 4方向 | `riemann_siegel_theta` 返回 `str` 且零调用 | `'-8.06613'`；`s` 变量也是死的 | 低中 |
| 25 | 4方向 | `N_of_T()` 定义后从未调用 | 两个输出都用解析式 | 低 |
| 26 | 曲线 | `try/except` 只 print 不 raise | 异常被吞，图上空白无提示 | 低 |
| 27 | 曲线 | `xytext=(0.5, y_cross)` 数据坐标 | 所有标注挤在 x=0.5 一列 | 低 |
| 28 | 全部 | 6 个脚本无 `if __name__` | `import` 即弹窗 / 打印 | 低 |
| 29 | 全部 | 零 DXF 输出 | 与目录名「DXF生成程序集」不符 | 低 |

---

## 十一 · 检验清单

**在本目录下运行**。`mpmath` 需已安装（脚本本身就依赖它）。

```python
import math
import numpy as np

ok = 0; bad = []
def chk(n, c, e=""):
    global ok
    if c: ok += 1
    else: bad.append(n + " " + e)

# ---------- ① README 与文件数 ----------
import os, glob
pys = sorted(f for f in glob.glob("*.py") if not f.startswith("_"))   # 排除本清单自身生成的临时文件
chk("①七个py", len(pys) == 7, str(pys))
chk("①README 说6个", "**文件数**：6 个 .py" in open("README_代码迭代原理.md", encoding="utf-8").read())
chk("①漏掉的在", "黎曼zeta真实应用_4方向.py" in pys)
_lines = {f: len(open(f, encoding="utf-8").read().splitlines()) for f in pys}
chk("①最大是390行", max(_lines.values()) == 390, str(max(_lines.items(), key=lambda kv: kv[1])))
chk("①占比44.6", abs(100*390/sum(_lines.values()) - 44.57) < 0.05,
    "%.2f%% (总 %d 行)" % (100*390/sum(_lines.values()), sum(_lines.values())))

# ---------- ② 三种分布的归一化 ----------
s = np.linspace(0, 60, 600001)
gue = (32/np.pi**2)*s**2*np.exp(-4*s**2/np.pi)
goe = (np.pi/2)*s*np.exp(-np.pi*s**2/4)
poi = np.exp(-s)
for nm, f in (("GUE", gue), ("GOE", goe), ("Poisson", poi)):
    I = np.trapezoid(f, s) if hasattr(np, "trapezoid") else np.trapz(f, s)
    M = (np.trapezoid(f*s, s) if hasattr(np, "trapezoid") else np.trapz(f*s, s)) / I
    chk("②%s归一" % nm, abs(I-1) < 1e-6, repr(I))
    chk("②%s均值1" % nm, abs(M-1) < 1e-6, repr(M))

# ---------- ③ 4方向：densities 与 freqs ----------
src = open("黎曼zeta真实应用_4方向.py", encoding="utf-8").read()
ns = {}
exec(compile(src, "f", "exec"), ns)
ts = np.linspace(100, 1000, 200)
raw_f = np.array([np.log(t/(2*np.pi))/(2*np.pi) for t in ts])
raw_d = np.array([(1/(2*np.pi))*np.log(t/(2*np.pi)) for t in ts])
chk("③同一表达式", np.abs(raw_f - raw_d).max() < 1e-15, repr(np.abs(raw_f-raw_d).max()))
fq, de = ns["zeta_zero_density_to_vortex_resonance"]()
chk("③归一32~20000", abs(fq.min()-32) < 1e-9 and abs(fq.max()-20000) < 1e-9,
    "%.2f..%.2f" % (fq.min(), fq.max()))
chk("③密度0.44~0.81", abs(de.min()-0.4404) < 1e-3 and abs(de.max()-0.8069) < 1e-3,
    "%.4f..%.4f" % (de.min(), de.max()))
chk("③量纲差24786", abs(fq.max()/de.max() - 24786.3) < 1, repr(fq.max()/de.max()))

# ---------- ④ 4方向：谐波 freq 与 n ----------
h = ns["compute_vortex_harmonic_series"](5)
chk("④freq=171.5n", all(abs(x["freq_hz"] - 171.5*x["n"]) < 1e-9 for x in h),
    str([x["freq_hz"] for x in h]))
chk("④c=343注释说水", "c = 343  # 水中声速" in src)
chk("④水中其实是1480", 1480/343 > 4.3)

# ---------- ⑤ 4方向：Re=0 交点 vs 真零点 ----------
import mpmath
from mpmath import zeta, gamma, log, pi
mpmath.mp.dps = 50
TRUE = [14.134725141734693, 21.022039638771555, 25.010857580145689]
tt = np.linspace(5, 30, 200)
zz = [zeta(complex(0.5, t)) for t in tt]
xx = np.array([float(mpmath.re(z)) for z in zz])
yy = np.array([float(mpmath.im(z)) for z in zz])
zc = []
for i in range(1, len(xx)):
    if xx[i-1]*xx[i] <= 0:
        t0 = tt[i-1] + tt[i-1]/(tt[i-1]+tt[i])*(tt[i]-tt[i-1])          # 代码的错插值
        y0 = yy[i-1] + (yy[i]-yy[i-1])*(t0-tt[i-1])/(tt[i]-tt[i-1])
        zc.append((t0, y0))
chk("⑤7个交点", len(zc) == 7, repr(len(zc)))
_real = [z for z in zc if min(abs(z[0]-q) for q in TRUE) < 0.05]
chk("⑤只3个真", len(_real) == 3, str([(round(a,3), round(b,4)) for a, b in zc]))
chk("⑤zc[1]是伪点", abs(zc[1][0]-14.4847) < 1e-3 and zc[1][1] > 0.2, str(zc[1]))
chk("⑤zc[2]是伪点", abs(zc[2][0]-20.6405) < 1e-3 and zc[2][1] < -0.4, str(zc[2]))
chk("⑤b_ratio=1.425", abs(zc[2][0]/zc[1][0] - 1.424992) < 1e-5, repr(zc[2][0]/zc[1][0]))
chk("⑤注释是倒数", abs(14.13/21.02 - 0.6722) < 1e-3)

# ---------- ⑥ 4方向：插值公式 ----------
i = 72
chk("⑥区间", abs(tt[72]-14.045226) < 1e-5 and abs(tt[73]-14.170854) < 1e-5)
t_bad  = tt[i] + tt[i]/(tt[i]+tt[i+1])*(tt[i+1]-tt[i])
t_good = tt[i] + abs(xx[i])/(abs(xx[i])+abs(xx[i+1]))*(tt[i+1]-tt[i])
chk("⑥错插值", abs(t_bad - 14.107761) < 1e-5, repr(t_bad))
chk("⑥对插值", abs(t_good - 14.141715) < 1e-5, repr(t_good))
chk("⑥误差差3.9倍", abs(abs(t_bad-14.134725)/abs(t_good-14.134725) - 3.857) < 0.01,
    repr(abs(t_bad-14.134725)/abs(t_good-14.134725)))

# ---------- ⑦ 4方向：方向3 常数 ----------
r = ns["zeta_half_as_benchmark"]()
chk("⑦z(1/2)", abs(r["zeta_0.5"] + 1.4603545088095868) < 1e-15, repr(r["zeta_0.5"]))
chk("⑦1/|z|", abs(r["inv_abs_zeta"] - 0.6847652360899366) < 1e-15)
chk("⑦phichi/z=2.675", abs(r["phi_times_chi_over_zeta"] - 2.67488447) < 1e-7,
    repr(r["phi_times_chi_over_zeta"]))
chk("⑦注释说3.97", "≈ 3.97" in src)
chk("⑦(1+√2)²/2", abs((1+math.sqrt(2))**2/2 - 2.914213562373095) < 1e-15)
chk("⑦2|z|误差0.22", abs(r["silver_ratio_identity"]["error_pct"] - 0.2229) < 1e-3)

# ---------- ⑧ 4方向：arg 丢 2πk ----------
from mpmath import loggamma
def th_arg(t): return float(mpmath.arg(gamma(0.25+complex(0, t*0.5)))) - 0.5*t*float(log(pi))
def th_lg(t):  return float(mpmath.im(loggamma(0.25+0.5j*t))) - 0.5*t*float(log(pi))
for t, k in ((14, 1), (50, 9), (100, 23), (200, 57)):
    chk("⑧k=%d" % k, abs((th_lg(t)-th_arg(t))/(2*math.pi) - k) < 1e-9,
        repr((th_lg(t)-th_arg(t))/(2*math.pi)))
chk("⑧t=200差358", abs((th_lg(200)-th_arg(200)) - 358.141563) < 1e-5)
chk("⑧符号相反", th_arg(200) < 0 < th_lg(200))

# ---------- ⑨ 4方向：nodes 是不变量 ----------
tsx = np.linspace(10, 100, 200)
ph_a = np.array([th_arg(t) for t in tsx]) % (2*np.pi)
ph_g = np.array([th_lg(t)  for t in tsx]) % (2*np.pi)
n_a = [tsx[i] for i in range(1, len(ph_a)) if abs(ph_a[i]-ph_a[i-1]) > np.pi]
n_g = [tsx[i] for i in range(1, len(ph_g)) if abs(ph_g[i]-ph_g[i-1]) > np.pi]
chk("⑨都是15个", len(n_a) == 15 and len(n_g) == 15, "%d %d" % (len(n_a), len(n_g)))
chk("⑨位置相同", np.allclose(n_a, n_g))
chk("⑨前3个", abs(n_a[0]-18.141) < 0.01 and abs(n_a[1]-28.090) < 0.01 and abs(n_a[2]-35.779) < 0.01,
    str([round(v, 3) for v in n_a[:3]]))

# ---------- ⑩ 4方向：twist_rate 尖峰 ----------
dtx = tsx[1]-tsx[0]
tr = np.array([(th_arg(t)-th_arg(t-dtx))/dtx for t in tsx[1:]])
chk("⑩尖峰23个", int((np.abs(tr) > 10).sum()) == 23, repr(int((np.abs(tr) > 10).sum())))
chk("⑩最小-13.6", abs(tr.min() + 13.628) < 0.01, repr(tr.min()))
chk("⑩假值=2π/dt", abs(2*math.pi/dtx - 13.8928208) < 1e-6, repr(2*math.pi/dtx))
chk("⑩理论范围", abs(0.5*math.log(10/(2*math.pi)) - 0.232) < 1e-3 and
                  abs(0.5*math.log(100/(2*math.pi)) - 1.384) < 1e-3)

# ---------- ⑪ 4方向：渐近式是准的 ----------
def th_apx(t): return 0.5*t*math.log(t/(2*math.pi)) - 0.5*t - math.pi/8
chk("⑪t=100差2.1e-4", abs(th_apx(100) - th_lg(100)) < 3e-4, repr(th_apx(100)-th_lg(100)))
chk("⑪t=10差0.002", abs(th_apx(10) - th_lg(10)) < 0.003, repr(th_apx(10)-th_lg(10)))

# ---------- ⑫ 市场：Hurst ----------
def h_buggy(ts_):
    lags = range(2, 20)
    tau = [np.std(np.subtract(ts_[l:], ts_[:-l])) for l in lags]
    return np.polyfit(np.log(list(lags)), np.log(tau), 1)[0] / 2.0
def h_fixed(ts_):
    lags = range(2, 20)
    tau = [np.std(np.subtract(ts_[l:], ts_[:-l])) for l in lags]
    return np.polyfit(np.log(list(lags)), np.log(tau), 1)[0]
np.random.seed(42)
prices = np.exp(np.random.randn(1000).cumsum()*0.02 + 4.5)
returns = np.diff(np.log(prices))
chk("⑫原版≈0", abs(h_buggy(returns)) < 5e-3, repr(h_buggy(returns)))
chk("⑫log+不除2≈0.5", abs(h_fixed(np.log(prices)) - 0.5056) < 1e-3, repr(h_fixed(np.log(prices))))
chk("⑫log+除2≈0.25", abs(h_buggy(np.log(prices)) - 0.2528) < 1e-3, repr(h_buggy(np.log(prices))))

# ---------- ⑬ 市场：排序间距不是能级间距 ----------
vol = np.array([np.std(returns[i:i+20]) for i in range(len(returns)-20)])
sp_ = np.diff(np.sort(vol)); sp_ = sp_/sp_.mean()
chk("⑬n=978", len(sp_) == 978, repr(len(sp_)))
chk("⑬中位数0.484", abs(np.median(sp_) - 0.4843) < 1e-3, repr(np.median(sp_)))
chk("⑬长尾到42.5", abs(sp_.max() - 42.502) < 0.01, repr(sp_.max()))

# ---------- ⑭ 截面：TE 取成 LE ----------
xu, yu, xl, yl = ns2_naca = None, None, None, None
_s = {}
exec(compile(open("黎曼zeta函数在优化风力发电叶片截面图形.py", encoding="utf-8").read()
             .replace("plot_riemann_blade()", "pass"), "s6", "exec"), _s)
xu, yu, xl, yl = _s["naca4digit"](0.02, 0.4, 0.12)
chk("⑭长度50", len(xu) == 50, repr(len(xu)))
chk("⑭前缘(0,0)", abs(xu[0]) < 1e-12 and abs(yu[0]) < 1e-12)
chk("⑭后缘x≈1", abs(xu[-1] - 1.000084) < 1e-5, repr(xu[-1]))
chk("⑭TE取到前缘", abs(xl[0] - xu[0]) < 1e-12 and abs(yl[0] - yu[0]) < 1e-12)
chk("⑭真后缘在49", abs(xu[-1] - 1.000084) < 1e-5 and abs(yu[-1] - 0.001257) < 1e-5,
    "上表面 %.6f %.6f / 下表面 %.6f %.6f" % (xu[-1], yu[-1], xl[-1], yl[-1]))
chk("⑭m=0退化", np.array_equal(_s["naca4digit"](0.0, 0.4, 0.06)[0],
                              _s["naca4digit"](0.0, 0.4, 0.06)[2]))

# ---------- ⑮ 叶片：三档 54° ----------
_s5 = {}
exec(compile(open("黎曼zeta函数在优化风力发电叶片.py", encoding="utf-8").read()
             .replace("plot_blade_design()", "pass"), "s5", "exec"), _s5)
tw = [_s5["compute_blade_profile"](w)[2].max() for w in (5, 10, 15)]
chk("⑮三档全54", all(abs(v - 54.0) < 1e-9 for v in tw), str(tw))
chk("⑮=180*0.3", abs(180*0.3 - 54.0) < 1e-12)
_ymax = [_s5["compute_blade_profile"](w)[1].max() for w in (5, 10, 15)]
chk("⑮wind5的y最大=0", abs(_ymax[0]) < 1e-9, str(_ymax))

# ---------- ⑯ 流体：dt 差 0.1% ----------
chk("⑯dt差0.1%", abs(100*(0.03/(30/999) - 1) + 0.1000) < 1e-3,
    repr(100*(0.03/(30/999)-1)))

# ---------- 断言自检 ----------
_before = len(bad)
chk("自检", 1 == 2)
assert len(bad) == _before + 1, "chk 不记账 —— 上面全绿也不可信"
bad.pop()

print("通过 %d 条，失败 %d 条" % (ok, len(bad)))
for x in bad: print("  FAIL:", x)
```

### 11.1 想验「TE 与 LE 画在同一处」

```python
x_section = np.concatenate([xu, xl]); y_section = np.concatenate([yu, yl])
print(x_section[0], y_section[0])              # 0.0 0.0     ← LE
print(x_section[len(xu)], y_section[len(xu)])  # 0.0 0.0     ← 代码当成 TE
print(x_section[49], y_section[49])            # 1.000084 0.001257   ← 真 TE
```

### 11.2 想验「`arg` 与连续值的差就是 2πk」

```python
for t in (14, 50, 100, 200):
    d = th_lg(t) - th_arg(t)
    print(t, d, d/(2*math.pi))     # 6.283 1.0 / 56.549 9.0 / 144.513 23.0 / 358.142 57.0
```

`k` 全为整数，即 `arg` 版严格等于连续版减去 `2πk`。

---

## 附 · 与本仓库其他 md 的接口

| 主题 | 在哪 |
|---|---|
| `harmonic_filtered_data.csv` 也被本目录的「驻波」章引用 | `04_驻波与谐振/`、`07_参数化螺旋锥/` §十一 |
| 蛋形 `b = 5/3`、`α = arctan(2/3)` 的正确定义 | `03_蛋形与场约束曲线/` |
| 参数台里对应的 C 页 | `AAA_PKS代码族_3D参数台.html`——本目录七条曲线在参数台里**都没有对应页**，参数台只收几何，不收 ζ |
| Riemann-von Mangoldt 公式的正确用法 | 本目录 `README_代码迭代原理.md` §四（建议表），尚未有人实现 |
