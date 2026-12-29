# 博士生阅读路线

> **英文原文：** [Reading Path for PhD Student](../../robotics-cv-knowledge-base/12_meta/01_reading_path_for_phd_student.md)  
> **最后更新：** 2026-12-29  
> **难度级别：** 基础  
> **对机器人的意义：** 研究笔记需要明确的定义、阅读顺序、更新规则和可证伪的问题，才能在领域变化中保持有用。  
> **相关章节：** [研究术语表](00_research_glossary.md)、[如何更新本数据库](02_how_to_update_this_database.md)、[知识库索引](../INDEX.md)

## 概述

一份持续更新的综述应将稳定的基础与前沿论断分开，记录来源日期，区分作者自报结果与独立复现结果，并将每个基准与某项机器人能力相关联。术语必须揭示其隐含假设：“泛化”需要指明具体维度；“世界模型”需要明确预测目标与动作条件；“实时”需要实测的端到端延迟；而“开放世界”需要配套的失效与拒绝执行（abstention）协议。

机器人优先的视角关心的不是模型能否描述一幅图像，而是它能否维持进行干预所需的正确状态。相关状态包括位姿、自由空间、铰接结构、支撑关系、容纳关系、材质、接触、不确定性，以及在动作作用下的预期变化。由于动作会改变观测，感知与控制构成了一个耦合的动力学系统。这使得标定、时间一致性、恢复以及分布外检测成为首要的研究关切。

## 专题内容

这条路线为期 24 周，每周大约 12 小时：4 小时阅读，6 小时做项目，2 小时写作。每个阶段结束时都有一件可以展示的成果，以及一项可能不通过的测试。从第 3 阶段起有一台机械臂会更好，但每个项目也都能在仿真中完成。

### 第 1 阶段，第 1-4 周：几何与标定

