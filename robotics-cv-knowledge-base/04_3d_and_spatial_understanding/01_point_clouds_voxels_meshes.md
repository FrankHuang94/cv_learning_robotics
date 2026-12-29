# Point Clouds Voxels Meshes

> **Last Updated:** 2026-12-29  
> **Level:** Advanced  
> **Why It Matters for Robotics:** Robots act in metric 3D worlds that persist and change over time; 2D recognition must therefore be lifted into spatial, temporal, and uncertainty-aware representations. Point Clouds Voxels Meshes must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Overview](00_overview.md), [SfM SLAM and Visual Odometry](02_sfm_slam_and_visual_odometry.md), [Knowledge Base Index](../INDEX.md)

## Overview

Spatial representations encode different invariants. Point clouds preserve measurements but lack surfaces; voxels simplify collision and occupancy queries but scale cubically; meshes encode surfaces but are costly to update; implicit fields are continuous but expensive or opaque; Gaussian splats render quickly but need additional structure for physics. Robotics requires online updates, frame consistency, free-space reasoning, object permanence, and query interfaces for reachability, support, containment, and future occupancy.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### What each format costs

- **Point cloud.** A 640 × 480 depth frame is 307,200 points, or 3.7 MB as three 32-bit floats per point and about 110 MB/s at 30 Hz. A 64-beam LiDAR with 1,024 columns at 10 Hz produces 655,360 points/s.
- **Dense voxels.** A 10 × 10 × 3 m room is 2.4 million voxels at 5 cm and 300 million at 1 cm. At 8 bytes per voxel (distance and weight) that is 19 MB and 2.4 GB.
- **Mesh.** A closed triangle mesh has about two faces per vertex, so 100,000 vertices need roughly 3.6 MB for positions and indices. Storage is small; changing the topology when the scene changes is the expensive part.

### Spatial index: KD-tree, voxel hash or octree

| Structure | Lookup | Good at | Weak at |
|---|---|---|---|
| KD-tree | Logarithmic, exact nearest neighbor | Registration and normals on uneven density | Rebuilding as points stream in |
| Voxel hash | Constant on average | Streaming fusion, GPU blocks, large scenes | One fixed resolution; collisions and block overhead |
| Octree (OctoMap) | Proportional to tree depth | Large free regions, multi-resolution queries, explicit free space | Slower insertion, poor GPU fit |

Published numbers show the trade. OctoMap stores a 44 × 18 × 3 m corridor at 5 cm in 42 MB against 79 MB for a dense grid, and a 292 × 167 × 28 m campus at 20 cm in 130 MB against 649 MB. With a 16-level tree, 1 cm voxels span 655 m. The ikd-Tree used by FAST-LIO2 inserts, deletes and rebalances incrementally, and used 4% of the running time of a static KD-tree in its authors' tests. Hashing in the style of Nießner et al. allocates blocks only near observed surfaces; nvblox uses 8 × 8 × 8 voxel blocks on the GPU.

### Normals

Take the 10–30 nearest neighbors of a point, or those within a radius, and compute their covariance. The eigenvector with the smallest eigenvalue is the normal, and the ratio of that eigenvalue to the sum of all three measures local curvature. The sign is arbitrary, so flip each normal toward the sensor. A small radius amplifies depth noise, while a large one rounds the edges a gripper needs. Remove flying pixels at depth discontinuities first, since they create false slanted surfaces between foreground and background.

### Registration

ICP alternates between matching points and solving for the transform $`T`$. Point-to-plane ICP minimizes the error along the target normal $`n_i`$:

```math
E_{\text{plane}}(T)=\sum_i \left(n_i^\top (T p_i - q_i)\right)^2
```

Generalized ICP (RSS 2009) gives both sides a local covariance $`C_i`$, which makes it a plane-to-plane method:

```math
E_{\text{GICP}}(T)=\sum_i d_i^\top \left(C_i^{q}+R\,C_i^{p}R^\top\right)^{-1} d_i,\qquad d_i=q_i-T p_i
```

