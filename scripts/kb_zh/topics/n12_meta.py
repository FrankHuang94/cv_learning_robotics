"""12_meta 专题内容的简体中文译文。"""

NOTES = {
    "00_research_glossary": r"""
术语按领域分组，组内按英文字母顺序排列。每个条目给出该词在本数据库中的含义，并在常被误用时指出易错点。

### 几何与标定

- **基线（Baseline，立体视觉）。** 立体相机对中两个相机中心之间的距离。深度误差随距离的平方增长，并随基线增大而减小。*易错点*：在实验中，“baseline”指对比方法；两者同时出现时，请写明“立体基线”。
- **光束法平差（Bundle adjustment）。** 联合优化相机位姿与三维点，使重投影误差最小。*易错点*：残差低并不能证明度量尺度正确，因为单目解在任何尺度下拟合得同样好。
- **坐标系（Coordinate frame）。** 数值所参照的一个原点和三条轴，例如相机、工具或机器人基座坐标系。*易错点*：大多数集成缺陷都是把正确的数值放进了错误的坐标系，因此应把坐标系写进变量名。
- **视差（Disparity）。** 同一点在校正后的左右图像之间的水平像素偏移。深度等于焦距乘以基线再除以视差。
- **外参（Extrinsics）。** 两个传感器之间，或传感器与机器人之间的刚体变换。*易错点*：必须说明方向（相机到基座，还是基座到相机）。
- **手眼标定（Hand-eye calibration）。** 让机器人以多个位姿观察固定目标，从中估计相机与机器人之间的变换。*易错点*：如果所有旋转共用一条轴，沿该轴的平移就无法确定。
- **齐次变换（Homogeneous transform）。** 同时保存旋转与平移的 4×4 矩阵，使坐标系的串联变成矩阵乘法。
- **内参（Intrinsics）。** 单个相机的焦距、主点和镜头畸变。*易错点*：它们会随分辨率、裁剪、变焦和重新对焦而改变。
- **位姿（Pose）。** 位置与姿态的合称，刚体有六个自由度。*易错点*：“human pose”通常指关节位置，是另一种量。
- **重投影误差（Reprojection error）。** 检测到的点与其估计三维位置的投影之间的像素距离。*易错点*：标定图像上的亚像素数值几乎不能说明工作空间其他位置的精度。应在留出位姿上以毫米为单位检验。
- **卷帘快门（Rolling shutter）。** 图像各行依次曝光。因此运动中的相机看到的是弯曲的场景，这会使假设单一曝光时刻的位姿估计产生偏差。
- **SE(3) 与 SO(3)（SE(3) and SO(3)）。** 刚体运动群与旋转群。*易错点*：对旋转矩阵或欧拉角做加法或求平均会离开该群；应在流形上求平均。
- **时间偏移（Time offset）。** 两个传感器的时钟或曝光时刻之间的延迟。在 1 rad/s 的旋转下，10 ms 的偏移看起来就像 0.6 度的姿态误差。

相关笔记：[几何与坐标系](../02_robot_perception_foundations/01_geometry_and_coordinate_frames.md)、[相机模型与标定](../02_robot_perception_foundations/02_camera_models_calibration.md)。

### 状态估计与建图

- **绝对轨迹误差（Absolute trajectory error, ATE）。** 将估计轨迹与真实轨迹对齐后的位置均方根误差。*易错点*：要说明所用的对齐方式。单目结果在对齐时使用自由的尺度因子，不能与立体结果直接比较。
- **一致性（Consistency）。** 当估计器的协方差与其实际误差相符时，称其一致。常用检验是归一化估计误差平方（NEES），其均值应等于状态维数。
- **数据关联（Data association）。** 判定哪个测量属于哪个路标、物体或轨迹。*易错点*：一个错误匹配造成的损害可能超过许多带噪声的匹配，因此需要鲁棒损失或门限。
- **退化（Degeneracy）。** 传感器无法约束某个方向的情形，例如 LiDAR 处在光滑的长走廊中。
- **漂移（Drift）。** 仅测量相对运动时，随距离或时间累积的误差，通常以行驶距离的百分比给出。
- **因子图（Factor graph）。** 节点是未知状态、边是测量的图。求解它可得到最可能的状态；大多数现代 SLAM 后端采用这种形式。
- **回环检测（Loop closure）。** 识别曾经到过的地点，并加入该约束以消除漂移。*易错点*：一次错误的回环可能使整张地图弯曲。
- **地图坐标系与里程计坐标系（Map frame and odometry frame）。** 按 ROS 约定，地图坐标系长期准确但可能跳变，里程计坐标系平滑但会漂移。*易错点*：在地图坐标系中运行局部控制器会引起抖动。
- **可观性（Observability）。** 状态究竟能否从现有测量中恢复。只有一个相机而没有其他传感器时，度量尺度不可观。
- **占据栅格（Occupancy grid）。** 由单元格组成的地图，每个单元格带有被占据的概率。*易错点*：“未知”与“自由”不同；把两者合并的规划器会撞上未见过的障碍物。
- **里程计（Odometry）。** 由车轮、图像、LiDAR 或惯性数据估计的相对运动，没有全局参照。
- **相对位姿误差（Relative pose error, RPE）。** 在固定距离或时间间隔上的轨迹误差。它衡量漂移，而 ATE 衡量全局精度。
- **SLAM（Simultaneous localization and mapping）。** 即时定位与建图：同时估计机器人位姿和地图，通常带有回环检测。*易错点*：没有回环检测或地图重用的系统属于里程计。
- **TSDF 与 ESDF（TSDF and ESDF）。** 存储到最近表面的有符号距离的体素网格。截断场（TSDF）把深度图像融合成表面。欧氏场（ESDF）给出用于碰撞检查的真实距离。*易错点*：离开表面后，TSDF 的数值不是有效的间隙。
- **视觉惯性里程计（Visual-inertial odometry, VIO）。** 由相机和惯性单元得到的里程计。平台加速度足够大时，加速度计使度量尺度变得可观。

相关笔记：[状态估计与不确定性](../02_robot_perception_foundations/05_state_estimation_and_uncertainty.md)、[SfM、SLAM 与视觉里程计](../04_3d_and_spatial_understanding/02_sfm_slam_and_visual_odometry.md)。

### 识别与接地

- **物体 6D 位姿（6D object pose）。** 已知物体相对于相机的旋转与平移。*易错点*：对称物体有多个同样正确的位姿，因此误差指标必须考虑对称性。
- **可供性（Affordance）。** 物体或地点允许特定机器人执行的动作，例如“此处可抓取”或“可拉开”。*易错点*：它取决于夹爪和可达范围，因此为人手制作的标签对机器人可能不成立。
- **平均精度（Average precision, AP）。** 精确率-召回率曲线下的面积，对类别取平均；按 COCO 惯例，还对 0.50 到 0.95 的重叠阈值取平均。
- **接地（Grounding）。** 把词语与感知到的场景中某个具体区域、物体或位置联系起来。*易错点*：在图像中正确接地之后，仍需求出度量的三维位置。
- **实例分割与语义分割（Instance and semantic segmentation）。** 语义分割为每个像素给出类别。实例分割还会区分单个物体，而这是抓取所需要的。
- **开放词汇（Open-vocabulary）。** 类别集合在测试时以文本给出。*易错点*：这并不意味着模型会说“都不是”。许多模型在物体不存在时也会返回最佳匹配。
- **开放世界（Open-world）。** 训练集之外的物体和情形会出现，系统必须能够察觉。
- **场景图（Scene graph）。** 以物体为节点，以“在……上”或“在……内”等关系为边。*易错点*：一旦有东西移动，这些关系就会过时。
- **跟踪（Tracking）。** 随时间保持目标的身份或位姿。*易错点*：每帧重新检测会丢失身份，即使每个框都正确。

相关笔记：[6D 位姿](../03_core_robotics_cv_problems/02_pose_estimation_and_6d_pose.md)、[可供性检测](../03_core_robotics_cv_problems/03_affordance_detection.md)、[开放词汇机器人感知](../05_multimodal_perception/04_open_vocabulary_robot_perception.md)。

### 操作与接触

- **导纳控制（Admittance control）。** 控制器测量力并给出运动指令。它适合装有力传感器的高刚度位置控制机械臂。
- **对踵抓取（Antipodal grasp）。** 两指抓取中，两接触点的连线位于两个摩擦锥之内，因此夹紧即可握住物体。
- **间隙（Clearance）。** 配合零件之间的空隙。它决定插入所要求的精度。
- **柔顺性（Compliance）。** 在受力时让位的能力，可由弹簧、软指或控制实现。它吸收视觉无法消除的位置误差。
- **力封闭（Force closure）。** 接触能够抵抗任意方向的外部力旋量。*易错点*：它假设摩擦已知且夹持力足够。
- **阻抗控制（Impedance control）。** 控制器测量运动并给出力指令，使机械臂表现得像弹簧和阻尼器。*易错点*：它与导纳控制互为对应，两个名称常被弄反。
- **行走操作（Loco-manipulation）。** 行走或平衡参与到任务之中的操作。
- **非抓取式操作（Non-prehensile manipulation）。** 不抓取物体而使其移动，例如推、倾斜或滑动。
- **滑移（Slip）。** 接触处的相对运动。从剪切或振动中及早发现滑移，就能在物体掉落前加大夹持力。
- **工具中心点（Tool center point, TCP）。** 末端执行器上被指令控制位姿的参考点。*易错点*：更换手指后不更新它，会使每次抓取都发生偏移。
- **视觉伺服（Visual servoing）。** 直接以图像误差或位姿误差闭合控制回路。基于图像的伺服比基于位置的伺服更能容忍标定误差。
- **视触觉感知（Visuotactile sensing）。** 把相机图像与触觉结合起来。*易错点*：它也用来称呼内含相机的触觉传感器，例如 GelSight，因此要说明所指。
- **力旋量（Wrench）。** 作用于一点的三个力和三个力矩。*易错点*：数值随参考点改变。

相关笔记：[抓取感知](../03_core_robotics_cv_problems/04_grasp_perception.md)、[视触觉学习](../05_multimodal_perception/02_visuotactile_learning.md)、[闭环机器人视觉](../08_manipulation_navigation_and_control/07_closed_loop_robot_vision.md)。

### 策略学习

- **动作分块（Action chunking）。** 策略预测一段未来动作，并在再次观察之前执行其中一部分或全部。分块越长，运动越平滑，反应越慢。*易错点*：预测长度和执行长度要分别报告。
- **动作空间（Action space）。** 策略输出的内容，例如关节位置、末端执行器运动或力矩，以及所用的坐标系。*易错点*：它改变时结果也会改变，因此比较时必须一致。
- **动作词元化（Action tokenization）。** 通过分箱或压缩，把连续动作转换为供自回归模型使用的离散符号。
- **行为克隆（Behavior cloning, BC）。** 从示范中的观测到动作的监督学习。
- **闭环与开环（Closed-loop and open-loop）。** 闭环执行中，新观测会修正运动。*易错点*：“开环评估”往往指与记录动作之间的误差，它对真实成功率的预测力很差。
- **协变量偏移（Covariate shift）。** 策略自身的小误差把它带到示范从未覆盖的状态，在那里误差会增大。
- **跨具身（Cross-embodiment）。** 在身体不同的机器人之间训练或迁移。*易错点*：要说明目标机器人是否出现在训练数据中。
- **DAgger（Dataset Aggregation）。** 一种算法：运行当前策略，请专家为其到达的状态给出正确动作，再用合并后的数据重新训练。
- **扩散策略（Diffusion policy）。** 以观测为条件、通过逐步去除噪声来生成动作序列的策略。首字母大写时，指 Chi 等人 2023 年的方法。
- **具身形态（Embodiment）。** 机器人的身体：关节、手、传感器及其安装位置和控制接口。
- **流匹配（Flow matching）。** 训练网络预测把噪声带到数据的速度场。基于它的策略在运行时只需很少的积分步数。
- **策略（Policy）。** 从观测（可能还包括记忆和目标）到动作的映射。
- **本体感觉（Proprioception）。** 对机器人自身关节、力和运动的感知。*易错点*：策略可能从关节状态中记住轨迹而忽略相机；可通过移动物体来检验。
- **滚动时域（Receding horizon）。** 规划或预测若干步，执行前几步，然后用新观测重复。
- **系统 1 与系统 2（System 1 and System 2）。** 快速运动策略与慢速推理模型协同工作。*易错点*：这两个标签是来自心理学的比喻。应报告实际频率。
- **时间集成（Temporal ensembling）。** 对不同时刻做出的重叠动作预测取平均。*易错点*：对两个有效但不同的动作取平均，可能得到无效动作。
- **视觉-语言-动作模型（Vision-language-action model, VLA）。** 建立在预训练视觉语言模型之上、输出机器人动作的策略。*易错点*：该词也被用来指任何语言条件策略，因此要写明主干和训练数据。

相关笔记：[扩散策略与动作生成](../06_vla_and_embodied_foundation_models/06_diffusion_policy_and_action_generation.md)、[VLA 模型架构](../06_vla_and_embodied_foundation_models/01_vla_model_architectures.md)。

### 世界模型

- **动作条件（Action-conditioned）。** 预测取决于所采取的动作。*易错点*：没有动作输入的视频模型无法比较两个候选动作。
- **复合误差（Compounding error）。** 把预测作为输入反馈时，单步的小误差会不断增大。应报告误差随预测时域的变化。
- **逆动力学模型（Inverse dynamics model）。** 推断两次观测之间动作的网络。它可以为视频添加近似的动作标签。
- **潜在动力学（Latent dynamics）。** 在学习得到的紧凑空间中做预测，以代替像素。
- **模型利用（Model exploitation）。** 优化器找到的动作看起来很好，只是因为模型在那里出错了。
- **模型预测控制（Model predictive control, MPC）。** 反复通过模型优化一小段动作序列，并执行其最前面的部分。
- **世界动作模型（World action model）。** 联合预测未来观测与动作的模型。该词在 2026 年随 DreamZero 等系统而流行。
- **世界模型（World model）。** 预测观测或状态如何变化的模型，通常以动作为条件。*易错点*：该词涵盖视频生成器、潜在预测器、仿真器，甚至三维地图。应说明预测目标、时域和动作输入。

相关笔记：[面向机器人的世界模型](../06_vla_and_embodied_foundation_models/05_world_models_for_robotics.md)、[世界模型与 VLA 之争](../10_frontier_2024_2026/05_world_model_vs_vla.md)。

### 数据与评估

- **自主（Autonomous）。** 试验期间没有任何影响机器人的人工输入。*易错点*：远程协助、重置和重启常常没有写进描述。
- **置信区间（Confidence interval）。** 例如在 95% 的重复实验中会包含真实成功率的范围。20 次试验成功 18 次时，Wilson 区间为 70-97%。
- **联合训练（Co-training）。** 用选定的混合权重，在仿真与真实数据等多个数据源上同时训练一个模型。
- **示范（Demonstration）。** 一次任务的示例记录，通常通过遥操作、手持夹爪或人类视频获得。*易错点*：除小时数外，还应给出任务、场景和操作员的数量。
- **分布偏移（Distribution shift）。** 测试条件不同于训练条件。要指明不同的因素。
- **域随机化（Domain randomization）。** 在仿真中改变纹理、光照、质量或摩擦，使现实看起来只是又一种变化。
- **泛化（Generalization）。** 在训练中未出现的条件下的性能。*易错点*：不说明轴向（例如新物体、新场景、新任务或新机器人），这个词就没有内容。
- **人工干预（Intervention）。** 改变自主运行结果的人为动作。应报告每小时或每项任务的干预次数。
- **数据泄漏（Leakage）。** 测试集的信息进入训练，例如同一片段的相邻帧同时出现在两个划分中。
- **执行轨迹（Rollout）。** 策略在仿真、现实或世界模型中的一次执行。
- **仿真到现实差距（Sim-to-real gap）。** 从仿真转到机器人时的性能损失。它由外观、动力学、感知和时序几部分组成。
- **SPL（Success weighted by path length）。** 按路径长度加权的成功率：每次成功计为最短路径长度除以最短路径与实际路径中较长者。*易错点*：它忽略时间和碰撞。
- **成功率（Success rate）。** 成功次数除以全部试验次数。*易错点*：缺少试验次数、成功判定规则和重置流程时，它几乎没有意义。
- **零样本（Zero-shot）。** 在没有任何来自目标任务或场景的训练数据的情况下测试。*易错点*：提示、在目标场景上标定，或预训练中含有相似任务，都可能削弱这一主张。

相关笔记：[评估与基准](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md)、[仿真到现实与域随机化](../07_data_simulation_and_training/05_sim2real_and_domain_randomization.md)。

### 硬件与部署

- **精度与重复性（Accuracy and repeatability）。** 重复性是返回同一示教位姿时的离散程度。精度是绝对坐标下到指令位姿的距离。*易错点*：数据手册通常给出重复性，而视觉引导的运动取决于精度。
- **控制频率（Control frequency）。** 指令更新的频率。*易错点*：策略频率、插值频率和电机回路频率可相差 100 倍。应逐一报告。
- **末端执行器（End effector）。** 机械臂末端的装置：夹爪、吸盘或手。
- **端到端延迟（End-to-end latency）。** 从光到达传感器到产生相应运动的时间。*易错点*：模型推理时间只是其中一部分。
- **抖动（Jitter）。** 延迟在各周期之间的变化。控制回路受抖动的影响往往大于受恒定延迟的影响。
- **负载（Payload）。** 机器人在额定性能内能够承载的重量。*易错点*：夹爪和相机也计入其中，且负载随伸展距离下降。
- **实时（Real time）。** 结果总在截止时间之前到达。*易错点*：“平均每秒 30 帧”没有说明最坏情况。
- **RGB-D 相机（RGB-D camera）。** 输出与同一视角对齐的彩色和深度的相机，原理为立体视觉、结构光或飞行时间。
- **安全额定（Safety-rated）。** 按照安全标准设计并认证达到规定可靠性等级的功能。*易错点*：仅凭高准确率并不能使人员检测器达到安全额定。
- **遥操作（Teleoperation）。** 人远程控制机器人，用于采集数据或作为后备手段。*易错点*：视频应说明是否使用了遥操作。
- **吞吐量（Throughput）。** 单位时间内完成的任务数，并计入失败和重试所耗的时间。*易错点*：它与延迟是两回事；流水线处理会提高吞吐量，也可能增加延迟。

相关笔记：[传感器套件](../09_robot_platforms_and_hardware/04_sensor_suites.md)、[算力、延迟与部署](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md)、[实时性约束](../02_robot_perception_foundations/07_real_time_constraints.md)。
""",
    "01_reading_path_for_phd_student": r"""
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
""",
    "02_how_to_update_this_database": r"""
`robotics-cv-knowledge-base/` 和 `Chinese translation/` 下的每个文件都是生成的。直接在这两个目录中所做的修改会在下次构建时丢失。请编辑 `scripts/` 中的 Python 源文件，然后重新构建两个版本。构建器只使用标准库，因此任何较新的 Python 3 都可以运行。

### 各类内容存放在哪里

| 内容 | 英文源 | 中文源 |
|---|---|---|
| 笔记清单及其顺序 | `build_kb.py` 中的 `STRUCTURE` | `kb_zh/titles.py` |
| 目录内共用的文字：重要性、核心段落、形式化问题 | `build_kb.py` 中的 `DOMAIN` 和 `DOMAIN_FORMALISM` | `kb_zh/domain.py`、`kb_zh/formalism.py` |
| 专题讲解正文及其阅读清单 | `kb_topics/n<directory>.py`（`NOTES`、`READING`） | `kb_zh/topics/n<directory>.py`（`NOTES`） |
| 带日期的进展及其来源 | `kb_recent.py` 中的 `RECENT_UPDATES` 和 `RECENT_SOURCES` | `kb_zh/recent_a.py` 至 `recent_d.py` |
| 部分笔记的附加分析 | `build_kb.py` 中的 `SPECIAL` 和 `VLA_DEEP_DIVES` | `kb_zh/special_a.py` 至 `special_c.py`、`kb_zh/vla_deep_dives_a.py` 和 `_b.py` |
| 系统表与数据集表中的行 | `build_kb.py` 中的 `DOMAIN`、`TOPIC_SYSTEMS`、`TOPIC_DATASETS` | `kb_zh/phrases.py` |
| 所有笔记共用的措辞 | `build_kb.py` 中的 `note()` 和 `research_depth()` | `kb_zh/templates.py` |
| README 与索引页 | `build_kb.py` 中的 `make_readme()` 和 `make_index()` | `kb_zh/pages.py` |

根目录的 `README.md` 由人工编写。阅读链接由两个版本共用，因此无需翻译。

### 键的规则

- `NOTES` 和 `READING` 只使用 slug，例如 `03_major_debates`，因为目录由文件名提供。
- `RECENT_UPDATES` 和 `RECENT_SOURCES` 使用 `directory/slug`。
- `SPECIAL` 使用不带目录的 slug。`00_overview` 这个 slug 存在于多个目录，因此以它为键的条目会出现在所有这些目录中。
- `TOPIC_SYSTEMS` 和 `TOPIC_DATASETS` 会匹配任何包含该键的 slug。因此键 `pose` 会作用于所有含有该字符串的 slug。请检查新键会落在哪些笔记上。

### 添加或修改内容

1. 选对位置。两年后仍然成立的事实放入专题正文。带日期的事件连同来源放入 `kb_recent.py`。
2. 编辑英文源并添加来源链接。
3. 把 `build_kb.py` 中的 `UPDATED` 设为核对来源的日期。
4. 按照 `scripts/kb_zh/GLOSSARY.md` 中的术语表，编辑对应的中文条目。
5. 构建并审计：

```bash
python3 scripts/build_kb.py      # writes the English edition
python3 scripts/build_kb_zh.py   # writes the Chinese edition
python3 scripts/check_kb.py      # audits both; add --urls to test external links
```

如果缺少某个已译条目或表格短语，中文构建器会停止。审计脚本做得更多。它比较两种语言之间的标题、表格行、列表项、链接和公式，并报告失效的内部链接、列数不齐的表格、没有来源的进展、没有专题正文的笔记，以及比源文件旧的页面。发现问题时它以错误码退出，因此可以在每次提交之前运行。它无法判断一项主张是否属实，也无法判断翻译是否出色。

要添加一篇笔记，请把它的 slug 放入 `STRUCTURE`，在 `kb_zh/titles.py` 中添加标题，并用两种语言编写专题正文。新目录还需要 `DOMAIN` 和 `DOMAIN_FORMALISM` 条目及其译文。

### 构建器所依赖的书写规则

- 行内公式写在“反斜杠加圆括号”定界符之间，独立公式写在“反斜杠加方括号”定界符之间并单独成行。构建器会把两者转换为 GitHub 能够渲染的形式。含有竖线的公式不要放进表格。
- 使用三级及以下标题，因为二级标题由模板提供。
- 不要连续输入两个小于号。中文构建器把它们用作占位符。
- 用相对路径链接到其他笔记，例如 `../12_meta/00_research_glossary.md`。
- 当近期进展所覆盖的时间段改变时，请修改 `build_kb.py` 的 `recent_updates()` 以及 `kb_zh/recent.py` 中的章节标题。

### 证据标签

| 措辞 | 含义 | 最低来源要求 |
|---|---|---|
| 不加限定直接陈述 | 论文中的实测结果，或任何人都能核对的事实 | 论文、数据集页面、标准或监管备案文件 |
| “预印本” | 尚未经过同行评审 | arXiv 页面 |
| “公司自报” | 数字来自销售方或开发方 | 公司页面，并注明日期 |
| “据报道” | 仅通过二手报道得知 | 注明媒体名称，待一手来源替换 |
| “未经证实” | 没有找到足够的来源 | 仅当读者会在别处遇到该说法时才保留 |

[领域现状](../10_frontier_2024_2026/00_state_of_the_field.md)中的 A 至 D 等级评定的是一项能力如何被测试。这里的标签评定的是一句话来自哪里。一项主张可能两者都需要。

### 单个条目的检查清单

- 打开一手来源。在该页面上核对标题、日期、发表去处和每一个数字。
- 记录任务、机器人、传感器、试验次数、成功判定规则，以及是否有人工干预。
- 说明留出了什么：物体、场景、任务还是机器人。
- 补充一条作者声明的局限，或协议所隐含的局限。
- 寻找与该主张相矛盾的结果并附上链接。
- 更新因该条目而过时的笔记；如果出现新术语，还要更新[研究术语表](00_research_glossary.md)。

### 更新节奏

- **每月：** 为 VLA、世界模型和产业类笔记浏览 arXiv 与公司发布。只添加会改变结论的结果。
- **ICRA、RSS、CVPR、IROS 和 CoRL 之后：** 用发表去处替换预印本标签，并更新数据集与论文类笔记。
- **每季度：** 重新核对每个标为“据报道”或“未经证实”的条目，并带 `--urls` 运行审计。
- **每年：** 冻结当年的前沿笔记，开始下一年的笔记，并复查成熟度表和[研究问题清单](03_research_questions_backlog.md)。

当证据推翻某一陈述时，请更正专题正文，并在近期进展中保留一行带日期的说明，写明改了什么以及为什么。
""",
    "03_research_questions_backlog": r"""
每个问题都给出一个最小实验，以及应当让你改变看法的结果。阈值只是建议；请在采集数据之前确定自己的阈值。“百分点”指成功率的百分点。

规模：**S** 指一个人最多一个月，使用公开数据、仿真或已记录的试验。**M** 指两到四个月，使用一台机器人和几块 GPU。**L** 指六个月以上，使用多台机器人、多个站点或大规模算力。

### 标定与几何

- **G1（S）。基于图像的策略需要外参标定吗？** *实验*：测试时把外部相机旋转 0、1、2、5、10 度，对一个 RGB 策略和一个使用更新后外参的点云策略各做 50 次试验。*改变看法*：如果 RGB 策略在 5 度时损失不到 5 个百分点，说明标定的重要性低于本数据库的主张。[Zhu 等人](https://arxiv.org/abs/2402.02500)在仿真中观察到 5 度时就有损失。
- **G2（S）。没有标定板能否维持标定？** *实验*：在一个月内随机地把固定相机拨动 0.5-2 度，仅用机械臂运动来修正，并每周用标定板核对。*改变看法*：如果留出误差始终低于 2 mm，就取消定期标定。
- **G3（M）。前馈式重建能否取代抓取用的深度相机？** *实验*：给同一个抓取规划器分别输入传感器深度、学习式立体深度，以及用已知机械臂几何恢复尺度的 [VGGT](https://arxiv.org/abs/2503.11651)；各抓取 200 次，其中四分之一为透明物体。*改变看法*：如果 VGGT 在不透明物体上差距在 3 个百分点以内，并在透明物体上领先，深度相机就是可选的。
- **G4（S）。预测的深度不确定性对拒绝抓取有用吗？** *实验*：按接触点处的不确定性对已记录的抓取排序，并绘制失败率随保留比例变化的曲线。*改变看法*：如果拒绝最差的 20% 只能消除不到 30% 的失败，这种不确定性就与决策无关。

背景：[相机模型与标定](../02_robot_perception_foundations/02_camera_models_calibration.md)。

### 建图与记忆

- **M1（M）。在有人居住的家中，物体地图多快会过时？** *实验*：连续 30 天每天扫描三个家庭，并拟合每类物体的半衰期。*改变看法*：如果小物体原地不动的时间中位数达到两周，定期重建就已足够，概率化记忆没有必要。
- **M2（S）。在物体搜索上，显式场景图是否优于长上下文视频模型？** *实验*：在相同的巡览录像上做 100 次查询，回答延迟相同，用 SPL 计分。*改变看法*：如果视频模型与场景图持平，对这项任务而言构建场景图就是额外开销。
- **M3（S）。学习式地点描述子能否减少重复结构建筑中的错误回环？** *实验*：在走廊和仓库中，以相同召回率和相同的几何校验，与词袋基线比较。*改变看法*：如果每公里错误回环没有减半，就应把精力投入几何校验。
- **M4（M）。高斯泼溅地图能否支持碰撞检查？** *实验*：用泼溅地图、TSDF 和激光扫描分别检验 1,000 条规划好的机械臂运动。*改变看法*：如果在相同算力下泼溅地图漏检的碰撞不多于 TSDF，一张地图就能同时服务于渲染与规划。

背景：[场景记忆](../05_multimodal_perception/05_documentation_of_scene_memory.md)。

### 识别与接地

- **R1（S）。开放词汇检测器能否说出物体不存在？** *实验*：查询 200 个场景，其中一半没有该物体，并在另外的场景上调好同一个阈值。*改变看法*：如果在 90% 召回率下误接受率低于 5%，就不需要单独的验证步骤。
- **R2（S）。哪种离线指标能预测抓取成功？** *实验*：对 500 次已记录的抓取，计算成功与掩码 IoU、边界误差、接触点深度误差和位姿误差的相关性。*改变看法*：如果掩码 IoU 的预测效果最好，那么普通分割基准终究是好的代理指标。
- **R3（M）。VLM 选择的是功能性抓取，还是仅仅看得见的抓取？** *实验*：15 件工具，每件配一条使用指令和一条递交指令，并与几何规划器和带部件标注的理想参照比较。*改变看法*：如果 VLM 与理想参照的差距在 5 个百分点以内，部件级可供性训练就是多余的。

背景：[开放词汇机器人感知](../05_multimodal_perception/04_open_vocabulary_robot_perception.md)。

### 接触与触觉

- **T1（M）。间隙小到多少时触觉开始起作用？** *实验*：用柔顺机械臂在 2、1、0.5、0.2 mm 间隙下做插入，分别带触觉和不带触觉，每种组合 100 次试验。*改变看法*：如果两条曲线一直到 0.2 mm 都重合，柔顺性就已足够。
- **T2（S）。已发表的视触觉策略真的使用触觉吗？** *实验*：给已发布的检查点输入来自另一次试验的触觉记录。*改变看法*：如果其中大多数的成功率保持不变，所报告的收益就来自别处，例如额外的参数。
- **T3（M）。触觉策略能否经受更换传感器？** *实验*：在一个传感器个体上训练，在另外五个上测试，并在 5,000 次接触之后重新测试。*改变看法*：如果损失不到 5 个百分点，个体差异就不妨碍共享触觉数据集。

背景：[视触觉学习](../05_multimodal_perception/02_visuotactile_learning.md)。

### 策略与动作生成

- **P1（S）。生成式动作头是否需要多模态数据才能胜出？** *实验*：构造一个分别有一、二、四个同样有效解的任务，在同一主干上比较回归、两步和流匹配动作头。*改变看法*：如果回归在四个解时仍不落后，就只按延迟来选择动作头。参见 [Pan 等人](https://arxiv.org/abs/2512.01809)。
- **P2（S）。是否存在一个通用的良好分块长度？** *实验*：在加入延迟并于运动途中推动物体的同时，把执行长度从 0.1 s 扫到 1 s。*改变看法*：如果某个设置处处与最佳值相差不超过 3 个百分点，自适应分块就不值得开发。
- **P3（M）。VLA 遵循的是指令还是场景？** *实验*：在视野中放置两个合理目标，要求取较不常见的那个，再用错误指令重复。*改变看法*：如果使用错误指令时对常见目标的成功率不变，说明语言输入被忽略。
- **P4（M）。恢复示范以多少为宜？** *实验*：固定操作员工时，把恢复数据的占比设为 0、10、25、50%；在人为诱发滑移之后计算成功率。*改变看法*：如果任何占比都没有帮助，就改用自主运行期间的纠正。
- **P5（L）。跨具身收益来自动作还是图像？** *实验*：与其他机器人的数据联合训练，一次带其动作，一次把动作屏蔽。*改变看法*：如果两者帮助相同，就应投资于场景多样性，而不是机器人多样性。

背景：[扩散策略与动作生成](../06_vla_and_embodied_foundation_models/06_diffusion_policy_and_action_generation.md)。

### 世界模型

- **W1（M）。视频世界模型能预测失败吗？** *实验*：以 300 个偏差 1-3 cm 而失手的真实记录动作为条件，并对预测结果做盲评。*改变看法*：如果真实失败中被显示为成功的不到 10%，想象推演就可以用来筛选动作。
- **W2（M）。想象推演能否为强策略排名？** *实验*：对八个真实成功率高于 70% 的策略，分别在模型中和机器人上排名。*改变看法*：如果秩相关高于 0.8，就用模型来做选择；低于 0.5，则只用于调试。
- **W3（M）。“先生成视频再做逆动力学”的控制受限于什么：视频还是逆模型？** *实验*：用真实记录的未来替换生成的未来。*改变看法*：如果成功率提高不到 10 个百分点，就先改进逆模型。

背景：[面向机器人的世界模型](../06_vla_and_embodied_foundation_models/05_world_models_for_robotics.md)。

### 数据与仿真

- **D1（M）。仿真数据与真实数据之间的兑换率是多少？** *实验*：针对一项刚性任务和一项可变形任务，找出与 50、100、200 条真实示范效果相当的仿真示范数量。*改变看法*：如果两项任务的兑换率相近，仿真柔软接触的障碍就比设想的小。
- **D2（S）。一个新场景是否比一个新物体更有价值？** *实验*：取同时包含两种因素的已记录数据，用规模相同、只改变其中一种因素的子集训练。*改变看法*：如果两者相当，就采集更便宜的那种。参见 [Lin 等人](https://arxiv.org/abs/2410.18647)。
- **D3（L）。当接触力很重要时，人类视频有帮助吗？** *实验*：向固定的机器人数据集加入 0、10、50、200 小时第一人称视频，除拾取放置外还测试擦拭和插入。*改变看法*：如果接触任务的收益与拾取放置一样多，缺少力数据就不是限制因素。
- **D4（S）。基准上的成功有多少是靠记忆？** *实验*：在一个已饱和的仿真基准上，把物体位置移到训练范围之外，并改写指令。*改变看法*：如果顶尖策略损失不到 10 个百分点，饱和就反映了真实能力。

背景：[机器人数据瓶颈](../07_data_simulation_and_training/01_robot_data_bottleneck.md)。

### 评估与部署

- **E1（S）。有多少已发表的比较经得起置信区间的检验？** *实验*：对 100 篇报告了试验次数的近期论文，重新计算其主要主张的区间。*改变看法*：如果超过 70% 仍然显著，小样本就不是主要问题。
- **E2（M）。同一检查点在另一个实验室中表现相同吗？** *实验*：在三套使用相同物体的 [DROID](https://droid-dataset.github.io/) 装置上运行同一个策略，每套 100 次试验。*改变看法*：如果站点之间的差异小于策略之间的差异，单站点结果就可以信任。
- **E3（M）。机器人能提前多久判断自己即将失败？** *实验*：在策略特征上训练一个检测器，并在每小时一次误报的条件下测量预警时间。*改变看法*：如果预警时间中位数超过 2 s，请求帮助就是一种可行的安全层。
- **E4（M）。一周之内失败率是否恒定？** *实验*：每天八小时，连续五天，按原因记录每次人工干预。*改变看法*：如果每小时的失败率保持在其区间之内，短时测试就能外推到长时间运行。
- **E5（S）。VLM 能否取代人来判定成功？** *实验*：对 1,000 段视频做盲标，其中三分之一是差一点就成功的案例。*改变看法*：如果在这类案例上的一致程度与两个人之间的一致程度相当，自动评分就可以放心使用。
- **E6（S）。抖动是否比恒定延迟危害更大？** *实验*：先给策略施加恒定的 80 ms 延迟，再施加均值相同的可变延迟。*改变看法*：如果成功率相同，就先降低平均延迟。

背景：[评估与基准](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md)、[算力、延迟与部署](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md)。

### 如何选择

从一个 S 级问题开始，它的答案应当会改变你接下来要构建的东西。在第一次试验之前做功效计算：区分 60% 与 80% 每组约需 80 次试验，区分 80% 与 90% 约需 200 次。写下阈值、排除规则和负责评分的人。无论结果如何都要报告，并把它加到本页。
""",
}
