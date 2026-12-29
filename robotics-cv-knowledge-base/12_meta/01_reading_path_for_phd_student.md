# Reading Path for PhD Student

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** Research notes need explicit definitions, reading order, update rules, and falsifiable questions to remain useful as the field changes.  
> **Related Sections:** [Research Glossary](00_research_glossary.md), [How to Update This Database](02_how_to_update_this_database.md), [Knowledge Base Index](../INDEX.md)

## Overview

A living survey should separate stable foundations from frontier claims, record source dates, distinguish author-reported from independently reproduced results, and connect every benchmark to a robotics capability. Terminology must expose hidden assumptions: 'generalization' needs a specified axis; 'world model' needs a prediction target and action conditioning; 'real time' needs measured end-to-end latency; and 'open world' needs a failure and abstention protocol.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

The path takes 24 weeks at roughly 12 hours a week: 4 for reading, 6 for the project, 2 for writing. Each stage ends with something you can show and a test you can fail. A robot arm helps from stage 3 onward, but every project also works in simulation.

### Stage 1, weeks 1-4: geometry and calibration

- **Goals.** Move points between camera, tool and base frames without sign errors. Predict how calibration error becomes position error.
- **Notes.** [Geometry and Coordinate Frames](../02_robot_perception_foundations/01_geometry_and_coordinate_frames.md), [Camera Models and Calibration](../02_robot_perception_foundations/02_camera_models_calibration.md), [State Estimation and Uncertainty](../02_robot_perception_foundations/05_state_estimation_and_uncertainty.md).
- **Read.** The rigid-body motion chapter of [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics), [Solà et al. on Lie theory](https://arxiv.org/abs/1812.01537), and the camera geometry chapters of [Szeliski](https://szeliski.org/Book/).
- **Project.** Calibrate a camera to an arm, real or simulated with noise, using [AprilTags](https://april.eecs.umich.edu/software/apriltag). Deliver a script and a plot of held-out point error in millimeters for 5, 10 and 20 calibration poses.
- **Exit test.** Predict the error caused by a 0.5 degree rotation error at 0.6 m (about 5 mm), inject that error, and confirm the prediction.

### Stage 2, weeks 5-8: state estimation and mapping

- **Goals.** Run odometry and SLAM, and judge a trajectory properly.
- **Notes.** [SfM, SLAM and Visual Odometry](../04_3d_and_spatial_understanding/02_sfm_slam_and_visual_odometry.md), [Sensor Fusion](../02_robot_perception_foundations/06_sensor_fusion.md), [Occupancy and World Representation](../04_3d_and_spatial_understanding/06_occupancy_and_world_representation.md).
- **Read.** The estimation part of [Barfoot's book](https://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser24.pdf), [ORB-SLAM3](https://arxiv.org/abs/2007.11898), [FAST-LIO2](https://arxiv.org/abs/2107.06829), [MASt3R-SLAM](https://arxiv.org/abs/2412.12392).
- **Project.** Run two systems on [EuRoC](https://projects.asl.ethz.ch/datasets/euroc-mav/) and write your own ATE and RPE code. Deliver a table and a plot of error when the IMU clock is shifted by 5, 10 and 20 ms.
- **Exit test.** Explain why monocular results need scale alignment, and name a motion for which visual-inertial scale cannot be observed (constant velocity).

### Stage 3, weeks 9-12: objects, language and grasps

- **Goals.** Turn a sentence into a grasp and find out why it fails.
- **Notes.** [Object Detection](../03_core_robotics_cv_problems/01_object_detection_for_robotics.md), [6D Pose](../03_core_robotics_cv_problems/02_pose_estimation_and_6d_pose.md), [Grasp Perception](../03_core_robotics_cv_problems/04_grasp_perception.md), [Failure Modes](../03_core_robotics_cv_problems/10_failure_modes_in_robot_perception.md).
- **Read.** [SAM 2](https://arxiv.org/abs/2408.00714), [Grounding DINO](https://arxiv.org/abs/2303.05499), [FoundationPose](https://arxiv.org/abs/2312.08344), [AnyGrasp](https://arxiv.org/abs/2212.08333), [OK-Robot](https://arxiv.org/abs/2401.12202).
- **Project.** Connect text, mask, grasp and motion for ten objects. Deliver 50 trials and a table that assigns each failure to one module.
- **Exit test.** Replace one module with ground truth and state how many points of success it returns. The largest gain is the bottleneck.

### Stage 4, weeks 13-16: imitation learning

- **Goals.** Train a visuomotor policy and evaluate it honestly.
- **Notes.** [Diffusion Policy and Action Generation](../06_vla_and_embodied_foundation_models/06_diffusion_policy_and_action_generation.md), [Teleoperation and Demonstrations](../07_data_simulation_and_training/02_teleoperation_and_demonstrations.md).
- **Read.** [DAgger](https://arxiv.org/abs/1011.0686), [ACT](https://arxiv.org/abs/2304.13705), [Diffusion Policy](https://arxiv.org/abs/2303.04137), [the robomimic study](https://arxiv.org/abs/2108.03298), [Much Ado About Noising](https://arxiv.org/abs/2512.01809).
- **Project.** Train ACT and Diffusion Policy with [LeRobot](https://huggingface.co/docs/lerobot/index) on one task with 50 demonstrations. Deliver 50 trials per policy, confidence intervals, and every failure video.
- **Exit test.** Say whether your data support ranking the two. With 50 trials each, 80% against 90% does not; about 200 per policy are needed for 80% power.

### Stage 5, weeks 17-20: generalist policies and world models

- **Goals.** Know what pretraining buys and what it costs.
- **Notes.** [VLA Roadmap](../06_vla_and_embodied_foundation_models/00_overview_roadmap.md), [VLA Model Architectures](../06_vla_and_embodied_foundation_models/01_vla_model_architectures.md), [World Models](../06_vla_and_embodied_foundation_models/05_world_models_for_robotics.md), [Robot Data Bottleneck](../07_data_simulation_and_training/01_robot_data_bottleneck.md).
- **Read.** [OpenVLA](https://arxiv.org/abs/2406.09246), [π0.5](https://arxiv.org/abs/2504.16054), [Data Scaling Laws](https://arxiv.org/abs/2410.18647), [V-JEPA 2](https://arxiv.org/abs/2506.09985), [DreamZero](https://arxiv.org/abs/2602.15922).
- **Project.** Fine-tune [SmolVLA](https://huggingface.co/docs/lerobot/smolvla) on 10, 25 and 50 of the stage 4 demonstrations. Deliver success curves against the stage 4 policy, plus measured latency.
- **Exit test.** Name the axis (objects, scenes, language) on which pretraining helped, with numbers.

### Stage 6, weeks 21-24: evaluation and your own question

- **Goals.** Design an experiment whose result could prove you wrong.
- **Notes.** [Evaluation and Benchmarks](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md), [Major Debates](../00_scope_and_map/03_major_debates.md), [Research Questions Backlog](03_research_questions_backlog.md).
- **Read.** [Best practices for policy evaluation](https://arxiv.org/abs/2409.09491), [policy comparison with near-optimal stopping](https://arxiv.org/abs/2503.10966), [RoboArena](https://arxiv.org/abs/2506.18123), [SIMPLER](https://arxiv.org/abs/2405.05941).
- **Project.** Choose one small question from the backlog, write the protocol before collecting data, and deliver a four-page paper with raw logs.
- **Exit test.** A colleague reproduces your main number from the repository within a day.

### Three tracks

| Track | Change the schedule | Add these notes and papers | Final project |
|---|---|---|---|
| Manipulation | Cut stage 2 to two weeks; add two weeks on contact after stage 4 | [Visuotactile Learning](../05_multimodal_perception/02_visuotactile_learning.md), [Bimanual and Dexterous Tasks](../08_manipulation_navigation_and_control/03_bimanual_and_dexterous_tasks.md), [Reactive Diffusion Policy](https://arxiv.org/abs/2503.02881), [HIL-SERL](https://arxiv.org/abs/2410.21845) | Remove and scramble the touch channel on one insertion task |
| Navigation and SLAM | Extend stage 2 to eight weeks; cut stages 4 and 5 to two weeks each | [Semantic Mapping](../03_core_robotics_cv_problems/06_semantic_mapping_for_navigation.md), [Mobile Navigation](../08_manipulation_navigation_and_control/02_perception_for_mobile_navigation.md), [DROID-SLAM](https://arxiv.org/abs/2108.10869), [ConceptGraphs](https://arxiv.org/abs/2309.16650), [Navigating to Objects](https://arxiv.org/abs/2212.00922) | Object search in a map after 20% of objects have moved |
| VLA | Compress stages 1-3 into eight weeks; double stage 5 | [pi0, GR00T, Helix](../06_vla_and_embodied_foundation_models/04_pi0_gr00t_helix.md), [Levels of Generalization](../06_vla_and_embodied_foundation_models/08_levels_of_generalization.md), [FAST](https://arxiv.org/abs/2501.09747), [Real-Time Chunking](https://arxiv.org/abs/2506.07339) | One generalization axis, tested at five levels of difficulty |

### Two weeks for a technical investor

- **Days 1-3.** [Scope Overview](../00_scope_and_map/00_overview.md) and [State of the Field](../10_frontier_2024_2026/00_state_of_the_field.md). Learn the evidence classes.
- **Days 4-6.** [Robot Data Bottleneck](../07_data_simulation_and_training/01_robot_data_bottleneck.md), [Generalist vs Specialist](../06_vla_and_embodied_foundation_models/07_generalist_vs_specialist.md), [Evaluation and Benchmarks](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md).
- **Days 7-9.** [Industry Status 2026](../10_frontier_2024_2026/08_industry_status_2026.md), [Humanoid Platforms](../09_robot_platforms_and_hardware/02_humanoid_platforms.md), [Compute, Latency and Deployment](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md).
- **Days 10-11.** Read two papers in full: [Amazon's stowing robot](https://arxiv.org/abs/2505.04572), as a model of honest deployment reporting, and [RoboArena](https://arxiv.org/abs/2506.18123).
- **Days 12-14.** Write a two-page memo that grades every claim of one company from A to D. For each claim ask how many attempts were made, who chose the objects, how many interventions occurred, what one failure costs, and what must be collected again at the next site.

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

A research note should encode an argument, not a bibliography. Its minimal
structure is: problem definition, assumptions, formal objective, evidence,
counter-evidence, failure modes, and falsifiable next experiments. Confidence
should be tied to source quality and replication status. Updating a note means
changing the claim graph when evidence changes, preserving dates and unresolved
contradictions rather than silently replacing old conclusions.

For **Reading Path for PhD Student**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for reading path for PhD student, and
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
| PRISMA 2020 | 2021 | review protocol | Provides transparent literature selection practices |
| Semantic Scholar | 2015 | literature graph | Supports citation tracing |
| Connected Papers | 2020 | discovery tool | Maps neighboring literature |
| Zotero | 2006 | reference manager | Maintains source metadata and snapshots |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| Database completion audit | coverage | files and sections complete | Prevents hollow scaffolding |
| Citation freshness audit | recency | age and source class | Flags unstable claims |
| Replication audit | evidence quality | independent confirmations | Separates demonstrations from established capability |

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

- [State Estimation for Robotics, 2nd ed. (Barfoot), 2024](https://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser24.pdf)
- [Computer Vision: Algorithms and Applications, 2nd ed. (Szeliski)](https://szeliski.org/Book/)
- [Robotic Manipulation: Perception, Planning, and Control (Tedrake, MIT course notes)](https://manipulation.csail.mit.edu/)
- [Deep Reinforcement Learning (UC Berkeley CS 185/285)](https://rail.eecs.berkeley.edu/deeprlcourse/)
- [LeRobot documentation](https://huggingface.co/docs/lerobot/index)
- [SO-101 low-cost arm: assembly and calibration guide](https://huggingface.co/docs/lerobot/so101)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
