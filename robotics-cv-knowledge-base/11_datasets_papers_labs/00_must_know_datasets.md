# Must Know Datasets

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** A research database is useful only if it distinguishes landmark evidence, reproducible resources, institutional incentives, and benchmark blind spots.  
> **Related Sections:** [Must Read Papers](01_must_read_papers.md), [Knowledge Base Index](../INDEX.md)

## Overview

Resources should be selected by the decision they enable. Dataset size alone hides environment diversity, operator diversity, failure coverage, action semantics, embodiment, sensor calibration, and licensing. Papers should be read with protocols and negative results, not only headline demonstrations. Lab and company maps should separate open publications from proprietary claims. Conferences provide different evidence cultures: CV venues emphasize perception metrics, robotics venues emphasize systems and hardware, and ML venues emphasize learning principles.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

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

## Core Technical Ideas

1. **Task-conditioned sufficiency.** Representations should retain variables required by the controller while excluding nuisance variation. The sufficient state differs for collision avoidance, insertion, cloth folding, and language-conditioned search.
2. **Geometry plus semantics.** Metric structure supports reachability and collision checking; semantics identifies task-relevant entities and likely functions. Either alone is inadequate in open-world scenes.
3. **Temporal and causal grounding.** Tracking and memory distinguish persistent state from transient appearance. Action-conditioned observations reveal articulation, mass, friction, compliance, and hidden constraints.
4. **Uncertainty and abstention.** Robots need calibrated confidence, anomaly detection, and information-gathering actions. A plausible but wrong prediction is more dangerous than an explicit request for another view or human help.
5. **Closed-loop evaluation.** Dataset metrics isolate components, but deployment requires measuring task success, intervention rate, recovery, latency, and performance across hours, scenes, and hardware conditions.

Architecturally, modular pipelines expose intermediate state and allow geometric verification, while end-to-end policies optimize the final behavior and can exploit cues that annotations omit. Hybrid systems use pretrained visual-language features for semantics, explicit maps or object memories for persistence, learned action generators for local control, and classical safety or motion constraints around execution.

## Why This Matters in Robotics

Manipulation converts millimeter-scale pose, depth, or contact errors into missed grasps and collisions. Navigation compounds localization drift and stale semantic memory over long trajectories. Human-robot interaction adds uncertain intent and safety margins. Real robots also face reflective and transparent materials, self-occlusion, changing illumination, sensor dropout, actuator delay, and objects absent from training.

Consequently, a credible result should state the embodiment, sensors, control frequency, inference hardware, environment split, number of trials, reset policy, intervention policy, and failure taxonomy. Generalization claims should name the axis held out: objects, layouts, tasks, instructions, embodiments, dynamics, or time. Aggregating these axes into a single success number conceals where the system actually transfers.

## Formal Problem Formulation

A resource map is useful when it records comparability, not only names.
For each dataset or paper, define the observation space, action convention,
embodiment, collection policy, train-test unit, evaluation protocol, license,
and known leakage. For each result, distinguish within-distribution performance,
adaptation performance, and zero-shot transfer. Missing metadata is itself a
research limitation because it prevents controlled aggregation and replication.

For **Must Know Datasets**, the paper-level specification should name the random variables,
coordinate frames, prediction horizon, and decision interface. It should also
state assumptions that are often hidden: static versus dynamic scene,
calibrated versus drifting sensors, known versus open-set objects, rigid versus
deformable interactions, and whether test-time adaptation or human correction
is allowed. These assumptions define the actual problem more precisely than the
model name.

## Experimental Design at a CVPR / Robotics Research Standard

### Hypotheses and Baselines

Begin with a falsifiable hypothesis, not “our model improves performance.” A
strong hypothesis identifies a mechanism: temporal memory should improve
performance specifically after occlusion; metric 3D state should improve
viewpoint transfer; tactile input should help after first contact; heterogeneous
pretraining should reduce target-domain sample complexity. Select baselines that
isolate that mechanism: a matched-capacity model without the component, a
classical or modular alternative, and a strong current system evaluated through
the same observation and action interface.

