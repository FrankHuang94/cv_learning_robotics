# 2026 年产业现状

> **英文原文：** [Industry Status 2026](../../robotics-cv-knowledge-base/10_frontier_2024_2026/08_industry_status_2026.md)  
> **最后更新：** 2026-12-29  
> **难度级别：** 前沿  
> **对机器人的意义：** 这是一个非常新且快速变化的领域；此处的论断具有时效性，应与经过独立复现的证据加以区分。评估“2026 年产业现状”这一主题，必须看它对物理决策的影响，而不能仅看被动识别的准确率。  
> **相关章节：** [未来路线图](07_future_roadmaps.md)、[知识库索引](../INDEX.md)

> **前沿提示：** 内容非常新，可能快速变化。公司发布的演示被视为某一方向的证据，而非通用能力的独立证明。

## 概述

前沿正在向以下方向汇聚：异构数据联合训练、连续动作生成器、分层推理、跨具身迁移、开放世界语义以及预测式场景模型。演示效果的进步快于标准化评测的发展。关键的未知问题包括：缩放曲线在精心策划的设置之外是否依然成立；公司视频中究竟包含多少真正的自主性；习得策略能否从罕见的接触失效中恢复；以及可靠性在数小时而非短回合的尺度上如何变化。因此，除非附有方法、数据和可重复的测试，2026 年的证据都应被视为暂定结论。

机器人优先的视角关心的不是模型能否描述一幅图像，而是它能否维持进行干预所需的正确状态。相关状态包括位姿、自由空间、铰接结构、支撑关系、容纳关系、材质、接触、不确定性，以及在动作作用下的预期变化。由于动作会改变观测，感知与控制构成了一个耦合的动力学系统。这使得标定、时间一致性、恢复以及分布外检测成为首要的研究关切。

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

前沿证据应表示为一组带日期的论断 $`C=\{(c_i,s_i,t_i,r_i)\}`$，其中 $`s_i`$ 为来源，$`t_i`$ 为日期，$`r_i`$ 为可复现性等级。
同行评审论文、开放的模型检查点（checkpoint）、公司技术报告与演示视频所提供的证据各不相同，不应被压缩为单一的能力排名。
关于通用性的论断需要明确的训练-测试边界；关于自主性的论断则需要说明重置、干预、远程操作以及结果筛选的情况。

对于 **2026 年产业现状**，论文级别的问题规范应明确给出随机变量、坐标系、预测时域以及决策接口。它还应陈述那些常被隐藏的假设：场景是静态还是动态的，传感器是经过标定的还是存在漂移，物体是已知的还是开放集合的，交互是刚性的还是可变形的，以及是否允许测试时自适应或人工纠正。这些假设比模型名称更精确地界定了真正要解决的问题。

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

1. 对于2026 年产业现状，哪些隐变量是必要且充分的？如何通过干预而不仅仅依靠探针（probe）来检验其充分性？
2. 在哪些分布偏移下，所提出的表示会平稳退化、出现校准失准，或产生自信却不安全的动作？
3. 在数据、计算量、控制频率以及特权几何信息都与模块化基线相匹配之后，端到端学习究竟带来了哪些收益？
4. 主动感知或接触能否比增大模型规模或增加示范数量更高效地降低不确定性？
5. 性能如何随任务多样性、环境多样性、具身形态多样性和轨迹数量的独立变化而扩展？
6. 哪些失效能够被足够早地检测出来，从而实现拒绝执行、重新规划或请求人类协助？这些安全措施的代价又是什么？

## 关键系统/方法/论文

