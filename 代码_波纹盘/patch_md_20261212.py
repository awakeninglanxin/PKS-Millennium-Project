# -*- coding: utf-8 -*-
"""补丁MD-20261212：配套 md 文档同步到 p183/p184。
幂等：每处 rep 要求 old 命中 1 次；已改过的文件直接跳过（检测 MARK）。
"""
import io, os

BASE = os.path.dirname(os.path.abspath(__file__))
MARK = '同步至补丁184 2026-12-12'

def load(name):
    return io.open(os.path.join(BASE, name), encoding='utf-8').read()

def save(name, s):
    io.open(os.path.join(BASE, name), 'w', encoding='utf-8', newline='\n').write(s)

def rep(s, old, new, tag):
    c = s.count(old)
    if c != 1:
        raise SystemExit('[锚点失败] %s 命中 %d 次' % (tag, c))
    return s.replace(old, new, 1)

# ============ 1. 三视图数学原理与工序 ============
f = 'AAA_双波纹盘EGD实验台_三视图数学原理与工序.md'
s = load(f)
if MARK not in s:
    s = rep(s, '（补丁158 后，1,061,936 B / 7,851 行）',
            '（补丁184 后，1,103,981 B / 8,509 行；'+MARK+'）', 'tri-head')
    # 行号映射表（左=p158旧，右=p184实测）——总纲块
    s = rep(s, '↓  profSrcOf()                       L2008  —— 只做视图→数据源映射',
            '↓  profSrcOf()                       L2077  —— 只做视图→数据源映射', 'tri-l2008')
    s = rep(s, '↓  profBuild()                       L2481  —— 分派到三条建表函数',
            '↓  profBuild()                       L2826  —— 分派到三条建表函数', 'tri-l2481')
    s = rep(s, '↓  profSync() / profZ()              L2584 / L2511 —— 缓存签名校验 + ρ 插值',
            '↓  profSync() / profZ()              L2929 / L2856 —— 缓存签名校验 + ρ 插值', 'tri-lsync')
    s = rep(s, 'buildSheet(kind)                        L3113 起 —— 半径/高度场/法向/网格',
            'buildSheet(kind)                        L3429 起 —— 半径/高度场/法向/网格', 'tri-l3113')
    s = rep(s, '↓  posAt(ii,jj,d,out)                L3296  —— d=0 内表面，d=tN 外表面',
            '↓  posAt(ii,jj,d,out)                L3670  —— d=0 内表面，d=tN 外表面', 'tri-l3296')
    s = rep(s, '`profSrcOf()`（L2008–2026）', '`profSrcOf()`（L2077–2095）', 'tri-profsrc')
    s = rep(s, '### 2.1 环律：径向进度 ρ ↔ 半径 r（L1437–1451）',
            '### 2.1 环律：径向进度 ρ ↔ 半径 r（L1505–1519）', 'tri-l1437')
    s = rep(s, '### 2.2 间隙律：h(r)（L1454–1463）',
            '### 2.2 间隙律：h(r)（L1522–1531）', 'tri-l1454')
    s = rep(s, '`buildSheet` L3375 附近', '`buildSheet` L3756 附近', 'tri-l3375')
    s = rep(s, '（L3241–3253）', '（L3490–3502）', 'tri-l3241')
    s = rep(s, '（L2607）', '（L2952）', 'tri-l2607')
    s = rep(s, '### 3.1 蛋弧母线 `eggPt(t,b,k,c,tri,nomod)`（L3881–3910）',
            '### 3.1 蛋弧母线 `eggPt(t,b,k,c,tri,nomod)`（L4259–4288）', 'tri-l3881')
    s = rep(s, '### 3.2 母线缓存 `egg86Bus()`（L2985–3012）',
            '### 3.2 母线缓存 `egg86Bus()`（L3346–3373）', 'tri-l2985')
    s = rep(s, '### 4.1 原始生成式（L4988–4996）',
            '### 4.1 原始生成式（L5429–5437，函数 `p22x/p22y`）', 'tri-l4988')
    s = rep(s, '### 4.2 amp 族 `p22amp(t,N)`（L4980–4987）',
            '### 4.2 amp 族 `newFamAmp()`（L2135 起，22_ 由 `p22amp` L5406 分派）', 'tri-l4980')
    s = rep(s, '### 4.3 建表与比例尺 `profBuildP22()`（L2441–2455）',
            '### 4.3 建表与比例尺 `profBuildP22()`（L2783–2797）', 'tri-l2441')
    s = rep(s, '（L2028 p27off）', '（L2097 p27off）', 'tri-l2028')
    s = rep(s, '### 5.2 截面解 `p27sec(t,N,m)`（L2039–2060）',
            '### 5.2 截面解 `p27sec(t,N,m)`（L2108–2129）', 'tri-l2039')
    s = rep(s, '（L2465）', '（L2809）', 'tri-l2465')
    s = rep(s, '### 5.3 平移 + 衰减 `p27secT()`（L2119–2124）',
            '### 5.3 平移 + 衰减 `p27secT()`（L2267–2272）', 'tri-l2119')
    s = rep(s, '### 5.5 建表 `profBuildP27()`（L2457–2478）',
            '### 5.5 建表 `profBuildP27()`（L2800–2821）', 'tri-l2457')
    s = rep(s, '### 5.6 一键寻优 `p27Opt()`（L2157 起）',
            '### 5.6 一键寻优 `p27Opt()`（L2308 起）', 'tri-l2157')
    # amp 档位：补 p183 之后的真实档位
    s = rep(s, '```\nlN = ln(N+1)\noff   : (当前 UI 已无此族，保留判断位)\nexp   : exp(−p·t/2π)/lN\np=1   : 1/((1+t/2π)·lN)                 ← 原式逐位\n其他 p: 1/(1+t/2π)^p / lN\n```',
            '```\namp 族（p183 后 22_ 共 7 档：pow / exp / eqvol / eqana / oct / hyp / step；off 已撤）：\n  pow  : 1/(1+t/2π)^p / ln(N+1)      p=1 即原式逐位\n  exp  : exp(−p·t/2π)/ln(N+1)\n  eqvol: 离散等体积 amp（27_ 严格，22_ 近似）\n  eqana: 等体积解析式 A(t)，κ 恒 =P22_EK（补丁164/167）\n  oct  : 八度量化包络 oct_octave（补丁177）\n  hyp  : 纯 1/t，h(t)=t₀/t —— 补丁183 删掉 ham 调制与降频按钮后固定为此式\n  step : 面积阶梯 area_step（补丁177）\n新三档通用包络 A(t)^s，`s=P22_ENVS` 由一键寻优二分到最小缝 1mm（补丁178/178b）。\n```', 'tri-amp-p22')
    s = rep(s, '| amp | `MU·tap(ρ)·ref`，`ref=(g−0.86/Rref)/2` | `1/((1+t/2π)^p·ln(N+1))` 等 | 同形四族 + eqvol |',
            '| amp | `MU·tap(ρ)·ref`，`ref=(g−0.86/Rref)/2` | 7 档（pow/exp/eqvol/eqana/oct/hyp/step） | 8 档（含 off，hyp 纯 1/t） |', 'tri-table-amp')
    s = rep(s, '2. **环律/间隙律**：默认 `r₀=0` ⇒ `hN≡1`，对间隙链无效；剖面 hash 会随环律变，但 3D Mesh 是否完全跟随尚未最终取证。',
            '2. **环律/间隙律**（12-12 已闭环，见当日 memory）：`r₀=0` ⇒ `hN≡1`，四档数学退化为一条，点了没反应是退化不是坏按钮；`r₀>0` 时真正独立的只有「对数+守恒锁」一档（h∝(r₀/r)²）。两档只进 3D 与缝宽读数，不进蛋形曲线（cvEgg 不变）。', 'tri-boundary2')
    s = rep(s, '6. **快照恢复**（补丁135）：打开网页用保存的寻优快照，不重跑；改参数后需手动触发寻优才更新最优解。',
            '6. **快照恢复**（补丁135）：打开网页用保存的寻优快照，不重跑；改参数后需手动触发寻优才更新最优解。\n7. **摆线档**（补丁183）：`hyp` 固定纯 `t₀/t`，p180 调制滑条与 p182 降频按钮已彻底删除；旧存档 ham/freq 字段静默忽略。', 'tri-boundary7')
    s += '\n\n---\n\n> 本轮同步（'+MARK+'）：行号按 p184 产物 Python 实读全量重映射；amp 档位补 p177/178b/183；边界第2条按 12-12 三轮 CDP 实测闭环。\n'
    save(f, s)
    print('OK tri', len(s.encode('utf-8')))

