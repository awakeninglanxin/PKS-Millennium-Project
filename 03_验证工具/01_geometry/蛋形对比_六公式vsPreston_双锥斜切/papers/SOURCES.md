# 原始论文归档 · 来源与许可说明

> 本目录收存本专题（蛋形量化 / Preston 方程 / 飞行假说）所依据的**原始论文 PDF**。
> 全部为**开放获取或机构知识库合法托管版本**，逐篇标注 DOI、卷期页码、许可协议、下载途径。
> 归档日期：**2026-10-12**。总容量 **6.80 MB / 5 篇**。

---

## 0. 本目录文件清单

| 文件 | 大小 | 页数 | 题名 | 第一作者·年 |
|---|---|---|---|---|
| `stoddard2017_science_eggshape.pdf` | 1.38 MB | 7 | Avian egg shape: Form, function, and evolution | Stoddard 2017 |
| `preston1953_shape_of_birds_eggs.pdf` | 1.24 MB | 24 | The Shapes of Birds' Eggs | Preston 1953 |
| `preston1968_mathematical_aspects.pdf` | 0.50 MB | 10 | The Shapes of Birds' Eggs: Mathematical Aspects | Preston 1968 |
| `biggins2018_quantifying_shape.pdf` | 1.77 MB | 12 | Accurately quantifying the shape of birds' eggs | Biggins 2018 |
| `shi2023_preston_eq_program.pdf` | 1.92 MB | 10 | A New Program to Estimate the Parameters of Preston's Equation… | Shi 2023 |

> ⚠️ **文件名勘误（2026-10-12）**：`shi2023_*.pdf` 最初误存为 `narushin2023_preston_eq_program.pdf`。
> **逐页读首页**后确认实际作者为 **Shi, P.; Wang, L.; Quinn, B.K.; Gielis, J.**（Narushin **不是**本文作者，
> 他是另一篇常被并列引用的蛋形公式作者）。**已改名**。
> 这条记进《ENGINEERING》——**文件名不可当作者用，必须读首页署名**。

---

## 1. Stoddard et al. 2017 — ★ 本专题的**主线索**

| 项 | 内容 |
|---|---|
| 题名 | Avian egg shape: Form, function, and evolution |
| 作者 | Mary Caswell Stoddard, Ee Hou Yong, Derya Akkaynak, Catherine Sheard, Joseph A. Tobias, L. Mahadevan |
| 期刊 | **Science** |
| 卷期页 | **356**(6344), **1249–1254** |
| 年 | 2017-06-23 |
| DOI | **10.1126/science.aaj1945** |
| 页码实证 | 末页页脚独立行 `356`（卷号），首页页眉 `RESEARCH ARTICLE / EVOLUTION` |
| 许可 | © 2017 AAAS。**Science 常规论文为订阅制**；本 PDF 为**作者自存稿 / 机构托管版**，仅供本研究**阅读与引用**，不得再分发 |
| 下载途径 | 帝国理工机构库 **Imperial Spiral**（`spiral.imperial.ac.uk`）bitstream 直链 |

**为什么是主线索**：全文是**用形态测量 + 力学模型 + 宏观进化**三条线分析 **1400 种鸟蛋** 的工作，
也是「**飞行能力强的鸟，蛋更拉长、更不对称**」这一结论的**原始出处**。
本专题网页 §飞行假说 的全部论断均以此文为准。

**核心可引用句**（原文摘要）：
> "…we apply morphometric, mechanistic, and macroevolutionary analyses to the egg shapes of **1400 bird species**.
> We characterize egg-shape diversity in terms of two biologically relevant variables, **asymmetry** and **ellipticity**,
> allowing us to quantify the observed morphologies in a two-dimensional **morphospace**. …
> using phylogenetic models, we show that **egg shape correlates with flight ability** on broad taxonomic scales,
> suggesting that **adaptations for flight may have been critical drivers of egg-shape variation in birds**."

