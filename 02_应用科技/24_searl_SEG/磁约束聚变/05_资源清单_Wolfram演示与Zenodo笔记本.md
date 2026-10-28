# 05 · 资源清单 —— Wolfram 演示与 Zenodo 学术笔记本

> **日期**：2026-10-08 ｜ **核实状态**：Zenodo 两条 ✅ 已逐条打开核对（标题/作者/大小/内容一致）；Wolfram 演示条目 🔶 来自元宝对话（下载地址模式为公开已知做法 📐）；"Wolfram 无仿星器 MHD 平衡演示"这一判断 🔶 单一来源。

---

## 一、先说清一个边界

Wolfram 演示项目（13000+ 个）偏教学向，等离子体**磁约束**这块基本空白 🔶——没有现成的仿星器/托卡马克 MHD 平衡演示。所以清单分两类：**Wolfram 上能下的**是"带电粒子在磁场中"的基础演示；**真正学术级的仿星器 Mathematica 笔记本在 Zenodo**。

## 二、Wolfram 演示项目（可直接下 .nb）

**下载方法**：打开演示页找 "Download Source Code"；或直接拼
`https://www.wolframcloud.com/objects/demonstrations/{英文名}-source.nb` 📐

| 演示 | 地址 | 看点 |
|---|---|---|
| Charged Particle in a Uniform Magnetic Field | demonstrations.wolfram.com/ChargedParticleInAUniformMagneticField/ | 均匀场回旋 |
| Charged Particle Subjected to Lorentz Force | demonstrations.wolfram.com/ChargedParticleSubjectedToLorentzForce/ | 洛伦兹力 |
| Motion of a Charged Particle in an Electromagnetic Field | demonstrations.wolfram.com/MotionOfAChargedParticleInAnElectromagneticField/ | E×B 漂移 |
| **Dipole Fields Are Complicated** ⭐ | demonstrations.wolfram.com/DipoleFieldsAreComplicated/ | **唯一能看到磁镜反射的**：粒子沿磁力线螺旋前进，到强场处被反弹，久跑形成"磁壳"（范艾伦带雏形）——与磁镜约束同一套原理 |
| Magnetic Field of a Solenoid | demonstrations.wolfram.com/MagneticFieldOfASolenoid/ | 螺线管场（Anu 螺旋的最近亲，见 `06`） |
| Particle Motion in a Penning Trap | demonstrations.wolfram.com/ParticleMotionInAPenningTrap/ | 佩宁阱 |

`.nb` 是完整源码，用 Mathematica 或**免费的 Wolfram Player** 打开。

## 三、Zenodo 真·仿星器笔记本（重点）✅

| # | 记录 | 核实到的信息 |
|---|---|---|
| 1 | **doi.org/10.5281/zenodo.8344200** | 《Trapped-particle precession and modes in quasi-symmetric stellarators and tokamaks: a near-axis perspective》配套材料；Eduardo Rodriguez、Ralf Mackenbach（马普所 IPP Greifswald）；**含 plotting 脚本 + 支撑主推导的 Mathematica notebooks + 近轴构造 + VMEC 平衡文件**；**160.0 MB**（Zenodo_repo.zip，md5 835e4d…）；发布 2023-07-26（v2） |
| 2 | **zenodo.org/records/10203417** | 《The maximum-J property in quasi-isodynamic stellarators》补充材料；Rodriguez（+贡献者 Alan Goodman）；**含近轴代数 Mathematica notebooks + 平衡文件 + 作图脚本**；**142.7 MB**（maxJ_zenodov1.0.zip，md5 813571…）；发布 2023-11-24 |

配套代码库：**github.com/RalfMackenbach/AEpy**（最新版代码在这里，Zenodo 存的是论文所用版本）。
作者一系做近轴展开与准对称/准等动仿星器——与 `03` 里的 NAE、准对称性直接对得上。

## 四、Grad 猜想材料本体 ✅

| 资源 | 地址 | 说明 |
|---|---|---|
| Landreman 论文 | **arxiv.org/abs/2609.26742** | 两族显式解；v1 2026-09-22 |
| GSJT 证明 | **arxiv.org/abs/2609.24739** | 147 页 + Lean 4；v1 2026-09-21 |
| **Landreman 的对话 PDF + 验证脚本** | **github.com/landreman/analytic_3d_equilibria** ✅（2026-10-08 从 arXiv HTML 版链接里挖到） | 三段对话导出 PDF（1.5 MB）+ DESC/SymPy/Mathematica 脚本，提示词全公开。**已归档** → `_归档下载/` |
| DESC 求解器 | github.com/PlasmaControl/DESC 📐 | Python 仿星器平衡求解器（论文验证用它） |

## 四之二、已归档实物（2026-10-08）✅

链接里出现的 GitHub 仓库与笔记本**已下载解压**到同级目录 **`_归档下载/`**（约 580 MB）：

- **4 个 GitHub 仓库**：landreman/analytic_3d_equilibria（18.2 MB）、lukasliehr/Grad-Conjecture（6.2 MB，5847 个 .lean）、
  quinntpratt/gf_analytic_equilibrium（26 KB）、RalfMackenbach/AEpy（159.6 MB）
- **5 个笔记本**（`.nb` ×2、`.ipynb` ×3）→ `_归档下载/nb/`
- **Zenodo 两个大包**（160 MB + 142.7 MB，含真·仿星器 `.nb` 与 VMEC 平衡文件）
- ⚠️ **Wolfram 演示 `.nb` 未取得**：本机到 wolframcloud.com 不通（实测 HTTP 000），需浏览器手动下载

详见 **`_归档下载/00_归档清单.md`**。

## 五、建议的下载顺序

1. **想"能跑、能改参数看磁力线怎么绕"** → Wolfram 那 6 个（分钟级）；
2. **想要"真正的仿星器平衡计算"** → Zenodo 两个（各 100+ MB，解压后看 `.nb` 对应论文哪条公式）；
3. **想复现"金标准"用法** → 拉 DESC + Landreman 的 arXiv 源，把两族解析解喂进去测收敛阶（配合本目录 `04` 的自检思路）。

> ⚠️ 提醒：Zenodo 大包下载后先核对 md5（表中已给前缀），再解压。
