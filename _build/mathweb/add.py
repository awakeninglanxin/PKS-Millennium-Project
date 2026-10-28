# -*- coding: utf-8 -*-
"""数学工具之网 · 扩展数据（在元宝 93 节点 / 243 边的基础上增补）
每条边必须有理由；理由要能被查证，不能写成"两者相关"这种废话。
"""

# (id, 中文名, 英文名, 分类, 年代, 一句话)
NODES_ADD = [
    # ---------------- 几何与拓扑 ----------------
    ("symplectic", "辛几何与哈密顿力学", "Symplectic Geometry", "geometry", "19 世纪 哈密顿／20 世纪 70 年代 几何化",
     "把相空间看成带闭非退化 2-形式的流形，由能量函数生成流；力学、光学、量子化的共同几何底座。"),
    ("knot", "纽结理论", "Knot Theory", "geometry", "19 世纪 泰特／1984 年 Jones 多项式",
     "用多项式与同调不变量区分三维空间中的闭合曲线；量子场论与 DNA 拓扑都在用。"),
    ("bundle", "纤维丛与示性类", "Fiber Bundles & Characteristic Classes", "geometry", "1930—40 年代 惠特尼／陈省身",
     "局部是乘积、整体可以拧；曲率与示性类把「拧了多少」变成上同调类。"),
    ("sheaf", "层与上同调", "Sheaves & Cohomology", "geometry", "1940—50 年代 勒雷／塞尔",
     "把局部数据粘成整体，是现代代数几何与拓扑的统一语言。"),
    ("morse", "莫尔斯理论", "Morse Theory", "geometry", "1920—30 年代 莫尔斯",
     "用光滑函数的临界点重建流形拓扑，是变分问题与拓扑之间的桥。"),
    ("opt_transport", "最优传输", "Optimal Transport", "geometry", "1781 年 蒙日／1942 年 Kantorovich",
     "把「搬土」写成优化问题，导出 Wasserstein 距离；概率、几何、PDE 的交汇点。"),
    ("disc_geom", "离散几何与多面体", "Discrete Geometry & Polytopes", "geometry", "19 世纪至今",
     "把连续几何离散化，是图论、组合数学与算法几何的接口。"),
    ("ncg", "非交换几何", "Noncommutative Geometry", "geometry", "1980 年代 孔涅",
     "用算子代数替代点集空间，把「空间」推广到没有点的情形。"),

    # ---------------- 代数与结构 ----------------
    ("scheme", "交换代数与概形", "Commutative Algebra & Schemes", "algebra", "1950—60 年代 格罗滕迪克",
     "把「零点集」换成「环的谱」，让几何可以在任意环上做；现代代数几何的地基。"),
    ("operator_algebra", "算子代数", "Operator Algebras", "algebra", "1930—40 年代 冯·诺依曼",
     "把代数结构装到无穷维空间上，是量子力学与泛函分析的交接处。"),

    # ---------------- 分析与方程 ----------------
    ("distribution", "分布与广义函数", "Distributions", "analysis", "1940—50 年代 施瓦茨",
     "δ 函数合法化：把函数放进更大的对偶空间里，再做微分。"),
    ("harmonic", "调和分析", "Harmonic Analysis", "analysis", "20 世纪 齐格蒙德／斯坦",
     "把函数拆成振荡，研究极大算子与奇异积分；椭圆 PDE 估计的主力。"),
    ("sobolev", "索伯列夫空间与弱解", "Sobolev Spaces & Weak Solutions", "analysis", "1930 年代 索伯列夫",
     "把「解」放宽到导数只是分布，再用嵌入定理换回光滑性。"),
    ("ergodic", "遍历理论", "Ergodic Theory", "analysis", "1931 年 伯克霍夫／冯·诺依曼",
     "长时间平均等于空间平均；统计力学的数学骨架。"),
    ("sde", "随机分析与随机微分方程", "Stochastic Analysis & SDEs", "analysis", "1940—50 年代 伊藤",
     "给微分方程加噪声，用 Itô 积分定义解；Fokker–Planck 把它变回 PDE。"),

    # ---------------- 数论 ----------------
    ("padic", "p 进数与局部域", "p-adic Numbers & Local Fields", "number", "1897 年 亨泽尔",
     "用「接近 p 的幂」定义距离，让数论有了局部—整体原理。"),
    ("sieve", "筛法", "Sieve Methods", "number", "公元前 3 世纪 埃拉托色尼／20 世纪 塞尔伯格",
     "从整数里筛掉合数，估计素数分布；哥德巴赫与孪生素数的工具。"),
    ("langlands", "朗兰兹纲领", "Langlands Program", "number", "1967 年 朗兰兹",
     "把伽罗瓦表示与自守形式对应起来，是数论与表示论之间的一部翻译词典。"),
    ("arithmetic_geom", "算术几何", "Arithmetic Geometry", "number", "20 世纪 韦伊／格罗滕迪克",
     "在整数与有限域上做几何：椭圆曲线、概形、Arakelov 理论。"),

    # ---------------- 概率与统计 ----------------
    ("rmt", "随机矩阵理论", "Random Matrix Theory", "probstat", "1950 年代 维格纳／1960 年代 戴森",
     "大矩阵特征值的普适统计；从核物理到 ζ 零点的 GUE 都靠它。"),
    ("largedev", "大偏差理论", "Large Deviations", "probstat", "1938 年 克拉默／1966 年 瓦尔丹",
     "罕见事件概率的指数速率；率函数就是相对熵。"),
    ("causal", "因果推断", "Causal Inference", "probstat", "1920 年代 赖特／1970 年代 鲁宾／1995 年 珀尔",
     "从相关里分离出「干预」的效果；do-演算与潜在结果框架。"),
    ("highdim", "高维统计", "High-dimensional Statistics", "probstat", "1990 年代至今",
     "维数超过样本量时的估计、稀疏性与正则化。"),

    # ---------------- 逻辑与计算 ----------------
    ("model_theory", "模型论", "Model Theory", "logic", "1930 年代 塔尔斯基／1950 年代 罗宾逊",
     "研究一阶理论与其模型的关系；紧致性定理、量词消去。"),
    ("proof_theory", "证明论", "Proof Theory", "logic", "1930 年代 根岑",
     "把证明本身当作数学对象；序数分析、切消定理。"),
    ("sat", "可满足性问题", "SAT", "logic", "1971 年 库克（NP 完全性）",
     "第一个被证明 NP 完全的问题，也是工业求解器的核心。"),
    ("atp", "自动定理证明", "Automated Theorem Proving", "logic", "1956 年 纽厄尔—西蒙／1965 年 鲁滨逊归结",
     "把逻辑变成搜索：归结、SMT、策略组合。"),

    # ---------------- 数值与优化 ----------------
    ("spectral", "谱方法", "Spectral Methods", "numeric", "1960—70 年代 戈特利布—奥萨格",
     "用正交基展开解，光滑问题上指数收敛。"),
    ("multigrid", "多重网格", "Multigrid", "numeric", "1960 年代 费多连科／1970 年代 Brandt",
     "在不同尺度上轮流消误差，O(N) 解椭圆方程。"),
    ("cg", "共轭梯度与 Krylov 方法", "Conjugate Gradient & Krylov Methods", "numeric", "1952 年 赫斯坦斯—施蒂费尔",
     "大规模稀疏线性系统的主力迭代解法。"),
    ("symplectic_int", "辛积分", "Symplectic Integrators", "numeric", "1980 年代 鲁斯—丹比",
     "保相空间结构的数值积分，长时间模拟不漂移。"),
    ("autodiff", "自动微分", "Automatic Differentiation", "numeric", "1960 年代／2010 年代 普及",
     "把链式法则编译进程序，是深度学习与反问题的引擎。"),
    ("inverse", "反问题与正则化", "Inverse Problems & Regularization", "numeric", "1960 年代 吉洪诺夫",
     "从观测反推参数；用 Tikhonov／稀疏正则压住病态。"),

    # ---------------- 应用与交叉 ----------------
    ("cfd", "计算流体力学", "Computational Fluid Dynamics", "applied", "1930 年代 理查森／1960 年代 普及",
     "把 NS 离散成可算的东西：有限体积 + 湍流模型。"),
    ("qft", "量子场论的数学", "Mathematical Quantum Field Theory", "applied", "1940—50 年代 费曼—戴森／1950 年代 怀特曼",
     "路径积分、重整化、规范场；杨–米尔斯问题的语境。"),
    ("statmech", "统计力学", "Statistical Mechanics", "applied", "1870 年代 玻尔兹曼—吉布斯",
     "大量粒子的概率描述；相变与临界现象。"),
    ("qinfo", "量子信息", "Quantum Information", "applied", "1980—90 年代 费曼／肖尔",
     "量子态、纠缠、量子门；信息论与线性代数的交汇。"),
    ("yang_mills", "杨–米尔斯与质量间隙", "Yang–Mills & Mass Gap", "applied", "1954 年 杨振宁—米尔斯／2000 年 千禧难题",
     "非阿贝尔规范场论是否留下正的质量间隙；格点 QCD 给出 0.5–1.7 GeV 量级的数值区间，但那是数值、不是证明。"),

    # ---------------- AI 前沿 ----------------
    ("lean", "Lean 4 与 mathlib", "Lean 4 & mathlib", "ai", "2013 年 德·穆拉／2020 年代 mathlib 社区",
     "把证明写成代码，由小内核逐行检查；只保证「证明匹配陈述」，不保证陈述忠实于原意。"),
    ("alpha", "AlphaProof／AlphaGeometry 类系统", "AlphaProof / AlphaGeometry", "ai", "2024 年 DeepMind",
     "为形式化环境做证明搜索，已达奥林匹克级几何与代数水平。"),
    ("ns_cd", "NS 的 C/D（2026-09-08）", "Navier–Stokes C/D (OpenAI, 2026)", "ai", "2026 年 9 月 8 日 宣称",
     "宣称构造出带光滑外力的有限时间爆破（Clay 题面的 C 与 D），166 页 + Lean；A/B（无外力）未动，且未经同行评议。"),
    ("ai_pipeline", "AI 数学流水线", "AI Math Pipeline", "ai", "2026 年",
     "出题 → 生成 → 形式化 → 评议；瓶颈已从「生成」转到「验证」，722 篇里因一个符号错撤回 3 篇就是例证。"),
]

