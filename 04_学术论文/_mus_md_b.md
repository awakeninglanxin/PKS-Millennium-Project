## 5. 情绪层：多维度打分的「公认坐标」

这一层不提供算法，提供的是**坐标**：如果要做「多维度打分」，维度该怎么分，别人已经替你论证过了。

### 5.1 Zentner, Grandjean & Scherer（2008）：GEMS 九因子

**一句话结论**：音乐诱发的情绪不是 Ekman 的六类基本情绪，而是九个因子：**wonder（惊奇）、transcendence（超越）、tenderness（温柔）、nostalgia（怀旧）、peacefulness（安宁）、power（力量）、joyful activation（欣快激活）、tension（紧张）、sadness（悲伤）**。其中「超越」「怀旧」是音乐特有的，日常情绪分类里没有。

**可复用的量**：9 维自评量表。本页**不测**（测不到），但它是「人给对方打分」时最该用的字段——比让人打一个 1–10 分信息量大得多。

**出处**：Zentner, M., Grandjean, D. & Scherer, K. R. (2008). Emotions evoked by the sound of music: Characterization, classification, and measurement. *Emotion* 8(4), 494–521.

**等级**：A

### 5.2 Rentfrow & Gosling（2003）：STOMP 四维

**一句话结论**：音乐偏好可以用四个维度概括：**Reflective & Complex（深沉复杂）、Intense & Rebellious（激烈叛逆）、Upbeat & Conventional（明快传统）、Energetic & Rhythmic（活力节奏）**。偏好结构是低维的。

**必须分清**：这四维说的是「**你喜欢哪一类**」，不是「**这一首好不好**」。把它当审美算法用，就是把「类型偏好」冒充「质量判断」——这是本领域最常见的偷换。

**出处**：Rentfrow, P. J. & Gosling, S. D. (2003). The do re mi's of everyday life: The structure and personality correlates of music preferences. *JPSP* 84(6), 1236–1256.

**等级**：A

### 5.3 Blood & Zatorre（2001）/ Salimpoor et al.（2011）：chill 是可测的生理事件

**一句话结论**：「起鸡皮」不是文学修辞。它伴随纹状体多巴胺释放；**预期阶段**在尾状核，**峰值阶段**在伏隔核。也就是说，愉悦有两个可分离的时间成分：想要（wanting）与得到（liking）。

**可复用的量**：无。这需要被试与 PET/fMRI。**这就是本页「测不到」的硬边界**——任何只用一段音频就能给出「多感人」的算法，都在冒充这一层。

**出处**：Blood, A. J. & Zatorre, R. J. (2001). Intensely pleasurable responses to music correlate with activity in brain regions implicated in reward and emotion. *PNAS* 98(20), 11818–11823. ／ Salimpoor, V. N. et al. (2011). Anatomically distinct dopamine release during anticipation and experience of peak emotion to music. *Nature Neuroscience* 14(2), 257–262.

**等级**：A

---

## 6. 混音与厅堂：唯一一组「正交且可算」的量

### 6.1 Ando：四个正交因子与一条显式解析式

**一句话结论**：厅堂音质的主观优选，可以由**四个相互正交的客观因子**决定：声压级 `LL`、初始时延间隔 `Δt₁`（直达声与第一次反射之间）、后期混响时间 `T_sub`、双耳互相关最大值 `IACC`。每个因子的得分是

```
S_i = − α_i · | x_i |^(3/2)     i = 1,2,3,4
x₁ = 20·log(P/P_p)，x₂ = log(Δt₁/Δt₁_p)，x₃ = log(T_sub/T_sub_p)，x₄ = IACC
```

下标 `p` 表示「优选条件下的值」。总得分按叠加原理相加。

**为什么这一条在本文档里最特殊**：这是**唯一**一条把「主观优选」写成**显式解析函数**的文献。图像侧没有等价物——那边最多是「14 个 0–1 的指标」（Ngo 2003），没有一条曲线。

