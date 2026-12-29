# Planning with Visual Representations

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Perception becomes useful only when it closes the loop: selecting goals, constraining plans, detecting contact and progress, and triggering recovery. Planning with Visual Representations must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Task and Motion Interface](05_task_and_motion_interface.md), [Closed Loop Robot Vision](07_closed_loop_robot_vision.md), [Knowledge Base Index](../INDEX.md)

## Overview

Manipulation emphasizes pose, affordance, contact, and object-state change; navigation emphasizes localization, free space, semantics, and persistent memory. Long-horizon behavior needs both fast reactive feedback and slower task-level reasoning. Open-loop action chunks improve throughput but accumulate model error; fully reactive control can be myopic and computationally expensive. Practical systems mix learned visuomotor policies, geometric constraints, skill libraries, and explicit monitors.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### One recipe, many state spaces

Visual planning encodes the current image, predicts the results of candidate actions with a learned model, scores them against a goal, executes the first few actions and repeats:

```math
\min_{a_{0:H-1}} \; \sum_{t=1}^{H} c(\hat z_t, z_g) \quad \text{s.t.} \quad \hat z_0 = e(o_0), \;\; \hat z_{t+1} = f_\theta(\hat z_t, a_t)
```

Most systems solve this by sampling. The cross-entropy method (CEM) draws $`N`$ action sequences, keeps the best, refits a Gaussian and repeats $`I`$ times. MPPI uses a weighted average in place of the hard selection. One decision costs about $`N \cdot I \cdot H`$ model steps, which is why the size of the model decides the control rate.

### Choosing the state

| State | Works well for | Weak point | Example |
|---|---|---|---|
| Pixels | Any object, no labels | Slow, blurry, wrong contacts | [Visual Foresight](https://arxiv.org/abs/1812.00568) |
| Learned latent | Fast control, contact | Needs a reward; fails outside its data | [TD-MPC2](https://arxiv.org/abs/2310.16828) |
| Frozen visual features | New goals from offline data | Feature distance is a crude cost | [DINO-WM](https://arxiv.org/abs/2411.04983), [V-JEPA 2-AC](https://arxiv.org/abs/2506.09985) |
| Keypoints | Precise geometric goals, new instances of a category | Occlusion, soft objects | [kPAM](https://arxiv.org/abs/1903.06684), [ReKep](https://arxiv.org/abs/2409.01652) |
| Particles | Dough, grains, piles | Needs good 3D input; hidden parts | [RoboCraft](https://arxiv.org/abs/2205.02909), [RoboCook](https://arxiv.org/abs/2306.14447) |
| Value maps | Goals stated in language | No dynamics, coarse resolution | [VoxPoser](https://arxiv.org/abs/2307.05973) |

Structured states need less data because the physics is simpler to express. RoboCraft learned to shape dough from 10 minutes of robot interaction. Visual Foresight collected 35,000 trajectories autonomously to learn pushing and grasping in pixel space.

### Cost design decides more than expected

The clearest evidence comes from Visual Foresight. With one prediction model and planner, only the cost was changed. Success on short pushes was 83% for every variant. On long pushes it was 20% when the target pixel was tracked by the model's own predictions, 45% with a standard tracker, and 66% when a learned registration step located the object again after each replanning.

- **Pixel or feature distance to a goal image.** Needs no labels. It also rewards matching the arm pose, the light and the background. It is often flat far from the goal.
- **Learned reward or value.** TD-MPC2 plans only 3 steps ahead and adds a learned value for everything after. This needs reward labels and training per task family.
- **Geometric cost.** A distance between keypoints or to a surface is easy to inspect and has useful gradients. It depends on tracking.
- **Regularizers.** Penalties on large or unfamiliar actions keep the optimizer inside the data. Without them it finds errors in the model and exploits them.

Goal images are convenient in the lab and awkward in use, since someone must produce a picture of the finished state. Options are a human-arranged photo, a generated subgoal image as in [SuSIE](https://arxiv.org/abs/2310.10639), or a goal in language. A single goal image is often not enough for multi-stage tasks. For pick-and-place, V-JEPA 2-AC was given images of the grasped and the transported object as sub-goals, because its one-step planner is greedy and does not look ahead to the final placement.

### Compute at run time

| System | Search per decision | Reported time | Result |
|---|---|---|---|
| TD-MPC2, 2023 | 512 samples, 6 iterations, horizon 3 | Small latent model | One setting for 104 simulated tasks |
| DINO-WM, 2024 | 100 samples, 10 iterations | 53 s per plan on an A6000 | 90% on Push-T and 98% on a point maze in simulation |
| V-JEPA 2-AC, 2025 | 800 samples, 10 iterations, horizon 1 | 16 s per action on an RTX 4090 | Real pick-and-place: 80% cup, 50% box |
| Cosmos video model, tested by the V-JEPA 2 authors | 80 samples, 10 iterations, horizon 1 | 4 min per action | 80% reaching, 0% pick-and-place |
| [Navigation World Models](https://arxiv.org/abs/2412.03572), 2024 | Simulate one candidate path | 30 s, cut to 0.4 s by distillation and time skipping | Ranks 32 candidate paths of 4 s |

V-JEPA 2-AC used less than 62 hours of unlabeled robot video, and its success rates come from 10 trials per skill. The table explains why large world models usually serve offline today, as evaluators or data generators, while small latent models run in the loop.

Common ways to save time:

- start the search from the previous solution shifted by one step;
- sample around a learned policy;
- predict features without decoding images;
- distill the planner into a policy.

### Horizon and replanning

Prediction error grows with $`H`$, and a short horizon misses delayed effects. Replanning hides model error when the scene is forgiving. DINO-WM improved from 74% to 96% on its wall task when it replanned during execution. The usual compromise is a horizon of a few steps to a few seconds, a terminal value or subgoal beyond it, and replanning as often as compute allows.

### Settled and contested

It is settled that predicting pixels is unnecessary for control when a compact state exists, and that closed-loop replanning beats executing one long plan. It is contested whether planning beats a policy trained on the same data. Planning offers new goals and constraints at test time without retraining. Policies answer in milliseconds and need no cost function.

**Default choice:** keypoints with an optimizer for rigid objects, particles for deformable material, a latent model such as TD-MPC2 when a reward exists, and a feature-space model when only offline data and goal images are available. See [World Models for Robotics](../06_vla_and_embodied_foundation_models/05_world_models_for_robotics.md).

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

For **Planning with Visual Representations**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for planning with visual representations, and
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

- [Visual Foresight: Model-Based Deep Reinforcement Learning for Vision-Based Robotic Control, 2018](https://arxiv.org/abs/1812.00568)
- [TD-MPC2: Scalable, Robust World Models for Continuous Control, ICLR 2024](https://arxiv.org/abs/2310.16828)
- [DINO-WM: World Models on Pre-trained Visual Features enable Zero-shot Planning, 2024](https://arxiv.org/abs/2411.04983)
- [V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning, 2025](https://arxiv.org/abs/2506.09985)
- [Keypoints into the Future: Self-Supervised Correspondence in Model-Based Reinforcement Learning, 2020](https://arxiv.org/abs/2009.05085)
- [RoboCraft: Learning to See, Simulate, and Shape Elasto-Plastic Objects with Graph Networks, RSS 2022](https://arxiv.org/abs/2205.02909)
- [Navigation World Models, CVPR 2025](https://arxiv.org/abs/2412.03572)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
