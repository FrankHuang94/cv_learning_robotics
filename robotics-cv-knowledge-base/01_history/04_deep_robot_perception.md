# Deep Robot Perception

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** The history matters because today's foundation policies inherit unresolved assumptions from calibration, stereo, SLAM, recognition, and behavior cloning.  
> **Related Sections:** [RGB-D and 3D Perception](03_rgbd_and_3d_perception.md), [Multimodal and Foundation Models](05_multimodal_and_foundation_models.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot vision evolved through overlapping regimes rather than clean replacement: engineered geometry and control; probabilistic state estimation; RGB-D reconstruction; deep discriminative perception; self-supervised representation learning; and multimodal policies. Classical methods remain inside modern systems as coordinate transforms, optimization, tracking, collision checks, and safety monitors. The decisive shift is from estimating a static world for a downstream planner toward learning representations jointly with language and action.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### The import: pretrained features

AlexNet won the 2012 ImageNet challenge with 15.3% top-5 error against 26.2% for the runner-up. The result that mattered for robotics came a year later. R-CNN (posted November 2013) showed that a network trained on ImageNet classification, then fine-tuned on a small detection dataset, raised mean average precision on PASCAL VOC 2012 by more than 30% relative, to 53.3%. Its stated insight was a recipe: when labeled data is scarce, pretrain on a large auxiliary task and fine-tune. Robotics always has scarce labels.

### How the recipe entered manipulation

| System | Role of the network | Result |
|---|---|---|
| Lenz, Lee and Saxena (2013) | Two networks in cascade score grasp rectangles in RGB-D; trained with autoencoder pretraining | 84% success on Baxter, 89% on PR2 |
| Redmon and Angelova (2014) | ImageNet-pretrained AlexNet regresses grasps in one pass; depth replaces the blue channel | 88% on the Cornell dataset, 76 ms per image against 13.5 s for the Lenz detector |
| Pinto and Gupta (2015) | AlexNet convolution layers with an 18-way output over gripper angles; 50,000 self-labeled tries in 700 robot hours | 66% success on novel objects |
| Zeng and colleagues (2017) | Fully convolutional networks score suction and grasp at every pixel, before recognition | First place in the stowing task of the 2017 Amazon Robotics Challenge |

The blue-channel trick deserves attention. Adding a fourth input channel would have discarded the pretrained first layer, so the authors overwrote blue with depth, and features tuned on blue still helped. Pretrained weights had become more valuable than a clean input design. The same logic explains why robot policies today accept 224-pixel color images.

Zeng's order of operations also reversed the classical pipeline. Grasp first, then hold the object up and identify it. Grasping needs local geometry, which generalizes; naming needs instance knowledge, which does not.

### Robots that label their own data

Human grasp labels are biased and ambiguous, so groups let the robot try. Levine and colleagues (2016) collected more than 800,000 grasps over two months with 6 to 14 arms. Their network predicts the probability that a candidate gripper motion will end in a successful grasp, and a sampler picks the best motion at 2 to 5 Hz. Because the camera sees the gripper, no camera-to-robot calibration is needed. The failure rate was 20% with this continuous correction and 43% for an open-loop version. QT-Opt (2018) replaced the one-step target with Q-learning, used 580,000 grasps and about 800 robot hours on 7 robots, and reported 96% success on unseen objects, including learned regrasps.

These numbers also show the ceiling. Hundreds of robot hours bought one skill, for one gripper, over one kind of bin.

### Pixels to torques

Levine, Finn and colleagues (posted April 2015) trained a 92,000-parameter network from 240 by 240 images to joint torques on a PR2, using trajectory optimizers as teachers. Its lasting part is the spatial softmax, which turns each feature map $`a_c`$ into one image coordinate:

```math
s_{cij}=\frac{e^{a_{cij}}}{\sum_{i',j'}e^{a_{ci'j'}}},\qquad \mathbf f_c=\sum_{i,j}s_{cij}\,(x_{ij},y_{ij}).
```

The controller receives 32 learned points, a deliberate echo of visual servoing. The layer is cheap and data-efficient, and it fails when two similar objects are visible, because the expected coordinate lands between them.

### Synthetic supervision

- **Analytic labels.** Dex-Net 2.0 (2017) trained on 6.7 million synthetic depth images with grasp robustness computed from mechanics. It reported 93% on eight known adversarial objects. Depth has a smaller appearance gap than color.
- **Domain randomization.** Tobin and colleagues (2017) randomized textures, lights and cameras until reality looked like another sample. Localization reached 1.5 cm from simulated color images alone.
- **Pose estimation.** PoseCNN (2017) introduced YCB-Video, with 133,827 real frames, and still refined with ICP when depth was available. DOPE (2018), trained only on synthetic images, beat it on four of five objects and treated 2 cm as the largest error its gripper could absorb.
- **Contact.** OpenAI (2018) randomized friction and appearance together and transferred in-hand reorientation to a Shadow Hand.

### What failed

- **One network per task.** Changing the gripper, camera or bin meant new data.
- **Closed label sets.** Detectors knew their training classes; a robot in a home meets objects outside them.
- **Benchmark drift.** Accuracy on Cornell rectangles rose toward saturation, while real clutter stayed hard. Zeng's group measured about 80% for Dex-Net grasps on its own data, against more than 90% in the original reports, and blamed heavier, more varied objects and noisier commodity depth.
- **Confident errors.** Softmax scores were used as success probabilities without calibration, so a robot repeated the same failed grasp. Zeng's system needed an explicit rule against retrying.

### What survives

Class-agnostic instance segmentation remains a common front end for bin picking; Danielczuk and colleagues (2018) showed that Mask R-CNN can learn it from rendered depth alone. Per-pixel or per-point grasp scoring is still the default for parallel jaws and suction. Randomization is standard in simulation training. The spatial softmax remains a common pooling layer in small imitation policies. The largest inheritance is economic: this period established that pretraining comes from the internet, geometry from simulation, and only the last correction from the robot. The next step, adding language, is covered in [Multimodal and Foundation Models](05_multimodal_and_foundation_models.md).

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

The history can be organized as successive factorizations of the same latent
state-estimation problem. Geometric systems specify an observation model
$`p(o_t\mid x_t)`$ and transition model $`p(x_t\mid x_{t-1},a_{t-1})`$;
discriminative systems estimate task variables directly; foundation models
learn broad priors before robot adaptation. These are not mutually exclusive.
Modern systems still solve coordinate transforms, correspondence, filtering,
and constrained optimization even when those operations are embedded in a
neural network.

For **Deep Robot Perception**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for deep robot perception, and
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
| Shakey | 1969 | mobile robot | Linked perception, symbolic planning, and action |
| SIFT | 1999 | feature method | Enabled robust correspondence and localization |
| KinectFusion | 2011 | RGB-D mapping | Made dense online reconstruction practical |
| AlexNet | 2012 | deep vision | Accelerated learned perception |
| RT-1 | 2022 | robot transformer | Demonstrated broad multi-task policy scaling |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| KITTI | autonomous driving perception | relative pose error, AP | Standardized real mobile perception |
| NYU Depth V2 | indoor RGB-D | depth error, mIoU | Supported indoor geometry and semantics |
| ImageNet | visual pretraining | top-1 | Supplied transferable visual features, though not embodied supervision |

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

- [Girshick et al., Rich Feature Hierarchies for Accurate Object Detection and Semantic Segmentation (R-CNN), CVPR 2014](https://arxiv.org/abs/1311.2524)
- [Lenz, Lee and Saxena, Deep Learning for Detecting Robotic Grasps, 2013](https://arxiv.org/abs/1301.3592)
- [Redmon and Angelova, Real-Time Grasp Detection Using Convolutional Neural Networks, ICRA 2015](https://arxiv.org/abs/1412.3128)
- [Levine et al., End-to-End Training of Deep Visuomotor Policies, 2015](https://arxiv.org/abs/1504.00702)
- [Levine et al., Learning Hand-Eye Coordination for Robotic Grasping with Deep Learning and Large-Scale Data Collection, 2016](https://arxiv.org/abs/1603.02199)
- [Tobin et al., Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World, 2017](https://arxiv.org/abs/1703.06907)
- [Mahler et al., Dex-Net 2.0, RSS 2017](https://arxiv.org/abs/1703.09312)
- [Zeng et al., Robotic Pick-and-Place of Novel Objects in Clutter with Multi-Affordance Grasping and Cross-Domain Image Matching, 2017](https://arxiv.org/abs/1710.01330)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
