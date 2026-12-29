# Language Conditioned Control

> **Last Updated:** 2026-12-29  
> **Level:** Advanced  
> **Why It Matters for Robotics:** Embodied foundation models place visual representation learning inside a perception-memory-reasoning-action loop, where errors alter the next observation and can cause physical failure. Language Conditioned Control must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Levels of Generalization](08_levels_of_generalization.md), [Embodiment Scaling Questions](10_embodiment_scaling_questions.md), [Knowledge Base Index](../INDEX.md)

## Overview

A VLA maps visual observations, language, and robot state to actions, often by adapting a pretrained VLM and adding an action decoder. Architectures differ in action tokenization, continuous regression, diffusion or flow heads, action chunking, memory, and control hierarchy. The central constraint is multi-timescale operation: semantic reasoning can run at a few hertz, while stable contact and whole-body control may require tens to hundreds of hertz. World models instead learn predictive state transitions and can support imagination or planning; hybrid systems increasingly combine both.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

A language-conditioned policy $`\pi(a\mid o,\ell)`$ must react differently to the same image when the instruction changes. Many trained policies do not. This section explains how language enters the network, why it gets ignored, how to detect that, and which interfaces make language useful.

### How language enters the network

| Mechanism | How it works | Used in | Main property |
|---|---|---|---|
| FiLM | An instruction embedding scales and shifts visual feature channels | BC-Z, RT-1, OpenVLA-OFT+ | Cheap; visual features depend on the command before the policy sees them |
| Cross-attention | Action tokens query text tokens | RDT-1B, GR00T N1 | Handles long text; image tokens can crowd it out |
| Joint token sequence | Text and image tokens share one transformer | RT-2, Octo, OpenVLA, π0 | Inherits VLM knowledge; attention to text is not guaranteed |
| Goal image or pointed pixel | Language is grounded by another model first | Octo goal images, Steerable Policies | Precise; needs a grounding stage |

FiLM computes $`\gamma(\ell)\odot F+\beta(\ell)`$ for a feature map $`F`$. RDT-1B alternates image and text cross-attention between layers because injecting both in every layer let the far more numerous image tokens overshadow the text.

### Evidence that policies ignore language