**但它不能直接搬**：这四个因子描述的是**厅堂**，不是**作品**。一首录好的曲子，`IACC` 由混音决定，`T_sub` 由混响插件决定，`Δt₁` 几乎没有物理对应物。搬到录音上必须重新标定——这是本文档判定它为「A（厅堂）/ C（录音）」的原因。

**可复用的量**：`S_i = −α_i|x_i|^1.5` 这个函数形式本身值得抄：**它承认偏好是单峰的、且在峰值两侧不对称地衰减**，比线性加权更接近真实心理。

**出处**：Ando, Y. (1998). *Architectural Acoustics: Blending Sound Sources, Sound Fields, and Listeners*. AIP Press / Springer. ／ Ando, Y. & Cariani, P. (2009). *Auditory and Visual Sensations*. Springer.

**等级**：A（厅堂）／ C（录音作品）

### 6.2 ITU-R BS.1770 与 EBU R128：响度可以被标准化

**一句话结论**：响度不是主观词。BS.1770 用 K 加权 + 门限给出 `LUFS`，R128 建议节目响度 −23 LUFS、真峰值 ≤ −1 dBTP。这是「可复算」的典范。

**必须说清的**：本页**没有**实现 K 加权，用的是 dBFS-RMS。两者差多少取决于频谱，低频多的素材误差最大。这是明写在页面上的缺陷，不是隐藏的近似。流媒体平台普遍在 −14 ～ −16 LUFS 做归一，**这是平台政策，会变，不是标准**。

**出处**：ITU-R Recommendation BS.1770-4 (2015). ／ EBU Recommendation R 128 (2011, rev. 2014).

**等级**：A（标准）／ B（平台惯例）

### 6.3 Serrà et al.（2012）：过去 50 年，流行乐在三个可测量上单调漂移

**一句话结论**：46.4 万首（1955–2010，Million Song Dataset）的三项指标：**音高转换被限制**（和弦/旋律的走法越来越套路）、**音色同质化**（配器多样性 1960 年代见顶后持续下降）、**响度持续上升**（约每 8 年 +1 dB）。原话大意：一首老歌只要保持常见和声进行、换配器、把响度提上去，就能听起来很「新」。

**为什么这一条重要**：它说明「好听」的标定会**随时间漂移**。任何用旧数据训练的审美模型，都会把「当时的习惯」当成「永恒的标准」。

**可复用的量**：音高转换熵、音色多样性、平均响度三条趋势线，可作为「时代校正项」。

**出处**：Serrà, J., Corral, Á., Boguñá, M., Haro, M. & Arcos, J. L. (2012). Measuring the evolution of contemporary western popular music. *Scientific Reports* 2, 521. doi:10.1038/srep00521

**等级**：A

### 6.4 Vickers（2010）：响度战争的代价是可测的

**一句话结论**：把平均响度推高必然压缩动态范围；削波与限幅带来的是**可测量的审美代价**（瞬态丢失、听觉疲劳）。本页「纯度」轴里对削波的扣分，依据就在这里。

**出处**：Vickers, E. (2010). The loudness war: Background, speculation, and recommendations. *J. Audio Eng. Soc.*（AES 129th Convention 论文）

**等级**：B+

---

## 7. 打分器现状：全是「学一个标量」

### 7.1 Essentia / librosa：特征多，但没有「好」

**一句话结论**：这些库能给你 200 多个特征（质心、滚降、平坦度、chroma、onset、节拍、调性…），但**没有任何一个特征代表「好」**。它们解决的是「能不能算」，不是「该不该高」。

**可复用的量**：全部。本页的逐帧分析就是这类特征的手写简化版（因为要求单文件、无依赖、能离线）。

**出处**：Bogdanov, D. et al. (2013). Essentia: An audio analysis library for music information retrieval. *ISMIR*. ／ McFee, B. et al. (2015). librosa: Audio and music signal analysis in Python. *SciPy*.

**等级**：A（工程事实）

