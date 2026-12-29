# Motion and Temporal Perception

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** Reliable robot behavior depends on calibrated geometry, temporal estimation, uncertainty, fusion, and timing; semantic accuracy alone cannot guarantee a physically valid action. Motion and Temporal Perception must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Depth Stereo RGB-D](03_depth_stereo_rgbd.md), [State Estimation and Uncertainty](05_state_estimation_and_uncertainty.md), [Knowledge Base Index](../INDEX.md)

## Overview

A robot estimates latent state from partial, noisy, asynchronous observations. Coordinate frames connect camera measurements to bodies, end effectors, maps, and objects. Bayesian filtering, factor graphs, bundle adjustment, and learned estimators trade model bias against data-driven flexibility. Observability is action-dependent: a robot can move its camera, touch an object, or change illumination to resolve ambiguity. Production systems must also timestamp, synchronize, reject outliers, and expose confidence to planning.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### What image motion contains

Image motion mixes two causes: the camera moved, or something in the scene moved. For a static point at depth $`Z`$ and normalised coordinates $`(x,y)`$, a camera with linear velocity $`(v_x,v_y,v_z)`$ and angular velocity $`(\omega_x,\omega_y,\omega_z)`$ sees

```math
\begin{aligned}
\dot x&=\frac{-v_x+x v_z}{Z}+xy\,\omega_x-(1+x^2)\,\omega_y+y\,\omega_z,\\
\dot y&=\frac{-v_y+y v_z}{Z}+(1+y^2)\,\omega_x-xy\,\omega_y-x\,\omega_z.
\end{aligned}
```

Three facts follow. Rotational flow does not depend on depth, so a gyroscope can predict and remove it. Translational flow scales with inverse depth, which is why monocular motion gives structure only up to scale. The same matrix is the interaction matrix of visual servoing, used in [Closed Loop Robot Vision](../08_manipulation_navigation_and_control/07_closed_loop_robot_vision.md).

### KLT: the classical tracker

Lucas-Kanade assumes constant brightness and one displacement $`\delta`$ per small window. Linearising gives a two-by-two system:

```math
\underbrace{\sum_{w}\begin{bmatrix}I_x^2 & I_xI_y\\ I_xI_y & I_y^2\end{bmatrix}}_{G}\delta=-\sum_{w}I_t\begin{bmatrix}I_x\\ I_y\end{bmatrix}.
```