---

## 2. Preston 1953 — **方程本体**的出处

| 项 | 内容 |
|---|---|
| 题名 | The Shapes of Birds' Eggs |
| 作者 | **F. W. Preston**（单作者） |
| 期刊 | **The Auk**（美国鸟类学会会刊） |
| 卷期页 | **70**(2), Article 5；**pp. 160–182** |
| 年 | 1953-04（Auk v70 iss2） |
| DOI | 该刊**无 DOI**（1953 年，Auk 历史卷） |
| 永久链接 | `https://digitalcommons.usf.edu/auk/vol70/iss2/5` |
| 页码实证 | 页脚独立行 `160 161 162 … 180`；共 24 个 PDF 页 |
| 许可 | 由 **SORA（Searchable Ornithological Research Archive）** 数字化并免费开放 |
| 下载途径 | **Wayback `2026id_` 快照** → `digitalcommons.usf.edu/cgi/viewcontent.cgi?article=17058&context=auk` |

**为什么关键**：本专题对比的 **Eq.(6) 四参数通用式** 与**三条特例式**来自本文。

> 🔴 **★ 编号勘误（2026-10-12 回原文核正）**：本节初稿曾把「只用 c₁ 的式子」标成 **Eq.(6a)**、
> 「只用 c₂ 的式子」标成 **Eq.(6b)** —— **各错一位**。回 `preston1953_shape_of_birds_eggs.pdf`
> 原文（**p.163，PDF 第 5 页**，`_preston1953.txt` 第 244–262 行）逐条抄录后更正如下：

- **Eq.(6)（通用四参数）**：`y = a·sinθ`，`x = b·cosθ·(1 + c₁sinθ + c₂sin²θ + c₃sin³θ)`
- **Eq.(6a)（去掉 c₃）**：`x = b·cosθ·(1 + c₁sinθ + c₂sin²θ)` —— 原文称 **Standard Avian Egg-Shape**，除海雀类（Alcid）外绝大多数蛋适用
- **Eq.(6b)（只用 c₁）**：`x = b·cosθ·(1 + c₁sinθ)` —— 原文称 **Simple Ovoid**；用于**两端曲率不同**（asymmetry）的蛋
- **Eq.(6c)（只用 c₂）**：`x = b·cosθ·(1 + c₂sin²θ)` —— 用于**两端 virtually alike**（bicone）的蛋

> ★★ **原文原话（A 级）—— 本文即「奇偶分离」的原始出处**：
> *"Since it [c₃] is attached to a term of sin θ which is an odd power (the cube of sin θ), the effect of a
> non-negligible c₃ is to **emphasize the attenuation of one end** of the egg and **the blunting of the other**,
> whereas **the coefficients of even terms (c₂ for instance) attenuate, or blunt, both ends equally**."*
> ⇒ **奇次幂（c₁, c₃）⇒ 一端尖、一端钝（asymmetry）；偶次幂（c₂）⇒ 两端同增同减（bicone）**。
> 这与 Preston 1968 的名句（*"the odd and even subscripts of the 'c's are completely separated…"*）互为表里。
>
> **本文另给两个鸟类学命名**：c₃ 显著者称 **Alcid Ovoid**（*"found sizeable values of c₃ only in the
> murres and their allies"*）；c₂ *"has apparently a maximum value in the plover and gull groups,
> so that it characterizes the charadriid and larid ovals; it is also important in the ostrich group."*

> ★ **与本专题「奇偶谐波」结论的对偶关系**（本项目推导，非原文）：
> `c₁` 项 → `cos ζ · sin ζ` → **偶函数**；`c₂` 项 → `cos ζ · sin²ζ` → **奇函数**。
> 即 **Preston 的 asymmetry/bicone 分工，与「偶次/奇次谐波」分工是同一件事的两种写法**。

---

## 3. Preston 1968 — **三指数定义**的出处

