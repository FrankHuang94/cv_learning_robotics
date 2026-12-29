# Depth Stereo RGB-D

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** Reliable robot behavior depends on calibrated geometry, temporal estimation, uncertainty, fusion, and timing; semantic accuracy alone cannot guarantee a physically valid action. Depth Stereo RGB-D must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Camera Models Calibration](02_camera_models_calibration.md), [Motion and Temporal Perception](04_motion_and_temporal_perception.md), [Knowledge Base Index](../INDEX.md)

## Overview

A robot estimates latent state from partial, noisy, asynchronous observations. Coordinate frames connect camera measurements to bodies, end effectors, maps, and objects. Bayesian filtering, factor graphs, bundle adjustment, and learned estimators trade model bias against data-driven flexibility. Observability is action-dependent: a robot can move its camera, touch an object, or change illumination to resolve ambiguity. Production systems must also timestamp, synchronize, reject outliers, and expose confidence to planning.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Stereo geometry and the square law

After rectification, a point seen by two cameras with baseline $`B`$ and focal length $`f`$ (in pixels) shifts by a disparity $`d`$:

```math
Z=\frac{fB}{d},\qquad \sigma_Z\approx\frac{Z^2}{fB}\,\sigma_d.
```

Matching error is roughly constant in pixels, so depth error grows with the square of distance. Doubling the baseline or the pixel focal length halves it. A longer baseline also raises the minimum range and enlarges the region that only one camera sees.

