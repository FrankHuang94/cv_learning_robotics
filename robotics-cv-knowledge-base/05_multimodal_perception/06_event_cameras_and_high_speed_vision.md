# Event Cameras and High Speed Vision

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Vision is informative before contact, but touch, force, proprioception, depth, and language resolve ambiguities that RGB alone cannot observe. Event Cameras and High Speed Vision must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Documentation of Scene Memory](05_documentation_of_scene_memory.md), [Knowledge Base Index](../INDEX.md)

## Overview

Multimodal fusion requires alignment in space, time, and semantics. Early fusion exposes cross-modal interactions but is sensitive to calibration and missing sensors; late fusion is modular but can discard fine correspondences; token-level fusion is flexible but computationally expensive. Tactile signals are local and contact-triggered, proprioception is high-rate but indirect, and language supplies task priors rather than physical truth. Robust systems model modality reliability and train with sensor dropout.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

Event cameras asynchronously report brightness changes with microsecond-scale temporal resolution, high dynamic range, and little motion blur. They suit high-speed interception, drone flight, and visual servoing, but require new representations, calibration, fusion, and benchmarks. Most foundation models assume frames, so event-to-token pretraining and low-power deployment remain open.

## Topic Notes

### How events are generated

Each pixel works on its own. It remembers the log intensity $`L=\log I`$ at its last event and fires when the change reaches a contrast threshold $`C`$:

```math
\Delta L(\mathbf{x}_k,t_k) = L(\mathbf{x}_k,t_k) - L(\mathbf{x}_k,t_k-\Delta t_k) = p_k\,C, \qquad p_k\in\{+1,-1\}
```

An event is the tuple $`(\mathbf{x}_k, t_k, p_k)`$. Under constant lighting, moving edges cause the change:

```math
\Delta L \approx -\nabla L\cdot \mathbf{v}\,\Delta t
```

An edge parallel to its own motion therefore produces nothing, and neither does a static scene. An edge with a 2:1 brightness ratio and a threshold of 0.25 gives $`\ln 2/0.25\approx 2.8`$, so about two events per pixel.

The gain is easy to estimate. An object crossing at 10 m/s and 3 m distance moves about 1,850 pixels per second in a camera with a 554-pixel focal length. A 10 ms exposure smears it over 18 pixels. A sensor latency of 1 ms corresponds to under 2 pixels.

### Sensor specifications

