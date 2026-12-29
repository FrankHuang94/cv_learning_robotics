# RGB-D and 3D Perception

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** The history matters because today's foundation policies inherit unresolved assumptions from calibration, stereo, SLAM, recognition, and behavior cloning.  
> **Related Sections:** [Learning Based Robot Vision](02_learning_based_robot_vision.md), [Deep Robot Perception](04_deep_robot_perception.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot vision evolved through overlapping regimes rather than clean replacement: engineered geometry and control; probabilistic state estimation; RGB-D reconstruction; deep discriminative perception; self-supervised representation learning; and multimodal policies. Classical methods remain inside modern systems as coordinate transforms, optimization, tracking, collision checks, and safety monitors. The decisive shift is from estimating a static world for a downstream planner toward learning representations jointly with language and action.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Before cheap depth

Three-dimensional perception had good algorithms and expensive sensors. ICP (Besl and McKay, 1992) aligned two point sets by alternating nearest-neighbor matching with a rigid fit. Curless and Levoy (1996) averaged range scans into a volumetric signed distance function. Spin images (Johnson and Hebert, 1999) and FPFH (Rusu and colleagues, 2009) described local surface shape so that a model could be found without an initial guess. Robots fed these methods from laser scanners, often a planar lidar on a slow tilting mount.

### What Kinect measured, and where it failed

Kinect went on sale on November 4, 2010 as a game controller. It projects a fixed infrared speckle pattern, correlates the camera image with a stored reference image, and triangulates. With focal length $`f`$ in pixels, baseline $`b`$ and disparity $`d`$,

```math
Z=\frac{fb}{d},\qquad \sigma_Z\approx\frac{Z^{2}}{fb}\,\sigma_d .
```

Depth noise therefore grows with the square of range. Khoshelham and Elberink (2012) measured a random error from a few millimeters at 0.5 m to about 4 cm at 5 m, and a spacing between depth levels of about 7 cm at 5 m. A 640 by 480 depth image arrived at 30 Hz.

The failures follow from the measurement principle.

- **Sunlight** washes out the speckle, so in practice the sensor is for indoor use.
- **Glossy, dark and transparent surfaces** reflect the pattern away, absorb it or pass it through. The result is a hole or, for glass, the depth of whatever stands behind.
- **Shadows at depth edges.** The projector and camera see different sides of an object, which leaves a band of missing depth exactly where a gripper wants to place a finger.
- **Thin objects** smaller than the correlation window disappear.

The second-generation Kinect (November 2013) switched to time of flight. That removed the correlation window and introduced other errors, such as flying pixels at edges and multipath bias in corners.

### KinectFusion

KinectFusion (Newcombe and colleagues, ISMAR 2011) combined two older ideas on a GPU. It tracks each frame by ICP against the fused model instead of the previous frame, which removes most frame-to-frame drift, and it fuses depth into a truncated signed distance function. Each voxel $`p`$ keeps a value and a weight:

```math
F_k(p)=\frac{W_{k-1}(p)\,F_{k-1}(p)+w_k(p)\,f_k(p)}{W_{k-1}(p)+w_k(p)},\qquad W_k(p)=W_{k-1}(p)+w_k(p).
```

Here $`f_k(p)`$ is the signed distance from the voxel to the surface seen in frame $`k`$, cut off at a truncation band. Averaging many noisy frames yields a surface smoother than any single one. A $`512^3`$ update took about 2 ms. At 16 bits each for value and weight, that volume needs 512 MiB, and spread over a 3 m room each voxel is about 6 mm wide.

The limits set the next five years of work.

| Limit of KinectFusion | Response |
|---|---|
| Memory grows with the cube of room size | Voxel hashing (Niessner and colleagues, 2013) stores blocks near surfaces only |
| Drift, with no loop closure | ElasticFusion (2015) deforms a surfel map; BundleFusion (2016) re-integrates frames after global pose optimization |
| Static scenes only | DynamicFusion (2015) estimates a warp field for non-rigid motion |
| Tracking is unconstrained when facing one flat wall | Add color, features or inertial measurements to the tracker |

### Depth in manipulation

The tabletop recipe of 2011 to 2015 was: fit the table plane with RANSAC, remove it, cluster the remaining points, match a model, refine with ICP, then plan a grasp. The Point Cloud Library (2011) packaged these steps. LINEMOD (2011) handled textureless objects, on which SIFT finds few keypoints, by matching templates of image gradients and surface normals.

The first Amazon Picking Challenge (2015) shows how standard this became: 22 of 26 teams used 3D sensing, and 20 of those used structured light or time of flight. It also exposed the weaknesses. Packages with reflective covers defeated many depth sensors, and one team taped an umbrella to its robot to block the overhead light.

PointNet (posted December 2016) then made point clouds a native network input. It applies one shared network to each point and combines the results with a maximum, so point order does not matter. 6-DOF GraspNet (2019) and Contact-GraspNet (2021) used such backbones to propose full 6-DoF grasps from a partial cloud, ending the reliance on object models.

### What failed

Depth alone did not solve semantics: a point cloud cluster has no name, and touching objects merge. Methods tuned to one sensor degraded on the next, because noise statistics differ between cameras. Mapping benchmarks reward global alignment, while a grasp needs an accurate local surface, so progress on one did not carry to the other.

### What survives

- **Signed distance fields as collision worlds.** nvblox builds them incrementally on the GPU for path planning, and planners such as cuRobo query distances and gradients.
- **Render or match, then refine.** ICP remains the last step in many industrial cells. FoundationPose (2023) keeps the loop and learns the comparison.
- **Learned repair of depth.** ClearGrasp (2019) estimates the geometry of transparent objects from color plus broken depth.
- **Active stereo with learned matching.** FoundationStereo (CVPR 2025) trains on one million synthetic stereo pairs and replaces the correlation step.

Contested today is whether policies need depth at all. Many large vision-language-action models take only color images, while voxel and point-based policies report better data efficiency on precise tasks. A fair test fixes the number of demonstrations and moves the camera, since viewpoint change is where explicit 3D should help. For sensor choice see [Depth Stereo RGB-D](../02_robot_perception_foundations/03_depth_stereo_rgbd.md).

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

For **RGB-D and 3D Perception**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for RGB-D and 3D perception, and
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

- [Newcombe et al., KinectFusion: Real-Time Dense Surface Mapping and Tracking, ISMAR 2011](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/ismar2011.pdf)
- [Khoshelham and Elberink, Accuracy and Resolution of Kinect Depth Data for Indoor Mapping Applications, Sensors 2012](https://www.mdpi.com/1424-8220/12/2/1437)
- [Whelan et al., ElasticFusion: Dense SLAM Without A Pose Graph, RSS 2015](https://www.roboticsproceedings.org/rss11/p01.html)
- [Dai et al., BundleFusion: Real-time Globally Consistent 3D Reconstruction using On-the-fly Surface Re-integration, 2016](https://arxiv.org/abs/1604.01093)
- [Qi et al., PointNet: Deep Learning on Point Sets for 3D Classification and Segmentation, CVPR 2017](https://arxiv.org/abs/1612.00593)
- [Sajjan et al., ClearGrasp: 3D Shape Estimation of Transparent Objects for Manipulation, 2019](https://arxiv.org/abs/1910.02550)
- [Millane et al., nvblox: GPU-Accelerated Incremental Signed Distance Field Mapping, ICRA 2024](https://arxiv.org/abs/2311.00626)
- [Wen et al., FoundationStereo: Zero-Shot Stereo Matching, CVPR 2025](https://arxiv.org/abs/2501.09898)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
