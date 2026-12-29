"""Simplified Chinese translations of kb_recent.RECENT_UPDATES, part D (entries [35:])."""

RECENT_UPDATES_ZH_D = {
    # ------------------------------------------------------------ 10 frontier
    "10_frontier_2024_2026/00_state_of_the_field": """
**研究现状快照，2026 年 12 月 29 日**

- **两类模型目前并列领先。** 一类是上层带有推理层的 VLA，另一类是同时预测视频与动作的世界动作模型。首个条件匹配的对比显示后者略占优势，且扰动越大优势越明显。
- **通用多模态模型无需机器人训练即可控制机器人。** 它们能完成大多数简单任务，但速度慢、成本高，且不擅长接触操作。
- **人类视频是最大规模模型的主要预训练来源**，机器人数据则用于接地与微调。
- **强化学习已在真实机器人机队上运行**，但往往不公布成功率。
- **评估变得更严格，结果也不再那么好看。** 带置信区间的真机试验显示，多步任务的成功率最高只有 37%。多个常用仿真基准被发现可以靠捷径完成。
- **开放模型**已覆盖上述大部分思路：openpi、GR00T N1.7、MolmoAct 2、X-VLA、SmolVLA、RDT2 与 LingBot-VLA 2.0。

**产业现状快照，2026 年 12 月 29 日**

- **资本处于历史最高水平。** 据 Crunchbase 统计，2026 年截至约 6 月中旬，机器人领域风险投资已达 188 亿美元，超过 2025 年全年的 150 亿美元。
- **公开市场已经打开。** Unitree（宇树）于 2026 年 8 月在上海上市；Agility 于 11 月成为首家在美国上市的人形机器人专业公司。
- **出货量成倍增长。** 据 Counterpoint 统计，2026 年前九个月人形机器人出货量超过 38,000 台。IDC 预计全年约为 70,000 台，而 2025 年为 18,000 台。
- **大多数机器人用于科研、教育、表演和数据采集。** 工厂应用仍处于试点阶段。
- **公开的最佳可靠性数据仍然平平。** Atlas 在 Hyundai 佐治亚州工厂完成了 98% 的零件排序，约每 20 分钟需要一次人工干预，速度约为要求的一半。

**差距所在。** 资金、出货量与演示的增长，远远快于经独立测量并计入人工干预的可靠性。
""",
    "10_frontier_2024_2026/04_spatial_intelligence": """
**具身推理模型如今会给出显式的空间输出。**

- **Gemini Robotics-ER 1.5、1.6 与 2** 输出点、边界框、轨迹以及成功与否的判断。
- **NVIDIA 的 Cosmos Reason 2**（2026 年 1 月）新增了 2D 与 3D 点定位能力。
- **MolmoAct** 生成具备深度感知的词元以及图像空间中的路径点规划。

**来自前馈模型的几何。** 在视觉方面，前馈式 3D 与 4D 重建已快到足以充当空间前端。CVPR 2025 最佳论文 VGGT 与 CVPR 2026 最佳论文 D4RT（从视频进行前馈式动态重建）是其中的里程碑；详见 3D 相关笔记。

**意义所在。** 这些进展共同使上文所述“在机器人坐标系中给出空间答案”这一要求得以大规模检验。然而，基准仍很少通过实际执行的动作来验证空间答案。

**更新：2026 年 10 月至 12 月**

- **[Molmo 3](https://allenai.org/blog/molmo3)**（Ai2，2026 年 12 月）是一个开放的视觉语言模型，在指点能力之外新增了度量深度、表面法线、多视图对应和 3D 边界框。
- **[World Labs 的 Atlas](https://arxiv.org/abs/2612.12474)**（2026 年 12 月）把重建与生成视为同一个视图合成问题。World Labs 现已并入 AMD。
- **干扰物仍会破坏空间接地。** 在 [MolmoSpaces-CommonSense](https://arxiv.org/abs/2610.41377) 中，随着干扰物增多，成功率下降一半以上；在杂乱场景中，策略有 30% 的时候会拿错物体。
""",
    "10_frontier_2024_2026/05_world_model_vs_vla": """
**对于“世界模型还是 VLA”这一问题，2026 年的答案日益趋向“二者合于同一网络”。**

世界动作模型联合预测未来观测与动作。示例包括：

- NVIDIA 的 DreamZero，即 GR00T 2 的前身；
- Cosmos 3；
- Unitree 的 UnifoLM-WMA-0。

1X 于 2026 年 1 月推出的世界模型是两阶段的同类方案：先由一个 14B 视频模型想象推演过程，再由单独训练的逆动力学模型还原出动作。

在所有这些系统中，动作学习在一定程度上转化为基于想象未来的逆动力学问题。

**潜在预测式方案保留了二者的分离。** V-JEPA 2-AC 与 RoboJEPA 在表征空间而非像素空间中进行规划，并保留独立的规划器。AMI Labs 称其正朝同一方向构建系统。

**可问责性。** 上文所论证的区分（架构上的可问责性）依然适用。联合模型应报告：

- 其能力中有多少来自视频先验、多少来自动作数据；
- 控制频率（DreamZero 报告的闭环频率为 7 Hz）；
- 在执行前是否将想象的推演与现实进行核对。

**更新：2026 年 10 月至 12 月**

- **首个受控对比支持世界动作模型，但有前提。** 在骨干网络、动作专家和数据均匹配的条件下，世界动作模型[在 114 个仿真任务中赢得 62 个，另有 20 个打平](https://arxiv.org/abs/2612.41454)。它在 LIBERO 上领先 1.05 个百分点，在加入扰动的 LIBERO-Pro 上领先 9.08 个百分点。在真实任务中，两者得分为 78% 对 72%。
- **这一优势依赖视频监督。** 同一模型在训练时去掉视频监督后，在全部六种设置中都不如 VLA。
- **耦合方式比特征内容更重要。** [九个视频特征可读出程度相当的变体](https://arxiv.org/abs/2612.21654)在分布外的表现差异很大，而最好的一个在分布外也只达到约 14%。
- **新的第三种选择。** 直接控制机器人的通用多模态模型如今在简单任务上具有竞争力，但随着接触要求提高会失败。
""",
    "10_frontier_2024_2026/07_future_roadmaps": """
**以 2026 年 12 月的证据检验先前的预期**

- **分层架构、连续动作头与端侧推理：** 按预期取得进展。
- **世界模型作为数据引擎：** 实现速度快于预期。世界模型还成为评估器与策略骨干网络，GR00T 2 是最明显的例子。
- **恢复与无人值守运行：** 首批人工干预率数据已经出现，例如 Boston Dynamics 的 Atlas 试点。独立测量仍然缺失。

**自 2026 年 10 月快照以来已有结果的事项**

- NVIDIA 于 11 月 9 日以 GR00T 2 之名发布了 GR00T N2。
- Agility 于 11 月 5 日完成上市。
- CoRL 2026 与 2026 年 BEHAVIOR Challenge 均于 11 月举行。

**2027 年值得关注的事项**

- **GR00T 2：** 所承诺的代码与权重的发布，以及独立评估。
- **Tesla Optimus V3：** 设计亮相与真实产量。
- **1X NEO：** 首批得到确认的家庭交付。
- **Hyundai 与 Boston Dynamics：** Atlas 能否在 2027 年内于生产中达到要求的速度。
- **香港上市：** AgiBot（智元）及其他中国人形机器人厂商的进展。
- **ISO 25785-1：** 该标准针对必须主动保持平衡的机器人，看其能否走出委员会草案阶段。
- **贸易规则：** 美国设备授权限制与中国出口许可对科研硬件的影响。
""",
    # ---------------------------------------------------------- 11 resources
    "11_datasets_papers_labs/01_must_read_papers": """
2025 年中以来新增的必读文献，按主题分组。

**策略与 VLA**

- **π\\*0.6 / RECAP**（arXiv 2511.14759）：面向 VLA 的、基于经验与纠正的强化学习。
- **TRI, "A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation"**（arXiv 2507.05331）。
- **SmolVLA**（arXiv 2506.01844）。
- **X-VLA**（arXiv 2510.10274，ICLR 2026）。
- **RDT2**（arXiv 2602.03310，ICML 2026）。
- **π0.7: a Steerable Generalist Robotic Foundation Model with Emergent Capabilities**（arXiv 2604.15483）。
- **MEM：多尺度具身记忆（multi-scale embodied memory）**（arXiv 2603.03596）。

**世界模型**

- **V-JEPA 2**（arXiv 2506.09985）：支持动作条件规划的自监督视频世界模型。
- **Dreamer 4**（arXiv 2509.24527）。
- **Ctrl-World**（arXiv 2510.10125，ICLR 2026）。
- **在 Veo 世界模拟器中评估 Gemini Robotics 策略（Evaluating Gemini Robotics policies in a Veo world simulator）**（arXiv 2512.10675）。
- **DreamZero: World Action Models are Zero-shot Policies**（arXiv 2602.15922）。
- **RoboJEPA**（arXiv 2610.10515）。

**面向 VLA 的强化学习**

- **SimpleVLA-RL**（arXiv 2509.09674）。
- **πRL**（arXiv 2510.25889）。

**评估**

- **RoboArena**（arXiv 2506.18123，CoRL 2025）。

**获奖论文**

- **OmniRetarget**（arXiv 2509.26633；ICRA 2026 最佳会议论文奖，与 SymSkill 共同获奖）。
- **"Do You Know Where Your Camera Is? View-Invariant Policy Learning with Camera Conditioning"**（ICRA 2026 机器人学习最佳论文奖）。
- **D4RT**（CVPR 2026 最佳论文）：前馈式 4D 重建。

**感知与几何**

- **VGGT**（CVPR 2025 最佳论文）。
- **MASt3R-SLAM**（CVPR 2025）。
- **CUT3R**（CVPR 2025）。
- **π³**（ICLR 2026）。
- **MapAnything**（3DV 2026）。
- **Depth Anything 3**（arXiv 2511.10647）。
- **FoundationStereo**（CVPR 2025）。
- **DINOv3**（Meta，2025 年 8 月）。
- **SAM 3: Segment Anything with Concepts**（ICLR 2026）。
- **EgoDex**（ICLR 2026）。

**2026 年 12 月新增**

- **[What Are We Actually Benchmarking in Robot Manipulation?](https://arxiv.org/abs/2606.04233)**（CoRL 2026 口头报告）：在相信任何仿真分数之前，请先读这一篇。
- **[LIBERO-PRO](https://arxiv.org/abs/2510.03827)** 与 **[LIBERO-Plus](https://arxiv.org/abs/2510.13626)：** 高分如何在微小改动下崩塌。
- **[PhAIL](https://arxiv.org/abs/2612.16633)：** 一套在真实机器人上比较策略、语言模型与人的统计设计。
- **[WAM Beats VLA on Most Tasks in a Controlled Comparison](https://arxiv.org/abs/2612.41454)：** 迄今对这两类模型最干净的检验。
- **[An Unexpected Robot Policy](https://arxiv.org/abs/2609.24170)：** 将通用语言模型用作操作策略。
- **[SuperMimic](https://arxiv.org/abs/2610.28480)**（CoRL 2026 最佳论文）：通过可微世界模型学习人形机器人控制。
- **[RoboTTT](https://arxiv.org/abs/2607.15275)**（CoRL 2026 最佳学生论文）：把上下文长度作为一个扩展维度。
- **[Executable but Not Composable](https://arxiv.org/abs/2612.30380)：** VLA 为何无法重新组合技能。
""",
    "11_datasets_papers_labs/02_major_labs_and_companies": """
截至 2026 年 12 月 29 日的公司状况。融资数字为公告时所报数据。

| 机构 | 方向 | 最新里程碑 |
|------|------|------------|
| Physical Intelligence | VLA 基础模型 | π0.7（2026 年 4 月）、API 测试版（2026 年 10 月）、π1（2026 年 12 月）；据报道以 206 亿美元估值融资 15 亿美元或以上（2026 年 12 月，公司尚未宣布） |
| Google DeepMind | Gemini Robotics VLA 与具身推理 | Gemini Robotics 2（2026 年 7 月）与 2.5（2026 年 11 月，仅限合作伙伴）；合作伙伴包括 Apptronik、Boston Dynamics 与 Agile Robots |
| NVIDIA | 算力、仿真、GR00T、Cosmos | Cosmos 3（2026 年 5 月）、GR00T 2 与 Isaac Lab 3.0（2026 年秋）；同意收购 Hugging Face（2026 年 9 月，预计 2027 年上半年完成交割） |
| Figure AI | 人形机器人与 Helix | 390 亿美元估值（2025 年 9 月）；Helix 02（2026 年 1 月）；据 BMW 称，Figure 03 在 BMW 的测试已结束（2026 年 10 月）；机队强化学习“The Loop”（2026 年 12 月） |
| Tesla | Optimus | Fremont 早期生产（2026 年 10 月）；目标在 2027 年底前后开始对外交付；V3 尚未亮相 |
| Boston Dynamics / Hyundai | 电动版 Atlas | 量产版 Atlas（2026 年 1 月）；佐治亚州工厂试点（2026 年 12 月）；Rohit Prasad 出任 CEO（2026 年 10 月） |
| Skild AI | 一个模型适配多种机器人本体 | 以超过 140 亿美元估值融资约 14 亿美元（2026 年 1 月） |
| Generalist AI | 大规模人工录制的操作数据 | GEN-1（2026 年 4 月）、GEN-1.6（2026 年 12 月）；据报道估值 30 亿美元（2026 年 8 月） |
| 1X | NEO 家用人形机器人、世界模型 | 开放预订（2025 年 10 月）；Hayward 工厂（2026 年 4 月）；截至 2026 年 12 月 28 日未宣布任何家庭交付 |
| Agility Robotics | Digit 物流人形机器人 | 在 Nasdaq 上市（2026 年 11 月 5 日）；预计 2026 年收入微乎其微 |
| Apptronik | Apollo 人形机器人 | 5.2 亿美元 A 轮扩展融资（2026 年 2 月）；与 GXO 签署至多 1,000 台的意向书（2026 年 11 月） |
| Agile Robots | 工业机器人与人形机器人 | 以 85 亿美元估值融资 5 亿美元（2026 年 11 月） |
| Unitree（宇树） | 低成本人形机器人与四足机器人 | 在上海上市（2026 年 8 月 19 日）；第三季度收入增长 70%，净利润下降 17.4% |
| AgiBot（智元） | 人形机器人与 GO 系列模型 | GO-2（2026 年 4 月）；2026 年第三季度出货份额最大（Counterpoint）；启动香港上市程序（2026 年 7 月） |
| UBTech（优必选） | Walker S 工业人形机器人 | 2025 年售出 1,079 台全尺寸人形机器人；Walker S3（2026 年 11 月） |
| Toyota Research Institute | 大型行为模型 | LBM 研究（2025 年 7 月）；Walden Robotics 分拆独立，由 Russ Tedrake 领导（2026 年 7 月） |
| Meta FAIR / AMI Labs | 潜在世界模型 | V-JEPA 2（2025 年 6 月）；AMI Labs 10.3 亿美元种子轮（2026 年 3 月） |
| OpenAI | 将通用模型应用于机器人 | 独立机器人团队解散（2026 年 11 月）；GPT-Ada 据报告在内部机器人任务上有所提升（2026 年 12 月） |
| Amazon | 仓储自动化 | 机器人达到一百万台及 DeepFleet（2025 年 7 月）；FAR-1 操作模型，据称已用于约 500 台机器人（2026 年 12 月） |
| Hugging Face | 开放工具链 | LeRobot v0.6.0（2026 年 7 月）；被 NVIDIA 收购的交易尚待完成 |

其他值得关注的动向：

- SoftBank 以 53.75 亿美元收购 ABB Robotics 的交易尚未完成交割。2026 年 11 月 4 日，中国禁止了对 ABB 在华机器人业务的收购。
- Mobileye 于 2026 年 2 月完成对 Mentee Robotics 的收购。
- SoftBank 于 2026 年 11 月完成对 RAI Institute 的收购。
- Microsoft 于 2026 年 1 月凭借 Rho-alpha 进入机器人领域。
""",
    "11_datasets_papers_labs/03_open_source_ecosystem": """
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
""",
    "11_datasets_papers_labs/04_conference_map": """
**奖项与亮点，2025 年中至 2026 年 7 月**

- **CoRL 2025（首尔）**
  - 最佳论文：UniFP（面向足式行走操作的统一位置与力控制）与 Fabrica（双臂多零件装配）。
  - 最佳学生论文：VideoMimic（面向情境化人形机器人控制的视觉模仿）。
- **NeurIPS 2025：** 举办了首届 BEHAVIOR Challenge。
- **ICRA 2026（维也纳）**
  - 最佳会议论文：OmniRetarget 与 SymSkill（共两个奖项）。OmniRetarget 还获得机器人操作与运动最佳论文奖。
  - 机器人学习最佳论文："Do You Know Where Your Camera Is?"
- **CVPR 2026（丹佛）**
  - 最佳论文：D4RT。
  - 最佳学生论文："Native and Compact Structured Latents for 3D Generation"（TRELLIS.2）。
  - SAM 3D 获得荣誉提名。
  - Embodied AI 研讨会以世界模型为主题。
- **RSS 2025（洛杉矶）：** 杰出论文奖授予 FEAST。
- **ICCV 2025：** Marr 奖授予 BrickGPT。
- **CVPR 2025：** 最佳论文授予前馈式多视图几何模型 VGGT。MegaSaM 与 Navigation World Models 获得荣誉提名。
- **RSS 2026（悉尼）**
  - 杰出论文：FlashSAC（面向高维控制的快速、稳定离策略强化学习）。
  - 杰出系统论文（为纪念 Seth Teller 而设）：NeuralActuator。杰出学生论文：Muninn。

**CoRL 2026 与 NeurIPS 2026**

- **CoRL 2026（奥斯汀，11 月 9–12 日）**
  - 最佳论文：SuperMimic，依据为[第一作者主页](https://qiayuanl.github.io/)。最佳学生论文：RoboTTT，依据为[实验室论文列表](https://ut-austin-rpl.github.io/publications/)。截至 12 月 29 日，官方页面仍只列出入围论文。
  - [官方名单](https://2026.corl.org/program/accepted-papers)共有 687 篇录用论文，其中 21 篇为口头报告，72 篇为 spotlight。
  - 会议期间举办了 2026 年 BEHAVIOR Challenge。
- **NeurIPS 2026（12 月）**
  - [主会 30,709 篇投稿中有 7,899 篇被录用](https://blog.neurips.cc/2026/12/04/reflections-on-the-neurips-2026-main-track-review-process/)。五篇最佳论文中没有一篇是机器人论文。
  - [HABIT](https://arxiv.org/abs/2606.31682) 是一个在有人在场的情况下录制的操作数据集，在 Evaluations and Datasets（评估与数据集）赛道获得亚军（runner-up）。
""",
    # ------------------------------------------------------------- 01 history
    "01_history/06_embodied_ai_2024_2026": """
**该时期后半段的压缩时间线**

- **2025 年**
  - **6 月：** V-JEPA 2、SmolVLA、Gemini Robotics On-Device、Real-Time Chunking。
  - **7 月：** ByteDance GR-3、TRI 的 LBM 研究、Skild Brain。
  - **8 月：** Genie 3、MolmoAct、Atlas LBM 演示、Jetson Thor 正式发售。
  - **9 月：** Gemini Robotics 1.5 与 ER 1.5；π0.5 开放权重；Figure 以 390 亿美元估值进行的一轮融资。
  - **10 月：** Figure 03；Cosmos Predict 2.5；1X NEO 开放预订。
  - **11 月：** π\\*0.6 与 RECAP；GEN-0。
  - **12 月：** GR00T N1.6；BEHAVIOR Challenge。
- **2026 年**
  - **1 月：** 量产版 Atlas 亮相 CES；1X 世界模型；Microsoft Rho-alpha；Skild 的 14 亿美元融资；Helix 02。
  - **2 月：** DreamZero。
  - **3 月：** MEM；GR00T N1.7 与 N2 预览版；Newton 1.0；Isaac Lab 3.0 开放早期访问。
  - **4 月：** π0.7；GEN-1；Gemini Robotics-ER 1.6；北京人形机器人半程马拉松。
  - **5 月：** Cosmos 3。
  - **6 月：** ICRA 与 CVPR 奖项；BMW 宣布测试 Figure 03。
  - **7 月：** Gemini Robotics 2；LeRobot v0.6。
  - **8 月：** Unitree 科创板 IPO。
  - **10 月：** RoboJEPA；Pi API 测试版；Isaac Lab 3.0 开放使用。

2024–2026 年的历史意义在于从单次演示转向工业化流水线。该流水线将大规模专有数据采集、强化学习后训练、世界模型数据引擎以及首批进入公开市场的人形机器人公司结合在一起。而独立的可靠性证据则全面滞后于这一切。

**2026 年下半年补充**

- **8 月：** Skild S1 与 GEN-1.5 可从单次示范中学习。
- **9 月：** GPT-6 Astra 在未经机器人训练的情况下领跑一项操作基准；Helix 2.5。
- **10 月：** Genie 4；Isaac Lab 3.0。
- **11 月：** CoRL 2026 在奥斯汀举行；GR00T 2；Gemini Robotics 2.5；Agility 在 Nasdaq 上市；OpenAI 解散其独立机器人团队。
- **12 月：** π1；PhAIL 真机基准；Hyundai 佐治亚州工厂的 Atlas 试点结果。
""",
    # ---------------------------------------------------------------- 12 meta
    "12_meta/02_how_to_update_this_database": """
**2026 年 12 月更新**

- 重新核查了 2026 年 10 月新增的论断，其中大多数已追溯到一手来源。少数产品细节（如发布价格）未重新核查。错误或夸大的论断已就地更正，并为每个“近期进展”章节补充了来源。
- 新增了 2026 年 10 月 18 日至 12 月 29 日期间的进展。另有十篇笔记首次设立“近期进展”章节。
- 77 篇笔记有了各自的“专题内容”章节。在此之前，其中大多数只有共用模板。
- 核查了 2026 年 6 月构建版本中的表格行，修正了错误的年份、指标与描述。
- 公式现在使用 [GitHub 能够渲染的定界符](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/writing-mathematical-expressions)。

**已知局限**

- 部分网站拒绝自动读取，包括 Physical Intelligence 自己的网站和若干新闻机构。来自这些网站的事实以 arXiv 版本或具名的二手报道为依据。
- 大多数性能数字仍由开发者自行报告。
""",
}
