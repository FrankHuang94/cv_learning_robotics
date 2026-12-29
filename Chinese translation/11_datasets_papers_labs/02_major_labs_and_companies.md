# 主要实验室与公司

> **英文原文：** [Major Labs and Companies](../../robotics-cv-knowledge-base/11_datasets_papers_labs/02_major_labs_and_companies.md)  
> **最后更新：** 2026-12-29  
> **难度级别：** 中级  
> **对机器人的意义：** 研究数据库只有在能够区分里程碑式证据、可复现资源、机构激励与基准盲点时才有用。  
> **相关章节：** [必读论文](01_must_read_papers.md)、[开源生态](03_open_source_ecosystem.md)、[知识库索引](../INDEX.md)

## 概述

资源应依据其所支持的决策来选择。仅看数据集规模会掩盖环境多样性、操作者多样性、失败覆盖、动作语义、具身形态、传感器标定和许可协议等信息。阅读论文时应结合实验协议与负面结果，而不应只看标题级的演示。实验室与公司图谱应将公开发表的成果与专有声明区分开来。不同会议代表不同的证据文化：计算机视觉会议强调感知指标，机器人会议强调系统与硬件，机器学习会议强调学习原理。

机器人优先的视角关心的不是模型能否描述一幅图像，而是它能否维持进行干预所需的正确状态。相关状态包括位姿、自由空间、铰接结构、支撑关系、容纳关系、材质、接触、不确定性，以及在动作作用下的预期变化。由于动作会改变观测，感知与控制构成了一个耦合的动力学系统。这使得标定、时间一致性、恢复以及分布外检测成为首要的研究关切。

## 专题内容

### 学术团队

负责人与任职信息于 2026-12-29 在各团队自己的页面上核对。名单偏向代码、数据或方法被广泛复用的团队，不是排名。

