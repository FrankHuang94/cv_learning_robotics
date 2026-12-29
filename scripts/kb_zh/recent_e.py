"""“近期进展”译文（第五部分）：2026 年 12 月新增的笔记条目。"""

RECENT_UPDATES_ZH_E = {
    "03_core_robotics_cv_problems/03_affordance_detection": """
- **[Affogato](https://arxiv.org/abs/2506.12009)**（ECCV 2026）自动生成 750,000 张带语言查询的 3D 可供性热力图，并提供 5,000 对经人工核验的测试样本。
- **[AFUN](https://arxiv.org/abs/2606.02551)**（2026 年 6 月）根据一个 RGB-D 视角和任务描述，预测功能区域掩码以及接触之后的 3D 运动。论文报告，在八个测试集上，其平均 gIoU 比基线高 23.9 个点。
- **发展方向：** 可供性预测正从带标注的部件类别转向以语言为条件的接触区域加运动。已发表的结果仍以离线得分为主，真机试验很少。
""",
    "03_core_robotics_cv_problems/04_grasp_perception": """
- **[GraspGen](https://arxiv.org/abs/2507.13097)**（NVIDIA，2025 年 7 月）用扩散模型生成 6 自由度抓取，再用在其自身生成样本上训练的判别器打分，并公开了 5300 万个仿真抓取。
- **[GraspGen-X](https://arxiv.org/abs/2606.00998)**（CVPR 2026）以夹爪的扫掠体积为条件，在 20 亿个抓取上训练，能用于训练中未见过的真实夹爪。
- **[GraspVLA](https://arxiv.org/abs/2505.03233)**（2025 年 5 月）用 10 亿帧合成图像加上来自互联网的接地数据预训练抓取 VLA。
- **[AnyDexGrasp](https://arxiv.org/abs/2502.16420)** 根据数百次真实抓取尝试，为每种灵巧手学习一个决策模型，并报告在三种手和 150 多个新物体上成功率为 75–95%。
- **[OmniDex](https://arxiv.org/abs/2610.11194)**（NeurIPS 2026）提供 260 万个杂乱场景和 4 亿个灵巧抓取。
""",
    "03_core_robotics_cv_problems/05_scene_understanding_for_manipulation": """
- **大规模铰接物体。** [Articraft](https://arxiv.org/abs/2605.15187)（NeurIPS 2026）用语言模型编写程序，构建出 245 个类别的 10,000 多个铰接资产。[Instruct-Particulate](https://arxiv.org/abs/2606.14699)（NeurIPS 2026）根据运动学描述，为任意网格预测可动部件和关节。
- **从视频到关节。** [PhyVGGT](https://arxiv.org/abs/2611.22244)（2026 年 11 月）从单目视频重建铰接物体。
- **意义所在：** 门、抽屉和家电此前一直缺少训练资产。这些方法为仿真填补了部分缺口；预测出的关节与真实硬件有多吻合，仍有待测量。
""",
    "03_core_robotics_cv_problems/06_semantic_mapping_for_navigation": """
- **能经受环境变化的地图。** [CROSS](https://arxiv.org/abs/2605.02227)（NeurIPS 2026）把每个视觉地点匹配都当作位姿假设来检验，通过之后才允许它改动地图。
- **真实操作机器人上的场景图。** [FOUND-IT](https://arxiv.org/abs/2610.23622)（2026 年 10 月）用一台未标定的相机实时构建开放集 3D 场景图，并将其用于变化检测、跨多次会话的建图以及抓取。作者也报告了它的局限。
- **根据短语查找物体。** [Locate 3D](https://arxiv.org/abs/2504.14151)（Meta，2025 年 4 月）直接在带位姿的 RGB-D 流中查找“沙发和灯之间的小咖啡桌”这样的物体。
""",
    "03_core_robotics_cv_problems/08_deformable_object_perception": """
- **[PhysTwin](https://arxiv.org/abs/2503.17973)**（ICCV 2025）把弹簧-质点模型与高斯泼溅结合起来，从稀疏视频构建可变形物体的可交互孪生。
- **[Deform360](https://arxiv.org/abs/2607.05390)**（ECCV 2026）用 41 台相机和触觉夹爪录制了 198 个物体，总时长超过 215 小时。
- **[FoldNet++](https://arxiv.org/abs/2609.12433)**（CoRL 2026）提供六种具身形态的 120,000 个合成 T 恤回合，并报告仅凭合成数据，真实折叠成功率就超过 90%。
- **解读：** 衣物折叠拥有最大的数据集和最好的结果。线缆、袋子和食物仍然缺少可与之相比的数据和共用测试。
""",
    "03_core_robotics_cv_problems/09_human_robot_scene_understanding": """
- **有人在场的数据。** [HABIT](https://arxiv.org/abs/2606.31682) 获得 [NeurIPS 2026 奖项的亚军（runner-up）](https://blog.neurips.cc/2026/12/08/neurips-2026-best-paper-awards/)，录制了 10,000 多个回合，其中有一个人担任协作者、同事或监督者。
- **有人主动参与的基准。** [HARP-Bench](https://arxiv.org/abs/2611.11123)（CoRL 2026）测试操作过程中的提示、打断以及人机同处一处的情形。[Follow-Bench 2.0](https://arxiv.org/abs/2611.32579)（NeurIPS 2026）测试顾及社交规范的人员跟随。两者都在仿真中运行。
- **感知。** [SAM 3D Body](https://arxiv.org/abs/2602.15989) 从单张图像恢复身体、手部和足部姿态。
- **导航。** [SocialNav](https://arxiv.org/abs/2511.21135)（CVPR 2026）用 700 万个样本训练顾及社交规范的导航，并报告成功率比此前最好的方法高 38%。
""",
    "04_3d_and_spatial_understanding/06_occupancy_and_world_representation": """
- **占据感知走出汽车领域。** [Humanoid Occupancy](https://arxiv.org/abs/2507.20217)（2025 年 7 月）为人形机器人定义了一套多模态占据系统和一个全景数据集。[OneOcc](https://arxiv.org/abs/2511.03571)（CVPR 2026）用一台全景相机为足式机器人预测语义占据，并补偿步态带来的运动。
- **对标定的要求降低。** [OccAny](https://arxiv.org/abs/2603.23502)（CVPR 2026）从未标定的图像预测城市场景的度量占据。
- **尚待解决：** 这些系统报告的是几何得分和语义得分。很少有论文测量占据误差会如何改变机器人的碰撞率。
""",
    "05_multimodal_perception/05_documentation_of_scene_memory": """
- **[MomaGraph](https://arxiv.org/abs/2512.16909)**（ICLR 2026）面向移动操作，把空间关系与功能关系、可交互部件和物体状态统一到一张场景图中。它包含一个数据集、一个涵盖六项技能的基准和一个 7B 模型。
- **[FOUND-IT](https://arxiv.org/abs/2610.23622)**（2026 年 10 月）在移动操作机器人上跨多次会话维护同一张场景图，并检测变化。
- **[CROSS](https://arxiv.org/abs/2605.02227)**（NeurIPS 2026）先对地点匹配做几何验证，之后才允许它覆盖记忆，从而避免错误匹配破坏地图。
""",
    "08_manipulation_navigation_and_control/02_perception_for_mobile_navigation": """
- **导航基础模型**
  - [NaVILA](https://arxiv.org/abs/2412.04453) 与 [Uni-NaVid](https://arxiv.org/abs/2412.06224)（均为 RSS 2025）分别把 VLA 用于足式机器人，以及用于同时处理多种导航任务。
  - [NavFoM](https://arxiv.org/abs/2509.12129)（ICLR 2026）用来自四足机器人、无人机、轮式机器人和汽车的 800 万个样本训练同一个模型。
  - [DualVLN](https://arxiv.org/abs/2512.08186)（ICLR 2026）把慢速的路径点规划器与快速的扩散策略配对使用。
  - [Alpamayo 2 Edge for Robotics](https://huggingface.co/nvidia/Alpamayo2-Edge-Robotics)（NVIDIA，2026 年 12 月）参数量为 2.6B，报告在仿真中的 R2R-CE 上成功率为 73.1%。
- **一项独立的实地测试。** [一项针对五个导航模型的研究](https://arxiv.org/abs/2603.25937)在五种环境中用两台机器人做了测试，发现碰撞频繁、相似地点会被混淆，并且在图像模糊和阳光眩光下会失效。
- **新基准。** [SidewalkBench](https://arxiv.org/abs/2606.16953)（CoRL 2026）在仿真户外场景中测试了九个模型，指出行人和长路线是主要瓶颈。[NavVerse](https://arxiv.org/abs/2607.19695) 运行 10,000 个从室内到室外的回合。
""",
    "03_core_robotics_cv_problems/10_failure_modes_in_robot_perception": """
- **导航模型的实地表现。** [五个已发表的导航模型](https://arxiv.org/abs/2603.25937)在真实机器人上经常发生碰撞，会混淆相似的地点，并在运动模糊和阳光眩光下性能下降。
- **玻璃上的深度。** 在某款传感器对玻璃返回的深度值中，[68.6% 是错误的](https://arxiv.org/abs/2612.22514)（单一作者的预印本）。
- **注意力正确，动作却不正确。** 六个 VLA [虽然注意力跟随了被移动的物体，却仍伸向训练时见过的位置](https://arxiv.org/abs/2611.32206)。因此，显著图并不能证明策略使用了它所注视的内容。
- **触觉故障。** 在仿真中，[注入的传感器故障](https://arxiv.org/abs/2612.24575)使成功率下降 8.5–41.2%，有时甚至低于没有触觉的策略。
""",
}
