# Mobile Robots and Navigation Stacks

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Embodiment determines observability, action space, control rate, data compatibility, and which visual errors become dangerous. Mobile Robots and Navigation Stacks must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Humanoid Platforms](02_humanoid_platforms.md), [Sensor Suites](04_sensor_suites.md), [Knowledge Base Index](../INDEX.md)

## Overview

Hardware is part of the learning problem. Camera placement trades field of view against occlusion and calibration stability; wrist cameras provide local detail but move rapidly; head cameras support global context but suffer self-occlusion. Depth and LiDAR add geometry with material and range failure modes. Tactile and force sensing reveal contact after vision becomes least reliable. Compute budgets constrain image resolution, model size, thermal envelope, determinism, and control latency.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

Metric maps answer where free space exists, topological maps encode connectivity, and semantic maps support task queries. Open-vocabulary maps attach language-aligned features to 3D locations, but similarity does not imply navigability or current object presence. Long-term robots need change detection, forgetting policies, provenance, and separate episodic from semantic memory.

## Topic Notes

### Platform classes

| Class | Motion model | Suited to | Typical trouble |
|---|---|---|---|
| Differential drive | Forward and turn; can rotate in place | Indoor research, warehouses | Cannot move sideways; caster and wheel slip |
| Omnidirectional | Any planar velocity | Mobile manipulation in tight rooms | Small rollers, poor on thresholds, slip-prone odometry |
| Ackermann | Car-like, minimum turning radius | Outdoor and road vehicles | Needs planners that respect curvature |
| Skid steer or tracked | Turns by slipping | Field work, rubble | Wheel odometry is unreliable by design |
| Legged | Discrete footholds | Stairs, rough terrain | Energy use, vibration, falls |

### Example platforms

Manufacturer documentation, checked 2026-12-29 ("n/p": not published there):

| Robot | Mass, payload | Speed, runtime | Notes |
|---|---|---|---|
| TurtleBot 4 | 3.9 kg, 9 kg | 0.31 m/s in safe mode, n/p | 2D RPLIDAR A1, OAK-D-Pro, Raspberry Pi 4, ROS 2 |
| Clearpath Jackal | 17 kg, 20 kg | 2.0 m/s, 4 h | Outdoor skid steer |
| Clearpath Husky A300 | 80 kg, 100 kg | 2.0 m/s, 8 h | Outdoor, IP54 |
| Hello Robot Stretch 4 | 46 kg, 2.5 kg at full reach | n/p, 8 h light load | Omnidirectional base with extending arm |
| Boston Dynamics Spot | 32.5 kg, 14 kg | 1.6 m/s, 90 min | Five stereo pairs, 4 m sensing range |
| Unitree Go2 | about 15 kg, about 8 kg | up to 3.7 m/s or more by version, 2 to 4 h | 360 by 96 degree LiDAR |

### The ROS 2 stack

**Frames first.** The convention is `map -> odom -> base_link`. Odometry (wheels, IMU, visual or LiDAR odometry) publishes `odom -> base_link`, which must be smooth and may drift. Localization publishes `map -> odom`, which is drift-free and may jump. Controllers work in `odom`, global goals live in `map`. Mixing the two is the most frequent integration bug.

**Nav2** (the ROS 2 navigation framework) is a set of servers called by a behavior tree:

- **Mapping and localization:** SLAM Toolbox builds a 2D pose-graph map; AMCL is a particle filter that localizes in a stored map.
- **Costmaps:** layers for the static map, obstacles, 3D voxels and inflation. A separate denoise layer and a decaying voxel layer help against ghost obstacles.
- **Global planner:** NavFn (A* or Dijkstra) treats the robot as a disc. Smac Hybrid-A* and the state-lattice planner respect turning radius and footprint shape.
- **Controller:** Regulated Pure Pursuit follows the path simply and slows in tight spots. DWB scores sampled velocities. MPPI samples 1,000 to 2,000 rollouts per cycle against a set of cost critics; its documentation reports more than 50 Hz on a fourth-generation Core i5.
- **Recovery behaviors:** clear the costmap, spin, back up, wait.
- **Collision monitor:** a node outside the planner that slows or stops the robot from raw sensor data. Keep it on.

As of December 2026 the supported long-term ROS 2 releases are Humble (until May 2027), Jazzy and Lyrical (until May 2031). Kilted ends this month.

A useful check is the stopping distance

```math
d_{\mathrm{stop}} = v\,t_{\mathrm{lat}} + \frac{v^2}{2a}.
```

