# Long Horizon Task Execution

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Perception becomes useful only when it closes the loop: selecting goals, constraining plans, detecting contact and progress, and triggering recovery. Long Horizon Task Execution must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Bimanual and Dexterous Tasks](03_bimanual_and_dexterous_tasks.md), [Task and Motion Interface](05_task_and_motion_interface.md), [Knowledge Base Index](../INDEX.md)

## Overview

Manipulation emphasizes pose, affordance, contact, and object-state change; navigation emphasizes localization, free space, semantics, and persistent memory. Long-horizon behavior needs both fast reactive feedback and slower task-level reasoning. Open-loop action chunks improve throughput but accumulate model error; fully reactive control can be myopic and computationally expensive. Practical systems mix learned visuomotor policies, geometric constraints, skill libraries, and explicit monitors.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### The arithmetic of long tasks

If a task needs $`n`$ steps in sequence, its success rate is the product of the step rates:

```math
P(\text{task}) = \prod_{i=1}^{n} p_i
```

| Success per step | 10 steps | 20 steps | 50 steps |
|---|---|---|---|
| 95% | 60% | 36% | 8% |
| 98% | 82% | 67% | 36% |
| 99% | 90% | 82% | 61% |
| 99.9% | 99% | 98% | 95% |

This assumes independent steps, which is optimistic. In the original [CALVIN](https://arxiv.org/abs/2112.03227) paper the best baseline completed the first instruction in 48.9% of chains. Independence would predict 2.8% for five in a row; the measured value was 0.08%. Each skill leaves the scene in a state the next one has rarely seen. The same effect exists inside a policy: [Ross et al.](https://arxiv.org/abs/1011.0686) show that the cost of behavior cloning can grow with the square of the horizon when the learner drifts away from expert states.

Retrying changes the picture. Let $`d`$ be the probability that a failure is detected and can still be repaired. One retry gives

```math
p' = p + (1-p)\,d\,p
```

With $`p = 0.9`$ and $`d = 0.8`$, a step rises to 0.972, and a 20-step task from 12% to 57%. Detecting failures is usually cheaper than making every skill almost perfect.

### Who decides the next step

| Sequencer | Strength | Weakness |
|---|---|---|
| State machine | Simple, easy to certify | Transitions multiply as recovery cases are added |
| Behavior tree | Modular; retries and fallbacks are explicit | Needs a reliable condition check for every branch |
| Symbolic planner (PDDL) | Finds new orders, respects preconditions | Needs a complete symbolic state |
| Language model | Handles open instructions and unusual cases | May propose infeasible steps |
| Policy that predicts its own subtask | One model, trained end to end | Hard to inspect; learns only demonstrated orders |

A [behavior tree](https://arxiv.org/abs/2005.05842) sends a tick from the root at a fixed rate, and each node returns success, failure or running. Because conditions are checked again on every tick, the tree reacts when an earlier result is undone. Nav2 uses this structure.

Language models need external checks. In [Valmeekam et al.](https://arxiv.org/abs/2305.15771) (NeurIPS 2023), GPT-4 produced executable plans in about 12% of cases on average across planning domains. [SayCan](https://arxiv.org/abs/2204.01691) scored candidate skills with learned value functions and chose correct sequences for 84% of 101 instructions; it executed 74%. For its long-horizon group the figures were 73% and 47%. Newer models plan better, and execution is now more often the bottleneck. [π0.5](https://arxiv.org/abs/2504.16054) (2025) predicts a subtask in text before acting and performed cleaning behaviors of 10 to 15 minutes in homes absent from training.

### Knowing when a step is finished

A step can end too early, leaving a false state, or never end. Useful signals are:

- **Predicate checks:** object in the gripper, door angle above a threshold, item inside the bin.
- **Timeouts:** a limit such as two to three times the median duration of successful runs.
- **Progress estimates:** [Generative Value Learning](https://arxiv.org/abs/2411.04549) asks a vision-language model to order shuffled frames by progress, which avoids the trivial answer that later frames are always better.
- **Policy consistency:** [Sentinel](https://arxiv.org/abs/2410.04640) (CoRL 2024) detects erratic behavior from disagreement between successive action chunks and uses a slower vision-language model to find stalled progress. In a real test with 20 rollouts it reached 95% detection accuracy.

[Inner Monologue](https://arxiv.org/abs/2207.05608) shows the value of feedback. Over 120 real evaluations, with and without human disturbances, SayCan alone completed 30.8%. Adding success detection gave 48.7%, and adding object recognition as well gave 60.4%. The object feedback was supplied by humans.

### Recovery and memory

Recovery should escalate: repeat the skill, change the grasp or viewpoint, undo to a known state, replan, then ask for help. Skill chaining methods such as [T-STAR](https://arxiv.org/abs/2111.07999) and [Sequential Dexterity](https://arxiv.org/abs/2309.00987) reduce failures at the joints by training skills to end in states from which the next can start.

Memory matters once different moments look the same. On the [BEHAVIOR-1K](https://arxiv.org/abs/2403.09227) trash-collection task, adding three steps of observation history raised success from 42% to 63%, because the robot must know which places it has already cleaned. A minimal record holds completed steps, the last seen location and time of each object, and the number of failed attempts per step.

### What benchmarks show

- **[FurnitureBench](https://arxiv.org/abs/2305.12821)** (RSS 2023): real assembly lasting 60 to 230 s. Neither imitation nor offline reinforcement learning joined a single pair of parts in the full task; insertion alone succeeded in 0 to 20% of trials.
- **BEHAVIOR-1K** (2024 paper): end-to-end reinforcement learning scored 0% on three household activities, while policies choosing among action primitives exceeded 40%. On a real robot the learned policy scored 0%, and an ideal action sequence chosen by a human reached about 22%.

These results predate current VLA models, and scores have risen since. The structural lesson holds: abstraction shortens the horizon, and low-level reliability sets the ceiling.

**Default choice:** a behavior tree or short program as the backbone, learned skills as leaves, a check after every step, and a language model for interpreting requests and unusual failures. Report success per step as well as per task, together with the number of retries.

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

For **Long Horizon Task Execution**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for long horizon task execution, and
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

**Long-horizon memory and recovery received direct architectural attention.**

- **Physical Intelligence's MEM** (March 2026) combines a short-horizon video memory with self-written text summaries, supporting tasks longer than ten minutes.
- **Helix 02** demonstrated a four-minute, 61-action dishwasher sequence without resets.
- **Gemini Robotics-ER 2** (July 2026) adds real-time video understanding, progress tracking and multi-robot coordination.

**Evaluation evidence is less flattering.** The BEHAVIOR Challenge 2025 winner reached only about 26% partial-credit Q-score across 50 simulated household tasks.

In May 2026 Figure livestreamed Figure 03 robots sorting packages, planned as an 8-hour shift and, by press accounts, extended to about 200 hours. The "no failures" statement is the CEO's. Minor errors such as dropped packages were reported, and no independent audit or intervention log was found.

**Update: October to December 2026**

- **Longer memory.** [RoboTTT](https://arxiv.org/abs/2607.15275) completes a five-minute, ten-stage assembly that no baseline finishes.
- **Program-writing agents.** The winner of the [2026 BEHAVIOR Challenge](https://arxiv.org/abs/2612.35965) completed 48.2% of 100 simulated household tasks by combining generated programs with learned policies.
- **Task length as a metric.** Physical Intelligence measures the task length at which progress falls to half, and reports [almost seven minutes for π1](https://hol.org/blog/physical-intelligence-pi1).
- **Real factory work.** Boston Dynamics reports [98% completed part sequences and one intervention about every 20 minutes](https://bostondynamics.com/blog/actions-and-agents-for-long-horizon-work/) for Atlas in a one-week test.

**Sources:** [MEM](https://arxiv.org/abs/2603.03596) · [Helix 02 (Figure)](https://www.figure.ai/news/helix-02) · [Gemini Robotics ER 2](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/gemini-robotics-er-2/) · [BEHAVIOR 2025 winning entry](https://arxiv.org/abs/2512.06951) · [Figure 200-hour run (heise, press)](https://www.heise.de/en/news/Figure-AI-demonstrates-robot-in-200-hour-work-deployment-11306832.html)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| MoveIt | 2012 | planning framework | Connects perception to collision-aware manipulation |
| SayCan | 2022 | language planning | Grounds language plans with skill affordances |
| Diffusion Policy | 2023 | visuomotor policy | Models multimodal action sequences |
| Mobile ALOHA | 2024 | mobile manipulation | Demonstrates whole-body imitation learning |
| SayCan | 2022 | hierarchical agent | Grounded language plans with skill values |
| VoxPoser | 2023 | planning | Composes language and 3D value maps |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| CALVIN | long-horizon manipulation | completed instruction chains | Stresses memory and sequencing |
| Habitat | embodied navigation | SPL, success | Scalable navigation evaluation |
| ManiSkill | simulated manipulation | task success | Standardized contact-rich tasks |
| ALFRED | language-guided household tasks | task and goal-condition success | Long-horizon perception and planning |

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

- [A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning (DAgger), AISTATS 2011](https://arxiv.org/abs/1011.0686)
- [A Survey of Behavior Trees in Robotics and AI, 2020](https://arxiv.org/abs/2005.05842)
- [Inner Monologue: Embodied Reasoning through Planning with Language Models, 2022](https://arxiv.org/abs/2207.05608)
- [CALVIN: A Benchmark for Language-Conditioned Policy Learning for Long-Horizon Robot Manipulation Tasks, RA-L](https://arxiv.org/abs/2112.03227)
- [FurnitureBench: Reproducible Real-World Benchmark for Long-Horizon Complex Manipulation, RSS 2023](https://arxiv.org/abs/2305.12821)
- [BEHAVIOR-1K: A Human-Centered, Embodied AI Benchmark, 2024](https://arxiv.org/abs/2403.09227)
- [Yell At Your Robot: Improving On-the-Fly from Language Corrections, 2024](https://arxiv.org/abs/2403.12910)
- [Unpacking Failure Modes of Generative Policies: Runtime Monitoring of Consistency and Progress (Sentinel), CoRL 2024](https://arxiv.org/abs/2410.04640)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
