"""Simplified Chinese translations of the rewritten 2025/2026 frontier notes."""

SPECIAL_ZH_C = {
    "02_2025_breakthroughs": """
2025 年上半年，前沿转向未见环境、人形机器人控制与分层时间尺度。Physical Intelligence 于 2025 年 4 月 22 日发布 pi0.5，强调异构联合训练以及向训练中未出现过的家庭环境的泛化。Figure 于 2025 年 2 月 20 日发布 Helix，将 7-9 Hz 的视觉语言模型（VLM）与 200 Hz 的视觉运动控制器配对，用于高维的人形机器人上半身动作。Google DeepMind 于 2025 年 3 月 12 日发布 Gemini Robotics 与 Gemini Robotics-ER，将源自 Gemini 的多模态推理扩展到物理动作与具身推理。

对这些系统的比较应保持审慎。pi0.5 报告了针对网络数据、多环境数据和跨具身数据的受控消融；Helix 提供了异常具体的架构、频率、参数量与遥操作细节，但仍属公司系统；Gemini Robotics 强调在各合作方平台上的通用性、交互性与灵巧性，但并非开放的训练方案。NVIDIA 的 GR00T 系列发布与 Isaac 工具链强化了一条以人形机器人数据生成和仿真为中心的平行路线。共同的趋势是“分层结构加异构数据”，而非收敛到某一种动作表示。

2025 年下半年又增添了四项具有持久意义的成果。其一，强化学习在模仿学习预训练之上回归：Physical Intelligence 的 pi*0.6 与 RECAP（2025 年 11 月）利用优势条件化的离线强化学习、自主经验与遥操作员纠正，报告在多样化衣物处理和意式浓缩咖啡任务上的吞吐量提升至两倍以上，在纸箱组装任务上的成功率也有所提高；与此同时，SimpleVLA-RL 和 piRL 等学术系统将在线强化学习扩展到开放 VLA。其二，世界模型开始承担控制角色：Meta 的 V-JEPA 2（6 月）借助一个在不足 62 小时机器人视频上训练的隐空间预测器，实现了零样本抓取-放置规划；DeepMind 的 Genie 3（8 月）实时生成可交互世界；Dreamer 4 完全在离线世界模型内部训练智能体；Ctrl-World 以及一个基于 Veo 的评估器无需物理执行即可对机器人策略进行排序。其三，“推理器加执行器”的分工在 Gemini Robotics 1.5 与 ER 1.5（2025 年 9 月 25 日）以及以 Cosmos Reason 为骨干网络的 GR00T N1.6（12 月）中变得明确。其四，数据与评估规模扩大：Generalist AI 报告了在超过 270,000 小时真实数据上的扩展律关系（GEN-0，11 月），TRI 发表了一项严谨的大型行为模型研究，RoboArena 引入了分布式盲测成对评估，而 NeurIPS BEHAVIOR Challenge 表明，即便最佳参赛方案在五十项仿真家庭任务上也仅获得约 26% 的部分得分。

在感知方面，前馈式几何方法摘得 CVPR 2025 最佳论文（VGGT），Meta 发布了 DINOv3（8 月）以及支持概念提示的 SAM 3（11 月），学习式立体匹配（FoundationStereo）成为可信的深度来源。开放发布通过 SmolVLA、openpi 中的 pi0.5 权重、X-VLA、RDT2 和 Galaxea G0 进一步扩展。硬件里程碑包括 Jetson Thor 全面上市（8 月）、Boston Dynamics 与 TRI 的全身 Atlas 行为模型（8 月）、Figure 03（10 月）以及 1X NEO 面向消费者的预订（10 月）。这一时期的大多数能力数字仍为开发者自行报告。
""",
    "03_2026_current_frontier": """
本文描述截至 2026 年 12 月 29 日的 2026 年研究前沿。大多数性能数字来自系统的开发者；存在独立复现的地方，文中会指明。

### 这一年的五个转变

1. **全身控制成为一种学习得到的技能。** Figure 的 [Helix 02](https://www.figure.ai/news/helix-02)（1 月）在 200 Hz 的视觉运动策略之下加入了一个 1 kHz 的学习式控制器。[Gemini Robotics 2](https://deepmind.google/blog/gemini-robotics-2-brings-whole-body-intelligence-to-robots/)（7 月）将 VLA 扩展到完整的人形机器人，拾取成功率视表面不同为 46-76%。CoRL 最佳论文 [SuperMimic](https://arxiv.org/abs/2610.28480) 借助可微世界模型，在数小时内训练出一个人形机器人跟踪策略。
2. **世界动作模型与 VLA 并列，成为默认设计之一。** [DreamZero](https://arxiv.org/abs/2602.15922)（2 月）和 [Cosmos 3](https://nvidianews.nvidia.com/news/nvidia-launches-cosmos-3-the-open-frontier-foundation-model-for-physical-ai)（5 月）催生了 [GR00T 2](https://research.nvidia.com/labs/gear/gr00t-2/)（11 月），后者联合预测视频与动作。
3. **策略获得了记忆与可引导性。** [MEM](https://arxiv.org/abs/2603.03596) 和 [RoboTTT](https://arxiv.org/abs/2607.15275) 将可用的历史延长到数分钟。[π0.7](https://arxiv.org/abs/2604.15483) 接受混合了文本、元数据和目标图像的提示。
4. **通用多模态模型成为机器人策略。** 9 月，参数冻结的 [GPT-6 Astra](https://arxiv.org/abs/2609.24170) 在 RoboDojo 上的 41 个策略中排名第一。到 12 月，这类模型已在 [PhAIL](https://arxiv.org/abs/2612.16633) 实体机器人基准上以完成率领先，但速度只有学习式策略的一小部分。
5. **评估跟了上来，并纠正了既有结论。** 一项[针对五个仿真基准的审查](https://arxiv.org/abs/2606.04233)发现，一个不接收语言输入的微型模型几乎能达到 LIBERO 上的最好结果。

### 最佳证据说明了什么

| 问题 | 2026 年的最佳证据 | 解读 |
|---|---|---|
| 世界动作模型是否优于 VLA？ | [匹配条件下的对比](https://arxiv.org/abs/2612.41454)：114 项仿真任务中 62 胜 20 平；真实任务中为 78% 对 72% | 优势不大，且取决于视频监督 |
| 策略能否重新组合已掌握的技能？ | [组合性研究](https://arxiv.org/abs/2612.30380)：几乎完全失败 | 尚未解决 |
| 机器人与人相比如何？ | [PhAIL](https://arxiv.org/abs/2612.16633)：最好的语言模型为 81.1%，人类遥操作员为 95.6%；在多步任务上，任何自主系统最高只有 37% | 简单任务已经接近，连续多步任务仍相去甚远 |
| 人类视频是否有帮助？ | [GR00T 2](https://research.nvidia.com/labs/gear/gr00t-2/)：使用完整数据集时，任务进度从 50% 升至 70% | NVIDIA 称有帮助；如何选择数据最好仍有争议 |
| 人形机器人能否胜任工厂工作？ | [Atlas 试点](https://bostondynamics.com/blog/actions-and-agents-for-long-horizon-work/)：完成 98% 的零件排序，约每 20 分钟一次人工干预，速度为要求的一半 | 在有人监督的条件下接近可用 |

### 长任务

[2026 年 BEHAVIOR Challenge](https://behavior.stanford.edu/challenge/) 的获胜方案完成了 100 项仿真家庭任务中的 48.2%。它是一个[编写并修复程序的视觉-语言智能体](https://arxiv.org/abs/2612.35965)，在合适的地方调用学习式策略。因此，显式结构重新具备了竞争力，只是如今由模型而不是由人来编写。Physical Intelligence 报告称，[π1](https://hol.org/blog/physical-intelligence-pi1)（12 月 16 日）在时长近七分钟的任务上仍能保持一半的期望进度。该测试由公司自行完成。

### 感知

动态场景的前馈式重建获得 CVPR 2026 最佳论文奖（[D4RT](https://arxiv.org/abs/2512.08924)）。SAM 3、DINOv3 和 VGGT 类模型已是标准前端。策略仍会在简单的感知变化上失败：[即使注意力跟随了被移动的物体，它们仍会伸向训练中见过的位置](https://arxiv.org/abs/2611.32206)。

### 2026 年底仍然缺少什么

- 持续数月、计入每一次人工干预的可靠性数据。Atlas 试点只覆盖了一周。
- 对各公司所报告的扩展律的独立复现。
- 最强系统的开放权重。GR00T 2 曾承诺于 12 月发布，但截至 12 月 29 日仍未找到。
- 将力觉和触觉作为最大规模模型的输入。
- 通用模型的安全行为。GPT-6 Astra 的首次真实机器人测试因出现不安全动作而中止。

### 阅读准则

在接受一项 2026 年的声明之前，先查明试验次数、人工干预情况、相对于人的速度，以及测试由谁进行。应优先采信带置信区间的实体实验结果，而不是仿真得分；在仿真得分中，应优先采信同时报告了基准扰动版本结果的得分。
""",
    "08_industry_status_2026": """
本快照的日期为 2026 年 12 月 29 日。除非注明来自监管申报文件、政府机构或独立来源，融资金额、产能和性能数字均为公司自报。

### 行业现状

- **产出增长了数倍。** Counterpoint 统计，[2026 年前九个月人形机器人出货超过 38,000 台](https://counterpointresearch.com/en/insights/global-humanoid-robot-shipments-top-16000-units-in-q3-2026-as-service)。IDC 预计[全年约 70,000 台，而 2025 年为 18,000 台](https://finance.jrj.com.cn/2026/12/27231059673138.shtml)。
- **多数买家并非工厂。** IDC 将 [2026 年上半年 69% 的出货量](https://www.idc.com/resource-center/blog/%E5%8D%8A%E5%B9%B4%E5%87%BA%E8%B4%A7-2-5-%E4%B8%87%E5%8F%B0%EF%BC%8C%E5%90%8C%E6%AF%94%E5%A2%9E%E9%95%BF432-1%EF%BC%9A%E5%85%A8%E7%90%83%E4%BA%BA%E5%BD%A2%E6%9C%BA%E5%99%A8%E4%BA%BA%E5%95%86%E4%B8%9A/) 归于科研教育、表演展示以及政府数据采集中心。2025 年全年这一比例为 83.8%，说明工业、零售和物流用途正在增长。
- **工厂证据稀少，且大多来自试点。** 已公布的最详细数字来自 Boston Dynamics 在 Hyundai 佐治亚州工厂进行的为期一周的 Atlas 试点：[完成 98% 的零件排序，约每 20 分钟一次人工干预，速度大约为要求的一半](https://bostondynamics.com/blog/actions-and-agents-for-long-horizon-work/)。
- **资本规模创下纪录。** 截至 12 月 29 日尚无全年总额公布，现有的各项统计采用了不同的定义。

### 出货量：各方数字为何不一致

| 时期 | Counterpoint | IDC | Omdia |
|---|---|---|---|
| 2025 年 | 约 16,000 | 18,000 | 2026 年 1 月公布为 13,317；后来被引用为约 15,000 |
| 2026 年上半年 | 超过 22,000 | 近 25,000 | 约 18,500（仅中国厂商） |
| 2026 年预测 | 高于 50,000 | 约 70,000 | 未找到 |

各分析机构对轮式底盘机器人是否算作人形机器人看法不一，统计的是产量、出货量还是交付量也各不相同。中国工业和信息化部公布的是产量：[上半年超过 40,000 台，全年预计超过 100,000 台](https://www.bjnews.com.cn/detail/1792402526129647.html)。Counterpoint 统计的第三季度份额为：AgiBot（智元）28.8%、Unitree（宇树）26.1%、UBTech（优必选）19.8%、Booster 5.3%、Galbot（银河通用）5.0%。

### 按证据区分的部署情况

- **付费商业运营。** Agility 报告 Digit 的运行时间超过 80,000 小时，但预计 [2026 年营收“微不足道”，而支出约为 1.83 亿美元](https://www.therobotreport.com/agility-robotics-expects-183m-in-expenses-in-2026-with-negligible-revenue/)。其被广泛引用的 3 亿美元积压订单，是[与一家关联方签订的、以达成里程碑为条件的单一合同](https://www.humanoidsdaily.com/news/agility-s-numbers-are-in-1-8m-in-sales-a-138m-loss-and-a-backlog-owed-to-an-insider)。UBTech [2025 年售出 1,079 台全尺寸人形机器人](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0331/2026033102607.pdf)，2026 年上半年售出 921 台。
- **试点与概念验证。** Hyundai 的 Atlas；Mercedes-Benz 产线上的 Apptronik Apollo 2，Google DeepMind 报告其[拣选与装箱成功率为 96%](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence)；以及一份附带条件的 [GXO 意向书，涉及至多 1,000 台 Apollo 机器人](https://gxo.com/news_article/gxo-apptronik-expand-humanoid-robotics-partnership/)。
- **一个值得警惕的案例。** 2025 年 Figure 02 在 BMW Spartanburg 工厂的试点确实为整车生产提供了支持，同一时间只有一台机器人工作。BMW 于 2026 年 6 月宣布在该厂开展 Figure 03 项目。10 月，BMW 告诉 Forbes，该项目[是一次使用两三台机器人的非生产性测试，已经结束，厂内没有 Figure 机器人在运行](https://www.forbes.com.au/news/innovation/brett-adcock-net-worth-figure-ai-humanoid-robots/)。
- **尚未交付。** [截至 12 月 28 日，1X 尚未宣布任何 NEO 家庭交付](https://www.humanoidsdaily.com/news/1x-neo-update-hints-bornich-christmas-present)。Tesla 表示 [Optimus 已在 Fremont 开始生产](https://assets-ir.tesla.com/tesla-contents/IR/TSLA-Q3-2026-Update.pdf)，但[对外交付的目标时间约为 2027 年底](https://electrek.co/2026/10/22/tesla-optimus-delivery-late-2027-hands-ai-problems/)，V3 设计也尚未展示。XPeng（小鹏）计划于 2027 年初在自有门店中训练 IRON 机器人。

### 资本与公开市场

- **私募融资。**
  - Figure：以 390 亿美元估值融资超过 10 亿美元（2025 年 9 月）。
  - Skild AI：以超过 140 亿美元估值融资约 14 亿美元（2026 年 1 月）。
  - Physical Intelligence：据报道[以 206 亿美元估值融资 15 亿美元或更多](https://thenextweb.com/news/physical-intelligence-1-5bn-20-6bn-valuation-pi1)（2026 年 12 月，公司未宣布）。
  - Agile Robots：[以 85 亿美元估值融资 5 亿美元](https://www.agile-robots.com/en/news/detail/physical-ai-leader-agile-robots-raises-500-million-series-f-funding/)（2026 年 11 月）。
  - NEURA Robotics：最高 14 亿美元，按里程碑支付（2026 年 6 月）。
  - Generalist AI：先以 20 亿美元估值融资 4 亿美元，随后[据报道以 30 亿美元估值再融资近 2 亿美元](https://techcrunch.com/2026/08/25/robotics-startup-generalist-reaches-3b-valuation-sources-say/)（2026 年 8 月）。
  - Genesis AI：以 35 亿美元估值融资 5 亿美元（2026 年 11 月）。
- **融资总额。** Crunchbase 统计，[截至 2026 年 6 月中旬前后为 188 亿美元](https://news.crunchbase.com/robotics/startup-venture-funding-surges-2026-data/)，已超过 2025 年全年的 150 亿美元；另一个不含国防领域的统计序列显示，[仅第三季度就有 99 亿美元](https://news.crunchbase.com/venture/q3-2026-us-china-robotics-startup-funding-jumps-physical-ai-push/)。这两个序列不能相加。
- **上市。**
  - UBTech 自 2023 年 12 月起在香港交易。
  - Unitree 于 2026 年 8 月 19 日在上海上市，发行价为 150.80 元人民币，[首日收于 845 元人民币](https://www.globaltimes.cn/page/202608/1368573.shtml)。12 月 29 日其股价在 682 元人民币附近。第三季度营收增长 70%，而[净利润下降 17.4%](https://wincountry.com/2026/10/28/unitrees-q3-profit-down-17-4-on-year-in-test-for-chinas-robotics-sector/)。
  - Agility 通过 SPAC 合并[于 2026 年 11 月 5 日开始在 Nasdaq 交易](https://www.agilityrobotics.com/content/agility-becomes-first-u-s-publicly-listed-pure-play-humanoid-robotics-company-begins-trading-today-on-nasdaq-as-aglt)，合并募集资金总额约 4.65 亿美元（未扣除费用），低于最初预计的 6 亿美元或更多。
  - AgiBot 于 2026 年 7 月启动香港上市程序，截至年底尚未上市。
- **收购。**
  - NVIDIA 同意收购 [LeRobot 的开发方 Hugging Face](https://www.sec.gov/Archives/edgar/data/0001045810/000104581026000078/nvda-20260902.htm)，预计于 2027 年上半年完成交割。
  - Mobileye 于 2026 年 2 月[完成对 Mentee Robotics 的收购](https://www.sec.gov/Archives/edgar/data/0001910139/000110465926047712/mbly-20260328x10q.htm)。
  - SoftBank 以 53.75 亿美元收购 ABB Robotics 的交易尚未交割：2026 年 11 月 4 日，[中国禁止了对 ABB 在华机器人业务的收购](https://group.softbank/en/news/press/20261106)。

### 模型与平台供应商

- **NVIDIA** 于 2026 年 11 月 9 日在 CoRL 上展示了 [GR00T 2](https://research.nvidia.com/labs/gear/gr00t-2/) 和 Isaac Lab 3.0。截至 12 月 29 日，项目页面仍写着代码将于 12 月发布。
- **Google DeepMind** 于 2026 年 11 月 10 日向合作伙伴发布 Gemini Robotics 2.5。
- **Physical Intelligence** 于 2026 年 10 月开放 API 测试版，并于 12 月 16 日发布 π1。
- **OpenAI** 于 2026 年 11 月[解散了独立的机器人团队](https://fortune.com/2026/11/13/openai-disbands-robotics-team-as-its-general-models-start-running-robots/)，如今将机器人控制作为其通用模型的一项能力来报告。
- **算力成本上升。** Jetson AGX Thor 开发者套件[于 2026 年 7 月从 3,499 美元涨至 5,499 美元](https://www.cnx-software.com/2026/07/22/nvidia-increases-the-price-of-jetson-modules-and-devkits-by-up-to-101/)。

### 政策、贸易与安全

- **美国。** 自 2026 年 7 月 28 日起，[新的外国制造移动机器人（包括人形机器人和四足机器人）须先获得有条件批准](https://docs.fcc.gov/public/attachments/DOC-423682A1.txt)，美国联邦通信委员会（FCC）才会予以授权。此前已获授权的型号不受影响。依赖 Unitree 硬件的实验室应核实具体型号的状态。
- **中国。** 自 2026 年 12 月 29 日起，[部分足式机器人、高扭矩关节以及相关软件和技术须取得出口许可证](http://www.xinhuanet.com/fortune/20261130/f60cc97f4bca4de198c1aa3b063125aa/c.html)。工业和信息化部与另外八个部门还发布了 [2026 年人形机器人标准体系指南](https://global.chinadaily.com.cn/a/202612/22/WS6b29ca31e4b03ebf851a3a51.html)。此前在 2025 年 11 月，国家发展改革委曾[就 150 余家人形机器人企业中的泡沫发出警示](https://fortune.com/2025/11/28/china-warns-of-bubble-risks-in-booming-humanoid-robots-arena/)。
- **标准。** 针对必须主动保持平衡的机器人的 ISO 25785-1 [仍是委员会草案](https://genorma.com/en/standards/iso-cd-25785-1)。对于传统工业机器人，[ANSI/A3 R15.06-2025](https://www.therobotreport.com/now-available-full-403-page-ansi-a3-r15-06-2025-robot-safety-standard/) 采纳了 ISO 10218:2025。

### 自动驾驶：衡量规模的相邻参照

Waymo 在 2026 年底达到[每周超过 925,000 次乘车、15 座城市和 7,000 余辆车](https://waymo.com/blog/2026/12/2026-year-in-review/)，略低于其一百万次的目标。Tesla 在得克萨斯州和佛罗里达州的八个市场运营，一项[基于其公开计数器的独立估算超过 1,900 万英里无监督行驶里程](https://teslanorth.com/2026/12/27/tesla-robotaxi-counter-19-million-estimated-miles/)。自动驾驶展示了成熟的部署证据应有的样子：连续多年报告的里程、事故和服务区域。人形机器人制造商很少公布这类数据。

### 如何解读这个行业的声明

- 生产、出货、交付和实际用于生产是四种不同的计数。要问清引用的是哪一种。
- 要询问人工干预率以及相对于人类工人的速度。以一半速度、在频繁提示下取得的 98% 完成率，是试点阶段的结果。
- 意向书、产能目标和关联方订单都应与客户收入区分开来。
- 查明现场有哪些人。BMW 表示，Figure 曾派出五到十人支持一次视频拍摄。
""",
}
