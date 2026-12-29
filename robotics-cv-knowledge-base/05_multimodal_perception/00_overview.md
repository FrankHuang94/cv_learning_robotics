# Overview

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Vision is informative before contact, but touch, force, proprioception, depth, and language resolve ambiguities that RGB alone cannot observe. Overview must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [RGB Depth Tactile Proprioception](01_rgb_depth_tactile_proprioception.md), [Knowledge Base Index](../INDEX.md)

## Overview

Multimodal fusion requires alignment in space, time, and semantics. Early fusion exposes cross-modal interactions but is sensitive to calibration and missing sensors; late fusion is modular but can discard fine correspondences; token-level fusion is flexible but computationally expensive. Tactile signals are local and contact-triggered, proprioception is high-rate but indirect, and language supplies task priors rather than physical truth. Robust systems model modality reliability and train with sensor dropout.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### What each modality measures

The numbers below are for common example hardware and set the scale; they are not limits of the modality.

| Modality | What it observes and its usual role | Rate and range | Characteristic failure |
|---|---|---|---|
| RGB camera | Texture, colour, category. Finds objects and feeds VLM and VLA backbones | 30-60 Hz; no metric scale from a single view | Occlusion by the gripper, low light, motion blur |
| Active stereo depth ([RealSense D435](https://www.realsenseai.com/product-family/430-series/)) | Metric surfaces. Grasp and collision geometry | Up to 90 Hz; best at 0.3-3 m, vendor error below 2% at 2 m | Glass, mirrors, black or thin parts, holes at object edges |
| 3D LiDAR ([Livox Mid-360](https://www.livoxtech.com/mid-360/specs)) | Long-range geometry. Mapping and localization | 10 Hz; 40 m at 10% reflectivity, 2 cm (1 sigma) at 10 m | Too sparse for small objects and grasping |
| Event camera | Changes in log brightness. Fast tracking | Asynchronous, sub-millisecond | Silent when nothing moves, noisy in the dark |
| Joint encoders and torques | The robot's own configuration and load. Closes the control loop | About 1 kHz on research arms | Friction and model error corrupt external-force estimates |
| Wrist force/torque | Net wrench at the tool. Insertion, polishing, contact detection | Hundreds of Hz to 1 kHz | Sees tool weight and inertia; cannot tell where contact is |
| Fingertip tactile | Local contact shape, shear, slip | 25-60 Hz optical, 100-400 Hz magnetic; only in contact | Wear, variation between sensor copies |
| Contact microphone | Vibration from impact, sliding, pouring | Tens of kHz | Motor and ambient noise |
| Language | Goal, referent, constraints | Once per task or correction | Ambiguity, reference to things that are absent |

Vision is long-range and precedes contact. Force and touch exist only during contact, which is often a small part of an episode. That asymmetry drives most design problems in this section.

### Where to fuse

- **In a state estimator.** A Kalman filter or factor graph is the right tool when the measurement model is known, as for encoders, IMU, LiDAR and fiducials. See [Sensor Fusion](../02_robot_perception_foundations/06_sensor_fusion.md).
- **At the input.** Signals are placed in one geometric frame before encoding. [3D-ViTac](https://arxiv.org/abs/2410.24091) turns taxels into 3D points and merges them with the camera point cloud. This needs good extrinsics and kinematics.
- **At the token level.** Each modality becomes tokens and a transformer attends across them. It handles missing inputs well and needs the most data.
- **At the feature or policy level.** Separate encoders are concatenated, or separate policies are combined with learned weights. Modules can be replaced one at a time.
- **By rate.** A slow network plans from images while a fast one corrects from touch. [Reactive Diffusion Policy](https://arxiv.org/abs/2503.02881) (RDP) plans at 1-2 Hz and corrects at more than 20 Hz.

The fusion point can decide the result. In the ablation of [ForceVLA](https://arxiv.org/abs/2505.22159), the baseline reached 45% success. Injecting force into the pretrained VLM through a mixture-of-experts layer gave 0%, concatenating it after the VLM gave 60%, and mixture-of-experts fusion after the VLM gave 80%. The authors attribute the collapse to disturbed pretrained features. For a pretrained backbone, adding new signals after it is the safer default.

### When an extra modality does not help

- **Joint training is harder to optimize.** On Kinetics video classification, [Wang et al.](https://arxiv.org/abs/1905.12681) measured 72.6% top-1 for RGB alone, 71.4% for RGB plus audio, and 70.0% for RGB, optical flow and audio together. Modalities overfit at different rates, so one learning schedule suits none of them.
- **The loop is too slow to use the signal.** On a peeling task RDP reports scores of 0.44 for a vision-only diffusion policy and 0.39-0.41 after adding tactile input to the same chunked policy. The score rose to 0.90 only when tactile input drove a fast correction loop.
- **The signal is redundant.** A wrist camera that sees the contact and a compliant gripper may already solve the task.
- **The signal is rare.** Networks learn to ignore inputs that are nearly constant; see [RGB, Depth, Tactile and Proprioception](01_rgb_depth_tactile_proprioception.md).

A quick test uses three numbers: the best single-modality policy, the fused policy, and the fused policy when the new channel is replaced by a recording from another episode. If the last two match, the policy ignores the sensor.

### Sensible defaults

- **Pick and place:** one external and one wrist camera, end-effector pose, gripper width.
- **Insertion, wiping, assembly:** add wrist force/torque or joint-torque estimates, with a control loop fast enough to react.
- **Fragile, occluded or in-hand tasks:** add fingertip tactile sensing.
- **Mobile bases:** LiDAR or stereo depth with an IMU.
- **Objects moving at several metres per second:** consider an event camera.

### Settled and contested

It is settled that touch and force carry information that images lack after contact, and that timing errors can cancel the benefit. Three questions remain open:

- whether explicit depth is still needed once RGB policies are trained on enough data;
- where new signals should enter a pretrained VLA;
- whether giving a policy its own joint state helps or harms generalization.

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
| CLIP | 2021 | vision-language model | Provides open-vocabulary semantic priors |
| GelSight | 2009 | tactile sensor | Captures high-resolution contact geometry |
| 3D-ViTac | 2024 | visuotactile policy | Fuses dense touch and vision in one 3D representation for bimanual manipulation |
| Grounding DINO | 2023 | open-set detector | Grounds free-form text in images |
| DINOv3 | 2025 | self-supervised backbone | Frozen dense features rival specialized models |
| SAM 3 | 2025 | concept segmentation | Segments and tracks every instance of a text or exemplar concept |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| Touch and Go | visuotactile learning | material classification and touch prediction | Pairs in-the-wild vision and touch |
| Ego4D | egocentric video | task-specific metrics | Provides first-person temporal priors |
| ObjectFolder 2.0 | multisensory objects | scale, contact, and shape error | Models vision, audio, and touch for 1,000 virtual objects |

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

- [What Makes Training Multi-Modal Classification Networks Hard?, CVPR 2020](https://arxiv.org/abs/1905.12681)
- [Making Sense of Vision and Touch, ICRA 2019](https://arxiv.org/abs/1810.10191)
- [Reactive Diffusion Policy: Slow-Fast Visual-Tactile Policy Learning, RSS 2025](https://arxiv.org/abs/2503.02881)
- [ForceVLA: Force-aware MoE for Contact-rich Manipulation, NeurIPS 2025](https://arxiv.org/abs/2505.22159)
- [3D-ViTac: Learning Fine-Grained Manipulation with Visuo-Tactile Sensing, CoRL 2024](https://arxiv.org/abs/2410.24091)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
