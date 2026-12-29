# World Models for Robotics

> **Last Updated:** 2026-12-29  
> **Level:** Advanced  
> **Why It Matters for Robotics:** Embodied foundation models place visual representation learning inside a perception-memory-reasoning-action loop, where errors alter the next observation and can cause physical failure. World Models for Robotics must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [pi0 GR00T Helix](04_pi0_gr00t_helix.md), [Diffusion Policy and Action Generation](06_diffusion_policy_and_action_generation.md), [Knowledge Base Index](../INDEX.md)

## Overview

A VLA maps visual observations, language, and robot state to actions, often by adapting a pretrained VLM and adding an action decoder. Architectures differ in action tokenization, continuous regression, diffusion or flow heads, action chunking, memory, and control hierarchy. The central constraint is multi-timescale operation: semantic reasoning can run at a few hertz, while stable contact and whole-body control may require tens to hundreds of hertz. World models instead learn predictive state transitions and can support imagination or planning; hybrid systems increasingly combine both.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

A robot world model predicts how task-relevant state changes under action: $`p(z_{t+1:t+H}\mid z_t, a_{t:t+H-1})`$. The state may be pixels, object slots, occupancy, geometry, language-aligned features, or a learned latent. The model can support model-predictive control, counterfactual evaluation, policy training from imagined rollouts, data generation, or anomaly detection.

Pixel prediction preserves appearance and produces inspectable videos, but spends capacity on texture and can generate visually plausible yet physically inconsistent contact. Abstract latent prediction can focus on predictable structure and scale to longer horizons, but may discard small geometric or force cues needed for insertion and grasp stability. Object-centric models improve compositionality and permanence but require robust discovery and tracking. 3D or 4D models add viewpoint consistency at significant sensing and computation cost.

Passive video teaches object permanence, human-object interactions, rough dynamics, and semantic task structure. It does not identify the robot's action, applied force, controller state, or counterfactual outcomes. Action-conditioned trajectories provide causal grounding but are scarce and embodiment-specific. A practical recipe pretrains visual dynamics from video, aligns with robot actions, and continually corrects predictions from real interaction.

World models help perception by completing occluded objects, predicting where a moved object should reappear, maintaining state through self-motion, and distinguishing expected from anomalous outcomes. Their main failure is model exploitation: a planner finds trajectories that look good in the learned model but fail physically. Uncertainty, short replanning horizons, real-data correction, and hard constraints are necessary.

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

A world model separates state inference, dynamics, and decision making:

```math
z_t=E_\theta(o_{\leq t}),\qquad
p_\phi(z_{t+1}\mid z_t,a_t),\qquad
a_t=\Pi(z_t,g;p_\phi).
```

This factorization matters because predictive accuracy and control utility are
not identical. A model can produce sharp videos while misrepresenting contact,
or predict a task-sufficient latent without reconstructing texture. The state
space, prediction target, uncertainty model, planning horizon, and mechanism
for grounding imagined trajectories in new observations are therefore part of
the formal problem.

For **World Models for Robotics**, the paper-level specification should name the random variables,
coordinate frames, prediction horizon, and decision interface. It should also
state assumptions that are often hidden: static versus dynamic scene,
calibrated versus drifting sensors, known versus open-set objects, rigid versus
deformable interactions, and whether test-time adaptation or human correction
is allowed. These assumptions define the actual problem more precisely than the
model name.

### Prediction Targets and Planning

A world model can predict pixels, discrete latent tokens, object states,
occupancy, contact events, rewards, or value-relevant features. Let an encoder
produce $`z_t=E(o_{\leq t})`$, a dynamics model predict
$`\hat z_{t+1}=F(z_t,a_t)`$, and a decoder or task head answer queries from
$`\hat z`$. Pixel losses preserve appearance but overweight texture; latent
losses depend on what the encoder chooses to discard; object-centric losses
require stable discovery and correspondence; geometric losses provide
structure but may omit material and semantics. Multi-target training is often
necessary because no single prediction space captures all control-relevant
variables.

Planning chooses an action sequence by approximately optimizing
$`\arg\max_{a_{t:t+H}} \mathbb{E}_{F}[R(z_{t:t+H},a_{t:t+H})]`$. Sampling-based
MPC, gradient-based planning, tree search, and policy-guided proposal methods
make different smoothness and compute assumptions. Every planner can exploit
model error. Robust protocols therefore test predicted and realized returns,
uncertainty growth with horizon, adversarial candidate actions, and replanning
frequency. Short-horizon predictive checks may be more reliable than claiming a
single model can imagine an entire household task.

### Causal and Epistemic Limits

Passive video identifies correlations among visual changes but not the result
of robot-specific interventions. It cannot determine which force, trajectory,
or controller caused an outcome when those variables are absent. Robot data,
simulation, and instrumented human demonstrations can align actions with
transitions, but each has bias. Ensembles, latent stochasticity, and
out-of-distribution scores should be evaluated by whether they prevent planning
through unsupported regions, not only by calibration on held-out frames.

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

