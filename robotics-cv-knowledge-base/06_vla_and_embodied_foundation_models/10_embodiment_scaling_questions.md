# Embodiment Scaling Questions

> **Last Updated:** 2026-12-29  
> **Level:** Advanced  
> **Why It Matters for Robotics:** Embodied foundation models place visual representation learning inside a perception-memory-reasoning-action loop, where errors alter the next observation and can cause physical failure. Embodiment Scaling Questions must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Language Conditioned Control](09_language_conditioned_control.md), [Knowledge Base Index](../INDEX.md)

## Overview

A VLA maps visual observations, language, and robot state to actions, often by adapting a pretrained VLM and adding an action decoder. Architectures differ in action tokenization, continuous regression, diffusion or flow heads, action chunking, memory, and control hierarchy. The central constraint is multi-timescale operation: semantic reasoning can run at a few hertz, while stable contact and whole-body control may require tens to hundreds of hertz. World models instead learn predictive state transitions and can support imagination or planning; hybrid systems increasingly combine both.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

A VLA is not merely a VLM with an action head: training must align observations with temporally coherent actions, encode robot state, represent embodiment, and remain stable under closed-loop distribution shift. Discrete action tokens integrate naturally with autoregressive backbones but quantize control; continuous heads preserve precision; diffusion and flow heads represent multimodal trajectories at additional inference cost. Action chunking amortizes latency but reduces reactivity.

## Topic Notes

Two claims are often merged. The first is that more robot data improves a policy. The second is that data from other robots improves a policy on this robot. The evidence for the first is strong and specific. The evidence for the second depends on model size, target-data size and how the action spaces are joined.

### What has been measured

| Study | Setup | Result | Limit |
|---|---|---|---|
| Open X-Embodiment (ICRA 2024) | 9 manipulators, 3,600 trials | RT-1-X beat the original single-robot methods by 50% on average on small datasets | On the large RT-1 dataset it fell to 73% from 92%; the 55B RT-2-X reached 91% |
| HPT (NeurIPS 2024) | 52 datasets, about 200,000 trajectories | Pretraining improved fine-tuned success by over 20% on unseen tasks | Scaling curves are validation loss, not robot success |
| CrossFormer (CoRL 2024) | 900,000 trajectories, 20 embodiments | 73% average, against 67% for single-robot training | Authors report no significant positive transfer |
| Lin et al. (ICLR 2025) | One robot, 40,000 demonstrations, 15,000 rollouts | Error follows a power law in the number of environments and objects | Single tasks, with a handheld gripper |
| Embodiment scaling (CoRL 2025) | About 1,000 generated legged robots | More bodies helped more than more data on few bodies | Locomotion with proprioception only |
| EgoScale (2026) | 20,854 hours of human video | Validation loss was log-linear in hours ($`R^2=0.998`$) and tracked robot scores | One group (NVIDIA-led), one recipe |

Three patterns are consistent across these results.

**Transfer helps where target data is scarce.** RT-1-X improved four of five small datasets and got worse on the two large ones. A larger model removed the penalty, so part of what looked like negative transfer was underfitting.

**Diversity beats repetition.** Lin et al. fit $`1-s=\beta N^{\alpha}`$ with $`\alpha\lt 0`$, where $`s`$ is the normalized score and $`N`$ the number of training environments or objects. Demonstrations per environment saturate at roughly 50. Their extrapolation says that 99% on the mouse-arrangement task would need 1,191 environment-object pairs, which shows how expensive the last points are. The legged-robot study found the same with bodies: with 5% of the bodies, adding trajectories stopped helping at about 20% of the available data.

**More embodiments are not always required.** "Is Diversity All You Need?" (2025, AgiBot World authors) pretrained the same model on one robot with consistent, high-quality data and on Open X-Embodiment, which already contained the test robots. With 125 fine-tuning samples per task the Open X-Embodiment model was slightly ahead. At 250 samples the two were level, and beyond that the single-robot model led. This conflicts with a simple reading of the Open X-Embodiment result. The two studies differ in data quality, collection protocol and model, so neither isolates embodiment count.

