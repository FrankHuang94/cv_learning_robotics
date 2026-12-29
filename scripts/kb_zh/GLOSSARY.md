# English to Simplified Chinese conventions

Used for every string in `scripts/kb_zh/`. Follow it when adding translations so terms stay consistent across notes.

## Rules

- Translate into fluent, precise academic Simplified Chinese. Translate every sentence; do not summarize.
- Keep unchanged: model, system, dataset, benchmark and company names, LaTeX inside `\( \)` and `\[ \]`, code identifiers, file paths, URLs, numbers and units.
- Paper titles stay in English. A key term may carry its English in parentheses on first use.
- Use Chinese punctuation in prose and ASCII punctuation inside math and code. Keep the markdown structure identical.
- Dates: 2026 年 8 月 19 日. Money: 5.2 亿美元 or 3420 亿元人民币, converted exactly.
- Keep evidence hedges: company-reported 公司自报, reported 据报道, claims 声称, unverified 未经证实, preprint 预印本.
- Optional Chinese names for companies: Unitree（宇树）, AgiBot（智元）, Galbot（银河通用）, UBTech（优必选）, XPeng（小鹏）, Xiaomi（小米）, ByteDance（字节跳动）, Ant Group（蚂蚁集团）.

## Terms

| English | Chinese | English | Chinese |
|---|---|---|---|
| robotics-first | 机器人优先 | robotics CV | 机器人计算机视觉（机器人 CV） |
| VLA | 视觉-语言-动作模型（VLA） | VLM | 视觉语言模型（VLM） |
| world model | 世界模型 | world action model | 世界动作模型 |
| embodied AI | 具身智能 | embodied foundation model | 具身基础模型 |
| embodiment | 具身形态（本体） | cross-embodiment | 跨具身 |
| affordance | 可供性 | grounding | 接地 |
| grasp | 抓取 | manipulation | 操作 |
| mobile manipulation | 移动操作 | loco-manipulation | 行走操作 |
| dexterous | 灵巧 | bimanual | 双臂 |
| humanoid | 人形机器人 | whole-body control | 全身控制 |
| end effector | 末端执行器 | gripper | 夹爪 |
| proprioception | 本体感觉 | visuotactile | 视触觉 |
| pose / 6D pose | 位姿 / 6D 位姿 | calibration | 标定 |
| extrinsics / intrinsics | 外参 / 内参 | reprojection error | 重投影误差 |
| state estimation | 状态估计 | odometry | 里程计 |
| loop closure | 回环检测 | bundle adjustment | 光束法平差 |
| point cloud | 点云 | voxel / mesh | 体素 / 网格 |
| occupancy | 占据 | free space | 自由空间 |
| 3D Gaussian Splatting | 3D 高斯泼溅（3DGS） | neural field | 神经场 |
| scene graph | 场景图 | semantic mapping | 语义建图 |
| open-vocabulary | 开放词汇 | feed-forward | 前馈式 |
| spatial intelligence | 空间智能 | object permanence | 物体恒存性 |
| policy | 策略 | rollout | 推演 / 执行轨迹 |
| action chunking | 动作分块 | action head / expert | 动作头 / 动作专家 |
| flow matching | 流匹配 | diffusion policy | 扩散策略 |
| tokenization | 词元化 | latent | 隐变量 / 潜在表示 |
| teleoperation | 遥操作 | demonstration | 示范 |
| imitation learning | 模仿学习 | behavior cloning | 行为克隆 |
| fine-tuning | 微调 | co-training | 联合训练 |
| sim-to-real | 仿真到现实（sim2real） | domain randomization | 域随机化 |
| closed-loop / open-loop | 闭环 / 开环 | receding horizon | 滚动时域 |
| success rate | 成功率 | benchmark | 基准 |
| ablation | 消融 | baseline | 基线 |
| leakage | 数据泄漏 | ground truth | 真值 |
| out-of-distribution | 分布外 | distribution shift | 分布偏移 |
| uncertainty | 不确定性 | abstention | 拒绝执行 / 弃权 |
| recovery | 恢复 | failure mode | 失效模式 |
| intervention | 人工干预 / 干预 | reset | 重置 |
| deformable | 可变形 | articulated | 铰接 |
| egocentric | 第一人称（自我中心） | event camera | 事件相机 |
| latency | 延迟 | throughput | 吞吐量 |
| impedance control | 阻抗控制 | visual servoing | 视觉伺服 |
