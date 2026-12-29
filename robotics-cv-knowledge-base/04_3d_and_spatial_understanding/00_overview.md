# Overview

> **Last Updated:** 2026-12-29  
> **Level:** Advanced  
> **Why It Matters for Robotics:** Robots act in metric 3D worlds that persist and change over time; 2D recognition must therefore be lifted into spatial, temporal, and uncertainty-aware representations. Overview must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Point Clouds Voxels Meshes](01_point_clouds_voxels_meshes.md), [Knowledge Base Index](../INDEX.md)

## Overview

Spatial representations encode different invariants. Point clouds preserve measurements but lack surfaces; voxels simplify collision and occupancy queries but scale cubically; meshes encode surfaces but are costly to update; implicit fields are continuous but expensive or opaque; Gaussian splats render quickly but need additional structure for physics. Robotics requires online updates, frame consistency, free-space reasoning, object permanence, and query interfaces for reachability, support, containment, and future occupancy.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Choose the representation from the query

Start from the question the planner, controller or policy asks, then check that the answer refreshes as fast as the scene changes. The figures below come from different papers and hardware, so read them as orders of magnitude.

| Query | Representation | Cost (one published figure) | Update rate |
|---|---|---|---|
| Where am I? | Sparse landmarks or LiDAR submap, plus pose graph | cuVSLAM stereo tracking: 1.8 ms per frame on a Jetson AGX Orin (company-reported) | Camera or LiDAR rate |
| How far is the nearest surface, and in which direction? | TSDF fused into an ESDF on a voxel hash | nvblox: about 3 ns per batched distance query on a Jetson Xavier AGX | Depth-camera rate on a GPU |
| Is this volume free, occupied or unseen? | Log-odds octree (OctoMap) | 130 MB for a 292 × 167 × 28 m campus at 20 cm | About 10 Hz onboard a humanoid |
| Where can a foot or wheel go? | 2.5D elevation map | 6.9 ms per 43,000-point scan, 10 × 10 m at 4 cm, Jetson Xavier | 16–50 Hz |
| Which surface am I about to touch? | Segmented point cloud, or object mesh with a tracked pose | FoundationPose tracking: about 32 Hz | Camera rate |
| What would a camera see from there? | 3D Gaussians or NeRF | 734 MB and 42 min of fitting per Mip-NeRF 360 scene | Offline, or a few frames per second in Gaussian SLAM |
| Where is the thing the instruction names? | Object list or feature field | F3RM: 100 s of scanning plus 90 s of fitting | On keyframes |
| What will be where in a second? | Point tracks, scene flow, forecast occupancy | ZeroFlow: 29 ms per LiDAR scan pair on a V100 | 10–30 Hz |

The other notes in this section cover each row: [point clouds, voxels and meshes](../04_3d_and_spatial_understanding/01_point_clouds_voxels_meshes.md), [SLAM](../04_3d_and_spatial_understanding/02_sfm_slam_and_visual_odometry.md), [neural fields](../04_3d_and_spatial_understanding/03_neural_scene_representations.md), [Gaussian splatting](../04_3d_and_spatial_understanding/04_3d_gaussian_splatting_for_robotics.md), [4D scenes](../04_3d_and_spatial_understanding/05_dynamic_4d_scene_understanding.md) and [occupancy](../04_3d_and_spatial_understanding/06_occupancy_and_world_representation.md). Object lists and scene graphs are in [semantic mapping](../03_core_robotics_cv_problems/06_semantic_mapping_for_navigation.md).

### How representations convert into each other

| From | To | Method | Lost or assumed |
|---|---|---|---|
| Posed depth | Point cloud | Back-projection | Free-space rays, unless the sensor origin is stored |
| Posed depth | Occupancy or TSDF | Ray casting, weighted averaging | Detail below the voxel size |
| TSDF | ESDF | Distance propagation from the surface voxels | Inherits every TSDF gap |
| TSDF or neural SDF | Mesh | Marching cubes on a grid | The record of which space was unseen |
| Oriented points | Mesh | Poisson reconstruction | Invents surface across holes |
| Gaussians | Mesh | Render depth, fuse a TSDF, marching cubes | Semi-transparent and view-dependent effects |
| Images | Point map | Feed-forward network | Metric scale, unless the model or another sensor supplies it |

