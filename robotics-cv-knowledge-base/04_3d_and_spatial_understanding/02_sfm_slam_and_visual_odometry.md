# SfM SLAM and Visual Odometry

> **Last Updated:** 2026-12-29  
> **Level:** Advanced  
> **Why It Matters for Robotics:** Robots act in metric 3D worlds that persist and change over time; 2D recognition must therefore be lifted into spatial, temporal, and uncertainty-aware representations. SfM SLAM and Visual Odometry must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Point Clouds Voxels Meshes](01_point_clouds_voxels_meshes.md), [Neural Scene Representations](03_neural_scene_representations.md), [Knowledge Base Index](../INDEX.md)

## Overview

Spatial representations encode different invariants. Point clouds preserve measurements but lack surfaces; voxels simplify collision and occupancy queries but scale cubically; meshes encode surfaces but are costly to update; implicit fields are continuous but expensive or opaque; Gaussian splats render quickly but need additional structure for physics. Robotics requires online updates, frame consistency, free-space reasoning, object permanence, and query interfaces for reachability, support, containment, and future occupancy.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

Visual odometry estimates local motion; SLAM couples motion with a reusable map and loop closure. Feature-based systems are efficient and interpretable, direct methods exploit photometric information, and learned systems can improve priors or robustness. Dynamic objects violate static-world assumptions, while lighting change, repetitive texture, rolling shutter, and calibration drift produce catastrophic but sometimes silent failures.

## Topic Notes

### Three problems that share one geometry

- **Structure from motion (SfM)** takes an unordered image set and solves offline for cameras and points with global bundle adjustment.
- **Visual odometry (VO)** estimates motion from a recent window of frames. Its error grows without bound along the path.
- **SLAM** adds a persistent map, relocalization and loop closure, so error stays bounded in places the robot revisits.

### Front end and back end

The front end turns images into constraints: tracked features, photometric residuals, or learned matches. The back end finds the most probable states given all constraints, usually as a factor graph over poses, landmarks, velocities and IMU biases:

```math
X^{*}=\arg\min_{X}\sum_{k}\rho\!\left(r_k(X_k)^\top \Sigma_k^{-1} r_k(X_k)\right)
```

The robust kernel $`\rho`$ limits the damage from wrong matches. To keep cost constant, a sliding-window estimator marginalizes old states $`m`$ into a prior on the kept states $`b`$ through the Schur complement:

```math
\Lambda_{\text{prior}}=\Lambda_{bb}-\Lambda_{bm}\Lambda_{mm}^{-1}\Lambda_{mb}
```

This freezes the linearization point of the removed states and couples the remaining ones. Repeated relinearization elsewhere then makes the filter overconfident, which is why estimators use first-estimate Jacobians or keep keyframes for re-optimization.

Front ends fall into three families:

- **Feature-based** (ORB-SLAM3) minimizes reprojection error on matched corners. The same descriptors serve relocalization and wide baselines. It fails on blank walls and motion blur.
- **Direct** (DSO) minimizes photometric error on high-gradient pixels. It uses weak texture better, and it needs small motion, photometric calibration and preferably a global shutter.
- **Learned** (DROID-SLAM, DPVO) predicts flow or patch updates and feeds them to a differentiable bundle adjustment layer. It loses track far less often and needs a GPU.

### Scale and inertial sensing

A single moving camera recovers translation only up to scale, and that scale drifts. Stereo baseline, depth, wheel odometry or an IMU fixes it. Visual-inertial odometry (VIO) also makes roll and pitch observable, while global position and yaw remain free. Scale from an IMU requires changing acceleration: a wheeled robot at constant velocity is a degenerate case, and starting a monocular VIO while standing still is the classic initialization failure. Preintegration compresses the IMU samples between two keyframes into one factor.

### Loop closure

