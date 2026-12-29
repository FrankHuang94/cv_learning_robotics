# 必读论文

> **英文原文：** [Must Read Papers](../../robotics-cv-knowledge-base/11_datasets_papers_labs/01_must_read_papers.md)  
> **最后更新：** 2026-12-29  
> **难度级别：** 中级  
> **对机器人的意义：** 研究数据库只有在能够区分里程碑式证据、可复现资源、机构激励与基准盲点时才有用。  
> **相关章节：** [必知数据集](00_must_know_datasets.md)、[主要实验室与公司](02_major_labs_and_companies.md)、[知识库索引](../INDEX.md)

## 概述

资源应依据其所支持的决策来选择。仅看数据集规模会掩盖环境多样性、操作者多样性、失败覆盖、动作语义、具身形态、传感器标定和许可协议等信息。阅读论文时应结合实验协议与负面结果，而不应只看标题级的演示。实验室与公司图谱应将公开发表的成果与专有声明区分开来。不同会议代表不同的证据文化：计算机视觉会议强调感知指标，机器人会议强调系统与硬件，机器学习会议强调学习原理。

机器人优先的视角关心的不是模型能否描述一幅图像，而是它能否维持进行干预所需的正确状态。相关状态包括位姿、自由空间、铰接结构、支撑关系、容纳关系、材质、接触、不确定性，以及在动作作用下的预期变化。由于动作会改变观测，感知与控制构成了一个耦合的动力学系统。这使得标定、时间一致性、恢复以及分布外检测成为首要的研究关切。

## 专题内容

先读与你的项目匹配的主题，然后从其他每个主题各读一篇。各节从基础排到 2025 年初，之后的工作列在本笔记的更新部分。

### 几何、标定与伺服

