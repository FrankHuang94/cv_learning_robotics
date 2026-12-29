# What Counts as Robotics CV

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** This topic establishes what belongs in a robotics-first vision agenda and prevents passive-image benchmark logic from substituting for embodied evidence.  
> **Related Sections:** [Overview](00_overview.md), [Field Map](02_field_map.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robotics CV is best understood as estimation for intervention. A representation is valuable when it preserves geometry, uncertainty, temporal persistence, and task-conditioned semantics well enough to select and monitor actions. The field therefore spans calibration, state estimation, mapping, grounding, affordances, active perception, contact sensing, and learned control. It overlaps mainstream CV, but differs in observability, distribution shift, latency, safety, and the causal effect of camera motion and robot action.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### A working definition

Robotics CV is the part of computer vision whose output is consumed by a physical action and whose input is changed by that action. Two consequences follow. The output has units and a coordinate frame, because a motor command needs them. The data distribution depends on the robot's own behavior, because each action determines the next image.

### Four tests

A paper, dataset or product belongs in this database when it passes at least three of these tests.

1. **Consumer.** Does a planner, controller or policy use the output? Name the module and the variable it reads.
2. **Frame and time.** Is the output tied to a metric frame and a timestamp, or produced fast enough for the loop that uses it?
3. **Feedback.** Do the robot's motions or contacts change later observations, and does the method or its evaluation account for that?
4. **Consequence.** Is an error scored by what it causes, such as a missed grasp, a collision or a detour, in addition to label accuracy?

### Verdicts on borderline topics

| Topic | Verdict | Reason |
|---|---|---|
| ImageNet classification, image generation | Out | No consumer, frame or feedback. Relevant only as pretraining |
| Segmentation and tracking models such as [SAM 2](https://arxiv.org/abs/2408.00714) | Adjacent | General tools. They enter when a grasp, map or policy uses the mask and the result is measured |
| 6D pose on the [BOP](https://bop.felk.cvut.cz/home/) datasets | In | Metric output made for grasping and assembly, although BOP itself scores pose error offline |
| Visual SLAM and odometry | In | The robot's own motion creates the signal, and navigation consumes the pose |
| Feed-forward reconstruction such as [VGGT](https://arxiv.org/abs/2503.11651) | Adjacent, moving in | Gives cameras, depth and tracks in one pass. Metric scale and uncertainty must still be supplied for control |
| Human video for learning, as in [EgoMimic](https://arxiv.org/abs/2410.24221) | In | Human hand motion is used as action data for a robot policy |
| Legged locomotion from joint sensing alone | Out | No vision. [Perceptive locomotion](https://arxiv.org/abs/2201.08117), which fuses terrain maps with joint sensing, is in |
| Vision-language-action policies | In | Pixels to motor commands is the most direct coupling |
| Autonomous driving | Adjacent | Passes all four tests, but has its own datasets, regulation and literature. Covered here only where methods transfer |
| Video question answering | Out by default | Passes only if the answer is a location or decision that a robot then executes |

### Three levels of claim

Most disagreements about whether a result matters come from mixing levels.

- **Component claim:** "the pose error is 3 mm." Evidence: an offline benchmark with a stated frame, sensor and object set.
- **Interface claim:** "with this pose, the grasp planner succeeds more often." Evidence: the same downstream module run with the old and the new estimate, and with a ground-truth estimate as the upper bound.
- **System claim:** "the robot tidies unseen kitchens." Evidence: autonomous trials in places that were not used in development.

A component claim cannot stand in for a system claim. [Gervet et al.](https://arxiv.org/abs/2212.00922) give the clearest example. For finding objects in six unfamiliar homes, an end-to-end policy that reached 77% success in simulation fell to 23% on the robot, while a modular method reached 90%. The authors name two causes: the image gap between simulation and reality, and error modes that differ between the two.

### Why a high score on a vision benchmark can mislead

- **The average hides the case that matters.** Average precision pools easy and hard instances. A robot meets the one object in front of it, often transparent, cropped or 90% occluded by its own gripper.
- **The tolerance differs.** A box with intersection over union of 0.75 counts as correct at a common detection threshold. For a 60 mm object, that overlap allows a sideways error of about 9 mm, enough to break a tight grasp.
- **Pretraining for robots needs its own test.** [Burns et al.](https://arxiv.org/abs/2312.12444) found that representations built for manipulation did not reliably keep working under small changes in lighting and texture. [Silwal et al.](https://arxiv.org/abs/2310.02219) found the reassuring opposite for relative ranking: which representation is better in simulation generally agrees with which is better on real robots.

### Neighbors and how to tell them apart

- **Computer vision** optimizes prediction on a fixed dataset. Its methods arrive here as components.
- **State estimation** supplies filtering, observability and covariance. Robotics CV inherits its standards for metric claims.
- **Robot learning** studies policies in general, including those without images. The overlap is visuomotor learning.
- **Control** defines what accuracy and delay are tolerable. It sets the specification that perception must meet.

### Using the definition

For a new paper, write one sentence of the form "module M reads variable X in frame F every T milliseconds, and an error of size E causes failure K." If the sentence cannot be completed from the paper, treat the work as general vision and cite it only as a component. For an investment review, ask the company to fill in the same sentence for its own product. The [Field Map](02_field_map.md) lists the variables and metrics per subfield, and [Failure Modes](../03_core_robotics_cv_problems/10_failure_modes_in_robot_perception.md) lists the consequences.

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

For **What Counts as Robotics CV**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for what counts as robotics CV, and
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

- [Navigating to Objects in the Real World, 2022](https://arxiv.org/abs/2212.00922)
- [Where are we in the search for an Artificial Visual Cortex for Embodied Intelligence? (VC-1), 2023](https://arxiv.org/abs/2303.18240)
- [What do we learn from a large-scale study of pre-trained visual representations in sim and real environments?, 2023](https://arxiv.org/abs/2310.02219)
- [The Unsurprising Effectiveness of Pre-Trained Vision Models for Control, ICML 2022](https://arxiv.org/abs/2203.03580)
- [BOP: Benchmark for 6D Object Pose Estimation](https://bop.felk.cvut.cz/home/)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
