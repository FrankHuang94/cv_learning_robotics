# Bimanual and Dexterous Tasks

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Perception becomes useful only when it closes the loop: selecting goals, constraining plans, detecting contact and progress, and triggering recovery. Bimanual and Dexterous Tasks must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Perception for Mobile Navigation](02_perception_for_mobile_navigation.md), [Long Horizon Task Execution](04_long_horizon_task_execution.md), [Knowledge Base Index](../INDEX.md)

## Overview

Manipulation emphasizes pose, affordance, contact, and object-state change; navigation emphasizes localization, free space, semantics, and persistent memory. Long-horizon behavior needs both fast reactive feedback and slower task-level reasoning. Open-loop action chunks improve throughput but accumulate model error; fully reactive control can be myopic and computationally expensive. Practical systems mix learned visuomotor policies, geometric constraints, skill libraries, and explicit monitors.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Types of two-handed coordination

The [taxonomy of Krebs and Asfour](https://h2t.iar.kit.edu/pdf/Krebs2022.pdf) (RA-L 2022) separates uncoordinated from coordinated actions, then splits the coordinated ones by coupling and symmetry.

| Type | Example | What must be controlled |
|---|---|---|
| Uncoordinated | Each arm picks its own object | Collision between arms |
| Loosely coupled | One hand holds a door while the other loads | Timing and shared space |
| Tightly coupled, asymmetric | One hand holds a jar, the other turns the lid | Pose of one hand relative to the other |
| Tightly coupled, symmetric | Both hands lift a tray or use a rolling pin | Relative pose and internal force |

For tight coupling the useful variable is the relative pose of the two grippers:

```math
{}^{L}T_{R} = \left({}^{B}T_{L}\right)^{-1}\,{}^{B}T_{R}
```

When both hands grasp a rigid object, part of the applied force does no work and only squeezes it. With a combined stiffness of 5,000 N/m, a relative error of 2 mm adds 10 N of squeeze. At least one arm should therefore be compliant. Perception must also cover the pose of the object in each hand, which the fingers hide.

### Hand morphology

A parallel-jaw gripper has one degree of freedom, is strong and easy to teleoperate, and changes a grasp only by putting the object down or using the other hand. Multi-finger hands can reorient objects in the palm. The [Shadow Dexterous Hand](https://shadowrobot.com/dexterous-hand-series/) has 20 actuated and 4 coupled degrees of freedom driven by tendons. The Allegro and LEAP hands have 16 motors in four fingers; [LEAP](https://arxiv.org/abs/2309.06440) can be built for about 2,000 US dollars. More joints bring weaker fingers, more calibration, more self-occlusion and harder teleoperation, so grippers still dominate deployed systems.

### In-hand reorientation: a short history

| System | Setup | Reported result |
|---|---|---|
| [OpenAI Dactyl](https://arxiv.org/abs/1808.00177), 2018 | Shadow Hand, policy from simulation | Median of 13 consecutive goals with motion capture, 11.5 with vision, trials capped at 50; 0 without randomization |
| [OpenAI Rubik's Cube](https://arxiv.org/abs/1910.07113), 2019 | Same hand, automatic domain randomization, sensors inside the cube | Hard scramble finished in 20% of 10 trials; about 13,000 years of simulated experience |
| [DeXtreme](https://arxiv.org/abs/2210.13702), 2022 | Allegro Hand, three RGB cameras | Best run 112 goals; daily medians 12 to 20.5; policy trained in 2.5 days |
| [Visual Dexterity](https://arxiv.org/abs/2211.11744), 2023 | One depth camera, hand facing down | Within 0.4 rad in 81% of tests on training shapes and 45% on new ones; one hard shape dropped in 56% of trials |

The work shows that reinforcement learning with randomization transfers to real hands and that compute needs fell sharply. It also shows wide spread between trials, and dropping is still common. Later systems add touch, for example [RotateIt](https://arxiv.org/abs/2309.09979), because fingers block the camera exactly when contact matters.

### Imitation on two arms: the ALOHA line

[ACT](https://arxiv.org/abs/2304.13705) (RSS 2023) learned from 50 demonstrations per task (100 for one) at 50 Hz, on arms with 5 to 8 mm accuracy. It reached 96% on slotting a battery and 92% on putting on a shoe, and only 20% on threading a velcro tie. Predicting chunks of 100 actions instead of one raised average success from 1% to 44% in the ablation, because fewer decisions leave less room for compounding error.

[Mobile ALOHA](https://arxiv.org/abs/2401.02117) (2024) found that co-training with static two-arm data lifted "call elevator" from 0% to 95%. [ALOHA Unleashed](https://arxiv.org/abs/2410.13126) (2024) scaled to 26,000 demonstrations over five tasks: 70 to 75% on hanging a shirt, 40 to 70% on tying laces, and 40% on inserting three gears. Success on hard tasks grew with data and then flattened. With crumpled shirts, 2,164 demonstrations gave 0% and 6,493 gave 70%, the same as 8,658.

### Contact-rich assembly

- **[IndustReal](https://arxiv.org/abs/2305.17110)** (RSS 2023) transferred policies from simulation for parts with 0.5 to 0.6 mm clearance. With up to 2 mm of position noise it fully inserted pegs in 76.7% of trials and gears in 92.5%. Failures came from slip in the gripper and from wedging.
- **[AutoMate](https://arxiv.org/abs/2407.08028)** (2024) covers 100 assemblies and reports 84.5 to 86.5% real-world success over 20 of them.
- **[HIL-SERL](https://arxiv.org/abs/2410.21845)** (2024) trains on the real robot with human corrections. It reports 100% over 100 trials on tasks such as RAM insertion after 1 to 2.5 hours in most cases (6 hours for a timing belt). The imitation baselines averaged 49.7%. Each policy covers one task and one setup.

### Why precision stays hard

1. Errors of several millimetres from calibration, grasp and arm exceed sub-millimetre clearances; see the error budget in [Perception for Manipulation](01_perception_for_manipulation.md).
2. The first grasp propagates. ACT's authors note that a few millimetres at the first grasp became more than 10 mm at insertion.
3. Contact is stiff and switches on and off, so small position errors cause large force changes.
4. Demonstrations average over human variation, while a tight fit accepts only a narrow band.

Compliance and force feedback at the last millimetre are settled practice. It is contested whether more demonstrations, real-world reinforcement learning or better touch sensing closes the remaining gap. A sensible start is two compliant arms with grippers, wrist cameras, chunked imitation from 50 to 200 demonstrations, and reinforcement learning only for the one or two precise steps.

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

For **Bimanual and Dexterous Tasks**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for bimanual and dexterous tasks, and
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

**Dexterous and bimanual capability is now reported in longer, more realistic runs.** All results below are company-reported.

- **Physical Intelligence π\*0.6:** all-day espresso making, hours of laundry folding and factory box assembly, according to the company's blog.
- **Dyna Robotics:** more than 24 hours of continuous napkin folding at above 99% success.
- **ByteDance GR-3** (July 2025): long-horizon bimanual mobile tasks.
- **Gemini Robotics 2** (July 2026) reports per-task dexterity rates:
  - 92% for unscrewing a light bulb;
  - 40% on the Ziplock-bag task, which DeepMind describes as sealing the bag;
  - 44% for tying a trash bag.

These figures illustrate both progress and how task-dependent reliability remains.

**Hardware and sensing**

- Figure 03 added palm cameras and tactile fingertips.
- Microsoft's Rho-alpha (January 2026) adds tactile sensing. According to a Microsoft researcher, those signals bypass the vision-language model and go directly to the action expert.
- OmniRetarget generates interaction-preserving humanoid loco-manipulation data from human motion. It received one of two ICRA 2026 Best Conference Paper Awards.

**Update: October to December 2026**

- **Reinforcement learning on the robot** raised three contact-rich insertion tasks in GR00T 2 [from 40-76% to 88-96% success](https://research.nvidia.com/labs/gear/gr00t-2/).
- **Dexterous hands gain more from human video than grippers.** [DexWLA](https://arxiv.org/abs/2612.35449) reports gains 2.4 times larger, and 65% zero-shot success on ten real tasks.
- **Tactile pretraining.** [LingBot-Touch](https://technology.robbyant.com/lingbot-touch) (November 2026) releases tactile encoders trained on 4,983 hours from three sensor types.

**Sources:** [π\*0.6 / RECAP](https://arxiv.org/abs/2511.14759) · [GR-3 (ByteDance)](https://arxiv.org/abs/2507.15493) · [Gemini Robotics 2 (DeepMind)](https://deepmind.google/blog/gemini-robotics-2-brings-whole-body-intelligence-to-robots/) · [Figure 03 (Figure)](https://www.figure.ai/news/introducing-figure-03) · [Rho-alpha (Microsoft Research)](https://www.microsoft.com/en-us/research/story/advancing-ai-for-the-physical-world/) · [OmniRetarget](https://arxiv.org/abs/2509.26633) · [ICRA Best Conference Paper Award (IEEE RAS)](https://www.ieee-ras.org/awards-recognition/conference-awards/ieee-icra-best-conference-paper-award/)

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
| RoboTwin 2.0 | simulated bimanual manipulation | task success | Fifty dual-arm tasks on five embodiments with domain randomization |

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

- [A Bimanual Manipulation Taxonomy, RA-L 2022](https://h2t.iar.kit.edu/pdf/Krebs2022.pdf)
- [Learning Dexterous In-Hand Manipulation, 2018](https://arxiv.org/abs/1808.00177)
- [DeXtreme: Transfer of Agile In-hand Manipulation from Simulation to Reality, 2022](https://arxiv.org/abs/2210.13702)
- [Visual Dexterity: In-Hand Reorientation of Novel and Complex Object Shapes, Science Robotics 2023](https://arxiv.org/abs/2211.11744)
- [Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware (ACT and ALOHA), 2023](https://arxiv.org/abs/2304.13705)
- [ALOHA Unleashed: A Simple Recipe for Robot Dexterity, 2024](https://arxiv.org/abs/2410.13126)
- [IndustReal: Transferring Contact-Rich Assembly Tasks from Simulation to Reality, RSS 2023](https://arxiv.org/abs/2305.17110)
- [Precise and Dexterous Robotic Manipulation via Human-in-the-Loop Reinforcement Learning (HIL-SERL), 2024](https://arxiv.org/abs/2410.21845)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
