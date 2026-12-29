# Human Robot Scene Understanding

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** This problem converts visual evidence into state variables that manipulation, navigation, and interaction policies can use under clutter, occlusion, contact, and time pressure. Human Robot Scene Understanding must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Deformable Object Perception](08_deformable_object_perception.md), [Failure Modes in Robot Perception](10_failure_modes_in_robot_perception.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot perception tasks should be defined by downstream decision sufficiency, not annotation convenience. Detection without metric pose may be useless for grasping; a perfect mask may omit material, articulation, support, or reachability; a map may be geometrically accurate but stale after interaction. Strong systems combine object-level semantics, dense geometry, temporal tracking, uncertainty, and action-conditioned queries. Evaluation should include closed-loop task success and calibrated failure detection alongside offline accuracy.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### What to estimate about a person

| Quantity | Typical method | Reported accuracy | Used for |
|---|---|---|---|
| Presence and distance | Safety laser scanner, light curtain, safety-rated 3D camera | Certified tolerance | Slowing and stopping |
| 2D keypoints | ViTPose | 80.9 AP on COCO test-dev | Attention, activity |
| 3D body | HMR 2.0 | 70 mm joint error on 3DPW, pelvis-aligned | Proximity by body part, prediction |
| Gaze target | Gaze-LLE | State of the art at CVPR 2025 | Who or what a person attends to |

The 70 mm excludes the error in the person's absolute position. For distance to the robot, combine keypoints with measured depth.

### Speed and separation monitoring

The robot may move while the distance to every person stays above the protective separation distance:

```math
S_p=S_h+S_r+S_s+C+Z_d+Z_r
```

- $`S_h=v_h(T_r+T_s)`$ is the distance the person covers while the system reacts and stops. The default approach speed is $`v_h=1.6`$ m/s.
- $`S_r=v_rT_r`$ is robot motion during the reaction time, and $`S_s`$ is its stopping distance.
- $`C`$ is how far a body part can intrude before it is sensed. $`Z_d`$ and $`Z_r`$ are the position uncertainties of person and robot.

Example with illustrative values: reaction time 0.2 s, stopping time 0.4 s, robot speed 1 m/s with linear braking, and 0.1 m for the last three terms. The sum is 0.96 + 0.20 + 0.20 + 0.10 = 1.46 m. Every extra 100 ms of perception delay adds 0.26 m. A published setup with a UR3 at 0.5 m/s, 28 ms reaction and 400 ms stopping time arrived at about 0.8 m. Latency therefore decides floor space, and a slower but more accurate network can make the cell worse.

The alternative is **power and force limiting**: contact is allowed below pressure and force limits for each body region. The two modes combine well. Slow down as a person approaches, and stop for the head, where contact is not accepted.

### Standards

ISO 10218-1 and -2 were revised in 2025 and absorbed most of ISO/TS 15066, which until then was a separate technical specification. This summary relies on a 2026 review article and a manufacturer interview, because the standards are sold commercially.

- Collaboration is now a property of the application. The term "collaborative robot" was dropped.
- Speed and separation monitoring, power and force limiting, and hand-guided control are described as safety functions. Required levels are PL d or SIL 2 for Class II robots and PL b or SIL 1 for the lighter Class I.
- The scope excludes domestic and medical use and robots on mobile platforms, so home humanoids need other standards.
- The EU Machinery Regulation applies from 20 January 2027.

A neural body tracker has no such safety rating. The accepted architecture has two layers. A certified sensor and controller guarantee the stop. The learned perception runs above it and makes stops rarer by slowing, replanning or waiting early.

### Motion and intent

For walking people, a constant-velocity model outperformed the learned predictors in a 2019 comparison, so always include it as a baseline. For reaching arms, useful horizons are short. Intent signals such as gaze, head direction and reach onset help to choose the robot's next task. A cautious design lets predictions enlarge the protected zone and never shrink it.

### Handover

A handover has two phases, and perception changes between them.

1. **Before contact:** detect that a person offers or requests an object, estimate object and hand pose, and choose a grasp that leaves the fingers clear. For robot-to-human handover, present the handle or a free side.
2. **During contact:** vision is occluded, so force decides. Release when the measured load shifts to the person, and hold when it does not.

HandoverSim provides a reproducible benchmark based on recorded human motion. It counts contact with the hand and dropping the object as failures.

### Privacy

Robots at home also record visitors and family members who never agreed to it. In 2022 MIT Technology Review reported that intimate images from development versions of iRobot's Roomba J7 had been posted online by contract labelers. iRobot said that its paid testers had signed consent agreements. Practical measures are to convert images to keypoints on the device, store no raw video by default, show when recording is active, and set deletion dates. The EU AI Act has prohibited emotion inference at the workplace since 2 February 2025, except for medical or safety reasons. That limits "worker state" features in industrial products.

### Failure cases and defaults

- A seated, crouching or partly hidden person is missed. Test these poses explicitly.
- A person carrying a large box no longer looks like a person. Distance sensing must not depend on classification.
- Mannequins, posters and mirrors cause false stops.
- Skin tone, clothing and wheelchairs belong in the test matrix.

Start with a certified scanner for the stop function, add depth-based distance per body part for smooth slowing, and treat gaze and intent as hints. How learned perception could itself earn a safety rating is unresolved.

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

For a perception output $`y=f_\theta(o)`$, the correct objective is not merely
$`\ell(y,y^\star)`$ but expected downstream regret:

```math
\mathcal{R}(\theta)=\mathbb{E}\left[
J(\pi^\star,x)-J(\pi(f_\theta(o)),x)\right].
```

This exposes why annotation metrics can be misleading. A small mask error on a
background pixel may be irrelevant, while a similar error at a grasp contact,
door edge, or traversability boundary changes the feasible action set. Research
should therefore report both task-native perception metrics and decision-aware
metrics that weight errors by their physical consequence.

For **Human Robot Scene Understanding**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for human robot scene understanding, and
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

- **Data with people present.** [HABIT](https://arxiv.org/abs/2606.31682), a [NeurIPS 2026 award runner-up](https://blog.neurips.cc/2026/12/08/neurips-2026-best-paper-awards/), records more than 10,000 episodes in which a person acts as collaborator, coworker or supervisor.
- **Benchmarks with active people.** [HARP-Bench](https://arxiv.org/abs/2611.11123) (CoRL 2026) tests cueing, interruption and shared presence during manipulation. [Follow-Bench 2.0](https://arxiv.org/abs/2611.32579) (NeurIPS 2026) tests socially aware person following. Both run in simulation.
- **Perception.** [SAM 3D Body](https://arxiv.org/abs/2602.15989) recovers body, hand and foot pose from one image.
- **Navigation.** [SocialNav](https://arxiv.org/abs/2511.21135) (CVPR 2026) trains socially aware navigation on 7 million samples and reports 38% higher success than the previous best method.

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Mask R-CNN | 2017 | instance segmentation | Established strong object masks for manipulation pipelines |
| DenseFusion | 2019 | 6D pose | Fused RGB and depth at pixel level |
| Contact-GraspNet | 2021 | grasp perception | Generated collision-aware 6-DoF grasps in clutter |
| Grounded SAM | 2023 | open-vocabulary segmentation | Composed language grounding with segmentation |
| SAM 2 | 2024 | video segmentation | Promptable segmentation with streaming memory for real-time video |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| YCB-Video | 6D object pose | ADD-S, AUC | Tests cluttered tabletop pose |
| GraspNet-1Billion | 6-DoF grasping | AP under friction thresholds | Large-scale cluttered grasp evaluation |
| BEHAVIOR-1K | interactive household tasks | task success | Evaluates state changes and long-horizon perception |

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

- [Comparative Analysis of ISO 10218 (2011 vs. 2025) and Integration of ISO/TS 15066, 2026](https://arxiv.org/abs/2602.17822)
- [Safe Physical HRI: Speed and Separation Monitoring with Power and Force Limiting, IROS 2019](https://arxiv.org/abs/1908.03046)
- [Vision-Based Safety System for Barrierless Human-Robot Collaboration, IROS 2022](https://arxiv.org/abs/2208.02010)
- [Object Handovers: a Review for Robotics, 2020](https://arxiv.org/abs/2007.12952)
- [HandoverSim, ICRA 2022](https://arxiv.org/abs/2205.09747)
- [What the Constant Velocity Model Can Teach Us About Pedestrian Motion Prediction, 2019](https://arxiv.org/abs/1903.07933)
- [Humans in 4D (HMR 2.0), ICCV 2023](https://arxiv.org/abs/2305.20091)
- [A Roomba recorded a woman on the toilet, MIT Technology Review 2022](https://www.technologyreview.com/2022/12/19/1065306/roomba-irobot-robot-vacuums-artificial-intelligence-training-data-privacy/)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
