# 开源生态

> **英文原文：** [Open Source Ecosystem](../../robotics-cv-knowledge-base/11_datasets_papers_labs/03_open_source_ecosystem.md)  
> **最后更新：** 2026-12-29  
> **难度级别：** 中级  
> **对机器人的意义：** 研究数据库只有在能够区分里程碑式证据、可复现资源、机构激励与基准盲点时才有用。  
> **相关章节：** [主要实验室与公司](02_major_labs_and_companies.md)、[会议地图](04_conference_map.md)、[知识库索引](../INDEX.md)

## 概述

资源应依据其所支持的决策来选择。仅看数据集规模会掩盖环境多样性、操作者多样性、失败覆盖、动作语义、具身形态、传感器标定和许可协议等信息。阅读论文时应结合实验协议与负面结果，而不应只看标题级的演示。实验室与公司图谱应将公开发表的成果与专有声明区分开来。不同会议代表不同的证据文化：计算机视觉会议强调感知指标，机器人会议强调系统与硬件，机器学习会议强调学习原理。

机器人优先的视角关心的不是模型能否描述一幅图像，而是它能否维持进行干预所需的正确状态。相关状态包括位姿、自由空间、铰接结构、支撑关系、容纳关系、材质、接触、不确定性，以及在动作作用下的预期变化。由于动作会改变观测，感知与控制构成了一个耦合的动力学系统。这使得标定、时间一致性、恢复以及分布外检测成为首要的研究关切。

## 专题内容

### 逐层看软件栈

许可证于 2026-12-29 在各仓库中查阅。成熟度是一种判断：*生产级*指长期用于产品，*研究标准*指在论文中广泛使用但接口仍在变化。

