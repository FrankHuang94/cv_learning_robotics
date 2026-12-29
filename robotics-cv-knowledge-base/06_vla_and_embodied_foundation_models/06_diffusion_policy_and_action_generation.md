# Diffusion Policy and Action Generation

> **Last Updated:** 2026-12-29  
> **Level:** Advanced  
> **Why It Matters for Robotics:** Embodied foundation models place visual representation learning inside a perception-memory-reasoning-action loop, where errors alter the next observation and can cause physical failure. Diffusion Policy and Action Generation must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [World Models for Robotics](05_world_models_for_robotics.md), [Generalist vs Specialist](07_generalist_vs_specialist.md), [Knowledge Base Index](../INDEX.md)

## Overview

A VLA maps visual observations, language, and robot state to actions, often by adapting a pretrained VLM and adding an action decoder. Architectures differ in action tokenization, continuous regression, diffusion or flow heads, action chunking, memory, and control hierarchy. The central constraint is multi-timescale operation: semantic reasoning can run at a few hertz, while stable contact and whole-body control may require tens to hundreds of hertz. World models instead learn predictive state transitions and can support imagination or planning; hybrid systems increasingly combine both.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

Diffusion Policy represents a conditional distribution over action sequences and handles multimodal demonstrations better than mean regression. Receding-horizon execution restores feedback, while denoising iterations create a latency-quality trade-off. Consistency models, rectified flow, and flow matching seek fewer inference steps. The method is strongest for local dexterous behavior and becomes less reliable when high-level task decomposition or persistent memory is required.

Fusion should be reliability-aware rather than simple concatenation. RGB contributes texture and semantics; depth or LiDAR adds range; tactile and force reveal local contact; proprioception supplies kinematic context; IMU stabilizes motion estimation. Calibration, timestamp error, unequal sampling rates, and missing modalities can dominate network architecture. Training with modality dropout and explicit uncertainty is therefore essential.

## Topic Notes

An action decoder turns an observation embedding $`c`$ into a chunk $`a\in\mathbb{R}^{H\times d}`$ of future commands. The formal section below derives the diffusion objective. This section covers how to choose a decoder, which settings published systems use, and what usually breaks.

### Decoder families

Flow matching trains a velocity field along straight lines from noise $`\epsilon`$ to data $`a`$:

```math
x_\tau=\tau a+(1-\tau)\epsilon,\qquad
\mathcal{L}=\mathbb{E}\,\|v_\theta(x_\tau,\tau,c)-(a-\epsilon)\|^2.
```

Sampling integrates $`v_\theta`$ from $`\tau=0`$ to $`\tau=1`$ with a few Euler steps. DDIM reaches a similar step count by taking a deterministic, subsampled path through a trained diffusion model. Consistency and distilled policies compress that path to one to three passes. FAST applies a discrete cosine transform to the chunk, quantizes it and compresses it with byte-pair encoding, so a language model can predict actions as tokens.

| Family | Passes and reported latency | Several valid actions? | Training cost |
|---|---|---|---|
| Diffusion with DDIM | 100 training steps, 10 at inference: 0.1 s on an RTX 3080 (Diffusion Policy) | Yes | Stable loss; OpenVLA-OFT needed 100,000–250,000 steps |
| Flow matching | 10 Euler steps: 73 ms on an RTX 4090 (π0); 4 steps: 63.9 ms for 16 actions on an L40 (GR00T N1) | Yes | Similar to diffusion |
| Consistency or one-step distillation | 1–3 passes: 21 ms against 192 ms for DDIM on a laptop GPU (Consistency Policy) | Mostly; Consistency Policy drops on the hardest tasks | Needs a trained teacher; OneDP adds 2–10% |
| FAST tokens, autoregressive | 30–60 tokens: about 750 ms per one-second chunk, against 100 ms for π0 | Yes, by sampling | About 5 times fewer GPU-hours than π0 |
| L1 regression, parallel decoding | 1 pass: 73 ms on an A100 (OpenVLA-OFT) | No, it learns a median action | 50,000–150,000 steps in the same study |

The cleanest same-backbone comparison is in OpenVLA-OFT. On LIBERO-Long, a diffusion head reached 91.1% with 50 steps (1.9 s), 90.0% with 5 steps (0.23 s) and 0% with a single step. L1 regression reached 90.7% in 73 ms. Fewer sampling steps are safe down to about five; one step needs distillation.