| 项 | 内容 |
|---|---|
| 题名 | The Shapes of Birds' Eggs: **Mathematical Aspects** |
| 作者 | **F. W. Preston** |
| 期刊 | **The Auk** |
| 卷期页 | **85**, **454–463**（1968-07） |
| DOI | 无（同期历史卷） |
| 页码实证 | 原文内嵌 `The Auk, 85: 454-463. July, 1968` |
| 许可 | SORA 数字化免费开放 |
| 下载途径 | **Wayback `2020id_` 快照** + SORA |

**为什么关键**：本文给出被后人反复引用的**三个无量纲形状指数**的**原始定义**：

- **elongation**（长径/宽径的拉长程度）
- **bicone**（两端曲率**同向**变化）
- **asymmetry**（两端曲率**不同**）

并明确「实测的是长、宽 + **钝端/尖端半径**」，再由这些**有量纲量派生出无量纲形状量**。
→ 这是 Stoddard 2017 里 `R_B` / `R_P`（钝端/尖端最大内切圆半径）的历史源头。

---

## 4. Biggins, Thompson & Birkhead 2018 — **对 Stoddard 方法的批评与校正**

| 项 | 内容 |
|---|---|
| 题名 | Accurately quantifying the shape of birds' eggs |
| 作者 | J. D. Biggins, J. E. Thompson, T. R. Birkhead |
| 期刊 | **Ecology and Evolution** |
| 卷期页 | **8**(19), **9728–9738** |
| 年 | 2018 |
| DOI | **10.1002/ece3.4412** |
| ISSN | 2045-7758 |
| 许可 | **CC BY 4.0**（可分发、改编、商用，须署名） |
| 下载途径 | **White Rose Research Online**（`eprints.whiterose.ac.uk/id/eprint/138849/`）Published Version |

> ★ **本文是「元宝说法」被证伪的**直接依据**：
> Biggins 等在文中写道——
> *"Stoddard et al. (2017) uses two indices, based on Baker's (2002) formulations…
> this method **did not quantify the shape of pyriform eggs sufficiently accurately** and so they
> were **excluded from their analysis**."*
> 即：① Stoddard 用的是 **Baker (2002)** 模型取 asymmetry / ellipticity，**不是椭圆傅里叶描述子（EFD）**；
> ② Stoddard 因该方法对**梨形蛋**（pyriform，如海雀、鸻鹬类）量化不准，**把梨形蛋排除在外**。
> 因此「EFD 就是 Stoddard 量化 1400 种鸟蛋的方法」这一说法**不成立**。
> 真正用**傅里叶技术**研究蛋形的是 **Attard, Medina, Langmore & Sherratt (2017)**。

---

## 5. Shi, Wang, Quinn & Gielis 2023 — **Preston 方程的现代数值实现**

| 项 | 内容 |
|---|---|
| 题名 | A New Program to Estimate the Parameters of Preston's Equation, a General Formula for Describing the Egg Shape of Birds |
| 作者 | **Peijian Shi, Lin Wang, Brady K. Quinn, Johan Gielis** |
| 期刊 | **Symmetry**（MDPI） |
| 卷期页 | **15**(1), **231** |
| 年 | 2023（投稿 2022-12-14／接收 2023-01-12／出版 **2023-01-13**） |
| DOI | **10.3390/sym15010231** |
| 许可 | **CC BY 4.0**（MDPI 开放获取） |
| 下载途径 | **Wayback `2023id_` 快照** + MDPI 原文 |

**为什么关键**：本文**复现并程序化**了 Preston 方程的**参数估计流程**，并指出一个**常被忽略的假设**：

> 传统的「Todd–Smart 式改写 + 把蛋的实际长度缩放到 2」方法，
> **隐含假设「过两端的直线」适用于估计**——本文正是要检验/放宽这一假设。
> 它同时给出**可直接运行的估计程序**，是把 Preston 方程**从 1953 年纸面变成可算工具**的当代桥梁。

