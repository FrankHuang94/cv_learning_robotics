# Occupancy and World Representation

> **Last Updated:** 2026-12-29  
> **Level:** Advanced  
> **Why It Matters for Robotics:** Robots act in metric 3D worlds that persist and change over time; 2D recognition must therefore be lifted into spatial, temporal, and uncertainty-aware representations. Occupancy and World Representation must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Dynamic 4D Scene Understanding](05_dynamic_4d_scene_understanding.md), [Spatial Reasoning Bottlenecks](07_spatial_reasoning_bottlenecks.md), [Knowledge Base Index](../INDEX.md)

## Overview

Spatial representations encode different invariants. Point clouds preserve measurements but lack surfaces; voxels simplify collision and occupancy queries but scale cubically; meshes encode surfaces but are costly to update; implicit fields are continuous but expensive or opaque; Gaussian splats render quickly but need additional structure for physics. Robotics requires online updates, frame consistency, free-space reasoning, object permanence, and query interfaces for reachability, support, containment, and future occupancy.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Occupancy grids and the log-odds update

Each cell $`m`$ holds the probability of being occupied, stored as log-odds $`L`$ so that Bayesian fusion becomes addition. With a neutral prior of 0.5 and measurement $`z_t`$ taken from pose $`x_t`$:

```math
L_t(m)=\mathrm{clip}\!\left(L_{t-1}(m)+\log\frac{p(m\mid z_t,x_t)}{1-p(m\mid z_t,x_t)},\;l_{\min},\;l_{\max}\right)
```

Cells crossed by a ray receive a "miss" and the end cell a "hit". The OctoMap paper uses hit probability 0.7 (+0.85), miss probability 0.4 (−0.4), and clamps at −2 and 3.5. Those numbers set how fast the map forgets: a fully occupied cell needs 9 misses to fall back to even odds, while a fully free cell needs 3 hits to be believed occupied. Raise the miss weight or lower the clamp if people leave ghost trails.

The update assumes independent cells and a static world. Neighboring rays share errors in pose and calibration, so the stored probabilities are overconfident and should be treated as scores.

### Distance fields for planning

A truncated signed distance field (TSDF) averages measured distance $`d`$ with weight $`w`$:

```math
D\leftarrow\frac{W D+w\,d}{W+w},\qquad W\leftarrow W+w
```

It gives sub-voxel surfaces and nothing beyond the truncation band. The Euclidean signed distance field (ESDF) extends distance everywhere, so a planner can read clearance and its gradient in one lookup. Cover the robot with spheres and the collision test is ESDF value minus sphere radius. Voxblox builds the ESDF incrementally on one CPU core. nvblox runs on the GPU, on average 31 times faster at a similar 6 cm median error, and answers 0.3 to 0.8 billion queries per second on a Jetson Xavier AGX. That rate makes batch planners practical on a robot.

| Map | Answers | Treatment of unknown | Typical use |
|---|---|---|---|
| Log-odds grid or octree | Occupied or free, with confidence | Explicit | Exploration, safety layers |
| TSDF + ESDF | Surface, clearance, gradient | Zero-weight voxels; the planner must check | Arm and mobile planning |
| Elevation map | One height per cell | Empty cells, often inpainted | Legged and off-road robots |
| Learned semantic occupancy | Class of every voxel, including occluded ones | Predicted, unless masked | Camera-based driving |

### Unknown space

Treating unknown as free is fast and unsafe. Treating it as occupied is safe and often leaves the robot stuck. FASTER plans an optimistic trajectory through unknown space while always holding a backup trajectory inside known-free space, and flew at up to 7.8 m/s that way. UFOMap stores unknown explicitly and still needed about 38% of OctoMap's memory.

Practical rules:

- Clear the volume under the robot at startup, because its sensors cannot see it.
- For arms, mark the shadow behind a grasped object as unknown, and look before moving into it.
- Hold moving things in a separate layer. nvblox decays people and dynamic objects toward 0.5 once they leave view. Its documentation warns that objects slower than odometry drift are not detected as dynamic.
- Never let hole filling write "free".

### Semantic occupancy in driving

Networks predict a labeled voxel grid from surround cameras, covering odd-shaped obstacles that boxes miss. Occ3D-nuScenes uses 0.4 m voxels over ±40 m and labels each voxel occupied, free or unobserved. SurroundOcc builds dense labels from accumulated LiDAR plus Poisson reconstruction on a 200 × 200 × 16 grid at 0.5 m. It scores 31.5 IoU and 20.3 mIoU, at 0.34 s per frame on an RTX 3090.

