# OpenVLA Octo and Open Models

> **Last Updated:** 2026-12-29  
> **Level:** Advanced  
> **Why It Matters for Robotics:** Embodied foundation models place visual representation learning inside a perception-memory-reasoning-action loop, where errors alter the next observation and can cause physical failure. OpenVLA Octo and Open Models must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [RT-1 RT-2 RT-X](02_rt1_rt2_rtx.md), [pi0 GR00T Helix](04_pi0_gr00t_helix.md), [Knowledge Base Index](../INDEX.md)

> **Frontier note:** Very recent / subject to rapid change. Company-reported demonstrations are treated as evidence of a direction, not as independent proof of general capability.

## Overview

A VLA maps visual observations, language, and robot state to actions, often by adapting a pretrained VLM and adding an action decoder. Architectures differ in action tokenization, continuous regression, diffusion or flow heads, action chunking, memory, and control hierarchy. The central constraint is multi-timescale operation: semantic reasoning can run at a few hertz, while stable contact and whole-body control may require tens to hundreds of hertz. World models instead learn predictive state transitions and can support imagination or planning; hybrid systems increasingly combine both.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

OpenVLA and Octo made generalist robot-policy research inspectable. OpenVLA released a 7B-parameter VLA initialized from a vision-language backbone and trained on a large Open X-Embodiment mixture, together with adaptation recipes. Octo released smaller transformer policies with flexible observation and action readouts. Both enable controlled studies of data mixtures, parameter-efficient fine-tuning, action normalization, and deployment that are impossible with API-only systems.

Their openness does not erase the infrastructure gap. Closed labs may possess larger fleets, higher-quality teleoperation, consistent hardware, failure logs, safety engineering, and proprietary evaluation sites. Public mixtures contain inconsistent camera views, action conventions, labels, and success criteria. Reproducing pretraining also requires substantial accelerator resources and careful dataset weighting.

The open ecosystem is most valuable as a measurement platform. Researchers can freeze visual encoders, compare LoRA against full fine-tuning, test action tokenizers or diffusion heads, audit catastrophic forgetting, and evaluate on LIBERO, CALVIN, SimplerEnv, or local robots. LeRobot further standardizes dataset formats, policies, and lower-cost hardware.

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

For **OpenVLA Octo and Open Models**, the paper-level specification should name the random variables,
coordinate frames, prediction horizon, and decision interface. It should also
state assumptions that are often hidden: static versus dynamic scene,
calibrated versus drifting sensors, known versus open-set objects, rigid versus
deformable interactions, and whether test-time adaptation or human correction
is allowed. These assumptions define the actual problem more precisely than the
model name.

### Reproducibility as a Scientific Variable

Open models make questions accessible that closed demonstrations cannot answer:
which layers encode language grounding, how action tokenization affects
precision, whether parameter-efficient adaptation matches full fine-tuning, and
how performance changes under quantization or smaller visual backbones.
OpenVLA emphasizes adaptation of a large pretrained multimodal backbone with
tokenized actions. Octo emphasizes a generalist transformer policy and flexible
task or observation tokenization across heterogeneous robot data. Their design
differences should be studied under a common target task rather than inferred
from separate benchmark tables.

An adaptation study should specify checkpoint provenance, exact dataset
episodes, action normalization, image preprocessing, optimizer state, number of
gradient updates, random seeds, and deployment controller. LoRA rank, frozen
layers, and mixed-precision settings affect both compute and capacity. A fair
comparison reports wall-clock training, peak memory, inference latency, and
closed-loop trials. Offline action error is useful for detecting broken
pipelines but is not a policy metric because many actions are valid and small
errors can have state-dependent consequences.

### Open-Model Research Agenda

High-value experiments include swapping visual encoders while holding the
action decoder fixed; probing whether features encode depth, support, and
object permanence; testing calibration and camera shifts; and measuring the
data needed to adapt to a new embodiment. Release-quality work should include a
deployment script, normalization statistics, controller frequency, safety
limits, and raw per-trial outcomes. Without these, weights alone do not provide
reproducibility.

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

1. Which latent variables are necessary and sufficient for OpenVLA Octo and open models, and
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

