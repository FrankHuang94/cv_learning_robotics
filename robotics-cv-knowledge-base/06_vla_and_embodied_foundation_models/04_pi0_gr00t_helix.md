# pi0 GR00T Helix

> **Last Updated:** 2026-12-29  
> **Level:** Advanced  
> **Why It Matters for Robotics:** Embodied foundation models place visual representation learning inside a perception-memory-reasoning-action loop, where errors alter the next observation and can cause physical failure. pi0 GR00T Helix must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [OpenVLA Octo and Open Models](03_openvla_octo_and_open_models.md), [World Models for Robotics](05_world_models_for_robotics.md), [Knowledge Base Index](../INDEX.md)

> **Frontier note:** Very recent / subject to rapid change. Company-reported demonstrations are treated as evidence of a direction, not as independent proof of general capability.

## Overview

A VLA maps visual observations, language, and robot state to actions, often by adapting a pretrained VLM and adding an action decoder. Architectures differ in action tokenization, continuous regression, diffusion or flow heads, action chunking, memory, and control hierarchy. The central constraint is multi-timescale operation: semantic reasoning can run at a few hertz, while stable contact and whole-body control may require tens to hundreds of hertz. World models instead learn predictive state transitions and can support imagination or planning; hybrid systems increasingly combine both.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

pi0, GR00T, and Helix represent different bets on physical foundation models. Physical Intelligence's pi0 couples a pretrained vision-language model to a flow-matching action expert, producing continuous action chunks for several embodiments. pi0.5, published April 22, 2025, extends the recipe with heterogeneous co-training over web multimodal tasks, cross-embodiment data, multiple environments, and verbal instruction traces; it alternates high-level textual subtask prediction with 50-step, one-second low-level action chunks.

NVIDIA's GR00T program is organized as a humanoid foundation-model and data-generation stack rather than only a single policy. It combines multimodal reasoning, embodiment-specific action modules, Isaac simulation, synthetic motion or video generation, and deployment tooling. Its strategic significance is integration across simulation, data processing, training, and hardware partners. Public versions and claims evolve rapidly, so exact comparisons require dated technical reports.

Figure's Helix, announced February 20, 2025, uses two jointly trained systems. A 7B open-weight VLM runs at 7-9 Hz and emits a semantic latent; an 80M visuomotor transformer runs at 200 Hz and outputs continuous upper-body targets for wrists, fingers, torso, and head. Figure reports about 500 hours of teleoperated data, asynchronous inference on two onboard GPUs, 35-DoF upper-body control, novel-object picking, and two-robot coordination. These are company-reported results rather than public benchmark reproduction.

The comparison is not a leaderboard. pi0 emphasizes a reusable continuous action expert and heterogeneous co-training; GR00T emphasizes a platform-scale synthetic-data and humanoid ecosystem; Helix emphasizes onboard, high-rate, high-dimensional control through timescale separation. Humanoids must coordinate gaze, torso, balance, hands, and whole-body reach while self-motion changes perception, making embodiment and deployment architecture central.

A VLA is not merely a VLM with an action head: training must align observations with temporally coherent actions, encode robot state, represent embodiment, and remain stable under closed-loop distribution shift. Discrete action tokens integrate naturally with autoregressive backbones but quantize control; continuous heads preserve precision; diffusion and flow heads represent multimodal trajectories at additional inference cost. Action chunking amortizes latency but reduces reactivity.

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

For **pi0 GR00T Helix**, the paper-level specification should name the random variables,
coordinate frames, prediction horizon, and decision interface. It should also
state assumptions that are often hidden: static versus dynamic scene,
calibrated versus drifting sensors, known versus open-set objects, rigid versus
deformable interactions, and whether test-time adaptation or human correction
is allowed. These assumptions define the actual problem more precisely than the
model name.

### Three Distinct System Hypotheses

These systems should not be grouped merely because they target general-purpose
robots. The pi0 family tests whether a pretrained multimodal backbone plus a
continuous flow-based action expert can scale across tasks and embodiments.
GR00T is better interpreted as an integrated program spanning data generation,
simulation, multimodal pretraining, and humanoid adaptation. Helix tests an
asynchronous hierarchy in which a slower semantic model conditions a compact
high-rate visuomotor policy. The scientific hypotheses concern action
distribution, data infrastructure, and timescale separation respectively.

For flow matching, define a path between noise $`a^0`$ and demonstrated action
chunks $`a^1`$, for example $`a^\tau=(1-\tau)a^0+\tau a^1`$. A network predicts
the velocity field $`v_\theta(a^\tau,\tau,c)`$ under context $`c`$, minimizing
$`\mathbb{E}\|v_\theta-(a^1-a^0)\|^2`$. At inference, integrating the learned
field maps noise to a conditional action sample. The important robotics
variables are solver steps, chunk horizon, receding-horizon execution, and the
frequency at which visual context is refreshed.

For a two-system humanoid policy, the interface latent is a potential
bottleneck and a useful object of study. Does it encode object identity,
spatial target, desired contact, phase, or a complete motor plan? Probe it with
linear prediction, intervention, stale-latent tests, and bandwidth reduction.
Evaluate whether the fast policy can reject an obsolete semantic command after
the scene changes. A hierarchy is only robust if information can flow quickly
enough to stop or revise action, not merely initiate it.

### Evidence Standard

Company-reported demonstrations should be documented with exact dates and
treated as system evidence, not independent replication. A serious comparison
needs common tasks, matched hardware access, transparent training data, and
identical intervention accounting, which are generally unavailable. The
appropriate scholarly response is to compare disclosed mechanisms and derive
falsifiable experiments, while avoiding capability rankings unsupported by a
shared protocol.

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