| 名称 | 年份 | 类型 | 意义 |
|------|------|------|------|
| OpenVLA | 2024 | 开源 VLA | 使 VLA 的训练与适配过程可检视 |
| pi0 | 2024 | 流匹配 VLA | 将预训练语义与连续动作生成相结合 |
| Gemini Robotics | 2025 | VLA | 将多模态模型扩展到灵巧的物理动作 |
| Helix | 2025 | 人形机器人 VLA | 展示了异步的语义推理与 200 Hz 控制 |
| pi0.5 | 2025 | VLA | 借助异构联合训练面向未见家庭环境的泛化 |
| pi\*0.6 (RECAP) | 2025 | 经强化学习精调的 VLA | 基于经验与人工干预、以优势为条件的强化学习 |
| Gemini Robotics 1.5 / 2 | 2025 | 推理器 + VLA | 将具身推理规划器与 VLA 配对；第 2 版加入人形机器人全身控制 |
| V-JEPA 2 | 2025 | 隐空间世界模型 | 支持动作条件规划的自监督视频模型 |
| Helix 02 | 2026 | 人形机器人 VLA | 在 200 Hz 策略之下新增 1 kHz 的学习型全身控制器 |
| Cosmos 3 | 2026 | 世界基础模型 | 统一物理推理、视频生成与动作生成的开放模型 |
| GR00T 2 | 2026 | 世界动作模型 | 在夹爪、灵巧手与人形机器人上联合预测未来视频与动作 |

这些系统不应被解读为一张线性的排行榜。它们对标定、数据获取、动作空间、环境结构以及评估方式做出了不同的假设。最有用的比较方式是追问：在目标机器人的部署场景中，哪些假设依然成立。

## 基准/数据集/评估

| 基准或数据集 | 任务 | 指标 | 意义 |
|--------------|------|------|------|
| SimplerEnv | VLA 评测 | 真实-仿真相关性与成功率 | 尝试实现可扩展的策略对比 |
| LIBERO | 知识迁移 | 任务成功率 | 测试多种泛化设定 |
| BEHAVIOR-1K | 家庭活动 | 任务与谓词成功率 | 推动评测转向长时程物理状态变化 |
| RoboArena | 分布式真实机器人评估 | 成对偏好排名 | 以众包盲测 A/B 对比评估通用策略 |
| BEHAVIOR Challenge 2025 | 长时程家务任务 | 部分得分 Q-score | 五十个完整长度任务暴露了长时程能力差距 |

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

- [Open X-Embodiment / RT-X 项目主页](https://robotics-transformer-x.github.io/)
- [OpenVLA 项目主页](https://openvla.github.io/)
- [Octo 项目主页](https://octo-models.github.io/)
- [Physical Intelligence pi0 博客](https://www.pi.website/blog/pi0)
- [Physical Intelligence pi0.5 博客](https://www.pi.website/blog/pi05)
- [Figure Helix（Figure AI 官方发布）](https://www.figure.ai/news/helix)
- [Gemini Robotics（Google DeepMind 博客）](https://deepmind.google/blog/gemini-robotics-brings-ai-into-the-physical-world/)
- [NVIDIA GR00T 开发者页面](https://developer.nvidia.com/isaac/gr00t)
- [Physical Intelligence pi\*0.6（RECAP）论文](https://arxiv.org/abs/2511.14759)
- [Gemini Robotics 1.5（Google DeepMind 博客）](https://deepmind.google/blog/gemini-robotics-15-brings-ai-agents-into-the-physical-world/)
- [V-JEPA 2 论文](https://arxiv.org/abs/2506.09985)
- [RoboArena 论文](https://arxiv.org/abs/2506.18123)
- [NVIDIA Cosmos 3 发布](https://nvidianews.nvidia.com/news/nvidia-launches-cosmos-3-the-open-frontier-foundation-model-for-physical-ai)
- [NVIDIA GR00T 2 项目主页](https://research.nvidia.com/labs/gear/gr00t-2/)
- [PhAIL 真实机器人基准论文](https://arxiv.org/abs/2612.16633)
- [Robotics: Science and Systems 会议论文集](https://www.roboticsproceedings.org/)
- [CoRL 2025 会议论文集](https://proceedings.mlr.press/v305/)