### Is multimodality the reason generative decoders work?

This is contested. Diffusion Policy (2023) named multimodal action modelling as a main reason for its 46.9% average gain over earlier methods. "Much Ado About Noising" (December 2025) gave regression policies the same architectures on 28 behavior-cloning benchmarks. Regression matched flow on most of them, and flow led by more than 5% on only a handful of high-precision tasks. A two-step regression policy closed most of that gap. The practical reading is to choose by latency and convergence speed, and to pay for a generative head when demonstrations really contain conflicting strategies or the task needs insertion-level precision.

### Published chunk settings

| System | Predicted steps | Executed steps | Command rate |
|---|---|---|---|
| Diffusion Policy | 16 | 8 (6 on real Push-T) | 10 Hz, interpolated to 125 Hz |
| ACT on ALOHA | 100 | 1, averaged over overlapping chunks | 50 Hz |
| π0 | 50 | 16 at 20 Hz, 25 at 50 Hz | 20 or 50 Hz |
| OpenVLA-OFT | 8 (LIBERO), 25 (ALOHA) | The full chunk | 25 Hz on ALOHA |

In seconds these agree: most policies run 0.5–1 s open-loop and predict one to three times that. ACT rose from 1% success with $`k=1`$ to 44% with $`k=100`$ and then declined slightly. Diffusion Policy found 8 executed steps best on most tasks. Bidirectional Decoding (2024) explains the disagreement between studies: long chunks help when demonstrations contain pauses and other temporal dependencies, and short ones help when the scene is stochastic.

### Implementation mistakes that cost the most

- **Normalizing with the wrong statistics.** Diffusion samplers clip to $`[-1,1]`$, so mean-variance scaling makes part of the action range unreachable. Use per-dimension min-max scaling, or the 1st and 99th percentiles that FAST recommends when the data contain outliers. If actions are converted to relative form, recompute the statistics after the conversion.
- **Choosing the wrong reference frame.** *Absolute* targets need a consistent base frame. *Delta* actions, each relative to the previous one, accumulate error. *Chunk-relative* actions are all expressed relative to the pose at inference time. On UMI's cup task these scored 5/20, 16/20 and 20/20 respectively; the absolute result suffered from frame calibration error. ACT, with leader-follower joint data, found absolute joint targets better than deltas.
- **Regressing discontinuous rotations.** Quaternions and Euler angles have jumps that averaging cannot handle. The continuous 6D representation (first two columns of the rotation matrix) avoids this.
- **Applying temporal ensembling by default.** Averaging overlapping chunks gave ACT 3.3 points and hurt π0. If two chunks choose different sides of an obstacle, the average goes through it.
- **Ignoring latency.** Actions whose timestamps have already passed must be skipped. Turning off latency matching cut UMI's tossing success from 87.5% to 57.5%.

### A sensible default

For one task with 50–200 consistent demonstrations, train ACT or a small diffusion policy with about one second of open-loop execution. For fine-tuning a VLA, start from its native head, use 4–10 flow steps, and try an L1 head as a cheap baseline. For large-scale pretraining, tokens converge faster, and π0.5 combines both: FAST tokens in pretraining, then a flow head for deployment.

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

For **Diffusion Policy and Action Generation**, the paper-level specification should name the random variables,
coordinate frames, prediction horizon, and decision interface. It should also
state assumptions that are often hidden: static versus dynamic scene,
calibrated versus drifting sensors, known versus open-set objects, rigid versus
deformable interactions, and whether test-time adaptation or human correction
is allowed. These assumptions define the actual problem more precisely than the
model name.

### Score-Based Action Modeling

Diffusion policies corrupt demonstrated action sequences with noise and learn
to reverse that process conditioned on observations. In a standard
parameterization,
$`a^k=\sqrt{\bar\alpha_k}a^0+\sqrt{1-\bar\alpha_k}\epsilon`$, and the network
minimizes $`\mathbb{E}\|\epsilon-\epsilon_\theta(a^k,k,c)\|^2`$. The conditional
distribution can represent multiple valid grasps or trajectories without
averaging them. The cost is iterative inference and sensitivity to the noise
schedule, number of denoising steps, action normalization, and temporal horizon.