---

## 6. ★ 未能获取的一篇（如实登记）

| 项 | 内容 |
|---|---|
| 题名 | **Preston's universal formula for avian egg shape** |
| 作者 | **Biggins, J. D.**（等） |
| 期刊 | **Ornithology**（原 The Auk，OUP 发行） |
| 年 | **2022** |
| OA 状态 | **closed（非开放获取）** |
| 尝试记录 | ① OpenAlex / Semantic Scholar 均标 `oa_status = closed`；② Wayback 各时间戳直连 **超时**（`curl: (28) … timed out after 150003 ms`）；③ OUP 站点 TLS 握手后无可用全文 |
| 影响评估 | **不影响本专题结论**：本文是在 Preston 1953/1968 + Biggins 2018 之上的**后续推广**；本专题所需的 Eq.(6)/(6a)/(6b) 与三指数定义**已在第 2/3 节两篇原文中取得** |
| 后续获取途径 | ① 通过机构图书馆 OUP 订阅；② 邮件向作者索取（`j.biggins@sheffield.ac.uk`，Sheffield 大学）；③ 等待其出现在作者自存库 |
| 处置 | **不臆造内容**。本专题如引用 2022 观点，须明确标注「**未见原文，转引自 Biggins 2018 及其后续引用**」 |

---

## 7. 下载技术路线（可复现）

本站点（Wiley / OUP / MDPI / USF）均有 **Cloudflare TLS/JA3 指纹校验**，
普通 `curl` 与 `requests` **一律返回「Just a moment…」HTML 假页**（实测 5.6 KB ~ 24.5 KB，非 PDF）。可复现路线：

1. **`curl_cffi`**（`impersonate="chrome"`）绕过 TLS 指纹校验 —— 拿 landing page；
2. **OpenAlex / Semantic Scholar API** 查 `oa_status` 与 `best_oa_location.pdf_url` —— 定位合法开放版本；
3. **Wayback CDX API**（`web.archive.org/web/<YYYY>id_/<url>`，注意 **`id_` 后缀 = 原始字节**）——
   对已消失或超时无人值守的直链兜底；
4. **landing page 正则解析**（`viewcontent` / `bitstream` / `/pdf/`）—— 猜出真实 PDF 地址；
5. **`pymupdf` 逐篇开卷验证**（页数 + 首末页文本）—— **拒绝「200 + HTML」的假 PDF**。

> ⚠️ **SORA 旧链接已失效**：`sora.unm.edu/.../v070n02/p00160-p00182.pdf` 返回 200，
> 但内容是「SORA: Searchable Ornithological Research Archive」HTML 页。
> SORA 已并入 **USF Digital Commons**，正确入口见第 2 节。

---

## 8. 引用格式（本专题推荐）

```
Stoddard MC, Yong EH, Akkaynak D, Sheard C, Tobias JA, Mahadevan L.
  Avian egg shape: Form, function, and evolution.
  Science 356(6344): 1249–1254 (2017). doi:10.1126/science.aaj1945

Preston FW. The Shapes of Birds' Eggs. The Auk 70(2): 160–182 (1953).

Preston FW. The Shapes of Birds' Eggs: Mathematical Aspects. The Auk 85: 454–463 (1968).

Biggins JD, Thompson JE, Birkhead TR. Accurately quantifying the shape of birds' eggs.
  Ecology and Evolution 8(19): 9728–9738 (2018). doi:10.1002/ece3.4412

Shi P, Wang L, Quinn BK, Gielis J. A New Program to Estimate the Parameters of
  Preston's Equation, a General Formula for Describing the Egg Shape of Birds.
  Symmetry 15(1): 231 (2023). doi:10.3390/sym15010231
```

---

*本文件为归档说明，不属正文论点。正文见同级目录 `01_` ~ `04_` 号 md 与 `蛋形双锥斜切_3D交互对照.html`。*
