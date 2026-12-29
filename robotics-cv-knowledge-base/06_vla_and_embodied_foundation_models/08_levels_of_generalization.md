# Levels of Generalization

> **Last Updated:** 2026-12-29  
> **Level:** Advanced  
> **Why It Matters for Robotics:** Embodied foundation models place visual representation learning inside a perception-memory-reasoning-action loop, where errors alter the next observation and can cause physical failure. Levels of Generalization must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Language Conditioned Control](09_language_conditioned_control.md), [Generalist vs Specialist](07_generalist_vs_specialist.md), [Knowledge Base Index](../INDEX.md)

## Overview

A VLA maps visual observations, language, and robot state to actions, often by adapting a pretrained VLM and adding an action decoder. Architectures differ in action tokenization, continuous regression, diffusion or flow heads, action chunking, memory, and control hierarchy. The central constraint is multi-timescale operation: semantic reasoning can run at a few hertz, while stable contact and whole-body control may require tens to hundreds of hertz. World models instead learn predictive state transitions and can support imagination or planning; hybrid systems increasingly combine both.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

"Generalizes to unseen environments" can describe a moved cup or a new house. The ladder below is a teaching device for this note, built from the axes used in STAR-Gen, The Colosseum, LIBERO-Plus and the RT-2 and π0.5 evaluations. Each level adds one kind of novelty, and each has its own test. The trial minimums and the 2026 status column are this database's own judgement.

### A six-level ladder

| Level | What is new at test time | Test design | Typical status in 2026 |
|---|---|---|---|
| L0 | Nothing beyond reset noise | Training objects and poses, at least 50 trials | Solved for many tasks |
| L1 | Pose, lighting, distractors, camera | Change one factor at a time, then two together | Brittle to camera and start pose |
| L2 | Object instances of a known category | At least 10 held-out instances, varied size and shape | Good with 30 or more training objects |
| L3 | Whole scenes or buildings | At least 5 unseen rooms, no data from them | Reached for some pick, place and tidy tasks |
| L4 | Instructions, object-skill combinations | Same scene, several feasible commands | Weak; policies often ignore the command |
| L5 | A motion never demonstrated, or a new body | Verb or robot absent from all training data | Rare, mostly shown for simple motions |

The levels are not strictly ordered in difficulty. A policy can pass L3 and fail L1 if the wrist camera is remounted.

STAR-Gen (2025) gives the finer vocabulary. It splits perturbations into visual, semantic and behavioral, defines 22 axes from combinations of the three, and asks one practical question per axis: does the change alter only the input, or does it also require different motion? A new tablecloth is visual. "Put the carrot in the sink" in place of "on the plate" is semantic and behavioral. Behavioral novelty is the hardest because pretrained vision and language features cannot supply new motor commands.

### Published claims placed on the ladder

- **L1, simulation.** The Colosseum (RSS 2024) perturbed 20 tasks along 14 factors. Success of five models fell by 30–50% per factor and by at least 75% when factors were combined.
- **L1, simulation.** LIBERO-Plus (October 2025) moved OpenVLA-OFT from 97.1% to 59.7% with camera changes and to 37.2% with different robot initial states. π0 fell from 94.2% to 15.8% and 6.6%.
- **L2 and L3 for a single task.** Lin et al. (ICLR 2025) trained on 32 environments, each with one distinct object and 50 demonstrations. The policies reached about 90% success in new environments with new objects of the same category.
- **L3 for multi-stage tasks.** π0.5 (April 2025, company authors) was tested in three real homes absent from training. A model trained on 104 locations performed about as well as a control that had data from the test homes. The mobile-manipulation data behind it was about 400 hours, 2.4% of the first training phase.
- **L2 to L4 semantics.** RT-2 (CoRL 2023) averaged 62% on unseen objects, backgrounds and environments, against 32% for RT-1. Its authors state that it gained no new motions, so this is not an L5 result.
- **L4 across robots.** RT-2-X (55B) scored 75.8% on skills that its robot had never demonstrated but another robot in the mixture had. RT-2 scored 27.3%. Removing that robot's data gave 42.8%.

### Designing a test for one level

1. Write the base task and record its L0 score with the same operator, robot and day.
2. Perturb a single factor. Keep the others fixed, and photograph each initial state so that all policies face the same one.
3. Report the ratio of perturbed to base success as well as the raw score. A policy that falls from 95% to 60% and one that falls from 65% to 60% have different problems.
4. For L4, use commands that are all feasible in the same scene. If only one action is possible, success says nothing about language.
5. For L5, publish a search of the training data for the verb and the object pair. Overlap in a large mixture is the usual reason that a claimed L5 result is really L2.

