# Robot Arms and Manipulators

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Embodiment determines observability, action space, control rate, data compatibility, and which visual errors become dangerous. Robot Arms and Manipulators must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Overview](00_overview.md), [Humanoid Platforms](02_humanoid_platforms.md), [Knowledge Base Index](../INDEX.md)

## Overview

Hardware is part of the learning problem. Camera placement trades field of view against occlusion and calibration stability; wrist cameras provide local detail but move rapidly; head cameras support global context but suffer self-occlusion. Depth and LiDAR add geometry with material and range failure modes. Tactile and force sensing reveal contact after vision becomes least reliable. Compute budgets constrain image resolution, model size, thermal envelope, determinism, and control latency.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Three classes of arm

- **Industrial cobots** (UR5e, xArm) use geared joints with position control inside and expose streaming position, velocity or trajectory interfaces. They are stiff, repeatable and built for long duty cycles.
- **Torque-controlled research arms** (Franka FR3, Kinova Gen3, KUKA LBR iiwa) have a torque sensor in every joint. The controller can regulate force and impedance along the whole arm and detect contact anywhere on it.
- **Low-cost arms** (ViperX, WidowX AI, PiPER, YAM, SO-101) use smart servos or compact brushless actuators with modest gear ratios. They trade precision for price and tolerate being backdriven by an operator, which makes leader-follower teleoperation cheap.

### Common research arms

Manufacturer figures, checked 2026-12-29. "n/p" means not published on the pages opened.

| Arm | DoF, payload, reach | Repeatability | Control interface |
|---|---|---|---|
| Franka FR3 | 7, 3 kg, 855 mm | ±0.1 mm | FCI: 1 kHz joint torque, position, velocity, Cartesian |
| Universal Robots UR5e | 6, 5 kg, 850 mm | ±0.03 mm | RTDE, up to 500 Hz; force/torque sensor at the tool flange |
| UFACTORY xArm 7 | 7, 3.5 kg, 700 mm | ±0.1 mm | Vendor SDK, ROS 2 packages |
| Kinova Gen3 (7-DoF) | 7, 2 kg full range or 4 kg mid-range, 902 mm | 1.0 mm at 2σ (0.1 mm for the 6-DoF version) | Kortex API, 1 kHz low-level including torque |
| Trossen ViperX 300 S | 6, 0.75 kg, 750 mm | 1 mm | Serial servo bus; ALOHA drives it at 50 Hz |
| Trossen WidowX AI | 6, 1.5 kg, 700 mm | 1 mm | Vendor SDK |
| AgileX PiPER | 6, 1.5 kg, 626 mm | ±0.1 mm | CAN bus |
| I2RT YAM | 6, 2 kg nominal, 750 mm | n/p | CAN bus at 1 Mbit/s, joint PD with gravity compensation |
| SO-101 | 5 plus gripper, n/p, n/p | n/p | Six STS3215 serial servos |

In late 2026 Universal Robots lists the UR7e (7.5 kg) where the UR5e used to be. Its reach appears as 850 mm or, under a revised measuring method, 920 mm. Many papers still report the UR5e.

Repeatability is the spread when returning to the same joint command. It says nothing about absolute accuracy, which is usually worse and depends on calibration. The ALOHA paper quotes 5 to 8 mm accuracy for arms whose data sheet states 1 mm repeatability.

### Feeling contact

The joint dynamics with contact are

```math
\tau = M(q)\ddot q + C(q,\dot q)\dot q + g(q) + \tau_f - J(q)^{\top} F_{\mathrm{ext}}.
```

To recover $`F_{\mathrm{ext}}`$ you need a good estimate of $`\tau`$ and of friction $`\tau_f`$. Three options exist:

1. **Link-side joint torque sensors** (Franka, Kinova) measure after the gearbox, so friction largely drops out.
2. **A wrist force/torque sensor** (built into the UR e-Series) is clean at the tool but blind to contact on the forearm.
3. **Motor current** (most low-cost arms) is free but contaminated by gear friction. It detects a collision and little more, unless gear ratios are low.

**Backdrivability** follows from the reflected inertia $`N^2 I_m`$ for gear ratio $`N`$ and rotor inertia $`I_m`$, plus friction. A 100:1 strain-wave gear multiplies rotor inertia by 10,000. A 9:1 planetary multiplies it by 81. High-ratio arms can still feel soft, but only through active torque control, which has limited bandwidth on impact.

### Grippers and hands

- **Parallel jaw** is the default. The Robotiq 2F-85 opens 85 mm and grips with 20 to 235 N. One actuated degree of freedom keeps grasp planning and policy learning simple.
- **Suction** beats jaws on flat, sealed surfaces and fails on porous or wrinkled ones.
- **Multi-finger hands** add in-hand reorientation and tool use. LEAP Hand can be built for about 2,000 USD according to its authors, the Allegro V5 has 16 degrees of freedom, Sharpa's Wave has 22 active and weighs 1.3 kg, and the Shadow hand has 20 actuated and weighs 4.3 kg. Check the mass against the arm payload first.

Hands are contested. They widen the task range and allow use of human video, yet they also multiply the action dimension, occlude the object, and wear faster. For pick, place and simple insertion a good parallel gripper remains the stronger baseline.

### What the arm means for vision

- **Camera on the wrist or outside.** A wrist camera sees the contact region and needs a gripper-to-camera transform. An external camera sees the scene and needs a base-to-camera transform. Bimanual rigs normally use both.
- **Calibration relies on forward kinematics.** With a 1 mm arm, hand-eye calibration cannot be better than the kinematic error that enters it. Use more poses with large rotations, and recalibrate after a collision.
- **Fingers block the view.** ALOHA replaced the stock fingers with see-through ones for this reason. Long, thin fingers and an offset camera help more than higher resolution.
- **Joint limits and singularities restrict viewpoints.** A seventh joint lets the arm move the elbow out of the camera's line of sight without moving the tool.
- **Control rate and camera rate differ by 10 to 30 times.** Interpolate policy targets and keep compliance in the inner loop, as described in [closed-loop robot vision](../08_manipulation_navigation_and_control/07_closed_loop_robot_vision.md).

### Sensible defaults

For contact-rich research with force control, use a Franka-class arm. For large demonstration collection, use two low-cost arms with matched leaders (ALOHA or GELLO style). For a product with tight cycle time, use an industrial cobot with a wrist force sensor.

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

For **Robot Arms and Manipulators**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for robot arms and manipulators, and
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

- [Franka Control Interface documentation](https://frankarobotics.github.io/docs/overview.html)
- [Universal Robots RTDE guide](https://docs.universal-robots.com/tutorials/communication-protocol-tutorials/rtde-guide.html)
- [LeRobot: SO-101 build and calibration](https://huggingface.co/docs/lerobot/so101)
- [I2RT YAM documentation](https://doc.i2rt.com/products/yam)
- [GELLO: A General, Low-Cost, and Intuitive Teleoperation Framework, 2023](https://arxiv.org/abs/2309.13037)
- [LEAP Hand: Low-Cost, Efficient, and Anthropomorphic Hand for Robot Learning, 2023](https://arxiv.org/abs/2309.06440)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