**Worked example.** The [RealSense tuning guide](https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance/) describes the D435 at 848 px width, 90 degrees horizontal field of view, 50 mm baseline and 0.08 px subpixel noise. Then $`f=424\ \mathrm{px}`$ and $`fB=21.2\ \mathrm{px\,m}`$. The D455 has a [95 mm baseline](https://www.realsenseai.com/product-family/450-series/) and an 87 degree field of view, so $`fB\approx 42.4\ \mathrm{px\,m}`$.

| Distance | D435 depth noise | D455 depth noise | D435 bias from 0.05 px |
|---|---|---|---|
| 0.5 m | 0.9 mm | 0.5 mm | 0.6 mm |
| 1 m | 3.8 mm | 1.9 mm | 2.4 mm |
| 2 m | 15 mm | 7.5 mm | 9.4 mm |
| 4 m | 60 mm | 30 mm | 38 mm |

These are best-case values for well-textured targets. The last column matters most: averaging frames reduces noise, but a calibration bias stays. The error is also anisotropic. At 2 m the D435 is good to a few millimetres sideways and about 15 mm along the ray, so a grasp planner should use a covariance stretched along the viewing direction.

### How the sensor families work

- **Passive stereo** matches natural texture. It works outdoors and at any range the baseline allows, and it fails on blank walls.
- **Active infrared stereo** projects a dot pattern to add texture. The pattern needs no calibration, several cameras can share a scene, and in sunlight the camera falls back to passive stereo.
- **Structured light** projects known coded patterns and triangulates between projector and camera. It is the most precise option at short range. It needs a static scene during the pattern sequence and suffers from strong ambient light.
- **Indirect time of flight (iToF)** sends modulated light and measures the phase shift.
- **Direct time of flight (dToF)** times individual pulses with fast detectors. One centimetre of depth is 67 ps of round-trip time.
- **LiDAR** is dToF or frequency-modulated ranging with scanned or arrayed beams, built for tens of metres.

For iToF, depth follows from the phase $`\varphi`$ and wraps at half the modulation wavelength:

```math
Z=\frac{c\,\varphi}{4\pi f_{\mathrm{mod}}},\qquad Z_{\max}=\frac{c}{2f_{\mathrm{mod}}}.
```

At 100 MHz the depth is ambiguous every 1.5 m, so cameras combine several frequencies. Light that reaches a pixel by two paths, for example in a concave corner, mixes the phases, and a sharp corner comes out rounded. This multipath error is systematic.

### Comparison

| Sensor type | Published example | Best at | Typical failure |
|---|---|---|---|
| Active stereo | D435: about 4 mm noise at 1 m | Mobile manipulation, 0.2-3 m | Glass, mirrors, repeated texture |
| Structured light | Zivid 2+ MR60: 80 µm point precision, 350-900 mm optimal range, 25-1500 ms capture | Fixed bin picking and assembly | Motion, shiny parts |
| iToF | Azure Kinect: random error up to 17 mm, systematic below 11 mm + 0.1% of distance | Indoor bodies and rooms | Multipath, dark surfaces, sunlight |
| LiDAR | Livox Mid-360: up to 2 cm (1 sigma) at 10 m, 200,000 points/s | Navigation and mapping | Sparse returns on small objects |

The figures come from vendor pages ([Zivid](https://www.zivid.com/compare-and-select-3d), [Microsoft](https://learn.microsoft.com/en-us/previous-versions/azure/kinect-dk/hardware-specification), [Livox](https://www.livoxtech.com/mid-360/specs)) and use different definitions of precision, so compare orders of magnitude only.

### Surfaces that break depth

**Transparent objects** produce two distinct errors, named in [ClearGrasp](https://arxiv.org/abs/1910.02550). Type I is missing depth, usually caused by specular highlights. Type II is a confident wrong value, because light passes through the glass and the sensor reports the background. Type II is the dangerous one, since the point cloud looks complete.

**Mirrors and polished metal** return a virtual scene behind the surface. **Black rubber, dark cloth and hair** return too little infrared light. **Thin wires and object edges** give "flying pixels" that average foreground and background. The [Booster dataset](https://arxiv.org/abs/2206.04671) (CVPR 2022) was built because specular and transparent surfaces remain the main failure of stereo networks.

Common remedies are:

- learned stereo or completion trained on simulated transparent objects, such as [D3RoMa](https://arxiv.org/abs/2409.14365);
- several viewpoints, since a highlight moves with the camera;
- touch, or a guarded move that stops on contact;
- a mask that marks known-bad materials as "unknown" instead of free space.

### Using depth in a robot

- Keep invalid pixels invalid. Hole filling turns "unknown" into a surface, and the RealSense guide itself advises a high-accuracy preset for autonomous robots because false depth is worse than missing depth.
- Erode depth edges by one or two pixels before building a point cloud.
- Register colour to depth with the calibrated extrinsics, and expect parallax holes at close range.
- Test on your own materials. Record the fill rate and the plane-fit error at your working distance for each material class.
- Check the minimum range. For a wrist camera, the last 20 cm of a grasp is often blind.

Defaults: active stereo for general mobile manipulation, structured light for a fixed precision cell, LiDAR with an IMU for navigation. Learned stereo on ordinary camera pairs is now a real alternative indoors. Whether it can replace active sensors on difficult materials is still open, and it costs GPU time that the policy also wants.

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

For **Depth Stereo RGB-D**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for depth stereo RGB-D, and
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

**Foundation models for stereo and depth**

- **FoundationStereo** (NVIDIA, CVPR 2025): zero-shot stereo trained on about one million curated synthetic pairs.
- **Fast-FoundationStereo** (arXiv 2512.11130, CVPR 2026): over ten times faster at similar accuracy, through distillation, architecture search and pruning.
- **Depth Anything 3** (ByteDance Seed, November 2025): predicts consistent depth and camera rays from any number of views with a plain transformer.
- **MapAnything:** produces metric reconstructions from flexible combinations of images and optional geometric inputs.

**Implications for robots**

- For robots with stereo heads, learned stereo is now a realistic replacement for active depth sensors in many indoor settings.
- Failure behavior on transparent, reflective and textureless surfaces must still be measured on the robot's own data.
- Checkpoint licenses differ.

**Update: later 2025 and 2026**

- **Glass remains the hard case.** [GlassBench](https://arxiv.org/abs/2612.22514) (December 2026, single-author preprint) scored 4,510 RealSense images. Of the depth that the L515 returned on glass, 68.6% was wrong, and almost all confident errors were too far away.
- **Models aimed at transparent and shiny objects**
  - [DKT](https://arxiv.org/abs/2512.23705) adapts a video diffusion model for stable depth on glass.
  - [LingBot-Depth](https://arxiv.org/abs/2601.17895) treats missing sensor depth as a mask to fill and releases 3 million RGB-depth pairs.
  - [OptiGeo](https://arxiv.org/abs/2608.29881) (CoRL 2026) is a 30M-parameter monocular model that corrects errors inherited from depth sensors.

**Sources:** [FoundationStereo](https://arxiv.org/abs/2501.09898) · [Fast-FoundationStereo](https://arxiv.org/abs/2512.11130) · [Depth Anything 3](https://arxiv.org/abs/2511.10647) · [MapAnything](https://arxiv.org/abs/2509.13414) · [ARStereo](https://arxiv.org/abs/2612.21621)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Kalman filter | 1960 | estimator | Canonical recursive uncertainty propagation |
| ORB-SLAM3 | 2021 | visual-inertial SLAM | Strong geometry baseline across sensor configurations |
| AprilTag 3 | 2019 | fiducial system | High-reliability calibration and pose reference |
| Factor graphs / GTSAM | 2012 | optimization | Unifies multi-sensor state estimation |
| Semi-Global Matching | 2008 | stereo | Strong classical dense correspondence |
| RAFT-Stereo | 2021 | learned stereo | Iterative high-accuracy disparity estimation |
| FoundationStereo | 2025 | stereo foundation model | Zero-shot stereo depth without per-domain fine-tuning |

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

- [Intel RealSense Stereoscopic Depth Cameras, CVPR Workshops 2017](https://arxiv.org/abs/1705.05548)
- [Tuning RealSense depth cameras for best performance](https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance/)
- [Azure Kinect DK hardware specifications](https://learn.microsoft.com/en-us/previous-versions/azure/kinect-dk/hardware-specification)
- [Open Challenges in Deep Stereo: the Booster Dataset, CVPR 2022](https://arxiv.org/abs/2206.04671)
- [ClearGrasp: 3D Shape Estimation of Transparent Objects, 2019](https://arxiv.org/abs/1910.02550)
- [D3RoMa: Disparity Diffusion-based Depth Sensing, 2024](https://arxiv.org/abs/2409.14365)
- [FoundationStereo: Zero-Shot Stereo Matching, CVPR 2025](https://arxiv.org/abs/2501.09898)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
