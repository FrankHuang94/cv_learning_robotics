# Failure Modes in Robot Perception

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** This problem converts visual evidence into state variables that manipulation, navigation, and interaction policies can use under clutter, occlusion, contact, and time pressure. Failure Modes in Robot Perception must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Human Robot Scene Understanding](09_human_robot_scene_understanding.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot perception tasks should be defined by downstream decision sufficiency, not annotation convenience. Detection without metric pose may be useless for grasping; a perfect mask may omit material, articulation, support, or reachability; a map may be geometrically accurate but stale after interaction. Strong systems combine object-level semantics, dense geometry, temporal tracking, uncertainty, and action-conditioned queries. Evaluation should include closed-loop task success and calibrated failure detection alongside offline accuracy.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Failure taxonomy

| Symptom | Root cause | Run-time detection | Mitigation |
|---|---|---|---|
| Gripper closes behind or through a glass | Refraction returns background depth; highlights leave holes | RGB mask and depth plane disagree; hole ratio inside the mask | Learned stereo, extra views, contact-guarded approach |
| All grasps miss by the same offset | Hand-eye drift or a bumped mount; 0.5° at 0.6 m is 5 mm | Project the known gripper into the image and track the residual | Automatic recalibration, wrist servoing |
| Miss distance grows with speed | Time stamps differ; 50 ms at 0.5 m/s is 25 mm | Cross-correlate image motion with joint velocity | Hardware trigger, delay compensation |
| Robot fetches a wrong object for a missing one | Open-vocabulary scores rank the best match, even a poor one | Presence score, second view, tests with absent objects | Abstain and ask |
| Target jumps to an identical neighbor | Association by appearance after occlusion | Position change larger than physics allows | Motion gating, keep identity in the map |
| Pose flips by 180° | Symmetry, or a hidden handle or label | Two hypotheses with similar scores | Symmetry-aware grasps, new viewpoint |
| Two items lifted as one | Touching objects merged in one mask | Mask volume or lifted weight too large | Push apart, suction on one face |
| Robot searches where the object used to be | Stale map | Camera rays pass through the stored box | Free-space deletion, time stamps |
| Robot stops for nothing | Flying pixels at edges, multipath, steam, dust, a second depth camera | Obstacle appears in one sensor or for few frames | Edge filter, voting over time and sensors |
| Smeared or skewed image in fast motion | Exposure and rolling shutter; 10 ms at 1 m/s is 10 mm | Gyro rate, sharpness score | Short exposure, more light, global shutter |
| Policy collapses after a camera or lamp was moved | Visual shortcut in training data | Embedding distance to training data | Vary viewpoints in training, fix the mount |
| Robot continues after dropping the object | No check of the result | Gripper width, force, image after the action | Explicit verification and retry |

### Documented cases

- **Lost history after relabeling (Uber test vehicle, Tempe, March 2018).** The NTSB report shows that the system detected the pedestrian 5.6 s before impact. Her label then alternated between vehicle, other and bicycle. Each change discarded the tracking history, so the system predicted a static object or motion within the neighboring lane. *Lesson:* keep motion state independent of class labels.
- **Wrong contact location (Cruise, San Francisco, October 2023).** Another car had thrown a pedestrian into the robotaxi's path. The engineering analysis found that its object-detection lidar saw only her raised leg just before impact. The system classified the collision as a side impact and pulled over instead of making an emergency stop, dragging her about 20 feet. *Lesson:* after any unexplained contact, the safe default is to stay still.
- **A long tail (OK-Robot, homes, 2024).** The three most frequent causes were a wrong object from memory (9.3% of trials), a difficult grasp pose (8.0%) and hardware faults (7.5%). No single fix would have removed most failures.
- **Hidden shortcuts (LIBERO-Plus, 2025).** Vision-language-action models that scored about 95% fell below 30% under modest changes of camera viewpoint and initial robot pose.

### Run-time monitors

**Consistency checks** cost little and need no training. For a tracked state with prediction $`\hat{x}`$ and measurement $`z`$, test the normalized residual:

```math
d^2=(z-h(\hat{x}))^\top S^{-1}(z-h(\hat{x}))
```

For a three-dimensional position, $`d^2>11.3`$ should occur in only 1% of cases if the error model is right. A rising average means that calibration, timing or the noise model has changed. The same idea applies to depth against a rendered model, and to vision against gripper width.

**Learned monitors** watch the policy:

- FAIL-Detect trains on successful runs only and sets a time-varying threshold by conformal prediction.
- SAFE reads the internal features of a vision-language-action model and predicts failure on tasks it was not trained on. It needs examples of failed runs.
- Sentinel combines two detectors: inconsistency between successive action chunks, and a vision-language model that asks whether the task progresses. The second one catches policies that are confidently wrong.

Conformal guarantees hold when deployment data resemble the calibration data. A new site breaks that assumption, so recalibrate there. Judge a monitor by warning time before damage and by false alarms per shift. At 500 episodes per day, a 1% false-alarm rate means five needless stops.

### Three quick field tests

1. **Repeat:** approach one fixed target 20 times. A constant offset points to calibration, scatter points to perception noise.
2. **Change speed:** run the same motion at 25% and 100%. An offset that scales with speed points to timing.
3. **Change distance:** measure at 0.4, 0.8 and 1.2 m. Error that grows linearly points to rotation or intrinsics. Quadratic growth points to stereo or structured-light depth.

### Settled and open

It is settled that networks report high confidence on unfamiliar input, so their own score is a weak alarm. Independent physical checks remain the best value. Open questions are how early learned monitors can warn before contact, and how to compare them, since each paper defines failure and detection time differently.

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

For a perception output $`y=f_\theta(o)`$, the correct objective is not merely
$`\ell(y,y^\star)`$ but expected downstream regret:

```math
\mathcal{R}(\theta)=\mathbb{E}\left[
J(\pi^\star,x)-J(\pi(f_\theta(o)),x)\right].
```

This exposes why annotation metrics can be misleading. A small mask error on a
background pixel may be irrelevant, while a similar error at a grasp contact,
door edge, or traversability boundary changes the feasible action set. Research
should therefore report both task-native perception metrics and decision-aware
metrics that weight errors by their physical consequence.

For **Failure Modes in Robot Perception**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for failure modes in robot perception, and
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

- **Navigation models in the field.** [Five published navigation models](https://arxiv.org/abs/2603.25937) collided often on real robots, confused similar places, and degraded under motion blur and sun glare.
- **Depth on glass.** Of the depth values one sensor returned on glass, [68.6% were wrong](https://arxiv.org/abs/2612.22514) (single-author preprint).
- **Attention without correct action.** Six VLAs [reached for the location seen in training although their attention followed the moved object](https://arxiv.org/abs/2611.32206). A saliency map therefore does not prove that a policy uses what it looks at.
- **Tactile faults.** [Injected sensor faults](https://arxiv.org/abs/2612.24575) lowered success by 8.5-41.2% in simulation, sometimes below a policy without touch.

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Mask R-CNN | 2017 | instance segmentation | Established strong object masks for manipulation pipelines |
| DenseFusion | 2019 | 6D pose | Fused RGB and depth at pixel level |
| Contact-GraspNet | 2021 | grasp perception | Generated collision-aware 6-DoF grasps in clutter |
| Grounded SAM | 2023 | open-vocabulary segmentation | Composed language grounding with segmentation |
| SAM 2 | 2024 | video segmentation | Promptable segmentation with streaming memory for real-time video |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| YCB-Video | 6D object pose | ADD-S, AUC | Tests cluttered tabletop pose |
| GraspNet-1Billion | 6-DoF grasping | AP under friction thresholds | Large-scale cluttered grasp evaluation |
| BEHAVIOR-1K | interactive household tasks | task success | Evaluates state changes and long-horizon perception |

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

- [NTSB report HAR-19/03 on the Tempe collision, 2019](https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf)
- [Quinn Emanuel and Exponent report on the Cruise accident, 2024](https://assets.ctfassets.net/95kuvdv8zn1v/1mb55pLYkkXVn0nXxEXz7w/9fb0e4938a89dc5cc09bf39e86ce5b9c/2024.01.24_Quinn_Emanuel_Report_re_Cruise.pdf)
- [LIBERO-Plus: In-depth Robustness Analysis of VLA Models, 2025](https://arxiv.org/abs/2510.13626)
- [Can We Detect Failures Without Failure Data? (FAIL-Detect), RSS 2025](https://arxiv.org/abs/2503.08558)
- [SAFE: Multitask Failure Detection for VLA Models, NeurIPS 2025](https://arxiv.org/abs/2506.09937)
- [Unpacking Failure Modes of Generative Policies (Sentinel), CoRL 2024](https://arxiv.org/abs/2410.04640)
- [Introspective Perception: Learning to Predict Failures in Vision Systems, IROS 2016](https://arxiv.org/abs/1607.08665)
- [A Gentle Introduction to Conformal Prediction, 2021](https://arxiv.org/abs/2107.07511)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
