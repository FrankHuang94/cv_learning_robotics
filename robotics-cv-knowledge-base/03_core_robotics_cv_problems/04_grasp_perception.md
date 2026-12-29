# Grasp Perception

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** This problem converts visual evidence into state variables that manipulation, navigation, and interaction policies can use under clutter, occlusion, contact, and time pressure. Grasp Perception must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Affordance Detection](03_affordance_detection.md), [Scene Understanding for Manipulation](05_scene_understanding_for_manipulation.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot perception tasks should be defined by downstream decision sufficiency, not annotation convenience. Detection without metric pose may be useless for grasping; a perfect mask may omit material, articulation, support, or reachability; a map may be geometrically accurate but stale after interaction. Strong systems combine object-level semantics, dense geometry, temporal tracking, uncertainty, and action-conditioned queries. Evaluation should include closed-loop task success and calibrated failure detection alongside offline accuracy.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

Grasp perception progressed from planar rectangles and antipodal geometry to dense 6-DoF proposal networks. Quality depends on friction, collision, gripper width, approach path, and post-grasp task. In clutter, segmentation and pose errors interact with occlusion; foundation models can nominate objects or functional parts but still require geometric feasibility and closed-loop correction.

## Topic Notes

### When does a grasp hold?

Each contact can push only within its friction cone. Collect the forces and torques that contact $`i`$ can apply as wrenches $`w_{i,1},\dots,w_{i,m}`$. The grasp has **force closure** when the origin lies strictly inside their convex hull, so that some combination of contact forces resists any small disturbance. The **epsilon metric** of Ferrari and Canny (1992) measures the margin as the radius of the largest origin-centered ball inside the hull:

```math
\mathcal{W}=\mathrm{conv}\Big(\bigcup_i\{w_{i,1},\dots,w_{i,m}\}\Big),\qquad \epsilon=\min_{w\in\partial\mathcal{W}}\lVert w\rVert
```

For two fingers this reduces to the antipodal test: the line between the contacts must lie inside both friction cones, whose half-angle is $`\arctan\mu`$. For $`\mu=0.4`$ that is 22°. The grip force needed to lift mass $`m`$ with upward acceleration $`a`$ is at least $`m(g+a)/(2\mu)`$, about 9 N for 0.5 kg at 5 m/s².

The analysis assumes rigid bodies, known friction and quasi-static motion. It also mixes force and torque units, so $`\epsilon`$ depends on a length scale. Scores rank candidates well and predict absolute success poorly.

### Method families

| Family | Output | Examples | Fits |
|---|---|---|---|
| Planar (4-DoF) | Image position, angle, width | GG-CNN, Dex-Net 2.0 | Top-down bins; GG-CNN runs closed loop at up to 50 Hz |
| 6-DoF, sample and score | Ranked candidate poses | GPD, 6-DOF GraspNet | Any approach direction, easy to inspect |
| 6-DoF, dense prediction | One grasp per scene point | Contact-GraspNet, GSNet, AnyGrasp | Clutter, whole scene in one pass |
| 6-DoF, generative | Diverse samples per segmented object | SE(3)-DiffusionFields, GraspGen | Large goal sets, several grippers |
| Suction | Point, normal, seal score | Dex-Net 3.0, SuctionNet-1Billion | Smooth boxes and bags; not porous or heavily curved surfaces |

Dexterous hands add many joints, so labels come from optimization in simulation. DexGraspNet contains 1.32 million ShadowHand grasps. DexGraspNet 2.0 reports 90.7% real-world success in clutter after training only in simulation. Several fingers must reach contact together, so these hands profit more from tactile feedback while closing than parallel jaws do.

### The GraspNet-1Billion protocol

- **Data:** 190 scenes, 97,280 RGB-D images from two cameras, 88 objects, over 1.1 billion annotated grasps. Test scenes are split into seen, similar and novel objects.
- **Scoring:** predictions pass non-maximum suppression (3 cm, 30°), and at most ten grasps per object are kept. Precision is computed for the top $`k`$ grasps, $`k=1,\dots,50`$, at friction coefficients 0.2 to 1.2 in steps of 0.2, and averaged. Grasps in collision count as failures.
- **Reading it:** AP at friction 0.4 is the strict column. GSNet with RealSense input scored 65.7, 53.8 and 24.0 AP on seen, similar and novel objects, so novelty costs more than half.
- **Not covered:** reachability, payload, motion of the object during closing, and execution. Use it to compare detectors, then count real picks.

### From detection to motion

1. Segment the target and drop grasps on other objects.
2. Check the swept volume of the open gripper against observed points. Treat unobserved space as occupied near the target.
3. Pass a set of grasps, for example the best 100, to the motion planner as alternative goals. A single best grasp is often unreachable.
4. Approach along the grasp axis from 5 to 10 cm away and re-detect from the wrist camera.
5. Confirm with gripper width and force, then lift slowly.

Step 3 explains many results in tight spaces. GraspGen (NVIDIA, 2025) reports 90.5% success on isolated objects and 71.4% on a shelf, where the planner filtered out most grasps. In the same small real-robot study AnyGrasp averaged 63.7% and M2T2 52.6%.

### When does a VLA replace the detector?

GraspVLA (2025) offers a direct comparison by its authors, against AnyGrasp combined with Grounding DINO:

| Test | GraspVLA | AnyGrasp |
|---|---|---|
| Language-specified object | 93.3% | 91.6% |
| Common objects, any grasp | 93.3% | 100% |
| Transparent objects, any grasp | 86.6% | 10.0% |
| Speed | 5 Hz | 37 Hz |

The learned policy wins where depth fails and where the grasp must fit the next action, for example holding a kettle by its handle. An explicit detector remains preferable for high throughput, for a new gripper without demonstrations, and where each motion must be checked for collision before it runs. Whether general policies will close these gaps is contested, and the published comparisons use tens of trials per condition.

### Default choices

- **Boxes and bags in logistics:** suction with a seal score.
- **Mixed rigid items:** a dense 6-DoF detector, a segmentation mask and a goal-set planner.
- **Clear or shiny items:** fix depth first, as described in [Scene Understanding for Manipulation](05_scene_understanding_for_manipulation.md).
- **Functional grasps:** combine the detector with [affordance regions](03_affordance_detection.md).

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

For **Grasp Perception**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for grasp perception, and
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

- **[GraspGen](https://arxiv.org/abs/2507.13097)** (NVIDIA, July 2025) generates 6-DoF grasps by diffusion and scores them with a discriminator trained on its own samples. It releases 53 million simulated grasps.
- **[GraspGen-X](https://arxiv.org/abs/2606.00998)** (CVPR 2026) conditions on the volume swept by the gripper, trains on 2 billion grasps and works on real grippers it has not seen.
- **[GraspVLA](https://arxiv.org/abs/2505.03233)** (May 2025) pretrains a grasping VLA on one billion synthetic frames plus grounding data from the internet.
- **[AnyDexGrasp](https://arxiv.org/abs/2502.16420)** learns a decision model per hand from hundreds of real attempts and reports 75-95% success on three hands and more than 150 new objects.
- **[OmniDex](https://arxiv.org/abs/2610.11194)** (NeurIPS 2026) provides 2.6 million cluttered scenes and 0.4 billion dexterous grasps.

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Mask R-CNN | 2017 | instance segmentation | Established strong object masks for manipulation pipelines |
| DenseFusion | 2019 | 6D pose | Fused RGB and depth at pixel level |
| Contact-GraspNet | 2021 | grasp perception | Generated collision-aware 6-DoF grasps in clutter |
| Grounded SAM | 2023 | open-vocabulary segmentation | Composed language grounding with segmentation |
| SAM 2 | 2024 | video segmentation | Promptable segmentation with streaming memory for real-time video |
| Dex-Net 2.0 | 2017 | grasp learning | Synthetic analytic grasp supervision |
| AnyGrasp | 2023 | grasp detection | General 6-DoF grasp proposals in clutter |
| GraspGen | 2025 | grasp generation | Diffusion-based 6-DoF grasps scored by a learned discriminator across grippers |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| YCB-Video | 6D object pose | ADD-S, AUC | Tests cluttered tabletop pose |
| GraspNet-1Billion | 6-DoF grasping | AP under friction thresholds | Large-scale cluttered grasp evaluation |
| BEHAVIOR-1K | interactive household tasks | task success | Evaluates state changes and long-horizon perception |
| Dex-Net | parallel-jaw grasping | robust grasp success | Large synthetic analytic labels |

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

- [Planning Optimal Grasps (Ferrari and Canny), ICRA 1992](https://people.eecs.berkeley.edu/~jfc/papers/92/FCicra92.pdf)
- [GraspNet-1Billion project and benchmark, CVPR 2020](https://graspnet.net/)
- [Graspness Discovery in Clutters (GSNet), ICCV 2021](https://arxiv.org/abs/2406.11142)
- [AnyGrasp, T-RO 2023](https://arxiv.org/abs/2212.08333)
- [GraspGen: Diffusion-based 6-DOF Grasping, 2025](https://arxiv.org/abs/2507.13097)
- [Dex-Net 3.0 (suction), ICRA 2018](https://arxiv.org/abs/1709.06670)
- [DexGraspNet 2.0, 2024](https://arxiv.org/abs/2410.23004)
- [GraspVLA, 2025](https://arxiv.org/abs/2505.03233)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