### How to join action spaces

| Strategy | Example | Advantage | Cost |
|---|---|---|---|
| Shared end-effector action | RT-X: 7 values, frames not aligned | Simple; one head | The same numbers mean different motions on different robots |
| Zero-padding to the largest robot | π0: 18 dimensions | No extra modules | Slot meaning is only a convention |
| Physically named slots | RDT-1B: 128 dimensions, unused ones flagged | Slots keep their units | Many empty dimensions |
| Per-embodiment encoders and heads | HPT stems, GR00T N1, CrossFormer's 4 heads | Any sensor or rate fits | A new robot needs a new head and data |
| Learned discrete actions | UniAct codebook, latent actions from video | Can use data without actions | The code may capture camera motion |

Padding or named slots work for arms with grippers. Separate heads are safer when the bodies differ in kind, such as an arm and a quadruped. Hands with different finger counts are the unsolved middle case; a common workaround is to retarget to fingertip or keypoint positions.

### Reading a scaling claim

- **Which metric is on the vertical axis?** Validation loss is smooth and easy to fit. Its link to success must be shown on robots, as EgoScale did, and it holds only within one recipe.
- **How many points support the exponent?** Lin et al. had six per curve and declined to fit an error floor for that reason.
- **What was held fixed?** If hours, tasks and robots all grow together, the curve describes a collection program and gives no advice on what to collect next.
- **Is the baseline tuned?** CrossFormer trained smaller models for the single-robot baseline to avoid overfitting. Comparing one large model on little data exaggerates transfer.

### Practical guidance

With a budget of a few hundred robot-hours on one platform, spend it on new rooms and objects, about 50 demonstrations each, and start from a checkpoint pretrained on several robots. Mix in another robot's data when it adds tasks or scenes you lack, and check the target robot alone after adding it. Data that shares the camera view and the controller type is the safest to add. [Yang et al. (2024)](https://arxiv.org/abs/2402.19432) even gained 20% on wrist-camera manipulation from indoor navigation data, and nothing from outdoor trail data. Dataset formats and conventions are compared in [Cross Embodiment Datasets](../07_data_simulation_and_training/03_cross_embodiment_datasets.md).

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

For **Embodiment Scaling Questions**, the paper-level specification should name the random variables,
coordinate frames, prediction horizon, and decision interface. It should also
state assumptions that are often hidden: static versus dynamic scene,
calibrated versus drifting sensors, known versus open-set objects, rigid versus
deformable interactions, and whether test-time adaptation or human correction
is allowed. These assumptions define the actual problem more precisely than the
model name.

### What Can Be Shared Across Bodies?

Embodiments differ in morphology, action coordinates, workspace, sensing,
compliance, and controller semantics. Shared learning is most plausible for
visual semantics, object state, task structure, and some end-effector-level
motion priors. Joint torques, balance, grasp mechanics, and latency constraints
are strongly body-specific. A scalable architecture should state where this
boundary is represented: embodiment tokens, morphology encoders, action
adapters, kinematic retargeting, or separate experts.

One can model a canonical task-space action $`u`$ and embodiment-specific
decoder $`a=D_e(u,q)`$. This creates a testable bottleneck: does the canonical
space preserve contact and whole-body constraints, and can a new $`D_e`$ be
learned with less data than a new policy? Alternatives learn a shared latent
without explicit task-space meaning. Compare them at fixed target-embodiment
data, including bodies whose kinematics differ qualitatively rather than only
different arm brands.

### Scaling-Law Methodology

Robot scaling curves need independent axes for model parameters $`N`$, number
of trajectories $`D`$, task diversity $`K`$, embodiments $`E`$, and deployment
compute $`C`$. Varying all at once cannot identify the source of improvement.
Fit curves on multiple scales, reserve out-of-mixture tasks, and report
uncertainty over dataset resampling and seeds. Measure the point at which adding
heterogeneous data causes interference. The scientifically important result may
be a boundary condition where scaling stops helping, not a smooth average trend.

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

