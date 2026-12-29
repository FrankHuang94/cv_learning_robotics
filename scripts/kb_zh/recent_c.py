"""Simplified Chinese translations of kb_recent.RECENT_UPDATES, entries [19:35].

Covers compute/latency/deployment, perception foundations, core robotics CV
problems, 3D and spatial understanding, multimodal perception, and
self-supervised robot perception.
"""

RECENT_UPDATES_ZH_C = {
    "09_robot_platforms_and_hardware/05_compute_latency_and_deployment": """
**机载算力。** NVIDIA 的 Jetson AGX Thor 采用 Blackwell GPU，配备 128 GB 内存，于 2025 年 8 月 25 日全面上市。它现已是人形机器人常用的机载计算机。更小的 T3000（32 GB）和 T2000 模组于 2026 年 7 月公布，模组预计于 2027 年第一季度推出。

**成本。** 2026 年 7 月，NVIDIA 在未发布公告的情况下上调了 Jetson 价格。Thor 开发者套件从 3,499 美元涨至 5,499 美元，该产品线中部分产品的涨幅最高达 101%。行业媒体将涨价归因于内存成本。因此，边缘算力是科研预算中一项实实在在的开支。

**模型侧对延迟的应对**

- **端侧 VLA：** Gemini Robotics On-Device（2025 年 6 月）与 On-Device 2（2026 年 7 月）。
- **紧凑模型：** SmolVLA（450M）与 X-VLA（0.9B）。
- **异步执行：** Real-Time Chunking（实时分块）。
- **显式的频率分层：** Helix 02 中 S0 以 1 kHz、S1 以 200 Hz 运行，S2 运行频率更低。
- **慢速层采用机外推理：** Boston Dynamics 在 Atlas 试点中将推理层放在机器人之外运行，Physical Intelligence 则通过其 API 测试版出售托管推理服务。

**应当报告什么。** 部署类论文应说明哪些层在机载端运行、哪些层在其他地方运行，以及各层的尾部延迟。
""",
    "02_robot_perception_foundations/02_camera_models_calibration": """
**标定成为一种可学习的输入**

前馈式几何模型现在可以与深度一起联合估计内参和位姿，并在已知标定可用时接收它作为输入：

- VGGT（CVPR 2025 最佳论文）；
- MapAnything（3DV 2026），可接收可选的内参、位姿或深度；
- Depth Anything 3（2025 年 11 月），可从任意数量的视图预测深度、位姿和内参。

因此，标定正在从硬性前提转变为一种软性输入。

**相机几何作为策略输入**

在策略方面，ICRA 2026 机器人学习最佳论文“Do You Know Where Your Camera Is? View-Invariant Policy Learning with Camera Conditioning”将模仿学习策略以相机外参为条件。显式的相机几何提升了所学策略对视角变化的鲁棒性。

**启示**

标定质量已成为需要报告和施加扰动的变量，而不是可以略去不提的准备步骤。
""",
    "02_robot_perception_foundations/03_depth_stereo_rgbd": """
**面向双目与深度的基础模型**

- **FoundationStereo**（NVIDIA，CVPR 2025）：零样本双目立体匹配，训练数据为约一百万对精选合成图像对。
- **Fast-FoundationStereo**（arXiv 2512.11130，CVPR 2026）：通过蒸馏、架构搜索和剪枝，在精度相近的情况下速度提升十倍以上。
- **Depth Anything 3**（ByteDance Seed，2025 年 11 月）：用一个朴素的 transformer 从任意数量的视图预测一致的深度和相机射线。
- **MapAnything：** 可由图像与可选几何输入的灵活组合生成度量尺度重建。

**对机器人的启示**

- 对于配备双目相机头的机器人，在许多室内场景中，学习式双目已成为替代主动深度传感器的现实选择。
- 在透明、反光和无纹理表面上的失效行为，仍须在机器人自身的数据上加以测量。
- 各检查点（checkpoint）的许可证不尽相同。

**更新：2025 年下半年至 2026 年**

- **玻璃仍是难点。** [GlassBench](https://arxiv.org/abs/2612.22514)（2026 年 12 月，单一作者预印本）评测了 4,510 张 RealSense 图像。在 L515 于玻璃上返回的深度中，68.6% 是错误的，而且几乎所有高置信度错误都把距离估得过远。
- **针对透明和反光物体的模型**
  - [DKT](https://arxiv.org/abs/2512.23705) 改造了一个视频扩散模型，用于在玻璃上获得稳定的深度。
  - [LingBot-Depth](https://arxiv.org/abs/2601.17895) 把传感器缺失的深度视为待填补的掩码，并发布了 300 万对 RGB-深度数据。
  - [OptiGeo](https://arxiv.org/abs/2608.29881)（CoRL 2026）是一个 30M 参数的单目模型，可纠正从深度传感器继承而来的误差。
""",
    "03_core_robotics_cv_problems/01_object_detection_for_robotics": """
**开放词汇检测与分割已整合到少数几个基础模型中。**

- **SAM 3 “Segment Anything with Concepts”**（Meta，2025 年 11 月，ICLR 2026）
  - 在图像和视频中返回与某个名词短语或图像示例相匹配的所有实例。
  - 提出了 SA-Co 基准，论文称其包含 207,000 个不重复的概念（代码仓库则写为 270,000 个）。
  - 在很大程度上取代了 Grounded-SAM 式“检测器加分割器”的流水线。
- **DINOv3**（Meta，2025 年 8 月）：一个 7B 自监督骨干网络（另有蒸馏版本），其冻结特征在稠密任务上可与专用模型相媲美。
- **SigLIP 2**（2025 年 2 月）。
- **Meta 的 Perception Encoder**（2025 年 4 月）。

**对机器人领域意味着什么**

- 检测瓶颈进一步向下游转移，落在：
  - 度量位姿；
  - 操作过程中的实例持续性；
  - 对不存在物体的校准拒识。
- 概念提示很容易“找到”一个实际并不存在的物体。评测应包含负例查询。

**更新：2025 年下半年至 2026 年**

- **[SAM 3.1](https://ai.meta.com/blog/segment-anything-model-3/)**（2026 年 3 月）可直接替换 SAM 3。据 Meta 称，它单次前向最多可跟踪 16 个物体，并在单块 H100 上将视频吞吐量从 16 FPS 翻倍至 32 FPS。
- **[LocateAnything](https://arxiv.org/abs/2605.27365)**（NVIDIA，2026 年 5 月）一步即可解码出完整的框或点，训练数据为 1.38 亿个样本。
""",
    "03_core_robotics_cv_problems/02_pose_estimation_and_6d_pose": """
**FoundationPose 仍是 NVIDIA 机器人软件中自带的新物体跟踪器，但在精度上已不再领先。** 在 BOP 排行榜的“给定 CAD 模型的未见物体定位”任务上，它的平均召回率为 0.734，而 FRTPose-WAPR（2025 年 5 月）为 0.840，多视图方法 Auto-6DPose（2026 年 12 月）为 0.894。榜单结果由提交者自行上报，其中许多方法处理每张图像需要数十秒。

**相关进展**

- **SAM 3D Objects**（Meta，2025 年 11 月；CVPR 2026 荣誉提名）可从单张图像重建物体和场景。这使得无需预先网格的流水线成为可能：在位姿估计之前即时生成物体模型。
- **前馈式多视图几何**（VGGT、MapAnything）提供相机位姿和点图（point map），可用于初始化物体位姿。
- **事件相机 6D 位姿（MTevent，CVPR 2025 研讨会）：** 即使使用真值掩码，基于 RGB 图像的 FoundationPose 在该数据集上的平均召回率也只有 0.22。这揭示了基于帧的位姿方法在运动模糊和高动态范围方面尚未弥合的差距。

**更新：2025 年下半年至 2026 年**

- **[WAPR](https://arxiv.org/abs/2610.09535)**（ECCV 2026）可修正高达 90 度的旋转误差，因此只需 12 个候选位姿。它处理每帧的时间不到一秒。
- **[Auto-6DPose](https://arxiv.org/abs/2612.43193)**（2026 年 12 月）用同一个模型处理一至八个视图的 RGB、灰度和 RGB-D 输入。它在 BOP 上领先，每张图像约需 62 秒。
- **[XYZ-IBD](https://arxiv.org/abs/2506.00599)**（ECCV 2026）涵盖料箱中具有对称性的金属工业零件。为家用物体设计的方法在该数据集上性能急剧下降。
- **[BOP-Active](https://arxiv.org/abs/2612.29769)**（2026 年 12 月）发现，增加相机视角比选用哪种位姿估计器更重要。
""",
    "03_core_robotics_cv_problems/07_egocentric_perception": """
**第一人称人类数据已成为机器人学习的主流资源。**

- **EgoDex**（Apple，ICLR 2026）：829 小时的 Vision Pro 第一人称视频，带 3D 手部跟踪，覆盖 194 个任务。
- **EgoMimic**（ICRA 2025）和 **EgoZero** 从 Project Aria 录制数据中学习操作。Meta 于 2025 年 2 月公布 Aria Gen 2 眼镜，2025 年 10 月发布了一个试点数据集，并接受研究人员的申请。
- **2026 年更大规模的语料：** EgoVerse（1,362 小时，1,965 个任务）与 EgoLive（1,680 小时）。

**产业应用**

- Physical Intelligence 报告称，在经过充分预训练的 VLA 中会涌现出人到机器人的迁移能力（2025 年 12 月）。
- Figure 的 Project Go-Big 利用人类视频训练导航。
- 1X 利用第一人称视频素材对其世界模型进行适配。

**具身形态差距仍是关键的研究变量**

这一差距涵盖手部形态、相机安装位置以及力标签的缺失。所报告的增益应按事后追加了多少机器人数据进行分层呈现。

**更新：2025 年下半年至 2026 年**

- **[NVIDIA Human-1M-100K](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K)**（2026 年 11 月）：100,000 小时的开放数据，带有头部位姿和每只手 21 个关键点。
- **[RoboCap-10k](https://arxiv.org/abs/2611.26916)**（2026 年 11 月）：10,000 小时的数据，使用同一种经过标定的六相机帽子录制，带有度量尺度的手部位姿。
- **[EgoHand](https://arxiv.org/abs/2610.30293)**（NVIDIA，2026 年 10 月）：约 9 ms 即可完成 3D 手部重建，其许可证允许商业使用。
""",
    "04_3d_and_spatial_understanding/00_overview": """
**前馈式几何已成为面向机器人的 3D 视觉中的主导趋势。**

如今，单个网络即可在数秒内从一张到数百张图像中推断出相机、深度、点图和轨迹：

- **VGGT：** CVPR 2025 最佳论文。
- **CUT3R：** 具有持久状态的循环模型。
- **π³：** 具有置换等变性，因此结果不依赖于输入顺序。
- **MapAnything。**
- **Depth Anything 3。**
- **VGGT-Ω**（CVPR 2026）。

**从静态场景到动态场景。** D4RT（CVPR 2026 最佳论文）将这一思路扩展到动态 4D 重建，其查询解码器可回答任意时刻任意点的查询。

**机器人获得了什么，哪些问题仍未解决**

- 这些模型为机器人提供了无需逐场景优化的快速空间前端。
- 度量尺度、不确定性以及机器人交互后的在线更新仍是未解决的问题。
""",
    "04_3d_and_spatial_understanding/02_sfm_slam_and_visual_odometry": """
**学习式重建先验已直接进入 SLAM**

- **MASt3R-SLAM**（CVPR 2025）：在 MASt3R 先验之上实现约 15 FPS 的实时单目稠密 SLAM。它不假设参数化相机模型，并加入了回环检测与全局优化。
- **CUT3R**（CVPR 2025）：维护一个持久的循环状态，可针对静态和动态场景在线输出度量点图。
- **VGGT** 与 **π³** 通过单次前馈即可给出相机估计，对于短序列可用于初始化或替代经典的运动恢复结构（SfM）。
- **2026 年的流式变体** 面向长序列，并将内存占用控制在固定上限内。其中数项现已通过同行评审：IncVGGT（ICLR 2026）、OVGGT（ECCV 2026）、Anchor3R（CoRL 2026）和 HIST3R（NeurIPS 2026）。

**机器人领域的开放问题**

长时程漂移、重定位以及场景变化下的地图维护，仍然更适合采用具有显式优化后端的系统。基准应同时报告长轨迹上的精度和失效频率。

**更新：2025 年下半年至 2026 年**

- **[MetricTrail](https://arxiv.org/abs/2611.07555)**（NVIDIA，2026 年 11 月）将单图像度量深度输入稀疏里程计后端。论文报告其在 KITTI、Oxford Spires 和 VBR 上取得最低的平均误差，运行速度为 12.7 FPS，占用 3.2 GB 内存。
- **[LingBot-Map 2.0](https://arxiv.org/abs/2611.36099)**（2026 年 11 月）在网络内部重新处理关键帧。其作者报告，它在大多数基准上的精度优于带回环检测的系统。
""",
    "04_3d_and_spatial_understanding/04_3d_gaussian_splatting_for_robotics": """
**高斯泼溅正朝着前馈式构建和仿真用途发展。**

- **AnySplat**（2025 年年中）可一次性从无位姿、未标定的视图预测 3D 高斯场景。
- **NVIDIA** 于 2025 年 8 月在 Isaac Sim 5.0 中加入了基于 3D 高斯泼溅的 NuRec 神经渲染。由真实图像重建的场景可以加载进来用于仿真。
- **EmbodiedSplat**（ICCV 2025，arXiv 2509.17430）利用手机拍摄的泼溅表示实现“现实到仿真再到现实”的导航。
- **基于泼溅构建的软体数字孪生**（arXiv 2511.04665）在玩具装箱、绳索布线和 T 形块推动任务上，其仿真策略成功率与真实成功率的皮尔逊相关系数高于 0.9。

**上文的警示依然成立。** 光度保真并不意味着几何上可安全用于碰撞检测，也不意味着接触动力学正确。
""",
    "04_3d_and_spatial_understanding/05_dynamic_4d_scene_understanding": """
**基于单目视频的动态 4D 重建已变得快速且前馈化。**

- **D4RT**（Google DeepMind、UCL 与 Oxford；CVPR 2026 最佳论文）采用全局编码器和查询解码器。它可回答任意时刻任意点的几何与运动。论文报告，在 3D 点跟踪上，其吞吐量是先前方法的 18–300 倍。
- **MegaSaM**（CVPR 2025 荣誉提名）可从随手拍摄的动态视频中恢复相机和深度。
- **SpatialTrackerV2**（ICCV 2025）执行前馈式 3D 点跟踪，并联合估计深度与位姿。
- **CUT3R** 可在线处理动态场景。

**在操作中的应用。** 这些模型使得在操作过程中跟踪形变物体和铰接物体变得可行。但针对机械臂遮挡、并在满足控制需求的延迟下进行的机器人专项评测仍然稀缺。

**更新：2025 年下半年至 2026 年**

- **[SCALE4D](https://arxiv.org/abs/2611.35119)**（Meta，2026 年 11 月）可由一台或多台已标定相机预测度量几何和 3D 轨迹，并在机器人视频上做过测试。
- **[CoWTracker2](https://arxiv.org/abs/2612.37752)**（Meta，2026 年 12 月）在跟踪点的同时标记每个点在世界坐标系中是否运动，从而将物体运动与相机运动区分开来。
""",
    "04_3d_and_spatial_understanding/07_spatial_reasoning_bottlenecks": """
**新基准使瓶颈变得可测量**

- **VSI-Bench**（“Thinking in Space”，CVPR 2025）：包含 5,000 多个视频空间问题。研究发现，显式认知地图可提升多模态 LLM 的距离推理能力。
- **Cambrian-S 与 VSI-SUPER**（2025 年 11 月）：将其扩展到长时程空间“超感知”（supersensing）。
- **Google DeepMind 的 ERQA：** 400 道具身推理问题。

**为具身空间推理而训练的模型**

- Gemini Robotics-ER 1.5、1.6 和 2。
- BAAI 的 RoboBrain 2.0。
- NVIDIA 的 Cosmos Reason 系列。

这些模型报告在此类基准上取得了大幅提升。

**这些基准仍遗漏了什么**

这些基准仍以问答为主。上文的核心批评依然成立：很少有评测通过可达性或实际执行的操作来验证空间问题的答案。

**更新：2025 年下半年至 2026 年**

- **度量 3D 定位是薄弱环节。** 在 [BOP-Refer](https://arxiv.org/abs/2611.34862)（2026 年 11 月）上，17 个视觉语言模型中的最佳者在 2D 上的平均精度达到 72.6%，在 3D 上为 12.4%。主要原因是度量深度有误。
""",
    "05_multimodal_perception/02_visuotactile_learning": """
**触觉感知正从研究平台走向产品和基础模型。**

- **表征学习**
  - Meta 的 Sparsh：自监督触觉表征。
  - Digit 360：一款多模态指尖传感器，于 2024 年底公布，由 GelSight 负责制造和分销。
  - Sparsh-X（2025 年 6 月）融合来自 Digit 360 的图像、音频、运动和压力信号。其作者报告，策略成功率比使用触觉图像的端到端模型高 63%。
- **商用硬件与模型**
  - Figure 03 增加了触觉指尖。
  - Amazon 的 Vulcan 上架与拣选机器人（2025 年 5 月）在生产中使用力觉和触觉感知。
  - Microsoft 的 Rho-alpha（2026 年 1 月）为 VLA 加入了触觉感知。据二手报道，触觉信号绕过视觉-语言骨干网络，在动作专家中进行融合。
- **规模化预印本：** 2026 年出现了一批关于视触觉规模化的预印本，包括视觉-触觉-语言-动作模型和触觉世界模型。截至 2026 年底，尚无一项成为标准基线。

**更新：2025 年下半年至 2026 年**

- **跨传感器预训练。** [LingBot-Touch](https://technology.robbyant.com/lingbot-touch)（2026 年 11 月）发布了在三类传感器共 4,983 小时数据上训练的编码器。
- **触觉失灵时反而可能有害。** [RoboTouch](https://arxiv.org/abs/2612.24575)（2026 年 12 月，仿真）注入了 14 种触觉故障。平均成功率下降 8.5%–41.2%，四个模型中有两个最终低于各自不带触觉的版本。
""",
    "05_multimodal_perception/03_language_grounded_perception": """
**语言定位（grounding）已变为概念级且可提示。** SAM 3（2025 年 11 月）可在视频中分割并跟踪某个名词短语或示例的所有实例。

**具身推理模型会输出经过定位的中间量。** 这些中间量包括点、框、轨迹和成功判断：

- Gemini Robotics-ER 1.5、1.6 和 2；
- Cosmos Reason 2；
- RoboBrain 2.0；
- MolmoAct。

**面向机器人的注意事项**

- 定位结果必须在机器人坐标系中并随时间加以验证。
- 模型自身给出的成功判断必须与独立的结果检测器进行核对。

**更新：2025 年下半年至 2026 年**

- **2D 表现好，3D 表现差。** 在 [BOP-Refer](https://arxiv.org/abs/2611.34862) 上，最佳视觉语言模型的 2D 框平均精度达到 72.6%，3D 框为 12.4%。
- **[Molmo 3](https://allenai.org/blog/molmo3)**（Ai2，2026 年 12 月）为开放的指点模型增加了度量深度、表面法线和 3D 框。
""",
    "05_multimodal_perception/04_open_vocabulary_robot_perception": """
**2026 年的开放词汇技术栈**

- **骨干网络：**
  - DINOv3，用于稠密自监督特征；
  - SigLIP 2 或 Perception Encoder，用于语言对齐特征。
- **概念分割与跟踪：** SAM 3。
- **单图像物体与场景重建：** SAM 3D。
- **3D 提升：** 前馈式几何（VGGT、MapAnything）。

**瓶颈如今所在**

- 识别广度已不再是瓶颈。
- 瓶颈在于：
  - 将概念与可供性和可达性关联起来；
  - 在操作过程中保持物体身份；
  - 拒绝针对不存在物体的查询。

**OVMM 式评测** 仍是恰当的检验方式，因为它将语义搜索与物理拾取联系在一起。

**更新：2025 年下半年至 2026 年**

- **[C-RADIOv4](https://arxiv.org/abs/2601.17237)**（NVIDIA，2026 年 1 月）将 SigLIP 2、DINOv3 和 SAM 3 蒸馏到一个骨干网络中，省去了在机器人上运行三个编码器的开销。
- **SAM 3.1**（2026 年 3 月）是 SAM 3 的当前版本，处理视频的速度约为原来的两倍。
""",
    "05_multimodal_perception/06_event_cameras_and_high_speed_vision": """
**事件视觉开始与基础模型交汇**

- **新基准：** EventBench（arXiv 2511.18448），用于在事件流上评测多模态模型。
- **数据集：** MTevent 6D 位姿数据集（75 个场景、16 个物体）；在使用真值掩码的情况下，基于帧的 FoundationPose 在其上的平均召回率为 0.22。
- **预印本：** 2026 年提出以事件为条件的 VLA 的工作，以及若干表征综述。

**仍然缺失的部分。** 主流机器人基础模型仍是基于帧的。上文列出的开放问题没有变化：事件词元化、大规模预训练以及低功耗部署。

**更新：2025 年下半年至 2026 年**

- **[Event6D](https://arxiv.org/abs/2603.28045)**（CVPR 2026）利用事件和深度，以超过 120 FPS 的速度跟踪新物体。
- **[基于事件的无人机飞行](https://arxiv.org/abs/2603.07578)**（CoRL 2026）将策略训练时间从 52.4 小时缩短到 1.9 小时。
- **[1000 Rallies](https://arxiv.org/abs/2606.25620)**（2026 年 6 月）以 1 kHz 的频率标注乒乓球的状态。
""",
    "07_data_simulation_and_training/07_self_supervised_robot_perception": """
**自监督视觉预训练达到新的规模**

- **DINOv3**（2025 年 8 月）：在 1.7B 张图像上训练的 7B ViT。
- **V-JEPA 2**（2025 年 6 月）：视频自监督学习模型，在使用少量机器人视频后还可支持以动作为条件的规划。
- **RoboJEPA**（2026 年 10 月）：将隐变量预测扩展到 12 种具身形态，并呈现幂律规律。

**共同的经验。** 自监督特征能很好地迁移到机器人感知。但可执行的能力仍需要带动作标签的数据或交互。

**更新：2025 年下半年至 2026 年**

- **[V-JEPA 2.1](https://arxiv.org/abs/2603.14482)**（2026 年 3 月）增加了稠密预测损失，并报告真实抓取成功率比 V-JEPA 2-AC 高 20 个百分点。
- **[HIVE-Bench](https://arxiv.org/abs/2611.30813)**（2026 年 11 月）在 24 个双臂任务上，用同一策略测试了 20 个编码器。将图像块词元平均成单个向量会使成功率损失大半，而视觉基准上的得分并不能可靠预测策略能否成功。
""",
}