Match data, optimization steps, augmentations, action horizon, and deployment
frequency wherever possible. Parameter count alone is not a sufficient control
because frozen pretraining, context length, image resolution, and sampling steps
change effective compute. Report training FLOPs or accelerator-hours and
measured inference latency. When exact matching is impossible, disclose the
asymmetry and include a resource-performance curve rather than a single point.

### Splits, Leakage, and Generalization

The experimental unit should be the factor intended to generalize: object
instance, physical scene, building, operator, task template, robot, or collection
day. Randomly splitting adjacent frames leaks appearance and state. Randomly
splitting demonstrations from the same reset can leak trajectories. Language
templates can leak task identity even when object instances are new. Construct
grouped splits before training and publish the group identifiers.

Report in-distribution performance separately from each held-out axis and from
their composition. “Unseen” must say unseen in what sense. A novel object in a
known category and pose is different from an unknown category, and an unseen
instruction paraphrase is different from a new physical skill. For pretrained
models, audit likely overlap with public datasets and avoid claiming strict
zero-shot novelty when pretraining provenance is unknown.

### Statistics and Reporting

Closed-loop trials are Bernoulli or ordinal outcomes with substantial
environmental variation. Report the numerator and denominator, not only a
percentage. Include confidence intervals such as Wilson intervals for success
rates, stratify by scene or task, and use hierarchical bootstrap when trials are
nested within objects or environments. Run enough independent seeds to expose
optimization variance and enough physical trials to expose deployment variance.
Do not treat thousands of video frames from one episode as independent samples.

Average success should be accompanied by worst-group performance, time to
completion, interventions, safety violations, recovery success, and a failure
taxonomy. Pre-register success criteria for ambiguous tasks and score videos
blind to method when human judgment is required. Preserve failed runs and
timeouts in the released logs.

## Diagnostic Ablations and Failure Analysis

Ablations should remove information or capacity in a way that tests the claimed
causal story. Useful interventions include removing temporal context, shuffling
language, withholding proprioception, perturbing calibration, delaying one
modality, replacing predicted geometry with ground truth, and replacing the
planner or controller with an oracle. Oracle studies locate the bottleneck:
ground-truth pose tests the perception gap, ground-truth subgoals test the
reasoning gap, and replay under a validated controller tests the action gap.

Stress tests should vary lighting, clutter, occlusion, camera pose, distractors,
reflective or transparent materials, actuator delay, and scene rearrangement.
For each failure, record the earliest observable precursor and whether the
system's confidence changed before the physical error. A useful taxonomy
separates sensing failure, state-estimation failure, grounding failure, planning
failure, control failure, and invalid evaluation assumptions. “Policy failed”
is not an analysis.

## Reproducibility Checklist

- Publish exact train, validation, and test episode identifiers.
- Record robot model, end effector, sensors, calibration procedure, and control interface.
- State observation rate, policy rate, action horizon, executed chunk length, and latency distribution.
- Release action normalization, coordinate-frame conventions, preprocessing, and success predicates.
- Report model initialization, frozen modules, optimizer, schedule, augmentations, seeds, and compute.
- Preserve per-trial outcomes, intervention logs, reset policy, exclusions, and representative failures.
- Distinguish simulation, replay, human teleoperation, autonomous execution, and post-selected video.
- Document licenses, privacy constraints, safety limits, and any unavailable proprietary training data.

## Thesis-Level Research Questions

1. Which latent variables are necessary and sufficient for must know datasets, and
   how can sufficiency be tested through interventions rather than probes alone?
2. Under which distribution shifts does the proposed representation fail
   gracefully, become miscalibrated, or produce confidently unsafe actions?
3. What is gained by end-to-end learning after matching data, compute, control
   rate, and privileged geometric information against a modular baseline?
4. Can active perception or contact reduce uncertainty more efficiently than
   increasing model size or demonstration count?
5. How does performance scale with independent changes in task diversity,
   environment diversity, embodiment diversity, and trajectory count?
