# -*- coding: utf-8 -*-
"""
patch_egg_md_seedgeom_20261105.py
把 v9.43「赤道薄盘几何三参数」写进三份已有 md，并更正「只占泡高 6%」的误读。

铁律：
  1. 全部预检通过才写盘；任何一条不中 ⇒ 立即退出，一个字节都不动。
  2. 先写 .tmp，复核关键标记，再 copyfile 覆盖（保 inode / 保硬链）。
  3. 纯 LF。
"""
import io, os, sys, shutil

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"

# ---------------------------------------------------------------- 片段

NEW_IV = r"""初值（**v9.43 起三个量都是页面滑杆**，出厂值逐位复现旧式）：

$$\rho_0=\underbrace{r_{\mathrm{in}}\,s}_{\text{内圈起点}}+U(0,1)\cdot\underbrace{w\,\rho_e(0)}_{\text{环带宽度}},
\qquad \varphi_0\sim U(0,2\pi),\qquad
|z_0|\sim U\!\left(\tfrac{h}{6},\,h\right)\cdot s,\quad z_0\ \text{上下各半}$$

| 参数 | 页面滑杆 | 出厂值 | 公式里的位置 | 可调范围 |
|---|---|---|---|---|
| $h$ | 薄盘半厚 | 0.06 | $\|z_0\|$ 的上界（$\times s$） | 0.002 – 0.06 |
| $r_{\mathrm{in}}$ | 内圈起点 | 0.06 | $\rho_0$ 的**绝对偏置**（$\times s$，全式唯一要乘 $s$ 的项） | 0 – 3 |
| $w$ | 环带宽度 | 0.80 | $\rho_0$ 的**随机跨度**（$\times \rho_e(0)$，已含 $R$ 缩放） | 0.05 – 1.20 |

> 🔴 **旧文案「只占泡高 6%」是误读**：`0.06` 是**长度**（参考尺度 $R=4$ 下 $s=1$，就是 0.06），
> 不是百分比。泡高 $Z_{HI}-Z_{LO}$ 随 $\lambda$ 变：
>
> | $\lambda$ | 泡高 $H$ | $0.06/H$ | 与「6%」的倍数 |
> |---|---|---|---|
> | 0 | 8.0000 | **0.750%** | **8.00×** |
> | 0.45 | 8.7833 | 0.683% | 8.78× |
> | 1 | 11.1614 | **0.538%** | **11.16×** |
>
> 页面读数已改成运行时实算，并把**理论区间**（只由三个参数定）与 **$N=18$ 实测区间**
> （抽样，必比理论窄）分开列出。

> ⚠️ **抽样别当参数失灵**：$N=18$ 时最大 $|z_0|$ 够不到区间端点，实测上界必然小于理论上界。
> 要「贴中轴」必须**内圈起点拖到 0 ＋ 环带宽度拖小，两个一起**；只拖前者时最近那条丝
> 仍可能落在 $15\%$ 附近（实测 $13.75\%$，那是抽样下界，不是参数没生效）。

> ⚠️ **贴到 $z=0$ 就退化**：行星子全落在 $z=0$ 上即进入**精确不变流形**，整条丝退化成直线。
> 这是物理（可积子空间），不是 bug。最薄档 $h=0.002$ 时 $0.002/8=0.025\%$ 泡高，仍在流形外。

> ⚠️ **只对「赤道薄盘」档生效**：另两档（双锥漏斗 / 泡内全空间）滑杆变灰、值保留。
"""

OLD_IV = """初值：$\\rho_0\\sim U(0.06,\\,0.06+0.80\\rho_e(0))$，$\\varphi_0\\sim U(0,2\\pi)$，
$|z_0|\\sim U(0.01,0.06)$，$z_0$ 上下各半。
"""

OLD_NOTE = "> 1. **双缩放**：`seedStates` 里 `rho0 = 0.06*sc + rnd()*(0.80*g0.rhoe0)` —— **只有绝对项 0.06 要 ×sc**。因为 `rhoe0 ∝ R` 已自动缩放，整条再乘 $sc$ 会变成 $\\propto R^{2}$（实测 $R=2$ 时归一化初始半径被压到 $R=4$ 的一半 ⇒ $\\tilde\\rho_{50}$ 偏 29.3%）。"

NEW_NOTE = "> 1. **双缩放**：`seedStates` 里 `rho0 = R.seedRin*sc + rnd()*(R.seedSpan*g0.rhoe0)` —— **只有绝对项 `R.seedRin*sc` 要 ×sc**（v9.43 前写死 0.06）。因为 `rhoe0 ∝ R` 已自动缩放，整条再乘 $sc$ 会变成 $\\propto R^{2}$（实测 $R=2$ 时归一化初始半径被压到 $R=4$ 的一半 ⇒ $\\tilde\\rho_{50}$ 偏 29.3%）。\n> 1b. **`R.seedSpan` 不许乘 sc**：它乘的是 $\\rho_e(0)$，本身就是 $\\propto R$ 的量。\n> 1c. **$|z_0|$ 的上界是 `R.seedH`，也要 ×sc**：$z$ 与 $\\rho$ 同量纲，而 $Z_{HI}-Z_{LO}\\propto R$。"

