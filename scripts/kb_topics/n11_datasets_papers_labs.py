"""Topic notes for 11_datasets_papers_labs (dataset facts, licences, labs and venue dates checked 2026-12-29)."""

NOTES = {
    "00_must_know_datasets": r"""
### How to use this catalogue

Pick a dataset by the variable you need to vary (object, scene, robot, viewpoint, task), then check four things: the licence, whether camera calibration is included and trustworthy, how actions are defined and at what rate, and whether the test split holds out what you care about. Sizes below are the ones the authors state. Links go to the paper or project page.

### Robot manipulation demonstrations

| Dataset | Size and sensors | Good for | Main caveat |
|---|---|---|---|
| [Open X-Embodiment](https://arxiv.org/abs/2310.08864), 2023 | 1M+ trajectories, 22 robot types, pooled from 60 datasets | Cross-robot pretraining | Mixed action definitions, cameras and quality; a few sources dominate |
| [DROID](https://droid-dataset.github.io/), 2024 | 76k trajectories, 350 h, 564 scenes; Franka, two external stereo cameras and one wrist | Scene diversity on one robot | First calibrations were noisy; improved ones for 36k episodes came in April 2025 |
| [BridgeData V2](https://rail-berkeley.github.io/bridgedata/), 2023 | 60,096 trajectories, 24 environments, WidowX 250 | Cheap, reproducible baseline studies | Toy kitchens, light objects, low control rate |
| [AgiBot World](https://arxiv.org/abs/2503.06669), 2025 | 1M+ trajectories, 217 tasks, about 100 dual-arm robots | Long, bimanual and dexterous tasks | CC BY-NC-SA licence; one robot family |
| [RoboMIND](https://arxiv.org/abs/2412.13877), 2024 | 107k trajectories, 479 tasks, four robot types | Comparing embodiments under one protocol; 5k labelled failures | Lab scenes |
| [RH20T](https://rh20t.github.io/), 2023 | 110k contact-rich sequences with force, audio, 8 to 10 external cameras | Learning with force and sound | Several robot setups to reconcile |
| [FurnitureBench](https://arxiv.org/abs/2305.12821), 2023 | 200+ h, 5,000+ demonstrations, 3D-printable parts | Long-horizon assembly that others can replicate | Hard; most policies fail late stages |

### Grasping, objects and 6D pose

| Dataset | Size and sensors | Good for | Main caveat |
|---|---|---|---|
| [GraspNet-1Billion](https://graspnet.net/), 2020 | 190 cluttered scenes, 88 objects, 1.1 billion grasp labels, two RGB-D cameras | Parallel-jaw grasp detection | Few objects; grasp labels are computed, not executed |
| [ACRONYM](https://arxiv.org/abs/2011.09584), 2020 | 17.7M simulated grasps, 8,872 objects | Training grasp samplers | Simulated contact; meshes only |
| [DexGraspNet](https://arxiv.org/abs/2210.02697), 2022 | 1.32M ShadowHand grasps, 5,355 objects | Dexterous grasp generation | One hand, static grasps, non-commercial licence |
| [YCB-Video](https://arxiv.org/abs/1711.00199), 2017 | 92 videos, 133,827 frames, 21 objects | Classic 6D pose baseline | Saturated; adjacent frames are near-duplicates |
| [BOP](https://bop.felk.cvut.cz/datasets/), ongoing | One format over many pose datasets, with industrial and hand-held sets | Fair pose comparison, including unseen objects | Read which track a result comes from |
| [DexYCB](https://dex-ycb.github.io/), 2021 | 582k RGB-D frames, 10 subjects, 20 objects, 8 views | Hand-object pose, handover | Lab background, non-commercial licence |
| [Objaverse](https://objaverse.allenai.org/), 2022 | 800k+ 3D models; 10M+ in the XL version | Synthetic data, simulation assets | Unknown scale and physics; licence varies per object |

### Navigation, odometry and driving

| Dataset | Size and sensors | Good for | Main caveat |
|---|---|---|---|
| [TUM RGB-D](https://cvg.cit.tum.de/data/datasets/rgbd-dataset), 2012 | 39 Kinect sequences with motion-capture poses | First SLAM tests | Few indoor places, old sensor, near saturation |
| [EuRoC MAV](https://projects.asl.ethz.ch/datasets/euroc-mav/), 2016 | Drone stereo at 20 fps, IMU at 200 Hz, laser or mocap truth | Visual-inertial odometry | Clean calibration, few places |
| [KITTI odometry](https://www.cvlibs.net/datasets/kitti/eval_odometry.php), 2012 | 22 stereo and LiDAR sequences, 39.2 km | Outdoor odometry | One city, good weather, saturated |
| [TartanAir](https://tartanair.org/), 2020 | Photorealistic simulation: stereo, depth, LiDAR, IMU, optical flow | Training learned SLAM on hard motion | Synthetic images |
| [SCAND](https://arxiv.org/abs/2203.15041), 2022 | 8.7 h, 138 trajectories, 25 miles of social driving | Moving among people | Small; two robot types |
| [nuScenes](https://arxiv.org/abs/1903.11027), 2019 | 1,000 scenes of 20 s; 6 cameras, 5 radars, LiDAR | Multi-sensor 3D detection, occupancy | Two cities; annotations at 2 Hz |
| [Waymo Open](https://arxiv.org/abs/1912.04838), 2019 | 1,150 scenes of 20 s, LiDAR and cameras | High-quality 3D detection and tracking | Non-commercial terms |

### 3D scenes

| Dataset | Size and sensors | Good for | Main caveat |
|---|---|---|---|
| [ScanNet](https://arxiv.org/abs/1702.04405), 2017 | 1,513 scans, 2.5M RGB-D views | 3D segmentation, detection | Blurry frames, incomplete meshes |
| [ScanNet++](https://scannetpp.mlsg.cit.tum.de/scannetpp/), 2023 | 1,000+ scenes in v2; laser scans, DSLR, iPhone | Novel views, fine geometry | Terms of use; static scenes |
| [HM3D](https://aihabitat.org/datasets/hm3d/), 2021 | 1,000 building scans | Object-goal navigation in simulation | Static meshes; academic use only |
| [3RScan](https://arxiv.org/abs/1908.06109), 2019 | 1,482 scans of 478 rooms over time | Change detection, relocalizing moved objects | Modest quality |

### Egocentric human video

| Dataset | Size and sensors | Good for | Main caveat |
|---|---|---|---|
| [Ego4D](https://ego4d-data.org/), 2021 | 3,670 h, 74 locations, 9 countries | Visual pretraining, episodic memory | Little hand pose; signed licence |
| [Ego-Exo4D](https://arxiv.org/abs/2311.18259), 2023 | 1,286 h, 740 people, synchronized first and third person | Linking observer view to actor view | Sports, music and repair more than household work |
| [EPIC-KITCHENS-100](https://arxiv.org/abs/2006.13256), 2020 | 100 h, 90k actions, 45 kitchens | Action anticipation | Kitchens only; non-commercial |
| [EgoDex](https://arxiv.org/abs/2505.11709), 2025 | 829 h with 3D hand and finger tracking, 194 tabletop tasks | Pretraining manipulation from human hands | Headset tracking errors under occlusion; no-derivatives licence |
| [Egocentric-10K](https://huggingface.co/datasets/builddotai/Egocentric-10K), 2025 | 10,000 h in factories, fisheye with intrinsics, Apache-2.0 | Scale, real work | No hand poses or action labels listed |
| [HOT3D](https://facebookresearch.github.io/hot3d/), 2024 | 833 min, 19 subjects, 33 objects, headset cameras | Hand and object pose from headsets | Few objects |

### Tactile

| Dataset | Size and sensors | Good for | Main caveat |
|---|---|---|---|
| [Touch and Go](https://touch-and-go.github.io/), 2022 | 13.9k touches on about 3,971 objects, GelSight and video | Vision-touch representation learning | Human probing; no robot actions |
| [TVL](https://arxiv.org/abs/2402.13232), 2024 | 44k vision-touch pairs with text | Touch-language alignment | 90% of labels come from GPT-4V |

### Simulation suites

| Suite | Content | Good for | Main caveat |
|---|---|---|---|
| [LIBERO](https://libero-project.github.io/main.html), 2023 | 130 language-labelled tasks | Quick VLA comparison | Saturated: fine-tuned models pass 95% |
| [CALVIN](https://arxiv.org/abs/2112.03227), 2021 | 34 tasks, about 24 h of play data | Chained language instructions | One tabletop |
| [RoboCasa](https://robocasa.ai/), 2024 and 2026 | RoboCasa365: 365 kitchen tasks, 2,500+ scenes | Scene and task diversity | Demanding to run |
| [BEHAVIOR-1K](https://behavior.stanford.edu/), 2022 | 1,000 activities, 50 scenes, 9,000+ objects | Long-horizon household work | Heavy simulator; low absolute scores |
| [ManiSkill3](https://www.maniskill.ai/), 2024 | GPU-parallel tasks across 12 domains | Fast RL with rendering | Not a single standard leaderboard |
| [SIMPLER](https://simpler-env.github.io/), 2024 | Simulated copies of real Google Robot and WidowX setups | Checking whether simulation predicts real ranking | Few tasks |

### Three habits that prevent wasted months

1. **Replay before training.** Play recorded actions in simulation or on the robot. Wrong frames, gripper signs and time offsets show up in minutes.
2. **Split by scene or object.** Random frame splits inflate results in every table above.
3. **Read the licence of each component.** A permissive code repository often wraps non-commercial data. Several datasets here forbid commercial training.
""",
    "01_must_read_papers": r"""
Read the theme that matches your project first, then one paper from every other theme. The sections run from foundations to early 2025. Later work is listed in the update section of this note.

### Geometry, calibration and servoing

- [A flexible new technique for camera calibration](https://doi.org/10.1109/34.888718) (Zhang, 2000). The planar-target method behind nearly every calibration tool you will use.
- [A tutorial on visual servo control](https://doi.org/10.1109/70.538972) (Hutchinson, Hager, Corke, 1996). Defines image-based and position-based servoing and shows when each is stable.
- [KinectFusion](https://doi.org/10.1109/ISMAR.2011.6092378) (2011). Dense real-time fusion into a signed distance volume; the template for depth mapping.

### SLAM and state estimation

- [Past, Present, and Future of SLAM](https://arxiv.org/abs/1606.05830) (Cadena et al., 2016). The best single map of the field and of the factor-graph view.
- [ORB-SLAM](https://arxiv.org/abs/1502.00956) (2015). Shows how tracking, mapping and loop closing fit in one system. ORB-SLAM3 extends it to inertial and multi-map use.
- [LOAM](https://doi.org/10.15607/RSS.2014.X.007) (2014). Splits LiDAR odometry into a fast coarse and a slow fine step, an idea still used today.
- [VINS-Mono](https://arxiv.org/abs/1708.03852) (2017). A readable tightly coupled camera-IMU estimator with initialization explained.
- [DROID-SLAM](https://arxiv.org/abs/2108.10869) (2021). Learned matching inside a differentiable bundle adjustment; the point where learning beat hand-made features on hard sequences.

### 3D representation and object pose

- [PointNet](https://arxiv.org/abs/1612.00593) (2016). Learning directly on unordered points.
- [NeRF](https://arxiv.org/abs/2003.08934) (2020) and [3D Gaussian Splatting](https://arxiv.org/abs/2308.04079) (2023). Read them as a pair: an implicit field, then an explicit one that renders in real time.
- [DUSt3R](https://arxiv.org/abs/2312.14132) (2023). Replaces the calibration-matching-triangulation chain with one network that outputs point maps.
- [FoundationPose](https://arxiv.org/abs/2312.08344) (2023). 6D pose and tracking of objects never seen in training.

### Grasping and manipulation perception

- [Robotic Grasping of Novel Objects using Vision](https://doi.org/10.1177/0278364907087172) (Saxena et al., 2008). Predicts grasp points without object models; the start of learned grasping.
- [Dex-Net 2.0](https://arxiv.org/abs/1703.09312) (2017). Analytic grasp quality plus synthetic depth images, transferred to a real robot.
- [Contact-GraspNet](https://arxiv.org/abs/2103.14127) (2021). Six-DoF grasps in clutter, anchored at observed contact points.
- [Transporter Networks](https://arxiv.org/abs/2010.14406) (2020). Shows how much data the right spatial symmetry saves.

### Policy learning

- [DAgger](https://arxiv.org/abs/1011.0686) (2010). Explains compounding error in imitation and its classic fix. Human-in-the-loop correction still follows it.
- [End-to-End Training of Deep Visuomotor Policies](https://arxiv.org/abs/1504.00702) (2015). First convincing pixels-to-torques learning on a real arm.
- [QT-Opt](https://arxiv.org/abs/1806.10293) (2018). Large-scale off-policy RL for grasping, with retries that emerge from closed-loop control.
- [What Matters in Learning from Offline Human Demonstrations](https://arxiv.org/abs/2108.03298) (robomimic, 2021). A careful study of design choices; a model for how to run ablations.
- [Diffusion Policy](https://arxiv.org/abs/2303.04137) (2023). Handles multimodal demonstrations and made action sequences standard.
- [ALOHA and ACT](https://arxiv.org/abs/2304.13705) (2023). Action chunking plus cheap bimanual hardware.
- [Universal Manipulation Interface](https://arxiv.org/abs/2402.10329) (2024). Collects robot-usable data with a hand-held gripper and no robot.

### Simulation, transfer and locomotion

- [Domain Randomization](https://arxiv.org/abs/1703.06907) (Tobin et al., 2017). Vary rendering until reality looks like one more sample.
- [Learning Dexterous In-Hand Manipulation](https://arxiv.org/abs/1808.00177) (OpenAI, 2018). Randomized physics and memory carry a policy to a real Shadow hand.
- [Learning to Walk in Minutes](https://arxiv.org/abs/2109.11978) (2021). Massively parallel GPU simulation, now the standard recipe for legged control.
- [Learning robust perceptive locomotion in the wild](https://arxiv.org/abs/2201.08117) (2022). How to use vision while surviving its failures.

### Pretrained vision and language

- [CLIP](https://arxiv.org/abs/2103.00020) (2021), [DINOv2](https://arxiv.org/abs/2304.07193) (2023) and [Segment Anything](https://arxiv.org/abs/2304.02643) (2023). The three encoders and tools behind most open-vocabulary robot perception.
- [SayCan](https://arxiv.org/abs/2204.01691) (2022). Combines what a language model proposes with what the robot can do.
- [ConceptGraphs](https://arxiv.org/abs/2309.16650) (2023). Builds an open-vocabulary 3D scene graph that a planner can query.

### Vision-language-action models

- [RT-1](https://arxiv.org/abs/2212.06817) (2022) and [RT-2](https://arxiv.org/abs/2307.15818) (2023). Scale in robot data, then transfer from web data.
- [Open X-Embodiment](https://arxiv.org/abs/2310.08864) (2023). Evidence that pooling robots helps.
- [OpenVLA](https://arxiv.org/abs/2406.09246) (2024). The open baseline; read its ablations on data and quantization.
- [π0](https://arxiv.org/abs/2410.24164) (2024) and [π0.5](https://arxiv.org/abs/2504.16054) (2025). Flow-matching actions, then generalization to new homes.

### World models

- [World Models](https://arxiv.org/abs/1803.10122) (Ha and Schmidhuber, 2018) and [DreamerV3](https://arxiv.org/abs/2301.04104) (2023). Learning behavior inside a latent model.
- [UniPi](https://arxiv.org/abs/2302.00111) (2023). Treats a video generator as a planner, an early form of today's world-action models.

### Measuring progress

- [Robot Learning as an Empirical Science](https://arxiv.org/abs/2409.09491) (2024). How to report trials honestly. Read it before your first experiment.
- [SIMPLER](https://arxiv.org/abs/2405.05941) (2024). When simulation can rank real policies.
- [Data Scaling Laws in Imitation Learning](https://arxiv.org/abs/2410.18647) (2024). Number of environments and objects matters more than demonstrations per scene.

### How to read them

For each paper write down four facts: the observation and action space, the number of real trials, what was held out, and the strongest baseline. A useful exercise for the VLA section is to compare these four facts across RT-1, OpenVLA and π0. The reported success rates are not comparable, and seeing why teaches more than the rates do.

For an ordered plan, see the [reading path for PhD students](../12_meta/01_reading_path_for_phd_student.md).
""",
    "02_major_labs_and_companies": r"""
### Academic groups

Leads and affiliations were checked on the groups' own pages on 2026-12-29. The list favors groups whose code, data or methods are widely reused. It is not a ranking.

| Group | Lead | Focus | Reused output or industry tie |
|---|---|---|---|
| [IRIS, Stanford](https://irislab.stanford.edu/) | Chelsea Finn | Robot learning at scale | Co-founder of Physical Intelligence |
| [REAL, Stanford](https://real.stanford.edu/) | Shuran Song | Manipulation, data collection devices | Diffusion Policy, UMI |
| [IPRL, Stanford](https://web.stanford.edu/~bohg/) | Jeannette Bohg | Perception and touch for manipulation | Interactive perception |
| [SVL, Stanford](https://svl.stanford.edu/) | Fei-Fei Li, Jiajun Wu and others | Scene and object understanding, simulation | BEHAVIOR, ObjectFolder |
| [RAIL, Berkeley](https://rail.eecs.berkeley.edu/) | Sergey Levine | Reinforcement and offline learning | BridgeData V2 |
| [Robot Locomotion Group, MIT](https://locomotion.csail.mit.edu/) | Russ Tedrake | Optimization-based planning and control | Drake |
| [Improbable AI, MIT](https://people.csail.mit.edu/pulkitag/) | Pulkit Agrawal | Dexterity, legged control | Co-founder of Eka Robotics |
| [SPARK, MIT](https://web.mit.edu/sparklab/) | Luca Carlone | Robust estimation, metric-semantic mapping | Certifiable perception, 3D scene graphs |
| [AirLab, CMU](https://theairlab.org/) | Sebastian Scherer | Field autonomy, learned SLAM | TartanAir, MAC-VO |
| [Pathak group, CMU](https://deepakpathak.com/) | Deepak Pathak | Sim-to-real, low-cost hands | LEAP Hand; CEO of Skild AI |
| [RPL, UT Austin](https://ut-austin-rpl.github.io/) | Yuke Zhu | Generalist robots, simulation | robosuite, RoboCasa; co-leads NVIDIA GEAR |
| [RSE, Washington](https://rse-lab.cs.washington.edu/) | Dieter Fox | State estimation, manipulation | PoseCNN and YCB-Video; also at Ai2 |
| [WEIRD, Washington](https://weirdlab.cs.washington.edu/) | Abhishek Gupta | Home manipulation, learning on real robots | Real-world reinforcement learning methods |
| [GRAIL, New York University](https://www.lerrelpinto.com/) | Lerrel Pinto | Affordable robots, touch, homes | AnySkin; also at Meta |
| [RoboPIL, Columbia](https://yunzhuli.github.io/) | Yunzhu Li | Learned dynamics, 3D interaction | Leads robotics at World Labs |
| [RSL, ETH Zurich](https://rsl.ethz.ch/) | Marco Hutter | Legged and field robots | legged_gym, elevation mapping |
| [ASL, ETH Zurich](https://asl.ethz.ch/) | Roland Siegwart | Mapping, drones, localization | EuRoC dataset |
| [Robot Vision, Imperial](https://www.doc.ic.ac.uk/~ajd/) | Andrew Davison | Real-time SLAM, neural maps | MonoSLAM line of work |
| [Robot Learning Lab, Imperial](https://www.imperial.ac.uk/robot-learning/) | Edward Johns | Learning from few demonstrations | In-context imitation |
| [Computer Vision Group, TU Munich](https://cvg.cit.tum.de/) | Daniel Cremers | Direct SLAM, 3D reconstruction | LSD-SLAM, TUM RGB-D |
| [H2T, Karlsruhe](https://h2t.iar.kit.edu/) | Tamim Asfour | Humanoids for human environments | ARMAR robot family |
| [MVIG, Shanghai Jiao Tong](https://www.mvig.org/) | Cewu Lu | Grasping, contact-rich data | GraspNet-1Billion, RH20T |
| [EPIC, Peking University](https://hughw19.github.io/) | He Wang | Dexterous grasping, synthetic data | DexGraspNet; founder and CTO of Galbot |
| [OpenDriveLab, Hong Kong](https://opendrivelab.com/) | Hongyang Li | Embodied AI and driving | AgiBot World |

The line between university and company has thinned. In this table alone, eight leads hold a role in a company or nonprofit lab. For a student this means fast access to hardware and compute, and also a higher chance that results stay unpublished or that the lead is part-time. Ask about both before joining.

### Corporate groups by strategy

| Strategy | Examples | What they publish | What to look for |
|---|---|---|---|
| Model vendor: sell or license the policy | Physical Intelligence, Skild AI, Google DeepMind robotics | Technical reports, videos; sometimes weights | Trial counts, unseen homes, third-party evaluation |
| Vertical integrator: own robot, model and data | Figure, Tesla, 1X | Videos, launch posts, few papers | Hours between interventions, paying customers |
| Platform supplier: sell compute and tools | NVIDIA | Open code, models, benchmarks | Whether results hold without their hardware |
| Robot maker: sell hardware | Unitree, AgiBot, Universal Robots, Franka | Data sheets, filings, some open models | Shipments by use case, SDK quality, spares |
| Industrial research lab | Toyota Research Institute, RAI Institute, Ai2 | Peer-reviewed papers, open data, careful trials | Method detail; usually the most reproducible |
| Operator: use robots in its own business | Amazon, BMW, logistics firms | Fleet counts, case studies | Tasks actually automated, downtime |

Financing, launches and shipments are in the status table of this note and in [industry status 2026](../10_frontier_2024_2026/08_industry_status_2026.md).

### Reading incentives

- **Who benefits if the number is believed?** A start-up raising money, a chip maker selling modules and a university group seeking citations each have a preferred metric. Ask for the metric they did not report.
- **Ladder of evidence**, weakest first: rendered or edited video, uncut video, technical report with trial counts, peer-reviewed paper, released code and weights, result reproduced by another group, paid deployment with intervention rates.
- **Open release is a strategy.** Hardware and compute sellers gain when models are free. Model vendors usually release an earlier generation. Check the date and the licence of the weights, not only of the code.
- **Benchmarks hosted by the winner** need a second source. Community arenas such as [RoboArena](https://robo-arena.github.io/) and [RoboChallenge](https://robochallenge.ai/) run policies on robots that the authors do not control.
- **Negative results** come mostly from academic and nonprofit labs. If a method is absent from later work by its own authors, that is informative.
- **Hiring and equipment** often reveal direction earlier than papers: tactile engineers, teleoperation operators, safety certification staff.

### Contested

Whether scaling needs a company is open. Industry holds most large proprietary demonstration sets and most training compute. Academic groups still originated much of what industry uses, including action chunking, diffusion policies, parallel-simulation locomotion and hand-held data collection.
""",
    "03_open_source_ecosystem": r"""
### The stack, layer by layer

Licences were read in the repositories on 2026-12-29. Maturity is a judgment: *production* means long use in products, *research-standard* means widely used in papers with changing interfaces.

| Layer | Default choices | Licence | Maturity and remarks |
|---|---|---|---|
| Middleware | [ROS 2](https://doi.org/10.1126/scirobotics.abm6074); [Zenoh](https://zenoh.io/) as an alternative transport to DDS | Apache-2.0; Zenoh is EPL-2.0 or Apache-2.0 | Production. Jazzy is the conservative choice, Lyrical (May 2026) the newest long-term release |
| Hardware control | [ros2_control](https://control.ros.org/jazzy/index.html), vendor drivers such as [libfranka](https://frankarobotics.github.io/docs/) | Mostly Apache-2.0 | Production. Keep loops above 500 Hz out of Python |
| Motion planning | [MoveIt 2](https://moveit.ai/) with [OMPL](https://ompl.kavrakilab.org/); [cuRobo](https://curobo.org/) on GPU | BSD-3; cuRobo v2 is Apache-2.0 | MoveIt is production. cuRobo is fast and its interface changed in v2 |
| Dynamics and optimization | [Pinocchio](https://stack-of-tasks.github.io/pinocchio/), [Drake](https://drake.mit.edu/) | BSD-2; BSD-3 | Mature. Use for whole-body control and verification |
| Navigation and SLAM | [Nav2](https://docs.nav2.org/rolling/), SLAM Toolbox, [RTAB-Map](https://introlab.github.io/rtabmap/), [GTSAM](https://gtsam.org/) | Mixed: Apache-2.0, BSD, LGPL-2.1 | Production for wheeled robots |
| Simulation | [MuJoCo](https://mujoco.org/), [Isaac Lab](https://isaac-sim.github.io/IsaacLab/), [ManiSkill3](https://www.maniskill.ai/), [Habitat](https://aihabitat.org/) | Apache-2.0; BSD-3 for Isaac Lab; MIT for Habitat-Sim | Research-standard. Isaac Sim code is Apache-2.0 but needs NVIDIA components under other terms |
| Perception | [Open3D](https://www.open3d.org/), [COLMAP](https://colmap.github.io/), Segment Anything 2, Grounding DINO, FoundationPose | MIT, BSD, Apache-2.0; see the traps below | Libraries are mature, models change yearly |
| Robot learning | [LeRobot](https://huggingface.co/docs/lerobot/index), [OpenVLA](https://openvla.github.io/), openpi, Diffusion Policy | Apache-2.0 or MIT for code | Research-standard. Pin commits |
| Data and logging | [MCAP](https://mcap.dev/), [LeRobotDataset v3](https://huggingface.co/docs/lerobot/lerobot-dataset-v3), [Rerun](https://rerun.io/) | MIT; Apache-2.0; MIT or Apache-2.0 | MCAP is the default ROS 2 recording format |

### Why the data layer matters most

Code can be swapped in a week. Recorded data cannot be re-collected. Two formats cover most needs:

- **MCAP** stores raw, timestamped messages from every sensor. Use it as the archive. It keeps the original rates and lets you rebuild any training set.
- **LeRobotDataset v3** stores synchronized frames at a fixed rate, with states and actions in Parquet, images as MP4, and many episodes per file so that large sets can be streamed. Use it for training.

Write a tested converter from the first to the second and record the synchronization rule, the action definition and the calibration version as metadata. RLDS, the TensorFlow format behind Open X-Embodiment, remains common in older code.

### Licence traps

- **Strong copyleft.** ORB-SLAM3 is GPL-3.0. FAST-LIO and FAST-LIVO2 are GPL-2.0. Shipping a product that links them obliges you to release source, unless the authors grant another licence. KISS-ICP (MIT) is a permissive choice for LiDAR odometry. Cartographer is Apache-2.0 but its repository states that it is no longer actively maintained.
- **Non-commercial research code.** FoundationPose and FoundationStereo use an NVIDIA licence limited to non-commercial use. DUSt3R is CC BY-NC-SA.
- **Custom model licences.** VGGT and SAM 3 come with Meta licences that differ from the usual open-source ones. GR00T N1.7 code is Apache-2.0 and its weights use the NVIDIA Open Model License.
- **Training data.** A model with permissive weights may have been trained on non-commercial data. The legal effect is unsettled. Keep a record of what went in.

### A starter stack

For a two-arm manipulation project in 2027 with a small team:

1. Ubuntu with ROS 2 Jazzy for drivers, transforms and recording. MCAP for every session.
2. Vendor driver at the highest rate it supports, in C++, with joint and force limits enforced there.
3. MuJoCo for quick checks and Isaac Lab or ManiSkill3 only if you need thousands of parallel environments.
4. MoveIt 2 or cuRobo for free-space motion and resets.
5. LeRobot for data format, teleoperation and baseline policies. Train ACT or Diffusion Policy first, then fine-tune a pretrained VLA.
6. Rerun or Foxglove for looking at data. Look at it daily.

For a mobile robot replace steps 4 and 5 with Nav2, SLAM Toolbox and a LiDAR-inertial odometry package whose licence fits your plans.

### Judging a repository in ten minutes

Check the date of the last release, whether issues get answers, whether a test suite runs, whether the paper's results can be reproduced from the listed command, the licence of code and of weights separately, and who pays the maintainers. A project with one departing PhD student as maintainer is a dependency you will soon own.

### Gaps

Open tools are weakest where robots meet products: long-term calibration management, fleet logging with privacy control, functional safety, tactile drivers with a common interface, and standard success detection for real-world evaluation. These are good places for a thesis chapter or a company. Simulation choices are treated in more depth in [simulation platforms](../07_data_simulation_and_training/04_simulation_platforms.md).
""",
    "04_conference_map": r"""
### Conferences

Dates come from official pages opened on 2026-12-29. "Cycle" gives the usual deadline month and conference month.

| Venue | Focus | Cycle and next edition | Size and acceptance |
|---|---|---|---|
| [CVPR](https://cvpr.thecvf.com/Conferences/2027/Dates) | Computer vision; now lists embodied vision and physical AI | Nov to June. 2027: papers due 16 Nov 2026; Seattle, 20 to 24 June | 2026: 4,089 of 16,092, about 25% |
| [ICCV](https://iccv.thecvf.com/Conferences/2027/Dates) | Computer vision, odd years | Mar to Oct. 2027: enrollment 4 Mar, papers 11 Mar; Hong Kong, 3 to 7 Oct | not checked |
| [ECCV](https://eccv.ecva.net/) | Computer vision, even years | Mar to Sept. 2026 was in Malmö, 8 to 12 Sept; next in 2028 | not checked |
| [3DV](https://3dvconf.github.io/2027/) | 3D vision, small and single-track | Aug to spring. 2027: Thessaloniki, 6 to 9 Apr | not checked |
| [ICRA](https://2027.ieee-icra.org/) | All of robotics | Sept to May or June. 2027: papers were due 16 Sept 2026; Seoul, 24 to 28 May | 2026: 5,088 submissions; about 38% accepted (rate from a secondary source) |
| [IROS](https://2027.ieee-iros.org/) | All of robotics, systems and applications | Mar to Sept or Oct. 2027: Florence, 27 Sept to 1 Oct; paper deadline not posted | 2026: 1,900+ contributed papers |
| [RSS](https://roboticsconference.org/information/cfp/) | Robotics science | 2027: extended abstract 4 Dec 2026, final paper 16 Apr; Athens, 6 to 11 July | small; rate not published on the page |
| [CoRL](https://www.corl.org/) | Robot learning | May to Nov. 2026: Austin, 9 to 12 Nov; 2027 not announced there | 2026: 687 of 2,094, 33% (submission count from the organizers' social media post) |
| [Humanoids](https://2026.ieee-humanoids.org/) | Humanoid hardware, control, interaction | July to Nov or Dec. 2026: Santa Clara, 6 to 9 Dec; 2027 planned for Europe, Middle East or Africa | 2026: 130 of 338, 38.5% |
| [NeurIPS](https://neurips.cc/Conferences/2026) | Machine learning | May to Dec. 2027 page not online | 2025: 5,290 of 21,575, 24.5%; 30,709 submissions in 2026 |
| [ICML](https://icml.cc/Conferences/2027/Dates) | Machine learning | Jan to July or Aug. 2027: abstract 14 Jan, paper 22 Jan; Rio de Janeiro, 31 July to 6 Aug | 2026: 6,352 of 23,918, 26.6% (press) |
| [ICLR](https://iclr.cc/Conferences/2027/Dates) | Representation learning | Sept to Apr or May. 2027: papers were due 25 Sept 2026; San Francisco, 26 to 30 Apr | 2026: 5,357 of 19,525, 27% |

### Journals

| Journal | Character | Timing |
|---|---|---|
| [RA-L](https://www.ieee-ras.org/publications/ra-l/) | Short papers; accepted ones can be presented at ICRA, IROS and other RAS conferences | Rolling; final decision within six months |
| [T-RO](https://www.ieee-ras.org/publications/t-ro/) | Full-length, complete methods with theory or thorough experiments | Rolling; conference presentation option |
| [IJRR](https://journals.sagepub.com/home/ijr) | Long, archival papers and dataset papers such as KITTI and EuRoC | Rolling |
| [Science Robotics](https://www.science.org/journal/scirobotics) | Results of broad interest with strong demonstrations | Rolling, editor screening first |

### What reviewers expect

- **CVPR, ICCV, ECCV, 3DV.** A clear technical idea, comparison on public benchmarks, ablations. CVPR's reviewer guidelines state that failing to beat the best number is not in itself a reason to reject. Real robot runs help and are rarely required. A robotics claim without closed-loop evidence is a common reason for a low score from robotics reviewers.
- **ICRA, IROS, RA-L.** A working system or a method validated on hardware, honest baselines, and a video. Incremental but solid work is accepted.
- **RSS.** A scientific claim about robots, supported by analysis or decisive experiments. The 2027 process is new. Authors submit a six-page extended abstract, and invited papers receive a written list of required additions. The call says papers will not be rejected for negative experimental results.
- **CoRL.** Learning plus a core robotics problem. The 2026 call encourages real-robot experiments or convincing evidence that simulation results transfer, and requires a limitations section. Submissions without a robotics focus are returned without review.
- **NeurIPS, ICML, ICLR.** A general learning insight, several environments, seeds and statistics. Simulation is accepted. A pure robot system fits poorly.
- **Humanoids (the conference).** Hardware detail, balance and whole-body control, human-robot interaction. Good exposure for platform papers.
- **T-RO, IJRR.** Completeness: proofs or extensive trials, comparison with several methods, long-term tests.
- **Science Robotics.** A capability not shown before, with quantitative evidence that non-specialists can follow.

### Planning a year

The deadlines form a chain: ICRA and ICLR in September, CVPR in November, RSS in December, ICML in January, IROS and ICCV in March, NeurIPS and CoRL in May, 3DV in August. Two practical consequences:

1. **Work backward from robot time.** A real-robot study with several hundred trials and two baselines needs weeks of uninterrupted hardware access. Fix that window before choosing the venue.
2. **Have a second venue in mind.** An ICRA rejection arrives at the end of January, in time for IROS. A CVPR rejection arrives at the end of February, in time for ICCV. A CoRL rejection arrives around the ICRA deadline. None of these venues allows the same paper to be under review elsewhere at the same time.

RA-L fits projects that finish between deadlines, because it runs all year and still gives a conference talk.

### Following without attending

Papers are free for CVPR and ICCV through the CVF site, for CoRL and ICML in the Proceedings of Machine Learning Research, for ICLR on OpenReview (with reviews), and for RSS on its proceedings site. Reading the reviews of ten accepted and ten rejected ICLR papers is the fastest way to learn how reviewers argue.

### Contested

Submission counts have grown so quickly that acceptance is noisy. NeurIPS submissions rose 42% in one year and CoRL's nearly tripled. Preprints, code and videos now spread results before review. For careers a few complete, reproducible papers weigh more in robotics than a long list. For investors an acceptance says that a claim was checked by a few volunteers, which is weaker than an independent reproduction.
""",
}