| 团队 | 负责人 | 方向 | 被复用的成果或产业关联 |
|---|---|---|---|
| [IRIS, Stanford](https://irislab.stanford.edu/) | Chelsea Finn | 大规模机器人学习 | Physical Intelligence 联合创始人 |
| [REAL, Stanford](https://real.stanford.edu/) | Shuran Song | 操作、数据采集装置 | Diffusion Policy、UMI |
| [IPRL, Stanford](https://web.stanford.edu/~bohg/) | Jeannette Bohg | 面向操作的视觉与触觉感知 | 交互式感知 |
| [SVL, Stanford](https://svl.stanford.edu/) | Fei-Fei Li、Jiajun Wu 等 | 场景与物体理解、仿真 | BEHAVIOR、ObjectFolder |
| [RAIL, Berkeley](https://rail.eecs.berkeley.edu/) | Sergey Levine | 强化学习与离线学习 | BridgeData V2 |
| [Robot Locomotion Group, MIT](https://locomotion.csail.mit.edu/) | Russ Tedrake | 基于优化的规划与控制 | Drake |
| [Improbable AI, MIT](https://people.csail.mit.edu/pulkitag/) | Pulkit Agrawal | 灵巧操作、足式控制 | Eka Robotics 联合创始人 |
| [SPARK, MIT](https://web.mit.edu/sparklab/) | Luca Carlone | 鲁棒估计、度量-语义建图 | 可认证感知、3D 场景图 |
| [AirLab, CMU](https://theairlab.org/) | Sebastian Scherer | 野外自主、学习式 SLAM | TartanAir、MAC-VO |
| [Pathak group, CMU](https://deepakpathak.com/) | Deepak Pathak | 仿真到现实、低成本灵巧手 | LEAP Hand；Skild AI 首席执行官 |
| [RPL, UT Austin](https://ut-austin-rpl.github.io/) | Yuke Zhu | 通用机器人、仿真 | robosuite、RoboCasa；共同领导 NVIDIA GEAR |
| [RSE, Washington](https://rse-lab.cs.washington.edu/) | Dieter Fox | 状态估计、操作 | PoseCNN 与 YCB-Video；同时任职于 Ai2 |
| [WEIRD, Washington](https://weirdlab.cs.washington.edu/) | Abhishek Gupta | 家庭操作、在真实机器人上学习 | 真实世界强化学习方法 |
| [GRAIL, New York University](https://www.lerrelpinto.com/) | Lerrel Pinto | 低成本机器人、触觉、家庭环境 | AnySkin；同时任职于 Meta |
| [RoboPIL, Columbia](https://yunzhuli.github.io/) | Yunzhu Li | 学习式动力学、3D 交互 | 在 World Labs 领导机器人工作 |
| [RSL, ETH Zurich](https://rsl.ethz.ch/) | Marco Hutter | 足式与野外机器人 | legged_gym、高程建图 |
| [ASL, ETH Zurich](https://asl.ethz.ch/) | Roland Siegwart | 建图、无人机、定位 | EuRoC 数据集 |
| [Robot Vision, Imperial](https://www.doc.ic.ac.uk/~ajd/) | Andrew Davison | 实时 SLAM、神经地图 | MonoSLAM 系列工作 |
| [Robot Learning Lab, Imperial](https://www.imperial.ac.uk/robot-learning/) | Edward Johns | 从少量示范学习 | 上下文模仿学习 |
| [Computer Vision Group, TU Munich](https://cvg.cit.tum.de/) | Daniel Cremers | 直接法 SLAM、三维重建 | LSD-SLAM、TUM RGB-D |
| [H2T, Karlsruhe](https://h2t.iar.kit.edu/) | Tamim Asfour | 面向人类环境的人形机器人 | ARMAR 机器人系列 |
| [MVIG, Shanghai Jiao Tong](https://www.mvig.org/) | Cewu Lu（卢策吾） | 抓取、高接触数据 | GraspNet-1Billion、RH20T |
| [EPIC, Peking University](https://hughw19.github.io/) | He Wang | 灵巧抓取、合成数据 | DexGraspNet；Galbot（银河通用）创始人兼首席技术官 |
| [OpenDriveLab, Hong Kong](https://opendrivelab.com/) | Hongyang Li | 具身智能与驾驶 | AgiBot World |

大学与公司之间的界线已经变薄。仅在这张表中，就有八位负责人在公司或非营利实验室任职。对学生而言，这意味着更快获得硬件和算力，也意味着成果不能发表或导师只是兼职的可能性更高。加入之前两点都要问清楚。

### 按策略划分的企业团队

| 策略 | 例子 | 发布什么 | 应关注什么 |
|---|---|---|---|
| 模型供应商：出售或许可策略 | Physical Intelligence、Skild AI、Google DeepMind 机器人团队 | 技术报告、视频；有时发布权重 | 试验次数、未见过的家庭、第三方评测 |
| 垂直整合者：自有机器人、模型和数据 | Figure、Tesla、1X | 视频、发布文章，论文很少 | 两次人工干预之间的小时数、付费客户 |
| 平台供应商：出售算力和工具 | NVIDIA | 开放代码、模型、基准 | 离开其硬件后结果是否成立 |
| 机器人制造商：出售硬件 | Unitree（宇树）、AgiBot（智元）、Universal Robots、Franka | 数据手册、监管文件、部分开放模型 | 按用途划分的出货量、SDK 质量、备件 |
| 企业研究实验室 | Toyota Research Institute、RAI Institute、Ai2 | 同行评审论文、开放数据、严谨试验 | 方法细节；通常可复现性最好 |
| 运营者：在自身业务中使用机器人 | Amazon、BMW、物流企业 | 机队数量、案例研究 | 真正自动化的任务、停机时间 |

融资、发布和出货情况见本笔记的现状表以及[2026 年产业现状](../10_frontier_2024_2026/08_industry_status_2026.md)。

### 解读激励

- **如果大家相信这个数字，谁会受益？** 正在融资的初创公司、出售模组的芯片厂商和追求引用的大学团队各有偏好的指标。要询问他们没有报告的那个指标。
- **证据阶梯**，由弱到强：渲染或剪辑过的视频、未剪辑视频、带试验次数的技术报告、同行评审论文、公开的代码和权重、由其他团队复现的结果、带人工干预率的付费部署。
- **开放发布是一种策略。** 当模型免费时，硬件和算力销售者获益。模型供应商通常发布较早一代的模型。要核对日期以及权重的许可证，不能只看代码。
- **由获胜者自己主办的基准**需要第二个来源。[RoboArena](https://robo-arena.github.io/) 和 [RoboChallenge](https://robochallenge.ai/) 等社区平台在作者无法控制的机器人上运行策略。
- **负面结果**主要来自学术和非营利实验室。如果某个方法在其作者后来的工作中不再出现，这本身就是信息。
- **招聘和设备**往往比论文更早揭示方向：触觉工程师、遥操作员、安全认证人员。

### 仍有争议

规模化是否必须依靠公司，仍无定论。产业界掌握了大多数大型专有示范数据集和大部分训练算力。但产业界所用的许多方法仍起源于学术团队，包括动作分块、扩散策略、基于并行仿真的行走以及手持式数据采集。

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

对于 **主要实验室与公司**，论文级别的问题规范应明确给出随机变量、坐标系、预测时域以及决策接口。它还应陈述那些常被隐藏的假设：场景是静态还是动态的，传感器是经过标定的还是存在漂移，物体是已知的还是开放集合的，交互是刚性的还是可变形的，以及是否允许测试时自适应或人工纠正。这些假设比模型名称更精确地界定了真正要解决的问题。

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

1. 对于主要实验室与公司，哪些隐变量是必要且充分的？如何通过干预而不仅仅依靠探针（probe）来检验其充分性？
2. 在哪些分布偏移下，所提出的表示会平稳退化、出现校准失准，或产生自信却不安全的动作？
3. 在数据、计算量、控制频率以及特权几何信息都与模块化基线相匹配之后，端到端学习究竟带来了哪些收益？
4. 主动感知或接触能否比增大模型规模或增加示范数量更高效地降低不确定性？
5. 性能如何随任务多样性、环境多样性、具身形态多样性和轨迹数量的独立变化而扩展？
6. 哪些失效能够被足够早地检测出来，从而实现拒绝执行、重新规划或请求人类协助？这些安全措施的代价又是什么？

## 近期进展（2025 年中至 2026 年 12 月）

截至 2026 年 12 月 29 日的公司状况。融资数字为公告时所报数据。

| 机构 | 方向 | 最新里程碑 |
|------|------|------------|
| Physical Intelligence | VLA 基础模型 | π0.7（2026 年 4 月）、API 测试版（2026 年 10 月）、π1（2026 年 12 月）；据报道以 206 亿美元估值融资 15 亿美元或以上（2026 年 12 月，公司尚未宣布） |
| Google DeepMind | Gemini Robotics VLA 与具身推理 | Gemini Robotics 2（2026 年 7 月）与 2.5（2026 年 11 月，仅限合作伙伴）；合作伙伴包括 Apptronik、Boston Dynamics 与 Agile Robots |
| NVIDIA | 算力、仿真、GR00T、Cosmos | Cosmos 3（2026 年 5 月）、GR00T 2 与 Isaac Lab 3.0（2026 年秋）；同意收购 Hugging Face（2026 年 9 月，预计 2027 年上半年完成交割） |
| Figure AI | 人形机器人与 Helix | 390 亿美元估值（2025 年 9 月）；Helix 02（2026 年 1 月）；据 BMW 称，Figure 03 在 BMW 的测试已结束（2026 年 10 月）；机队强化学习“The Loop”（2026 年 12 月） |
| Tesla | Optimus | Fremont 早期生产（2026 年 10 月）；目标在 2027 年底前后开始对外交付；V3 尚未亮相 |
| Boston Dynamics / Hyundai | 电动版 Atlas | 量产版 Atlas（2026 年 1 月）；佐治亚州工厂试点（2026 年 12 月）；Rohit Prasad 出任 CEO（2026 年 10 月） |
| Skild AI | 一个模型适配多种机器人本体 | 以超过 140 亿美元估值融资约 14 亿美元（2026 年 1 月） |
| Generalist AI | 大规模人工录制的操作数据 | GEN-1（2026 年 4 月）、GEN-1.6（2026 年 12 月）；据报道估值 30 亿美元（2026 年 8 月） |
| 1X | NEO 家用人形机器人、世界模型 | 开放预订（2025 年 10 月）；Hayward 工厂（2026 年 4 月）；截至 2026 年 12 月 28 日未宣布任何家庭交付 |
| Agility Robotics | Digit 物流人形机器人 | 在 Nasdaq 上市（2026 年 11 月 5 日）；预计 2026 年收入微乎其微 |
| Apptronik | Apollo 人形机器人 | 5.2 亿美元 A 轮扩展融资（2026 年 2 月）；与 GXO 签署至多 1,000 台的意向书（2026 年 11 月） |
| Agile Robots | 工业机器人与人形机器人 | 以 85 亿美元估值融资 5 亿美元（2026 年 11 月） |
| Unitree（宇树） | 低成本人形机器人与四足机器人 | 在上海上市（2026 年 8 月 19 日）；第三季度收入增长 70%，净利润下降 17.4% |
| AgiBot（智元） | 人形机器人与 GO 系列模型 | GO-2（2026 年 4 月）；2026 年第三季度出货份额最大（Counterpoint）；启动香港上市程序（2026 年 7 月） |
| UBTech（优必选） | Walker S 工业人形机器人 | 2025 年售出 1,079 台全尺寸人形机器人；Walker S3（2026 年 11 月） |
| Toyota Research Institute | 大型行为模型 | LBM 研究（2025 年 7 月）；Walden Robotics 分拆独立，由 Russ Tedrake 领导（2026 年 7 月） |
| Meta FAIR / AMI Labs | 潜在世界模型 | V-JEPA 2（2025 年 6 月）；AMI Labs 10.3 亿美元种子轮（2026 年 3 月） |
| OpenAI | 将通用模型应用于机器人 | 独立机器人团队解散（2026 年 11 月）；GPT-Ada 据报告在内部机器人任务上有所提升（2026 年 12 月） |
| Amazon | 仓储自动化 | 机器人达到一百万台及 DeepFleet（2025 年 7 月）；FAR-1 操作模型，据称已用于约 500 台机器人（2026 年 12 月） |
| Hugging Face | 开放工具链 | LeRobot v0.6.0（2026 年 7 月）；被 NVIDIA 收购的交易尚待完成 |

其他值得关注的动向：

- SoftBank 以 53.75 亿美元收购 ABB Robotics 的交易尚未完成交割。2026 年 11 月 4 日，中国禁止了对 ABB 在华机器人业务的收购。
- Mobileye 于 2026 年 2 月完成对 Mentee Robotics 的收购。
- SoftBank 于 2026 年 11 月完成对 RAI Institute 的收购。
- Microsoft 于 2026 年 1 月凭借 Rho-alpha 进入机器人领域。

**来源：** [Figure Series C](https://www.figure.ai/news/series-c) · [Skild AI Series C](https://techcrunch.com/2026/01/14/robotic-software-maker-skild-ai-hits-14b-valuation/) · [TNW: Physical Intelligence round and pi1](https://thenextweb.com/news/physical-intelligence-1-5bn-20-6bn-valuation-pi1) · [Generalist valuation report](https://techcrunch.com/2026/08/25/robotics-startup-generalist-reaches-3b-valuation-sources-say/) · [Apptronik Series A extension](https://techcrunch.com/2026/02/11/humanoid-robot-startup-apptronik-has-now-raised-935m-at-a-5b-valuation/) · [AMI Labs seed](https://techcrunch.com/2026/03/09/yann-lecuns-ami-labs-raises-1-03-billion-to-build-world-models/) · [Agile Robots Series F](https://www.agile-robots.com/en/news/detail/physical-ai-leader-agile-robots-raises-500-million-series-f-funding/) · [Google DeepMind: Gemini Robotics 2.5](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence) · [OpenAI Voyager and GPT-Ada](https://openai.com/index/voyager/) · [Fortune: OpenAI robotics team reorganized](https://fortune.com/2026/11/13/openai-disbands-robotics-team-as-its-general-models-start-running-robots/) · [NVIDIA 8-K: Hugging Face acquisition](https://www.sec.gov/Archives/edgar/data/0001045810/000104581026000078/nvda-20260902.htm) · [ABB: update on Robotics divestment](https://resources.news.e.abb.com/attachments/published/140154/en-US/0A15DBC92198/20261105_Update_on_divestment_of_ABB_Robotics_EN.pdf) · [IEEE Spectrum: Walden Robotics, TRI spinout](https://spectrum.ieee.org/humanoid-robots-walden-robotics-toyota) · [Boston Dynamics: new CEO](https://bostondynamics.com/news/boston-dynamics-appoints-rohit-prasad-as-chief-executive-officer/) · [Microsoft Rho-alpha](https://www.microsoft.com/en-us/research/story/advancing-ai-for-the-physical-world/)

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

- [RoboArena: distributed real-world evaluation](https://robo-arena.github.io/)
- [RoboChallenge: online real-robot testing](https://robochallenge.ai/)
- [Toyota Research Institute, robotics](https://www.tri.global/our-work/robotics)
- [Ai2 robotics: open models, simulation and data](https://allenai.org/robotics)
- [Robotics and AI Institute](https://rai-inst.com/)
- [NVIDIA GEAR: Generalist Embodied Agent Research](https://research.nvidia.com/labs/gear/)
- [Probabilistic Robotics（《概率机器人》）](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics（《现代机器人学》）](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems（《控制、机器人与自主系统年度评论》）](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters（RA-L）](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems 会议论文集](https://www.roboticsproceedings.org/)
- [CoRL 2025 会议论文集](https://proceedings.mlr.press/v305/)
