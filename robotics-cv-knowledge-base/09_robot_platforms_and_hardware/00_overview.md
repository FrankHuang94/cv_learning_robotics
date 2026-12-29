# Overview

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Embodiment determines observability, action space, control rate, data compatibility, and which visual errors become dangerous. Overview must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Robot Arms and Manipulators](01_robot_arms_and_manipulators.md), [Knowledge Base Index](../INDEX.md)

## Overview

Hardware is part of the learning problem. Camera placement trades field of view against occlusion and calibration stability; wrist cameras provide local detail but move rapidly; head cameras support global context but suffer self-occlusion. Depth and LiDAR add geometry with material and range failure modes. Tactile and force sensing reveal contact after vision becomes least reliable. Compute budgets constrain image resolution, model size, thermal envelope, determinism, and control latency.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Four choices that fix most of the system

1. **Workspace and payload.** Subtract the mass of the hand, the wrist camera and the cables from the rated payload before comparing arms. A 4.3 kg Shadow hand already exceeds the 3 kg payload of a Franka FR3.
2. **Control interface.** The lowest-level command you can stream (joint torque, joint position, or only a trajectory) sets which contact behaviors are possible. Franka accepts torque commands at 1 kHz. A hobby servo bus accepts position targets.
3. **Sensing geometry.** Camera baseline, focal length and working distance fix the depth error before any learning starts.
4. **Existing data.** A policy pretrained on your embodiment needs less new data. DROID was collected with Franka arms, two ZED 2 cameras and a wrist ZED Mini. ALOHA data assume two 6-DoF arms with parallel grippers and four webcams. Copying a known rig, including its camera placement, is often worth more than a better arm.

### A worked error budget

For an open-loop top-down grasp from a fixed external camera at distance $`Z`$, the lateral and depth errors combine roughly as

```math
\sigma_{\mathrm{grasp}}^2 \approx \sigma_{\mathrm{depth}}^2(Z) + (Z\,\sigma_{\theta})^2 + \sigma_{t}^2 + \sigma_{\mathrm{rep}}^2,
\qquad
\sigma_{\mathrm{depth}} = \frac{Z^2\,\sigma_{d}}{f\,B},
```

where $`\sigma_{\theta}`$ and $`\sigma_{t}`$ are hand-eye rotation and translation errors, $`\sigma_{\mathrm{rep}}`$ is arm repeatability, $`f`$ is the focal length in pixels, $`B`$ the stereo baseline, and $`\sigma_d`$ the subpixel matching noise.

Take a RealSense D435 at 848 pixels wide ($`f \approx 424`$, $`B = 50`$ mm) with $`\sigma_d = 0.08`$, the value used in RealSense's tuning guide. Assume a hand-eye error of 0.2 degrees and 1 mm.

| Setup | Depth term | Rotation term | Total |
|---|---|---|---|
| Camera at 1.0 m, arm repeatability 0.1 mm | 3.8 mm | 3.5 mm | 5.2 mm |
| Camera at 1.0 m, arm repeatability 1 mm | 3.8 mm | 3.5 mm | 5.3 mm |
| Camera at 0.5 m, arm repeatability 1 mm | 0.9 mm | 1.7 mm | 2.4 mm |

Two lessons follow. A tenfold better arm changes almost nothing while the camera dominates. Halving the camera distance halves the total error. This is why wrist cameras and closed-loop correction let imprecise arms do fine work: they shrink $`Z`$ as the gripper approaches and cancel the constant part of the calibration error.

### What a platform costs

List prices seen on vendor pages on 2026-12-29, without tax, shipping or computer:

| Tier | Example and price | What it is suited to |
|---|---|---|
| Learning kit | SO-101 leader and follower: about 230 USD of parts | Teaching, first imitation-learning runs, light objects |
| Research arm, low cost | YAM 2,999 USD; WidowX AI from 4,546 USD; xArm series from 5,299 USD | Data collection at scale, tabletop policies |
| Mobile manipulator | Stretch 4: 29,950 USD | Homes, semantic navigation, assistive tasks |
| Humanoid | Unitree G1 from 13,500 USD | Locomotion and whole-body research |

Read the small print. Unitree's comparison table lists secondary development (programming access) only for the G1 EDU version, whose price is on request. Franka, Universal Robots and most humanoid makers quote on request. The arm is rarely the full cost: cameras, mounts, a safety stop, spares and a GPU workstation follow.

### A sensible order of decisions

Start from the task tolerance and the objects, choose the gripper, then the camera and its distance, then the arm that carries both, and the base last. Teams that begin with the robot usually discover too late that the head camera cannot see the fingers or that the payload is used up by the hand.

- **Fixed, repetitive, tight tolerance:** industrial cobot, structured-light or close-range stereo camera, classical calibration.
- **Many tasks, moderate tolerance, learning-based:** two low-cost or research arms, wrist cameras plus one scene camera, a teleoperation leader.
- **Navigation first:** wheeled base with a LiDAR or stereo ring, arm added later.
- **Stairs or human-shaped workspaces:** legged base or humanoid, with the reliability cost that comes with balance.

The notes in this directory cover each choice: [arms](01_robot_arms_and_manipulators.md), [humanoids](02_humanoid_platforms.md), [mobile bases](03_mobile_robots_and_navigation_stacks.md), [sensors](04_sensor_suites.md) and [compute](05_compute_latency_and_deployment.md).

### Contested points

- **Cheap versus precise arms.** ALOHA showed that arms with 5 to 8 mm accuracy can do fine bimanual tasks when a policy closes the loop through cameras. Whether this holds for insertion at sub-millimeter clearance without force sensing is still open.
- **Humanoid versus wheels plus two arms.** On flat floors a wheeled base is simpler, cheaper and has no fall risk. The humanoid argument rests on stairs, narrow spaces and the reuse of human motion data.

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

- [DROID: robot platform and dataset, 2024](https://droid-dataset.github.io/)
- [RealSense: tuning depth cameras for best performance](https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance)
- [Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware (ALOHA), 2023](https://arxiv.org/abs/2304.13705)
- [Unitree G1 specifications and version comparison](https://www.unitree.com/g1/)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
