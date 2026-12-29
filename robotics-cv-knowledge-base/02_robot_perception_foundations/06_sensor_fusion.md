# Sensor Fusion

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** Reliable robot behavior depends on calibrated geometry, temporal estimation, uncertainty, fusion, and timing; semantic accuracy alone cannot guarantee a physically valid action. Sensor Fusion must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [State Estimation and Uncertainty](05_state_estimation_and_uncertainty.md), [Real Time Constraints](07_real_time_constraints.md), [Knowledge Base Index](../INDEX.md)

## Overview

A robot estimates latent state from partial, noisy, asynchronous observations. Coordinate frames connect camera measurements to bodies, end effectors, maps, and objects. Bayesian filtering, factor graphs, bundle adjustment, and learned estimators trade model bias against data-driven flexibility. Observability is action-dependent: a robot can move its camera, touch an object, or change illumination to resolve ambiguity. Production systems must also timestamp, synchronize, reject outliers, and expose confidence to planning.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

Fusion should be reliability-aware rather than simple concatenation. RGB contributes texture and semantics; depth or LiDAR adds range; tactile and force reveal local contact; proprioception supplies kinematic context; IMU stabilizes motion estimation. Calibration, timestamp error, unequal sampling rates, and missing modalities can dominate network architecture. Training with modality dropout and explicit uncertainty is therefore essential.

## Topic Notes

### Loose and tight coupling

**Loosely coupled** fusion lets each sensor produce its own estimate, for example a pose from visual odometry and a pose from wheel odometry, and combines the results. It is modular, easy to debug and can absorb a closed vendor module. It throws away information: a camera that sees only three features cannot compute a pose and contributes nothing.

**Tightly coupled** fusion puts raw measurements (feature pixels, LiDAR points, IMU rates) into one estimator with a shared state. Three features then still constrain the state. Biases are estimated from all sensors together, and robustness in weak scenes improves. The price is calibration, timing and code complexity. Tight coupling is the standard for visual-inertial and LiDAR-inertial odometry; loose coupling remains sensible for adding GNSS, wheel odometry or a second complete system.

Loose coupling has one classic mistake: treating two estimates as independent when both used the same IMU. The fused covariance becomes too small. If the correlation is unknown, covariance intersection gives a safe result for a weight $`0\le w\le 1`$:

```math
P^{-1}=wP_a^{-1}+(1-w)P_b^{-1},\qquad
\hat x=P\left(wP_a^{-1}\hat x_a+(1-w)P_b^{-1}\hat x_b\right).
```

### Time synchronisation

At 60 degrees per second, a 5 ms error rotates a point 3 m away by 16 mm. Timing is often a larger error than sensor noise.

| Method | Typical accuracy | Notes |
|---|---|---|
| Arrival time on the host | Milliseconds, with jitter from USB and scheduling | Avoid for fusion |
| NTP on a local network | A few hundred microseconds | Aligns computer clocks only |
| PTP (IEEE 1588) | Sub-microsecond with hardware timestamps | Standard for LiDAR and Ethernet cameras |
| Hardware trigger line | Microseconds | Best for cameras with an IMU |
| Estimated offset | About a millisecond or better | Needs motion, assumes a stable offset |

Three rules avoid most trouble:

- **Timestamp the middle of the exposure.** Auto-exposure changes the capture time from frame to frame. [VersaVIS](https://arxiv.org/abs/1912.02469) is an open design that triggers cameras, compensates for exposure and reaches sub-millisecond accuracy.
- **Synchronised clocks do not mean simultaneous capture.** Two PTP cameras can still expose 15 ms apart. Trigger them together or interpolate.
- **Undistort LiDAR scans.** A 10 Hz scan spreads points over 100 ms. At 1 m/s the scan is smeared by 10 cm unless each point is moved to a common time with IMU motion.

[Qin and Shen](https://arxiv.org/abs/1808.00692) show the cost of neglect. With a 30 ms offset on EuRoC sequence MH_03, the error of OKVIS, which does not estimate the offset, rose from 0.28 m (at 5 ms) to 2.8 m, while online estimation kept it at 0.19 m.

### Extrinsics

Each sensor pair needs a transform with its own uncertainty. Calibrate offline, then keep small extrinsic corrections in the state when motion makes them observable. Freeze them on a robot that drives on flat ground at constant speed, because the data cannot separate extrinsic error from motion, and the estimate wanders. Methods are in [Camera Models Calibration](02_camera_models_calibration.md).

### Visual-inertial fusion

Camera and IMU fail differently. The IMU survives blur, darkness and textureless walls for a second or so and gives gravity and scale. The camera removes IMU drift. Reference designs:

- [OpenVINS](https://docs.openvins.com/): a filter (MSCKF) that marginalises features and keeps computation low.
- [VINS-Mono](https://arxiv.org/abs/1708.03852): sliding-window optimisation with one camera, plus loop closure in four degrees of freedom.
- [ORB-SLAM3](https://arxiv.org/abs/2007.11898): full map reuse; its authors report 3.6 cm average error for stereo-inertial on EuRoC drone sequences.

Expect trouble at start-up without motion, on elevators and vehicles (the IMU feels motion the camera does not see), and when a moving object fills the view.

### LiDAR-inertial fusion

The IMU predicts motion within a scan, and scan points then correct the state. [LIO-SAM](https://arxiv.org/abs/2007.00258) uses a factor graph, which makes GPS and loop closures easy to add. [FAST-LIO2](https://arxiv.org/abs/2107.06829) registers raw points to the map in an iterated Kalman filter and reports up to 100 Hz and rotation rates up to 1000 degrees per second. Long corridors and tunnels leave motion along the axis unconstrained. The fix is to detect small eigenvalues of the registration Hessian and to rely on other sensors in those directions. [FAST-LIVO2](https://arxiv.org/abs/2408.14035) adds a camera to the same filter, which helps where geometry is flat but textured.

### Learned fusion

Networks fuse features in a shared space. [BEVFusion](https://arxiv.org/abs/2205.13542) lifts camera features into the bird's-eye view of the LiDAR. In manipulation, [See, Hear, and Feel](https://arxiv.org/abs/2212.03858) fuses vision, audio and touch with attention for packing and pouring. A third pattern keeps the filter and learns one measurement: [TLIO](https://arxiv.org/abs/2007.01867) regresses displacement and its covariance from IMU data and feeds both to an EKF.

More inputs do not guarantee better results:

- [Wang et al. (CVPR 2020)](https://arxiv.org/abs/1905.12681) found the best single-modality network beating the jointly trained multimodal one, because modalities overfit at different speeds.
- [Yu et al.](https://arxiv.org/abs/2205.14951) found that most camera-LiDAR detectors fail when the LiDAR input is disrupted, since they lean on it.
- [Zhao et al. (2025)](https://arxiv.org/abs/2509.18644) removed proprioceptive state from visuomotor policies and reported success under changed table height rising from 0% to 85%. The state input had let policies memorise trajectories. Their setup used relative actions and wide-angle wrist cameras, so the result should not be read as a general rule.

Test for this directly: drop, freeze and delay each modality in turn and record task success.

### Gating by reliability

Before using a measurement, compare its innovation with what the filter expects:

```math
\nu^{\top}S^{-1}\nu\le\chi^2_{m,0.95}.
```

The threshold is 5.99 for a 2D pixel measurement and 7.81 for a 3D point. A robust loss such as Huber or Cauchy softens the cut. Add physical checks the filter cannot see: image blur, exposure saturation, number of valid depth pixels, LiDAR point count and time since the last message.

One hazard deserves a rule. If the filter is wrong and overconfident, it rejects every correct measurement and drifts away. Count consecutive rejections, inflate the covariance after a set number, and re-initialise if that fails.

### Defaults

Start with a hardware-triggered stereo camera and IMU for indoor or flying robots, and LiDAR with IMU and wheel odometry for ground robots. Use PTP on Ethernet, a published open-source tightly coupled estimator, and a watchdog that reports which sensor the current estimate depends on.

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

For **Sensor Fusion**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for sensor fusion, and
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

- [VINS-Mono, 2017](https://arxiv.org/abs/1708.03852)
- [OpenVINS documentation](https://docs.openvins.com/)
- [FAST-LIO2: Fast Direct LiDAR-inertial Odometry, 2021](https://arxiv.org/abs/2107.06829)
- [LIO-SAM, IROS 2020](https://arxiv.org/abs/2007.00258)
- [VersaVIS: synchronised multi-camera visual-inertial sensor suite, Sensors 2020](https://arxiv.org/abs/1912.02469)
- [IEEE 1588-2019 Precision Clock Synchronization Protocol](https://standards.ieee.org/ieee/1588/6825/)
- [What Makes Training Multi-Modal Classification Networks Hard?, CVPR 2020](https://arxiv.org/abs/1905.12681)
- [See, Hear, and Feel: Smart Sensory Fusion for Robotic Manipulation, CoRL 2022](https://arxiv.org/abs/2212.03858)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
