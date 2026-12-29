# 2026 Current Frontier

> **Last Updated:** 2026-12-29  
> **Level:** Frontier  
> **Why It Matters for Robotics:** This is a very recent, rapidly changing area; claims here are dated and should be distinguished from independently reproduced evidence. 2026 Current Frontier must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [2025 Breakthroughs](02_2025_breakthroughs.md), [Spatial Intelligence](04_spatial_intelligence.md), [Knowledge Base Index](../INDEX.md)

> **Frontier note:** Very recent / subject to rapid change. Company-reported demonstrations are treated as evidence of a direction, not as independent proof of general capability.

## Overview

The frontier is converging on heterogeneous co-training, continuous action generators, hierarchical reasoning, cross-embodiment transfer, open-world semantics, and predictive scene models. Demonstrations have improved faster than standardized evaluation. Key unknowns include whether scaling curves persist outside curated setups, how much autonomy is present in company videos, whether learned policies recover from rare contact failures, and how reliability changes over hours rather than short episodes. 2026 evidence should therefore be read as provisional unless accompanied by methods, data, and repeatable tests.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

This note describes the 2026 frontier as of December 29, 2026. Most performance figures come from the developers of the systems. Independent replication is named where it exists.

### The year in five shifts

1. **Whole-body control became a learned skill.** Figure's [Helix 02](https://www.figure.ai/news/helix-02) (January) placed a 1 kHz learned controller beneath a 200 Hz visuomotor policy. [Gemini Robotics 2](https://deepmind.google/blog/gemini-robotics-2-brings-whole-body-intelligence-to-robots/) (July) extended a VLA to full humanoids, with 46-76% pickup success depending on the surface. [SuperMimic](https://arxiv.org/abs/2610.28480), the CoRL Best Paper, trained a humanoid tracking policy in hours through a differentiable world model.
2. **World action models joined VLAs as a default design.** [DreamZero](https://arxiv.org/abs/2602.15922) (February) and [Cosmos 3](https://nvidianews.nvidia.com/news/nvidia-launches-cosmos-3-the-open-frontier-foundation-model-for-physical-ai) (May) led to [GR00T 2](https://research.nvidia.com/labs/gear/gr00t-2/) (November), which predicts video and actions together.
3. **Policies gained memory and steerability.** [MEM](https://arxiv.org/abs/2603.03596) and [RoboTTT](https://arxiv.org/abs/2607.15275) extend usable history to minutes. [π0.7](https://arxiv.org/abs/2604.15483) accepts prompts that mix text, metadata and goal images.
4. **General multimodal models became robot policies.** A frozen [GPT-6 Astra](https://arxiv.org/abs/2609.24170) ranked first among 41 policies on RoboDojo in September. By December such models led the [PhAIL](https://arxiv.org/abs/2612.16633) physical benchmark on completion rate, at a fraction of the speed of learned policies.
5. **Evaluation caught up and corrected the record.** An [audit of five simulation benchmarks](https://arxiv.org/abs/2606.04233) found that a tiny model without language input nearly matches the best LIBERO results.

### What the best evidence says

| Question | Best evidence in 2026 | Reading |
|---|---|---|
| Are world action models better than VLAs? | [Matched comparison](https://arxiv.org/abs/2612.41454): 62 wins and 20 ties in 114 simulated tasks; 78% against 72% in real tasks | A modest advantage that depends on video supervision |
| Can policies recombine known skills? | [Compositionality study](https://arxiv.org/abs/2612.30380): almost complete failure | Unsolved |
| How do robots compare with people? | [PhAIL](https://arxiv.org/abs/2612.16633): 81.1% for the best language model, 95.6% for human teleoperators, at most 37% for any autonomous system on multi-step tasks | Simple tasks are close, sequences are far |
| Does human video help? | [GR00T 2](https://research.nvidia.com/labs/gear/gr00t-2/): progress rises from 50% to 70% with the full set | Yes according to NVIDIA; the best way to select data is disputed |
| Can a humanoid do factory work? | [Atlas pilot](https://bostondynamics.com/blog/actions-and-agents-for-long-horizon-work/): 98% of sequences, one intervention about every 20 minutes, half speed | Close to useful under supervision |

### Long tasks

The [2026 BEHAVIOR Challenge](https://behavior.stanford.edu/challenge/) winner completed 48.2% of 100 simulated household tasks. It is a [vision-language agent that writes and repairs programs](https://arxiv.org/abs/2612.35965) and calls learned policies where they fit. Explicit structure is therefore competitive again, now written by a model instead of a person. Physical Intelligence reports that [π1](https://hol.org/blog/physical-intelligence-pi1) (December 16) keeps half of the expected progress on tasks of almost seven minutes. The company ran that test itself.

### Perception

Feed-forward reconstruction of dynamic scenes won the CVPR 2026 Best Paper award ([D4RT](https://arxiv.org/abs/2512.08924)). SAM 3, DINOv3 and VGGT-style models are standard front ends. Policies still fail on simple perceptual changes: they [reach for the location seen in training even when their attention follows the moved object](https://arxiv.org/abs/2611.32206).

### What was still missing at the end of 2026

- Reliability over months, with every intervention counted. The Atlas pilot covered one week.
- Independent replication of the scaling laws reported by companies.
- Open weights for the strongest systems. GR00T 2 had been promised for December and was not found by December 29.
- Force and touch as inputs to the largest models.
- Safe behavior from general models. The first real-robot test of GPT-6 Astra was stopped because of unsafe actions.

### Reading rule

Before accepting a 2026 claim, find the number of trials, the interventions, the speed relative to a person, and who ran the test. Prefer physical results with confidence intervals to simulation scores, and prefer simulation scores that report perturbed versions of the benchmark.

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

Frontier evidence should be represented as a set of dated claims
$`C=\{(c_i,s_i,t_i,r_i)\}`$, where $`s_i`$ is the source, $`t_i`$ the date, and
$`r_i`$ a reproducibility level. A peer-reviewed paper, an open checkpoint, a
company technical report, and a demonstration video provide different evidence.
They should not be collapsed into a single capability ranking. Claims about
generality require explicit train-test boundaries and claims about autonomy
require accounting for resets, interventions, remote operation, and selection.

For **2026 Current Frontier**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for 2026 current frontier, and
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
| OpenVLA | 2024 | open VLA | Made VLA training and adaptation inspectable |
| pi0 | 2024 | flow VLA | Joined pretrained semantics with continuous action generation |
| Gemini Robotics | 2025 | VLA | Extended a multimodal model toward dexterous physical action |
| Helix | 2025 | humanoid VLA | Demonstrated asynchronous semantic and 200 Hz control |
| pi0.5 | 2025 | VLA | Targeted unseen-home generalization with heterogeneous co-training |
| pi\*0.6 (RECAP) | 2025 | RL-refined VLA | Advantage-conditioned RL from experience and interventions |
| Gemini Robotics 1.5 / 2 | 2025 | reasoner + VLA | Pairs an embodied-reasoning planner with a VLA; version 2 adds whole-body humanoid control |
| V-JEPA 2 | 2025 | latent world model | Self-supervised video model with action-conditioned planning |
| Helix 02 | 2026 | humanoid VLA | Adds a 1 kHz learned whole-body controller beneath the 200 Hz policy |
| Cosmos 3 | 2026 | world foundation model | Open model unifying physical reasoning, video generation, and actions |
| GR00T 2 | 2026 | world action model | Predicts future video and actions together across grippers, hands, and humanoids |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| SimplerEnv | VLA evaluation | real-to-sim correlation and success | Attempts scalable policy comparison |
| LIBERO | knowledge transfer | task success | Tests several generalization regimes |
| BEHAVIOR-1K | household activities | task and predicate success | Moves evaluation toward long-horizon physical state change |
| RoboArena | distributed real-robot evaluation | pairwise preference ranking | Crowd-sourced blind A/B comparisons of generalist policies |
| BEHAVIOR Challenge 2025 | long-horizon household tasks | partial-credit Q-score | Fifty full-length tasks expose the long-horizon gap |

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