READING = {
    "00_must_know_datasets": [
        ("Open X-Embodiment: Robotic Learning Datasets and RT-X Models, 2023", "https://arxiv.org/abs/2310.08864"),
        ("DROID project page and documentation, 2024", "https://droid-dataset.github.io/"),
        ("BOP: Benchmark for 6D Object Pose Estimation", "https://bop.felk.cvut.cz/datasets/"),
        ("A benchmark for the evaluation of RGB-D SLAM systems, IROS 2012", "https://doi.org/10.1109/IROS.2012.6385773"),
        ("LeRobotDataset v3.0 documentation", "https://huggingface.co/docs/lerobot/lerobot-dataset-v3"),
    ],
    "01_must_read_papers": [
        ("Past, Present, and Future of Simultaneous Localization And Mapping, T-RO 2016", "https://arxiv.org/abs/1606.05830"),
        ("Diffusion Policy: Visuomotor Policy Learning via Action Diffusion, RSS 2023", "https://arxiv.org/abs/2303.04137"),
        ("OpenVLA: An Open-Source Vision-Language-Action Model, 2024", "https://arxiv.org/abs/2406.09246"),
        ("Robot Learning as an Empirical Science: Best Practices for Policy Evaluation, 2024", "https://arxiv.org/abs/2409.09491"),
    ],
    "02_major_labs_and_companies": [
        ("RoboArena: distributed real-world evaluation", "https://robo-arena.github.io/"),
        ("RoboChallenge: online real-robot testing", "https://robochallenge.ai/"),
        ("Toyota Research Institute, robotics", "https://www.tri.global/our-work/robotics"),
        ("Ai2 robotics: open models, simulation and data", "https://allenai.org/robotics"),
        ("Robotics and AI Institute", "https://rai-inst.com/"),
        ("NVIDIA GEAR: Generalist Embodied Agent Research", "https://research.nvidia.com/labs/gear/"),
    ],
    "03_open_source_ecosystem": [
        ("Robot Operating System 2: Design, architecture, and uses in the wild, Science Robotics 2022", "https://doi.org/10.1126/scirobotics.abm6074"),
        ("LeRobot documentation", "https://huggingface.co/docs/lerobot/index"),
        ("MuJoCo documentation: overview", "https://mujoco.readthedocs.io/en/stable/overview.html"),
        ("Isaac Lab documentation", "https://isaac-sim.github.io/IsaacLab/main/index.html"),
        ("MCAP: open container format for robotics logs", "https://mcap.dev/"),
        ("Newton Physics documentation", "https://newton-physics.github.io/newton/latest/"),
        ("cuRobo documentation", "https://nvlabs.github.io/curobo/latest/"),
    ],
    "04_conference_map": [
        ("CVPR 2026 reviewer guidelines", "https://cvpr.thecvf.com/Conferences/2026/ReviewerGuidelines"),
        ("CoRL call for papers", "https://www.corl.org/contributions/call-for-papers"),
        ("RSS 2027 call for papers (two-stage process)", "https://roboticsconference.org/information/cfp/"),
        ("ICRA 2027 call for papers", "https://2027.ieee-icra.org/contribute/call-for-icra-2027-papers-now-accepting-submissions/"),
        ("RA-L information for reviewers", "https://www.ieee-ras.org/publications/ra-l/ra-l-information-for-reviewers/"),
        ("ICLR 2026 fact sheet", "https://media.iclr.cc/Conferences/ICLR2026/ICLR2026_Fact_Sheet.pdf"),
        ("NeurIPS 2025 review process reflections", "https://blog.neurips.cc/2025/09/30/reflections-on-the-2025-review-process-from-the-program-committee-chairs/"),
        ("CVPR 2026 closing news with submission statistics", "https://cvpr.thecvf.com/Conferences/2026/News/Closing"),
    ],
}
