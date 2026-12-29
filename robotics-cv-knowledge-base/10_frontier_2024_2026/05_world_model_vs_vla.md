# World Model vs VLA

> **Last Updated:** 2026-12-29  
> **Level:** Frontier  
> **Why It Matters for Robotics:** This is a very recent, rapidly changing area; claims here are dated and should be distinguished from independently reproduced evidence. World Model vs VLA must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Spatial Intelligence](04_spatial_intelligence.md), [Robotics CV Open Problems](06_robotics_cv_open_problems.md), [Knowledge Base Index](../INDEX.md)

> **Frontier note:** Very recent / subject to rapid change. Company-reported demonstrations are treated as evidence of a direction, not as independent proof of general capability.

## Overview

The frontier is converging on heterogeneous co-training, continuous action generators, hierarchical reasoning, cross-embodiment transfer, open-world semantics, and predictive scene models. Demonstrations have improved faster than standardized evaluation. Key unknowns include whether scaling curves persist outside curated setups, how much autonomy is present in company videos, whether learned policies recover from rare contact failures, and how reliability changes over hours rather than short episodes. 2026 evidence should therefore be read as provisional unless accompanied by methods, data, and repeatable tests.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

VLAs and world models make different primary commitments. A VLA directly models actions conditioned on observations and instructions; a world model predicts future states conditioned on actions and leaves action selection to planning or a learned policy. VLAs exploit demonstration supervision efficiently and can run reactively. World models expose counterfactual structure and can reuse predictions across goals, but accurate long-horizon physical prediction is harder than action imitation.

VLAs usually provide lower control latency because they emit an action or chunk in one policy pass, although large backbones and autoregressive decoding can still be slow. World-model planning requires evaluating candidate trajectories and can exceed real-time budgets; latent models and short model-predictive horizons reduce the cost. Interpretability is mixed: generated video is inspectable but may be physically false, while an explicit VLA subgoal can be understandable even if its motor latent is opaque.

Data efficiency depends on the target. Demonstrations strongly constrain useful actions but cover a narrow behavior distribution. A world model can learn from broader transitions and potentially reuse passive video, yet action-free data cannot identify intervention effects. VLAs transfer semantic priors and skill patterns; world models may transfer dynamics or object permanence if their state is compositional. Both fail under unseen contact, materials, or embodiment.

The likely convergence is hierarchical: a VLA proposes goals or action chunks, a predictive model evaluates consequences and detects surprise, and a fast specialist controller executes. The world model may predict occupancy, object state, contact events, or value-relevant latent features rather than pixels. Likewise, a VLA may internally learn predictive representations. The useful distinction is architectural accountability, not branding.

A VLA is not merely a VLM with an action head: training must align observations with temporally coherent actions, encode robot state, represent embodiment, and remain stable under closed-loop distribution shift. Discrete action tokens integrate naturally with autoregressive backbones but quantize control; continuous heads preserve precision; diffusion and flow heads represent multimodal trajectories at additional inference cost. Action chunking amortizes latency but reduces reactivity.

World models learn $`p(z_{t+1}\mid z_t,a_t)`$ or longer-horizon predictive distributions. Pixel prediction retains appearance but spends capacity on irrelevant detail; latent prediction can focus on controllable state but risks discarding contact-relevant geometry. Passive video pretraining teaches dynamics priors without intervention semantics, while action-conditioned robot data identifies causal transitions. Planning can optimize imagined trajectories, retrieve skills, or train policies from synthetic rollouts, but model exploitation and compounding error remain severe.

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

For **World Model vs VLA**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for world model vs VLA, and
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

**The 2026 answer to "world model or VLA" is increasingly "both in one network".**

World action models predict future observations and actions jointly. Examples are:

- NVIDIA's DreamZero, the precursor of GR00T 2;
- Cosmos 3;
- Unitree's UnifoLM-WMA-0.

1X's January 2026 world model is a two-stage relative: a 14B video model imagines the rollout and a separately trained inverse-dynamics model recovers the actions.

In all of these systems action learning becomes partly an inverse-dynamics problem on imagined futures.

**Latent-predictive alternatives keep the separation.** V-JEPA 2-AC and RoboJEPA plan in representation space rather than pixels and keep a distinct planner. AMI Labs says it is building in the same direction.

**Accountability.** The distinction argued above, architectural accountability, still applies. Joint models should report:

- how much of their competence comes from the video prior versus action data;
- control rate (DreamZero reports 7 Hz closed-loop);
- whether imagined rollouts are checked against reality before execution.

**Update: October to December 2026**

- **The first controlled comparison favors world action models, with conditions.** With matched backbones, action experts and data, the world action model [won 62 of 114 simulated tasks, with 20 ties](https://arxiv.org/abs/2612.41454). Its lead was 1.05 points on LIBERO and 9.08 points on the perturbed LIBERO-Pro. In real tasks it scored 78% against 72%.
- **The benefit needs video supervision.** The same model trained without it was worse than the VLA in all six settings.
- **Coupling matters more than content.** [Nine variants with equally readable video features](https://arxiv.org/abs/2612.21654) differ widely out of distribution, and the best still reaches only about 14% there.
- **A new third option.** General multimodal models that control the robot directly are now competitive on simple tasks and fail as contact demands rise.

**Sources:** [DreamZero](https://arxiv.org/abs/2602.15922) · [Cosmos 3](https://arxiv.org/abs/2606.02800) · [1X world model](https://www.1x.tech/discover/world-model-self-learning) · [UnifoLM-WMA-0 (Unitree)](https://raw.githubusercontent.com/unitreerobotics/unifolm-world-model-action/main/README.md) · [V-JEPA 2](https://arxiv.org/abs/2506.09985) · [RoboJEPA](https://arxiv.org/abs/2610.10515) · [AMI Labs](https://amilabs.xyz/)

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