- [A flexible new technique for camera calibration](https://doi.org/10.1109/34.888718)（Zhang，2000）。平面靶标方法，几乎是你将用到的所有标定工具的基础。
- [A tutorial on visual servo control](https://doi.org/10.1109/70.538972)（Hutchinson、Hager、Corke，1996）。定义了基于图像和基于位置的视觉伺服，并说明各自何时稳定。
- [KinectFusion](https://doi.org/10.1109/ISMAR.2011.6092378)（2011）。把深度实时稠密融合为有符号距离体；深度建图的范本。

### SLAM 与状态估计

- [Past, Present, and Future of SLAM](https://arxiv.org/abs/1606.05830)（Cadena 等，2016）。对该领域以及因子图观点最好的单篇综览。
- [ORB-SLAM](https://arxiv.org/abs/1502.00956)（2015）。展示跟踪、建图和回环如何在一个系统中配合。ORB-SLAM3 将其扩展到惯性和多地图。
- [LOAM](https://doi.org/10.15607/RSS.2014.X.007)（2014）。把 LiDAR 里程计拆分为快速粗略和慢速精细两步，这一思想沿用至今。
- [VINS-Mono](https://arxiv.org/abs/1708.03852)（2017）。易读的紧耦合相机-IMU 估计器，并解释了初始化。
- [DROID-SLAM](https://arxiv.org/abs/2108.10869)（2021）。在可微光束法平差中使用学习到的匹配；学习方法由此在困难序列上超过手工特征。

### 三维表示与物体位姿

- [PointNet](https://arxiv.org/abs/1612.00593)（2016）。直接在无序点上学习。
- [NeRF](https://arxiv.org/abs/2003.08934)（2020）与 [3D Gaussian Splatting](https://arxiv.org/abs/2308.04079)（2023）。应成对阅读：先是隐式场，然后是可实时渲染的显式场。
- [DUSt3R](https://arxiv.org/abs/2312.14132)（2023）。用一个输出点图的网络取代标定、匹配、三角化的链条。
- [FoundationPose](https://arxiv.org/abs/2312.08344)（2023）。对训练中从未见过的物体进行 6D 位姿估计与跟踪。

### 抓取与操作感知

- [Robotic Grasping of Novel Objects using Vision](https://doi.org/10.1177/0278364907087172)（Saxena 等，2008）。无需物体模型即可预测抓取点；学习式抓取的起点。
- [Dex-Net 2.0](https://arxiv.org/abs/1703.09312)（2017）。解析抓取质量加合成深度图，并迁移到真实机器人。
- [Contact-GraspNet](https://arxiv.org/abs/2103.14127)（2021）。杂乱场景中的六自由度抓取，以观测到的接触点为锚。
- [Transporter Networks](https://arxiv.org/abs/2010.14406)（2020）。展示恰当的空间对称性能节省多少数据。

### 策略学习

- [DAgger](https://arxiv.org/abs/1011.0686)（2010）。解释模仿学习中的误差累积及其经典解法。人在回路的纠正至今仍沿用它。
- [End-to-End Training of Deep Visuomotor Policies](https://arxiv.org/abs/1504.00702)（2015）。首次在真实机械臂上令人信服地实现从像素到力矩的学习。
- [QT-Opt](https://arxiv.org/abs/1806.10293)（2018）。用于抓取的大规模离策略强化学习，重试行为由闭环控制自然产生。
- [What Matters in Learning from Offline Human Demonstrations](https://arxiv.org/abs/2108.03298)（robomimic，2021）。对设计选择的细致研究；如何做消融的范例。
- [Diffusion Policy](https://arxiv.org/abs/2303.04137)（2023）。能处理多模态示范，并使动作序列成为标准做法。
- [ALOHA and ACT](https://arxiv.org/abs/2304.13705)（2023）。动作分块加低成本双臂硬件。
- [Universal Manipulation Interface](https://arxiv.org/abs/2402.10329)（2024）。用手持夹爪采集机器人可用的数据，无需机器人。

### 仿真、迁移与行走

- [Domain Randomization](https://arxiv.org/abs/1703.06907)（Tobin 等，2017）。不断变化渲染，直到现实看起来只是又一个样本。
- [Learning Dexterous In-Hand Manipulation](https://arxiv.org/abs/1808.00177)（OpenAI，2018）。随机化物理参数加记忆，把策略迁移到真实的 Shadow 灵巧手。
- [Learning to Walk in Minutes](https://arxiv.org/abs/2109.11978)（2021）。大规模并行 GPU 仿真，如今是足式控制的标准配方。
- [Learning robust perceptive locomotion in the wild](https://arxiv.org/abs/2201.08117)（2022）。如何在利用视觉的同时承受视觉失效。

### 预训练视觉与语言

- [CLIP](https://arxiv.org/abs/2103.00020)（2021）、[DINOv2](https://arxiv.org/abs/2304.07193)（2023）和 [Segment Anything](https://arxiv.org/abs/2304.02643)（2023）。大多数开放词汇机器人感知背后的三个编码器与工具。
- [SayCan](https://arxiv.org/abs/2204.01691)（2022）。把语言模型的提议与机器人的能力结合起来。
- [ConceptGraphs](https://arxiv.org/abs/2309.16650)（2023）。构建可供规划器查询的开放词汇 3D 场景图。

### 视觉-语言-动作模型

- [RT-1](https://arxiv.org/abs/2212.06817)（2022）与 [RT-2](https://arxiv.org/abs/2307.15818)（2023）。先是机器人数据的规模，然后是从网络数据迁移。
- [Open X-Embodiment](https://arxiv.org/abs/2310.08864)（2023）。汇集多种机器人数据有益的证据。
- [OpenVLA](https://arxiv.org/abs/2406.09246)（2024）。开放基线；请读它关于数据和量化的消融。
- [π0](https://arxiv.org/abs/2410.24164)（2024）与 [π0.5](https://arxiv.org/abs/2504.16054)（2025）。先是流匹配动作，然后是对新家庭的泛化。

### 世界模型

- [World Models](https://arxiv.org/abs/1803.10122)（Ha 与 Schmidhuber，2018）与 [DreamerV3](https://arxiv.org/abs/2301.04104)（2023）。在潜在模型内部学习行为。
- [UniPi](https://arxiv.org/abs/2302.00111)（2023）。把视频生成器当作规划器，是今天世界动作模型的早期形式。

### 衡量进展

- [Robot Learning as an Empirical Science](https://arxiv.org/abs/2409.09491)（2024）。如何诚实地报告试验。请在第一次实验之前阅读。
- [SIMPLER](https://arxiv.org/abs/2405.05941)（2024）。仿真何时能够为真实策略排序。
- [Data Scaling Laws in Imitation Learning](https://arxiv.org/abs/2410.18647)（2024）。环境和物体的数量比每个场景的示范数量更重要。

### 如何阅读

对每篇论文记下四项事实：观测与动作空间、真实试验次数、留出了什么，以及最强的基线。对 VLA 一节，一个有用的练习是就 RT-1、OpenVLA 和 π0 比较这四项事实。各自报告的成功率不可比，弄清原因比成功率本身更有教益。

若需要有顺序的计划，见[博士生阅读路线](../12_meta/01_reading_path_for_phd_student.md)。

## 核心技术思想

1. **任务条件下的充分性。** 表示应保留控制器所需的变量，同时排除干扰性变化。对于避碰、插装、叠衣服以及语言条件下的搜索，所需的充分状态各不相同。
2. **几何与语义相结合。** 度量结构支持可达性分析与碰撞检测；语义则识别与任务相关的实体及其可能的功能。在开放世界场景中，单靠其中任何一方都不够。
3. **时间与因果上的落地。** 跟踪与记忆能够区分持久状态与瞬时外观。动作条件化的观测会揭示铰接结构、质量、摩擦、柔顺性以及隐藏的约束。
4. **不确定性与拒绝执行。** 机器人需要经过校准的置信度、异常检测以及信息获取动作。一个看似合理却错误的预测，比明确请求换一个视角或寻求人类帮助更加危险。
5. **闭环评估。** 数据集指标可以隔离各个组件，但部署需要衡量任务成功率、干预率、恢复能力、延迟，以及跨越数小时、不同场景和不同硬件条件下的性能。

在架构上，模块化流水线暴露中间状态并允许几何验证，而端到端策略直接优化最终行为，并能利用标注所遗漏的线索。混合系统使用预训练的视觉-语言特征提供语义，使用显式地图或物体记忆维持持久性，使用学习得到的动作生成器进行局部控制，并在执行环节外围施加经典的安全约束或运动约束。

## 为什么这在机器人学中重要

在机器人操作中，毫米级的位姿、深度或接触误差会直接转化为抓取失败和碰撞。导航则会在长轨迹上不断累积定位漂移和过时的语义记忆。人机交互进一步引入了不确定的意图与安全裕度。真实机器人还要面对反光与透明材料、自遮挡、光照变化、传感器掉线、执行器延迟以及训练中从未出现过的物体。

因此，一个可信的结果应当说明具身形态、传感器、控制频率、推理硬件、环境划分、试验次数、重置策略、干预策略以及失效分类体系。泛化声明应指明被留出的轴：物体、布局、任务、指令、具身形态、动力学或时间。将这些轴汇总成单一的成功率数字，会掩盖系统究竟在哪些方面实现了迁移。

## 形式化问题定义

资源图谱的价值在于记录可比性，而不仅是罗列名称。
对每个数据集或论文，应界定其观测空间、动作约定、具身形态、采集策略、训练-测试划分单元、评估协议、许可证以及已知的数据泄漏。
对每个结果，应区分分布内性能、适配后性能与零样本迁移性能。
元数据缺失本身就是一项研究局限，因为它妨碍了受控的汇总分析与复现。

对于 **必读论文**，论文级别的问题规范应明确给出随机变量、坐标系、预测时域以及决策接口。它还应陈述那些常被隐藏的假设：场景是静态还是动态的，传感器是经过标定的还是存在漂移，物体是已知的还是开放集合的，交互是刚性的还是可变形的，以及是否允许测试时自适应或人工纠正。这些假设比模型名称更精确地界定了真正要解决的问题。

## 符合 CVPR / 机器人学研究标准的实验设计

### 假设与基线

应从一个可证伪的假设出发，而不是“我们的模型提升了性能”。一个有力的假设应指明具体机制：时间记忆应当恰好在遮挡之后提升性能；度量 3D 状态应当改善视角迁移；触觉输入应当在首次接触之后发挥作用；异构预训练应当降低目标域的样本复杂度。所选基线应能隔离这一机制：一个去掉该组件但容量匹配的模型、一个经典或模块化的替代方案，以及一个通过相同观测与动作接口进行评估的当前强系统。

应尽可能匹配数据、优化步数、数据增强、动作时域和部署频率。仅仅匹配参数量并不是充分的对照，因为冻结的预训练模块、上下文长度、图像分辨率和采样步数都会改变有效计算量。应报告训练 FLOPs 或加速器小时数，以及实测的推理延迟。当无法做到精确匹配时，应披露这种不对称，并给出资源-性能曲线，而不是单一数据点。

### 数据划分、数据泄漏与泛化

实验单元应当是希望泛化的那个因素：物体实例、物理场景、建筑、操作员、任务模板、机器人或采集日期。随机划分相邻帧会泄漏外观与状态信息。随机划分来自同一次重置的示范可能泄漏轨迹。即使物体实例是新的，语言模板也可能泄漏任务身份。应在训练之前构建分组划分，并公开分组标识符。

应将分布内性能与每个留出轴（held-out axis）上的性能以及这些轴组合下的性能分别报告。“未见过”必须说明是在什么意义上未见过。已知类别和已知位姿下的新物体不同于未知类别；未见过的指令改写也不同于一项新的物理技能。对于预训练模型，应审查其与公开数据集之间可能存在的重叠；当预训练数据来源不明时，应避免宣称严格的零样本新颖性。

### 统计与报告

闭环试验的结果是伯努利或有序变量，并伴随大量环境变异。应报告分子与分母，而不只是百分比。应为成功率给出置信区间（例如 Wilson 区间），按场景或任务分层，并在试验嵌套于物体或环境之内时使用层次自助法（hierarchical bootstrap）。应运行足够多的独立随机种子以暴露优化方差，并进行足够多的物理试验以暴露部署方差。不要把同一回合（episode）中的数千帧视频当作独立样本。

平均成功率应同时附上最差组性能、完成时间、干预次数、安全违规、恢复成功率以及失效分类体系。对于成功判定模糊的任务，应预先注册成功标准；当需要人工判断时，应在不知晓所用方法的情况下（盲评）对视频打分。在发布的日志中应保留失败的运行和超时情况。

## 诊断性消融与失效分析

消融实验应以能够检验所声称因果机制的方式移除信息或容量。有用的干预包括：移除时间上下文、打乱语言、屏蔽本体感觉、扰动标定、延迟某一模态、用真值替换预测的几何，以及用预言机（oracle）替换规划器或控制器。预言机研究可以定位瓶颈：真值位姿检验感知差距，真值子目标检验推理差距，而在经过验证的控制器下回放则检验动作差距。

压力测试应改变光照、杂乱程度、遮挡、相机位姿、干扰物、反光或透明材料、执行器延迟以及场景布置。对于每一次失效，应记录最早可观测的先兆，以及系统的置信度是否在物理错误发生之前已经发生变化。一个有用的分类体系应区分感知失效、状态估计失效、语义落地（grounding）失效、规划失效、控制失效以及无效的评估假设。“策略失败了”不能算作分析。

## 可复现性清单

- 公开精确的训练、验证和测试回合标识符。
- 记录机器人型号、末端执行器、传感器、标定流程与控制接口。
- 说明观测频率、策略频率、动作时域、实际执行的分块长度以及延迟分布。
- 发布动作归一化方式、坐标系约定、预处理流程与成功判定条件。
- 报告模型初始化、冻结模块、优化器、学习率调度、数据增强、随机种子与计算资源。
- 保留每次试验的结果、干预日志、重置策略、排除项以及有代表性的失效案例。
- 区分仿真、回放、人类遥操作、自主执行以及经过事后挑选的视频。
- 记录许可证、隐私约束、安全限制以及任何无法获取的专有训练数据。

## 博士论文级研究问题

1. 对于必读论文，哪些隐变量是必要且充分的？如何通过干预而不仅仅依靠探针（probe）来检验其充分性？
2. 在哪些分布偏移下，所提出的表示会平稳退化、出现校准失准，或产生自信却不安全的动作？
3. 在数据、计算量、控制频率以及特权几何信息都与模块化基线相匹配之后，端到端学习究竟带来了哪些收益？
4. 主动感知或接触能否比增大模型规模或增加示范数量更高效地降低不确定性？
5. 性能如何随任务多样性、环境多样性、具身形态多样性和轨迹数量的独立变化而扩展？
6. 哪些失效能够被足够早地检测出来，从而实现拒绝执行、重新规划或请求人类协助？这些安全措施的代价又是什么？

## 近期进展（2025 年中至 2026 年 12 月）

2025 年中以来新增的必读文献，按主题分组。

**策略与 VLA**

- **π\*0.6 / RECAP**（arXiv 2511.14759）：面向 VLA 的、基于经验与纠正的强化学习。
- **TRI, "A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation"**（arXiv 2507.05331）。
- **SmolVLA**（arXiv 2506.01844）。
- **X-VLA**（arXiv 2510.10274，ICLR 2026）。
- **RDT2**（arXiv 2602.03310，ICML 2026）。
- **π0.7: a Steerable Generalist Robotic Foundation Model with Emergent Capabilities**（arXiv 2604.15483）。
- **MEM：多尺度具身记忆（multi-scale embodied memory）**（arXiv 2603.03596）。

**世界模型**

- **V-JEPA 2**（arXiv 2506.09985）：支持动作条件规划的自监督视频世界模型。
- **Dreamer 4**（arXiv 2509.24527）。
- **Ctrl-World**（arXiv 2510.10125，ICLR 2026）。
- **在 Veo 世界模拟器中评估 Gemini Robotics 策略（Evaluating Gemini Robotics policies in a Veo world simulator）**（arXiv 2512.10675）。
- **DreamZero: World Action Models are Zero-shot Policies**（arXiv 2602.15922）。
- **RoboJEPA**（arXiv 2610.10515）。

**面向 VLA 的强化学习**

- **SimpleVLA-RL**（arXiv 2509.09674）。
- **πRL**（arXiv 2510.25889）。

**评估**

- **RoboArena**（arXiv 2506.18123，CoRL 2025）。

**获奖论文**

- **OmniRetarget**（arXiv 2509.26633；ICRA 2026 最佳会议论文奖，与 SymSkill 共同获奖）。
- **"Do You Know Where Your Camera Is? View-Invariant Policy Learning with Camera Conditioning"**（ICRA 2026 机器人学习最佳论文奖）。
- **D4RT**（CVPR 2026 最佳论文）：前馈式 4D 重建。

**感知与几何**

- **VGGT**（CVPR 2025 最佳论文）。
- **MASt3R-SLAM**（CVPR 2025）。
- **CUT3R**（CVPR 2025）。
- **π³**（ICLR 2026）。
- **MapAnything**（3DV 2026）。
- **Depth Anything 3**（arXiv 2511.10647）。
- **FoundationStereo**（CVPR 2025）。
- **DINOv3**（Meta，2025 年 8 月）。
- **SAM 3: Segment Anything with Concepts**（ICLR 2026）。
- **EgoDex**（ICLR 2026）。

**2026 年 12 月新增**

- **[What Are We Actually Benchmarking in Robot Manipulation?](https://arxiv.org/abs/2606.04233)**（CoRL 2026 口头报告）：在相信任何仿真分数之前，请先读这一篇。
- **[LIBERO-PRO](https://arxiv.org/abs/2510.03827)** 与 **[LIBERO-Plus](https://arxiv.org/abs/2510.13626)：** 高分如何在微小改动下崩塌。
- **[PhAIL](https://arxiv.org/abs/2612.16633)：** 一套在真实机器人上比较策略、语言模型与人的统计设计。
- **[WAM Beats VLA on Most Tasks in a Controlled Comparison](https://arxiv.org/abs/2612.41454)：** 迄今对这两类模型最干净的检验。
- **[An Unexpected Robot Policy](https://arxiv.org/abs/2609.24170)：** 将通用语言模型用作操作策略。
- **[SuperMimic](https://arxiv.org/abs/2610.28480)**（CoRL 2026 最佳论文）：通过可微世界模型学习人形机器人控制。
- **[RoboTTT](https://arxiv.org/abs/2607.15275)**（CoRL 2026 最佳学生论文）：把上下文长度作为一个扩展维度。
- **[Executable but Not Composable](https://arxiv.org/abs/2612.30380)：** VLA 为何无法重新组合技能。

**来源：** [π\*0.6 / RECAP](https://arxiv.org/abs/2511.14759) · [π0.7](https://arxiv.org/abs/2604.15483) · [TRI large behavior model study](https://arxiv.org/abs/2507.05331) · [V-JEPA 2](https://arxiv.org/abs/2506.09985) · [DreamZero](https://arxiv.org/abs/2602.15922) · [Ctrl-World](https://arxiv.org/abs/2510.10125) · [SimpleVLA-RL](https://arxiv.org/abs/2509.09674) · [RoboArena](https://arxiv.org/abs/2506.18123) · [Do You Know Where Your Camera Is?](https://arxiv.org/abs/2510.02268) · [D4RT](https://arxiv.org/abs/2512.08924)

## 关键系统/方法/论文

| 名称 | 年份 | 类型 | 意义 |
|------|------|------|------|
| Papers with Code | 2018 | 索引 | 关联方法、代码与基准；2025 年 7 月关停，2026 年 5 月在 paperswithcode.co 重新上线 |
| Hugging Face LeRobot | 2024 | 开放生态 | 统一数据集、策略与硬件接口 |
| Open X-Embodiment | 2023 | 社区数据集 | 协调跨机构的机器人数据 |
| ROS 2 | 2017 | 中间件 | 面向生产的通信与工具链 |

这些系统不应被解读为一张线性的排行榜。它们对标定、数据获取、动作空间、环境结构以及评估方式做出了不同的假设。最有用的比较方式是追问：在目标机器人的部署场景中，哪些假设依然成立。

## 基准/数据集/评估

| 基准或数据集 | 任务 | 指标 | 意义 |
|--------------|------|------|------|
| Open X-Embodiment | 通用策略 | 下游任务成功率 | 规模最大、影响最广的跨机器人数据混合 |
| Ego4D | 第一人称视频 | 回合级与交互指标 | 人类第一人称先验 |
| GraspNet-1Billion | 抓取感知 | 抓取 AP | 杂乱场景的稠密监督 |

离线指标对于诊断是必要的，但对机器人学而言并不充分。还应加入闭环成功率、完成时间、碰撞或损坏率、人工干预次数、恢复成功率、标定误差、最差组性能以及置信度校准。应报告跨试验、跨环境的不确定性，而不是挑选演示视频。

## 优势、局限与失效模式

| 维度 | 优势 | 局限 |
|------|------|------|
| 学习得到的表示 | 能够迁移语义，并利用大规模异构数据集 | 可能编码数据集中的捷径，并丧失度量一致性 |
| 显式几何 | 可解释、可测量，且与规划兼容 | 在深度缺失、动态变化、可变形性和标定误差下表现脆弱 |
| 端到端策略 | 直接优化行为，减少人工设计的接口 | 难以审计；失效会将感知、推理与控制耦合在一起 |
| 模块化系统 | 各组件可以被单独测试、替换和进行安全检查 | 接口误差与和任务无关的优化目标可能限制性能上限 |
| 仿真 | 可扩展地生成标注、干预与罕见事件 | 外观、接触、动力学与行为上的差距可能相互叠加 |
| 开放词汇模型 | 能识别长尾概念并理解灵活的指令 | 语义相似性并不能确立位姿、可达性或可供性 |

常见失效包括：遮挡引起的身份切换、参考坐标系混淆、物体移动后记忆过时、自信地幻觉出不存在的物体、透明表面上的深度失效、接触过程中的时间滞后，以及只能在狭窄的重置分布下才能成功的策略。由于数据集过度代表成功的示范，恢复行为往往训练不足。

## 开放问题

- 构建持久的 3D/4D 记忆，使其能够在机器人与人类干预之后更新，且不发生灾难性漂移。
- 将语义、几何与动作的不确定性校准为一个统一的、与决策相关的量。
- 学习能够跨物体实例、材质与具身形态迁移的可供性与接触动力学。
- 以透明的重置、干预、失效记录和置信区间来评估长时域自主性。
- 将网络规模的先验与机器人数据相结合，同时不引入视觉捷径或不安全的常识假设。
- 在不遗忘安全约束的前提下，在线适应传感器、标定、环境与硬件的变化。
- 为可变形物体、透明物体、铰接机构以及多智能体交互开发合适的表示。

## 与相邻主题的联系

本主题位于感知与控制之间。它依赖 `02_robot_perception_foundations` 中的基础知识，从 `04_3d_and_spatial_understanding` 获得空间结构，并通过 `05_multimodal_perception` 将语义与接触联系起来。其最终价值在 `08_manipulation_navigation_and_control` 中得到检验；数据与可复现性方面的约束则在 `07_data_simulation_and_training` 中讨论。

## 延伸阅读

- [Past, Present, and Future of Simultaneous Localization And Mapping, T-RO 2016](https://arxiv.org/abs/1606.05830)
- [Diffusion Policy: Visuomotor Policy Learning via Action Diffusion, RSS 2023](https://arxiv.org/abs/2303.04137)
- [OpenVLA: An Open-Source Vision-Language-Action Model, 2024](https://arxiv.org/abs/2406.09246)
- [Robot Learning as an Empirical Science: Best Practices for Policy Evaluation, 2024](https://arxiv.org/abs/2409.09491)
- [Probabilistic Robotics（《概率机器人》）](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics（《现代机器人学》）](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems（《控制、机器人与自主系统年度评论》）](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters（RA-L）](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems 会议论文集](https://www.roboticsproceedings.org/)
- [CoRL 2025 会议论文集](https://proceedings.mlr.press/v305/)