At 2 m/s with 0.3 s total latency and 1.5 m/s² braking, the robot needs 1.9 m. Sensor range minus that distance is the margin for detection. Speed limits come from here, not from the motors.

### LiDAR or vision

- **LiDAR** gives direct range in any light. A Livox Mid-360 covers 360 by 59 degrees at 200,000 points per second, reaches 40 m on 10% reflective targets, and weighs 265 g. FAST-LIO2 reports odometry and mapping at up to 100 Hz. Weak points are glass, mirrors, black surfaces, rain and featureless corridors. A 2D scanner sees one plane and misses table tops, forklift tines and open stairs.
- **Cameras** give semantics, floor markings, door handles and signs at low cost. Depth from stereo degrades with the square of distance and on blank walls. GPU mapping such as nvblox turns depth images into distance fields for Nav2, and Nav2 documents a LiDAR-free setup.
- **Default:** LiDAR for localization and safety, cameras for meaning and for the obstacles LiDAR misses. Camera-only is reasonable when cost, weight or appearance matter and speeds are low. Certified safety functions for people normally rely on a safety-rated laser scanner.

### Legged platforms

A trained locomotion policy usually accepts a velocity command, so Nav2 can drive a quadruped like an omnidirectional base. Three things change. The body pitches and shakes, so scans need motion compensation. Traversability depends on height, so a 2D costmap is replaced by an elevation map. The policy must cope with wrong maps: Miki et al. (Science Robotics, 2022) trained an ANYmal controller that falls back on touch when snow or grass deceives its depth sensors.

### Learned navigation

ViNT and NoMaD drive several robot types toward image goals from camera input alone, using a topological graph of images in place of a metric map. They handle appearance and social cues better than costmaps. They lack guarantees on clearance, so current practice keeps a geometric safety layer underneath. See [perception for mobile navigation](../08_manipulation_navigation_and_control/02_perception_for_mobile_navigation.md).

### Failures to test on site

Glass doors, overhanging edges, down-stairs, long repetitive corridors, crowds that hide the mapped walls, wet or dusty floors, elevators, and lighting changes between day and night. Record a bag for each before tuning anything.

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

Deployment feasibility is constrained by a latency budget

```math
T_{\mathrm{sense}}+T_{\mathrm{transfer}}+T_{\mathrm{infer}}+
T_{\mathrm{plan}}+T_{\mathrm{actuate}} \leq T_{\mathrm{deadline}}.
```

Average throughput does not establish this inequality. Tail latency, thermal
throttling, sensor jitter, dropped frames, and asynchronous clocks determine
whether the robot observes and reacts to the same physical event. Hardware
comparisons should normalize image resolution, precision, batch size, power
mode, controller interface, and the portion of computation performed offboard.

For **Mobile Robots and Navigation Stacks**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for mobile robots and navigation stacks, and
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
| Franka Emika Panda | 2017 | manipulator | Common research arm with torque sensing |
| Stretch RE1 | 2020 | mobile manipulator | Accessible platform for household navigation and manipulation |
| ALOHA | 2023 | bimanual platform | Low-cost teleoperation and imitation learning |
| Figure 02 | 2024 | humanoid | High-dimensional onboard visual control platform |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| ALOHA demonstrations | bimanual manipulation | task success | Captures synchronized dual-arm behavior |
| TartanAir | visual navigation | trajectory error | Provides difficult synthetic motion and appearance |
| KITTI-360 | mobile 3D perception | mapping and detection metrics | Long-range multi-sensor urban sequences |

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

- [Nav2 documentation](https://docs.nav2.org/rolling/)
- [Robot Operating System 2: Design, architecture, and uses in the wild, Science Robotics 2022](https://doi.org/10.1126/scirobotics.abm6074)
- [FAST-LIO2: Fast Direct LiDAR-inertial Odometry, 2021](https://arxiv.org/abs/2107.06829)
- [nvblox: GPU-Accelerated Incremental Signed Distance Field Mapping, ICRA 2024](https://arxiv.org/abs/2311.00626)
- [Learning robust perceptive locomotion for quadrupedal robots in the wild, Science Robotics 2022](https://arxiv.org/abs/2201.08117)
- [Elevation Mapping for Locomotion and Navigation using GPU, 2022](https://arxiv.org/abs/2204.12876)
- [ViNT: A Foundation Model for Visual Navigation, CoRL 2023](https://arxiv.org/abs/2306.14846)
- [NoMaD: Goal Masked Diffusion Policies for Navigation and Exploration, 2023](https://arxiv.org/abs/2310.07896)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
