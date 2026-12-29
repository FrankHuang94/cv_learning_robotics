# Overview

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Perception becomes useful only when it closes the loop: selecting goals, constraining plans, detecting contact and progress, and triggering recovery. Overview must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Perception for Manipulation](01_perception_for_manipulation.md), [Knowledge Base Index](../INDEX.md)

## Overview

Manipulation emphasizes pose, affordance, contact, and object-state change; navigation emphasizes localization, free space, semantics, and persistent memory. Long-horizon behavior needs both fast reactive feedback and slower task-level reasoning. Open-loop action chunks improve throughput but accumulate model error; fully reactive control can be myopic and computationally expensive. Practical systems mix learned visuomotor policies, geometric constraints, skill libraries, and explicit monitors.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### The control stack as nested loops

A robot closes several loops at once. Each inner loop should be clearly faster than the one around it (a common rule is 5 to 10 times), so that the outer loop can treat the inner one as already settled. Camera information enters in the middle and upper layers.

| Layer | Typical rate | What it decides | What it needs to perceive |
|---|---|---|---|
| Joint torque and impedance | 400 Hz to 1 kHz | Motor torques that track a pose, velocity or force | Encoders, joint torque, wrist force |
| Learned policy or visual servo | 10 to 200 Hz | Next joint or gripper targets | Low-latency images, hand-to-object pose |
| Local planner | 5 to 20 Hz | Collision-free motion for the next few seconds | Nearby geometry, moving obstacles |
| Semantic model or VLA backbone | 1 to 10 Hz | Current subgoal | Which objects, which instruction, which stage |
| Task planner | On events | Order of skills, recovery | Object relations, result of the last step |

Published systems fit this pattern:

- [Franka's control interface](https://frankarobotics.github.io/docs/overview.html) exchanges commands and state at 1 kHz.
- [HIL-SERL](https://arxiv.org/abs/2410.21845) sends 10 Hz setpoints to a 1 kHz impedance controller.
- [Diffusion Policy](https://arxiv.org/abs/2303.04137) predicts 10 Hz commands and interpolates them to 125 Hz.
- [Legged locomotion from egocentric depth](https://arxiv.org/abs/2211.07638) uses a camera frame about every 100 ms, a 50 Hz policy and a 400 Hz joint controller.
- [Helix](https://www.figure.ai/news/helix) runs a semantic model at 7 to 9 Hz and an action model at 200 Hz (company-reported, February 2025).

### What fixes the rate of each layer

Motion during the sensing delay turns directly into position error:

```math
e_{\text{stale}} \approx v_{\text{rel}}\,\tau, \qquad \tau = t_{\text{capture}} + t_{\text{inference}} + t_{\text{actuation}}
```

With $`\tau = 150`$ ms, an arm moving at 0.25 m/s is 38 mm away from where the image says it is. At 2 cm/s the error is 3 mm. This is why arms slow down before contact. A mobile base at 1 m/s accumulates 15 cm, which many navigation tasks tolerate.

Contact sets a stricter limit. If the effective stiffness is $`10^4`$ N/m and the arm advances at 2 cm/s, a 100 ms visual delay adds 2 mm of penetration and 20 N of force. Force therefore has to be regulated below the vision loop, by impedance control or by a fast tactile loop.

### Where manipulation and navigation differ

| Property | Manipulation | Navigation |
|---|---|---|
| Role of contact | Contact is the goal | Contact is avoided, except at feet and wheels |
| Useful accuracy | 1 to 10 mm, below 1 mm for tight insertion | 5 to 25 cm |
| Frame that matters | Object relative to gripper | Robot relative to map and to nearby obstacles |
| Extent of the world model | Under 1 m, seconds to minutes | Tens of metres, minutes to months |
| Dominant error sources | Occlusion by the hand, depth on shiny parts, slip | Drift, outdated map, moving people |
| Usual metric | Success over repeated trials, cycle time | Success, path efficiency (SPL), collisions |

The [default Nav2 parameters](https://raw.githubusercontent.com/ros-navigation/navigation2/main/nav2_bringup/params/nav2_params.yaml) show the navigation scale: 5 cm map cells, a 25 cm goal tolerance, a 20 Hz controller, a local costmap at 5 Hz and a global one at 1 Hz. No comparable default exists for manipulation, because the tolerance depends on the task.

### The hand-over inside mobile manipulation

A base that stops within 25 cm of its goal leaves the arm with a 25 cm error to absorb. [Mobile ALOHA](https://arxiv.org/abs/2401.02117) measured more than 10 cm of error when replaying base motions for a 180-degree turn of 1 m radius, and every open-loop replay of its tasks failed. The standard remedy has three steps: stop or slow the base, estimate the target again in the camera or gripper frame, then move the arm relative to that estimate.

Chained errors are visible in whole-system tests:

- [OK-Robot](https://arxiv.org/abs/2401.12202) (2024) completed 58.5% of pick-and-drop tasks in 10 real homes and 82.4% after clutter was removed. Manipulation caused more failures than navigation.
- The [HomeRobot](https://arxiv.org/abs/2306.11565) reinforcement learning baseline (2023) found the object in 70% of 20 real episodes, picked it up in 45%, and finished 20%.

### What is settled and what is contested

It is settled that torque or impedance control sits underneath vision, that geometric navigation with maps is dependable indoors, and that contact cannot be handled at camera rate alone.

Two questions remain open. The first is where a learned model should stop: at subgoals in language, at waypoints, or at joint targets. The second is whether explicit geometric state is still needed between perception and action once enough robot data is available.

### Where to read next

- Tolerances by phase of a manipulation: [Perception for Manipulation](01_perception_for_manipulation.md)
- Maps, costmaps and learned navigation: [Perception for Mobile Navigation](02_perception_for_mobile_navigation.md)
- Delay, stability and safety filters: [Closed Loop Robot Vision](07_closed_loop_robot_vision.md)
- Timing on real hardware: [Compute, Latency and Deployment](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md)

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

- [Learning robust perceptive locomotion for quadrupedal robots in the wild, Science Robotics 2022](https://arxiv.org/abs/2201.08117)
- [OK-Robot: What Really Matters in Integrating Open-Knowledge Models for Robotics, 2024](https://arxiv.org/abs/2401.12202)
- [HomeRobot: Open-Vocabulary Mobile Manipulation, 2023](https://arxiv.org/abs/2306.11565)
- [Mobile ALOHA: Learning Bimanual Mobile Manipulation with Low-Cost Whole-Body Teleoperation, 2024](https://arxiv.org/abs/2401.02117)
- [The Marathon 2: A Navigation System (Nav2), IROS 2020](https://arxiv.org/abs/2003.00368)
- [Franka Control Interface documentation](https://frankarobotics.github.io/docs/overview.html)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