1. Which latent variables are necessary and sufficient for embodiment scaling questions, and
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

**New scaling evidence, much of it company-reported**

- **Generalist AI**
  - GEN-0 (November 2025) reports power-law relations between real-world pretraining data (more than 270,000 hours) and downstream performance.
  - It also reports an apparent capacity threshold: smaller models "ossify".
  - GEN-1 (April 2026) claims more than 500,000 hours.
- **RoboJEPA** (October 2026) reports compute power laws for latent world-model error across 12 embodiments.
- **Skild Brain** (July 2025) pursues an "omni-bodied" model pretrained on simulation and human video across quadrupeds, humanoids and arms.
- **X-VLA** encodes embodiment through learned soft prompts.

**Human video as a scaling resource**

Several groups now treat egocentric human video as a primary data source:

- Physical Intelligence's human-to-robot transfer (December 2025);
- Figure's Project Go-Big;
- Tesla's Optimus program, according to press reports.

This partly decouples data growth from robot-hours.

**What remains unanswered**

- Independent replication of robot scaling laws.
- Controlled separation of data volume, diversity and embodiment.
- Whether the measured exponents survive a change of evaluation protocol.

**Update: October to December 2026**

- **Pace of progress.** A [meta-analysis of 44 policies and 395,092 trials](https://arxiv.org/abs/2611.37509) puts them on one scale and estimates that average capability doubled every 8.5 months.
- **Human video as the main source.** In GR00T 2, raising human video from none to the full set lifted real-robot task progress [from 50% to 70% with no plateau](https://research.nvidia.com/labs/gear/gr00t-2/). The figures come from NVIDIA.
- **What makes transfer work.** [ZETA](https://arxiv.org/abs/2609.02546) (CoRL 2026 spotlight) tests 14 held-out robot bodies. End-effector actions, more varied bodies and co-training added about 15, 18 and 7 points.
- **A caution.** In a small simulated study, a [random subset of equal size recovered most of the gain](https://arxiv.org/abs/2611.22302) credited to a carefully chosen human-data recipe.

**Sources:** [GEN-0 (Generalist AI)](https://generalistai.com/blog/gen-0) · [GEN-1 (Generalist AI)](https://generalistai.com/blog/gen-1) · [RoboJEPA](https://arxiv.org/abs/2610.10515) · [Skild Brain (Skild AI)](https://www.skild.ai/blogs/building-the-general-purpose-robotic-brain) · [X-VLA](https://arxiv.org/abs/2510.10274) · [Human-to-robot transfer](https://arxiv.org/abs/2512.22414) · [Project Go-Big (Figure)](https://www.figure.ai/news/project-go-big)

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

- [Open X-Embodiment: Robotic Learning Datasets and RT-X Models, ICRA 2024](https://arxiv.org/abs/2310.08864)
- [Scaling Proprioceptive-Visual Learning with Heterogeneous Pre-trained Transformers (HPT), NeurIPS 2024](https://arxiv.org/abs/2409.20537)
- [Scaling Cross-Embodied Learning: One Policy for Manipulation, Navigation, Locomotion and Aviation (CrossFormer), CoRL 2024](https://arxiv.org/abs/2408.11812)
- [Data Scaling Laws in Imitation Learning for Robotic Manipulation, ICLR 2025](https://arxiv.org/abs/2410.18647)
- [Is Diversity All You Need for Scalable Robotic Manipulation?, arXiv 2025](https://arxiv.org/abs/2507.06219)
- [Towards Embodiment Scaling Laws in Robot Locomotion, CoRL 2025](https://arxiv.org/abs/2505.05753)
- [RDT-1B: a Diffusion Foundation Model for Bimanual Manipulation, ICLR 2025](https://arxiv.org/abs/2410.07864)
- [EgoScale: Scaling Dexterous Manipulation with Diverse Egocentric Human Data, arXiv 2026](https://arxiv.org/abs/2602.16710)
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
