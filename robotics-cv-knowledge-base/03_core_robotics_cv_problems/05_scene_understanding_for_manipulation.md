# Scene Understanding for Manipulation

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** This problem converts visual evidence into state variables that manipulation, navigation, and interaction policies can use under clutter, occlusion, contact, and time pressure. Scene Understanding for Manipulation must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Grasp Perception](04_grasp_perception.md), [Semantic Mapping for Navigation](06_semantic_mapping_for_navigation.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot perception tasks should be defined by downstream decision sufficiency, not annotation convenience. Detection without metric pose may be useless for grasping; a perfect mask may omit material, articulation, support, or reachability; a map may be geometrically accurate but stale after interaction. Strong systems combine object-level semantics, dense geometry, temporal tracking, uncertainty, and action-conditioned queries. Evaluation should include closed-loop task success and calibrated failure detection alongside offline accuracy.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

A list of objects does not tell the robot which one it may move first. Manipulation needs relations and hidden state.

### The state a planner asks for

| State | Geometric test | Usual estimate | Typical error |
|---|---|---|---|
| Support, on(a, b) | Contact between a and b; center of mass of a projects inside the contact polygon | Fitted shapes plus a physics check, or a learned relation classifier | A 5 mm depth error creates or removes a contact |
| Containment, in(a, b) | Volume of a lies inside the hull of b; the opening is known | Completed shapes and free-space rays | Only the rim is visible |
| Articulation, open(j, q) | Joint type, axis, position, limits | Part segmentation, refined by moving the part | The axis is guessed from a closed door |
| Occlusion order, blocks(a, b) | Which surface is nearer along shared boundaries | Depth or an amodal network | Transparent occluders |

Relations change with every action, so store when and how each one was observed. "In the drawer, seen 40 minutes ago" and "in the drawer, inferred by a language model" deserve different treatment.

### Articulated objects

A closed cabinet rarely reveals its hinge. Estimate a prior from vision, start the motion compliantly, and refit the axis from the measured path. If the assumed hinge is off by $`d`$, a gripper that follows the wrong arc through angle $`\theta`$ deviates by

```math
e(\theta)=2d\,\sin(\theta/2).
```

A 20 mm hinge error gives 28 mm at 90°. A stiff arm would damage the door or lose the handle. Impedance control and online refitting are the standard remedies.

Main approaches:

- **Part categories:** GAPartNet defines 9 actionable part classes, such as handles and lids, across 27 object categories, so a skill transfers by part.
- **Motion fields:** FlowBot3D predicts the direction in which each point would move.
- **Interaction:** Ditto reconstructs parts and joint from observations before and after a motion. This is the most reliable source when a first safe motion is possible.

### Scene graphs

A scene graph stores objects as nodes and relations as edges. A task planner can search it, and it can be written out as text for a language model. SayPlan showed that a hierarchical graph lets a language model plan over large buildings by expanding only relevant branches. RoboEXP builds an action-conditioned graph: the robot opens doors and lifts covers, then records what each action revealed. The weak point is edge quality. Relations proposed by a language model from labels are plausible defaults. Before a grasp, confirm the ones that matter with geometry.

### Amodal completion

A modal mask covers visible pixels, an amodal mask covers the whole object. Unseen-object amodal segmentation (UOAIS) predicts visible mask, amodal mask and occlusion together, which directly answers "what must be removed first". For 3D, SceneComplete chains segmentation, inpainting, image-to-3D generation and pose estimation to produce full meshes from one RGB-D view. In its evaluation 16% of generated grasps collided with real objects, against 53% when grasps were planned on partial geometry.

Completed surfaces are guesses. Mark them as inferred, move slowly near them, and never report them as observed free space.

### Clutter and hidden targets

The planner chooses between a new view, pushing, and removing an object. Mechanical Search studied heaps of 10 to 20 objects in 15,000 simulated and 300 physical trials. Its policies extracted the target in over 95% of cases, and the number of actions grew about linearly with heap size. A sound rule is to take a new view first when the camera can move, then remove the object with the largest overlap on the likely target position, starting from the top of the support order.

### Transparent and shiny objects

ClearGrasp separates two depth errors:

- **Type I:** missing depth, usually from specular highlights. It is visible as a hole.
- **Type II:** the sensor reports the background seen through the object. The value looks valid, so it is the more dangerous error.

Removing the depth inside a predicted transparency mask and re-estimating it raised ClearGrasp's picking success from 64% to 86% with suction and from 12% to 72% with a parallel jaw. Current options:

- depth completion trained on real data (TransCG: 57,715 images, 130 scenes);
- multi-view reconstruction (Dex-NeRF), which needs many calibrated views;
- learned stereo from RGB pairs, such as FoundationStereo. Its authors report 0.7 s per image on an A100 and note that their training set contains few fully transparent objects;
- policies that use RGB only.

### Default choices

Use instance masks plus depth for geometry, a small set of relations checked by geometry (on, in, blocks, open), and one verification image after each action. Add amodal completion when grasps are planned from a single view. Learned stereo is a sensible first upgrade when glass or metal is common.

Contested: whether planners should keep explicit relations, or whether a vision-language model can read them from the image when needed. Direct reading is flexible, but it forgets what is now hidden, so systems with drawers and stacks still keep a memory.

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

For **Scene Understanding for Manipulation**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for scene understanding for manipulation, and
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

- **Articulated objects at scale.** [Articraft](https://arxiv.org/abs/2605.15187) (NeurIPS 2026) uses a language model to write programs that build more than 10,000 articulated assets in 245 categories. [Instruct-Particulate](https://arxiv.org/abs/2606.14699) (NeurIPS 2026) predicts movable parts and joints for any mesh from a kinematic description.
- **From video to joints.** [PhyVGGT](https://arxiv.org/abs/2611.22244) (November 2026) reconstructs articulated objects from monocular video.
- **Why it matters:** doors, drawers and appliances were short of training assets. These methods remove part of that shortage for simulation; how well the predicted joints match real hardware still has to be measured.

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

- [RoboEXP: Action-Conditioned Scene Graph via Interactive Exploration, 2024](https://arxiv.org/abs/2402.15487)
- [SceneComplete: Open-World 3D Scene Completion, 2024](https://arxiv.org/abs/2410.23643)
- [Unseen Object Amodal Instance Segmentation (UOAIS), ICRA 2022](https://arxiv.org/abs/2109.11103)
- [GAPartNet, CVPR 2023](https://arxiv.org/abs/2211.05272)
- [Ditto: Digital Twins of Articulated Objects from Interaction, CVPR 2022](https://arxiv.org/abs/2202.08227)
- [Mechanical Search, ICRA 2019](https://arxiv.org/abs/1903.01588)
- [ClearGrasp, 2019](https://arxiv.org/abs/1910.02550)
- [FoundationStereo, CVPR 2025](https://arxiv.org/abs/2501.09898)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
