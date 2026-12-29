# 领域地图

> **英文原文：** [Field Map](../../robotics-cv-knowledge-base/00_scope_and_map/02_field_map.md)  
> **最后更新：** 2026-12-29  
> **难度级别：** 基础  
> **对机器人的意义：** 本主题界定机器人优先的视觉研究议程应涵盖哪些内容，并防止以被动图像基准的评价逻辑替代具身证据。  
> **相关章节：** [什么算作机器人计算机视觉](01_what_counts_as_robotics_cv.md)、[主要争论](03_major_debates.md)、[知识库索引](../INDEX.md)

## 概述

机器人计算机视觉（机器人 CV）最好被理解为“为干预而估计”。一种表示之所以有价值，在于它能足够好地保留几何结构、不确定性、时间持续性以及以任务为条件的语义，从而用于选择和监控动作。因此，该领域涵盖标定、状态估计、建图、语义接地（grounding）、可供性（affordance）、主动感知、接触感知以及习得控制。它与主流计算机视觉有所重叠，但在可观测性、分布偏移、延迟、安全性，以及相机运动与机器人动作的因果效应等方面存在差异。

机器人优先的视角关心的不是模型能否描述一幅图像，而是它能否维持进行干预所需的正确状态。相关状态包括位姿、自由空间、铰接结构、支撑关系、容纳关系、材质、接触、不确定性，以及在动作作用下的预期变化。由于动作会改变观测，感知与控制构成了一个耦合的动力学系统。这使得标定、时间一致性、恢复以及分布外检测成为首要的研究关切。

## 专题内容

### 如何阅读这张地图

每一行说明一个子领域把什么变成什么、如何计分、主要发表在哪里，以及由哪些笔记覆盖。四张表从几何一直排到决策。会议与期刊列表给出常见的发表去处，并非全部。缩写：ATE 为绝对轨迹误差，RPE 为相对位姿误差，AP 为平均精度，IoU 为交并比，SPL 为按路径长度加权的成功率。

### 几何与状态

| 子领域 | 输入 → 估计量 | 指标；发表去处 | 笔记 |
|---|---|---|---|
| 标定 | 标定板图像与关节读数 → 内参、外参、时间偏移 | 以像素计的重投影误差、以 mm 计的留出点误差；ICRA、IROS、RA-L | [坐标系](../02_robot_perception_foundations/01_geometry_and_coordinate_frames.md)、[标定](../02_robot_perception_foundations/02_camera_models_calibration.md) |
| 深度与立体视觉 | 图像对、投影图案或飞行时间 → 度量深度 | 相对深度误差、坏点比例；CVPR、ICCV、RA-L | [深度](../02_robot_perception_foundations/03_depth_stereo_rgbd.md) |
| 状态估计与融合 | IMU、相机、LiDAR、编码器 → 位姿、速度、协方差 | ATE、RPE、滤波器一致性；T-RO、IJRR、ICRA | [状态估计](../02_robot_perception_foundations/05_state_estimation_and_uncertainty.md)、[传感器融合](../02_robot_perception_foundations/06_sensor_fusion.md) |
| 里程计与 SLAM | 图像或 LiDAR 数据流 → 轨迹与地图 | ATE、单位距离漂移；T-RO、ICRA、CVPR | [SfM、SLAM 与视觉里程计](../04_3d_and_spatial_understanding/02_sfm_slam_and_visual_odometry.md) |
| 场景表示 | 带位姿的图像或深度 → 网格、占据、辐射场、高斯泼溅 | 渲染用 PSNR，几何用 F 分数或占据 IoU；CVPR、ECCV、SIGGRAPH | [点云与网格](../04_3d_and_spatial_understanding/01_point_clouds_voxels_meshes.md)、[神经场景](../04_3d_and_spatial_understanding/03_neural_scene_representations.md)、[高斯泼溅](../04_3d_and_spatial_understanding/04_3d_gaussian_splatting_for_robotics.md)、[占据](../04_3d_and_spatial_understanding/06_occupancy_and_world_representation.md) |
| 运动与动态场景 | 视频或事件 → 光流、点轨迹、4D 几何 | 端点误差、轨迹精度；CVPR、ICCV | [运动感知](../02_robot_perception_foundations/04_motion_and_temporal_perception.md)、[4D 场景](../04_3d_and_spatial_understanding/05_dynamic_4d_scene_understanding.md)、[事件相机](../05_multimodal_perception/06_event_cameras_and_high_speed_vision.md) |

### 物体与语义