The open ecosystem broadened considerably after mid-2025.

**Open or partly open models**

- **SmolVLA** (Hugging Face, June 2025, arXiv 2506.01844): a 450M-parameter VLA with a flow-matching action expert, trained on fewer than 30,000 community episodes.
- **π0, π0-FAST and π0.5 checkpoints** in Physical Intelligence's `openpi` repository (π0.5 weights and a PyTorch port in September 2025; the code is Apache-2.0, and Gemma terms also ship with the repository).
- **X-VLA** (0.9B, ICLR 2026).
- **RDT2** (Tsinghua; weights September 2025, paper arXiv 2602.03310, ICML 2026). It is trained on more than 10,000 hours of UMI-style human demonstrations, in a residual-VQ variant and a flow-matching variant.
- **Galaxea G0** with the Galaxea Open-World Dataset (more than 500 hours of mobile bimanual data).
- **Ant Group's LingBot-VLA** (January 2026), about 20,000 hours from nine dual-arm embodiments.
- **Ai2's MolmoAct** (Apache-2.0 model, CC-BY data).
- **NVIDIA GR00T N1.5 and N1.6**, then **N1.7** with a commercially usable license (GTC, March 2026).

**LeRobot as the integration point**

LeRobot v0.6.0 (July 2026) added:

- world-model policies;
- GR00T N1.7 and further VLAs;
- reward-model APIs;
- standardized `lerobot-eval` simulation benchmarks;
- DAgger-style rollouts with human corrections.

**What remains closed or uneven**

- Proprietary data collection still dominates the largest data scales: Generalist reports more than 500,000 hours for GEN-1, and Physical Intelligence, Figure and Tesla do not release raw data.
- Licenses vary between non-commercial and Apache-2.0 within the same model family, so check the license of each checkpoint.
- Open-model comparisons increasingly use the same arenas (RoboArena, RoboChallenge) rather than only LIBERO, which is close to saturation.

**Update: October to December 2026**

- **[LeRobot v0.7.0](https://huggingface.co/blog/lerobot/lerobot-release-v070)** (November 2026) adds four world action models and four VLAs. Its evaluation tool now reports 95% Wilson intervals. NVIDIA has agreed to buy Hugging Face, with closing expected in the first half of 2027.
- **[MolmoAct 2](https://arxiv.org/abs/2605.02881)** (Ai2, May 2026): full code, weights and a 720-hour bimanual dataset.
- **[Xiaomi-Robotics-0](https://arxiv.org/abs/2602.12684)** (February 2026): 4.7B parameters with asynchronous execution.
- **[LingBot-VLA 2.0](https://technology.robbyant.com/lingbot-vla-v2)** (July 2026): 6B parameters, trained on 50,000 robot hours and 10,000 egocentric hours.
- **[Qwen-RobotManip](https://arxiv.org/abs/2606.17846)** (June 2026): about 38,100 hours assembled only from open datasets and human video.
- **[Optimist](https://maxsobolmark.com/optimist/)** (December 2026): a 14B open model that imagines video before decoding actions.
- **[PEAR](https://arxiv.org/abs/2611.18562)** (November 2026): reinforcement learning in simulation turns an open 27B vision-language model into a direct robot controller, with 60% success on a real dual-arm robot.
- **Not open yet:** the GR00T 2 project page still promised code "in December" on December 29, and no checkpoint was found on Hugging Face.

**Sources:** [SmolVLA](https://arxiv.org/abs/2506.01844) · [X-VLA](https://arxiv.org/abs/2510.10274) · [RDT2](https://arxiv.org/abs/2602.03310) · [Galaxea dataset and G0](https://arxiv.org/abs/2509.00576) · [LingBot-VLA](https://arxiv.org/abs/2601.18692) · [MolmoAct (Ai2)](https://allenai.org/blog/molmoact) · [GR00T N1.7 model card](https://huggingface.co/nvidia/GR00T-N1.7-3B) · [LeRobot v0.6.0](https://huggingface.co/blog/lerobot-release-v060) · [GEN-1 (Generalist AI)](https://generalistai.com/blog/gen-1)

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
