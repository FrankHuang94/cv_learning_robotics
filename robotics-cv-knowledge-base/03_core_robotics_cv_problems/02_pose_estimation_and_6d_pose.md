# Pose Estimation and 6D Pose

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** This problem converts visual evidence into state variables that manipulation, navigation, and interaction policies can use under clutter, occlusion, contact, and time pressure. Pose Estimation and 6D Pose must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Object Detection for Robotics](01_object_detection_for_robotics.md), [Affordance Detection](03_affordance_detection.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot perception tasks should be defined by downstream decision sufficiency, not annotation convenience. Detection without metric pose may be useless for grasping; a perfect mask may omit material, articulation, support, or reachability; a map may be geometrically accurate but stale after interaction. Strong systems combine object-level semantics, dense geometry, temporal tracking, uncertainty, and action-conditioned queries. Evaluation should include closed-loop task success and calibrated failure detection alongside offline accuracy.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

The output is a rigid transform from the object frame to the camera frame. The robot multiplies it with the hand-eye transform and the arm kinematics, so all three errors reach the fingertip.

### Tolerance arithmetic

A pose error $`(\Delta t,\Delta\theta)`$ displaces a point at distance $`r`$ from the object origin by at most

```math
e(r)\ \le\ \lVert\Delta t\rVert+2r\sin(\Delta\theta/2).
```

- A 2° error on a 200 mm tool that is held at one end moves the other end by 7 mm.
- RGB alone measures depth through apparent size. A 100 mm object at 0.8 m covers 75 px when $`f=600`$ px, and one pixel of size error becomes 11 mm of depth error. Lateral error for one pixel is 1.3 mm.
- Consequence: coarse picking works from one RGB-D view. Insertion with sub-millimeter clearance needs close-range views, compliance or touch.

### Metrics

| Metric | Measures | Suited to | Caveat |
|---|---|---|---|
| ADD | Mean distance between corresponding model points | Asymmetric objects | Punishes equivalent poses of symmetric objects |
| ADD-S | Mean distance to the closest model point | Symmetric objects | Optimistic: it can hide a large rotation error |
| VSD | Share of visible pixels whose depth disagrees by more than a tolerance | Views where occlusion makes poses indistinguishable | Needs rendering and visibility masks |
| MSSD | Largest vertex displacement, minimized over symmetries | Grasping and assembly | Needs a list of symmetries |
| MSPD | Largest projected displacement, minimized over symmetries | AR, RGB-only methods | Ignores error along the optical axis |

```math
e_{\mathrm{MSSD}}=\min_{S\in\mathcal{S}_M}\ \max_{x\in V_M}\ \lVert \hat{P}x-\bar{P}Sx\rVert_2
```

The common ADD threshold is 10% of the object diameter, or 20 mm for a 200 mm object. BOP averages MSSD recall over thresholds from 5% to 50% of the diameter. A high benchmark score therefore says little about 2 mm accuracy. Also report recall at 2, 5 and 10 mm on your own parts.

### The BOP protocol

- **6D localization** tells the method which instances are visible. The score is average recall (AR), the mean over VSD, MSSD and MSPD.
- **6D detection** gives no such list and uses average precision (AP) over MSSD and MSPD. It is closer to robot use.
- **Unseen objects** must be onboarded in 5 minutes on one GPU, from a CAD model (model-based) or from reference videos (model-free).
- **BOP-Industrial**, added in 2025, covers cluttered industrial parts and allows several camera views.

### State of the benchmark

Values read from the public leaderboards on 2026-12-29. They are self-submitted, and run times come from different computers.

- **Unseen objects, localization on the seven core datasets:** the best entries reach 0.89 AR with multiple views and about 0.86 without a multi-view label. The challenge winners scored 0.674 in 2023 and 0.821 in 2024. FoundationPose is listed at 0.734.
- **Seen objects, same datasets:** 0.88. The accuracy gap to unseen objects has closed, but the leading unseen-object entries need about 6 to 60 s per image. One entry reaches 0.83 in 0.9 s.
- **Industrial parts, unseen, detection:** 0.92 AP for the best multi-view RGB method, 0.71 for the best single-view RGB-D method. The same method (FRTPose-WAPR.v2) rises from 0.71 to 0.83 when it may use several views.
- **Model-free detection on BOP-H3:** 0.51 AP, against 0.69 with CAD models.
- The 2024 report named 2D detection as the main bottleneck, at 52 AP for unseen against 80 AP for seen objects.

### Method families

- **Correspondences plus PnP** (PVNet, SurfEmb, GDRNPP) are trained per object set. They are fast and accurate when the catalog is fixed.
- **Render-and-compare** (DeepIM, CosyPose, MegaPose, FoundationPose) renders the CAD model at a hypothesis and predicts the correction. It generalizes to new objects, and its cost grows with the number of hypotheses. FoundationPose reports about 1.3 s to initialize one object and about 32 Hz tracking on an RTX 3090. Its public code is licensed for non-commercial use only.
- **Model-free** methods (OnePose, BundleSDF, Any6D) build a model from reference images or video first.
- **Category-level** methods (NOCS) predict pose and size in a shared canonical space, for tasks such as "any mug".
- **Distribution-valued** methods (Implicit-PDF, PoseRBPF) keep several modes. Use them when symmetry or occlusion leaves the pose ambiguous.

### Tracking and failure cases

Tracking refines the last pose and is much cheaper than initialization, but it drifts and can lock onto the wrong object. Render the tracked model every frame, compare it with the observed depth, and re-initialize when the overlap drops. Typical failures are a 180° flip when a handle or label is hidden, a rim-only view of a bowl, shiny metal with missing depth, a CAD model that differs from the real part, and occlusion by the robot's own fingers.

### Default choices

With a CAD model and RGB-D, start with a render-and-compare method, initialize once and track. For shiny industrial parts add a second view before changing the network. Without a model, ask first whether a grasp detector or a learned policy removes the need for pose at all. That question is open for general manipulation and settled for assembly, where a pose or an equivalent alignment signal is still required.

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

For **Pose Estimation and 6D Pose**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for pose estimation and 6D pose, and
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

**FoundationPose is still the novel-object tracker packaged in NVIDIA's robot software, but it no longer leads on accuracy.** On the BOP leaderboard for localizing unseen objects with a CAD model it scores 0.734 average recall, against 0.840 for FRTPose-WAPR (May 2025) and 0.894 for the multi-view Auto-6DPose (December 2026). Entries are self-submitted, and many need tens of seconds per image.

**Adjacent developments**

- **SAM 3D Objects** (Meta, November 2025; CVPR 2026 honorable mention) reconstructs objects and scenes from a single image. This enables mesh-free pipelines in which a model is generated on the fly before pose estimation.
- **Feed-forward multi-view geometry** (VGGT, MapAnything) supplies camera poses and point maps that can initialize object pose.
- **Event-camera 6D pose (MTevent, CVPR 2025 workshop):** FoundationPose on RGB images reaches an average recall of only 0.22 on it, even with ground-truth masks. This exposes a motion-blur and high-dynamic-range gap that frame-based pose methods have not closed.

**Update: later 2025 and 2026**

- **[WAPR](https://arxiv.org/abs/2610.09535)** (ECCV 2026) corrects rotation errors of up to 90 degrees, so 12 candidate poses are enough. It runs in under one second per frame.
- **[Auto-6DPose](https://arxiv.org/abs/2612.43193)** (December 2026) uses one model for RGB, gray and RGB-D from one to eight views. It leads BOP and needs about 62 s per image.
- **[XYZ-IBD](https://arxiv.org/abs/2506.00599)** (ECCV 2026) covers metallic, symmetric industrial parts in bins. Methods built for household objects drop sharply on it.
- **[BOP-Active](https://arxiv.org/abs/2612.29769)** (December 2026) finds that extra camera views matter more than the choice of pose estimator.

**Sources:** [FoundationPose](https://arxiv.org/abs/2312.08344) · [BOP leaderboards](https://bop.felk.cvut.cz/leaderboards/) · [BOP Challenge 2025](https://bop.felk.cvut.cz/challenges/bop-challenge-2025/) · [SAM 3D](https://arxiv.org/abs/2511.16624) · [MTevent](https://arxiv.org/abs/2505.11282) · [Isaac ROS 5.0](https://blogs.nvidia.com/blog/isaac-ros-5-0-agentic-open-source-robotics/)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Mask R-CNN | 2017 | instance segmentation | Established strong object masks for manipulation pipelines |
| DenseFusion | 2019 | 6D pose | Fused RGB and depth at pixel level |
| Contact-GraspNet | 2021 | grasp perception | Generated collision-aware 6-DoF grasps in clutter |
| Grounded SAM | 2023 | open-vocabulary segmentation | Composed language grounding with segmentation |
| SAM 2 | 2024 | video segmentation | Promptable segmentation with streaming memory for real-time video |
| PoseCNN | 2018 | 6D pose | Direct pose estimation in clutter |
| FoundationPose | 2024 | 6D pose and tracking | Unified model-based and model-free pose for novel objects |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| YCB-Video | 6D object pose | ADD-S, AUC | Tests cluttered tabletop pose |
| GraspNet-1Billion | 6-DoF grasping | AP under friction thresholds | Large-scale cluttered grasp evaluation |
| BEHAVIOR-1K | interactive household tasks | task success | Evaluates state changes and long-horizon perception |
| BOP Challenge | 6D pose | AR over pose errors | Standardizes object-pose evaluation |
| HOPE | household pose | ADD-H | Real cluttered RGB-D scenes of toy grocery objects |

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

- [BOP leaderboards](https://bop.felk.cvut.cz/leaderboards/)
- [BOP Challenge 2024 on Model-Based and Model-Free 6D Object Pose Estimation, CVPR 2025 workshop](https://arxiv.org/abs/2504.02812)
- [BOP Challenge 2020 on 6D Object Localization (metric definitions), ECCV 2020 workshop](https://arxiv.org/abs/2009.07378)
- [FoundationPose, CVPR 2024](https://arxiv.org/abs/2312.08344)
- [MegaPose, CoRL 2022](https://arxiv.org/abs/2212.06870)
- [Normalized Object Coordinate Space (NOCS), CVPR 2019](https://arxiv.org/abs/1901.02970)
- [BundleSDF, CVPR 2023](https://arxiv.org/abs/2303.14158)
- [Implicit-PDF, 2021](https://arxiv.org/abs/2106.05965)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