1. Which latent variables are necessary and sufficient for world models for robotics, and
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

The period from mid-2025 to December 2026 produced the strongest evidence so far that world models can serve robot control and evaluation, not just visualization. Performance figures below are the authors' or companies' own unless noted.

**Latent-space predictors**

- **V-JEPA 2 / V-JEPA 2-AC** (Meta, June 2025, arXiv 2506.09985)
  - A video encoder of about 1B parameters (ViT-g) pretrained on more than a million hours of video.
  - A 300M-parameter action-conditioned predictor trained on under 62 hours of DROID video.
  - Planning by cross-entropy-method model-predictive control toward goal images, which achieved zero-shot pick-and-place in new labs.
- **RoboJEPA** (arXiv 2610.10515, October 2026)
  - Scales the latent predictor to 8B parameters on about 15,000 hours of video from 12 embodiments, of which about 6,700 hours have synchronized actions.
  - Reports that latent "imagination error" follows a second-order power law in compute and correlates with downstream planning performance.
- **AMI Labs**, co-founded by Yann LeCun, raised a $1.03B seed (March 2026) to build world models that predict in representation space.

**Interactive generative worlds**

- **Genie 3** (Google DeepMind, August 2025): real-time interactive generation at 24 fps and 720p with minutes of consistency.
- **Project Genie** (January 2026): an experimental prototype for Google AI Ultra subscribers in the U.S., extended in May 2026 with scenes grounded in Street View.
- **Dreamer 4** (arXiv 2509.24527): trained agents entirely inside an offline world model and obtained Minecraft diamonds. It is pitched as a template for robotics, where online RL is unsafe.

**World models for policy evaluation**

- **Ctrl-World** (arXiv 2510.10125, ICLR 2026)
  - A multi-view, action-conditioned DROID world model.
  - Ranks policies without real rollouts.
  - Fine-tuning on imagined successes raised novel-instruction success from 38.7% to 83.4%.
- **Google DeepMind's Veo-based evaluator** (arXiv 2512.10675)
  - Validated against more than 1,600 real trials of Gemini Robotics checkpoints.
  - Used to probe out-of-distribution and safety scenarios.

**Video plus actions ("world action models")**

- **Cosmos Predict 2.5** (October 2025) and **Cosmos Reason 2** (January 2026).
- **Cosmos 3** (May 31, 2026): couples a VLM reasoner to a diffusion generator that outputs both video and actions.
- **DreamZero** (arXiv 2602.15922): a 14B autoregressive video-diffusion world action model running closed-loop at 7 Hz.
- **1X's world model** (January 2026): a 14B video model adapted to egocentric human video and NEO logs, with an inverse-dynamics model that converts imagined frames into actions.

The failure modes listed above (model exploitation, physically false contact, compounding error) are not resolved. What changed is that predictive models now have measurable, task-level roles: data generation, evaluation, and policy backbones.

**Update: October to December 2026**

- **Control through a differentiable model.** [SuperMimic](https://arxiv.org/abs/2610.28480) (CoRL 2026 Best Paper) trains a humanoid tracking policy by backpropagating through short imagined rollouts. Three hours on one GPU pass the return of a tracker that took seven days on 128 GPUs. A follow-up found that [0.5% of the rollouts carry 22% of the gradient norm and are not confirmed by the simulator](https://arxiv.org/abs/2611.27648).
- **A matched comparison with VLAs.** With the same action expert and data, a world action model [won 62 of 114 simulated tasks with 20 ties](https://arxiv.org/abs/2612.41454). Its lead grew under perturbation. Without video supervision it fell behind the VLA in all six settings.
- **Learning from failures.** [LoopWAM](https://arxiv.org/abs/2610.18873) trains on successful and failed rollouts, and three rounds raised RoboChallenge success from 23.67% to 43.33%.
- **Latent models.** [V-JEPA 2.1](https://arxiv.org/abs/2603.14482) (March 2026) adds a dense prediction loss and reports 20 points more real grasping success than V-JEPA 2-AC.
- **Generation.** [Genie 4](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/introducing-genie-4/) (October 2026) adds sound and live text control. It reports no robot results.

**Sources:** [V-JEPA 2](https://arxiv.org/abs/2506.09985) · [RoboJEPA](https://arxiv.org/abs/2610.10515) · [Genie 3 (DeepMind)](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/) · [Project Genie and Street View (Google)](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/project-genie-expands/) · [Dreamer 4](https://arxiv.org/abs/2509.24527) · [Ctrl-World](https://arxiv.org/abs/2510.10125) · [Veo policy evaluator](https://arxiv.org/abs/2512.10675) · [Cosmos 3](https://arxiv.org/abs/2606.02800) · [DreamZero](https://arxiv.org/abs/2602.15922) · [1X world model](https://www.1x.tech/discover/world-model-self-learning)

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
