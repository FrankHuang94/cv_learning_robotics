# VLA Model Architectures

> **Last Updated:** 2026-12-29  
> **Level:** Advanced  
> **Why It Matters for Robotics:** Embodied foundation models place visual representation learning inside a perception-memory-reasoning-action loop, where errors alter the next observation and can cause physical failure. VLA Model Architectures must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Overview Roadmap](00_overview_roadmap.md), [RT-1 RT-2 RT-X](02_rt1_rt2_rtx.md), [Knowledge Base Index](../INDEX.md)

## Overview

A VLA maps visual observations, language, and robot state to actions, often by adapting a pretrained VLM and adding an action decoder. Architectures differ in action tokenization, continuous regression, diffusion or flow heads, action chunking, memory, and control hierarchy. The central constraint is multi-timescale operation: semantic reasoning can run at a few hertz, while stable contact and whole-body control may require tens to hundreds of hertz. World models instead learn predictive state transitions and can support imagination or planning; hybrid systems increasingly combine both.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

A VLA consumes images, language instructions, and usually proprioceptive state, then predicts robot actions. It differs from a VLM with an action head because the training distribution is sequential and intervention-dependent: actions change camera pose, contact, object state, and future observations. The model must learn temporal alignment, embodiment conventions, controller semantics, and closed-loop correction, none of which follows automatically from image-text pretraining.

Common architectures pair a ViT or VLM visual encoder with a language backbone and one of four action decoders. Discrete token decoders quantize action dimensions and reuse autoregressive next-token training, as in RT-2-style formulations; continuous regression heads are efficient but average incompatible strategies; diffusion heads represent multimodal action sequences through iterative denoising; flow-matching heads learn a continuous transport field. Action chunking predicts several future controls at once, improving throughput at the cost of feedback frequency.

Short-horizon control asks the network to react locally, often at 10-50 Hz or faster. Long-horizon behavior additionally needs task decomposition, memory, termination prediction, and recovery. Humanoids sharpen the constraint: vision-language inference may run below 10 Hz while balance, fingers, and contact loops require 100-1000 Hz. Helix addresses this through an asynchronous 7-9 Hz semantic system and 200 Hz visuomotor system; other stacks place a VLA above conventional whole-body controllers.

Internally, VLAs must resolve referring expressions, parse object parts and support relations, infer occlusion and depth, identify grasp regions, track state changes, and distinguish reachable from merely visible objects. Internet pretraining supplies semantic breadth, but metric pose, force, friction, and embodiment-specific reachability still come primarily from robot data, geometry modules, or interaction.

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

For **VLA Model Architectures**, the paper-level specification should name the random variables,
coordinate frames, prediction horizon, and decision interface. It should also
state assumptions that are often hidden: static versus dynamic scene,
calibrated versus drifting sensors, known versus open-set objects, rigid versus
deformable interactions, and whether test-time adaptation or human correction
is allowed. These assumptions define the actual problem more precisely than the
model name.

### Tokenization, Fusion, and Action Heads

Suppose image patches produce tokens $`v`$, language produces $`w`$,
proprioception produces $`q`$, and previous actions produce $`u`$. Early fusion
applies a shared transformer to $`[v,w,q,u]`$; late fusion encodes modalities
separately and combines them through cross-attention; a two-tower policy keeps a
large semantic backbone separate from a small action expert. Early fusion
maximizes interaction capacity but is expensive at control rate. Late fusion
can cache language or visual context but may bottleneck fine correspondence.
Two-system designs make rate separation explicit and permit embodiment-specific
experts, at the cost of deciding what information crosses the interface.

Discrete action modeling minimizes cross-entropy over bins or learned action
tokens. Its advantages are stable sequence training and compatibility with
language-model infrastructure; its liabilities are quantization, awkward
multivariate coupling, and sensitivity to action normalization. Gaussian
regression minimizes a continuous likelihood but tends to average distinct
strategies. Mixture-density, diffusion, and flow heads model multimodality at
increasing computational cost. Comparisons must equalize horizon, parameter
count, observation history, and inference budget. Otherwise an apparent
decoder advantage may actually come from more visual context or more control
updates.

