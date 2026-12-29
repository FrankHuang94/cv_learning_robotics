# Real Time Constraints

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** Reliable robot behavior depends on calibrated geometry, temporal estimation, uncertainty, fusion, and timing; semantic accuracy alone cannot guarantee a physically valid action. Real Time Constraints must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Sensor Fusion](06_sensor_fusion.md), [Knowledge Base Index](../INDEX.md)

## Overview

A robot estimates latent state from partial, noisy, asynchronous observations. Coordinate frames connect camera measurements to bodies, end effectors, maps, and objects. Bayesian filtering, factor graphs, bundle adjustment, and learned estimators trade model bias against data-driven flexibility. Observability is action-dependent: a robot can move its camera, touch an object, or change illumination to resolve ambiguity. Production systems must also timestamp, synchronize, reject outliers, and expose confidence to planning.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Latency, throughput and jitter

**Latency** is the age of the information behind an action. **Throughput** is how many results arrive per second. A pipelined network can run at 30 Hz with 200 ms latency, and the robot still acts on old data. **Jitter** is the variation of latency. A constant delay can be modelled and compensated; an unpredictable one cannot. A real-time system meets its deadlines in the worst case; a fast average is a separate goal.

### A worked budget from exposure to motion

This example is a 30 Hz USB camera, a vision-language-action policy on a workstation over a local network, and a position-controlled arm. The policy figure is the 76 ms that [Black et al.](https://arxiv.org/abs/2506.07339) report for $`\pi_{0.5}`$ with five denoising steps on an RTX 4090, and they report 10 to 20 ms for the network. The 100 ms arm lag is the value shown in the [UMI paper](https://arxiv.org/abs/2402.10329). The other rows are assumptions.

| Stage | Assumption | Time |
|---|---|---|
| Mid-exposure to end of exposure | 10 ms exposure | 5 ms |
| Sensor readout and USB transfer | 1280 x 720 YUV, 1.8 MB | 10 ms |
| Driver, copies, message passing | one process boundary | 3 ms |
| Resize, normalise, upload | three cameras | 5 ms |
| Policy inference | reported value | 76 ms |
| Network round trip | wired local network | 15 ms |
| Wait for next control tick | half of a 20 ms period | 10 ms |
| Arm follows the command | reported value | 100 ms |
| Total | | 224 ms |

An object moving at 0.2 m/s travels 45 mm in that time. An event also waits on average 17 ms for the next frame. If the robot executes a 0.5 s action chunk before looking again, the reaction to a surprise can take 0.7 s.

A policy twice as fast saves 38 ms. Predicting arm lag and sending commands ahead of time can recover much of the 100 ms at no computing cost.

### Why slow perception limits control

A pure delay $`\tau`$ subtracts phase from a feedback loop. At crossover frequency $`f_c`$ the loss is

```math
\Delta\varphi=360^{\circ}\, f_c\,\tau.
```

If 30 degrees can be given up, a 100 ms delay limits the loop to 0.8 Hz of bandwidth and a 5 ms delay allows 17 Hz. This is why contact is stabilised by local force or impedance loops, and vision sets their targets.

| Layer | Typical rate | If a deadline is missed |
|---|---|---|
| Motor current loop, in firmware | 10-40 kHz | Drive faults |
| Joint torque or impedance control | 1 kHz | Protective stop, vibration |
| State estimation output | 100-1000 Hz | Stale feedback, instability |
| Trajectory and whole-body control | 50-500 Hz | Tracking error |
| Visual policy, action chunks | 1-50 Hz inference, 10-50 Hz actions | Pause or outdated motion |
| Language planner | 0.1-2 Hz | Slower task, no danger if held |

The Franka interface runs at [1 kHz](https://frankarobotics.github.io/docs/overview.html), and its [documentation](https://frankarobotics.github.io/docs/troubleshooting.html) asks that the time between reading state and writing a command stay within 500 µs. By contrast, the ROS 2 controller manager [defaults to 100 Hz](https://control.ros.org/rolling/doc/ros2_control/controller_manager/doc/userdoc.html), which must be raised deliberately.

### Asynchronous inference and action chunks

Predicting a chunk of future actions decouples the slow policy from the fast controller. [ACT](https://arxiv.org/abs/2304.13705) predicts 100 steps at 50 Hz. [Diffusion Policy](https://arxiv.org/abs/2303.04137) found an execution horizon of 8 steps best on most of its tasks, and interpolated 10 Hz commands to 125 Hz on a UR5. Longer execution hides latency and slows reaction.

There are three ways to run it:

- **Synchronous:** stop, infer, move. It is simple and safe for quasi-static tasks, with visible pauses.
- **Naive asynchronous:** infer while moving and switch when ready. The new chunk was planned from an old state, so motion jumps at the seam.
- **Conditioned asynchronous:** [real-time chunking](https://arxiv.org/abs/2506.07339) fixes the actions that will execute during inference and generates the rest to match them. It tolerated injected delays of 200 ms. A [later version](https://arxiv.org/abs/2512.05964) moves this conditioning into training and removes the runtime overhead.

Timestamps make all of this work. Drop actions whose execution time has passed, and align every observation stream to the slowest one. When UMI turned its latency matching off, success on a tossing task fell from 87.5% to 57.5%.

### ROS 2, DDS and the kernel

- **Message size.** [Kronauer et al.](https://arxiv.org/abs/2101.02074) found ROS 2 latency growing with payload above the 64 KB UDP fragment size, and up to 50% overhead over raw DDS. Raw images are far larger, so put camera driver and preprocessing in one process with intra-process or shared-memory transport.
- **Quality of service.** The [sensor data profile](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Concepts/Intermediate/About-Quality-of-Service-Settings.rst) uses best-effort delivery and a short queue. For control, keep a queue of one: the newest message is the useful one.
- **Executors.** Standard ROS 2 executors give no explicit control over callback order. A long image callback can delay a short control callback in the same executor. Separate them into threads with different priorities.
- **Kernel.** PREEMPT_RT became part of [mainline Linux in version 6.12](https://kernelnewbies.org/Linux_6.12) (November 2024). It bounds scheduling delay for real-time threads. It does nothing for GPU queues, page faults or memory allocation in your own loop.
- **Placement.** Keep the 1 kHz loop on isolated CPU cores or a separate controller, with locked memory, fixed CPU frequency and no logging inside the loop.

### How to measure

1. **Camera latency:** film a screen that shows the current time as a QR code and subtract, as UMI describes.
2. **Actuator latency:** command a sinusoid, record the measured motion and find the shift with cross-correlation.
3. **Software chain:** trace it. [ros2_tracing](https://arxiv.org/abs/2201.00393) adds 0.0033 ms per message on average.
4. **Scheduling:** run `cyclictest` for hours under full GPU, disk and network load.
5. **Report** median, 95th, 99th percentile and maximum, and log deadline misses during real tasks.

For perception modules, score accuracy at the moment the result arrives. [Li et al. (ECCV 2020)](https://arxiv.org/abs/2005.10420) did this for detection: an accurate detector fell from 38.0 to 6.2 AP once the world was allowed to move during inference. Choosing a faster model and adding tracking and forecasting raised the result to 17.8.

### Defaults

Give every message a capture time and every command an execution time. Compensate measured constant delays, bound the variable ones with a timeout, and define what the robot does when the policy is late: hold position, slow down, or finish a safe chunk. Hardware choices are covered in [Compute Latency and Deployment](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md).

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

For **Real Time Constraints**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for real time constraints, and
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

- [Real-Time Execution of Action Chunking Flow Policies, NeurIPS 2025](https://arxiv.org/abs/2506.07339)
- [Towards Streaming Perception, ECCV 2020](https://arxiv.org/abs/2005.10420)
- [How Fast Is Too Fast? The Role of Perception Latency, IEEE RA-L 2019](https://infoscience.epfl.ch/record/265878)
- [Latency Analysis of ROS2 Multi-Node Systems, 2021](https://arxiv.org/abs/2101.02074)
- [ros2_tracing, IEEE RA-L 2022](https://arxiv.org/abs/2201.00393)
- [Linux kernel documentation: real-time preemption](https://docs.kernel.org/core-api/real-time/index.html)
- [ros2_control controller manager](https://control.ros.org/rolling/doc/ros2_control/controller_manager/doc/userdoc.html)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