# ============ 2. 升级路径详解 ============
f = 'AAA_双波纹盘EGD实验台_升级路径详解_补丁01-158.md'
s = load(f)
if MARK not in s:
    s = rep(s, '> - 当前交付（补丁158）：**1,061,936 B / 7,851 行**（Python 读磁盘实算，utf8 字节 + `splitlines()`）',
            '> - 当前交付（补丁184）：**1,103,981 B / 8,509 行**（Python 读磁盘实算，utf8 字节 + `splitlines()`；'+MARK+'）', 'up-head')
    s = rep(s, '# 双波纹盘 EGD 实验台 · 升级路径详解（补丁 01–158）',
            '# 双波纹盘 EGD 实验台 · 升级路径详解（补丁 01–184）', 'up-title')
    # 版本地图追加期 8
    s = rep(s, '| 7 | 2026-12-11 下午 | 139–148 | 臂数双向联动、缓存链修复、红圈落点、平移跟手、盘心破面、删三档新视图 |',
            '| 7 | 2026-12-11 下午 | 139–148 | 臂数双向联动、缓存链修复、红圈落点、平移跟手、盘心破面、删三档新视图 |\n'
            '| 8 | 2026-12-11 夜 → 12-12 | 149–184 | 真法向/环律统一、22_ 等体积解析式、三档新 amp、1mm 寻优口径、删摆线调制与降频、文案全量重写 |', 'up-map8')
    # 附录B 追加
    s = rep(s, '## 12. 附录 B：当前最终态（补丁158 之后）',
            '## 12. 附录 B：当前最终态（补丁184 之后）', 'up-appb')
    s = rep(s, '- **未结案**：大板厚 offset 自交的 `d_max` 上限/等距面裁剪；环律/间隙律在 `r₀=0` 时 `hN≡1` 的失效边界。',
            '- **amp 档**：22_ 七档（pow/exp/eqvol/eqana/oct/hyp/step）、27_ 八档（含 off）；`hyp` 在补丁183 后固定纯 `t₀/t`（调制/降频已删）。\n'
            '- **寻优口径**：补丁179 起 `egapMM` 取 `|PROF_UP−PROF_DN|` 绝对值；新三档以 `A(t)^s` 二分 s 命中 1mm。\n'
            '- **文案**：补丁184 全量重写「九 · 本次改动」34 条，修正旧清单 arm=12 假信息（真值 0）。\n'
            '- **未结案**：大板厚 offset 自交的 `d_max` 上限/等距面裁剪；环律/间隙律 `r₀=0` 退化已定位（12-12），未改默认 UI。', 'up-end')
    s += '\n\n---\n\n> 本轮同步（'+MARK+'）：标题/头部/版本地图/附录B 更新到 p184；p159–184 逐补丁明细见工作区 memory `2026-12-12.md`，本文不伪造未留 print 的编号细节。\n'
    save(f, s)
    print('OK upgrade', len(s.encode('utf-8')))