### Architectural Ablations

A minimum ablation matrix removes language pretraining, freezes versus tunes the
vision backbone, varies proprioceptive input, replaces the action head, changes
chunk length, and tests with and without temporal history. Report both mean
success and failure composition. If removing language barely affects motor
tasks, the model may be a visual policy with an instruction selector rather
than a genuinely grounded VLA. If longer history helps only in the original
scene, the model may memorize reset dynamics instead of tracking state.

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

1. Which latent variables are necessary and sufficient for VLA model architectures, and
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

Recent architectures make the multi-timescale interface more explicit.

**Hierarchy and control rates**

- **Helix 02** (Figure, January 2026, company blog) inserts a 1 kHz learned whole-body controller (S0) beneath the 200 Hz S1 policy. Figure says S0 was trained on more than 1,000 hours of human motion data and replaced about 109,000 lines of hand-written C++ control code.
- **Gemini Robotics 1.5** (September 2025) "thinks before acting": it produces an explicit reasoning trace before emitting motor commands. Gemini Robotics-ER 1.5 acts as an orchestrator that can call tools such as web search.

**Chunked execution and memory**

- **Real-Time Chunking** (Physical Intelligence, June 2025) treats asynchronous chunked execution as an inpainting problem. While the robot executes the current chunk, the next chunk is generated by flow matching, constrained to agree with the actions that will still be executing. PI reports that this works better than ACT-style temporal ensembling.
- **MEM** (Physical Intelligence, arXiv 2603.03596, March 2026) adds memory at two scales. A video encoder covers the short horizon. Self-written text summaries cover up to about 15 minutes, enabling tasks longer than ten minutes.

**Conditioning interfaces**

- **π0.7** (April 2026, arXiv 2604.15483, authors' own evaluation) makes the prompt itself a control interface. Prompts can combine subtask language, episode metadata such as desired quality and speed, and subgoal images. The paper describes a model of roughly 5B parameters: a Gemma 3 4B backbone plus an 860M-parameter flow-matching action expert.

**Cross-embodiment encoding**

- **X-VLA** (arXiv 2510.10274, ICLR 2026) uses learnable per-source "soft prompts" to absorb heterogeneity, with a 0.9B flow-matching model built from standard Transformer encoders.
- **MolmoAct** (Ai2, August 2025) inserts depth-aware perception tokens and an image-space waypoint plan before low-level actions. The intermediate state is therefore inspectable.

The architectural question has shifted from "which action head" to "which intermediate representations, rates and conditioning channels are exposed between reasoning and control".

**Update: October to December 2026**

- **[RoboTTT](https://arxiv.org/abs/2607.15275)** (CoRL 2026 Best Student Paper) adds test-time-training layers whose fast weights store history. Context reaches 8,000 time steps at constant latency, and performance rises 87% over single-step context.
- **[GR00T 2](https://research.nvidia.com/labs/gear/gr00t-2/)** (NVIDIA, November 2026) is a 2B-parameter diffusion transformer that denoises future video and an action chunk together. Its on-robot version runs at 124 ms on Jetson Thor, and dexterous success falls from 68.6% to 34.3% in that version.
- **[π1](https://www.i-scoop.eu/physical-intelligence-pi1/)** (Physical Intelligence, December 2026, read through secondary coverage) pretrains actions together with text, images and video. It combines an 8B multimodal reasoner, an action and video predictor, and a value function.
- **[MolmoAct 2](https://arxiv.org/abs/2605.02881)** (Ai2, May 2026) connects a flow-matching expert to every layer of a discrete-token backbone and releases code and data.

**Sources:** [Helix 02 (Figure)](https://www.figure.ai/news/helix-02) · [Gemini Robotics 1.5 technical report](https://arxiv.org/abs/2510.03342) · [Real-Time Chunking](https://arxiv.org/abs/2506.07339) · [MEM](https://arxiv.org/abs/2603.03596) · [π0.7](https://arxiv.org/abs/2604.15483) · [X-VLA](https://arxiv.org/abs/2510.10274) · [MolmoAct](https://arxiv.org/abs/2508.07917)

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
