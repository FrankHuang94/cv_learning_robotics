"""00_scope_and_map 专题内容的简体中文译文。"""

NOTES = {
    "00_overview": r"""
### 本数据库所围绕的问题

机器人带有传感器，并且必须改变世界中的某样东西。机器人计算机视觉（机器人 CV）研究的是：为了让控制器完成一项物理任务，需要从传感器数据中估计什么、估计到多准、多快。这 97 篇笔记都围绕这个问题组织。本页给出共同的框架：视觉与动作的连接方式、决定这种连接能否奏效的误差预算，以及阅读各目录的路线。

### 视觉与动作之间的三种接口

| 接口 | 视觉交付的内容 | 示例 | 典型失效 |
|---|---|---|---|
| 显式状态 | 物体位姿、抓取位姿、地图、自由空间 | [FoundationPose](https://arxiv.org/abs/2312.08344)、[AnyGrasp](https://arxiv.org/abs/2212.08333)、[ORB-SLAM3](https://arxiv.org/abs/2007.11898) | 错误或过时的估计在没有警告的情况下被传给下游 |
| 学习得到的中间表示 | 关键点、价值图、拾取与放置热力图 | [CLIPort](https://arxiv.org/abs/2109.12098)、[VoxPoser](https://arxiv.org/abs/2307.05973) | 中间表示漏掉了任务所需的变量，例如力 |
| 端到端策略 | 输入像素，输出动作块 | [ACT](https://arxiv.org/abs/2304.13705)、[Diffusion Policy](https://arxiv.org/abs/2303.04137)、[π0.5](https://arxiv.org/abs/2504.16054) | 策略漂移到训练数据之外，且难以定位原因 |

显式状态适合可测量的几何、硬性安全限制，以及有 CAD 模型或地图的任务。端到端策略适合接触、布料以及其他无人能写出状态的情形。许多已部署的系统把两者结合起来：由学习模型选择目标，由规划器或柔顺控制器在限制之内执行。

### 误差预算决定视觉必须达到的水平

对于距相机 \(d\) 的一个点，夹爪处位置误差的初步估计为

\[
\|\delta p\| \approx \sqrt{(d\,\delta\theta)^2 + \delta t^2 + \sigma_z^2 + (v\,\tau)^2},
\qquad \sigma_z \approx \frac{z^2}{f B}\,\sigma_d .
\]

其中 \(\delta\theta\) 和 \(\delta t\) 是相机到机器人标定的旋转误差与平移误差，\(\sigma_z\) 是深度为 \(z\) 时的立体深度噪声，对应焦距 \(f\)（像素）、基线 \(B\) 和视差噪声 \(\sigma_d\)，\(v\) 是物体速度，\(\tau\) 是从曝光到运动的延迟。平方和开方的前提是各误差相互独立。延迟项是一种偏差，可以通过预测部分消除。

以一台腕部尺寸的立体相机在 0.8 m 处工作为例：

- 0.5 度的标定旋转误差带来 7 mm 误差。
- 取 \(f = 640\) 像素、\(B = 50\) mm、\(\sigma_d = 0.1\) 像素，深度噪声为 2 mm。再加上 2 mm 的平移误差。
- 静止物体：总误差约 7.5 mm。开口 85 mm 的夹爪去夹 60 mm 的物体，每侧有 12.5 mm 的余量，因此抓取通常能成功。
- 物体以 0.2 m/s 移动且延迟为 100 ms：仅延迟就带来 20 mm，总误差 21 mm。除非缩短延迟或对其进行预测，否则抓取会失败。
- 间隙为 0.5 mm 的轴孔插入：在这一预算下，没有任何开环视觉系统足够好。[IndustReal](https://arxiv.org/abs/2305.17110) 报告，在 0.5-0.6 mm 的间隙下，使用普通的 RGB-D 相机和机械臂，600 次真实试验的成功率为 83-99%。视觉只负责找到零件，插入由在仿真中训练的接触策略完成。

主导误差项随任务而变：静态拾取是标定，移动目标是延迟，装配是接触控制。对后两者而言，改进检测器毫无作用。

### 目前证据支持的结论

- **视觉基准对机器人性能的预测力较弱。** 在一项涉及 15 个预训练模型的研究中，[Burns 等人](https://arxiv.org/abs/2312.12444)发现，ImageNet 准确率对鲁棒操作的预测力不如自发涌现的分割能力。[VC-1](https://arxiv.org/abs/2303.18240) 发现，没有任何预训练表示能在其全部 17 项控制任务上胜出。
- **多样性胜过数量。** 在超过 15,000 次真实执行中，[Lin 等人](https://arxiv.org/abs/2410.18647)发现泛化能力大致随环境数量和物体数量呈幂律增长。在同一环境中追加示范很快就不再有帮助。
- **泛化很脆弱。** 在 [THE COLOSSEUM](https://arxiv.org/abs/2402.08191) 上，只改变光照或干扰物等单一因素就使成功率下降 30-50%，同时改变多个因素则至少下降 75%。
- **可靠性是测量最少的量。** 按任务的细分见[领域现状](../10_frontier_2024_2026/00_state_of_the_field.md)。

### 各目录如何组合在一起

- **一切都在哪里？** [感知基础](../02_robot_perception_foundations/00_robot_perception_overview.md)与[三维理解](../04_3d_and_spatial_understanding/00_overview.md)。
- **它是什么，能用它做什么？** [核心任务](../03_core_robotics_cv_problems/00_task_map.md)与[多模态感知](../05_multimodal_perception/00_overview.md)。
- **机器人下一步该做什么？** [VLA 与基础模型](../06_vla_and_embodied_foundation_models/00_overview_roadmap.md)以及[操作、导航与控制](../08_manipulation_navigation_and_control/00_overview.md)。
- **数据从哪里来，系统是否真的有效？** [数据、仿真与训练](../07_data_simulation_and_training/00_overview.md)。
- **用哪种机器？** [平台与硬件](../09_robot_platforms_and_hardware/00_overview.md)。
- **正在发生什么变化？** [历史](../01_history/00_timeline_overview.md)、各篇前沿笔记，以及给出整体学习顺序的[阅读路线](../12_meta/01_reading_path_for_phd_student.md)。

接下来请阅读[什么算作机器人计算机视觉](01_what_counts_as_robotics_cv.md)了解领域边界，阅读[领域地图](02_field_map.md)了解其组成部分，阅读[主要争论](03_major_debates.md)了解仍有争议的问题。
""",
    "01_what_counts_as_robotics_cv": r"""
### 工作定义

机器人 CV 是计算机视觉中这样的一部分：其输出被物理动作所使用，其输入又被该动作所改变。由此产生两个结果。输出带有单位和坐标系，因为电机指令需要它们。数据分布取决于机器人自身的行为，因为每个动作都决定了下一幅图像。

### 四项检验

一篇论文、一个数据集或一件产品至少通过以下检验中的三项，才归入本数据库。

1. **使用者。** 是否有规划器、控制器或策略使用该输出？请写出模块名称及其读取的变量。
2. **坐标系与时间。** 输出是否绑定到度量坐标系和时间戳，或者产生得足够快，能供使用它的回路使用？
3. **反馈。** 机器人的运动或接触是否会改变后续观测，方法或其评估是否考虑了这一点？
4. **后果。** 除标签准确率外，误差是否按其造成的后果计分，例如抓取失败、碰撞或绕路？

### 对边界主题的判定

| 主题 | 判定 | 理由 |
|---|---|---|
| ImageNet 分类、图像生成 | 不属于 | 没有使用者、坐标系或反馈。仅作为预训练才相关 |
| [SAM 2](https://arxiv.org/abs/2408.00714) 等分割与跟踪模型 | 相邻 | 通用工具。当抓取、地图或策略使用其掩码并测量了结果时，才归入本领域 |
| [BOP](https://bop.felk.cvut.cz/home/) 数据集上的 6D 位姿 | 属于 | 为抓取和装配而生的度量输出，尽管 BOP 本身是离线计算位姿误差 |
| 视觉 SLAM 与里程计 | 属于 | 信号由机器人自身运动产生，位姿由导航使用 |
| [VGGT](https://arxiv.org/abs/2503.11651) 等前馈式重建 | 相邻，正在进入 | 一次前向计算给出相机、深度和轨迹。用于控制时仍需补上度量尺度和不确定性 |
| 用于学习的人类视频，如 [EgoMimic](https://arxiv.org/abs/2410.24221) | 属于 | 人手运动被当作机器人策略的动作数据 |
| 仅依靠关节感知的足式行走 | 不属于 | 没有视觉。把地形图与关节感知融合的[感知式行走](https://arxiv.org/abs/2201.08117)则属于 |
| 视觉-语言-动作策略 | 属于 | 从像素到电机指令是最直接的耦合 |
| 自动驾驶 | 相邻 | 四项检验全部通过，但有自己的数据集、监管和文献。本库只收录可迁移的方法 |
| 视频问答 | 默认不属于 | 只有当答案是机器人随后执行的位置或决策时才通过 |

### 三个层级的主张

关于某项结果是否重要的分歧，大多来自混淆层级。

- **组件主张：**“位姿误差为 3 mm。”证据：离线基准，并说明坐标系、传感器和物体集合。
- **接口主张：**“使用该位姿后，抓取规划器成功的次数更多。”证据：用同一个下游模块分别运行旧估计和新估计，并以真值估计作为上界。
- **系统主张：**“机器人能整理从未见过的厨房。”证据：在开发中未使用过的地点进行自主试验。

组件主张不能替代系统主张。[Gervet 等人](https://arxiv.org/abs/2212.00922)给出了最清楚的例子。在六个陌生住宅中寻找物体时，一个在仿真中成功率为 77% 的端到端策略在机器人上降到 23%，而模块化方法达到 90%。作者指出两个原因：仿真与现实之间的图像差距，以及两者不同的失误模式。

### 视觉基准上的高分为何可能误导

- **平均值掩盖了关键情形。** 平均精度把容易和困难的实例混在一起。机器人面对的是眼前的那一个物体，它常常是透明的、被裁切的，或有 90% 被自己的夹爪遮挡。
- **容差不同。** 在常用检测阈值下，交并比为 0.75 的框算作正确。对 60 mm 的物体，这样的重叠允许约 9 mm 的侧向误差，足以让一次紧配合的抓取失败。
- **面向机器人的预训练需要单独检验。** [Burns 等人](https://arxiv.org/abs/2312.12444)发现，专为操作构建的表示在光照和纹理的微小变化下并不能可靠地保持有效。在相对排名方面，[Silwal 等人](https://arxiv.org/abs/2310.02219)得到了相反且令人放心的结果：哪种表示在仿真中更好，通常与哪种在真实机器人上更好一致。

### 相邻领域及其区分方法

- **计算机视觉**优化的是固定数据集上的预测。它的方法以组件形式进入本领域。
- **状态估计**提供滤波、可观性与协方差。机器人 CV 对度量主张的标准承袭自它。
- **机器人学习**研究一般的策略，包括不使用图像的策略。重叠部分是视觉运动学习。
- **控制**定义可容忍的精度和延迟。它给出感知必须满足的指标。

### 如何使用该定义

面对一篇新论文，请写一句如下形式的话：“模块 M 每隔 T 毫秒读取坐标系 F 中的变量 X，大小为 E 的误差会导致失效 K。”如果依据论文无法补全这句话，就把该工作当作一般视觉研究，仅作为组件引用。在投资评审中，请让公司针对自己的产品填写同一句话。[领域地图](02_field_map.md)按子领域列出变量和指标，[机器人感知中的失效模式](../03_core_robotics_cv_problems/10_failure_modes_in_robot_perception.md)列出后果。
""",
    "02_field_map": r"""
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
""",
    "03_major_debates": r"""
每个条目给出双方最有力的论据、现有的最佳证据，以及能够改变看法的实验。除非另有说明，结果均为作者自报。

### 1. 模块化流水线还是端到端策略？

- **支持模块化。** 模块可以单独测试，无需任务数据即可复用，并能由规划器加以约束。[Gervet 等人](https://arxiv.org/abs/2212.00922)在六个陌生住宅中寻找物体：模块化学习系统的成功率为 90%，而端到端策略从仿真中的 77% 降到机器人上的 23%。[OK-Robot](https://arxiv.org/abs/2401.12202) 未经训练，在十个家庭的拾取与投放任务上达到 58.5%。
- **支持端到端。** 没有人能写出一件折到一半的衬衫的状态。[ACT](https://arxiv.org/abs/2304.13705) 从十分钟的示范中学会了装入电池等任务，成功率为 80-90%；[π0.5](https://arxiv.org/abs/2504.16054) 在训练数据中未出现过的家庭里完成了多阶段清洁。
- **什么能定论。** 使用一种机器人、一组未见过的家庭和一份数据预算，由双方各自调优自己的系统，并记录每次失败的原因。答案很可能按任务划分：导航用模块化，接触用学习。

### 2. 显式三维输入还是 RGB 图像？

- **支持三维。** 深度消除了视角歧义。在 125 个仿真任务上，[Zhu 等人](https://arxiv.org/abs/2402.02500)发现点云常常优于 RGB 和 RGB-D，包括视角改变时。[DP3](https://arxiv.org/abs/2403.03954) 在每个任务只有十条示范的情况下完成了 72 个仿真任务中的大多数。
- **支持 RGB。** 深度传感器在玻璃、光亮金属和细薄部件上会失效，而大多数大型机器人数据集和预训练编码器都是 RGB 的。[OpenVLA](https://arxiv.org/abs/2406.09246) 和 π0.5 仅凭图像即可泛化，[RoboArena](https://arxiv.org/abs/2506.18123) 的评估者也观察到，当前基于图像的策略能够应对多样的视角和背景。
- **什么能定论。** 在真实机器人上为匹配的 2D 与 3D 策略绘制数据扩展曲线，并在新的相机位姿下评估。如果三维的优势随数据增长缩小到零，那么三维就是一种提高样本效率的手段。

### 3. 仿真还是真实示范？

- **支持仿真。** 标签和重置都是免费的。行走问题大体上就是这样解决的：在仿真中训练的控制器带着 ANYmal 完成了 [2.2 km 的山地徒步且没有跌倒](https://arxiv.org/abs/2201.08117)。[IndustReal](https://arxiv.org/abs/2305.17110) 把装配迁移到现实，600 次试验的成功率为 83-99%。
- **支持真实数据。** 与柔软或形态多变的家居物品的接触很难仿真，场景的搭建成本也很高。[Lin 等人](https://arxiv.org/abs/2410.18647)使用 32 个真实环境、每个环境 50 条示范，在新环境中达到约 90% 的成功率。
- **目前的综合做法。** 在两者上[联合训练](https://arxiv.org/abs/2503.24361)使真实性能平均提高 38%。
- **什么能定论。** 给出一个兑换率：在真实成功率相同的前提下，多少小时的仿真可以替代一小时真实数据，并按任务类别报告。

### 4. 人类视频能教会机器人行动吗？

- **支持。** 人类视频便宜且多样。[EgoMimic](https://arxiv.org/abs/2410.24221) 发现，多一小时手部数据比多一小时机器人数据更有价值。[Kareer 等人](https://arxiv.org/abs/2512.22414)报告，一旦机器人预训练足够多样，来自人类视频的迁移就会出现，在仅见于人类数据的场景设置上性能接近翻倍。
- **反对。** 视频不含力信息，手也不对。[Burns 等人](https://arxiv.org/abs/2312.12444)发现，用操作视频预训练的编码器在光照或纹理的微小变化下并不能可靠地保持有效。那些正面结果也依赖手部跟踪或大型机器人数据集。
- **什么能定论。** 固定机器人数据集，逐步加入人类视频做消融，并在接触密集任务以及拾取放置任务上测试。

### 5. 更多示范，还是从经验中学习？

- **支持示范。** 模仿学习稳定且可预期。成功率随数据多样性上升，[TRI](https://arxiv.org/abs/2507.05331) 在盲测中发现，多任务预训练把所需的任务数据减少到原来的 1/3 至 1/5。
- **支持经验。** 示范中很少包含失败，因此策略学不会恢复。[π\*0.6](https://arxiv.org/abs/2511.14759) 利用自主尝试和纠正，把最难任务的失败率大致减半。[HIL-SERL](https://arxiv.org/abs/2410.21845) 在真实机器人上进行 1-2.5 小时强化学习后，在单项任务上达到接近完美的成功率。
- **什么能定论。** 把相同的操作员工时分别用于新示范或带纠正的尝试，并比较成功率高于 95% 时的失败率，两者的差异在那里应当最大。

### 6. 扩散策略与流匹配策略为何有效？

- **通行观点。** 它们能同时表示多个有效动作，而回归会把这些动作平均掉。[Diffusion Policy](https://arxiv.org/abs/2303.04137) 在 12 个任务上比先前方法平均提高 46.9%。
- **质疑。** [Pan 等人](https://arxiv.org/abs/2512.01809)发现，收益来自带中间监督的迭代计算。他们的两步回归策略在常用基准上与流匹配策略相当。
- **什么能定论。** 选用多模态程度经过测量的任务，在相同主干上比较单步、少步和生成式动作头。实际的利害在于推理延迟。

### 7. 触觉是否必要？

- **支持。** 夹爪会遮住接触部位。[3D-ViTac](https://arxiv.org/abs/2410.24091) 和 [Reactive Diffusion Policy](https://arxiv.org/abs/2503.02881) 在易碎物体和接触密集任务上优于纯视觉基线。在 [Amazon 的上架机器人](https://arxiv.org/abs/2505.04572)中，接触测量把自由空间估计的平均偏差从 36 mm 降到 0.15 mm，但离散程度仍在 35-40 mm 附近。
- **反对。** 触觉皮肤会磨损，且个体之间存在差异。ACT 只用相机就能装入电池，IndustReal 则因成本、噪声和易损而有意避开力/力矩传感器。
- **什么能定论。** 对同一策略，分别去掉触觉以及用另一次试验的记录替换触觉，并在数千次接触中测试，从而把传感器磨损计入。

### 8. 仿真评估能否取代真实试验？

- **支持。** [SIMPLER](https://arxiv.org/abs/2405.05941) 表明，在常见机器人配置上，仿真与真实的策略性能高度相关；[THE COLOSSEUM](https://arxiv.org/abs/2402.08191) 发现仿真与现实中扰动的影响相关（R² 为 0.614）。
- **反对。** Gervet 等人发现，仿真与现实中的失败原因不同。在弱策略上测得的相关性，在排名真正重要的强策略之间未必成立。
- **什么能定论。** 由仿真器对真实成功率高于 80% 的策略预先登记排名预测，再以 RoboArena 式的盲测加以检验。

### 另有专门笔记的相关争论

[通才模型与专才模型](../06_vla_and_embodied_foundation_models/07_generalist_vs_specialist.md)和[世界模型与 VLA 之争](../10_frontier_2024_2026/05_world_model_vs_vla.md)另行讨论。有两点已接近定论：在识别上，学习得到的视觉特征优于手工设计的特征；无论采用何种策略，硬性安全限制都应放在单独的、经过验证的层中。
""",
}