BridgeV2-STAR in the STAR-Gen paper is a worked example, with 55 perturbed conditions covering 13 axes on a WidowX arm. With few trials per condition, individual cells are noisy, and the pattern across axes is what can be trusted.

### What is settled and what is not

Settled: scene and object diversity buys L2 and L3 far more efficiently than repeated demonstrations in one place, and scores from the training scenes do not predict L1.

Contested: whether web-pretrained language transfers to action at L4 without robot data that forces the policy to listen, and whether any L5 result survives a careful audit of training overlap. Evidence for the first is collected in [Language Conditioned Control](09_language_conditioned_control.md).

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

A VLA policy models an action sequence conditioned on multimodal history and a
goal:

```math
\pi_\theta(a_{t:t+H-1}\mid o_{t-K:t},q_{t-K:t},\ell,e),
```

where $`q`$ is proprioception, $`\ell`$ is language, and $`e`$ identifies the
embodiment or action convention. The horizon $`H`$, observation window $`K`$,
control rate, and execution strategy are part of the model definition. A
one-step policy, an open-loop action chunk, and a receding-horizon diffusion
policy induce different closed-loop systems even when trained on the same
trajectories.

For **Levels of Generalization**, the paper-level specification should name the random variables,
coordinate frames, prediction horizon, and decision interface. It should also
state assumptions that are often hidden: static versus dynamic scene,
calibrated versus drifting sensors, known versus open-set objects, rigid versus
deformable interactions, and whether test-time adaptation or human correction
is allowed. These assumptions define the actual problem more precisely than the
model name.

### A Factorized Generalization Cube

Generalization should be indexed by held-out factors rather than labeled
zero-shot. Let $`G=(g_o,g_s,g_t,g_\ell,g_e,g_d,g_\tau)`$ denote novelty in
objects, scenes, tasks, language, embodiment, dynamics, and time. A test split
is a subset of this cube. Holding out object instances while preserving category
and scene is much easier than simultaneously changing object, layout, camera,
and embodiment. Papers should publish the exact split generator and report each
axis separately before presenting a combined score.

Compositional generalization requires more than unseen instructions. The model
must recombine known entities, relations, skills, and constraints in
combinations absent from training. Design contrast sets where language changes
while the scene is fixed, the scene changes while language is fixed, and
physical feasibility contradicts semantic plausibility. This distinguishes
grounding from memorized co-occurrence.

### Adaptation Curves

For a new domain, report success as a function of target demonstrations,
gradient updates, and wall-clock interaction. Include zero-shot performance,
few-shot adaptation, and training from scratch. Area under this adaptation
curve is more informative than one arbitrary budget. Track catastrophic
forgetting on source tasks and recalibration after adaptation. A model that
adapts quickly but destroys prior safety behavior is not generally reusable.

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

1. Which latent variables are necessary and sufficient for levels of generalization, and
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

Recent claims make the "generalize along which axis" question concrete:

- **π0.7:** zero-shot transfer of shirt folding to a bimanual UR5e for which no laundry-folding data had been collected (arXiv 2604.15483). Success was 80%, against 80.6% for expert teleoperators new to the task on that robot.
- **DreamZero:** a relative improvement of more than 42% on unseen tasks from 10–20 minutes of video-only demonstrations by another robot or by humans. The authors call absolute success rates moderate (arXiv 2602.15922).
- **Physical Intelligence human-to-robot work:** transfer to tasks seen only in human video (December 2025).

These correspond to different rows of the taxonomy above: embodiment, task composition and data modality. They should not be merged into a single "generalization" score.

Benchmarks have not kept pace:

- **Saturating benchmarks:** LIBERO is near saturation, with reported averages of 98% and above.
- **Distributed real-world evaluation:** RoboArena (CoRL 2025) ranks policies by blind pairwise comparisons on DROID setups that evaluators choose themselves. This tests open-ended generalization but confounds the axes unless tasks are logged and stratified.

**Update: October to December 2026**

