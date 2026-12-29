# Perception for Manipulation

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Perception becomes useful only when it closes the loop: selecting goals, constraining plans, detecting contact and progress, and triggering recovery. Perception for Manipulation must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Overview](00_overview.md), [Perception for Mobile Navigation](02_perception_for_mobile_navigation.md), [Knowledge Base Index](../INDEX.md)

## Overview

Manipulation emphasizes pose, affordance, contact, and object-state change; navigation emphasizes localization, free space, semantics, and persistent memory. Long-horizon behavior needs both fast reactive feedback and slower task-level reasoning. Open-loop action chunks improve throughput but accumulate model error; fully reactive control can be myopic and computationally expensive. Practical systems mix learned visuomotor policies, geometric constraints, skill libraries, and explicit monitors.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Phases and what each must know

One pick-and-place passes through phases with very different perception needs. The accuracy column gives working estimates for hand-sized objects and a parallel-jaw gripper. The real tolerance follows from the task, for example half of the gap between gripper opening and object width.

| Phase | Question for perception | Working accuracy | Typical source |
|---|---|---|---|
| Search | Which object, and is it hidden? | 2 to 5 cm | Scene camera, open-vocabulary detector |
| Approach | Where are the obstacles? | 1 to 2 cm | Scene depth, point cloud |
| Pre-contact | Where is the grasp in the gripper frame? | 2 to 5 mm, a few degrees | Wrist camera, refined object pose |
| Contact | Did the fingers touch, and is the object slipping? | Force threshold within tens of ms | Gripper current, force/torque, tactile |
| Transport | How does the object sit in the hand? | 5 to 10 mm | In-hand view, joint encoders |
| Place or insert | Where is the held part relative to its target? | 5 mm on a shelf, the clearance for insertion | Wrist camera, then force |
| Verify | Did the intended change happen? | Yes or no, with few false positives | Any unobstructed view |