6. Which failures are detectable early enough for abstention, replanning, or
   human assistance, and what is the cost of those safeguards?

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Papers with Code | 2018 | index | Linked methods, code, and benchmarks; shut down in July 2025, relaunched at paperswithcode.co in May 2026 |
| Hugging Face LeRobot | 2024 | open ecosystem | Standardizes datasets, policies, and hardware interfaces |
| Open X-Embodiment | 2023 | community dataset | Coordinates cross-institution robot data |
| ROS 2 | 2017 | middleware | Production-oriented communication and tooling |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| Open X-Embodiment | generalist policies | downstream success | Largest influential cross-robot mixture |
| Ego4D | egocentric video | episodic and interaction metrics | Human first-person priors |
| GraspNet-1Billion | grasp perception | grasp AP | Dense cluttered-scene supervision |

Offline metrics are necessary for diagnosis but insufficient for robotics. Add closed-loop success, time-to-completion, collision or damage rate, human interventions, recovery success, calibration error, worst-group performance, and confidence calibration. Report uncertainty across trials and environments rather than selecting demonstration videos.

## Pros, Limits, and Failure Modes

| Dimension | Strength | Limitation |
|-----------|----------|------------|
| Learned representations | Transfer semantics and exploit large heterogeneous datasets | Can encode dataset shortcuts and lose metric consistency |
| Explicit geometry | Interpretable, measurable, and compatible with planning | Brittle under missing depth, dynamics, deformability, and calibration error |
| End-to-end policies | Optimize behavior and reduce hand-designed interfaces | Difficult to audit; failures couple perception, reasoning, and control |
| Modular systems | Components can be tested, replaced, and safety-checked | Interface errors and task-irrelevant objectives can cap performance |
| Simulation | Scalable labels, interventions, and rare-event generation | Appearance, contact, dynamics, and behavior gaps can compound |
| Open-vocabulary models | Recognize long-tail concepts and flexible instructions | Semantic similarity does not establish pose, reachability, or affordance |

Common failures include occlusion-induced identity switches, reference-frame confusion, stale memory after an object moves, confidently hallucinated objects, depth failure on transparent surfaces, temporal lag during contact, and policies that succeed only from narrow reset distributions. Recovery behavior is often undertrained because datasets overrepresent successful demonstrations.

## Open Problems

- Build persistent 3D/4D memory that updates after robot and human interventions without catastrophic drift.
- Calibrate semantic, geometric, and action uncertainty into a common decision-relevant quantity.
- Learn affordances and contact dynamics that transfer across object instances, materials, and embodiments.
- Evaluate long-horizon autonomy with transparent resets, interventions, failures, and confidence intervals.
- Combine web-scale priors with robot data without importing visual shortcuts or unsafe commonsense assumptions.
- Adapt online to sensor, calibration, environment, and hardware change without forgetting safety constraints.
- Develop representations for deformables, transparent objects, articulated mechanisms, and multi-agent interaction.

## Connections to Neighboring Topics

This topic sits between sensing and control. It depends on the foundations in `02_robot_perception_foundations`, gains spatial structure from `04_3d_and_spatial_understanding`, and connects semantics and contact through `05_multimodal_perception`. Its ultimate value is tested in `08_manipulation_navigation_and_control`; data and reproducibility constraints are covered in `07_data_simulation_and_training`.

## Further Reading

- [Open X-Embodiment: Robotic Learning Datasets and RT-X Models, 2023](https://arxiv.org/abs/2310.08864)
- [DROID project page and documentation, 2024](https://droid-dataset.github.io/)
- [BOP: Benchmark for 6D Object Pose Estimation](https://bop.felk.cvut.cz/datasets/)
- [A benchmark for the evaluation of RGB-D SLAM systems, IROS 2012](https://doi.org/10.1109/IROS.2012.6385773)
- [LeRobotDataset v3.0 documentation](https://huggingface.co/docs/lerobot/lerobot-dataset-v3)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
