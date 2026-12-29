# Overview

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** This topic establishes what belongs in a robotics-first vision agenda and prevents passive-image benchmark logic from substituting for embodied evidence.  
> **Related Sections:** [What Counts as Robotics CV](01_what_counts_as_robotics_cv.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robotics CV is best understood as estimation for intervention. A representation is valuable when it preserves geometry, uncertainty, temporal persistence, and task-conditioned semantics well enough to select and monitor actions. The field therefore spans calibration, state estimation, mapping, grounding, affordances, active perception, contact sensing, and learned control. It overlaps mainstream CV, but differs in observability, distribution shift, latency, safety, and the causal effect of camera motion and robot action.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### The question behind this database

A robot has sensors and must change something in the world. Robotics computer vision (robotics CV) asks what must be estimated from sensor data, how accurately, and how fast, so that a controller can finish a physical task. The 97 notes are organized around that question. This page gives the shared frame: the ways vision connects to action, the error budget that decides whether the connection works, and the route through the directories.

### Three interfaces between vision and action

| Interface | What vision hands over | Examples | Typical failure |
|---|---|---|---|
| Explicit state | Object pose, grasp pose, map, free space | [FoundationPose](https://arxiv.org/abs/2312.08344), [AnyGrasp](https://arxiv.org/abs/2212.08333), [ORB-SLAM3](https://arxiv.org/abs/2007.11898) | A wrong or stale estimate is passed on without warning |
| Learned intermediate | Keypoints, value maps, pick and place heatmaps | [CLIPort](https://arxiv.org/abs/2109.12098), [VoxPoser](https://arxiv.org/abs/2307.05973) | The intermediate omits a variable the task needs, such as force |
| End-to-end policy | Pixels go in and an action chunk comes out | [ACT](https://arxiv.org/abs/2304.13705), [Diffusion Policy](https://arxiv.org/abs/2303.04137), [π0.5](https://arxiv.org/abs/2504.16054) | The policy drifts outside its training data and the cause is hard to locate |

Explicit state suits measurable geometry, hard safety limits and tasks with a CAD model or a map. End-to-end policies suit contact, cloth and other states that nobody can write down. Many deployed systems mix the two: a learned model chooses the target, and a planner or a compliant controller executes under limits.

### An error budget decides what vision must deliver

For a point at distance $`d`$ from the camera, a first estimate of the position error at the gripper is

```math
\|\delta p\| \approx \sqrt{(d\,\delta\theta)^2 + \delta t^2 + \sigma_z^2 + (v\,\tau)^2},
\qquad \sigma_z \approx \frac{z^2}{f B}\,\sigma_d .
```

Here $`\delta\theta`$ and $`\delta t`$ are the rotation and translation errors of the camera-to-robot calibration, $`\sigma_z`$ is the stereo depth noise at depth $`z`$ for focal length $`f`$ (pixels), baseline $`B`$ and disparity noise $`\sigma_d`$, $`v`$ is the object speed, and $`\tau`$ is the delay from exposure to motion. The square root assumes independent errors. The delay term is a bias that prediction can partly remove.

A worked example with a wrist-sized stereo camera at 0.8 m:

- A calibration rotation error of 0.5 degrees gives 7 mm.
- With $`f = 640`$ pixels, $`B = 50`$ mm and $`\sigma_d = 0.1`$ pixels, depth noise is 2 mm. Add 2 mm of translation error.
- Static object: about 7.5 mm in total. An 85 mm gripper closing on a 60 mm object has 12.5 mm of margin per side, so the grasp usually works.
- Object moving at 0.2 m/s with 100 ms of delay: 20 mm from delay alone and 21 mm in total. The grasp fails until the delay is cut or predicted.
- Peg insertion with 0.5 mm clearance: no open-loop vision system in this budget is good enough. [IndustReal](https://arxiv.org/abs/2305.17110) reports 83-99% real-world success over 600 trials at clearances of 0.5-0.6 mm with an ordinary RGB-D camera and arm. Vision only finds the parts; a contact policy trained in simulation handles the insertion.

The dominant term changes with the task: calibration for static picking, delay for moving targets, contact control for assembly. Improving a detector does nothing for the last two.

### What the evidence supports so far

- **Vision benchmarks predict robot performance weakly.** In a study of 15 pretrained models, [Burns et al.](https://arxiv.org/abs/2312.12444) found that ImageNet accuracy was a poorer predictor of robust manipulation than emergent segmentation ability. [VC-1](https://arxiv.org/abs/2303.18240) found no pretrained representation that wins on all 17 of its control tasks.
- **Diversity beats volume.** In more than 15,000 real rollouts, [Lin et al.](https://arxiv.org/abs/2410.18647) found that generalization grows roughly as a power law in the number of environments and objects. Extra demonstrations in the same environment soon stop helping.
- **Generalization is brittle.** On [THE COLOSSEUM](https://arxiv.org/abs/2402.08191), changing one factor such as lighting or distractors cut success by 30-50%, and several at once by at least 75%.
- **Reliability is the least measured quantity.** See [State of the Field](../10_frontier_2024_2026/00_state_of_the_field.md) for a breakdown by task.

### How the directories fit together

- **Where is everything?** [Foundations](../02_robot_perception_foundations/00_robot_perception_overview.md) and [3D understanding](../04_3d_and_spatial_understanding/00_overview.md).
- **What is it and what can be done with it?** [Core tasks](../03_core_robotics_cv_problems/00_task_map.md) and [multimodal perception](../05_multimodal_perception/00_overview.md).
- **What should the robot do next?** [VLA and foundation models](../06_vla_and_embodied_foundation_models/00_overview_roadmap.md) and [manipulation, navigation and control](../08_manipulation_navigation_and_control/00_overview.md).
- **Where does the data come from, and does the system work?** [Data, simulation and training](../07_data_simulation_and_training/00_overview.md).
- **On which machine?** [Platforms and hardware](../09_robot_platforms_and_hardware/00_overview.md).
- **What is changing?** [History](../01_history/00_timeline_overview.md), the frontier notes, and the [reading path](../12_meta/01_reading_path_for_phd_student.md), which gives an order for studying all of this.

Read [What Counts as Robotics CV](01_what_counts_as_robotics_cv.md) next for the boundary of the field, the [Field Map](02_field_map.md) for its parts, and [Major Debates](03_major_debates.md) for what is still disputed.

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

Let a robot receive observations $`o_{0:t}`$, execute actions $`a_{0:t-1}`$, and
operate under a task variable $`g`$. A robotics-vision representation
$`z_t=f_\theta(o_{0:t},a_{0:t-1},g)`$ is useful only insofar as it supports a
decision rule $`\pi(a_t\mid z_t,g)`$ with low task risk. This definition is
deliberately stricter than requiring high mutual information with image labels.
It asks whether $`z_t`$ preserves the geometry, temporal state, uncertainty, and
causal structure needed by the action. Two representations can be equivalent
for classification yet radically different for collision avoidance or contact.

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
| Marr's vision framework | 1982 | theory | Separated computational goals, representations, and algorithms |
| Active Vision | 1988 | paradigm | Made sensing an action-selection problem |
| SayCan | 2022 | robot system | Combined language-model priors with grounded skill values |
| RT-2 | 2023 | VLA | Connected web-scale visual-language knowledge to robot actions |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| RoboTHOR / AI2-THOR | embodied navigation | SPL, success | Tests perception under action and viewpoint change |
| BEHAVIOR-1K | household activities | task success | Requires semantics, geometry, and state changes |
| Open X-Embodiment | cross-robot manipulation | policy success | Exposes embodiment and data-mixture effects |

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

- [Robotic Manipulation: Perception, Planning, and Control (Tedrake, MIT course notes)](https://manipulation.csail.mit.edu/)
- [Data Scaling Laws in Imitation Learning for Robotic Manipulation, 2024](https://arxiv.org/abs/2410.18647)
- [What Makes Pre-Trained Visual Representations Successful for Robust Manipulation?, 2023](https://arxiv.org/abs/2312.12444)
- [THE COLOSSEUM: A Benchmark for Evaluating Generalization for Robotic Manipulation, RSS 2024](https://arxiv.org/abs/2402.08191)
- [IndustReal: Transferring Contact-Rich Assembly Tasks from Simulation to Reality, RSS 2023](https://arxiv.org/abs/2305.17110)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