- **Blank instructions.** In [LIBERO-Plus](https://arxiv.org/abs/2510.13626) (2025), OpenVLA-OFT on the object suite performed almost as well with the instruction removed.
- **Nonsense instructions.** In [LIBERO-PRO](https://arxiv.org/abs/2510.03827) (2025), replacing the command with random characters left the trajectories nearly unchanged.
- **Counterfactual instructions.** LIBERO-CF (CoRL 2026) keeps the scene and asks for a different, feasible task. OpenVLA-OFT approached the requested object 4.7% of the time and performed the original training task 78.6% of the time. π0.5 was best among the baselines, with 30.8% grounding and 13.2% success.
- **Real robots.** [OpenVLA-OFT](https://arxiv.org/abs/2502.19645) without FiLM followed the instruction 33% of the time in two ALOHA tasks, which is what random choice among the options gives. With FiLM it had the best grounding of all systems tested.

The cause is in the data. If every training image of a closed drawer is paired with "open the drawer", the image alone predicts the action, and gradient descent has no reason to use $`\ell`$. CAST calls this posterior collapse. Standard LIBERO scores rarely reveal it, because in most suites each scene layout belongs to one task. LIBERO-Goal, where one scene hosts ten goals, is the exception, and vision-only scores are lower there.

### Testing it

Fix the scene and run $`M`$ instructions, all feasible. Record two numbers separately:

- the **grounding rate**, the fraction of trials in which the robot approaches the object or location named in the command;
- the **success rate**, the fraction in which it also completes the task.

Compare grounding with chance level $`1/M`$, and add a blank-instruction control. A policy with high grounding and low success has a motor problem. A policy with high success on the training command and chance-level grounding has a language problem. Ten trials for each of four instructions already separates 25% from 80%.

### Fixes, from cheapest to most expensive

1. **Relabel existing data.** CAST asks a VLM what other instruction could apply at a given state and attaches matching atomic actions. It doubled success over the same VLA without relabeling, with no new robot data.
2. **Strengthen conditioning at inference.** Counterfactual Action Guidance runs a language-free branch and amplifies the difference between the two action predictions. On LIBERO-CF it raised π0.5 grounding by 9.7 points without training and by 15.5 with a separate vision-action model.
3. **Change the architecture.** Add FiLM or alternate the conditioning, as described above.
4. **Collect several tasks per scene.** BridgeData V2 did this deliberately. It is the most reliable fix, because it removes the shortcut at the source.

### Hierarchical interfaces

Long instructions are usually split. A high-level model reads the user's request and the image and emits a short command; a low-level policy executes it. The design choice is how fine the command is:

- **Skills** ("pick up the sponge"). [SayCan](https://arxiv.org/abs/2204.01691) (2022) chose among a fixed skill list. Hi Robot (2025) uses a VLM to produce these commands and to react to interjections such as "leave it alone".
- **Language motions** ("move arm forward"). RT-H predicts them as an intermediate step. It beat RT-2 by 15% on diverse tasks, because dissimilar tasks share the same small motions.
- **Mixed levels.** Steerable Policies (2026) accept subtasks, motions and pixel coordinates, so the high-level model can choose the level that the low-level policy handles best.

Finer commands generalize better and are easier to correct, and they demand more calls to the high-level model.

### Corrections

Spoken corrections cost far less than teleoperated ones. YAY Robot reports gains from 15% to 50% on long bimanual tasks when a person gave live verbal corrections, and to 45% without the person after the high-level policy was fine-tuned on those corrections. RT-H fine-tuned on language-motion corrections beat RT-2 fine-tuned on teleoperated interventions by 50%. This works only if the low-level policy already obeys small commands, so pass the grounding test first.

### Default choice

Start from a pretrained VLA, collect at least two feasible tasks in every scene, log grounding separately from success, and add a VLM planner once single commands are followed reliably. How to split test conditions is covered in [Levels of Generalization](08_levels_of_generalization.md).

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

For **Language Conditioned Control**, the paper-level specification should name the random variables,
coordinate frames, prediction horizon, and decision interface. It should also
state assumptions that are often hidden: static versus dynamic scene,
calibrated versus drifting sensors, known versus open-set objects, rigid versus
deformable interactions, and whether test-time adaptation or human correction
is allowed. These assumptions define the actual problem more precisely than the
model name.

### Grounding and Ambiguity

Language-conditioned control contains at least four subproblems: reference
resolution, goal-state inference, task decomposition, and motor execution.
An instruction such as “put the cup beside the plate” leaves reference frame,
distance tolerance, grasp choice, collision constraints, and final orientation
implicit. Dataset conventions often resolve these ambiguities consistently,
allowing a policy to succeed without representing them. Counterfactual scenes
and clarification options are needed to test genuine grounding.

A useful factorization is

```math
p(a\mid o,\ell)=\sum_g p(a\mid o,g)\,p(g\mid o,\ell),
```

where $`g`$ is an explicit or latent grounded goal. This separates language
errors from control errors and allows interventions: replace the inferred goal
with ground truth and measure the remaining motor gap. End-to-end models can be
analyzed with the same logic by probing or decoding their latent goal state.

### Pragmatic Evaluation

Test paraphrases, negation, relational swaps, distractors, impossible
instructions, and underspecified requests. Measure clarification quality and
safe refusal, not only completion. Human evaluation should use blinded raters
and a written success rubric. For interactive correction, report how many
turns and physical actions are required to recover, and whether corrections
generalize beyond the episode.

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

1. Which latent variables are necessary and sufficient for language conditioned control, and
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

Language is increasingly used as an intermediate control channel rather than only as a task specification.

- **Gemini Robotics-ER 1.5, 1.6 and 2**
  - They decompose instructions, call tools and track progress; ER 2 (July 2026) adds multi-robot collaboration.
  - They hand natural-language steps to a VLA.
  - ER 1.6 (April 2026) added gauge and instrument reading developed with Boston Dynamics.
- **π0.7 (April 2026)** accepts mixed prompts: subtask text, metadata about desired speed and quality, and subgoal images. "How to do it" becomes steerable at test time.
- **Physical Intelligence's MEM** writes text summaries of past events as long-horizon memory.

These designs make language a loggable, auditable interface between reasoning and control. However, they also inherit language-model failure modes, such as confident but wrong progress reports and plausible but unexecutable plans. Verification should therefore include grounded success detection, not only the model's own narration.

**Update: October to December 2026**

- **Language models as the controller.** [GPT-6 Astra](https://arxiv.org/abs/2609.24170) outputs end-effector targets directly. The authors stopped the real-robot test because of unsafe actions.
- **Scene geometry matters more than prompting.** A controlled study found that a small interface with scene geometry raised the RoboDojo score of such agents [from 29.7 to 50.3](https://arxiv.org/abs/2611.16009).
- **Trained policies still ignore instructions.** [Counterfactual instruction tests](https://arxiv.org/abs/2602.17659) (CoRL 2026 spotlight) show VLAs following visual shortcuts. Another study found six VLAs [reaching for the training location although their attention tracked the moved object](https://arxiv.org/abs/2611.32206).

**Sources:** [Gemini Robotics 1.5 technical report](https://arxiv.org/abs/2510.03342) · [Gemini Robotics-ER 1.6](https://deepmind.google/blog/gemini-robotics-er-1-6/) · [Gemini Robotics ER 2](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/gemini-robotics-er-2/) · [π0.7](https://arxiv.org/abs/2604.15483) · [MEM](https://arxiv.org/abs/2603.03596)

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

- [FiLM: Visual Reasoning with a General Conditioning Layer, AAAI 2018](https://arxiv.org/abs/1709.07871)
- [When Vision Overrides Language: Evaluating and Mitigating Counterfactual Failures in VLAs, CoRL 2026](https://arxiv.org/abs/2602.17659)
- [CAST: Counterfactual Labels Improve Instruction Following in Vision-Language-Action Models, arXiv 2025](https://arxiv.org/abs/2508.13446)
- [RT-H: Action Hierarchies Using Language, arXiv 2024](https://arxiv.org/abs/2403.01823)
- [Hi Robot: Open-Ended Instruction Following with Hierarchical Vision-Language-Action Models, ICML 2025](https://arxiv.org/abs/2502.19417)
- [Yell At Your Robot: Improving On-the-Fly from Language Corrections, RSS 2024](https://arxiv.org/abs/2403.12910)
- [Steerable Vision-Language-Action Policies for Embodied Reasoning and Hierarchical Control, arXiv 2026](https://arxiv.org/abs/2602.13193)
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