Retrieve candidate places by image descriptor, verify them geometrically, add a relative-pose factor, optimize the pose graph, then optionally rerun bundle adjustment. One false loop in a building with repeated corridors can bend the whole map, so prefer missed loops to false ones and use robust or switchable loop factors. Mapping layers must be told when old poses move.

### Published accuracy

Mean absolute trajectory error (ATE) on the 11 EuRoC drone sequences:

| System | Input | Mean ATE | Remark |
|---|---|---|---|
| DSO | Monocular | 0.601 m | No loop closure; one sequence alone is 3.81 m |
| ORB-SLAM3 | Monocular | 0.041 m | Average excludes V203, which it fails |
| VINS-Mono | Monocular + IMU | 0.110 m | Run by the ORB-SLAM3 authors |
| ORB-SLAM3 | Stereo + IMU | 0.035 m | Completes all 11 |
| DROID-SLAM | Monocular | 0.022 m | 20 frames/s on two RTX 3090 GPUs |
| MASt3R-SLAM | Monocular | 0.041 m calibrated, 0.164 m uncalibrated | One RTX 4090 |

Monocular results are aligned with a similarity transform that removes scale error, so they flatter the method compared with stereo or inertial rows. EuRoC rooms are also small. On the 0.9–2.7 km outdoor TUM-VI sequences, stereo-inertial ORB-SLAM3 ends 5 to 55 m off. For LiDAR, drift of 0.5% of distance on KITTI is typical of good odometry. DSO's average shows why failure counts belong next to means.

### What feed-forward geometry changes

DUSt3R-style networks predict point maps that work across wide baselines and unknown cameras, where feature matching collapses. Limits are concrete. VGGT's backbone takes 3.1 s and 21 GB for 100 frames on an H100, and 40.6 GB for 200. VGGT-SLAM showed that uncalibrated submaps can differ by a 15-degree-of-freedom projective transform, so aligning them with rotation, translation and scale is insufficient. The current best use is as a matcher, initializer and relocalizer inside an optimizing SLAM system.

### What to run on a robot today

- **Jetson with stereo cameras:** cuVSLAM, one to several stereo pairs plus IMU. Switch the depth camera's infrared projector off on the frames used for tracking, because its dots move with the robot.
- **Vendor-neutral open source:** OpenVINS (an MSCKF filter) for light odometry, ORB-SLAM3 when map reuse matters (GPLv3 license), OKVIS2-X when you also want dense submaps, LiDAR or GNSS.
- **LiDAR:** FAST-LIO2 with an IMU, KISS-ICP without one, plus a pose graph for loops.
- **Multi-session RGB-D or LiDAR in ROS:** RTAB-Map.
- **Offline:** COLMAP, which has included the GLOMAP global pipeline since version 4.0 (March 2026).

Fuse wheel or leg odometry, log tracked-feature counts and innovation size, and stop the robot when they leave their normal range. Uncertainty handling is covered in [state estimation](../02_robot_perception_foundations/05_state_estimation_and_uncertainty.md).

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

A spatial model estimates a scene field or structured state $`S_t`$ from posed
observations. It should answer at least four query classes: occupancy
$`p(\mathrm{occ}(q))`$, semantics $`p(c\mid q)`$, geometry such as signed
distance $`d(q)`$, and dynamics $`p(S_{t+1}\mid S_t,a_t)`$. Rendering quality is
not sufficient: planning needs conservative free space, consistent frames, and
bounded update latency. The representation must distinguish unobserved space
from observed free space, a distinction that image synthesis metrics often
erase.

For **SfM SLAM and Visual Odometry**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for SfM SLAM and visual odometry, and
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

**Learned reconstruction priors entered SLAM directly**