[kPAM](https://arxiv.org/abs/1903.06684) shows how sharply tolerance decides success. The same keypoint pipeline hung regular mugs on a rack in 100% of trials and small-handled mugs in 50%, where the total error allowed was about 1 to 1.5 cm. The authors blame object motion while the fingers close, an error that arises after the last image.

### Error budget

Independent errors add in quadrature:

```math
\sigma_{\text{total}}^2 = \sigma_{\text{calib}}^2 + \sigma_{\text{pose}}^2 + \sigma_{\text{grasp}}^2 + \sigma_{\text{robot}}^2
```

With 2 mm from calibration, 2 mm from pose, 3 mm from grasp slip and 1 mm from the arm, the total is 4.2 mm. That is enough for a bowl on a table and about eight times too large for a peg with 0.5 mm of clearance. Improving only the pose estimator to zero error still leaves 3.7 mm. Tight fits need compliance, a search motion or tactile feedback as well.

Depth noise from stereo grows with the square of distance:

```math
\sigma_Z \approx \frac{Z^2}{f\,b}\,\sigma_d
```

For a RealSense D435 (50 mm baseline, focal length about 674 pixels at 1280 pixels width) and a disparity error of 0.1 pixel, this gives 0.7 mm at 0.5 m, 3 mm at 1 m and 12 mm at 2 m. The [vendor's tuning guide](https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance/) expects below 0.1 pixel only on well-textured targets. On glass the reading is often wrong altogether: [ClearGrasp](https://arxiv.org/abs/1910.02550) raised parallel-jaw success on transparent objects from 12% to 72% by reconstructing their depth.

### Wrist camera or fixed camera

- **Fixed camera.** It sees the whole scene and does not move, but the arm blocks the view near contact. An extrinsic rotation error of 1 degree at 1 m shifts the target by 17 mm.
- **Wrist camera.** The same 1 degree at 0.2 m costs 3.5 mm, and the error shrinks as the hand approaches. It sees little of the scene, may blur, can be blocked by a held object, and loses depth when too close. The D435 needs about 20 cm; the [D405](https://www.realsenseai.com/products/d405/) is specified for 7 to 50 cm.

[Hsu et al.](https://arxiv.org/abs/2203.12677) (ICLR 2022) compared the two views for learned grasping. The wrist view cut out-of-distribution failures by 92 to 100% in simulation and 45% on a real robot, provided the task was visible from the hand. When it was not, a third-person view was necessary but hurt generalization. Common practice follows from this: [DROID](https://arxiv.org/abs/2403.12945) uses two external stereo cameras and one on the wrist, and ALOHA uses a front, a top and two wrist cameras.

### Detecting success

- **Gripper state.** After closing, a width above the empty-hand value means something is held. This is nearly free and misses wrong objects and bad poses.
- **Force signature.** A snap, a hard stop or the added weight confirms insertion or lifting.
- **Geometric test.** The estimated object pose lies in the goal region.
- **Learned detector.** [Du et al.](https://arxiv.org/abs/2303.07280) (2023) fine-tuned a 3B vision-language model on gear tasks. It reached 94 to 96% balanced accuracy on insertion and 82 to 87% on removal. With a new camera viewpoint it lost 4 to 8 points, while task-specific detectors lost 11 to 48.

False positives cost more than false negatives, because the robot continues from a state that does not exist. Check after motion has stopped, and combine two independent signals.

### Classic failures and sensible defaults

Typical failures are objects shifted by the closing fingers, depth bleeding at object edges, a wrist image in which the held object hides the target, and extrinsics that drift after a collision.

- Use one or two scene cameras plus one wrist camera per arm, and check the extrinsics every day with a fixed marker.
- Estimate the target again at the pre-grasp pose, about 10 cm away.
- Hand control to force or impedance for the last few millimetres.
- Verify after every grasp and every placement.

Whether explicit poses are needed is contested. Imitation policies often skip them and learn the relative motion from wrist images. Poses remain the practical choice when a CAD model exists, the tolerance is specified, or results must be audited. See [Pose Estimation and 6D Pose](../03_core_robotics_cv_problems/02_pose_estimation_and_6d_pose.md) and [Grasp Perception](../03_core_robotics_cv_problems/04_grasp_perception.md).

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

Closed-loop performance follows the coupled dynamics
$`x_{t+1}=F(x_t,a_t,w_t)`$, $`o_t=G(x_t,v_t)`$, and
$`a_t=\pi_\theta(o_{0:t},g)`$. Perception, planning, and control cannot be
evaluated as independent blocks when their errors change the next observation.
For action chunks, the executed command is often
$`a_{t:t+h-1}`$ with $`h\leq H`$; choosing $`h`$ trades inference cost against
feedback and should be treated as an experimental variable.

For **Perception for Manipulation**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for perception for manipulation, and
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
| MoveIt | 2012 | planning framework | Connects perception to collision-aware manipulation |
| SayCan | 2022 | language planning | Grounds language plans with skill affordances |
| Diffusion Policy | 2023 | visuomotor policy | Models multimodal action sequences |
| Mobile ALOHA | 2024 | mobile manipulation | Demonstrates whole-body imitation learning |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| CALVIN | long-horizon manipulation | completed instruction chains | Stresses memory and sequencing |
| Habitat | embodied navigation | SPL, success | Scalable navigation evaluation |
| ManiSkill | simulated manipulation | task success | Standardized contact-rich tasks |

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

- [Vision-Based Manipulators Need to Also See from Their Hands, ICLR 2022](https://arxiv.org/abs/2203.12677)
- [kPAM: KeyPoint Affordances for Category-Level Robotic Manipulation, 2019](https://arxiv.org/abs/1903.06684)
- [Vision-Language Models as Success Detectors, 2023](https://arxiv.org/abs/2303.07280)
- [ClearGrasp: 3D Shape Estimation of Transparent Objects for Manipulation, 2019](https://arxiv.org/abs/1910.02550)
- [FoundationPose: Unified 6D Pose Estimation and Tracking of Novel Objects, 2023](https://arxiv.org/abs/2312.08344)
- [AnyGrasp: Robust and Efficient Grasp Perception in Spatial and Temporal Domains, T-RO](https://arxiv.org/abs/2212.08333)
- [Tuning RealSense depth cameras for best performance (vendor guide)](https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance/)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
