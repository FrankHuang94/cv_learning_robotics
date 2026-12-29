"""Simplified Chinese translations of kb_recent.RECENT_UPDATES (part A: 06 VLA notes 00-07)."""

RECENT_UPDATES_ZH_A = {
    "06_vla_and_embodied_foundation_models/00_overview_roadmap": """
截至 2026 年 10 月，整个技术栈由三项结构性转变所界定。

1. **“推理器 + 执行器”的层级结构成为默认范式。** Google DeepMind 将 Gemini Robotics-ER（具身推理、规划、工具调用、进度跟踪）与 Gemini Robotics VLA（2025 年 9 月发布 1.5，2026 年 7 月发布 2）配对使用。NVIDIA 的 GR00T N1.6 以 Cosmos-Reason-2B 的一个内部变体作为其“System 2”视觉语言骨干网络，N1.7 则使用公开的 Cosmos-Reason2-2B。Figure 的 Helix 02（2026 年 1 月）新增了第三层：S2 负责语义推理，S1 以 200 Hz 进行视觉运动控制，新增的 S0 则是以 1 kHz 运行的学习型全身控制器。
2. **控制范围从机械臂和上半身扩展到全身。** 例子包括 Helix 02、运行在 Apptronik Apollo 2 上的 Gemini Robotics 2、Boston Dynamics/TRI 在 Atlas 上使用的单一大型行为模型（Large Behavior Model，2025 年 8 月），以及 GR00T N1.6 在 Unitree G1 上的行走操作（loco-manipulation）。导航、平衡与操作越来越多地由学习型策略端到端处理，不过 Helix 02 等一些系统仍单独训练底层平衡控制器。
3. **“世界动作模型”（world action model）模糊了 VLA 与世界模型之间的界限。** NVIDIA 的 DreamZero（2026 年 2 月，GR00T 2 的前身）与 Cosmos 3（2026 年 5 月）联合生成未来视频与动作。1X 的世界模型（2026 年 1 月）先想象出一段视频推演，再通过逆动力学恢复动作。

另外两项趋势：

- **在模仿学习预训练之上进行强化学习（RL）已成为主流。** Physical Intelligence 的 π\\*0.6 结合 RECAP（2025 年 11 月）是被引用最多的工业界案例。
- **评估正在转向分布式竞技场与学习型仿真器。** 例子包括 RoboArena、RoboChallenge，以及基于 Veo 的策略评估器和 Ctrl-World 策略评估器。

本路线图中的里程碑保持不变。持久记忆、经过校准的拒绝执行（abstention）以及无人值守的数小时连续运行，仍是证据最薄弱的阶段。

**更新：2026 年 10 月至 12 月**

- **通用多模态模型如今可以直接充当机器人策略。** 参数冻结、未经任务训练的 GPT-6 Astra [在 RoboDojo 仿真基准的 41 个策略中排名第一](https://arxiv.org/abs/2609.24170)，成功率为 22.48%。它在精度、动态任务和双臂协调方面表现较弱。
- **由这类模型直接控制既慢又贵。** NVIDIA 在另一个仿真基准上测得[每次直接调用耗时 18.56 s，每个智能体式回合花费约 36 美元](https://research.nvidia.com/labs/srl/projects/astranomy/)。目前行之有效的模式是由通用模型监督一个快速的学习型策略。
- **世界动作模型成为与 VLA 并列的第二种默认选择。** NVIDIA 的 [GR00T 2](https://research.nvidia.com/labs/gear/gr00t-2/)（2026 年 11 月）即属此类，2026 年 BEHAVIOR Challenge 的第二名和第三名参赛方案也是如此。
""",
    "06_vla_and_embodied_foundation_models/01_vla_model_architectures": """
近期的架构使多时间尺度接口变得更加显式。

**层级结构与控制频率**

- **Helix 02**（Figure，2026 年 1 月，公司博客）在 200 Hz 的 S1 策略之下插入了一个 1 kHz 的学习型全身控制器（S0）。Figure 称，S0 基于 1,000 多小时的人体运动数据训练，取代了约 109,000 行手写的 C++ 控制代码。
- **Gemini Robotics 1.5**（2025 年 9 月）“先思考再行动”：它在输出电机指令之前先生成一条显式的推理轨迹。Gemini Robotics-ER 1.5 则充当编排器，可调用网络搜索等工具。

**分块执行与记忆**

- **Real-Time Chunking**（Physical Intelligence，2025 年 6 月）将异步分块执行视为一个修补（inpainting）问题。在机器人执行当前动作块的同时，用流匹配生成下一个动作块，并约束其与届时仍在执行的动作保持一致。PI 报告称，该方法优于 ACT 式的时间集成（temporal ensembling）。
- **MEM**（Physical Intelligence，arXiv 2603.03596，2026 年 3 月）在两个尺度上引入记忆。视频编码器覆盖短时程；模型自行撰写的文本摘要覆盖长达约 15 分钟的时程，从而能够完成超过十分钟的任务。

**条件输入接口**

- **π0.7**（2026 年 4 月，arXiv 2604.15483，作者自行评估）使提示词本身成为一种控制接口。提示词可以组合子任务语言、回合元数据（例如期望的质量与速度）以及子目标图像。论文描述的模型约有 5B 参数：Gemma 3 4B 骨干网络，外加一个 860M 参数的流匹配动作专家。

**跨具身编码**

- **X-VLA**（arXiv 2510.10274，ICLR 2026）使用可学习的、按数据来源区分的“软提示”（soft prompt）来吸收异质性，其模型是一个由标准 Transformer 编码器构建的 0.9B 流匹配模型。
- **MolmoAct**（Ai2，2025 年 8 月）在低层动作之前插入具有深度感知的感知词元以及图像空间中的路径点规划，因此其中间状态是可检查的。

架构层面的问题已从“选用哪种动作头”转变为“在推理与控制之间暴露哪些中间表示、频率和条件输入通道”。

**更新：2026 年 10 月至 12 月**

- **[RoboTTT](https://arxiv.org/abs/2607.15275)**（CoRL 2026 最佳学生论文）加入了测试时训练（test-time training）层，用其快速权重存储历史信息。上下文长度达到 8,000 个时间步而延迟保持不变，性能比单步上下文提高 87%。
- **[GR00T 2](https://research.nvidia.com/labs/gear/gr00t-2/)**（NVIDIA，2026 年 11 月）是一个 2B 参数的扩散 Transformer，对未来视频和动作块一起去噪。其机载版本在 Jetson Thor 上的运行时间为 124 ms，而该版本的灵巧操作成功率从 68.6% 降至 34.3%。
- **[π1](https://www.i-scoop.eu/physical-intelligence-pi1/)**（Physical Intelligence，2026 年 12 月，依据二手报道）将动作与文本、图像和视频一起进行预训练。它由一个 8B 多模态推理器、一个动作与视频预测器以及一个价值函数组成。
- **[MolmoAct 2](https://arxiv.org/abs/2605.02881)**（Ai2，2026 年 5 月）将流匹配专家连接到离散词元骨干网络的每一层，并公开了代码和数据。
""",
    "06_vla_and_embodied_foundation_models/02_rt1_rt2_rtx": """
RT 系列已被并入 Google DeepMind 的 Gemini Robotics 家族：

- 2025 年 3 月发布 Gemini Robotics 与 Gemini Robotics-ER。
- 2025 年 6 月发布 On-Device。
- 2025 年 9 月发布 1.5。
- 2026 年 4 月发布 ER 1.6。
- 2026 年 7 月发布 Gemini Robotics 2、ER 2 与 On-Device 2。

RT-X 所开启的研究问题依然悬而未决，只是如今以不同的形式出现：

- **联合训练能否跨具身迁移？** 2025–2026 年的证据仍有分歧，但总体更为有利。
  - Gemini Robotics 1.5 报告称，可将在一台机器人上学到的动作迁移到其他机器人上。
  - X-VLA 和 GR00T 使用针对具体具身形态的提示或动作模块。
  - Generalist AI 的 GEN-0 报告（2025 年 11 月）声称，在超过 270,000 小时的真实操作数据规模下，预训练数据量与后训练性能之间存在幂律关系。该数字为公司自报，尚未得到独立复现。
- **应如何归一化异构动作？** 作为一种通用接口，动作归一化问题仍未解决。近期的开放模型仍附带针对具体具身形态的动作头、统计量或提示。

**更新：2026 年 10 月至 12 月**

- **[Gemini Robotics 2.5](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/)**（2026 年 11 月 10 日）报告称，其成功率比此前的基线高 30%–100%（相对提升，幅度因任务而异）。它还报告 Apptronik Apollo 2 在 Mercedes-Benz 生产线上进行零件配套（kitting）的成功率为 96%。该博文未给出试验次数或人工干预率，模型也仅向合作伙伴开放。
- **具身推理的角色正在转移到通用模型上。** 据行业媒体报道，[Gemini 4 Hydrogen 接替了 Gemini Robotics-ER 2](https://www.humanoidsdaily.com/news/gemini-4-hydrogen-robotics-antigravity-plugin)。
""",
    "06_vla_and_embodied_foundation_models/03_openvla_octo_and_open_models": """
2025 年年中之后，开放生态显著扩展。

**开放或部分开放的模型**

- **SmolVLA**（Hugging Face，2025 年 6 月，arXiv 2506.01844）：一个 450M 参数的 VLA，配有流匹配动作专家，基于不到 30,000 条社区回合数据训练。
- Physical Intelligence `openpi` 仓库中的 **π0、π0-FAST 与 π0.5 检查点**（2025 年 9 月发布 π0.5 权重与 PyTorch 移植版；代码采用 Apache-2.0 许可，仓库中还附有 Gemma 条款）。
- **X-VLA**（0.9B，ICLR 2026）。
- **RDT2**（清华大学；权重于 2025 年 9 月发布，论文 arXiv 2602.03310，ICML 2026）。它基于 10,000 多小时 UMI 式人类示范数据训练，提供残差 VQ 变体与流匹配变体。
- **Galaxea G0** 及 Galaxea Open-World Dataset（500 多小时的移动双臂数据）。
- **蚂蚁集团的 LingBot-VLA**（2026 年 1 月），约 20,000 小时数据，来自九种双臂具身形态。
- **Ai2 的 MolmoAct**（模型采用 Apache-2.0 许可，数据采用 CC-BY 许可）。
- **NVIDIA GR00T N1.5 与 N1.6**，随后是采用可商用许可的 **N1.7**（GTC，2026 年 3 月）。

**LeRobot 作为集成枢纽**

LeRobot v0.6.0（2026 年 7 月）新增了：

- 世界模型策略；
- GR00T N1.7 及更多 VLA；
- 奖励模型 API；
- 标准化的 `lerobot-eval` 仿真基准；
- 带人工纠正的 DAgger 式执行轨迹。

**仍然封闭或参差不齐之处**

- 最大规模的数据仍以私有采集为主：Generalist 报告 GEN-1 使用了超过 500,000 小时的数据，而 Physical Intelligence、Figure 和 Tesla 均未公开原始数据。
- 同一模型家族内的许可证在非商用与 Apache-2.0 之间各不相同，因此需逐一核查每个检查点的许可证。
- 开放模型之间的比较越来越多地使用相同的竞技场（RoboArena、RoboChallenge），而不再仅依赖已接近饱和的 LIBERO。

**更新：2026 年 10 月至 12 月**

- **[LeRobot v0.7.0](https://huggingface.co/blog/lerobot/lerobot-release-v070)**（2026 年 11 月）新增了四个世界动作模型和四个 VLA。其评估工具现在会报告 95% Wilson 区间。NVIDIA 已同意收购 Hugging Face，预计于 2027 年上半年完成交割。
- **[MolmoAct 2](https://arxiv.org/abs/2605.02881)**（Ai2，2026 年 5 月）：公开全部代码、权重以及一个 720 小时的双臂数据集。
- **[Xiaomi-Robotics-0](https://arxiv.org/abs/2602.12684)**（2026 年 2 月）：4.7B 参数，采用异步执行。
- **[LingBot-VLA 2.0](https://technology.robbyant.com/lingbot-vla-v2)**（2026 年 7 月）：6B 参数，基于 50,000 小时机器人数据和 10,000 小时第一人称数据训练。
- **[Qwen-RobotManip](https://arxiv.org/abs/2606.17846)**（2026 年 6 月）：约 38,100 小时数据，全部取自开放数据集与人类视频。
- **[Optimist](https://maxsobolmark.com/optimist/)**（2026 年 12 月）：一个 14B 开放模型，先想象视频，再解码动作。
- **[PEAR](https://arxiv.org/abs/2611.18562)**（2026 年 11 月）：通过仿真中的强化学习，将一个开放的 27B 视觉语言模型变成可直接控制机器人的控制器，在真实双臂机器人上的成功率为 60%。
- **尚未开放：** 12 月 29 日时，GR00T 2 项目页面仍承诺代码将“在 12 月”发布，而在 Hugging Face 上未找到任何检查点。
""",
    "06_vla_and_embodied_foundation_models/04_pi0_gr00t_helix": """
**Physical Intelligence**

- **π\\*0.6 结合 RECAP**（2025 年 11 月，arXiv 2511.14759）。RECAP 是 RL with Experience and Corrections via Advantage-conditioned Policies（基于优势条件策略、利用经验与纠正的强化学习）的缩写。
  - 方法：对通用 VLA 进行离线 RL 预训练；用一个价值函数为全部数据标注优势值；以这些优势值作为策略的条件输入；在自主执行轨迹与遥操作员干预数据上循环迭代。
  - 报告结果：在最难的任务（折叠多种衣物和制作意式浓缩咖啡）上，吞吐量提升至两倍以上，失败率降低约一半；在组装纸箱和简单衣物折叠上，提升较小但明确。
- **人到机器人的迁移**（2025 年 12 月，arXiv 2512.22414）：一旦机器人预训练在场景、任务和具身形态上足够多样，便会涌现出从第一人称人类视频迁移的能力。
- **MEM**（2026 年 3 月）：记忆模块。
- **RL Token**（博客发布于 2026 年 3 月；arXiv 2604.23073，2026 年 4 月）：对 VLA 进行在线 RL 微调，只需数分钟到数小时的真实机器人练习。
- **π0.7**（2026 年 4 月，arXiv 2604.15483）：一个“可引导”（steerable）的通用模型，作者报告称其性能可与自家经 RL 调优的 π\\*0.6 专用模型相当。
- **Pi API 测试版**（2026 年 10 月中旬，依据行业媒体报道）：提供托管式微调与推理。

**NVIDIA GR00T**

- **N1.5**（2025 年 5 月）：部分基于合成的“GR00T-Dreams”轨迹训练。
- **N1.6**（2025 年 12 月）：3B 参数，以 Cosmos-Reason-2B 的一个内部变体作为视觉语言骨干网络，并加入了全身遥操作数据。
- **N1.7**（2026 年 3 月 16 日在 GTC 上宣布提供早期访问；4 月在 Hugging Face 上发布权重；7 月正式发布）。代码采用 Apache-2.0 许可，权重采用允许商用的 NVIDIA Open Model License。
- **GR00T N2 预览版**（2026 年 3 月），构建于 DreamZero 世界动作模型之上。它于 2026 年 11 月以 GR00T 2 之名亮相，详见下文。
- **Isaac GR00T Reference Humanoid**（2026 年 5 月 31 日在 GTC Taipei 上宣布；计划于 2026 年底由 Unitree 供货）：采用 Unitree H2 Plus 本体、Sharpa Wave 灵巧手和 Jetson Thor 计算平台。

**Figure**

- **Figure 03**（2025 年 10 月）：围绕 Helix 重新设计的硬件，配备掌心摄像头、触觉指尖和无线充电。
- **Helix 02**（2026 年 1 月）：
  - 新增 1 kHz 的 S0 全身控制器；
  - 展示了在无重置的情况下自主装卸洗碗机四分钟（61 个动作）。
- **BMW 部署**（BMW 新闻稿，2026 年 6 月 25 日）：Figure 03 机器人将在 Spartanburg 工厂承担物流排序工作。此前的 Figure 02 试点项目据 BMW 称支持了 30,000 多辆 X3 汽车的生产。

超出上述来源的设备数量和数小时轮班运行等说法，仍属公司自报或二手信息。

**更新：2026 年 10 月至 12 月**

- **π1**（Physical Intelligence，2026 年 12 月 16 日）
  - 其主打指标是“物理任务时程”（physical task horizon）：任务长度以专家遥操作用时衡量，该指标是预期进度降至 50% 时对应的任务长度。公司自报 π1 为 [6 分 53 秒，而 π0.7 为 39 秒](https://hol.org/blog/physical-intelligence-pi1)。
  - 该指标计算的是完成一半进度，这一标准弱于完成一半任务。所有测试均由公司自行开展，且未公开权重。
- **GR00T 2**（NVIDIA，2026 年 11 月 9 日），此前以 GR00T N2 之名公布
  - 预训练使用了 [402,730 小时人类视频、10,184 小时手持夹爪数据和 23,500 小时遥操作数据](https://research.nvidia.com/labs/gear/gr00t-2/)。
  - 在 50 项从未在目标机器人上演示过的任务上，它报告不使用额外数据时成功率为 40%，每项任务提供五次示范后为 95%。
  - [白皮书](https://research.nvidia.com/labs/gear/gr00t-2/assets/gr00t2_whitepaper.pdf)列出了若干局限：历史信息仅 0.8 s，没有触觉输入，机载版本的灵巧性大幅下降。
- **Figure**
  - [Helix 2.5](https://www.figure.ai/news/helix-2-5-zero-shot-30-home-generalization)（2026 年 9 月）：在 30 个未见过的家庭中执行三项全身任务，成功率为 56%；不使用人类视频预训练时为 9%。人工干预计为失败。
  - [The Loop](https://www.figure.ai/news/introducing-the-loop-real-world-reinforcement-learning-at-fleet-scale)（2026 年 12 月）：400 台机器人通过真实世界强化学习来学习洗碗，未给出成功率数字。
""",
    "06_vla_and_embodied_foundation_models/05_world_models_for_robotics": """
2025 年年中到 2026 年 12 月这段时间，出现了迄今最有力的证据，表明世界模型可以服务于机器人控制与评估，而不仅仅用于可视化。除非另有说明，以下性能数据均为作者或公司自己给出的结果。

**潜在空间预测器**

- **V-JEPA 2 / V-JEPA 2-AC**（Meta，2025 年 6 月，arXiv 2506.09985）
  - 一个约 1B 参数的视频编码器（ViT-g），在超过一百万小时的视频上预训练。
  - 一个 300M 参数的动作条件预测器，基于不到 62 小时的 DROID 视频训练。
  - 通过交叉熵方法（cross-entropy method）模型预测控制朝目标图像进行规划，在新的实验室中实现了零样本抓取放置。
- **RoboJEPA**（arXiv 2610.10515，2026 年 10 月）
  - 将潜在预测器扩展到 8B 参数，使用来自 12 种具身形态的约 15,000 小时视频，其中约 6,700 小时带有同步动作。
  - 报告称潜在“想象误差”随计算量呈二阶幂律变化，并与下游规划性能相关。
- 由 Yann LeCun 联合创立的 **AMI Labs** 完成了 10.3 亿美元的种子轮融资（2026 年 3 月），用于构建在表征空间中进行预测的世界模型。

**交互式生成世界**

- **Genie 3**（Google DeepMind，2025 年 8 月）：以 24 fps 和 720p 进行实时交互式生成，可保持数分钟的一致性。
- **Project Genie**（2026 年 1 月）：面向美国 Google AI Ultra 订阅用户的实验性原型，2026 年 5 月扩展了基于 Street View 的场景。
- **Dreamer 4**（arXiv 2509.24527）：完全在离线世界模型内部训练智能体，并在 Minecraft 中获得了钻石。它被定位为机器人领域的范本，因为在机器人领域在线 RL 并不安全。

**用于策略评估的世界模型**

- **Ctrl-World**（arXiv 2510.10125，ICLR 2026）
  - 一个多视角、动作条件的 DROID 世界模型。
  - 无需真实执行即可对策略进行排序。
  - 在想象出的成功轨迹上进行微调，使新指令的成功率从 38.7% 提升到 83.4%。
- **Google DeepMind 基于 Veo 的评估器**（arXiv 2512.10675）
  - 已通过 Gemini Robotics 检查点的 1,600 多次真实试验进行验证。
  - 用于探测分布外场景和安全场景。

**视频加动作（“世界动作模型”）**

- **Cosmos Predict 2.5**（2025 年 10 月）与 **Cosmos Reason 2**（2026 年 1 月）。
- **Cosmos 3**（2026 年 5 月 31 日）：将 VLM 推理器与一个同时输出视频和动作的扩散生成器耦合。
- **DreamZero**（arXiv 2602.15922）：一个 14B 的自回归视频扩散世界动作模型，以 7 Hz 闭环运行。
- **1X 的世界模型**（2026 年 1 月）：一个 14B 的视频模型，适配了第一人称人类视频和 NEO 日志，并配有一个将想象帧转换为动作的逆动力学模型。

上文列出的失效模式（模型被利用、物理上错误的接触、误差累积）仍未解决。变化在于，预测模型如今承担了可度量的任务级角色：数据生成、评估以及策略骨干网络。

**更新：2026 年 10 月至 12 月**

- **通过可微模型进行控制。** [SuperMimic](https://arxiv.org/abs/2610.28480)（CoRL 2026 最佳论文）通过对较短的想象推演进行反向传播来训练人形机器人跟踪策略。在一块 GPU 上训练三小时，其回报即超过一个在 128 块 GPU 上训练七天的跟踪器。一项后续研究发现，[0.5% 的推演占据了 22% 的梯度范数，且未得到仿真器的证实](https://arxiv.org/abs/2611.27648)。
- **与 VLA 的对等比较。** 在动作专家和数据相同的条件下，世界动作模型[在 114 项仿真任务中胜出 62 项，另有 20 项打平](https://arxiv.org/abs/2612.41454)。在扰动条件下，其领先幅度进一步扩大。去掉视频监督后，它在全部六种设置中都落后于 VLA。
- **从失败中学习。** [LoopWAM](https://arxiv.org/abs/2610.18873) 同时在成功和失败的执行轨迹上训练，经过三轮迭代，RoboChallenge 成功率从 23.67% 提高到 43.33%。
- **潜在空间模型。** [V-JEPA 2.1](https://arxiv.org/abs/2603.14482)（2026 年 3 月）增加了稠密预测损失，并报告真实抓取成功率比 V-JEPA 2-AC 高 20 个百分点。
- **生成。** [Genie 4](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/introducing-genie-4/)（2026 年 10 月）增加了声音和实时文本控制，但没有报告机器人方面的结果。
""",
    "06_vla_and_embodied_foundation_models/06_diffusion_policy_and_action_generation": """
**流匹配已成为开放与工业界 VLA 中默认的连续动作生成器。** 例子包括：

- π0、π0.5 与 π0.7；
- GR00T；
- SmolVLA；
- X-VLA；
- RDT2-FM；
- LingBot-VLA；
- Galaxea G0。

**面向延迟的执行方式有所改进。** Physical Intelligence 的 Real-Time Chunking（2025 年 6 月）在执行当前动作块的同时生成下一个动作块，并约束新动作块与仍在执行中的动作保持一致，从而消除了动作块边界处的停顿与不连续。

**RL 如今已能作用于流策略与扩散策略。**

- **πRL**（arXiv 2510.25889）为流匹配 VLA 推导出可处理的似然，或基于 SDE 的探索方式。
- **RECAP**（π\\*0.6）则改为以学到的优势值作为流策略的条件输入。

**TRI 的大型行为模型研究**（arXiv 2507.05331，2025 年 7 月）是对基于扩散的多任务策略最为严谨的公开评估。该研究使用了约 1,700 小时的数据、约 1,800 次真实试验以及超过 47,000 次仿真执行。总体而言，经过微调的多任务模型优于单任务基线，在分布偏移下优势最为明显，并且所需的任务特定数据显著更少。

**离散词元化并未消失。**

- RDT2 提供了残差 VQ 变体。
- RSS 2026 入围论文“OAT: Ordered Action Tokenization”重新审视了词元设计。

**更新：2026 年 10 月至 12 月**

- **[FlowDPG](https://arxiv.org/abs/2606.22303)**（Skild AI，CoRL 2026）将确定性策略梯度用于流策略，而无需对积分步骤进行反向传播。在一项 AirPods 装配任务上，它报告行为克隆的成功率为 64%，离线 RL 后为 88%，在线 RL 后为 92%，每种方法各进行 25 次试验。
- **对视频与动作联合去噪**如今已成为主流的替代方案，可取代仅输出动作的动作头，GR00T 2 即为一例。
""",
    "06_vla_and_embodied_foundation_models/07_generalist_vs_specialist": """
2025–2026 年的证据使这场争论更加清晰，但并未使之终结。

**支持通用模型的一方**

- TRI 对大型行为模型的严谨研究（2025 年 7 月）发现，经过微调的多任务策略总体上优于单任务专用模型，不过许多单项任务的比较并不具有统计显著性。它们对分布偏移也更鲁棒，并且所需的任务数据少得多。
- Physical Intelligence 报告称，单个 π0.7 模型即可与其自家经 RL 微调的 π\\*0.6 任务专用模型相当（2026 年 4 月，arXiv 2604.15483，作者自行评估）。

**支持专用模型的一方**

- 已报道的最可靠部署仍是将通用预训练与任务特定的后训练和 RL 相结合：π\\*0.6 用于意式浓缩咖啡与洗衣任务，以及 Dyna 的餐巾折叠。
- 全身人形机器人系统仍保留学习型但专用的低层控制器，Helix 02 的 S0 即为一例。
- Gemini Robotics 2 报告的拾取成功率表明，广泛的通用性距离工业级可靠性仍有多远（公司数据）：从桌面拾取为 68.4%，从地面拾取为 45.7%，从货架拾取为 76.3%。

务实的综合观点是“通用初始化，专用认证”：以共享预训练获得广度，再辅以针对每次部署的数据、RL 和验证来保证可靠性。

**更新：2026 年 10 月至 12 月**

- **出现了第三类竞争者：未经机器人训练的通用多模态模型。** 在包含 3,800 次实体试验的 [PhAIL](https://arxiv.org/abs/2612.16633) 中，零样本的 GPT-6.2 Astra 完成了 81.1% 的任务，世界动作模型与视频动作模型为 61%–68%，标准 VLA 为 37%–52%，人类遥操作员为 95.6%。
- **按速度排序，名次则会反转。** 在 12 月 27 日的[实时榜单](https://phail.ai/)上，领先的语言模型每分钟完成 0.60 项任务，而最佳学习型策略为 2.92 项。
- **多步任务尚无人解决。** 在 PhAIL 中，所有自主系统在多步任务上的完成率均不超过 37%。
""",
}