### 7.2 MusicRL（2024）：把「一群人喜欢」学成奖励函数

**一句话结论**：用人类偏好的强化学习（RLHF）对齐音乐生成，奖励模型本质就是「一群人平均会喜欢什么」。这与图像侧的 NIMA / LAION 同构——**它测的是多少人的偏好，不是好不好**。

**出处**：Google DeepMind, MusicRL (2024, arXiv；正式版见 ICML 2024)。检索时以标题为准。

**等级**：B

### 7.3 为什么音乐侧没有出现 NIMA

**三个原因，都是硬约束**：

1. **没有「美」的数据集。** 图像有 AVA（约 25 万张图、每人打 1–10 分）。音乐没有等价物：有情绪标签（last.fm、MTG-Jamendo）、有流行度（播放量）、有偏好对（RLHF 数据），但**没有逐首的美学评分**。
2. **音乐是时间艺术，一段 3 分钟的歌无法「一眼定分」。** 图像打分只需看 1 秒，音乐打分需要听完整段，标注成本高一个数量级。
3. **「好听」与「熟悉」在音乐里几乎不可分离**（mere exposure 效应在音乐上远强于图像）。这让「独立评分」很难做干净。

**这是本文档判定的空白 №1。**

---

## 8. 反证三：连「八度是同一个音」都不是普适的

**一句话结论**：让 Tsimane' 人把听到的高音唱回来，他们**不给八度关系**；西方被试（尤其受过训练的）会。同一批研究还发现，音高知觉在 4 kHz 附近的上限是**生物性**的（Tsimane' 也一样），所以「有生物基础」和「有文化基础」可以在同一套能力里并存。

**对打分的直接影响**：本页的 chroma 默认**十二平均律、八度等价、半音等分**——这三条**全是文化假设**。用它算五声、算甘美兰、算微分音，得到的「调性清晰度」只是「离西方十二平均律有多近」，不是「调性有多清楚」。

**出处**：Jacoby, N., Undurraga, E. A., McPherson, M. J., Valdés, J., Ossandón, T. & McDermott, J. H. (2019). Universal and non-universal features of musical pitch perception revealed by singing. *Current Biology* 29.

**等级**：A

---

## 9. 中文语境的一支（这一节不是外网，是自己的传统）

外网文献里几乎没有中国音乐美学的定量工作。这不代表没有理论——只是那边的理论**没有被写成可算的量**。四条线索：

### 9.1 三分损益（《管子·地员》《吕氏春秋》）

**一句话**：以弦长（或管长）按 2:3（下生）与 4:3（上生）交替推算十二律。这是**最早把音程写成有理数比**的系统之一，比毕达哥拉斯的记载不晚。

**可与本文档接口的地方**：三分损益生成的是**五度相生律**，与十二平均律在每个音上都有几个音分的差。用 Krumhansl 轮廓去测三分损益律的旋律，会得到系统性的偏差——这是可以量化、也值得量化的。

### 9.2 朱载堉（1584）《律学新说》：十二等程律

**一句话**：用 `¹²√2` 把八度等分成十二份，彻底解决五度相生的「黄钟不能还原」问题。成书于 1584 年，早于西方同类表述约一百年。

**为什么写在这里**：本页 chroma 背后的等分假设，在中国有独立的、更早的来源。这条不是「民族自豪」，是**技术事实**：`¹²√2 = 1.059463…` 与本文档图像侧的「常数距离谱」是同一类东西。

### 9.3 五声：宫商角徵羽

**一句话**：宫—商—角—徵—羽对应 do—re—mi—sol—la（大调五声）。本页测一首五声旋律时给出的「A 小调」结果，就是「五声在两套七声轮廓下天然歧义」的直接证据——C 宫与 A 羽共用同一组音。

### 9.4 嵇康《声无哀乐论》：最早的一次「审美与情绪分离」

**一句话**：「声音自当以善恶为主，则无关于哀乐；哀乐自当以情感而后发，则无系于声音。」翻成现代话：**声音本身只有「好听/不好听」，哀乐是听者带进来的。**

