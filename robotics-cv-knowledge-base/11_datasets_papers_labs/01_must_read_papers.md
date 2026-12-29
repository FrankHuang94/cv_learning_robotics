# Must Read Papers

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** A research database is useful only if it distinguishes landmark evidence, reproducible resources, institutional incentives, and benchmark blind spots.  
> **Related Sections:** [Must Know Datasets](00_must_know_datasets.md), [Major Labs and Companies](02_major_labs_and_companies.md), [Knowledge Base Index](../INDEX.md)

## Overview

Resources should be selected by the decision they enable. Dataset size alone hides environment diversity, operator diversity, failure coverage, action semantics, embodiment, sensor calibration, and licensing. Papers should be read with protocols and negative results, not only headline demonstrations. Lab and company maps should separate open publications from proprietary claims. Conferences provide different evidence cultures: CV venues emphasize perception metrics, robotics venues emphasize systems and hardware, and ML venues emphasize learning principles.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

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

For **Must Read Papers**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for must read papers, and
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

## Recent Developments (Mid-2025 to December 2026)

Must-read additions since mid-2025, grouped by theme.

**Policies and VLAs**

- **π\*0.6 / RECAP** (arXiv 2511.14759): RL from experience and corrections for VLAs.
- **TRI, "A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation"** (arXiv 2507.05331).
- **SmolVLA** (arXiv 2506.01844).
- **X-VLA** (arXiv 2510.10274, ICLR 2026).
- **RDT2** (arXiv 2602.03310, ICML 2026).
- **π0.7: a Steerable Generalist Robotic Foundation Model with Emergent Capabilities** (arXiv 2604.15483).
- **MEM: multi-scale embodied memory** (arXiv 2603.03596).

**World models**

- **V-JEPA 2** (arXiv 2506.09985): self-supervised video world model with action-conditioned planning.
- **Dreamer 4** (arXiv 2509.24527).
- **Ctrl-World** (arXiv 2510.10125, ICLR 2026).
- **Evaluating Gemini Robotics policies in a Veo world simulator** (arXiv 2512.10675).
- **DreamZero: World Action Models are Zero-shot Policies** (arXiv 2602.15922).
- **RoboJEPA** (arXiv 2610.10515).

**RL for VLAs**

- **SimpleVLA-RL** (arXiv 2509.09674).
- **πRL** (arXiv 2510.25889).

**Evaluation**

- **RoboArena** (arXiv 2506.18123, CoRL 2025).

**Award-winning papers**

- **OmniRetarget** (arXiv 2509.26633; ICRA 2026 Best Conference Paper Award, shared with SymSkill).
- **"Do You Know Where Your Camera Is? View-Invariant Policy Learning with Camera Conditioning"** (ICRA 2026 Best Paper on Robot Learning).
- **D4RT** (CVPR 2026 Best Paper): feed-forward 4D reconstruction.

**Perception and geometry**

- **VGGT** (CVPR 2025 Best Paper).
- **MASt3R-SLAM** (CVPR 2025).
- **CUT3R** (CVPR 2025).
- **π³** (ICLR 2026).
- **MapAnything** (3DV 2026).
- **Depth Anything 3** (arXiv 2511.10647).
- **FoundationStereo** (CVPR 2025).
- **DINOv3** (Meta, August 2025).
- **SAM 3: Segment Anything with Concepts** (ICLR 2026).
- **EgoDex** (ICLR 2026).

**Added in December 2026**

- **[What Are We Actually Benchmarking in Robot Manipulation?](https://arxiv.org/abs/2606.04233)** (CoRL 2026 oral): read this before trusting any simulation score.
- **[LIBERO-PRO](https://arxiv.org/abs/2510.03827)** and **[LIBERO-Plus](https://arxiv.org/abs/2510.13626):** how high scores collapse under small changes.
- **[PhAIL](https://arxiv.org/abs/2612.16633):** a statistical design for comparing policies, language models and people on real robots.
- **[WAM Beats VLA on Most Tasks in a Controlled Comparison](https://arxiv.org/abs/2612.41454):** the cleanest test so far of the two families.
- **[An Unexpected Robot Policy](https://arxiv.org/abs/2609.24170):** a general language model used as a manipulation policy.
- **[SuperMimic](https://arxiv.org/abs/2610.28480)** (CoRL 2026 Best Paper): humanoid control learned through a differentiable world model.
- **[RoboTTT](https://arxiv.org/abs/2607.15275)** (CoRL 2026 Best Student Paper): context length as a scaling axis.
- **[Executable but Not Composable](https://arxiv.org/abs/2612.30380):** why VLAs fail to recombine skills.

**Sources:** [π\*0.6 / RECAP](https://arxiv.org/abs/2511.14759) · [π0.7](https://arxiv.org/abs/2604.15483) · [TRI large behavior model study](https://arxiv.org/abs/2507.05331) · [V-JEPA 2](https://arxiv.org/abs/2506.09985) · [DreamZero](https://arxiv.org/abs/2602.15922) · [Ctrl-World](https://arxiv.org/abs/2510.10125) · [SimpleVLA-RL](https://arxiv.org/abs/2509.09674) · [RoboArena](https://arxiv.org/abs/2506.18123) · [Do You Know Where Your Camera Is?](https://arxiv.org/abs/2510.02268) · [D4RT](https://arxiv.org/abs/2512.08924)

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

- [Past, Present, and Future of Simultaneous Localization And Mapping, T-RO 2016](https://arxiv.org/abs/1606.05830)
- [Diffusion Policy: Visuomotor Policy Learning via Action Diffusion, RSS 2023](https://arxiv.org/abs/2303.04137)
- [OpenVLA: An Open-Source Vision-Language-Action Model, 2024](https://arxiv.org/abs/2406.09246)
- [Robot Learning as an Empirical Science: Best Practices for Policy Evaluation, 2024](https://arxiv.org/abs/2409.09491)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