The eigenvalues of $`G`$ say whether the patch is trackable. Two large eigenvalues mean a corner. One means an edge, where motion along the edge is invisible (the aperture problem). KLT picks points by the smaller eigenvalue, tracks them coarse to fine on an image pyramid, and rejects points whose forward-backward track does not return to its start. It runs at camera rate on a CPU, gives subpixel accuracy on texture, and remains the front end of systems such as VINS-Mono and OpenVINS. It fails under motion blur, lighting change and large appearance change. [Baker and Matthews](https://www.ri.cmu.edu/publications/lucas-kanade-20-years-on-a-unifying-framework/) unify the variants.

### Method families

| Family | Output | Representative and speed | Use it for |
|---|---|---|---|
| Sparse KLT | Hundreds of 2D tracks | CPU, camera rate | Odometry, stabilisation |
| Dense optical flow | 2D vector per pixel, two frames | SEA-RAFT: 21 fps on 1080p input, RTX 3090 | Motion masks, short-term warping |
| Scene flow | 3D motion per pixel or point | RAFT-3D, from RGB-D or stereo pairs | Moving objects near the robot |
| Point tracking | Long 2D tracks with visibility | TAPNext: about 5 ms per frame for 256 points, H100 | Object motion through occlusion |

**Optical flow.** [RAFT](https://arxiv.org/abs/2003.12039) (ECCV 2020) set the current design: correlation between all pixel pairs, then recurrent refinement. [SEA-RAFT](https://arxiv.org/abs/2405.14793) (2024) made it faster and predicts a mixture distribution per pixel, which serves as a confidence. Two-frame flow has no memory, so chaining it over many frames drifts and breaks at occlusions.

**Point tracking** follows a chosen surface point through a whole video. [TAP-Vid](https://arxiv.org/abs/2211.03726) defined the task. Its position metric averages accuracy at 1, 2, 4, 8 and 16 px on frames resized to 256 by 256, so a high score can still mean several pixels of error at full resolution. For robots the key distinction is online or offline. Many trackers read the whole clip. [CoTracker3](https://arxiv.org/abs/2410.11831) has an online variant that works on short windows. [TAPNext](https://arxiv.org/abs/2504.05579) emits one frame at a time; its paper reports 5 ms worst-case latency on an H100 against 80 ms for online CoTracker3, which must first fill an 8-frame buffer.

**Scene flow.** [RAFT-3D](https://arxiv.org/abs/2012.00726) estimates a rigid motion per pixel and softly groups pixels into objects. The depth component is weak. With 3.8 mm depth noise at 1 m, differencing two frames at 30 Hz gives

```math
\sigma_{v_z}=\sqrt{2}\times 3.8\ \mathrm{mm}\times 30\ \mathrm{Hz}\approx 160\ \mathrm{mm/s}.
```

That is as fast as many objects move on a table. Filter over at least 5 to 10 frames, or fit one rigid motion to all points of the object.

### Separating object motion from ego motion

With depth and a camera pose change, predict the flow a static world would produce and subtract it. The residual marks independent motion. The recipe has known holes:

- Small pose errors produce residuals everywhere, largest on near surfaces. Threshold relative to predicted uncertainty.
- Without depth only the epipolar constraint remains. An object moving along its epipolar line, like a car straight ahead at matching heading, looks static.
- The robot's own arm and gripper move in the image. Mask them with the kinematic model.
- An object that stopped is still movable. Semantics must supply that.

Recent work such as [Segment Any Motion in Videos](https://arxiv.org/abs/2503.22268) (CVPR 2025) combines long tracks with semantic features and uses SAM 2 for dense masks. It is strong offline; online use needs checking.

### Blur and latency

Blur length in pixels is $`f\,v\,t_{\mathrm{exp}}/Z`$. A wrist camera with a 600 px focal length moving at 0.5 m/s, 0.5 m from the scene, with a 10 ms exposure, smears by 6 px. Shorter exposure with more light is worth more than a better tracker. Very fast motion is the case for event cameras; see [Event Cameras and High Speed Vision](../05_multimodal_perception/06_event_cameras_and_high_speed_vision.md).

Every track is a statement about the past. Propagate it to the time when the action will take effect, using the estimated velocity and the measured delay. For 100 ms and constant velocity this removes most of the lag; for a caught or bouncing object the motion model matters more than the tracker.

### How policies use motion

- **Tracks as the interface.** [ATM](https://arxiv.org/abs/2401.00025) predicts future point trajectories from video and conditions a policy on them. [Im2Flow2Act](https://arxiv.org/abs/2407.15208) uses object flow to transfer from human video. [RoboTAP](https://arxiv.org/abs/2308.15975) servoes on tracked points after a few demonstrations.
- **Raw frame history.** Adding past frames can hurt imitation. [Wen et al.](https://arxiv.org/abs/2010.14876) describe the "copycat" failure, in which a policy learns to repeat its previous action because it is predictable from history. This is one reason why many manipulation policies use only one or two frames.

How much history a policy should see, and in what form, remains open. Compact motion features such as tracks are one candidate answer, because they carry velocity without the full appearance history.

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

The canonical formulation is Bayesian filtering:

```math
p(x_t\mid o_{1:t},a_{1:t-1}) \propto
p(o_t\mid x_t)\int p(x_t\mid x_{t-1},a_{t-1})
p(x_{t-1}\mid o_{1:t-1},a_{1:t-2})\,dx_{t-1}.
```

The state $`x_t`$ may contain camera pose, object pose, velocity, calibration,
contact, or map variables. A learned estimator changes the parameterization,
but it does not remove observability, synchronization, or uncertainty. The
important question is which latent variables are identifiable under the
available sensor trajectory and which require active motion or contact.

For **Motion and Temporal Perception**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for motion and temporal perception, and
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
| Kalman filter | 1960 | estimator | Canonical recursive uncertainty propagation |
| ORB-SLAM3 | 2021 | visual-inertial SLAM | Strong geometry baseline across sensor configurations |
| AprilTag 3 | 2019 | fiducial system | High-reliability calibration and pose reference |
| Factor graphs / GTSAM | 2012 | optimization | Unifies multi-sensor state estimation |
| RAFT | 2020 | optical flow | Iterative dense motion estimation |
| TAPIR | 2023 | tracking | Long-range point tracking through occlusion |
| CoTracker3 | 2024 | point tracking | Tracks visible and occluded points after pseudo-label training on real video |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| EuRoC MAV | visual-inertial odometry | ATE, RPE | Tests aggressive motion and synchronization |
| TUM RGB-D | RGB-D SLAM | ATE, RPE | Provides indoor trajectories and ground truth |
| M2DGR | multi-modal localization | trajectory error | Stresses fusion across cameras, LiDAR, GNSS, and IMU |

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

- [Lucas-Kanade 20 Years On: A Unifying Framework, 2004](https://www.ri.cmu.edu/publications/lucas-kanade-20-years-on-a-unifying-framework/)
- [RAFT: Recurrent All-Pairs Field Transforms for Optical Flow, 2020](https://arxiv.org/abs/2003.12039)
- [SEA-RAFT: Simple, Efficient, Accurate RAFT, 2024](https://arxiv.org/abs/2405.14793)
- [RAFT-3D: Scene Flow using Rigid-Motion Embeddings, 2020](https://arxiv.org/abs/2012.00726)
- [TAP-Vid: A Benchmark for Tracking Any Point, NeurIPS 2022](https://arxiv.org/abs/2211.03726)
- [CoTracker3, 2024](https://arxiv.org/abs/2410.11831)
- [TAPNext: Tracking Any Point as Next Token Prediction, 2025](https://arxiv.org/abs/2504.05579)
- [Any-point Trajectory Modeling for Policy Learning, 2023](https://arxiv.org/abs/2401.00025)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