| 子领域 | 输入 → 估计量 | 指标；发表去处 | 笔记 |
|---|---|---|---|
| 检测与分割 | RGB，可附带文本 → 边界框与掩码 | AP、掩码 IoU；CVPR、ICCV、NeurIPS | [目标检测](../03_core_robotics_cv_problems/01_object_detection_for_robotics.md)、[开放词汇](../05_multimodal_perception/04_open_vocabulary_robot_perception.md) |
| 物体 6D 位姿 | RGB-D 加 CAD 模型或参考视图 → 旋转与平移 | BOP 平均召回率与 AP；CVPR、ICRA | [6D 位姿](../03_core_robotics_cv_problems/02_pose_estimation_and_6d_pose.md) |
| 可供性与语言接地 | 图像与指令 → 区域、点或可行动作 | 点或区域准确率、下游成功率；CoRL、RSS、CVPR | [可供性](../03_core_robotics_cv_problems/03_affordance_detection.md)、[语言接地](../05_multimodal_perception/03_language_grounded_perception.md) |
| 语义建图与记忆 | 随时间采集的带位姿图像 → 物体地图或场景图 | 检索召回率、目标搜索的 SPL；ICRA、RSS、CoRL | [语义建图](../03_core_robotics_cv_problems/06_semantic_mapping_for_navigation.md)、[场景记忆](../05_multimodal_perception/05_documentation_of_scene_memory.md) |
| 人体与第一人称感知 | 头部、腕部或外部视频 → 人体与手部姿态、意图 | 以 mm 计的关节位置误差、动作预期召回率；CVPR、HRI | [第一人称感知](../03_core_robotics_cv_problems/07_egocentric_perception.md)、[人机场景](../03_core_robotics_cv_problems/09_human_robot_scene_understanding.md) |

### 物理交互

| 子领域 | 输入 → 估计量 | 指标；发表去处 | 笔记 |
|---|---|---|---|
| 抓取感知 | 深度或点云 → 带评分的夹爪位姿 | 抓取成功率、每小时拾取次数；ICRA、RSS、CoRL | [抓取感知](../03_core_robotics_cv_problems/04_grasp_perception.md) |
| 可变形物体 | 布料、绳索、袋子的图像 → 网格、关键点、动力学 | 展开覆盖率、每小时折叠次数、任务成功率；CoRL、ICRA | [可变形物体](../03_core_robotics_cv_problems/08_deformable_object_perception.md) |
| 触觉与力 | 触觉图像、力旋量、关节力矩 → 接触区域、滑移、刚度 | 以 N 计的力误差、相对纯视觉的成功率增益；ICRA、RA-L、CoRL | [各模态](../05_multimodal_perception/01_rgb_depth_tactile_proprioception.md)、[视触觉](../05_multimodal_perception/02_visuotactile_learning.md) |
| 导航感知 | 深度、地图、目标 → 自由空间、可通行性、路线 | 成功率、SPL、碰撞次数；ICRA、IROS、CoRL | [移动导航](../08_manipulation_navigation_and_control/02_perception_for_mobile_navigation.md) |

### 决策、数据与系统

| 子领域 | 输入 → 估计量 | 指标；发表去处 | 笔记 |
|---|---|---|---|
| 视觉运动策略 | 图像与机器人状态 → 动作块 | 带置信区间的成功率；CoRL、RSS | [动作生成](../06_vla_and_embodied_foundation_models/06_diffusion_policy_and_action_generation.md)、[闭环视觉](../08_manipulation_navigation_and_control/07_closed_loop_robot_vision.md) |
| 视觉-语言-动作模型 | 图像、机器人状态、指令 → 动作 | 留出任务与场景上的成功率；CoRL、RSS、ICLR | [VLA 模型架构](../06_vla_and_embodied_foundation_models/01_vla_model_architectures.md) |
| 世界模型 | 观测与动作 → 未来观测或潜在状态 | 预测误差、规划成功率；NeurIPS、ICLR、CoRL | [世界模型](../06_vla_and_embodied_foundation_models/05_world_models_for_robotics.md) |
| 数据与评估 | 示范、资产、试验 → 训练集、策略排名 | 排名与真实试验的一致性；CoRL、RSS | [数据瓶颈](../07_data_simulation_and_training/01_robot_data_bottleneck.md)、[评估](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md) |
| 实时系统 | 传感器、算力、网络 → 延迟与可用时间预算 | 第 95 与第 99 百分位延迟、每小时干预次数；ICRA、IROS、Science Robotics | [实时性约束](../02_robot_perception_foundations/07_real_time_constraints.md)、[算力](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md) |

### 各部分如何相连

**误差向下游传播。** 标定误差进入其下的每一个度量估计。用错误的时间偏移建出的地图，会把正确识别的物体放到错误的位置。抓取失败时，请按以下顺序检查：时间戳、外参、接触点处的深度、位姿或抓取评分、控制器。

**两个回路以不同速度运行。** 慢回路（0.1-2 Hz）负责识别、建图和规划。快回路（20-1,000 Hz）负责跟踪、伺服和力控制。触觉、本体感觉和里程计位于快回路。语言模型位于慢回路。许多系统缺陷都源于把慢回路的结果当成新鲜数据使用。

