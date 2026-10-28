# 01 · Grad 猜想与两族反例 —— 时间线与事实校订

> **日期**：2026-10-08 ｜ **性质**：事实底稿（本目录其他文件的引用锚点）
> **核实状态**：arXiv 两篇 ✅ 已核对原文摘要与提交记录；对话时间线细节 🔶 中文媒体（新智元 2026-10-08）单一来源

---

## 一、被推翻的命题到底是什么

**Harold Grad**（纽约大学 Courant 研究所）：

- **1967**（Phys. Fluids）✅：*"…we find it very unlikely that there exist a general class of toroidal equilibria with smooth p…"* —— 不太可能存在**一般的一类**具有光滑压力的环形（三维、无对称性）平衡。
- **1985**（强化版）✅：*"other than the stated symmetric exceptions, there are no families of solutions depending smoothly on a parameter."* —— 除对称特例外，**不存在光滑依赖参数的解族**（连"孤例碰巧存在"之外的整族都不许有）。

物理内涵：仿星器需要的"洋葱式嵌套磁面 + 处处光滑受力平衡"的完美磁笼子，**严格来说可能根本不存在**。59 年来 W7-X 等装置照造照跑，靠的都是近似解（近轴展开）与数值解——那些解是真实存在，还是近似方法自己带出来的假象，没人能打包票。

## 二、2026 年 9 月：一周内两篇反例

### 2.1 Gómez-Serrano–Liehr–Taylor（先一天）✅

| 项 | 内容 |
|---|---|
| 题目 | *Counterexamples to Grad's conjecture* |
| 作者 | Javier Gómez-Serrano（布朗）、Lukas Liehr（巴伊兰）、Mitchell A. Taylor（牛津） |
| 编号 | **arXiv:2609.24739** [math.AP]，v1 提交 **2026-09-21** |
| 规模 | 147 页、3 图 |
| 构造 | 对每个足够大的 N：嵌套环形压力面 + **磁轴上 B 恰好为零**的光滑解；对称群**恰好**是循环群 C_N（转 2π/N 重合，此外无任何对称）——轴对称/镜面对称/螺旋对称一个都不占 |
| 关键 | 构成**光滑单参数族** ⇒ 把 Grad 1985 的"不存在解族"版本一起推翻 |
| 形式化 | 附 **Lean 4** 机器可验证明 |
| 方法 | Nash–Moser 迭代（纯数学硬分析）；媒体 🔶：项目 7 月开工，GPT-5.6 Sol / Claude Fable 5 / Claude Opus 5 轮番补细节与写 Lean 代码，作者全程盯 |
| 短板 | 磁轴上 B = 0 ⇒ **不能当装置设计**（Landreman 论文引言也明确指出这点）✅ |

### 2.2 Landreman（后一天）✅

| 项 | 内容 |
|---|---|
| 题目 | *Analytic toroidal 3D MHD equilibria and steady Euler flows with invariant surfaces* |
| 作者 | Matt Landreman（马里兰大学 UMD） |
| 编号 | **arXiv:2609.26742** [physics.plasm-ph]，v1 **2026-09-22**，v2 09-28 |
| 解的性质 | **显式解析解**：磁场、磁面、压力全用**初等函数**（平方根 + 三角）在**笛卡尔坐标**直接写出；**不做**环径比倒数展开、**不做**"偏离轴对称是小量"的近似；全环域严格成立、处处光滑；压力梯度只在磁轴上为零 |
| 第一族 | 旋转变换 **ι ≡ 2**（处处均匀）⇒ 磁力线绕大环一圈、绕截面两圈后**首尾闭合** |
| 第二族 | **ι 剖面带磁剪切**、逐层变化、几乎每层无理 ⇒ 磁力线永回不到起点、把磁面铺满；部分层满足 Hamada 型条件（媒体 🔶） |
| 缺点（自报） | 第一族 ι 是整数（有理面共振风险）；真空旋转变换很小但非零（媒体 🔶：磁轴是平面椭圆曲线） |
| AI 参与 | GPT-6 Astra Pro 发现解并起草部分内容；**所有方程由作者手工确认**（论文致谢原文）✅；配套 GitHub 仓库含**三段对话 PDF + 验证脚本**（DESC + SymPy + Mathematica）✅（仓库确切地址未核对，从 arXiv 摘要页进 ⚪） |

### 2.3 两篇的关系 ✅

Landreman 论文引言**明写**：Gómez-Serrano et al. (2026) 已经证伪了 Grad 猜想（poloidally closed field lines everywhere + 磁轴上 B 为零）。所以**不是"首次攻破"**——Landreman 的增量是：**初等函数显式可写、不做任何近似、可当数值基准**。媒体标题"20 分钟攻克核聚变"三个词全错（见 §四）。

## 三、时间线（✅ = arXiv 可查；🔶 = 媒体转述未二次核对）