# (源, 目标, 理由)  —— 方向约定：源是基础/来源，目标是发展/应用
EDGES_ADD = [
    # 几何—代数
    ("projective", "algebraic_geom", "射影空间是代数几何的舞台：齐次坐标让「无穷远点」变成正常点。"),
    ("ring_field", "scheme", "概形 = 环的谱 + 结构层，交换代数是它的语法。"),
    ("algebraic_geom", "scheme", "概形把代数几何从「域上的点集」推广为「任意环上的函子」。"),
    ("topology", "sheaf", "层最初就是为了把局部同调信息粘成整体。"),
    ("sheaf", "algebraic_geom", "现代代数几何用结构层定义概形，上同调是核心工具。"),
    ("algebraic_topology", "bundle", "纤维丛的扭曲程度由示性类度量，而示性类住在 H*(X) 里。"),
    ("diff_geom", "bundle", "联络与曲率就是纤维丛上的微分几何。"),
    ("diff_geom", "symplectic", "辛形式是微分几何给相空间装的结构（闭、非退化 2-形式）。"),
    ("symplectic", "ode", "哈密顿方程由辛结构直接生成：ẋ = J∇H。"),
    ("symplectic", "symplectic_int", "保结构积分器必须保辛形式，否则长时间模拟会漂移。"),
    ("symplectic", "variational", "哈密顿原理本身就是一个变分原理。"),
    ("topology", "knot", "纽结是 S¹ 到 S³ 的嵌入，分类要靠拓扑不变量。"),
    ("knot", "qft", "Chern–Simons 理论与 Jones 多项式互为镜像。"),
    ("knot", "algebraic_topology", "琼斯多项式后来被理解为一种量子拓扑不变量。"),
    ("calculus", "morse", "莫尔斯理论用光滑函数的梯度流研究流形拓扑。"),
    ("morse", "algebraic_topology", "临界点给出 CW 复形，直接算出同调。"),
    ("morse", "variational", "莫尔斯理论可看作变分法的全局版本。"),
    ("measure", "opt_transport", "Wasserstein 距离要在测度空间上定义。"),
    ("opt_transport", "pde", "最优传输引出 Monge–Ampère 型方程。"),
    ("opt_transport", "ml", "Wasserstein 距离成了生成模型与领域适应的损失函数之一。"),
    ("opt_transport", "functional", "Wasserstein 空间是度量空间，可在其上做泛函分析。"),
    ("graph", "disc_geom", "多面体的骨架就是图，离散几何与图论在此交汇。"),
    ("disc_geom", "combinatorics", "多面体的面计数是组合数学的经典问题。"),
    ("operator_algebra", "ncg", "非交换几何把「空间」换成 C*-代数。"),
    ("linspace", "operator_algebra", "算子代数是无穷维的线性代数。"),
    ("lie", "symplectic", "李代数的余伴随轨道天然是辛流形（Kirillov）。"),
    ("lie", "qft", "规范对称群是李群，场是它的表示。"),
    ("bundle", "qft", "规范场就是纤维丛上的联络，场强是曲率。"),
    ("group", "qinfo", "量子门是酉群里的元素。"),
    ("linspace", "qinfo", "量子态是希尔伯特空间里的单位向量。"),

    # 分析
    ("functional", "distribution", "分布是泛函分析中对偶空间里的元素。"),
    ("distribution", "pde", "弱解与基本解都住在分布空间里。"),
    ("distribution", "fourier", "缓增分布是傅里叶变换最自然的定义域。"),
    ("sobolev", "pde", "现代 PDE 的存在性定理几乎都在 Sobolev 空间里陈述。"),
    ("sobolev", "harmonic", "Sobolev 嵌入常借调和分析的算子理论来证。"),
    ("harmonic", "pde", "奇异积分与极大函数是椭圆 PDE 估计的主力。"),
    ("harmonic", "fourier", "傅里叶分析是调和分析的第一层。"),
    ("measure", "ergodic", "遍历定理是测度论下的「时间平均 = 空间平均」。"),
    ("ergodic", "statmech", "平衡态统计力学就是遍历测度下的时间平均。"),
    ("prob", "sde", "布朗运动是概率论造出来的对象。"),
    ("sde", "pde", "Fokker–Planck 方程把 SDE 变成抛物型 PDE。"),
    ("sde", "stochastic", "SDE 是连续时间的随机过程。"),
    ("ode", "chaos", "动力系统从 ODE 出发，混沌是它的长期行为。"),
    ("chaos", "ergodic", "混沌系统的统计性质由遍历理论描述。"),
    ("fractal", "measure", "分形的维数要用 Hausdorff 测度定义。"),
    ("complex_analysis", "analytic_number", "ζ 的解析延拓与零点估计全靠复分析。"),
    ("complex", "complex_analysis", "复数是复分析的入口（全纯、留数、保角）。"),

    # 数论
    ("congruence", "padic", "p 进数把同余「连续化」：两数接近 = 差被 p 的高次幂整除。"),
    ("padic", "algebraic_number", "局部域是代数数论局部—整体原理的一半。"),
    ("prime", "sieve", "筛法从素数表出发，逐个筛掉倍数。"),
    ("sieve", "analytic_number", "筛法是估计素数分布的主力工具之一。"),
    ("modular", "elliptic", "模性定理：每条椭圆曲线都来自一个模形式。"),
    ("elliptic", "arithmetic_geom", "椭圆曲线是算术几何的中心对象。"),
    ("algebraic_number", "arithmetic_geom", "算术几何在整数环上做几何，代数数论是它的算术侧。"),
    ("galois", "langlands", "朗兰兹纲领是伽罗瓦理论在自守形式上的推广。"),
    ("representation", "langlands", "自守表示是表示论的对象。"),
    ("modular", "langlands", "模形式是 GL(2) 自守表示的具体模型。"),

    # 概率统计
    ("rmt", "eigen", "随机矩阵的特征值统计本质上是谱理论问题。"),
    ("rmt", "quasi_riemann", "Hilbert–Pólya 设想：ζ 零点是某个算子的谱，GUE 统计是证据。"),
    ("largedev", "statmech", "大偏差率函数就是自由能的 Legendre 变换。"),
    ("largedev", "information", "大偏差率函数 = 相对熵（Sanov 定理）。"),
    ("causal", "inference", "因果推断是统计推断里专门处理「干预」的那一支。"),
    ("causal", "ml", "因果发现与鲁棒学习都要先分清相关与干预。"),
    ("causal", "graph", "因果图（DAG）用图论语言表达变量间的条件独立。"),
    ("regression", "highdim", "高维统计处理 p ≫ n 时的回归。"),
    ("highdim", "ml", "高维统计给机器学习提供泛化与稀疏性理论。"),
    ("highdim", "convex", "Lasso 等高维估计本质上是凸优化问题。"),
    ("statmech", "prob", "统计力学建立在概率论的公理之上。"),
    ("fraction", "prob", "古典概型就是「有利结果 / 总结果」，概率的第一次定量化直接用的是分数。"),

    # 逻辑
    ("logic", "model_theory", "模型论研究一阶理论与其模型的关系。"),
    ("logic", "proof_theory", "证明论把「证明」本身当作研究对象。"),
    ("proof_theory", "formal_proof", "证明论给形式化提供元数学基础（切消、一致性）。"),
    ("proof_theory", "godel", "哥德尔不完备定理是证明论的起点。"),
    ("boolean", "sat", "SAT 就是布尔公式的可满足性判定。"),
    ("graph", "sat", "图着色、团等问题都能编码成 SAT。"),
    ("sat", "complexity", "SAT 是 NP 完全性的原型问题（Cook–Levin）。"),
    ("sat", "atp", "现代 ATP 把归结与 SMT 落到 SAT 求解器上。"),
    ("atp", "formal_proof", "自动定理证明是机器证明的引擎。"),
    ("type_theory", "lean", "Lean 的底层是依赖类型论（CIC）。"),
    ("model_theory", "algebraic_geom", "模型论方法（Zariski 几何）已进入代数几何。"),

    # 数值
    ("fourier", "spectral", "谱方法用正交基（多为傅里叶／Chebyshev）展开解。"),
    ("numerical_linear", "cg", "Krylov 方法是数值线性代数的核心家族。"),
    ("fem", "multigrid", "多重网格常作为 FEM 离散后的快速求解器。"),
    ("pde", "cfd", "CFD 就是把 NS 这类 PDE 离散后求解。"),
    ("navier_stokes", "cfd", "NS 是 CFD 的本构方程。"),
    ("gradient", "autodiff", "反向传播就是反向模式自动微分。"),
    ("autodiff", "ml", "深度学习的训练完全依赖自动微分。"),
    ("inverse", "pde", "反问题多以 PDE 为正向模型，再反推系数或初值。"),
    ("inverse", "functional", "反问题的正则化理论建立在泛函分析上。"),
    ("montecarlo", "sde", "SDE 的数值解常用 Monte Carlo 模拟路径。"),
    ("symplectic_int", "ode", "长时间积分哈密顿 ODE 必须用辛积分器。"),
    ("spectral", "cfd", "谱方法在湍流直接模拟里精度最高。"),
    ("interpolation", "spectral", "谱方法本质上是全局高阶插值。"),
    ("cg", "convex", "共轭梯度是二次凸优化的精确解法。"),
    ("cfd", "fem", "FEM 是 CFD 最常用的离散方式之一。"),
    ("multigrid", "pde", "多重网格是解椭圆型 PDE 最快的迭代法之一（O(N)）。"),
    ("ncg", "qft", "非交换几何进入规范场：Connes–Chamseddine 用谱作用量重建标准模型。"),

    # 应用
    ("statmech", "qft", "统计力学与量子场论共享路径积分（Wick 旋转）。"),
    ("information", "qinfo", "量子信息用冯·诺依曼熵度量不确定性。"),
    ("qinfo", "crypto", "量子计算威胁 RSA 与离散对数。"),
    ("control", "ode", "最优控制的状态方程是 ODE（或 PDE）。"),
    ("game", "lp", "零和博弈的均衡可用线性规划求解。"),
    ("yang_mills", "qft", "杨–米尔斯是量子场论里最要紧的一类规范理论。"),
    ("yang_mills", "lie", "规范群是李群，质量间隙是它的表示谱问题。"),
    ("qft", "representation", "场是洛伦兹群与规范群的表示。"),

    # AI 簇
    ("lean", "formal_proof", "Lean 把形式化从「手工」变成「可编程」。"),
    ("alpha", "lean", "AlphaProof 在 Lean 环境里做证明搜索。"),
    ("alpha", "atp", "它属于自动定理证明的最高档形态。"),
    ("ns_cd", "navier_stokes", "2026-09-08 宣称证出 C/D：带光滑外力的有限时间爆破，A/B 未动。"),
    ("ai_math", "lean", "722 篇里 235 族附 Lean 说明，162 篇主结果完全形式化。"),
    ("ai_math", "ai_pipeline", "批量产出把瓶颈从「生成」推到「验证」。"),
    ("ai_pipeline", "ns_cd", "同一条流水线：多 agent 生成 + Lean 收尾。"),
    ("ai_pipeline", "lean", "流水线的最后一环是形式化。"),
]