**边界正在移动。** [VGGT](https://arxiv.org/abs/2503.11651) 用一个网络预测相机、深度、点图和轨迹，合并了第一张表中的四行。[FoundationPose](https://arxiv.org/abs/2312.08344) 无需重新训练即可处理新物体。在示范足够多的任务上，视觉运动策略吸收了抓取和位姿估计。被吸收的各行，其指标仍可用于诊断。

**有些行是孤立的。** 触觉感知和事件相机与策略类各行几乎没有共享数据集，因此那里的进展迁移缓慢。语义建图与操作之间的联系同样薄弱：[OK-Robot](https://arxiv.org/abs/2401.12202) 把现成的检测、导航和抓取模块连接起来，在十个家庭的拾取与投放任务上达到 58.5% 的成功率，作者强调集成细节才是主要经验。

### 选择研究方向

- **成熟且基线很强：** 静态场景 SLAM、已知物体检测、有 CAD 模型的刚体 6D 位姿。新工作需要更难的条件，例如动态场景或无标定。
- **活跃且更替很快：** VLA 模型、世界模型、前馈式三维。新工作需要算力或一个尖锐的问题。
- **开放且基准薄弱：** 接触感知、长期场景记忆、失效检测，以及评估本身。新工作可以定义测量方式。

[研究问题清单](../12_meta/03_research_questions_backlog.md)为每一类列出了具体的起点。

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

设机器人接收观测 $`o_{0:t}`$，执行动作 $`a_{0:t-1}`$，并在任务变量 $`g`$ 下运行。
一个机器人视觉表示 $`z_t=f_\theta(o_{0:t},a_{0:t-1},g)`$ 的价值，仅在于它能否支撑一个任务风险较低的决策规则 $`\pi(a_t\mid z_t,g)`$。
这一定义刻意比“与图像标签具有高互信息”的要求更为严格：它追问 $`z_t`$ 是否保留了动作所需的几何、时序状态、不确定性与因果结构。
两种表示在分类任务上可能等价，但在避障或接触任务上却可能截然不同。

对于 **领域地图**，论文级别的问题规范应明确给出随机变量、坐标系、预测时域以及决策接口。它还应陈述那些常被隐藏的假设：场景是静态还是动态的，传感器是经过标定的还是存在漂移，物体是已知的还是开放集合的，交互是刚性的还是可变形的，以及是否允许测试时自适应或人工纠正。这些假设比模型名称更精确地界定了真正要解决的问题。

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

1. 对于领域地图，哪些隐变量是必要且充分的？如何通过干预而不仅仅依靠探针（probe）来检验其充分性？
2. 在哪些分布偏移下，所提出的表示会平稳退化、出现校准失准，或产生自信却不安全的动作？
3. 在数据、计算量、控制频率以及特权几何信息都与模块化基线相匹配之后，端到端学习究竟带来了哪些收益？
4. 主动感知或接触能否比增大模型规模或增加示范数量更高效地降低不确定性？
5. 性能如何随任务多样性、环境多样性、具身形态多样性和轨迹数量的独立变化而扩展？
6. 哪些失效能够被足够早地检测出来，从而实现拒绝执行、重新规划或请求人类协助？这些安全措施的代价又是什么？

## 关键系统/方法/论文

| 名称 | 年份 | 类型 | 意义 |
|------|------|------|------|
| Marr's vision framework | 1982 | 理论 | 区分了计算目标、表示与算法三个层次 |
| Active Vision | 1988 | 范式 | 将感知转化为动作选择问题 |
| SayCan | 2022 | 机器人系统 | 将语言模型先验与落地的技能价值相结合 |
| RT-2 | 2023 | VLA | 将互联网规模的视觉-语言知识与机器人动作相连接 |

这些系统不应被解读为一张线性的排行榜。它们对标定、数据获取、动作空间、环境结构以及评估方式做出了不同的假设。最有用的比较方式是追问：在目标机器人的部署场景中，哪些假设依然成立。

## 基准/数据集/评估

| 基准或数据集 | 任务 | 指标 | 意义 |
|--------------|------|------|------|
| RoboTHOR / AI2-THOR | 具身导航 | SPL、成功率 | 测试动作与视角变化下的感知 |
| BEHAVIOR-1K | 家庭活动 | 任务成功率 | 要求兼顾语义、几何与状态变化 |
| Open X-Embodiment | 跨机器人操作 | 策略成功率 | 揭示具身形态与数据混合的影响 |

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

- [Computer Vision: Algorithms and Applications, 2nd ed. (Szeliski)](https://szeliski.org/Book/)
- [Robotic Manipulation: Perception, Planning, and Control (Tedrake, MIT course notes)](https://manipulation.csail.mit.edu/)
- [On Evaluation of Embodied Navigation Agents (defines SPL), 2018](https://arxiv.org/abs/1807.06757)
- [BOP Challenge 2024 on Model-Based and Model-Free 6D Object Pose Estimation, 2025](https://arxiv.org/abs/2504.02812)
- [OK-Robot: What Really Matters in Integrating Open-Knowledge Models for Robotics, 2024](https://arxiv.org/abs/2401.12202)
- [VGGT: Visual Geometry Grounded Transformer, CVPR 2025](https://arxiv.org/abs/2503.11651)
- [Probabilistic Robotics（《概率机器人》）](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics（《现代机器人学》）](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems（《控制、机器人与自主系统年度评论》）](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters（RA-L）](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems 会议论文集](https://www.roboticsproceedings.org/)
- [CoRL 2025 会议论文集](https://proceedings.mlr.press/v305/)