- **MASt3R-SLAM** (CVPR 2025): real-time monocular dense SLAM at about 15 FPS on top of the MASt3R prior. It assumes no parametric camera model, and adds loop closure and global optimization.
- **CUT3R** (CVPR 2025): maintains a persistent recurrent state that outputs online metric point maps for static and dynamic scenes.
- **VGGT** and **π³** provide camera estimates in a single feed-forward pass that can initialize or replace classical structure-from-motion for short sequences.
- **2026 streaming variants** target long sequences with bounded memory. Several are now peer reviewed: IncVGGT (ICLR 2026), OVGGT (ECCV 2026), Anchor3R (CoRL 2026) and HIST3R (NeurIPS 2026).

**Open questions for robotics**

Long-horizon drift, relocalization and map maintenance under scene change still favor systems with explicit optimization back ends. Benchmarks should report both accuracy and failure frequency over long trajectories.

**Update: later 2025 and 2026**

- **[MetricTrail](https://arxiv.org/abs/2611.07555)** (NVIDIA, November 2026) feeds single-image metric depth into a sparse odometry back end. It reports the lowest average error on KITTI, Oxford Spires and VBR at 12.7 FPS and 3.2 GB of memory.
- **[LingBot-Map 2.0](https://arxiv.org/abs/2611.36099)** (November 2026) reprocesses keyframes inside the network. Its authors report better accuracy than systems with loop closure on most benchmarks.

**Sources:** [MASt3R-SLAM](https://arxiv.org/abs/2412.12392) · [CUT3R](https://arxiv.org/abs/2501.12387) · [VGGT](https://arxiv.org/abs/2503.11651) · [pi^3](https://arxiv.org/abs/2507.13347) · [Anchor3R](https://arxiv.org/abs/2606.05035) · [HIST3R](https://arxiv.org/abs/2611.12011)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| TSDF fusion | 1996 | 3D representation | Integrates noisy depth into surfaces |
| ORB-SLAM3 | 2021 | SLAM | Metric localization baseline |
| NeRF | 2020 | neural rendering | Popularized continuous scene fields |
| 3D Gaussian Splatting | 2023 | scene representation | Enabled high-quality real-time rendering |
| ConceptFusion | 2023 | open-set mapping | Fused language-aligned features into 3D maps |
| VGGT | 2025 | feed-forward 3D | Infers cameras, depth, and point maps from many views in one pass |
| D4RT | 2025 | feed-forward 4D | Queries dynamic geometry and motion for any point at any time |
| DROID-SLAM | 2021 | learned SLAM | Dense recurrent bundle adjustment |
| iMAP | 2021 | neural SLAM | Online implicit scene mapping |
| MASt3R-SLAM | 2025 | learned SLAM | Real-time dense monocular SLAM on a two-view 3D reconstruction prior |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| ScanNet | indoor 3D understanding | mIoU, AP | Real reconstructed indoor scenes |
| Replica | photorealistic indoor simulation | rendering and navigation metrics | Supports controlled embodied evaluation |
| Dynamic Replica | stereo depth in dynamic scenes | disparity error, TEPE | Targets temporally consistent geometry |
| TartanAir | visual odometry | ATE | Diverse difficult synthetic trajectories |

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

- [ORB-SLAM3, IEEE T-RO 2021](https://arxiv.org/abs/2007.11898)
- [DROID-SLAM, NeurIPS 2021](https://arxiv.org/abs/2108.10869)
- [On-Manifold Preintegration for Real-Time Visual-Inertial Odometry, IEEE T-RO 2016](https://arxiv.org/abs/1512.02363)
- [MASt3R-SLAM, CVPR 2025](https://arxiv.org/abs/2412.12392)
- [VGGT-SLAM: Dense RGB SLAM Optimized on the SL(4) Manifold, NeurIPS 2025](https://arxiv.org/abs/2505.12549)
- [cuVSLAM: CUDA accelerated visual odometry and mapping, arXiv 2025](https://arxiv.org/abs/2506.04359)
- [FAST-LIO2: Fast Direct LiDAR-inertial Odometry, IEEE T-RO 2022](https://arxiv.org/abs/2107.06829)
- [COLMAP documentation and changelog](https://colmap.github.io/changelog.html)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