| Sensor | Resolution | Latency | Dynamic range |
|---|---|---|---|
| [Sony/Prophesee IMX636](https://www.prophesee.ai/event-based-sensor-imx636-sony-prophesee/) | 1280×720 | Below 100 µs at 1,000 lux; below 1,000 µs at 5 lux | Above 86 dB, or above 120 dB counted from the low-light cut-off |
| [iniVation DVXplorer](https://inivation.com/wp-content/uploads/2023/11/2023-11-iniVation-devices-Specifications.pdf) | 640×480 | Below 1 ms typical | About 90-110 dB |
| [iniVation DAVIS346](https://inivation.com/wp-content/uploads/2023/11/2023-11-iniVation-devices-Specifications.pdf) | 346×260, plus frames | Below 1 ms typical | About 120 dB for events, 55 dB for its frames |

All values are from the vendors. Latency grows tenfold in dim light, and two dynamic-range definitions give very different numbers for one chip. Compare data sheets with care.

### Representations

| Representation | Keeps | Loses | Typical use |
|---|---|---|---|
| Event frame (counts per pixel) | Edges | Timing inside the window | Reusing image networks |
| Time surface (time of last event per pixel) | Recency and direction of motion | Older events; suffers in dense texture | Corners, tracking, stereo |
| Voxel grid ($`B`$ time bins) | Coarse timing | Exact timing | Optical flow, odometry, detection |
| Raw events (spiking, graph or point networks) | Everything | Mature tooling and pretrained weights | Low-power research |

The [voxel grid](https://arxiv.org/abs/1812.08156) spreads each event over neighbouring time bins:

```math
V(x,y,b) = \sum_k p_k \max\big(0, 1-|b-t_k^*|\big), \qquad t_k^* = (B-1)\frac{t_k-t_1}{t_N-t_1}
```

with the sum over the events at pixel $`(x,y)`$. It is the usual default for learned methods.

### Contrast maximization

[Gallego et al. (2018)](https://arxiv.org/abs/1804.01306) estimate motion without frames or training. Warp events to a reference time under candidate motion $`\theta`$, accumulate them, and maximize the variance of the result:

```math
\mathbf{x}_k' = \mathbf{W}(\mathbf{x}_k,t_k;\theta), \quad H(\mathbf{x};\theta)=\sum_k \delta(\mathbf{x}-\mathbf{x}_k'), \quad \theta^*=\arg\max_\theta \mathrm{Var}\big(H(\cdot;\theta)\big)
```

The right motion lines the events up into sharp edges. It works well for rotation, planar motion and local flow. With warps that can contract, such as zoom, all events may pile onto a few pixels and give a false maximum. This is [event collapse](https://arxiv.org/abs/2207.04007), and it calls for regularization.

### Main algorithms

- **Reconstruction:** [E2VID](https://arxiv.org/abs/1906.07165) turns events into video, so that ordinary vision networks can be applied.
- **Optical flow:** [E-RAFT](https://arxiv.org/abs/2108.10552) cut end-point error by 23% on the MVSEC benchmark.
- **Odometry:** [Ultimate SLAM](https://arxiv.org/abs/1709.06310) fuses events, frames and an IMU, and reports 85% better accuracy than frames with an IMU. [DEVO](https://arxiv.org/abs/2312.09800) uses events only.
- **Detection:** [RVT](https://arxiv.org/abs/2212.05598) reaches 47.2% mAP on the Gen1 automotive set in under 12 ms on a T4 GPU.

### Robot results

| Task | Result | Source |
|---|---|---|
| Quadrotor avoiding fast-moving obstacles | 3.5 ms total latency, relative speed up to 10 m/s | [Falanga et al., 2020](https://doi.org/10.1126/scirobotics.aaz9712) |
| Quadruped catching with a net | 83% at up to 15 m/s from 4 m; 22 throws recorded | [Forrai et al., 2023](https://arxiv.org/abs/2303.17479) |
| Catching ping-pong balls | 81% at up to 13 m/s on a Jetson NX | [EV-Catcher, 2022](https://arxiv.org/abs/2304.07200) |
| Road-user detection with a 20 fps camera plus events | Latency of a 5,000 fps camera at the bandwidth of a 45 fps camera | [Gehrig and Scaramuzza, 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11136662/) |

### Why adoption is limited

- **Most robots do not need it.** Manipulation is slow and often pauses, and a paused scene gives no events. A well-lit global-shutter camera above 100 fps covers many fast tasks.
- **Sensing is one part of the delay.** The benefit appears only when computation and actuators are also fast.
- **The data rate depends on the scene.** Ego-motion over rich texture can flood the link. [Gehrig and Scaramuzza (2022)](https://arxiv.org/abs/2203.14672) found that lower-resolution sensors can do better in low light and at high speed.
- **Pretrained models expect frames.** Converting events to frames allows reuse and gives up part of the timing advantage.
- **Price.** iniVation's [online shop](https://shop.inivation.com/) listed single cameras at €1,400 to €5,900 in December 2026.

### Sensible defaults

Choose an event camera when relative motion exceeds a few metres per second, when lighting changes strongly, or when power is very tight. Pair it with frames and an IMU. Start with a voxel grid and a pretrained recurrent network, and use contrast maximization when training data is missing. Tune the threshold biases on site and check for flicker from LED lamps.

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

For modalities $`o_t^{1:M}`$, fusion estimates
$`p(x_t\mid o_{1:t}^{1:M})`$ while accounting for asynchronous timestamps,
calibration, and modality-dependent failure. Conditional independence is rarely
valid: tactile observations depend on actions and contact, depth failure
correlates with material, and proprioception shares controller latency. A
robust fusion model should expose reliability variables $`r_t^m`$ and degrade
gracefully when one modality is delayed, saturated, absent, or inconsistent.

For **Event Cameras and High Speed Vision**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for event cameras and high speed vision, and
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

**Event vision is beginning to meet foundation models**

- **New benchmarks:** EventBench (arXiv 2511.18448), which evaluates multimodal models on event streams.
- **Datasets:** the MTevent 6D-pose dataset (75 scenes, 16 objects), on which frame-based FoundationPose reaches an average recall of 0.22 with ground-truth masks.
- **Preprints:** 2026 work proposing event-conditioned VLAs, plus representation surveys.

**What is still missing.** Mainstream robot foundation models remain frame-based. The open problems listed above are unchanged: event tokenization, pretraining at scale, and low-power deployment.

**Update: later 2025 and 2026**

- **[Event6D](https://arxiv.org/abs/2603.28045)** (CVPR 2026) tracks new objects at more than 120 FPS from events and depth.
- **[Event-based drone flight](https://arxiv.org/abs/2603.07578)** (CoRL 2026) cuts policy training from 52.4 to 1.9 hours.
- **[1000 Rallies](https://arxiv.org/abs/2606.25620)** (June 2026) labels the state of a table-tennis ball at 1 kHz.

**Sources:** [EventBench](https://arxiv.org/abs/2511.18448) · [MTevent](https://arxiv.org/abs/2505.11282) · [FlashVLA](https://arxiv.org/abs/2612.14717)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| CLIP | 2021 | vision-language model | Provides open-vocabulary semantic priors |
| GelSight | 2009 | tactile sensor | Captures high-resolution contact geometry |
| 3D-ViTac | 2024 | visuotactile policy | Fuses dense touch and vision in one 3D representation for bimanual manipulation |
| Grounding DINO | 2023 | open-set detector | Grounds free-form text in images |
| DINOv3 | 2025 | self-supervised backbone | Frozen dense features rival specialized models |
| SAM 3 | 2025 | concept segmentation | Segments and tracks every instance of a text or exemplar concept |
| E2VID | 2019 | event reconstruction | Reconstructs intensity video from events |
| UltimateSLAM | 2018 | event SLAM | Event-frame-inertial odometry |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| Touch and Go | visuotactile learning | material classification and touch prediction | Pairs in-the-wild vision and touch |
| Ego4D | egocentric video | task-specific metrics | Provides first-person temporal priors |
| ObjectFolder 2.0 | multisensory objects | scale, contact, and shape error | Models vision, audio, and touch for 1,000 virtual objects |
| MVSEC | event-based motion estimation | flow and trajectory error | Synchronized event, frame, IMU, and depth |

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

- [Event-based Vision: A Survey, TPAMI 2020](https://arxiv.org/abs/1904.08405)
- [A Unifying Contrast Maximization Framework for Event Cameras, CVPR 2018](https://arxiv.org/abs/1804.01306)
- [Unsupervised Event-based Learning of Optical Flow, Depth, and Egomotion, CVPR 2019](https://arxiv.org/abs/1812.08156)
- [Low-latency automotive vision with event cameras, Nature 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11136662/)
- [Event-based Agile Object Catching with a Quadrupedal Robot, ICRA 2023](https://arxiv.org/abs/2303.17479)
- [Are High-Resolution Event Cameras Really Needed?, 2022](https://arxiv.org/abs/2203.14672)
- [Recurrent Vision Transformers for Object Detection with Event Cameras, CVPR 2023](https://arxiv.org/abs/2212.05598)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