1. Which latent variables are necessary and sufficient for pi0 GR00T Helix, and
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

**Physical Intelligence**

- **π\*0.6 with RECAP** (November 2025, arXiv 2511.14759). RECAP stands for RL with Experience and Corrections via Advantage-conditioned Policies.
  - Method: offline-RL pretraining of the generalist VLA; a value function labels advantages over all data; the policy is conditioned on those advantages; the loop iterates on autonomous rollouts and teleoperator interventions.
  - Reported results: throughput more than doubled and failure rates roughly halved on the hardest tasks (diverse laundry folding and espresso making), with smaller but clear gains on box assembly and simple laundry.
- **Human-to-robot transfer** (December 2025, arXiv 2512.22414): transfer from egocentric human video emerges once robot pretraining is diverse enough in scenes, tasks and embodiments.
- **MEM** (March 2026): memory module.
- **RL Token** (blog March 2026; arXiv 2604.23073, April 2026): online RL fine-tuning of a VLA with minutes to a few hours of real-robot practice.
- **π0.7** (April 2026, arXiv 2604.15483): a "steerable" generalist that the authors report matches its RL-tuned π\*0.6 specialists.
- **Pi API beta** (mid-October 2026, trade-press coverage): hosted fine-tuning and inference.

**NVIDIA GR00T**

- **N1.5** (May 2025): trained partly on synthetic "GR00T-Dreams" trajectories.
- **N1.6** (December 2025): 3B parameters, with an internal Cosmos-Reason-2B variant as the vision-language backbone and added whole-body teleoperation data.
- **N1.7** (announced in early access at GTC on March 16, 2026; weights on Hugging Face in April; general availability in July). Code is Apache-2.0 and weights are under the NVIDIA Open Model License, which permits commercial use.
- **GR00T N2 preview** (March 2026), built on the DreamZero world action model. It was presented in November 2026 as GR00T 2, described below.
- **Isaac GR00T Reference Humanoid** (announced May 31, 2026, at GTC Taipei; availability from Unitree planned for late 2026): a Unitree H2 Plus body, Sharpa Wave hands and Jetson Thor compute.

**Figure**

- **Figure 03** (October 2025): a hardware redesign around Helix, with palm cameras, tactile fingertips and wireless charging.
- **Helix 02** (January 2026):
  - adds the 1 kHz S0 whole-body controller;
  - was shown loading and unloading a dishwasher autonomously for four minutes (61 actions) without resets.
- **BMW deployment** (BMW press release, June 25, 2026): Figure 03 robots will take on logistics sequencing at the Spartanburg plant. This follows a Figure 02 pilot that BMW says supported production of more than 30,000 X3 vehicles.

Unit counts and multi-hour shift claims beyond these sources remain company-reported or secondary.

**Update: October to December 2026**

- **π1** (Physical Intelligence, December 16, 2026)
  - The headline metric is a "physical task horizon": the length of task, measured by expert teleoperation time, at which expected progress falls to 50%. The company reports [6 min 53 s, against 39 s for π0.7](https://hol.org/blog/physical-intelligence-pi1).
  - The metric counts half of the progress, which is weaker than half of the tasks completed. The company ran all tests and released no weights.
- **GR00T 2** (NVIDIA, November 9, 2026), announced earlier as GR00T N2
  - Pretraining used [402,730 hours of human video, 10,184 hours of handheld gripper data and 23,500 hours of teleoperation](https://research.nvidia.com/labs/gear/gr00t-2/).
  - On 50 tasks never shown on the target robot it reports 40% success without further data and 95% after five demonstrations per task.
  - The [whitepaper](https://research.nvidia.com/labs/gear/gr00t-2/assets/gr00t2_whitepaper.pdf) lists limits: 0.8 s of history, no tactile input, and a large loss of dexterity in the on-robot version.
- **Figure**
  - [Helix 2.5](https://www.figure.ai/news/helix-2-5-zero-shot-30-home-generalization) (September 2026): 56% success on three whole-body tasks in 30 unseen homes, against 9% without human-video pretraining. Interventions counted as failures.
  - [The Loop](https://www.figure.ai/news/introducing-the-loop-real-world-reinforcement-learning-at-fleet-scale) (December 2026): 400 robots learning dishwashing by real-world reinforcement learning, with no success figures.

**Sources:** [π\*0.6 / RECAP](https://arxiv.org/abs/2511.14759) · [Human-to-robot transfer](https://arxiv.org/abs/2512.22414) · [MEM](https://arxiv.org/abs/2603.03596) · [RL Token](https://arxiv.org/abs/2604.23073) · [π0.7](https://arxiv.org/abs/2604.15483) · [GR00T N1.6 (NVIDIA GEAR)](https://research.nvidia.com/labs/gear/gr00t-n1_6/) · [GTC 2026: GR00T N1.7 and N2 (NVIDIA)](https://nvidianews.nvidia.com/news/nvidia-and-global-robotics-leaders-take-physical-ai-to-the-real-world) · [Isaac GR00T Reference Humanoid (NVIDIA)](https://nvidianews.nvidia.com/news/nvidia-open-humanoid-robot-reference-design) · [Helix 02 (Figure)](https://www.figure.ai/news/helix-02) · [Figure 03 at Spartanburg (BMW Group)](https://newsroom.bmwgroup.com/global/bmw-group-advances-the-use-of-physical-ai-in-production-with-figure-03-project-in-spartanburg)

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