Read scores with care. Label pipelines and visibility masks differ, so mIoU does not compare across benchmarks. Voxel mIoU also punishes a thin wall predicted one voxel too deep as a complete miss. RayIoU, introduced with SparseOcc (ECCV 2024), casts rays and scores the first surface hit; SparseOcc reports 34.0 RayIoU at 17.3 frames/s.

### Occupancy forecasting

OccWorld predicts 3 s of future occupancy from 2 s of history with a transformer over scene tokens. Given ground-truth input, its mIoU is 25.8, 15.1 and 10.5 at 1, 2 and 3 s. Copying the current frame forward scores 14.9, 10.5 and 8.5. Always compare with that persistence baseline: most voxels are static, and the advantage shrinks to 2 points by 3 s. From cameras the 3 s score falls to 6.2. Cam4DOcc standardizes the camera-only task and scores movable objects separately.

### Elevation and traversability maps for legged robots

Each cell stores a height and variance updated with a Kalman filter, plus layers for slope, roughness and an upper bound for occluded ground. The GPU implementation from ETH Zurich processes a 43,000-point scan in 6.9 ms on a Jetson Xavier for a 10 × 10 m map at 4 cm. Leg-odometry height drift creates false steps, so the pipeline shifts the map to match each new scan.

- **Value of the map.** ANYmal's perceptive controller climbed steps up to 30.5 cm, while the blind baseline began failing at 20 cm.
- **When the map lies.** Snow, tall vegetation and reflective surfaces give wrong heights. The controller learned to discount the map and fall back on proprioception.
- **Overhangs.** One height per cell cannot represent a low ceiling. In the Gallant humanoid study, a height-map policy succeeded 5.3% of the time under ceilings in simulation, against 97.1% with a 32 × 32 × 40 LiDAR voxel grid at 5 cm.
- **Traversability.** Geometry marks tall grass as an obstacle. Wild Visual Navigation learns traversable appearance from the robot's own walking in under 5 minutes.

**Defaults:** ESDF at 2–5 cm for indoor robots with a GPU, OctoMap or UFOMap on a CPU, an elevation map for outdoor legged robots, and a local voxel grid when overhead clearance matters. Navigation use is covered in [perception for mobile navigation](../08_manipulation_navigation_and_control/02_perception_for_mobile_navigation.md).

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

For **Occupancy and World Representation**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for occupancy and world representation, and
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

- **Occupancy leaves the car.** [Humanoid Occupancy](https://arxiv.org/abs/2507.20217) (July 2025) defines a multimodal occupancy system and panoramic dataset for humanoids. [OneOcc](https://arxiv.org/abs/2511.03571) (CVPR 2026) predicts semantic occupancy for legged robots from one panoramic camera and compensates for gait motion.
- **Fewer calibration requirements.** [OccAny](https://arxiv.org/abs/2603.23502) (CVPR 2026) predicts metric urban occupancy from uncalibrated images.
- **Open point:** these systems report geometric and semantic scores. Few papers measure how occupancy errors change collision rates on a robot.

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
| Voxblox | 2017 | mapping | Incremental TSDF/ESDF maps for planning |
| NeuralRecon | 2021 | 3D reconstruction | Real-time learned volumetric reconstruction |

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

- [OctoMap project page and paper, Autonomous Robots 2013](https://octomap.github.io/)
- [Voxblox: Incremental 3D Euclidean Signed Distance Fields for On-Board MAV Planning, IROS 2017](https://arxiv.org/abs/1611.03631)
- [nvblox technical details, NVIDIA Isaac ROS documentation](https://nvidia-isaac-ros.github.io/concepts/scene_reconstruction/nvblox/technical_details.html)
- [FASTER: Fast and Safe Trajectory Planner for Navigation in Unknown Environments, IEEE T-RO 2022](https://arxiv.org/abs/2001.04420)
- [Occ3D: A Large-Scale 3D Occupancy Prediction Benchmark, NeurIPS 2023](https://arxiv.org/abs/2304.14365)
- [OccWorld: Learning a 3D Occupancy World Model for Autonomous Driving, ECCV 2024](https://arxiv.org/abs/2311.16038)
- [Elevation Mapping for Locomotion and Navigation using GPU, IROS 2022](https://arxiv.org/abs/2204.12876)
- [Gallant: Voxel Grid-based Humanoid Locomotion and Local-navigation, CVPR 2026](https://arxiv.org/abs/2511.14625)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