| 层 | 默认选择 | 许可证 | 成熟度与备注 |
|---|---|---|---|
| 中间件 | [ROS 2](https://doi.org/10.1126/scirobotics.abm6074)；[Zenoh](https://zenoh.io/) 可作为 DDS 之外的传输层 | Apache-2.0；Zenoh 为 EPL-2.0 或 Apache-2.0 | 生产级。Jazzy 是稳妥选择，Lyrical（2026 年 5 月）是最新的长期版本 |
| 硬件控制 | [ros2_control](https://control.ros.org/jazzy/index.html)，以及 [libfranka](https://frankarobotics.github.io/docs/) 等厂商驱动 | 多为 Apache-2.0 | 生产级。500 Hz 以上的回路不要用 Python |
| 运动规划 | [MoveIt 2](https://moveit.ai/) 加 [OMPL](https://ompl.kavrakilab.org/)；GPU 上的 [cuRobo](https://curobo.org/) | BSD-3；cuRobo v2 为 Apache-2.0 | MoveIt 为生产级。cuRobo 速度快，接口在 v2 中有变化 |
| 动力学与优化 | [Pinocchio](https://stack-of-tasks.github.io/pinocchio/)、[Drake](https://drake.mit.edu/) | BSD-2；BSD-3 | 成熟。用于全身控制与验证 |
| 导航与 SLAM | [Nav2](https://docs.nav2.org/rolling/)、SLAM Toolbox、[RTAB-Map](https://introlab.github.io/rtabmap/)、[GTSAM](https://gtsam.org/) | 混合：Apache-2.0、BSD、LGPL-2.1 | 对轮式机器人为生产级 |
| 仿真 | [MuJoCo](https://mujoco.org/)、[Isaac Lab](https://isaac-sim.github.io/IsaacLab/)、[ManiSkill3](https://www.maniskill.ai/)、[Habitat](https://aihabitat.org/) | Apache-2.0；Isaac Lab 为 BSD-3；Habitat-Sim 为 MIT | 研究标准。Isaac Sim 代码为 Apache-2.0，但依赖采用其他条款的 NVIDIA 组件 |
| 感知 | [Open3D](https://www.open3d.org/)、[COLMAP](https://colmap.github.io/)、Segment Anything 2、Grounding DINO、FoundationPose | MIT、BSD、Apache-2.0；见下文的陷阱 | 库已成熟，模型逐年更替 |
| 机器人学习 | [LeRobot](https://huggingface.co/docs/lerobot/index)、[OpenVLA](https://openvla.github.io/)、openpi、Diffusion Policy | 代码为 Apache-2.0 或 MIT | 研究标准。应锁定提交版本 |
| 数据与日志 | [MCAP](https://mcap.dev/)、[LeRobotDataset v3](https://huggingface.co/docs/lerobot/lerobot-dataset-v3)、[Rerun](https://rerun.io/) | MIT；Apache-2.0；MIT 或 Apache-2.0 | MCAP 是 ROS 2 默认的录制格式 |

### 为什么数据层最重要

代码一周内就能更换，录制的数据无法重新采集。两种格式可以满足大多数需求：

- **MCAP** 存储来自每个传感器的带时间戳的原始消息。把它用作归档。它保留原始频率，可据此重建任何训练集。
- **LeRobotDataset v3** 以固定频率存储同步后的帧，状态和动作用 Parquet，图像用 MP4，每个文件包含多个片段，使大型数据集可以流式读取。把它用于训练。

编写并测试从前者到后者的转换器，并把同步规则、动作定义和标定版本记录为元数据。Open X-Embodiment 所用的 TensorFlow 格式 RLDS 在较早的代码中仍很常见。

### 许可证陷阱

- **强传染性许可。** ORB-SLAM3 为 GPL-3.0。FAST-LIO 和 FAST-LIVO2 为 GPL-2.0。交付与之链接的产品时，你有义务公开源代码，除非作者授予其他许可。KISS-ICP（MIT）是 LiDAR 里程计的宽松许可选择。Cartographer 为 Apache-2.0，但其仓库声明已不再积极维护。
- **非商业研究代码。** FoundationPose 和 FoundationStereo 使用仅限非商业用途的 NVIDIA 许可证。DUSt3R 为 CC BY-NC-SA。
- **自定义模型许可证。** VGGT 和 SAM 3 附带的 Meta 许可证不同于常见开源许可证。GR00T N1.7 的代码为 Apache-2.0，权重使用 NVIDIA Open Model License。
- **训练数据。** 权重许可宽松的模型可能是在非商业数据上训练的，其法律后果尚无定论。应记录训练所用的内容。

### 入门软件栈

适用于 2027 年由小团队开展的双臂操作项目：

1. Ubuntu 加 ROS 2 Jazzy，用于驱动、坐标变换和录制。每次实验都录制 MCAP。
2. 厂商驱动以其支持的最高频率运行，用 C++ 编写，并在此强制执行关节和力限制。
3. 用 MuJoCo 做快速检查；只有需要数千个并行环境时才使用 Isaac Lab 或 ManiSkill3。
4. 用 MoveIt 2 或 cuRobo 完成自由空间运动和重置。
5. 用 LeRobot 提供数据格式、遥操作和基线策略。先训练 ACT 或 Diffusion Policy，然后微调预训练 VLA。
6. 用 Rerun 或 Foxglove 查看数据，并且每天都看。

对于移动机器人，把第 4 步和第 5 步替换为 Nav2、SLAM Toolbox 以及许可证符合你计划的 LiDAR 惯性里程计软件包。

### 十分钟判断一个仓库

查看最近一次发布的日期、问题是否有人回复、测试套件能否运行、论文结果能否用所列命令复现、代码与权重各自的许可证，以及谁在支付维护者的薪酬。如果唯一的维护者是一名即将毕业离开的博士生，那么这个依赖很快就要由你自己维护。

### 缺口

开放工具最薄弱之处是机器人走向产品的环节：长期标定管理、带隐私控制的机队日志、功能安全、接口统一的触觉驱动，以及用于真实世界评测的标准成功检测。这些都是论文章节或创业的好题目。仿真选择在[仿真平台](../07_data_simulation_and_training/04_simulation_platforms.md)中有更深入的讨论。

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

对于 **开源生态**，论文级别的问题规范应明确给出随机变量、坐标系、预测时域以及决策接口。它还应陈述那些常被隐藏的假设：场景是静态还是动态的，传感器是经过标定的还是存在漂移，物体是已知的还是开放集合的，交互是刚性的还是可变形的，以及是否允许测试时自适应或人工纠正。这些假设比模型名称更精确地界定了真正要解决的问题。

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

1. 对于开源生态，哪些隐变量是必要且充分的？如何通过干预而不仅仅依靠探针（probe）来检验其充分性？
2. 在哪些分布偏移下，所提出的表示会平稳退化、出现校准失准，或产生自信却不安全的动作？
3. 在数据、计算量、控制频率以及特权几何信息都与模块化基线相匹配之后，端到端学习究竟带来了哪些收益？
4. 主动感知或接触能否比增大模型规模或增加示范数量更高效地降低不确定性？
5. 性能如何随任务多样性、环境多样性、具身形态多样性和轨迹数量的独立变化而扩展？
6. 哪些失效能够被足够早地检测出来，从而实现拒绝执行、重新规划或请求人类协助？这些安全措施的代价又是什么？

## 近期进展（2025 年中至 2026 年 12 月）

**2025 年中以来新增的开源项目**

- **模型：**
  - `openpi`：π0、π0-FAST 与 π0.5，提供 JAX 与 PyTorch 实现。
  - SmolVLA。
  - GR00T N1.5、N1.6 与 N1.7。N1.5 仅限非商业用途，而 N1.7 可获商用授权。
  - X-VLA。
  - RDT2。
  - Galaxea G0。
  - LingBot-VLA。
  - MolmoAct。
  - Unitree 的 UnifoLM-WMA-0。
  - V-JEPA 2。
  - Cosmos Predict 2.5 与 Cosmos 3。
- **工具链：**
  - LeRobot v0.6.0，包含世界模型策略、奖励模型、`lerobot-eval` 以及 DAgger 推演。
  - RLinf，用于大规模具身强化学习。
  - Newton 物理引擎。
  - MuJoCo Playground 与 MuJoCo Warp。
  - ManiSkill3。
- **评估：** 社区评测平台 RoboArena 与 RoboChallenge。

**许可证。** 许可证如今已成为一个实际的研究变量。若干模型家族将 Apache-2.0 代码与非商用权重混合发布，还有一些代码仓库（例如 Galaxea 的仓库）在发布后更改了许可证。

**更新：2026 年 10 月至 12 月**

- **工具链：** [LeRobot v0.7.0](https://huggingface.co/blog/lerobot/lerobot-release-v070)、Isaac Lab 3.0、[MuJoCo 4](https://mujoco.readthedocs.io/en/stable/changelog.html)，以及面向 Newton 的 [Steel](https://www.skild.ai/blogs/steel) 求解器。
- **模型：** [MolmoAct 2](https://arxiv.org/abs/2605.02881)、[Molmo 3](https://allenai.org/blog/molmo3)、[Optimist](https://maxsobolmark.com/optimist/) 与 [LingBot-Touch](https://technology.robbyant.com/lingbot-touch)。
- **数据：** [NVIDIA Human-1M-100K](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K)，包含 100,000 小时第一人称视频，采用 CC-BY-4.0 许可证。
- **治理：** NVIDIA 于 2026 年 9 月同意收购 Hugging Face，后者托管着 LeRobot 以及大多数开放的机器人模型检查点。预计 2027 年上半年完成交割。

**来源：** [openpi](https://raw.githubusercontent.com/Physical-Intelligence/openpi/main/README.md) · [Isaac GR00T](https://raw.githubusercontent.com/NVIDIA/Isaac-GR00T/main/README.md) · [RDT2](https://raw.githubusercontent.com/thu-ml/RDT2/main/README.md) · [LingBot-VLA](https://raw.githubusercontent.com/robbyant/lingbot-vla/main/README.md) · [GalaxeaVLA](https://raw.githubusercontent.com/OpenGalaxea/GalaxeaVLA/main/README.md) · [Cosmos 3](https://huggingface.co/nvidia/Cosmos3-Nano) · [LeRobot v0.6.0](https://huggingface.co/blog/lerobot-release-v060) · [RLinf](https://arxiv.org/abs/2509.15965) · [Newton](https://raw.githubusercontent.com/newton-physics/newton/main/README.md) · [RoboChallenge](https://arxiv.org/abs/2510.17950)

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

- [Robot Operating System 2: Design, architecture, and uses in the wild, Science Robotics 2022](https://doi.org/10.1126/scirobotics.abm6074)
- [LeRobot documentation](https://huggingface.co/docs/lerobot/index)
- [MuJoCo documentation: overview](https://mujoco.readthedocs.io/en/stable/overview.html)
- [Isaac Lab documentation](https://isaac-sim.github.io/IsaacLab/main/index.html)
- [MCAP: open container format for robotics logs](https://mcap.dev/)
- [Newton Physics documentation](https://newton-physics.github.io/newton/latest/)
- [cuRobo documentation](https://nvlabs.github.io/curobo/latest/)
- [Probabilistic Robotics（《概率机器人》）](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics（《现代机器人学》）](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems（《控制、机器人与自主系统年度评论》）](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters（RA-L）](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems 会议论文集](https://www.roboticsproceedings.org/)
- [CoRL 2025 会议论文集](https://proceedings.mlr.press/v305/)
