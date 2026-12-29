# Egocentric Perception

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** This problem converts visual evidence into state variables that manipulation, navigation, and interaction policies can use under clutter, occlusion, contact, and time pressure. Egocentric Perception must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Deformable Object Perception](08_deformable_object_perception.md), [Semantic Mapping for Navigation](06_semantic_mapping_for_navigation.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot perception tasks should be defined by downstream decision sufficiency, not annotation convenience. Detection without metric pose may be useless for grasping; a perfect mask may omit material, articulation, support, or reachability; a map may be geometrically accurate but stale after interaction. Strong systems combine object-level semantics, dense geometry, temporal tracking, uncertainty, and action-conditioned queries. Evaluation should include closed-loop task success and calibrated failure detection alongside offline accuracy.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

Egocentric observations couple gaze, body motion, hands, and task intent. Wrist cameras offer precise local views but severe motion blur and self-occlusion; head cameras preserve context but may miss contact. Human datasets such as Ego4D and EPIC-KITCHENS provide rich action priors, yet embodiment, hand morphology, and action labels differ from robots.

## Topic Notes

### What each viewpoint sees

| Camera | Sees well | Misses | Role |
|---|---|---|---|
| Head | Both hands, layout, the person being served | Contact hidden behind the hand; the view moves with the neck | Search and task context |
| Chest or torso | Stable workspace view | High shelves, floor | Steady policy input |
| Wrist | Contact zone at close range, same view for any arm base | Objects outside the approach direction | Final alignment and grasp |
| External | Whole scene with fixed calibration | Occluded by the robot; does not travel | Fixed cells, evaluation |

Hsu et al. (ICLR 2022) compared the views under distribution shift. In a simulated grasping task, a wrist-only policy had 92 to 100% fewer out-of-distribution failures than a third-person policy, and 45% fewer on a real robot. The advantage disappears when the wrist camera cannot see the task state. The usual design therefore combines one global view with one camera per wrist. UMI goes further and uses only wrist cameras with a 155° fisheye lens, which keeps enough context in the image.

A moving head also creates information. Vision in Action used a 6-DoF neck that imitates human gaze and reports 45% higher success than fixed or wrist cameras on three bimanual tasks with strong occlusion.

### Ego-motion

A hand detected in the camera frame becomes useful only after the camera's own motion is removed:

```math
{}^{w}p_{\mathrm{hand}}(t)={}^{w}T_{c}(t)\ {}^{c}p_{\mathrm{hand}}(t)
```

A head rotation error of 1° moves a hand at 0.5 m by 9 mm. Glasses and headsets solve this with calibrated cameras and an IMU. Internet video has neither, so scale and trajectory are uncertain. Moving hands also fill much of the image and corrupt visual odometry unless they are masked.

The size of the problem shows in HaWoR's results on the HOT3D dataset. After aligning each hand to the ground truth, joint error was 5 to 11 mm for four of the five methods. When only the first frames were aligned, the error in world coordinates was 33 mm for HaWoR and 119 to 156 mm for pipelines that attach a hand model to a standard SLAM system. Read the metric name before you compare papers: PA-MPJPE hides exactly the error a robot would execute.

### Hand pose

Most methods regress the MANO hand model, a mesh controlled by joint rotations and a few shape parameters. HaMeR reports 6.0 mm aligned joint error on FreiHAND and 7.7 mm on HO3Dv2, which includes held objects. Remaining difficulties:

- the held object hides the fingertips that make contact;
- a fingertip error of 5 mm cannot separate touching from hovering, so contact needs a tactile glove, an object model or a learned contact classifier;
- hands leave the image while the arm still moves;
- force is invisible.

### From human hand to robot hand

Fingertip retargeting solves a small optimization for each frame. This is the form used by AnyTeleop:

```math
\min_{q_t}\ \sum_i\lVert \alpha\,v_t^i-f_i(q_t)\rVert^2+\beta\lVert q_t-q_{t-1}\rVert^2\quad\text{s.t.}\quad q_l\le q_t\le q_u
```

The $`v_t^i`$ are human keypoint vectors, $`f_i`$ is the robot's forward kinematics, $`\alpha`$ corrects hand size and $`\beta`$ smooths the motion. In teleoperation the operator sees the result and corrects it. Recorded video has no such feedback, so small errors become failed grasps.

Options, from most to least direct:

- **Same tool:** a handheld gripper identical to the robot's (UMI) removes the mapping problem.
- **Reduced action:** keep wrist pose and thumb–finger opening, and drive a parallel gripper. Phantom also paints the human arm out of the video and renders a robot in its place. It reports up to 92% success on a task without any robot data.
- **Full-hand retargeting:** needed for in-hand manipulation, and most sensitive to pose error.
- **Shared policy:** EgoMimic trains one policy on aligned human and robot data, with improvements of 34 to 228% over robot data alone in its tasks.

### Failure cases

- The head camera sits higher or tilts differently in the robot than in the training data.
- Image and joint state carry different delays. UMI measures each delay and aligns the streams.
- Fast head turns blur the image just when the target changes.
- Human motions exceed the robot's reach or speed, so a correct trajectory cannot be followed.

### Default choices

Use one wide head or chest camera plus wrist cameras, with hardware time stamps. For data collection prefer devices with built-in tracking over plain video. Judge hand trackers by world-frame error over several seconds. Start with wrist pose and gripper opening before attempting full-hand transfer.

It is settled that wrist views help contact. It is contested how much robot data human video can replace, because most studies test few tasks and few robots.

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

For **Egocentric Perception**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for egocentric perception, and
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

**Egocentric human data became a mainstream robot-learning resource.**

- **EgoDex** (Apple, ICLR 2026): 829 hours of Vision Pro egocentric video with 3D hand tracking across 194 tasks.
- **EgoMimic** (ICRA 2025) and **EgoZero** learn manipulation from Project Aria recordings. Meta announced its Aria Gen 2 glasses in February 2025, released a pilot dataset in October 2025, and takes applications from researchers.
- **Larger 2026 corpora:** EgoVerse (1,362 hours, 1,965 tasks) and EgoLive (1,680 hours).

**Industrial use**

- Physical Intelligence reports that human-to-robot transfer emerges in sufficiently pretrained VLAs (December 2025).
- Figure's Project Go-Big trains navigation from human video.
- 1X adapts its world model on egocentric footage.

**The embodiment gap remains the key research variable**

The gap spans hand morphology, camera placement and the lack of force labels. Reported gains should be stratified by how much robot data was added afterwards.

**Update: later 2025 and 2026**

- **[NVIDIA Human-1M-100K](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K)** (November 2026): 100,000 open hours with head pose and 21 keypoints per hand.
- **[RoboCap-10k](https://arxiv.org/abs/2611.26916)** (November 2026): 10,000 hours recorded with one calibrated six-camera hat, with metric hand poses.
- **[EgoHand](https://arxiv.org/abs/2610.30293)** (NVIDIA, October 2026): 3D hand reconstruction in about 9 ms, with a license that allows commercial use.

**Sources:** [EgoDex](https://arxiv.org/abs/2505.11709) · [EgoMimic](https://arxiv.org/abs/2410.24221) · [EgoZero](https://arxiv.org/abs/2505.20290) · [EgoVerse](https://arxiv.org/abs/2604.07607) · [EgoLive](https://arxiv.org/abs/2604.23570) · [Aria Gen 2](https://www.projectaria.com/glasses/) · [Figure Project Go-Big](https://www.figure.ai/news/project-go-big)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Mask R-CNN | 2017 | instance segmentation | Established strong object masks for manipulation pipelines |
| DenseFusion | 2019 | 6D pose | Fused RGB and depth at pixel level |
| Contact-GraspNet | 2021 | grasp perception | Generated collision-aware 6-DoF grasps in clutter |
| Grounded SAM | 2023 | open-vocabulary segmentation | Composed language grounding with segmentation |
| SAM 2 | 2024 | video segmentation | Promptable segmentation with streaming memory for real-time video |
| EgoVLP | 2022 | video-language pretraining | Egocentric video-language alignment |
| Ego-Exo4D | 2024 | multiview dataset | Links first- and third-person skilled activity |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| YCB-Video | 6D object pose | ADD-S, AUC | Tests cluttered tabletop pose |
| GraspNet-1Billion | 6-DoF grasping | AP under friction thresholds | Large-scale cluttered grasp evaluation |
| BEHAVIOR-1K | interactive household tasks | task success | Evaluates state changes and long-horizon perception |
| EgoDex | dexterous hand trajectory prediction | trajectory error | 829 hours of egocentric video with 3D hand tracking |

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

- [Vision-Based Manipulators Need to Also See from Their Hands, ICLR 2022](https://arxiv.org/abs/2203.12677)
- [Vision in Action: Learning Active Perception from Human Demonstrations, 2025](https://arxiv.org/abs/2506.15666)
- [HaWoR: World-Space Hand Motion Reconstruction, 2025](https://arxiv.org/abs/2501.02973)
- [HaMeR: Reconstructing Hands in 3D with Transformers, 2023](https://arxiv.org/abs/2312.05251)
- [AnyTeleop, RSS 2023](https://arxiv.org/abs/2307.04577)
- [Universal Manipulation Interface (UMI), 2024](https://arxiv.org/abs/2402.10329)
- [EgoMimic, 2024](https://arxiv.org/abs/2410.24221)
- [Phantom: Training Robots Without Robots, CoRL 2025](https://arxiv.org/abs/2503.00779)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
