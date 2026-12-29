"""Simplified Chinese translations of kb_recent.RECENT_UPDATES, entries [8:19].

Covers 06_vla_and_embodied_foundation_models/08_levels_of_generalization through
09_robot_platforms_and_hardware/02_humanoid_platforms.
"""

RECENT_UPDATES_ZH_B = {
    "06_vla_and_embodied_foundation_models/08_levels_of_generalization": """
近期的一些声称让“沿哪条轴泛化”这一问题变得具体：

- **π0.7：** 把叠衬衫的能力零样本迁移到双臂 UR5e 上，而该平台此前没有采集过任何叠衣数据（arXiv 2604.15483）。成功率为 80%；专家遥操作员初次在这台机器人上做该任务时为 80.6%。
- **DreamZero：** 仅凭另一台机器人或人类的 10–20 分钟纯视频示范，就在未见任务上取得超过 42% 的相对提升。作者称绝对成功率处于中等水平（arXiv 2602.15922）。
- **Physical Intelligence 的人到机器人迁移工作：** 迁移到仅在人类视频中出现过的任务（2025 年 12 月）。

这些结果分别对应上文分类体系中的不同行：具身形态、任务组合与数据模态。不应将它们合并为单一的“泛化”分数。

基准的发展未能跟上：

- **趋于饱和的基准：** LIBERO 已接近饱和，报告的平均成功率达到 98% 及以上。
- **分布式真实世界评测：** RoboArena（CoRL 2025）在评测者自行选择的 DROID 场景中，通过盲测成对比较对策略进行排名。这能检验开放式泛化，但除非对任务进行记录和分层，否则会混淆各条泛化轴。

**更新：2026 年 10 月至 12 月**

- **技能重组仍会失败。** 即使用多步计划训练过，VLA 也[几乎完全无法把已学技能重新组合成未见过的任务](https://arxiv.org/abs/2612.30380)，尽管每项技能单独执行时都有效。
- **基准高分可能来自记忆。** 在 LIBERO 上超过 90% 的模型，[在物体、位置、指令或环境改变后会跌至 0%](https://arxiv.org/abs/2510.03827)。
- **从单个示例中学习。** [Skild S1](https://www.skild.ai/blogs/s1)（2026 年 8 月，公司自报）以一段视频作提示时，在未见过的长任务上达到 66%，以语言作提示时为 9%。[GEN-1.5](https://generalistai.com/blog/gen-1.5) 报告，凭几秒钟的示范，在十项任务上达到 59%。
- **接触是通用模型的边界。** 随着接触难度逐级上升（共三级），多模态模型的真机成功率[从 80.0% 降至 47.6%，再降至 0.0%](https://arxiv.org/abs/2610.34527)，每项任务只做三次试验。
""",
    "06_vla_and_embodied_foundation_models/09_language_conditioned_control": """
语言越来越多地被用作中间控制通道，而不仅仅是任务规格说明。

- **Gemini Robotics-ER 1.5、1.6 和 2**
  - 它们能分解指令、调用工具并跟踪进度；ER 2（2026 年 7 月）新增了多机器人协作。
  - 它们将自然语言步骤交给 VLA 执行。
  - ER 1.6（2026 年 4 月）新增了与 Boston Dynamics 合作开发的仪表与仪器读数能力。
- **π0.7（2026 年 4 月）** 接受混合提示：子任务文本、关于期望速度与质量的元数据，以及子目标图像。“如何去做”由此可以在测试时调控。
- **Physical Intelligence 的 MEM** 将过去事件写成文本摘要，作为长时程记忆。

这些设计使语言成为推理与控制之间可记录、可审计的接口。然而，它们也继承了语言模型的失效模式，例如自信但错误的进度报告，以及看似合理却无法执行的计划。因此，验证应包括基于实际观测的成功检测，而不能只依赖模型自身的叙述。

**更新：2026 年 10 月至 12 月**

- **语言模型直接充当控制器。** [GPT-6 Astra](https://arxiv.org/abs/2609.24170) 直接输出末端执行器目标。由于出现不安全动作，作者中止了真机测试。
- **场景几何比提示方式更重要。** 一项受控研究发现，一个提供场景几何的小型接口就把这类智能体的 RoboDojo 得分[从 29.7 提高到 50.3](https://arxiv.org/abs/2611.16009)。
- **经过训练的策略仍会忽略指令。** [反事实指令测试](https://arxiv.org/abs/2602.17659)（CoRL 2026 spotlight）表明 VLA 会走视觉捷径。另一项研究发现，六个 VLA [仍伸向训练时的位置，尽管其注意力跟踪到了被移动的物体](https://arxiv.org/abs/2611.32206)。
""",
    "06_vla_and_embodied_foundation_models/10_embodiment_scaling_questions": """
**新的规模化证据，其中大部分为公司自报**

- **Generalist AI**
  - GEN-0（2025 年 11 月）报告了真实世界预训练数据（超过 270,000 小时）与下游性能之间的幂律关系。
  - 它还报告了一个表观的容量阈值：较小的模型会“僵化”（ossify）。
  - GEN-1（2026 年 4 月）声称数据量超过 500,000 小时。
- **RoboJEPA**（2026 年 10 月）报告了在 12 种具身形态上，隐空间世界模型误差随算力变化的幂律。
- **Skild Brain**（2025 年 7 月）致力于打造一个“全具身”（omni-bodied）模型，在覆盖四足机器人、人形机器人和机械臂的仿真数据与人类视频上进行预训练。
- **X-VLA** 通过学习得到的软提示（soft prompt）对具身形态进行编码。

**人类视频作为规模化资源**

多个团队如今将第一人称人类视频视为主要数据来源：

- Physical Intelligence 的人到机器人迁移（2025 年 12 月）；
- Figure 的 Project Go-Big；
- Tesla 的 Optimus 项目（据媒体报道）。

这在一定程度上使数据增长与机器人工时脱钩。

**仍未解答的问题**

- 机器人规模化定律的独立复现。
- 对数据量、多样性与具身形态进行受控分离。
- 测得的指数在更换评测协议后是否依然成立。

**更新：2026 年 10 月至 12 月**

- **进展速度。** 一项[涵盖 44 个策略、395,092 次试验的元分析](https://arxiv.org/abs/2611.37509)把它们放到同一标尺上，估计平均能力每 8.5 个月翻一番。
- **以人类视频为主要来源。** 在 GR00T 2 中，把人类视频从零增加到全量，使真机任务进度[从 50% 提高到 70%，且未见平台期](https://research.nvidia.com/labs/gear/gr00t-2/)。数字来自 NVIDIA。
- **什么让迁移奏效。** [ZETA](https://arxiv.org/abs/2609.02546)（CoRL 2026 spotlight）在 14 种留出的机器人本体上做了测试。末端执行器动作、更多样的本体和联合训练分别带来约 15、18 和 7 个百分点的提升。
- **一点提醒。** 在一项小型仿真研究中，[同等规模的随机子集就复现了大部分增益](https://arxiv.org/abs/2611.22302)，而这些增益原本被归功于精心挑选的人类数据配方。
""",
    "07_data_simulation_and_training/01_robot_data_bottleneck": """
**规模。** 公司自报的真实世界操作数据如今从数万小时到数十万小时不等。这些数字把机器人工时与从人身上采集的工时混在一起，因此不能直接比较：

- Physical Intelligence：`openpi` 基础检查点背后有超过 10,000 小时的机器人数据。
- Ant Group：LingBot-VLA（2026 年 1 月）使用约 20,000 小时的机器人数据。LingBot-VLA 2.0（2026 年 7 月）报告约 60,000 小时，其中 50,000 小时为机器人轨迹，10,000 小时为第一人称人类视频。
- Generalist AI：GEN-0 超过 270,000 小时，GEN-1 超过 500,000 小时。Generalist 称其基础模型的预训练不使用机器人数据，而是使用由人佩戴低成本可穿戴设备录制的数据。

**实验室遥操作之外的数据采集**

- **UMI 式手持夹爪。** RDT2 使用了超过 10,000 小时的增强版 UMI 数据。
- **第一人称人类视频**，被 Physical Intelligence、Figure 的 Project Go-Big 和 1X 采用，据报道 Tesla 也在使用。
- **面向消费者部署，并对未知任务进行远程“专家”遥操作。** 这是 1X NEO 公布的模式，自 2025 年 10 月起接受预订。
- **兼作数据引擎的工厂试点。** Tesla 在 2026 年第二季度更新中表示，首批制造的 Optimus 将用于其“Optimus Academy”，以采集训练数据并作进一步开发。

瓶颈已从原始时长转向带标签的结果、失败与恢复的覆盖度，以及不同采集方之间可比的元数据。

**更新：2026 年 10 月至 12 月**

- **大规模开放的人类视频。** NVIDIA 以 CC-BY-4.0 许可发布了 [100,000 小时第一人称视频](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K)，它们是 GR00T 2 预训练所用 402,730 小时数据的一部分。
- **众包采集。** Figure 的 [Index](https://www.figure.ai/news/introducing-index) 应用（2026 年 8 月）报告下载量为 264,000 次，视频为 1600 万段。
- **来自工作中机器人的数据。** Figure 的 [400 台机器人组成的机队](https://www.figure.ai/news/introducing-the-loop-real-world-reinforcement-learning-at-fleet-scale)每五分钟上传一次经验，用于强化学习。
- **同等结果所需算力更少。** Generalist 称 [GEN-1.6](https://generalistai.com/blog/gen-1.6) 只用 1.4% 的算力就超过了其前代。证据主要是验证误差。
""",
    "07_data_simulation_and_training/03_cross_embodiment_datasets": """
**2025–2026 年发布或扩充的大型异构数据集**

- **Galaxea Open-World Dataset：** 超过 500 小时的移动双臂数据，覆盖约 50 个场景。
- **AgiBot 的数据集与 Genie Sim 工具链。**
- Hugging Face Hub 上的 **LeRobot 社区数据集**。
- **BEHAVIOR-1K 挑战赛数据：** 10,000 条遥操作示范，超过 1,200 小时。
- **开放 VLA 背后的多具身预训练语料：**
  - LingBot-VLA：约 20,000 小时，来自九种双臂机器人。
  - RDT2：UMI 人类示范，旨在零样本迁移到未见过的机械臂。

**持续存在的可比性问题**

不同来源在动作约定、相机布局、成功标签和许可协议上各不相同。例如，Galaxea 在 2026 年把其模型仓库从 Apache-2.0 改为非商业社区许可，其数据集卡片标注的则是 CC BY-NC-SA 4.0。

针对具身形态设计的模型组件只是吸收了异构性，并没有消除它。例子包括 X-VLA 的软提示、GR00T 的具身模块，以及 π 式的动作专家。

**更新：2026 年 10 月至 12 月**

- **[NVIDIA Human-1M-100K](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K)：** 100,000 小时第一人称人类视频，CC-BY-4.0 许可。
- **[Qwen-RobotManip](https://arxiv.org/abs/2606.17846)** 表明，仅靠开放来源就能汇集约 38,100 小时的数据。
- **[ZETA](https://arxiv.org/abs/2609.02546)** 在受控条件下测量了向 14 种留出具身形态的零样本迁移。
""",
    "07_data_simulation_and_training/04_simulation_platforms": """
仿真已围绕 GPU 并行物理、开放标准和学习式世界模拟器完成整合。

**物理引擎与模拟器**

- **Newton：** 由 Disney Research、Google DeepMind 和 NVIDIA 基于 NVIDIA Warp 与 OpenUSD 构建的开放 GPU 物理引擎，于 2025 年 9 月贡献给 Linux Foundation。Newton 是位于多个求解器（包括 MuJoCo Warp）之上的统一层，NVIDIA 的 Isaac Lab 和 Isaac Sim 可以将其用作物理后端。
- **NVIDIA Isaac Sim 与 Isaac Lab：**
  - Isaac Sim 5.0 与 Isaac Lab 2.2 在 SIGGRAPH（2025 年 8 月）上正式发布（GA），Isaac Sim 扩展同时开源。
  - Isaac Lab 3.0 于 2026 年 3 月开放早期访问，2026 年 10 月正式发布，可在 PhysX 与 Newton 后端之间切换。
  - Isaac Sim 6.0 于 2026 年 6 月 8 日正式发布，对 Newton 后端提供实验性支持。6.3 版随后于 2026 年 12 月 18 日推出。
- **MuJoCo Playground**（RSS 2025）将 MJX 与批量渲染相结合，并报告了基于状态和基于像素两种输入的零样本仿真到现实迁移。
- **ManiSkill3** 报告，在其做过基准测试的操作环境中，速度可达 30,000 FPS 或更高。
- **Genesis：** 其背后的公司 Genesis AI 于 2025 年 7 月公开亮相，并获得 1.05 亿美元种子轮融资。

**任务套件**

- **RoboCasa365**（ICLR 2026）将家庭操作扩展到 365 个任务和 2,500 个厨房，包含超过 600 小时的人类示范和 1,600 小时的合成示范，并提供排行榜。
- **AgiBot 的 Genie Sim 3.0** 被用于纯仿真训练，该公司报告其可迁移到真实机器人。
- **LeRobot v0.6** 在 `lerobot-eval` 命令下新增了六个仿真基准。

**学习式模拟器**

学习式模拟器如今已成为一个互补类别：基于 Veo 的策略评估、Ctrl-World、Cosmos 和 Genie。由高斯泼溅构建的真实到仿真（real-to-sim）孪生也是如此；arXiv 2511.04665 报告，在三项软体任务上，仿真成功率与真实成功率之间的 Pearson 相关系数高于 0.9，而 Isaac Lab 基线为 0.24 到 0.65。它们提供外观真实感和低成本评测，但接触保真度仍是悬而未决的问题。

**更新：2026 年 10 月至 12 月**

- **Isaac Lab 3.0** 已宣布[于 2026 年 10 月 29 日可用](https://forums.developer.nvidia.com/t/nvidia-isaac-lab-3-0-now-available/387354)，3.1 版随后于 12 月推出。
- **MuJoCo 4.0**（2026 年 11 月）新增了[塑性与推测性接触（speculative contact）](https://mujoco.readthedocs.io/en/stable/changelog.html)。4.2 版随后于 12 月推出。
- **[Steel](https://www.skild.ai/blogs/steel)** 是 Skild AI 与 NVIDIA 为 Newton 开发的开放刚体求解器，报告在 20 项任务上的平均吞吐量为 PhysX 的 3.8 倍。该数字只涉及仿真速度。
""",
    "07_data_simulation_and_training/06_synthetic_data_and_video_data": """
**合成数据与视频数据已成为工业界训练方案的核心。**

- NVIDIA 在训练 GR00T N1.5 时部分使用了由 Cosmos 生成的“GR00T-Dreams”轨迹。
- Cosmos Predict 与 Transfer 2.5（2025 年 10 月）以及 Cosmos 3（2026 年 5 月）作为开放的机器人训练视频生成器提供。
- Unitree 的 UnifoLM-WMA-0 将世界模型同时用作合成数据引擎和策略增强器。

**人类视频作为机器人行为的来源**

- Physical Intelligence 报告，在机器人预训练充分时，从第一人称人类视频的迁移能力会涌现出来。
- Figure 报告了仅从人类视频学到的语言条件家庭导航。
- 1X 在机器人微调之前，先将经网络数据预训练的视频模型适配到第一人称人类视频上。

**上文的告诫依然适用。** 不含动作的视频无法确定力、控制器状态或反事实结果。每一种此类方案最终仍以带动作标签的机器人数据收尾。解读报告的提升时，应同时考虑这部分最终机器人数据的数量。

**更新：2026 年 10 月至 12 月**

- **增益从何而来尚有争议。** 一项小型仿真研究发现，[同等规模的随机子集](https://arxiv.org/abs/2611.22302)就能复现大部分收益，而这些收益原本被归功于精心挑选的人类数据。
- **场景编辑。** [Xiaomi-Robotics-U1](https://arxiv.org/abs/2612.01730)（2026 年 12 月）是一个 34B 参数的开放模型，可跨多个相机视角一致地编辑机器人场景，用于数据增强。
""",
    "07_data_simulation_and_training/08_evaluation_and_benchmarks": """
评测基础设施在 2025–2026 年间的变化，超过了自 LIBERO 和 CALVIN 发布以来的任何时期。

**分布式真实机器人评测**

- **RoboArena**（arXiv 2506.18123，CoRL 2025）
  - 评测者自行选择任务和场景，在 DROID 平台上进行盲测成对 A/B 比较。
  - 偏好被汇总为全局排名。
- **RoboChallenge / Table30**（arXiv 2510.17950）：在线托管实体机器人。参与者通过 API 用自己的策略控制这些机器人，无需交出模型权重。

**大型标准化套件**

- **BEHAVIOR Challenge 2025**（NeurIPS 2025）
  - 仿真环境中的 50 个完整长度家庭任务，采用部分得分的 Q-score 计分。
  - 获胜方案基于 π0.5，得分约 26%（arXiv 2512.06951），表明长时程家庭自主能力仍相距甚远。
- **GM-100**（上海交通大学，arXiv 2601.11421）：100 个真实世界任务，用于 Ant Group 的 LingBot-VLA 评测。

**学习式评估器**

- 基于 Veo 的 Gemini Robotics 策略评估。
- Ctrl-World。
- RoboJEPA 的想象误差代理指标。
- 这些方法有望实现低成本的策略排名，但需要定期通过实体试验加以验证。

**饱和与新的声称**

- LIBERO 实际上已饱和，报告的平均成功率达到 98% 及以上。
- 公司在 RoboArena 或其他竞技场上的排行榜声称（例如有关 DreamZero 的声称），应对照该竞技场自身公布的排名及日期进行核实。

**更新：2026 年 10 月至 12 月**

**接受审查的基准**

- [一篇 CoRL 2026 oral 论文](https://arxiv.org/abs/2606.04233)审查了五个仿真基准。一个没有语言编码器的 0.09B 参数探针模型，在 LIBERO 上的得分达到或接近已报告的最佳结果；已报告的 LIBERO 提升大多无法证明具有统计显著性。
- [LIBERO-PRO](https://arxiv.org/abs/2510.03827) 表明，超过 90% 的模型在合理改动下会跌至 0%。
- [一项敏感性研究](https://arxiv.org/abs/2611.38676)发现，两个策略在 LIBERO-Object 上同为约 98%，在其他可行摆放位置上却分别为 22.1% 和 89.5%。

**实体试验**

- [PhAIL](https://arxiv.org/abs/2612.16633)：在 289 项任务上进行 3,800 次试验，并给出 95% 区间。自主系统最多完成 37% 的多步任务，而人类遥操作员的总体完成率为 95.6%。
- [RoboArena](https://robo-arena.github.io/)：2026 年 12 月 29 日，Spirit v1.6 和 DreamZero 领先，两者区间重叠。网站显示此前 30 天内没有策略服务器在线，因此排名可能已经冻结。

**长任务**

- [2026 年 BEHAVIOR Challenge](https://behavior.stanford.edu/challenge/) 包含 100 项仿真家庭任务。获胜方案的 Q-score 为 0.683，完整完成了 48.2% 的任务。任务集与 2025 年不同，因此分数不能直接比较。
- [获胜系统](https://arxiv.org/abs/2612.35965)让一个冻结的视觉语言智能体编写并修改经典的感知与规划程序，并在合适时调用学习得到的策略。

**以仿真作为替代**

- [TRI 的 Raiden 研究](https://arxiv.org/abs/2612.36361)将 3,150 次真实执行与仿真执行配对，得到各任务相关系数的均值为 0.82 至 0.86。
- PhAIL 发现，公开的仿真排行榜与其实体排名之间只有较弱的一致性（Kendall tau 为 0.42-0.50）。
""",
    "08_manipulation_navigation_and_control/03_bimanual_and_dexterous_tasks": """
**灵巧与双臂能力如今在更长、更真实的运行中得到报告。** 以下所有结果均为公司自报。

- **Physical Intelligence π\\*0.6：** 据该公司博客，全天制作意式浓缩咖啡、数小时折叠衣物，以及在工厂组装纸箱。
- **Dyna Robotics：** 连续超过 24 小时折叠餐巾，成功率高于 99%。
- **ByteDance GR-3**（2025 年 7 月）：长时程双臂移动任务。
- **Gemini Robotics 2**（2026 年 7 月）报告了各任务的灵巧操作成功率：
  - 拧下灯泡为 92%；
  - Ziplock 密封袋任务为 40%，DeepMind 将该任务描述为封上袋口；
  - 扎紧垃圾袋为 44%。

这些数字既说明了进展，也表明可靠性在多大程度上仍依赖于具体任务。

**硬件与感知**

- Figure 03 增加了手掌相机和触觉指尖。
- Microsoft 的 Rho-alpha（2026 年 1 月）加入了触觉感知。据一位 Microsoft 研究员介绍，这些信号绕过视觉语言模型，直接进入动作专家。
- OmniRetarget 从人体运动生成保持交互关系的人形机器人行走操作（loco-manipulation）数据。它获得了 ICRA 2026 两项最佳会议论文奖之一。

**更新：2026 年 10 月至 12 月**

- **在机器人上进行强化学习**，使 GR00T 2 的三项接触密集型插入任务[成功率从 40-76% 提高到 88-96%](https://research.nvidia.com/labs/gear/gr00t-2/)。
- **灵巧手从人类视频中获益多于夹爪。** [DexWLA](https://arxiv.org/abs/2612.35449) 报告灵巧手的增益是夹爪的 2.4 倍，并在十项真实任务上取得 65% 的零样本成功率。
- **触觉预训练。** [LingBot-Touch](https://technology.robbyant.com/lingbot-touch)（2026 年 11 月）发布了触觉编码器，训练数据为来自三类传感器的 4,983 小时。
""",
    "08_manipulation_navigation_and_control/04_long_horizon_task_execution": """
**长时程记忆与恢复得到了直接的架构层面关注。**

- **Physical Intelligence 的 MEM**（2026 年 3 月）将短时程视频记忆与自行撰写的文本摘要相结合，支持超过十分钟的任务。
- **Helix 02** 演示了一段长达四分钟、包含 61 个动作的洗碗机操作序列，全程无需重置。
- **Gemini Robotics-ER 2**（2026 年 7 月）新增了实时视频理解、进度跟踪和多机器人协调能力。

**评测证据则不那么乐观。** BEHAVIOR Challenge 2025 的获胜方案在 50 个仿真家庭任务上仅取得约 26% 的部分得分 Q-score。

2026 年 5 月，Figure 直播了 Figure 03 机器人分拣包裹，原计划为 8 小时轮班，据媒体报道后来延长到约 200 小时。“零故障”的说法出自该公司 CEO。有报道提到包裹掉落等小差错，且未找到独立审计或干预日志。

**更新：2026 年 10 月至 12 月**

- **更长的记忆。** [RoboTTT](https://arxiv.org/abs/2607.15275) 完成了一项五分钟、十个阶段的装配任务，没有任何基线能做完该任务。
- **编写程序的智能体。** [2026 年 BEHAVIOR Challenge](https://arxiv.org/abs/2612.35965) 的获胜方案把生成的程序与学习得到的策略结合起来，完成了 100 项仿真家庭任务中的 48.2%。
- **以任务长度作为指标。** Physical Intelligence 测量进度降至一半时对应的任务长度，并报告 [π1 接近七分钟](https://hol.org/blog/physical-intelligence-pi1)。
- **真实的工厂工作。** Boston Dynamics 报告，Atlas 在为期一周的测试中[完成了 98% 的零件排序，约每 20 分钟需要一次人工干预](https://bostondynamics.com/blog/actions-and-agents-for-long-horizon-work/)。
""",
    "09_robot_platforms_and_hardware/02_humanoid_platforms": """
截至 2026 年 12 月 29 日的人形机器人平台格局。除非另有标注，所列数字均为公司声明。

**美国与欧洲**

- **Figure 03**（2025 年 10 月）面向量产制造而设计。
  - Figure 称，截至 2026 年 4 月下旬已制造超过 350 台。Forbes 给出的数字是截至 10 月总计约 1,000 台，其中已部署的数量不明。
  - 2025 年，较早的 Figure 02 在 BMW 的 Spartanburg 工厂参与试点，为生产提供支持。BMW 于 2026 年 10 月告诉 Forbes，后来在该厂开展的 Figure 03 项目是一项使用两三台机器人的非生产性测试，已经结束，厂内没有 Figure 机器人在运行。
  - 12 月，Figure 展示了“The Loop”：400 台机器人通过真实世界强化学习练习装载洗碗机。该公司没有公布成功率。
- **Boston Dynamics 量产版电动 Atlas**（2026 年 1 月）
  - 56 个自由度（DoF）。2026 年的全部产量都供给了 Hyundai 和 Google DeepMind。
  - 在 Hyundai 佐治亚州工厂为期一周的零件排序试点中，Atlas 完成了 98% 的零件排序，约每 20 分钟需要一次人工干预，速度约为要求的一半。
  - Hyundai 计划到 2028 年形成每年 30,000 台机器人的产能。
- **Apptronik Apollo 2** 是 Gemini Robotics 2 和 2.5 的主要人形机器人平台。GXO 签署了附条件的意向书，最多 1,000 台，首次部署定于 2027 年末。
- **Agility Digit** 在多个物流站点工作，累计运行时间已超过 80,000 小时。Agility 于 2026 年 11 月在 Nasdaq 上市，预计全年收入可忽略不计。
- **1X NEO** 于 2025 年 10 月开放预订（20,000 美元，或每月 499 美元）。截至 2026 年 12 月 28 日，尚未宣布任何家庭交付。
- **Tesla Optimus** 于 2026 年第三季度在 Fremont 进入早期生产。Tesla 的目标是在 2027 年底前后开始对外交付。截至 12 月 28 日，V3 的设计尚未公开展示。
- **NVIDIA 的 Isaac GR00T Reference Humanoid**（2026 年 5 月）将 Unitree H2 Plus、Sharpa Wave 灵巧手和 Jetson Thor 打包，供研究使用。

**中国**

- **Unitree** 销售 R1、G1 和 H2 系列，买家主要来自科研、教育和娱乐领域。
- **AgiBot** 在 Counterpoint 的 2026 年第三季度统计中以 28.8% 的出货份额居首，领先于 Unitree 的 26.1% 和 UBTech 的 19.8%。
- **UBTech** 报告 2026 年上半年售出 921 台全尺寸人形机器人，并于 11 月发布 Walker S3。
- **XPeng** 于 2026 年 11 月展示了具有 76 个自由度的量产版 IRON。该公司计划先于 2027 年初在自家门店训练机器人，然后再扩大发布范围。

**对实验室的限制**

- 自 2026 年 7 月 28 日起，新的外国制造移动机器人须获得有条件批准，才能取得美国的设备授权。已获授权的型号不受影响。
- 自 2026 年 12 月 29 日起，中国要求某些足式机器人、关节及相关软件须取得出口许可证。

**评估**

年出货量从 2025 年的约 13,000 至 18,000 台（因分析机构而异），上升到 2026 年预测的 50,000 至 70,000 台。已公布的可靠性证据没有以同样的速度增长。感知硬件已趋同于：多相机 RGB 头部、腕部或手掌相机、用于导航的深度传感，以及越来越多的触觉指尖。
""",
}
