# Sensor Suites

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Embodiment determines observability, action space, control rate, data compatibility, and which visual errors become dangerous. Sensor Suites must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Mobile Robots and Navigation Stacks](03_mobile_robots_and_navigation_stacks.md), [Compute Latency and Deployment](05_compute_latency_and_deployment.md), [Knowledge Base Index](../INDEX.md)

## Overview

Hardware is part of the learning problem. Camera placement trades field of view against occlusion and calibration stability; wrist cameras provide local detail but move rapidly; head cameras support global context but suffer self-occlusion. Depth and LiDAR add geometry with material and range failure modes. Tactile and force sensing reveal contact after vision becomes least reliable. Compute budgets constrain image resolution, model size, thermal envelope, determinism, and control latency.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

Fusion should be reliability-aware rather than simple concatenation. RGB contributes texture and semantics; depth or LiDAR adds range; tactile and force reveal local contact; proprioception supplies kinematic context; IMU stabilizes motion estimation. Calibration, timestamp error, unequal sampling rates, and missing modalities can dominate network architecture. Training with modality dropout and explicit uncertainty is therefore essential.

## Topic Notes

### Choosing a camera

**Shutter.** A global shutter exposes all rows at once. A rolling shutter reads rows in sequence, so rotation at $`\omega`$ shears the image by about $`f\,\omega\,t_r`$ pixels over readout time $`t_r`$. With $`f = 600`$ px, 1 rad/s and 30 ms the shear is 18 pixels. Use global shutter on wrists, heads and vehicles. Rolling shutter is acceptable for a static scene camera, and usually has better low-light quality per dollar.

**Field of view and resolution** trade against each other through the focal length in pixels, $`f = W / (2\tan(\mathrm{HFOV}/2))`$. An object of size $`s`$ at distance $`Z`$ covers $`f s / Z`$ pixels. A 5 mm screw head at 0.5 m seen by a 640-pixel, 87-degree camera covers 3.4 pixels, too few for reliable detection. Many policies downsample to 224 pixels, which makes this three times worse. Move the camera closer or crop before buying megapixels.

**Baseline.** Stereo depth noise is $`\sigma_Z = Z^2 \sigma_d / (fB)`$. Doubling the baseline halves the noise and roughly doubles the minimum distance. Wrist cameras need short baselines, navigation needs long ones.

**Exposure, sync and link.** Fix exposure and white balance when training policies. Hardware trigger all cameras that feed one estimate. USB is convenient on a bench. GMSL links suit moving robots with long cables.

### Placement patterns

- **External, fixed.** Stable background and one calibration. Arms occlude the scene. DROID uses two adjustable ZED 2 cameras beside the arm, plus a ZED Mini on the wrist.
- **Wrist.** Close view of contact, small depth error, strong motion. Offset it so that both fingertips and the object below them are visible.
- **Top-down.** Best for bins and trays.
- **Head stereo.** Human-like view that matches teleoperation headsets and egocentric video.
- **ALOHA layout.** Two wrist cameras, one front, one top, all ordinary webcams at 480 by 640. It remains the common starting point for bimanual learning.

### Sensors compared

Manufacturer figures, checked 2026-12-29:

| Sensor | Key specifications | Good for | Weak point |
|---|---|---|---|
| RealSense D405 (stereo) | 7 to 50 cm, 87 by 58 degrees, global shutter, up to 90 fps, 60 g | Wrist, close grasping | No projector: needs texture |
| RealSense D435 (active stereo) | 50 mm baseline, under 2% error at 2 m | General indoor use | Noise beyond 2 to 3 m |
| RealSense D455 (active stereo) | 95 mm baseline, 0.6 to 6 m, under 2% at 4 m, IMU | Mobile bases | Blind close up |
| ZED X (passive stereo) | 120 mm baseline, 2 x 1920 by 1200 at 60 fps, global shutter, GMSL2, IP67 | Outdoor, vehicles, humanoid heads | Depth computed on the host GPU |
| Orbbec Femto Bolt (time of flight) | 0.25 to 5.46 m, up to 120 degrees, error under 11 mm + 0.1% | Indoor scenes, blank walls | Sunlight, multipath in corners |
| Livox Mid-360 (LiDAR) | 360 by 59 degrees, 40 m at 10% reflectivity, 265 g | Mapping, legged robots | Sparse, non-repeating pattern |
| Ouster OS1, Rev8 (LiDAR) | 90 m at 10%, 45 degrees vertical, up to 128 channels | Outdoor vehicles | Cost, size |
| GelSight Mini (optical tactile) | 8 MP camera, 25 fps | Texture, slip, fine geometry | Slow, gel wears |
| ATI Mini45 (six-axis force/torque) | ±580 N lateral, ±20 Nm, 92 g | Insertion, polishing | Drift, overload |
| Bosch BMI088 (IMU) | Gyro noise 0.014 deg/s/√Hz, offset ±1 deg/s | Drones, legged robots | Bias must be estimated |

### What each modality measures

- **Active stereo** projects infrared texture, so it works on blank walls. The pattern is weak in sunlight and vanishes on black or shiny surfaces.
- **Time of flight** measures phase or arrival time. Its noise grows more slowly with distance than stereo. Light that bounces twice bends inside corners.
- **Structured light** (industrial 3D cameras) reaches sub-millimeter accuracy on static parts and needs a still scene.
- **Glass and clear plastic** defeat all three. Learned stereo or depth completion helps; see [depth, stereo and RGB-D](../02_robot_perception_foundations/03_depth_stereo_rgbd.md).
- **Tactile.** Camera-based gels give images of the contact patch and suit pretrained vision networks. Meta's Digit 360 research fingertip reports spatial features down to 7 µm and normal-force resolution near 1 mN. Magnetic skins such as AnySkin are thin and replaceable, with far lower spatial detail.
- **Force/torque.** Put the sensor between wrist and tool, subtract the tool's gravity load as the arm rotates, and re-zero often.
- **IMU.** Integrating white gyro noise $`N`$ for time $`t`$ gives an angle error $`N\sqrt{t}`$: 0.11 degrees after one minute for the BMI088. An uncorrected 1 deg/s offset gives 60 degrees in the same minute. Bias estimation matters far more than noise.

### Settled and contested

Settled: wrist cameras help manipulation policies, and an IMU helps any moving camera. Contested: whether policies need depth input at all. Several strong VLAs use RGB only, since depth sensors fail on shiny and clear objects and pretrained encoders expect RGB. Explicit depth still wins for collision avoidance and for small datasets.

### Starter kit

One global-shutter stereo camera for the scene, one close-range camera on each wrist, joint encoders, and a wrist force/torque sensor if the task has insertion. Add LiDAR when the base moves, and tactile when slip or fit is the failure you observe.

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

For **Sensor Suites**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for sensor suites, and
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

- [RealSense: tuning depth cameras for best performance](https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance)
- [Stereolabs: how stereo depth works and its limits](https://docs.stereolabs.com/docs/development/zed-sdk/modules/depth-sensing)
- [GelSight: High-Resolution Robot Tactile Sensors for Estimating Geometry and Force, Sensors 2017](https://doi.org/10.3390/s17122762)
- [Digitizing Touch with an Artificial Multimodal Fingertip (Digit 360), 2024](https://arxiv.org/abs/2411.02479)
- [AnySkin: Plug-and-play Skin Sensing for Robotic Touch, 2024](https://arxiv.org/abs/2409.08276)
- [Livox Mid-360 specifications](https://www.livoxtech.com/mid-360/specs)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