# 需要删掉的原有边（源, 目标）—— 原版把 722 篇连到了 NS，报道明确说不含千禧问题解
EDGES_DROP = [
    ("ai_math", "navier_stokes"),
]

# 原有节点的描述修订（id -> 新 desc）
DESC_PATCH = {
    "ai_math": "OpenAI 未公开的内部模型一次性产出 722 篇手稿、372 个结果族，源自约 4000 道开放问题，平均每题约 ChatGPT Pro 三小时算力；235 族附 Lean 说明页、162 篇主结果完全形式化，10-07 因一个符号错误撤回 3 篇（连带依赖），尚无一经同行评议。Nature 指出这批不含剩余千禧问题的解。",
    "formal_proof": "把证明写成可机器核验的代码（Lean、Coq），正在把「数学验证」变成可计算、可批量处理的过程。但机器只保证它拿到的那句话被证明了；这句话是否等于论文宣称的结论，仍需人读代码核对——这就是「忠实性缺口」。",
    "quasi_riemann": "所有 Dirichlet L-函数（含 ζ）在实部大于 7/8 处无零点，且不存在 Siegel 零点——数十年来首个固定宽度的零点自由带，仍远离临界线 1/2。出自 2026-10 的 AI 批量产出，附 Lean 形式化，未经同行评议。",
    "navier_stokes": "描述流体运动的非线性偏微分方程组。Clay 题面有四条：A/B 是无外力（R³／T³）的全局正则，C/D 是可自选光滑外力的有限时间爆破；2026-09-08 OpenAI 宣称证出 C/D，A/B 仍未解决。",
}