SEC119 = r"""### 11.9 赤道薄盘的几何三参数（v9.43，老师 2026-11-05）

老师原话：「这模式的 6% 可以作为可调参数吗？我希望可以更加贴赤道和贴绕中轴线」。

**先纠口径**：那个「6%」是**误读**。旧代码 `|z0| ∈ (0.01, 0.06)·sc`，`0.06` 是长度不是百分比；
出厂档（$R=4$、$\lambda=0$）泡高 $H=8.0000$ ⟹ 半厚最大只占 $0.06/8=0.750\%$，与「6%」差 **8.00 倍**
（$\lambda=1$ 时 $H=11.1614$，$0.538\%$，差 **11.16 倍**）。

公式（页面 `seedStates`）：

$$\rho_0=\underbrace{r_{\mathrm{in}}\,s}_{\text{绝对项}}+\;U(0,1)\cdot\underbrace{w\,\rho_e(0)}_{\text{相对项}},
\qquad |z_0|\sim U\!\left(\tfrac{h}{6},\,h\right)\cdot s$$

| 参数 | 变量 | 滑杆 id | 出厂 | 范围 | 量纲处理 |
|---|---|---|---|---|---|
| 薄盘半厚 | `R.seedH` | `sSH` | 0.06 | 0.002 – 0.06 | $\times s$ |
| 内圈起点 | `R.seedRin` | `sSR` | 0.06 | 0 – 3 | $\times s$（**只此一项**） |
| 环带宽度 | `R.seedSpan` | `sSS` | 0.80 | 0.05 – 1.20 | $\times\rho_e(0)$，**不再乘 s** |

- **出厂三值走原式逐位复现**：`seedStates` 里判 `seedH===0.06 && seedRin===0.06 && seedSpan===0.80`
  时走旧分支，18 个种子与改动前**逐位相等**（探针 A2 守这条）。
- **两个预设**：「出厂薄盘」回三出厂值；「贴中轴」＝ `(0.06, 0, 0.15)` ⟹ $\rho$ 下界进到 $2.58\%$ 赤道半径。
- **屏上读数**（`#hSeedG`）给三组数：理论区间（三参数直接推）、$N=18$ 实测区间（抽样）、
  以及「出厂档实算 vs 6%」的倍数核对。实测**必窄于**理论 —— 那是抽样，不是参数没生效。
- **只对 `seedMode=0`（赤道薄盘）生效**，另两档滑杆 `disabled` 且置灰，值保留。
- **退化边界**：$z_0$ 全为 0 ⟹ 精确不变流形 ⟹ 丝退化成直线（物理，不是 bug）。

验收：`_probe_v9_seedgeom.py` **36 OK / 0 FAIL**；变异 m9（删一个 `+` 造成 ASI 截断）
使 H3/H4/H5 精确翻红（文案 505 → 311 字），m10（倍数分子 6→4）使 E4 单条翻红。
🔴 **新坑**：JS 字符串拼接漏 `+` 时**不报错**，ASI 直接插分号，`textContent` 在断点处硬停
（505→277 字），屏上少一整段而控制台干净 —— 只能靠「文案尾部断言 + 长度下限」抓。

---

"""

# ---------------------------------------------------------------- 执行

FILES = [
    # (相对路径, [(old, new, expect_count)], [(必须出现的新标记)])
    ('_docs/黄金极限蛋外鞘吸引子_完整数学推导.md',
     [(OLD_IV, NEW_IV, 1)],
     ['v9.43 起三个量都是页面滑杆', '8.00×', '11.16×']),
    ('_docs/黄金极限蛋外鞘_数学原理与最优解_专业解读.md',
     [(OLD_NOTE, NEW_NOTE, 1)],
     ['R.seedRin*sc', '不许乘 sc']),
    ('_docs/黄金极限蛋外鞘_v9公式总表_20261102.md',
     [('---\n\n## 12. 已知边界（诚实清单）', SEC119 + '## 12. 已知边界（诚实清单）', 1)],
     ['11.9 赤道薄盘的几何三参数', '36 OK / 0 FAIL']),
]

plan = []
for rel, reps, marks in FILES:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        sys.exit('PRE-FAIL 缺文件: ' + rel)
    s = io.open(p, 'r', encoding='utf-8').read()
    if '\r\n' in s:
        sys.exit('PRE-FAIL 有 CRLF: ' + rel)
    out = s
    for old, new, n in reps:
        c = out.count(old)
        if c != n:
            sys.exit('PRE-FAIL %s 锚点命中 %d 次（要 %d）:\n%r' % (rel, c, n, old[:90]))
        out = out.replace(old, new, 1)
    for m in marks:
        if m not in out:
            sys.exit('PRE-FAIL %s 写入后缺标记: %r' % (rel, m))
    plan.append((p, s, out))
    print('PRE-OK %-52s  %d -> %d B' % (rel, len(s.encode('utf-8')), len(out.encode('utf-8'))))

for p, s, out in plan:
    tmp = os.path.join(ROOT, '_tmp_md_' + os.path.basename(p)[-12:])
    io.open(tmp, 'w', encoding='utf-8', newline='\n').write(out)
    back = io.open(tmp, 'r', encoding='utf-8').read()
    if back != out:
        sys.exit('WRITE-FAIL 回读不一致: ' + p)
    shutil.copyfile(tmp, p)          # 保 inode
    os.remove(tmp)
    print('WROTE %-52s %d B' % (os.path.basename(p), os.path.getsize(p)))
print('ALL DONE')