- **Point-to-point** needs no normals. KISS-ICP adds a motion model, an adaptive match threshold and a robust kernel, and reports 0.50% translational drift on KITTI sequences 00–10. It runs at about 38 Hz with motion compensation and uses one parameter set across sensors.
- **Point-to-plane and GICP** converge in fewer iterations on structured scenes. The small_gicp library is a good parallel implementation.
- **Global registration** is required when the initial guess is poor. Match FPFH or learned descriptors, solve robustly, then refine with ICP. TEASER++ tolerates more than 99% outlier correspondences and runs in milliseconds.
- **Degeneracy** is the main failure. In a tunnel or along a flat wall, one direction of $`T`$ is unconstrained and ICP slides without a large residual. Check the smallest eigenvalues of the normal matrix and let the IMU or wheel odometry hold that direction.

### Learned backbones

PointNet++ (2017) samples centers, groups neighbors in balls and applies a shared MLP with max pooling. Sparse convolution networks such as MinkowskiNet convolve only over occupied voxels. Point Transformer V3 (CVPR 2024) replaces neighbor search with space-filling-curve ordering, so attention covers 1,024 points per patch.

| Backbone | ScanNet validation mIoU | nuScenes inference time | Memory |
|---|---|---|---|
| MinkUNet | 72.2 | 48 ms | 1.7 GB |
| Point Transformer V2 | 75.4 | 146 ms | 12.3 GB |
| Point Transformer V3 | 77.5 | 44 ms | 1.2 GB |

These are the PTv3 authors' measurements. LitePT (CVPR 2026) reports matching or better accuracy on a range of tasks with 3.6 times fewer parameters and twice the speed.

Segmentation rankings do not transfer to policy learning. In 3D Diffusion Policy's encoder ablation, a small MLP with max pooling averaged 78.3% success, while PointNet++, PointNeXt and Point Transformer trained from scratch stayed below 3%. The authors traced most of PointNet's own deficit to its T-Net and batch normalization layers.

### Meshing

- **Marching cubes** looks at the signs at the eight corners of each cell (256 cases, 15 up to symmetry) and interpolates the zero crossing. It needs a signed field and cannot represent structure thinner than about two voxels.
- **Poisson reconstruction** solves for an indicator function whose gradient matches the oriented normals. It resists noise and produces closed surfaces, so trim regions with low sample density or the robot will plan around invented geometry.

**Defaults:** voxel-hashed TSDF with marching cubes online; screened Poisson for clean offline object scans; voxel downsampling before any registration. Glass, polished metal and thin cables fail in every format because the depth sensor never measured them; see [depth, stereo and RGB-D](../02_robot_perception_foundations/03_depth_stereo_rgbd.md).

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

For **Point Clouds Voxels Meshes**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for point clouds voxels meshes, and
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
| TSDF fusion | 1996 | 3D representation | Integrates noisy depth into surfaces |
| ORB-SLAM3 | 2021 | SLAM | Metric localization baseline |
| NeRF | 2020 | neural rendering | Popularized continuous scene fields |
| 3D Gaussian Splatting | 2023 | scene representation | Enabled high-quality real-time rendering |
| ConceptFusion | 2023 | open-set mapping | Fused language-aligned features into 3D maps |
| VGGT | 2025 | feed-forward 3D | Infers cameras, depth, and point maps from many views in one pass |
| D4RT | 2025 | feed-forward 4D | Queries dynamic geometry and motion for any point at any time |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| ScanNet | indoor 3D understanding | mIoU, AP | Real reconstructed indoor scenes |
| Replica | photorealistic indoor simulation | rendering and navigation metrics | Supports controlled embodied evaluation |
| Dynamic Replica | stereo depth in dynamic scenes | disparity error, TEPE | Targets temporally consistent geometry |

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

- [Generalized-ICP, RSS 2009](https://www.roboticsproceedings.org/rss05/p21.html)
- [KISS-ICP: In Defense of Point-to-Point ICP, RA-L 2023](https://arxiv.org/abs/2209.15397)
- [TEASER: Fast and Certifiable Point Cloud Registration, IEEE T-RO 2020](https://arxiv.org/abs/2001.07715)
- [Real-time 3D Reconstruction at Scale using Voxel Hashing, ACM TOG 2013](https://niessnerlab.org/projects/niessner2013hashing.html)
- [ikd-Tree: An Incremental K-D Tree for Robotic Applications, arXiv 2021](https://arxiv.org/abs/2102.10808)
- [Point Transformer V3, CVPR 2024](https://arxiv.org/abs/2312.10035)
- [LitePT: Lighter Yet Stronger Point Transformer, CVPR 2026](https://arxiv.org/abs/2512.13689)
- [Poisson Surface Reconstruction, SGP 2006](https://hhoppe.com/proj/poissonrecon/)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