**为什么这一条对本项目最重要**：它和本页「形态分不是美分」的立场完全同构，而且早了 1700 年。本项目把这句当作方法论上的先例：**先把可算的形态量与不可算的情绪拆开，再谈判断**。

**等级**：史料（有明确文本），非实验。

---

## 10. 五个空白（真空白，不是谦虚）

| # | 空白 | 现状 | 谁能填 |
|---|---|---|---|
| 1 | **「美」的数据集** | 图像有 AVA 级数据；音乐只有情绪与流行度 | 需要一次大规模两两比较标注，成本 ≈ 图像侧的 10 倍 |
| 2 | **四层联合目标函数** | 和声、节奏、期待、空间各有独立文献，无一篇合并 | 需要一次消融实验（去掉任一层，看预测力掉多少） |
| 3 | **条件化打分** | 现有模型输出一个标量，没有「像某类文化/某类状态下会喜欢」的版本 | 分层建模 + 少量个体校准 |
| 4 | **非西方素材标定** | 全部模型在西方流行乐上训练 | Jacoby 那类跨文化范式可复用，但要重做特征 |
| 5 | **从分数回到「该怎么改」** | 图像侧也没有；音乐侧连方向都没有 | 需要可微的特征→参数映射，目前无解 |

**本页的权重（0.12/0.18/0.18/0.12/0.12/0.08/0.10/0.10）填的是空白 №2。** 它是猜的。你可以直接改源码重跑，看排名会不会翻——**如果排名对权重极敏感，这个分数就不该被当真**。

---

## 11. 判决实验：怎么自己验一次

不要信本文档，也不要信那个网页。用七天做一次能被推翻的实验：

**材料**：20 首纯音乐（你自己的库），覆盖不同风格；**被试**：15 人（同事/朋友即可）。

**流程**：

1. 每首与随机 6 首配对，共 20×6 = 120 对；15 人 → 1800 次判断，分 7 天做完。
2. 每对只问一句：「哪一首更好听？」（不问为什么，不解释维度。）
3. 用 **Bradley–Terry** 模型把两两比较拟合成每首的「实力分」（比直接打 1–10 分可靠得多）。
4. 算网页八维分与实力分的 **Spearman 相关**。

**判据（事先写死，防止事后解释）**：

| 结果 | 结论 |
|---|---|
| ρ ≥ 0.6 | 八维分抓到了真实偏好的主干 |
| 0.3 ≤ ρ < 0.6 | 抓到了一部分，需要看哪一维贡献最大 |
| ρ < 0.3 | 这套权重基本无效，回去重做 |
| ρ < 0 且显著 | 反相关——说明「形态好」与「人喜欢」在这批素材上是对立的，这是最有信息量的结果 |

**然后做消融**：分别去掉和声轴、节奏轴、期待轴重算，看 ρ 掉多少。掉得最多的那一维，才是这批素材里真正起作用的东西。

---

## 12. 与音乐打分台的接口

| 网页上的轴 | 文献依据 | 等级 | 权重 | 是否真的入分 |
|---|---|---|---|---|
| 音色 | McAdams 音色多维标度；Grey 1977「亮度」维度 | C | 0.12 | 是（带是我定的） |
| 律动 | Witek 2014 倒 U；Large–Jones 1999 | A− | 0.18 | 是（切分是 C 级近似） |
| 和声 | Krumhansl–Kessler 1982；Plomp–Levelt 1965；Sethares 1993 | A | 0.18 | 是（粗糙度实现为逐对求和） |
| 动态 | Vickers 2010；BS.1770 的前提 | B | 0.12 | 是（**未做 K 加权**） |
| 期待 | Huron 2006；Pearce–Wiggins IDyOM；Berlyne 1971 | B | 0.12 | 是（带是 C 级） |
| 空间 | Ando 四因子 | A/C | 0.08 | 只算声道相关，**没算混响** |
| 织体 | Berlyne 传统（听觉侧无独立复现） | C | 0.10 | 是（带是 C 级） |
| 纯度 | 工程量（削波/转码/静音） | B | 0.10 | 是（陡崖判据防误伤暗素材） |