| 时间 | 事件 | 状态 |
|---|---|---|
| 1967 / 1985 | Grad 两版猜想 | ✅ |
| 1964 / 1970 | Mercier、Solov'ev–Shafranov 近轴近似解；**Lortz** 证明带镜面对称的不对称平衡存在（但 ι = 0，关不住等离子体，且未显式写出） | ✅（Landreman 引言） |
| 2021–2026 | Constantin、Enciso、Cardona、Drivas、Peralta-Salas 等的相关构造（松弛条件的解析解/存在性结果） | ✅（引言文献列表） |
| 2026-09-10 06:44 | Landreman 向 GPT-6 Astra Pro 发提示词（要求非对称、嵌套磁面、∇·B=0、MHD 平衡） | ✅ **对话 PDF 原文** |
| 同日 | 第一族解，PDF 页脚 **Worked for 20m 34s**；1202 点自验 + 64 位自动微分 + 四阶有限差分独立核对 | ✅ |
| 2026-09-11 16:05 | 追问 ι 无理版本（原话 *“ideally iota would be an irrational number”*）；**33m 37s**；先答“没做出来”并**证明第一族的“二次振子”构造必锁 ι 为整数**，随后换构造交出第二族 | ✅ |
| 2026-09-11 20:27 | 第三轮追问（磁轴是否平面 / 有无真空旋转变换），**11m 6s** | ✅ |
| 2026-09-21 | GSJT 论文挂 arXiv（147 页 + Lean 4） | ✅ |
| 2026-09-22 | Landreman 论文挂 arXiv（人工复核约十来天：DESC + SymPy + Mathematica 逐项） | ✅ |
| 2026-10 初 | Przemek Chojecki 用同法继续挖出更多反例族（**未经 Lean / 同行检验**） | 🔶 |

### 三之二、一手实证（2026-10-08 归档后新增）✅

三段对话 PDF 已归档并**逐页提取原文**（`_归档下载/pages/Landreman三段对话_一手实证摘录.md`），上表 🔶 三行全部升级为 ✅，并补到手的新事实：

| 项 | 原文实测值 |
|---|---|
| 三段思考时长 | **20m 34s**（ι=2 族）／ **33m 37s**（剪切族）／ **11m 6s**（第三轮追问） |
| 自动微分核对 | *“64-bit automatic differentiation at 1,202 points, including points on the axis and boundary”* |
| 最大残差 | \|∇·B\| < 3.5×10⁻¹⁶、\|(∇×B)×B − ∇p\| < 3.9×10⁻¹⁶、\|B·∇ψ\| < 2.1×10⁻¹⁷ |
| 第二族 ι 取值 | ψ=0.001 → 1.41726…；**指定正则面 ι = √2 = 1.41421356…（精确无理）**；ψ=1/200 → 1.40908… |
| 结论强度 | *“all but a countable set of the regular surfaces have irrational transform”* |
| AI 自陈边界 | *“I have not established whether this particular analytic family has appeared previously in the literature.”* |
| 页脚免责 | *“ChatGPT can make mistakes. Check important info.”* |

> 另注：PDF 里还完整记录了**两条失败路径**（不等拉伸分支、标签旋转场），
> 并给出否证：*“changing the frequency to an irrational number cannot work”*（对原 ι=2 构造而言）。

## 四、媒体失真校正清单（转述时逐条对照）

| 媒体说法 | 校正 |
|---|---|
| "20 分 34 秒攻克核聚变" | 20 分 34 秒只是**找到第一族解的思考时间**；人工复核用了**十来天**；且"核聚变被解决"完全不成立（平衡 ≠ 稳定 ≠ 点火） |
| "首次攻破 59 年难题" | GSJT 早一天已用严格证明推翻；2024 年前后已有解析反例/相关构造 ⚪（元宝称 2024 有解析反例，未核实到具体文献；可确认的是 2021–2026 有一串相关构造 ✅） |
| "GPT-6 解决了…" | 分工是 **AI 提出构造、人验证正确性与价值**；GSJT 那份是 147 页证明 + Lean 形式化，**人最后署责** |
| "可以照着造堆了" | 两族解都没有实体线圈、不保证稳定性；GSJT 族磁轴上 B=0，**根本不能当设计** |

## 五、一图流：谁推翻了什么

```
Grad 1967/1985 猜想（无对称 ⇒ 无光滑三维磁面平衡族）
        │
        ├── 2026-09-21  GSJT（arXiv:2609.24739）
        │       存在性反例：C_N 花环族、B(磁轴)=0、147页+Lean4
        │       ⇒ 猜想（两版）被"存在性"层面推翻
        │
        └── 2026-09-22  Landreman（arXiv:2609.26742）
                显式反例：两族初等函数解析解、无任何小量近似、
                ι=2 族 + 剪切族、附 DESC/SymPy/Mathematica 验证
                ⇒ 猜想被"可写出、可算、可当标尺"层面钉死
```