- **Recombining skills still fails.** Even with training on multi-step plans, VLAs [almost completely fail to recombine learned skills into an unseen task](https://arxiv.org/abs/2612.30380), although each skill works alone.
- **High benchmark scores can be memorized.** Models above 90% on LIBERO [fall to 0% when objects, positions, instructions or environments change](https://arxiv.org/abs/2510.03827).
- **Learning from one example.** [Skild S1](https://www.skild.ai/blogs/s1) (August 2026, company-reported) reaches 66% on unseen long tasks when prompted with one video, against 9% for a language prompt. [GEN-1.5](https://generalistai.com/blog/gen-1.5) reports 59% over ten tasks from a demonstration of a few seconds.
- **Contact is the boundary for general models.** Real success of multimodal models fell [from 80.0% to 47.6% to 0.0%](https://arxiv.org/abs/2610.34527) over three levels of contact difficulty, with three trials per task.

**Sources:** [π0.7](https://arxiv.org/abs/2604.15483) · [DreamZero](https://arxiv.org/abs/2602.15922) · [Human-to-robot transfer](https://arxiv.org/abs/2512.22414) · [RoboArena](https://arxiv.org/abs/2506.18123) · [RLinf-VLA (LIBERO results)](https://arxiv.org/abs/2510.06710)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| RT-1 | 2022 | robot transformer | Scaled multi-task real-robot behavior |
| RT-2 | 2023 | VLA | Represented actions as language-like tokens |
| OpenVLA | 2024 | open VLA | Released a reproducible 7B VLA |
| Octo | 2024 | open policy | Generalist transformer trained across robot datasets |
| pi0 | 2024 | flow VLA | Used a flow-matching action expert |
| Helix | 2025 | humanoid VLA | Separated 7-9 Hz semantics from 200 Hz control |
| GR00T N1 | 2025 | open humanoid VLA | Dual-system open model trained on robot, human-video, and synthetic data |
| SmolVLA | 2025 | compact open VLA | Trains on one GPU using community-collected LeRobot data |
| Gemini Robotics 1.5 / 2 | 2025 | reasoner + VLA | Pairs an embodied-reasoning planner with a VLA; version 2 adds whole-body humanoid control |
| pi\*0.6 (RECAP) | 2025 | RL-refined VLA | Advantage-conditioned RL from experience and interventions |
| GR00T N1.6 / N1.7 | 2025 | humanoid VLA | Open humanoid policy with a Cosmos vision-language backbone |
| DreamZero | 2026 | world action model | Jointly predicts video and actions; precursor of GR00T 2 |
| pi0.7 | 2026 | steerable VLA | Prompts mix subtask text, metadata, and subgoal images |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| Open X-Embodiment | cross-embodiment policy learning | per-task success | Aggregates heterogeneous robot experience |
| LIBERO | lifelong manipulation | task success | Tests transfer and interference |
| CALVIN | language-conditioned long horizon | sequence completion | Measures chained skill execution |
| LIBERO-Plus | VLA robustness | success under perturbation | Seven perturbation axes expose brittleness behind high LIBERO scores |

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

- [A Taxonomy for Evaluating Generalist Robot Manipulation Policies (STAR-Gen), RA-L 2025](https://arxiv.org/abs/2503.01238)
- [THE COLOSSEUM: A Benchmark for Evaluating Generalization for Robotic Manipulation, RSS 2024](https://arxiv.org/abs/2402.08191)
- [LIBERO-Plus: In-depth Robustness Analysis of Vision-Language-Action Models, arXiv 2025](https://arxiv.org/abs/2510.13626)
- [Data Scaling Laws in Imitation Learning for Robotic Manipulation, ICLR 2025](https://arxiv.org/abs/2410.18647)
- [π0.5: a Vision-Language-Action Model with Open-World Generalization, arXiv 2025](https://arxiv.org/abs/2504.16054)
- [RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control, CoRL 2023](https://arxiv.org/abs/2307.15818)
- [Open X-Embodiment / RT-X](https://robotics-transformer-x.github.io/)
- [OpenVLA](https://openvla.github.io/)
- [Octo](https://octo-models.github.io/)
- [Physical Intelligence pi0](https://www.pi.website/blog/pi0)
- [Physical Intelligence pi0.5](https://www.pi.website/blog/pi05)
- [Figure Helix](https://www.figure.ai/news/helix)
- [Gemini Robotics](https://deepmind.google/blog/gemini-robotics-brings-ai-into-the-physical-world/)
- [NVIDIA GR00T](https://developer.nvidia.com/isaac/gr00t)
- [Physical Intelligence pi\*0.6 (RECAP)](https://arxiv.org/abs/2511.14759)
- [Gemini Robotics 1.5](https://deepmind.google/blog/gemini-robotics-15-brings-ai-agents-into-the-physical-world/)
- [V-JEPA 2](https://arxiv.org/abs/2506.09985)
- [RoboArena](https://arxiv.org/abs/2506.18123)
- [NVIDIA Cosmos](https://nvidianews.nvidia.com/news/nvidia-launches-cosmos-3-the-open-frontier-foundation-model-for-physical-ai)
- [NVIDIA GR00T 2](https://research.nvidia.com/labs/gear/gr00t-2/)
- [PhAIL real-robot benchmark](https://arxiv.org/abs/2612.16633)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