**三个明写的技术缺陷**（页脚也写了）：① 没有 ITU-R BS.1770 的 K 加权；② 没有真正的和弦识别，只有 chroma 与调性轮廓；③ 没有分离人声与伴奏——**所以要求只传纯音乐**。

---

## 13. 引用清单（按本文出现顺序）

1. Plomp, R. & Levelt, W. J. M. (1965). *JASA* 38(4), 548–560.
2. Sethares, W. A. (1993). *JASA* 94(3), 1218–1231.
3. Bowling, D. L. & Purves, D. (2015). *PNAS* 112(36), 11155–11160.
4. Krumhansl, C. L. & Kessler, E. J. (1982). *Psychological Review* 89(4), 334–368.
5. McDermott, J. H., Schultz, A. F., Undurraga, E. A. & Godoy, R. (2016). *Nature* 535, 547–550.
6. Large, E. W. & Jones, M. R. (1999). *Psychological Review* 106(1), 119–159.
7. Witek, M. A. G., Clarke, E. F., Wallentin, M., Kringelbach, M. L. & Vuust, P. (2014). *PLoS ONE* 9(4), e94446.
8. Janata, P., Tomic, S. T. & Haberman, J. M. (2012). *JEP: General* 141(1), 54–75.
9. Jacoby, N. et al. (2024). *Nature Human Behaviour* 8.
10. Huron, D. (2006). *Sweet Anticipation*. MIT Press.
11. Pearce, M. T. & Wiggins, G. A. (2006). *Music Perception* 23(4), 337–357.
12. Berlyne, D. E. (1971). *Aesthetics and Psychobiology*.
13. Zentner, M., Grandjean, D. & Scherer, K. R. (2008). *Emotion* 8(4), 494–521.
14. Rentfrow, P. J. & Gosling, S. D. (2003). *JPSP* 84(6), 1236–1256.
15. Blood, A. J. & Zatorre, R. J. (2001). *PNAS* 98(20), 11818–11823.
16. Salimpoor, V. N. et al. (2011). *Nature Neuroscience* 14(2), 257–262.
17. Ando, Y. (1998). *Architectural Acoustics*. AIP Press / Springer.
18. Ando, Y. & Cariani, P. (2009). *Auditory and Visual Sensations*. Springer.
19. ITU-R BS.1770-4 (2015). ／ EBU R 128 (2011, rev. 2014).
20. Serrà, J., Corral, Á., Boguñá, M., Haro, M. & Arcos, J. L. (2012). *Scientific Reports* 2, 521.
21. Vickers, E. (2010). *JAES* / AES 129th Convention.
22. Bogdanov, D. et al. (2013). *ISMIR*.
23. McFee, B. et al. (2015). *SciPy*.
24. MusicRL (2024). Google DeepMind, ICML.
25. Jacoby, N. et al. (2019). *Current Biology* 29.
26. 《管子·地员》《吕氏春秋·音律》（三分损益）
27. 朱载堉（1584）《律学新说》
28. 嵇康《声无哀乐论》
29. Höge, H. (1997). *Perception & Psychophysics*（黄金比的葬礼，图像侧已引，音乐里用来类比对「整数比」的迷信）
30. Bressloff, P. C. et al. (2001). *Phil. Trans. R. Soc. B*（图像侧形态推导，用于第 0.1 节对照）
31. Palmer, S. E. & Schloss, K. B. (2010). *PNAS*（图像侧 EVT，用于第 0.1 节对照）

---

**最后一句**：本文档的价值不在「找到了什么」，在**把每一层的等级标出来**。八根轴里两根 A、三根 B、三根 C——这个分布本身就是结论：**音乐审美目前只有半层是可算的，剩下的是可算的近似，再剩下的只能靠人签字。**