Most of these steps discard information that cannot be recovered. A mesh does not record which regions were never observed, and a point cloud without sensor origins cannot be turned back into free space. Store the posed depth keyframes as the source of truth. When a loop closure moves old poses, the derived layers have to be re-fused from those keyframes or corrected submap by submap.

### A reasonable default stack

For a mobile manipulator with one or more depth cameras and an onboard GPU:

- **State:** visual-inertial or LiDAR-inertial odometry, with loop closure in a separate thread. Everything below consumes its poses.
- **Collision layer:** TSDF and ESDF at 2–5 cm for the workspace, with people and other movers held in a separate decaying occupancy layer.
- **Object layer:** segmented instances with a mesh, pose, timestamp and feature vector. This is what language and task planning query.
- **Contact layer:** the live, unfused depth or wrist view, because map error after fusion is often larger than a grasp tolerance.
- **Offline layer:** splats or meshes reconstructed from logs for simulation and review.

Keep the layers in one frame tree and timestamp each of them. Many failures blamed on the map are pose or time offsets between layers.

### What is settled and what is contested

- **Settled:** collision checking uses distance or occupancy, and photorealistic rendering uses splats. Research planners that run directly on splats exist, but the common practice is a separate geometry layer.
- **Contested: whether manipulation policies need explicit 3D input.** Most vision-language-action models consume only RGB. In the other direction, 3D Diffusion Policy reported a 24.2% relative improvement over its baselines across 72 simulated tasks using sparse point clouds and as few as 10 demonstrations. That evidence comes from small datasets, and whether the gain survives at the data scale of the largest policies is open.
- **Contested: whether feed-forward point maps replace explicit mapping.** They remove calibration and feature matching. They do not yet give calibrated uncertainty, an explicit unknown state, or cheap correction after a loop closure, so current systems pair them with an optimizer.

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

For **Overview**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for overview, and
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

**Feed-forward geometry became the dominant trend in 3D vision for robotics.**

Single networks now infer cameras, depth, point maps and tracks from one to hundreds of images in seconds:

- **VGGT:** CVPR 2025 Best Paper.
- **CUT3R:** a recurrent model with a persistent state.
- **π³:** permutation-equivariant, so results do not depend on input order.
- **MapAnything.**
- **Depth Anything 3.**
- **VGGT-Ω** (CVPR 2026).

**From static to dynamic scenes.** D4RT (CVPR 2026 Best Paper) extends this to dynamic 4D reconstruction with a query decoder that answers for any point at any time.

**What robots gain, and what remains open**

- These models give robots fast spatial front ends without per-scene optimization.
- Metric scale, uncertainty, and online updating after robot interaction remain open.

**Sources:** [VGGT](https://arxiv.org/abs/2503.11651) · [CUT3R](https://arxiv.org/abs/2501.12387) · [pi^3](https://arxiv.org/abs/2507.13347) · [MapAnything](https://arxiv.org/abs/2509.13414) · [Depth Anything 3](https://arxiv.org/abs/2511.10647) · [VGGT-Omega](https://arxiv.org/abs/2605.15195) · [D4RT](https://arxiv.org/abs/2512.08924) · [CVPR 2026 Best Papers](https://cvpr.thecvf.com/Conferences/2026/News/Best_Papers)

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

- [Past, Present, and Future of SLAM, IEEE T-RO 2016](https://arxiv.org/abs/1606.05830)
- [nvblox: GPU-Accelerated Incremental Signed Distance Field Mapping, ICRA 2024](https://arxiv.org/abs/2311.00626)
- [Neural Fields in Robotics: A Survey, arXiv 2024](https://arxiv.org/abs/2410.20220)
- [How NeRFs and 3D Gaussian Splatting are Reshaping SLAM: a Survey, arXiv 2024](https://arxiv.org/abs/2402.13255)
- [3D Diffusion Policy, RSS 2024](https://arxiv.org/abs/2403.03954)
- [VGGT: Visual Geometry Grounded Transformer, CVPR 2025](https://arxiv.org/abs/2503.11651)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
