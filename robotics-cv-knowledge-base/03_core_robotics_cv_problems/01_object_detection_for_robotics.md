# Object Detection for Robotics

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** This problem converts visual evidence into state variables that manipulation, navigation, and interaction policies can use under clutter, occlusion, contact, and time pressure. Object Detection for Robotics must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Task Map](00_task_map.md), [Pose Estimation and 6D Pose](02_pose_estimation_and_6d_pose.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot perception tasks should be defined by downstream decision sufficiency, not annotation convenience. Detection without metric pose may be useless for grasping; a perfect mask may omit material, articulation, support, or reachability; a map may be geometrically accurate but stale after interaction. Strong systems combine object-level semantics, dense geometry, temporal tracking, uncertainty, and action-conditioned queries. Evaluation should include closed-loop task success and calibrated failure detection alongside offline accuracy.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### What the robot needs from a detector

A detector returns a set of instances, each with a region, a label or phrase, and a score. The robot uses the region to crop depth, so a mask is worth more than a box: a box around a mug also contains the table behind it. A common recipe erodes the mask by a few pixels and takes the median depth, which removes mixed pixels at the silhouette.

Image size limits everything else. An object of width $`X`$ at distance $`Z`$ covers $`fX/Z`$ pixels. With $`f=600`$ px, a 10 mm screw covers 6 px at 1 m and 20 px at 0.3 m. COCO counts anything below 32 × 32 px as small, so the usual remedy is a wrist camera or a tiled high-resolution crop.

### Method families

| Family | Examples | Use it when | Weak point |
|---|---|---|---|
| Closed-set, real time | Faster R-CNN, RT-DETR, RF-DETR | The item list is fixed and you can label images | Unknown items are missed or forced into a known class |
| Open-vocabulary | OWLv2, Grounding DINO, YOLO-World, SAM 3 | The item list changes or commands arrive as language | Scores shift with the prompt; absent objects are "found" |
| Class-agnostic instances | UOIS-Net, SAM 2 with prompts | Bins and clutter where identity does not matter | Touching items merge, printed patterns split |
| CAD or exemplar matching | CNOS | A catalog changes weekly and retraining is too slow | Similar or textureless items |

Reported speeds: RT-DETR-R50 reaches 53.1 AP on COCO at 108 FPS on a T4 GPU. YOLO-World reaches 35.4 AP on LVIS at 52 FPS on a V100 without training on LVIS. Meta reports 30 ms per image for SAM 3 on an H200 with more than 100 objects. An embedded robot computer is several times slower, so measure on the target.

### What average precision hides

```math
\mathrm{AP}=\frac{1}{10}\sum_{\tau\in\{0.50,0.55,\dots,0.95\}}\int_0^1 p_\tau(r)\,dr
```

- **Threshold.** AP integrates over all confidence levels, but the robot runs at one. Report precision and recall at that operating point. SAM 3's authors changed their metric for this reason and score only predictions above 0.5.
- **Absent objects.** An image without the target contributes little to AP, while a robot sent to fetch a missing object acts on every false positive. Described Object Detection includes such negative cases. In a SAM 3 ablation, adding hard negative phrases raised the image-level presence correlation from 0.44 to 0.68.
- **Localization.** Two equal boxes of width $`w`$, shifted sideways by $`d`$, have $`\mathrm{IoU}=(w-d)/(w+d)`$. An IoU of 0.5 means $`d=w/3`$, and 0.75 means $`d=w/7`$. For a 60 mm object that is 20 mm and 8.6 mm. A gripper with an 85 mm opening tolerates 12.5 mm, so a "correct" detection at IoU 0.5 can still cause a collision.
- **Identity.** To pick "the same cup" later you need tracking quality. HOTA combines detection and association accuracy as a geometric mean at each localization threshold.

### Confidence as a decision variable

Act when the expected cost of acting is lower than the cost of looking again:

```math
p \;>\; \frac{C_{\mathrm{FP}}}{C_{\mathrm{FP}}+C_{\mathrm{FN}}}
```

If a wrong pick costs 30 s of recovery and an unnecessary second view costs 3 s, the threshold is 0.91. The rule only works if $`p`$ is calibrated. Modern networks tend to be overconfident, and temperature scaling on a few held-out images from the robot is the simplest correction. Open-vocabulary models need this check for each prompt.

Consecutive frames share the same errors, so averaging ten frames from one viewpoint adds little evidence. Move the camera before you count a second vote. Keep low-score boxes for tracking: ByteTrack showed that many of them are occluded objects that belong to an existing track.

### Failure cases specific to detection

- Two identical boxes placed side by side become one mask, and the grasp lands on the seam.
- A photo of the product on packaging is detected as the product. Checking the depth relief inside the mask catches this.
- The gripper is detected as an object or hides the target. Mask it out with forward kinematics.
- Modal boxes cover the visible part only, so their center shifts under occlusion.
- Novel objects in open-set scenes receive confident known labels.

### Default choices

- **Fixed catalog:** fine-tune a real-time detector on your own images, including empty scenes, and tune the threshold on logged runs.
- **Open item list:** run an open-vocabulary segmenter at a low rate to initialize, and a mask tracker at frame rate.
- **Always:** compare the metric size from mask and depth with the expected object size before moving.

It is settled that common object categories are detectable at robot speed. It is contested whether a separate detector is needed once a policy consumes images directly. Detectors persist where a system must count items, log decisions or refuse a request.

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

For **Object Detection for Robotics**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for object detection for robotics, and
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

**Open-vocabulary detection and segmentation consolidated into a few foundation models.**

- **SAM 3 "Segment Anything with Concepts"** (Meta, November 2025, ICLR 2026)
  - Returns every instance matching a noun phrase or an image exemplar, in images and video.
  - Introduces the SA-Co benchmark, with 207,000 unique concepts according to the paper (the code repository says 270,000).
  - Largely subsumes Grounded-SAM-style detector-plus-segmenter pipelines.
- **DINOv3** (Meta, August 2025): a 7B self-supervised backbone, with distilled variants, whose frozen features rival specialized models on dense tasks.
- **SigLIP 2** (February 2025).
- **Meta's Perception Encoder** (April 2025).

**What changes for robotics**

- The detection bottleneck moves further downstream, to:
  - metric pose;
  - instance persistence through manipulation;
  - calibrated rejection of absent objects.
- Concept prompts make it easy to "find" an object that is not present. Evaluation should include negative queries.

**Update: later 2025 and 2026**

- **[SAM 3.1](https://ai.meta.com/blog/segment-anything-model-3/)** (March 2026) replaces SAM 3 directly. It tracks up to 16 objects per pass and doubles video throughput from 16 to 32 FPS on one H100, according to Meta.
- **[LocateAnything](https://arxiv.org/abs/2605.27365)** (NVIDIA, May 2026) decodes a whole box or point in one step and was trained on 138 million samples.

**Sources:** [SAM 3](https://arxiv.org/abs/2511.16719) · [DINOv3](https://arxiv.org/abs/2508.10104) · [SigLIP 2](https://arxiv.org/abs/2502.14786) · [Perception Encoder](https://arxiv.org/abs/2504.13181)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Mask R-CNN | 2017 | instance segmentation | Established strong object masks for manipulation pipelines |
| DenseFusion | 2019 | 6D pose | Fused RGB and depth at pixel level |
| Contact-GraspNet | 2021 | grasp perception | Generated collision-aware 6-DoF grasps in clutter |
| Grounded SAM | 2023 | open-vocabulary segmentation | Composed language grounding with segmentation |
| SAM 2 | 2024 | video segmentation | Promptable segmentation with streaming memory for real-time video |
| DETR | 2020 | detector | Set prediction without hand-designed anchors |
| OWL-ViT | 2022 | open-vocabulary detector | Text-conditioned long-tail detection |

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

- [SAM 3: Segment Anything with Concepts, 2025](https://arxiv.org/abs/2511.16719)
- [DETRs Beat YOLOs on Real-time Object Detection (RT-DETR), 2023](https://arxiv.org/abs/2304.08069)
- [Grounding DINO, 2023](https://arxiv.org/abs/2303.05499)
- [Described Object Detection, NeurIPS 2023](https://arxiv.org/abs/2307.12813)
- [CNOS: CAD-based Novel Object Segmentation, ICCV 2023 workshop](https://arxiv.org/abs/2307.11067)
- [On Calibration of Modern Neural Networks, ICML 2017](https://arxiv.org/abs/1706.04599)
- [TIDE: A General Toolbox for Identifying Object Detection Errors, 2020](https://arxiv.org/abs/2008.08115)
- [ByteTrack, 2021](https://arxiv.org/abs/2110.06864)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