# ============ 3. 纯干货经验总结 ============
f = 'AAA_双波纹盘EGD实验台_纯干货经验总结.md'
s = load(f)
if MARK not in s:
    s = rep(s, '> 项目：双波纹盘 EGD 实验台；生成器 `_gen_egd_page.py`；补丁 1–158（2026-11-13 → 2026-12-11）。',
            '> 项目：双波纹盘 EGD 实验台；生成器 `_gen_egd_page.py`；补丁 1–184（2026-11-13 → 2026-12-12；'+MARK+'）。', 'dry-head')
    s += ('\n\n---\n\n## 附：2026-12-12 新增经验（补丁177–184，可复用）\n\n'
          '### A. 多处 rep 累积的文本块，必须在产物层整段替换（补丁184）\n'
          '- **现象**：`kv3` 清单由生成器早期字面 + 后续多次 rep 追加组成，改早期字面只换开头，旧条目留在后面造成新旧混杂。\n'
          '- **做法**：从**产物 HTML** 取完整块作 OLD（本次 3637 B），整段 rep 到 NEW（6334 B），用 `repr()` 序列化避免转义。\n'
          '- **判据**：替换后旧假信息计数 0、新条数 34、CDP 首帧异常 0。\n\n'
          '### B. 首帧异常必须抓，零 NaN 不等于零异常（补丁180 黑屏教训）\n'
          '- **现象**：滑条变量 `P22_HAM` 的 `toFixed()` 在首帧早于初始化执行 ⇒ 异常链 ⇒ 3D 黑屏。\n'
          '- **做法**：`Runtime.exceptionThrown` 从导航前挂上；JS 侧 `typeof X !== \'number\' || !isFinite(X)` 守卫。\n\n'
          '### C. 数学等价性先证再删（补丁182/183）\n'
          '- **现象**：`h=(t₀/t)[1+ham·cos·sin(f·t)]`，ham=0 时 f=2 与 f=1 PNG 逐字节相同（31919 B）。\n'
          '- **做法**：先 CDP 出四组对照图 + 波峰计数，证实降频只在 ham>0 生效，再按师示彻底删。\n\n'
          '### D. 截图先证拍到目标（SOUL A14，补丁182 踩坑）\n'
          '- **现象**：`cvTop=-2274 < ih=482`，截图拍到面板不是画布；四图字节相近也不同。\n'
          '- **做法**：`canvas.toDataURL()` 直接导画布，或 `position:fixed` 钉到视口；拼接图放大后逐张真看。\n')
    save(f, s)
    print('OK dry', len(s.encode('utf-8')))

