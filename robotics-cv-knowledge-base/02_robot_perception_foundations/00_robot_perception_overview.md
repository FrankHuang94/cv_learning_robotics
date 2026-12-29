# Robot Perception Overview

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** Reliable robot behavior depends on calibrated geometry, temporal estimation, uncertainty, fusion, and timing; semantic accuracy alone cannot guarantee a physically valid action. Robot Perception Overview must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Geometry and Coordinate Frames](01_geometry_and_coordinate_frames.md), [Knowledge Base Index](../INDEX.md)

## Overview

A robot estimates latent state from partial, noisy, asynchronous observations. Coordinate frames connect camera measurements to bodies, end effectors, maps, and objects. Bayesian filtering, factor graphs, bundle adjustment, and learned estimators trade model bias against data-driven flexibility. Observability is action-dependent: a robot can move its camera, touch an object, or change illumination to resolve ambiguity. Production systems must also timestamp, synchronize, reject outliers, and expose confidence to planning.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### What the perception stack delivers

A robot's perception stack turns sensor streams into a few quantities that planners and controllers read:

- **Ego state:** pose, velocity and gravity direction, needed at 100 to 1000 Hz.
- **Metric geometry:** depth, free space and collision surfaces, at 10 to 60 Hz.
- **Object state:** identity, 6D pose or mask, joint angle of a door or drawer, at 1 to 30 Hz.
- **Contact state:** force, slip and touch, at 30 Hz to 1 kHz.

Every one of these needs four labels: a reference frame, a timestamp, a unit and an uncertainty. A pose without a frame or a capture time cannot be used safely by a controller, however accurate it is.

### Sensors and what each one is bad at

| Sensor | Typical rate | Main contribution | Characteristic weakness |
|---|---|---|---|
| RGB camera | 30-60 Hz | Texture and semantics at low cost | No metric scale from one view, motion blur |
| Stereo or RGB-D | 30-90 Hz | Dense metric range near the robot | Error grows with distance, fails on glass and dark metal |
| LiDAR | 10-20 Hz | Centimetre range error at tens of metres | Sparse on small objects |
| IMU | 200-1000 Hz | Motion between frames, gravity direction | Bias, position drift within seconds |
| Joint encoders | 500-1000 Hz | Precise relative arm pose | Blind to link flex and base motion |
| Force and tactile | 30-1000 Hz | Contact that cameras cannot see | Local, available only after touch |

The weaknesses hardly overlap, which is the practical reason robots carry several sensors. [Sensor Fusion](06_sensor_fusion.md) covers how to combine them.

### A worked error budget

Consider a pick from 0.6 m with a small-baseline stereo camera. The values below are illustrative assumptions; the stereo row uses the vendor's 0.08 px subpixel figure for a RealSense D435.

| Source | Assumption | Position error |
|---|---|---|
| Stereo noise | 0.08 px disparity noise | 1.4 mm |
| Intrinsic calibration bias | 0.05 px disparity bias | 0.8 mm |
| Hand-eye rotation | 0.5 degrees at 0.6 m | 5.2 mm |
| Hand-eye translation | direct offset | 2.0 mm |
| Object pose estimate | network output | 3.0 mm |
| Arm absolute accuracy | after kinematic calibration | 1.0 mm |

The root sum of squares is

```math
\sigma_{\mathrm{total}}=\sqrt{1.4^2+0.8^2+5.2^2+2.0^2+3.0^2+1.0^2}\approx 6.6\ \mathrm{mm}.
```

Improving the pose network from 3 mm to 1 mm lowers the total only to 6.0 mm. Halving the hand-eye rotation error lowers it to 4.8 mm. If the object also moves at 0.1 m/s and 100 ms of latency is not compensated, that adds 10 mm and exceeds everything else in the table. Doing this arithmetic before choosing a model usually changes what a team works on.

Two cautions apply. The formula assumes independent, zero-mean errors, while calibration errors are biases: they repeat on every trial and do not average out. The budget also covers position only; orientation needs its own.

### Three ways to organise the stack

- **Modular estimation.** Separate modules produce depth, pose and map, and a planner consumes them. It is the standard for drones, mobile bases and industrial picking, because each interface can be measured. Its weakness is that errors and lost information accumulate at the interfaces.
- **Learned front end with a geometric back end.** Networks supply matches, depth or masks with a confidence, and an optimiser or filter enforces rigid motion and known calibration. This pattern dominates current visual SLAM and pose estimation research.
- **End-to-end policy.** Images and proprioception map directly to actions. [Levine et al.](https://arxiv.org/abs/1504.00702) mapped raw images to motor torques with a 92,000-parameter network in 2015; current vision-language-action models are the large-scale descendants. No intermediate state is available for inspection.

End-to-end policies still rest on classical foundations. They read encoder-based poses, their actions are tracked by a joint or impedance controller, and their latency has to be compensated. Some remove a dependency by design: [UMI](https://arxiv.org/abs/2402.10329) expresses observations and actions relative to the current gripper pose, so no camera-to-base calibration is needed.

What is settled: state estimation for flying and driving robots is geometric and probabilistic, with learned components inside. What is contested: whether manipulation policies need explicit depth and calibrated cameras once they have enough data. Published comparisons differ in camera placement, data volume and tasks, so they do not yet decide the question.

### Perception as an action

A robot can choose its next measurement. Moving a wrist camera from 0.6 m to 0.3 m cuts stereo noise by a factor of four and halves the effect of hand-eye rotation error. A second viewpoint resolves many occlusions that no single-image network can. [Bajcsy, Aloimonos and Tsotsos](https://arxiv.org/abs/1603.02729) review this idea, called active perception. It is often cheaper than a better model.

### Sensible defaults and reading order

1. Fix frame and timestamp conventions before writing any model code: [Geometry and Coordinate Frames](01_geometry_and_coordinate_frames.md).
2. Calibrate, then verify in millimetres at the working distance: [Camera Models Calibration](02_camera_models_calibration.md).
3. Choose the depth sensor by surface material and range: [Depth Stereo RGB-D](03_depth_stereo_rgbd.md).
4. Add motion and state estimation with covariances: [Motion and Temporal Perception](04_motion_and_temporal_perception.md) and [State Estimation and Uncertainty](05_state_estimation_and_uncertainty.md).
5. Measure end-to-end latency on the real robot: [Real Time Constraints](07_real_time_constraints.md).
6. Log raw sensor data with hardware timestamps from the first day. Processed logs cannot be re-estimated later.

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

For **Robot Perception Overview**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for robot perception overview, and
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

- [State Estimation for Robotics (Barfoot), 2nd edition draft PDF](https://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser24.pdf)
- [Computer Vision: Algorithms and Applications (Szeliski), 2nd edition](https://szeliski.org/Book/)
- [Past, Present, and Future of SLAM, IEEE T-RO 2016](https://arxiv.org/abs/1606.05830)
- [Revisiting Active Perception, 2016](https://arxiv.org/abs/1603.02729)
- [End-to-End Training of Deep Visuomotor Policies, 2015](https://arxiv.org/abs/1504.00702)
- [Universal Manipulation Interface, 2024](https://arxiv.org/abs/2402.10329)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