The deployed controller usually predicts $`H`$ actions but executes only the
first $`h`$. Small $`h`$ improves feedback and raises inference load; large
$`h`$ lowers compute but makes the policy open-loop. Temporal ensembling smooths
overlapping chunks but can blur abrupt contact transitions. Experiments should
sweep $`H`$, $`h`$, denoising steps, and observation latency jointly, because
the best offline denoising loss may not produce the best closed-loop policy.

### Comparison with Flow and Autoregression

Diffusion, rectified flow, flow matching, autoregressive tokens, and mixture
models differ in training objective and sampling path, but architecture and
compute often confound comparisons. Equalize visual backbone, dataset,
conditioning history, action horizon, and measured inference deadline. Report
mode coverage with task-relevant clusters, not just mean squared action error.
For contact-rich tasks, analyze approach, first contact, force buildup,
manipulation, and release separately; a decoder can be strong in free space and
unstable at contact.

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

1. Which latent variables are necessary and sufficient for diffusion policy and action generation, and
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

**Flow matching has become the default continuous action generator in open and industrial VLAs.** Examples include:

- π0, π0.5 and π0.7;
- GR00T;
- SmolVLA;
- X-VLA;
- RDT2-FM;
- LingBot-VLA;
- Galaxea G0.

**Latency-aware execution has improved.** Physical Intelligence's Real-Time Chunking (June 2025) generates the next chunk while the current one executes. It constrains the new chunk to stay consistent with the actions still in flight, removing pauses and discontinuities at chunk boundaries.

**RL now reaches flow and diffusion policies.**

- **πRL** (arXiv 2510.25889) derives tractable likelihoods or SDE-based exploration for flow-matching VLAs.
- **RECAP** (π\*0.6) instead conditions a flow policy on learned advantages.

**TRI's large behavior model study** (arXiv 2507.05331, July 2025) is the most careful public evaluation of diffusion-based multitask policies. It used about 1,700 hours of data, around 1,800 real trials and more than 47,000 simulated rollouts. In aggregate, fine-tuned multitask models beat single-task baselines, most clearly under distribution shift, and needed substantially less task-specific data.

**Discrete tokenization has not disappeared.**

- RDT2 offers a residual-VQ variant.
- The RSS 2026 finalist "OAT: Ordered Action Tokenization" revisits token design.

**Update: October to December 2026**

- **[FlowDPG](https://arxiv.org/abs/2606.22303)** (Skild AI, CoRL 2026) applies deterministic policy gradients to flow policies without backpropagating through the integration steps. On an AirPods assembly task it reports 64% success for behavior cloning, 88% after offline RL and 92% after online RL, with 25 trials each.
- **Joint denoising of video and actions** is now a mainstream alternative to an action-only head, as in GR00T 2.

**Sources:** [Real-Time Chunking](https://arxiv.org/abs/2506.07339) · [πRL](https://arxiv.org/abs/2510.25889) · [π\*0.6 / RECAP](https://arxiv.org/abs/2511.14759) · [TRI large behavior model study](https://arxiv.org/abs/2507.05331) · [RDT2](https://arxiv.org/abs/2602.03310) · [OAT: Ordered Action Tokenization](https://arxiv.org/abs/2602.04215)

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
| Diffusion Policy | 2023 | action generation | Multimodal receding-horizon control |
| 3D Diffusion Policy | 2024 | 3D policy | Uses compact 3D visual representations |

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

- [Diffusion Policy: Visuomotor Policy Learning via Action Diffusion, RSS 2023](https://arxiv.org/abs/2303.04137)
- [Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware (ACT), RSS 2023](https://arxiv.org/abs/2304.13705)
- [π0: A Vision-Language-Action Flow Model for General Robot Control, RSS 2025](https://arxiv.org/abs/2410.24164)
- [FAST: Efficient Action Tokenization for Vision-Language-Action Models, RSS 2025](https://arxiv.org/abs/2501.09747)
- [Fine-Tuning Vision-Language-Action Models: Optimizing Speed and Success, RSS 2025](https://arxiv.org/abs/2502.19645)
- [Much Ado About Noising: Dispelling the Myths of Generative Robotic Control, arXiv 2025](https://arxiv.org/abs/2512.01809)
- [One-Step Diffusion Policy: Fast Visuomotor Policies via Diffusion Distillation, arXiv 2024](https://arxiv.org/abs/2410.21257)
- [Bidirectional Decoding: Improving Action Chunking via Guided Test-Time Sampling, arXiv 2024](https://arxiv.org/abs/2408.17355)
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