# ============ 4. EGD算法数学说明：头部现行默认假信息 ============
f = 'AAA_双波纹盘_EGD算法_数学说明.md'
s = load(f)
if MARK not in s:
    s = rep(s, '> 现行默认：`r₀=0.22, N_R=3, N_arm=12, H=0.16, µB=µA=0.90, taper=0.12, b₁=2.00,`',
            '> ⚠️ **本节「现行默认」为 2026-11-13 历史快照，不是当前 p184 默认值**（'+MARK+'）：\n'
            '> 当前实测 `r₀=0（无通孔）、N_arm=0（同心环）、µB=µA=0.90`，旧清单「N_arm 默认改为 12」已被补丁184 判定为假信息并改正。\n'
            '> §12/§15 对 N_arm 的推演仍作为**判据与权衡**保留，但默认值以页面实测为准。\n'
            '> 历史默认：`r₀=0.22, N_R=3, N_arm=12, H=0.16, µB=µA=0.90, taper=0.12, b₁=2.00,`', 'egd-head')
    s += '\n\n---\n\n> 本轮同步（'+MARK+'）：仅修正头部「现行默认」时效声明；§1–§18 的数学推导与历史快照原样保留，不改写历史论证。\n'
    save(f, s)
    print('OK egd', len(s.encode('utf-8')))

# ============ 5. 等体积 amp 推导：尾部补丁索引续接 ============
f = '双波纹盘_等体积amp与起点可调_数学推导.md'
s = load(f)
if MARK not in s:
    s = rep(s, '`patch152.py`（等体积 amp + 起点滑条）→ `patch153.py`（文案/控件连带）→ `patch154.py`（交叉段退化）→ `patch155.py`（寻优纳入 eqvol）→ `patch156.py`（寻优 SH 同步 + 扫全起点）→ `patch157.py`（eqvol 专门评分通道）。备份 `.bak_before_p152` ~ `.bak_before_p157`。',
            '`patch152.py`（等体积 amp + 起点滑条）→ `patch153.py`（文案/控件连带）→ `patch154.py`（交叉段退化）→ `patch155.py`（寻优纳入 eqvol）→ `patch156.py`（寻优 SH 同步 + 扫全起点）→ `patch157.py`（eqvol 专门评分通道）。备份 `.bak_before_p152` ~ `.bak_before_p157`。\n\n'
            '**后续（'+MARK+'）**：`patch164/167` 把 eqvol 推广为解析式 `eqana`（κ 恒 =P22_EK、中心线+闭式半缝宽，22_/27_ 都有）；'
            '`patch177` 增 oct/hyp/step 三档包络；`patch178/178b` 新档以 `A(t)^s` 二分 s 命中 1mm 缝；'
            '`patch179` 缝宽改绝对值口径；`patch183` 把 hyp 固定为纯 `t₀/t`（调制/降频删除）。'
            'amp 族现状：22_ 七档、27_ 八档，本文 eqvol 推导仍成立（新档是**外乘包络**，不改 `dV=g·r·dr·2π` 这条约束）。', 'eqvol-tail')
    save(f, s)
    print('OK eqvol', len(s.encode('utf-8')))

print('ALL DONE', MARK)