- **目标。** 在相机、工具和基座坐标系之间转换点而不出现符号错误。预测标定误差如何变成位置误差。
- **笔记。** [几何与坐标系](../02_robot_perception_foundations/01_geometry_and_coordinate_frames.md)、[相机模型与标定](../02_robot_perception_foundations/02_camera_models_calibration.md)、[状态估计与不确定性](../02_robot_perception_foundations/05_state_estimation_and_uncertainty.md)。
- **阅读。** [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics) 的刚体运动一章、[Solà 等人关于李理论的论文](https://arxiv.org/abs/1812.01537)，以及 [Szeliski](https://szeliski.org/Book/) 的相机几何各章。
- **项目。** 使用 [AprilTag](https://april.eecs.umich.edu/software/apriltag) 把相机标定到机械臂，机械臂可以是真实的，也可以是带噪声的仿真。提交一个脚本，以及分别使用 5、10、20 个标定位姿时留出点误差（毫米）的曲线图。
- **结业测试。** 预测 0.5 度旋转误差在 0.6 m 处造成的误差（约 5 mm），注入该误差并确认预测。

### 第 2 阶段，第 5-8 周：状态估计与建图

- **目标。** 运行里程计和 SLAM，并正确评判一条轨迹。
- **笔记。** [SfM、SLAM 与视觉里程计](../04_3d_and_spatial_understanding/02_sfm_slam_and_visual_odometry.md)、[传感器融合](../02_robot_perception_foundations/06_sensor_fusion.md)、[占据与世界表示](../04_3d_and_spatial_understanding/06_occupancy_and_world_representation.md)。
- **阅读。** [Barfoot 的书](https://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser24.pdf)中的估计部分、[ORB-SLAM3](https://arxiv.org/abs/2007.11898)、[FAST-LIO2](https://arxiv.org/abs/2107.06829)、[MASt3R-SLAM](https://arxiv.org/abs/2412.12392)。
- **项目。** 在 [EuRoC](https://projects.asl.ethz.ch/datasets/euroc-mav/) 上运行两个系统，并自己编写 ATE 和 RPE 代码。提交一张表格，以及 IMU 时钟偏移 5、10、20 ms 时的误差曲线图。
- **结业测试。** 解释单目结果为何需要尺度对齐，并说出一种使视觉惯性尺度不可观的运动（匀速运动）。

### 第 3 阶段，第 9-12 周：物体、语言与抓取

- **目标。** 把一句话变成一次抓取，并查明它为何失败。
- **笔记。** [面向机器人的目标检测](../03_core_robotics_cv_problems/01_object_detection_for_robotics.md)、[6D 位姿](../03_core_robotics_cv_problems/02_pose_estimation_and_6d_pose.md)、[抓取感知](../03_core_robotics_cv_problems/04_grasp_perception.md)、[机器人感知中的失效模式](../03_core_robotics_cv_problems/10_failure_modes_in_robot_perception.md)。
- **阅读。** [SAM 2](https://arxiv.org/abs/2408.00714)、[Grounding DINO](https://arxiv.org/abs/2303.05499)、[FoundationPose](https://arxiv.org/abs/2312.08344)、[AnyGrasp](https://arxiv.org/abs/2212.08333)、[OK-Robot](https://arxiv.org/abs/2401.12202)。
- **项目。** 针对十个物体，把文本、掩码、抓取和运动连接起来。提交 50 次试验，以及一张把每次失败归到某个模块的表格。
- **结业测试。** 用真值替换一个模块，说明成功率因此提高多少个百分点。提高最多的就是瓶颈。

### 第 4 阶段，第 13-16 周：模仿学习

- **目标。** 训练一个视觉运动策略，并如实评估它。
- **笔记。** [扩散策略与动作生成](../06_vla_and_embodied_foundation_models/06_diffusion_policy_and_action_generation.md)、[遥操作与示范](../07_data_simulation_and_training/02_teleoperation_and_demonstrations.md)。
- **阅读。** [DAgger](https://arxiv.org/abs/1011.0686)、[ACT](https://arxiv.org/abs/2304.13705)、[Diffusion Policy](https://arxiv.org/abs/2303.04137)、[robomimic 研究](https://arxiv.org/abs/2108.03298)、[Much Ado About Noising](https://arxiv.org/abs/2512.01809)。
- **项目。** 使用 [LeRobot](https://huggingface.co/docs/lerobot/index)，用 50 条示范在一个任务上训练 ACT 和 Diffusion Policy。提交每个策略 50 次试验、置信区间，以及每次失败的视频。
- **结业测试。** 说明你的数据能否支持对两者排名。各做 50 次试验时，80% 对 90% 并不足以排名；要达到 80% 的统计功效，每个策略约需 200 次。

### 第 5 阶段，第 17-20 周：通才策略与世界模型

- **目标。** 弄清预训练带来什么、代价是什么。
- **笔记。** [VLA 概述与路线图](../06_vla_and_embodied_foundation_models/00_overview_roadmap.md)、[VLA 模型架构](../06_vla_and_embodied_foundation_models/01_vla_model_architectures.md)、[面向机器人的世界模型](../06_vla_and_embodied_foundation_models/05_world_models_for_robotics.md)、[机器人数据瓶颈](../07_data_simulation_and_training/01_robot_data_bottleneck.md)。
- **阅读。** [OpenVLA](https://arxiv.org/abs/2406.09246)、[π0.5](https://arxiv.org/abs/2504.16054)、[数据扩展律](https://arxiv.org/abs/2410.18647)、[V-JEPA 2](https://arxiv.org/abs/2506.09985)、[DreamZero](https://arxiv.org/abs/2602.15922)。
- **项目。** 分别用第 4 阶段示范中的 10、25、50 条微调 [SmolVLA](https://huggingface.co/docs/lerobot/smolvla)。提交与第 4 阶段策略对比的成功率曲线，以及实测延迟。
- **结业测试。** 用数字指出预训练在哪个轴向（物体、场景、语言）上有帮助。

### 第 6 阶段，第 21-24 周：评估与你自己的问题

- **目标。** 设计一个其结果可能证明你错了的实验。
- **笔记。** [评估与基准](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md)、[主要争论](../00_scope_and_map/03_major_debates.md)、[研究问题清单](03_research_questions_backlog.md)。
- **阅读。** [策略评估的最佳实践](https://arxiv.org/abs/2409.09491)、[采用近最优停止的策略比较](https://arxiv.org/abs/2503.10966)、[RoboArena](https://arxiv.org/abs/2506.18123)、[SIMPLER](https://arxiv.org/abs/2405.05941)。
- **项目。** 从清单中选一个小问题，在采集数据之前写好协议，提交一篇四页论文并附原始日志。
- **结业测试。** 一位同事在一天之内根据代码仓库复现你的主要数字。

### 三个方向

| 方向 | 调整进度 | 增加的笔记与论文 | 最终项目 |
|---|---|---|---|
| 操作 | 把第 2 阶段缩短到两周；在第 4 阶段之后增加两周学习接触 | [视触觉学习](../05_multimodal_perception/02_visuotactile_learning.md)、[双臂与灵巧任务](../08_manipulation_navigation_and_control/03_bimanual_and_dexterous_tasks.md)、[Reactive Diffusion Policy](https://arxiv.org/abs/2503.02881)、[HIL-SERL](https://arxiv.org/abs/2410.21845) | 在一项插入任务上去掉触觉通道，再把它打乱 |
| 导航与 SLAM | 把第 2 阶段延长到八周；把第 4、5 阶段各缩短到两周 | [面向导航的语义建图](../03_core_robotics_cv_problems/06_semantic_mapping_for_navigation.md)、[面向移动导航的感知](../08_manipulation_navigation_and_control/02_perception_for_mobile_navigation.md)、[DROID-SLAM](https://arxiv.org/abs/2108.10869)、[ConceptGraphs](https://arxiv.org/abs/2309.16650)、[Navigating to Objects](https://arxiv.org/abs/2212.00922) | 在 20% 的物体被移动之后，用旧地图搜索物体 |
| VLA | 把第 1-3 阶段压缩到八周；第 5 阶段加倍 | [pi0、GR00T 与 Helix](../06_vla_and_embodied_foundation_models/04_pi0_gr00t_helix.md)、[泛化的层级](../06_vla_and_embodied_foundation_models/08_levels_of_generalization.md)、[FAST](https://arxiv.org/abs/2501.09747)、[Real-Time Chunking](https://arxiv.org/abs/2506.07339) | 选定一个泛化轴向，在五个难度等级上测试 |

### 面向技术投资人的两周路线

- **第 1-3 天。** [范围概述](../00_scope_and_map/00_overview.md)与[领域现状](../10_frontier_2024_2026/00_state_of_the_field.md)。学会使用证据等级。
- **第 4-6 天。** [机器人数据瓶颈](../07_data_simulation_and_training/01_robot_data_bottleneck.md)、[通才模型与专才模型](../06_vla_and_embodied_foundation_models/07_generalist_vs_specialist.md)、[评估与基准](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md)。
- **第 7-9 天。** [2026 年产业现状](../10_frontier_2024_2026/08_industry_status_2026.md)、[人形机器人平台](../09_robot_platforms_and_hardware/02_humanoid_platforms.md)、[算力、延迟与部署](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md)。
- **第 10-11 天。** 完整阅读两篇论文：作为诚实部署报告范例的 [Amazon 上架机器人](https://arxiv.org/abs/2505.04572)，以及 [RoboArena](https://arxiv.org/abs/2506.18123)。
- **第 12-14 天。** 写一份两页的备忘录，把一家公司的每项主张评为 A 至 D。对每项主张都要问：做了多少次尝试，由谁选择物体，发生了多少次人工干预，一次失败的代价是什么，以及在下一个站点必须重新采集什么。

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

研究笔记应当承载一个论证，而非一份参考文献列表。
其最小结构包括：问题定义、假设、形式化目标、证据、反面证据、失效模式，以及可证伪的后续实验。
置信度应与来源质量和复现状态挂钩。
更新笔记意味着在证据变化时修改论断图（claim graph），保留日期与尚未解决的矛盾，而不是悄无声息地替换旧结论。

对于 **博士生阅读路线**，论文级别的问题规范应明确给出随机变量、坐标系、预测时域以及决策接口。它还应陈述那些常被隐藏的假设：场景是静态还是动态的，传感器是经过标定的还是存在漂移，物体是已知的还是开放集合的，交互是刚性的还是可变形的，以及是否允许测试时自适应或人工纠正。这些假设比模型名称更精确地界定了真正要解决的问题。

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

1. 对于博士生阅读路线，哪些隐变量是必要且充分的？如何通过干预而不仅仅依靠探针（probe）来检验其充分性？
2. 在哪些分布偏移下，所提出的表示会平稳退化、出现校准失准，或产生自信却不安全的动作？
3. 在数据、计算量、控制频率以及特权几何信息都与模块化基线相匹配之后，端到端学习究竟带来了哪些收益？
4. 主动感知或接触能否比增大模型规模或增加示范数量更高效地降低不确定性？
5. 性能如何随任务多样性、环境多样性、具身形态多样性和轨迹数量的独立变化而扩展？
6. 哪些失效能够被足够早地检测出来，从而实现拒绝执行、重新规划或请求人类协助？这些安全措施的代价又是什么？

## 关键系统/方法/论文

| 名称 | 年份 | 类型 | 意义 |
|------|------|------|------|
| PRISMA 2020 | 2021 | 综述规范 | 提供透明的文献筛选规范 |
| Semantic Scholar | 2015 | 文献图谱 | 支持引用追溯 |
| Connected Papers | 2020 | 文献发现工具 | 梳理相邻文献 |
| Zotero | 2006 | 文献管理工具 | 维护来源元数据与快照 |

这些系统不应被解读为一张线性的排行榜。它们对标定、数据获取、动作空间、环境结构以及评估方式做出了不同的假设。最有用的比较方式是追问：在目标机器人的部署场景中，哪些假设依然成立。

## 基准/数据集/评估

| 基准或数据集 | 任务 | 指标 | 意义 |
|--------------|------|------|------|
| Database completion audit | 覆盖度 | 文件与章节完整度 | 防止只有空壳框架 |
| Citation freshness audit | 时效性 | 文献年龄与来源类别 | 标记不稳定的结论 |
| Replication audit | 证据质量 | 独立复现次数 | 区分演示效果与已确立的能力 |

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

- [State Estimation for Robotics, 2nd ed. (Barfoot), 2024](https://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser24.pdf)
- [Computer Vision: Algorithms and Applications, 2nd ed. (Szeliski)](https://szeliski.org/Book/)
- [Robotic Manipulation: Perception, Planning, and Control (Tedrake, MIT course notes)](https://manipulation.csail.mit.edu/)
- [Deep Reinforcement Learning (UC Berkeley CS 185/285)](https://rail.eecs.berkeley.edu/deeprlcourse/)
- [LeRobot documentation](https://huggingface.co/docs/lerobot/index)
- [SO-101 low-cost arm: assembly and calibration guide](https://huggingface.co/docs/lerobot/so101)
- [Probabilistic Robotics（《概率机器人》）](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics（《现代机器人学》）](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems（《控制、机器人与自主系统年度评论》）](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters（RA-L）](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems 会议论文集](https://www.roboticsproceedings.org/)
- [CoRL 2025 会议论文集](https://proceedings.mlr.press/v305/)
