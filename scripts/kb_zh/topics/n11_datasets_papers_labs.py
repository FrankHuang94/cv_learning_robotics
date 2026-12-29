"""11_datasets_papers_labs 主题笔记的中文译文（数据集事实、许可证、实验室与会议日期核对于 2026-12-29）。"""

NOTES = {
    "00_must_know_datasets": r"""
### 如何使用本目录

按照你需要变化的变量（物体、场景、机器人、视角、任务）选择数据集，然后核对四件事：许可证；是否包含相机标定以及标定是否可信；动作如何定义、频率是多少；测试划分是否留出了你关心的因素。下列规模均为作者所述。链接指向论文或项目主页。

### 机器人操作示范

| 数据集 | 规模与传感器 | 适合 | 主要注意事项 |
|---|---|---|---|
| [Open X-Embodiment](https://arxiv.org/abs/2310.08864)，2023 | 100 万条以上轨迹，22 种机器人，由 60 个数据集汇集而成 | 跨机器人预训练 | 动作定义、相机和质量混杂；少数来源占主导 |
| [DROID](https://droid-dataset.github.io/)，2024 | 7.6 万条轨迹，350 h，564 个场景；Franka，两台外部立体相机和一台腕部相机 | 单一机器人上的场景多样性 | 最初的标定有噪声；2025 年 4 月为 3.6 万个片段提供了改进标定 |
| [BridgeData V2](https://rail-berkeley.github.io/bridgedata/)，2023 | 60096 条轨迹，24 个环境，WidowX 250 | 低成本、可复现的基线研究 | 玩具厨房、轻小物体、控制频率低 |
| [AgiBot World](https://arxiv.org/abs/2503.06669)，2025 | 100 万条以上轨迹，217 个任务，约 100 台双臂机器人 | 长时程、双臂和灵巧任务 | CC BY-NC-SA 许可；单一机器人系列 |
| [RoboMIND](https://arxiv.org/abs/2412.13877)，2024 | 10.7 万条轨迹，479 个任务，四种机器人 | 在统一规程下比较具身形态；5000 条带标注的失败 | 实验室场景 |
| [RH20T](https://rh20t.github.io/)，2023 | 11 万条高接触序列，含力、音频和 8 到 10 台外部相机 | 利用力和声音学习 | 需要协调多种机器人配置 |
| [FurnitureBench](https://arxiv.org/abs/2305.12821)，2023 | 200 h 以上，5000 条以上示范，零件可 3D 打印 | 他人可以复现的长时程装配 | 难度高；多数策略在后期阶段失败 |

### 抓取、物体与 6D 位姿

| 数据集 | 规模与传感器 | 适合 | 主要注意事项 |
|---|---|---|---|
| [GraspNet-1Billion](https://graspnet.net/)，2020 | 190 个杂乱场景，88 个物体，11 亿个抓取标注，两台 RGB-D 相机 | 平行夹爪抓取检测 | 物体少；抓取标注由计算得到，并未执行 |
| [ACRONYM](https://arxiv.org/abs/2011.09584)，2020 | 1770 万个仿真抓取，8872 个物体 | 训练抓取采样器 | 仿真接触；只有网格 |
| [DexGraspNet](https://arxiv.org/abs/2210.02697)，2022 | 132 万个 ShadowHand 抓取，5355 个物体 | 灵巧抓取生成 | 单一灵巧手、静态抓取、非商业许可 |
| [YCB-Video](https://arxiv.org/abs/1711.00199)，2017 | 92 段视频，133827 帧，21 个物体 | 经典 6D 位姿基线 | 已饱和；相邻帧近乎重复 |
| [BOP](https://bop.felk.cvut.cz/datasets/)，持续更新 | 以统一格式收录众多位姿数据集，含工业和手持物体数据集 | 公平的位姿比较，包括未见物体 | 要看清结果来自哪个赛道 |
| [DexYCB](https://dex-ycb.github.io/)，2021 | 58.2 万帧 RGB-D，10 名受试者，20 个物体，8 个视角 | 手物位姿、递接 | 实验室背景，非商业许可 |
| [Objaverse](https://objaverse.allenai.org/)，2022 | 80 万个以上 3D 模型；XL 版超过 1000 万 | 合成数据、仿真资产 | 尺度和物理属性未知；许可证因物体而异 |

### 导航、里程计与驾驶

| 数据集 | 规模与传感器 | 适合 | 主要注意事项 |
|---|---|---|---|
| [TUM RGB-D](https://cvg.cit.tum.de/data/datasets/rgbd-dataset)，2012 | 39 段 Kinect 序列，带动作捕捉位姿 | 最初的 SLAM 测试 | 室内地点少，传感器老旧，接近饱和 |
| [EuRoC MAV](https://projects.asl.ethz.ch/datasets/euroc-mav/)，2016 | 无人机立体相机 20 fps，IMU 200 Hz，激光跟踪或动捕真值 | 视觉惯性里程计 | 标定干净，地点少 |
| [KITTI odometry](https://www.cvlibs.net/datasets/kitti/eval_odometry.php)，2012 | 22 段立体与 LiDAR 序列，39.2 km | 户外里程计 | 单一城市、天气良好、已饱和 |
| [TartanAir](https://tartanair.org/)，2020 | 照片级仿真：立体、深度、LiDAR、IMU、光流 | 在高难度运动上训练学习式 SLAM | 合成图像 |
| [SCAND](https://arxiv.org/abs/2203.15041)，2022 | 8.7 h，138 条轨迹，25 英里社交导航驾驶 | 在人群中移动 | 规模小；两种机器人 |
| [nuScenes](https://arxiv.org/abs/1903.11027)，2019 | 1000 个 20 s 场景；6 台相机、5 台雷达、LiDAR | 多传感器 3D 检测、占据 | 两座城市；标注频率 2 Hz |
| [Waymo Open](https://arxiv.org/abs/1912.04838)，2019 | 1150 个 20 s 场景，LiDAR 与相机 | 高质量 3D 检测与跟踪 | 非商业条款 |

### 三维场景

| 数据集 | 规模与传感器 | 适合 | 主要注意事项 |
|---|---|---|---|
| [ScanNet](https://arxiv.org/abs/1702.04405)，2017 | 1513 次扫描，250 万个 RGB-D 视图 | 3D 分割、检测 | 图像模糊，网格不完整 |
| [ScanNet++](https://scannetpp.mlsg.cit.tum.de/scannetpp/)，2023 | v2 含 1000 个以上场景；激光扫描、单反相机、iPhone | 新视角合成、精细几何 | 有使用条款；静态场景 |
| [HM3D](https://aihabitat.org/datasets/hm3d/)，2021 | 1000 个建筑扫描 | 仿真中的目标物体导航 | 静态网格；仅限学术使用 |
| [3RScan](https://arxiv.org/abs/1908.06109)，2019 | 478 个房间随时间的 1482 次扫描 | 变化检测、重新定位被移动的物体 | 质量一般 |

### 第一人称人类视频

| 数据集 | 规模与传感器 | 适合 | 主要注意事项 |
|---|---|---|---|
| [Ego4D](https://ego4d-data.org/)，2021 | 3670 h，74 个地点，9 个国家 | 视觉预训练、情景记忆 | 手部位姿很少；需签署许可 |
| [Ego-Exo4D](https://arxiv.org/abs/2311.18259)，2023 | 1286 h，740 人，同步第一与第三人称 | 把观察者视角与执行者视角对应起来 | 以运动、音乐和维修为主，家务较少 |
| [EPIC-KITCHENS-100](https://arxiv.org/abs/2006.13256)，2020 | 100 h，9 万个动作，45 个厨房 | 动作预测 | 仅限厨房；非商业 |
| [EgoDex](https://arxiv.org/abs/2505.11709)，2025 | 829 h，含 3D 手与手指跟踪，194 个桌面任务 | 从人手预训练操作 | 遮挡时头显跟踪有误差；禁止演绎许可 |
| [Egocentric-10K](https://huggingface.co/datasets/builddotai/Egocentric-10K)，2025 | 工厂内 10000 h，带内参的鱼眼相机，Apache-2.0 | 规模、真实工作 | 未列出手部位姿或动作标注 |
| [HOT3D](https://facebookresearch.github.io/hot3d/)，2024 | 833 min，19 名受试者，33 个物体，头戴相机 | 从头戴设备估计手和物体位姿 | 物体少 |

### 触觉

| 数据集 | 规模与传感器 | 适合 | 主要注意事项 |
|---|---|---|---|
| [Touch and Go](https://touch-and-go.github.io/)，2022 | 对约 3971 个物体的 1.39 万次触摸，GelSight 与视频 | 视触觉表示学习 | 由人触探；没有机器人动作 |
| [TVL](https://arxiv.org/abs/2402.13232)，2024 | 4.4 万个视觉-触觉对，带文本 | 触觉与语言对齐 | 90% 的标注来自 GPT-4V |

### 仿真套件

| 套件 | 内容 | 适合 | 主要注意事项 |
|---|---|---|---|
| [LIBERO](https://libero-project.github.io/main.html)，2023 | 130 个带语言标注的任务 | 快速比较 VLA | 已饱和：微调模型超过 95% |
| [CALVIN](https://arxiv.org/abs/2112.03227)，2021 | 34 个任务，约 24 h 自由玩耍数据 | 连续语言指令 | 单一桌面 |
| [RoboCasa](https://robocasa.ai/)，2024 与 2026 | RoboCasa365：365 个厨房任务，2500 个以上场景 | 场景与任务多样性 | 运行开销大 |
| [BEHAVIOR-1K](https://behavior.stanford.edu/)，2022 | 1000 项活动，50 个场景，9000 个以上物体 | 长时程家务 | 仿真器沉重；绝对得分低 |
| [ManiSkill3](https://www.maniskill.ai/)，2024 | 跨 12 个领域的 GPU 并行任务 | 带渲染的快速强化学习 | 没有单一的标准排行榜 |
| [SIMPLER](https://simpler-env.github.io/)，2024 | 真实 Google Robot 和 WidowX 平台的仿真复制 | 检验仿真能否预测真实排名 | 任务少 |

### 避免浪费数月的三个习惯

1. **训练前先回放。** 在仿真或机器人上回放记录的动作。错误的坐标系、夹爪符号和时间偏移几分钟内就会暴露。
2. **按场景或物体划分。** 随机按帧划分会抬高上述每张表中的结果。
3. **阅读每个组成部分的许可证。** 许可宽松的代码仓库常常包裹着非商业数据。这里有若干数据集禁止商业训练。
""",
    "01_must_read_papers": r"""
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
""",
    "02_major_labs_and_companies": r"""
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
""",
    "03_open_source_ecosystem": r"""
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
""",
    "04_conference_map": r"""
### 会议

日期来自 2026-12-29 打开的官方页面。“周期”给出通常的截稿月份和会议月份。

| 会议 | 侧重 | 周期与下一届 | 规模与录用率 |
|---|---|---|---|
| [CVPR](https://cvpr.thecvf.com/Conferences/2027/Dates) | 计算机视觉；如今列出具身视觉与物理 AI | 11 月到 6 月。2027：论文截止 2026 年 11 月 16 日；西雅图，6 月 20 日至 24 日 | 2026：16092 篇中录用 4089 篇，约 25% |
| [ICCV](https://iccv.thecvf.com/Conferences/2027/Dates) | 计算机视觉，奇数年 | 3 月到 10 月。2027：登记 3 月 4 日，论文 3 月 11 日；香港，10 月 3 日至 7 日 | 未核对 |
| [ECCV](https://eccv.ecva.net/) | 计算机视觉，偶数年 | 3 月到 9 月。2026 年在马尔默，9 月 8 日至 12 日；下一届为 2028 年 | 未核对 |
| [3DV](https://3dvconf.github.io/2027/) | 三维视觉，规模小，单一会场 | 8 月到次年春季。2027：塞萨洛尼基，4 月 6 日至 9 日 | 未核对 |
| [ICRA](https://2027.ieee-icra.org/) | 机器人学全领域 | 9 月到次年 5 月或 6 月。2027：论文已于 2026 年 9 月 16 日截止；首尔，5 月 24 日至 28 日 | 2026：投稿 5088 篇，录用率约 38%（录用率来自二手来源） |
| [IROS](https://2027.ieee-iros.org/) | 机器人学全领域，偏系统与应用 | 3 月到 9 月或 10 月。2027：佛罗伦萨，9 月 27 日至 10 月 1 日；论文截止日期尚未公布 | 2026：1900 篇以上投稿论文入选 |
| [RSS](https://roboticsconference.org/information/cfp/) | 机器人科学 | 2027：扩展摘要 2026 年 12 月 4 日，终稿 4 月 16 日；雅典，7 月 6 日至 11 日 | 规模小；页面未公布录用率 |
| [CoRL](https://www.corl.org/) | 机器人学习 | 5 月到 11 月。2026：奥斯汀，11 月 9 日至 12 日；该站点尚未公布 2027 年信息 | 2026：2094 篇中录用 687 篇，33%（投稿数来自组织者的社交媒体帖子） |
| [Humanoids](https://2026.ieee-humanoids.org/) | 人形机器人硬件、控制与交互 | 7 月到 11 月或 12 月。2026：圣克拉拉，12 月 6 日至 9 日；2027 年计划在欧洲、中东或非洲举办 | 2026：338 篇中录用 130 篇，38.5% |
| [NeurIPS](https://neurips.cc/Conferences/2026) | 机器学习 | 5 月到 12 月。2027 年页面尚未上线 | 2025：21575 篇中录用 5290 篇，24.5%；2026 年投稿 30709 篇 |
| [ICML](https://icml.cc/Conferences/2027/Dates) | 机器学习 | 1 月到 7 月或 8 月。2027：摘要 1 月 14 日，论文 1 月 22 日；里约热内卢，7 月 31 日至 8 月 6 日 | 2026：23918 篇中录用 6352 篇，26.6%（媒体报道） |
| [ICLR](https://iclr.cc/Conferences/2027/Dates) | 表示学习 | 9 月到次年 4 月或 5 月。2027：论文已于 2026 年 9 月 25 日截止；旧金山，4 月 26 日至 30 日 | 2026：19525 篇中录用 5357 篇，27% |

### 期刊

| 期刊 | 特点 | 时间 |
|---|---|---|
| [RA-L](https://www.ieee-ras.org/publications/ra-l/) | 短论文；录用后可在 ICRA、IROS 及其他 RAS 会议上报告 | 滚动投稿；六个月内给出最终决定 |
| [T-RO](https://www.ieee-ras.org/publications/t-ro/) | 长篇、完整的方法，带理论或充分实验 | 滚动投稿；可选会议报告 |
| [IJRR](https://journals.sagepub.com/home/ijr) | 长篇存档论文，以及 KITTI、EuRoC 等数据集论文 | 滚动投稿 |
| [Science Robotics](https://www.science.org/journal/scirobotics) | 具有广泛兴趣、演示有力的成果 | 滚动投稿，先由编辑筛选 |

### 审稿人期待什么

- **CVPR、ICCV、ECCV、3DV。** 清晰的技术思想、公开基准上的比较、消融。CVPR 审稿指南指出，未超过最佳数值本身不是拒稿理由。真实机器人实验有帮助，但很少是必需的。来自机器人领域的审稿人常因机器人论断缺乏闭环证据而给低分。
- **ICRA、IROS、RA-L。** 可运行的系统或在硬件上验证的方法、诚实的基线和视频。渐进但扎实的工作可以被接受。
- **RSS。** 关于机器人的科学论断，并由分析或决定性实验支持。2027 年采用新流程。作者先提交六页扩展摘要，受邀论文会收到一份书面的补充要求清单。征稿启事说明不会因负面实验结果而拒稿。
- **CoRL。** 学习加机器人核心问题。2026 年征稿启事鼓励真实机器人实验，或提供仿真结果可以迁移的有力证据，并要求包含局限性一节。缺乏机器人侧重的投稿将不经评审直接退回。
- **NeurIPS、ICML、ICLR。** 具有普遍性的学习见解、多个环境、多个随机种子和统计。接受仿真。纯机器人系统不太适合。
- **Humanoids（会议）。** 硬件细节、平衡与全身控制、人机交互。平台类论文能获得良好曝光。
- **T-RO、IJRR。** 完整性：证明或大量试验、与多种方法比较、长期测试。
- **Science Robotics。** 此前未展示过的能力，并有非专业读者也能理解的定量证据。

### 规划一年

各截止日期构成一条链：9 月的 ICRA 和 ICLR，11 月的 CVPR，12 月的 RSS，1 月的 ICML，3 月的 IROS 和 ICCV，5 月的 NeurIPS 和 CoRL，8 月的 3DV。由此有两点实际推论：

1. **从机器人时间倒推。** 包含数百次试验和两个基线的真实机器人研究需要数周不间断的硬件使用时间。先确定这段时间，再选择会议。
2. **准备第二个去处。** ICRA 拒稿在 1 月底通知，赶得上 IROS。CVPR 拒稿在 2 月底通知，赶得上 ICCV。CoRL 拒稿大约在 ICRA 截稿前后通知。这些会议都不允许同一篇论文同时在别处评审。

RA-L 适合在两个截止日期之间完成的项目，因为它全年接收投稿，并且仍提供会议报告机会。

### 不到场也能跟进

CVPR 和 ICCV 的论文可在 CVF 网站免费获取，CoRL 和 ICML 的论文在 Proceedings of Machine Learning Research，ICLR 在 OpenReview（附审稿意见），RSS 在其论文集网站。阅读十篇录用和十篇拒稿的 ICLR 论文的审稿意见，是了解审稿人如何论证的最快方法。

### 仍有争议

投稿量增长过快，录用结果带有噪声。NeurIPS 投稿一年增长 42%，CoRL 接近增至三倍。预印本、代码和视频如今在评审之前就传播成果。就职业发展而言，在机器人领域，少数完整、可复现的论文比一长串论文更有分量。对投资者而言，录用只说明某一论断由几位志愿者检查过，这弱于独立复现。
""",
}
