# Synthetic Data and Video Data

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Robot learning is constrained less by raw model capacity than by expensive action-labeled trajectories, inconsistent embodiments, sparse failures, and weak evaluation. Synthetic Data and Video Data must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Sim2real and Domain Randomization](05_sim2real_and_domain_randomization.md), [Self Supervised Robot Perception](07_self_supervised_robot_perception.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot data couples observations to actions, timing, embodiment, controller settings, and outcomes. Teleoperation yields grounded demonstrations but embeds operator strategy and hardware quirks. Simulation offers scale and privileged labels, yet visual, contact, dynamics, and behavior-policy gaps compound. Passive video supplies semantic and physical priors without executable actions. Effective training mixtures use web data for semantics, robot data for control, simulation for coverage, and autonomous rollouts for hard cases, while tracking provenance and leakage.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

Video and synthetic data are attractive because they scale without robots. The technical problem is always the same: where does the action label come from? The methods below answer it differently, and their evidence should be compared on that basis.

### Six sources of extra data

| Approach | Where the action comes from | Reported evidence | Main limit |
|---|---|---|---|
| Video-prediction pretraining (GR-1, GR-2) | None; later robot fine-tuning adds it | GR-1: unseen-scene success on CALVIN from 53.3% to 85.4% | Helps representation, still needs robot data |
| Latent actions (LAPA) | Learned code between two frames | With human video only, beat a policy pretrained on BridgeData V2 on average | Weaker than real actions for fine grasping |
| Inverse dynamics labels (VPT, DreamGen) | Model trained on a small labeled set | VPT: 1,962 labeled hours labeled 70,000 hours of Minecraft video | Labels degrade outside the labeled domain |
| Tracked hands (EgoMimic, Phantom) | Hand pose retargeted to the gripper | EgoMimic: 34–228% better scores; Phantom: up to 92% success with no robot data | Tracking noise, grasps the robot cannot do |
| Generated robot video (DreamGen) | Inverse dynamics or latent model on the generated clip | New verbs from about 0% to 43.2%, and 28.5% in new rooms | Heavy compute, physical errors in clips |
| Synthesized demonstrations (MimicGen) | Replay of human segments moved to new object poses | About 200 demonstrations became over 50,000 in simulation | Needs object poses and a simulator |

### Inverse dynamics and latent actions

An inverse dynamics model is supervised: $`\hat a_t=f(o_t,o_{t+k})`$. Because it sees the future frame, it needs far fewer labels than a policy. In VPT, 100 hours of labels were nearly enough.

A latent action model has no labels. An encoder compresses the change between frames into a code and a decoder must rebuild the next frame from it:

```math
z_t=q(o_t,o_{t+k}),\qquad \hat o_{t+k}=g(o_t,z_t).
```

[Genie](https://arxiv.org/abs/2402.15391) (2024) used only 8 codes to learn controllable game worlds from 30,000 hours of video. LAPA pretrains a vision-language model to predict such codes, then replaces the output layer and fine-tunes on real actions.

The weakness is identifiability. The code stores whatever explains the pixel change, including a moving camera, a second person or a shadow. A NeurIPS 2025 analysis shows that a linear latent action model reduces to principal component analysis of the frame changes, so it recovers the action only when the action causes the largest change. In a study with distracting backgrounds (ICML 2025), adding true actions for only 2.5% of the data improved downstream performance 4.2 times on average. The practical rule is to supervise the latent with whatever robot actions you have.

### Human video as robot data

Two gaps must be closed. The *action gap* is handled by estimating hand pose, mapping thumb and index finger to a gripper, and expressing motion relative to the camera or to the current pose. The *appearance gap* is handled by masking the arm, or by painting it out and rendering a robot in its place, as Phantom does. EgoMimic co-trains one policy on both kinds of data with a shared encoder. Two hours of robot data plus one hour of hand data scored 128 points, against 74 for a policy trained on three hours of robot data alone.

Human video helps most with where to go and in which order. Fast regrasping, tool force and finger gaiting transfer poorly to a two-finger gripper.

### Generated video

DreamGen fine-tunes a video model on the target robot, prompts it with a first frame and an instruction, labels the result, and trains the policy on it. A humanoid whose real data contained only pick-and-place then performed 22 new behaviors with the success rates in the table. The cost is considerable: 240,000 samples for one simulated benchmark took 54 hours on 1,500 GPUs.

Filter generated clips before use. Reject those in which objects appear, vanish or change size, and those whose inferred actions exceed joint speed limits.

### Augmentation and simulated demonstrations

- **Image augmentation.** [GenAug](https://arxiv.org/abs/2302.06671) repaints backgrounds and objects while keeping the actions. Success rose from 38% to 80% in unseen environments, and from 8% to 54% with unseen objects to place on. It cannot create a new motion.
- **Demonstration synthesis.** In MimicGen, 200 synthetic demonstrations made from 10 human ones trained policies about as good as 200 human ones. Going from 1,000 to 5,000 gave diminishing returns. [DexMimicGen](https://arxiv.org/abs/2410.24185) extends this to two-arm, multi-finger tasks.
- **Co-training with simulation.** An average gain of 38% on real tasks [has been reported](https://arxiv.org/abs/2503.24361). On one task, success fell from 95% to 60% when the simulated share was pushed from 99% towards 99.9%, so keep real data in every batch.

### What to do

1. Exhaust cheap steps first: color jitter, random crops, background repainting, and MimicGen if you have a simulator.
2. If you need new places and objects, use handheld grippers before raw human video. Their action labels are measured.
3. Use human video when a task has many object variants and a two-finger grasp is adequate.
4. Use latent actions to exploit large unlabeled robot or human video for pretraining, with supervision from your labeled share.
5. Report the gain against a baseline with the same real data *and* the same number of training steps, so that longer training is not mistaken for better data.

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

Robot data are samples from a behavior policy, not an independent and
identically distributed image corpus. A trajectory
$`\tau=(o_0,a_0,\ldots,o_T)\sim p_{\mu,e,\mathcal{E}}(\tau)`$ depends on the
operator or collection policy $`\mu`$, embodiment $`e`$, and environment
$`\mathcal{E}`$. Dataset scaling changes this mixture and therefore changes both
coverage and bias. Effective sample size can be far smaller than frame count
because adjacent observations, repeated resets, and scripted demonstrations are
strongly correlated.

For **Synthetic Data and Video Data**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for synthetic data and video data, and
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

**Synthetic and video data became central to industrial recipes.**

- NVIDIA trained GR00T N1.5 partly on Cosmos-generated "GR00T-Dreams" trajectories.
- Cosmos Predict and Transfer 2.5 (October 2025) and Cosmos 3 (May 2026) are offered as open generators for robot training video.
- Unitree's UnifoLM-WMA-0 uses a world model both as a synthetic-data engine and as a policy enhancer.

**Human video as a source of robot behavior**

- Physical Intelligence reports that transfer from egocentric human video emerges with sufficient robot pretraining.
- Figure reports language-conditioned home navigation learned from human video alone.
- 1X adapts a web-pretrained video model to egocentric human footage before robot fine-tuning.

**The caution above still applies.** Action-free video does not identify forces, controller state or counterfactual outcomes. Every such recipe still ends with action-labeled robot data. Reported gains should be read with the amount of that final robot data in view.

**Update: October to December 2026**

- **Where the gains come from is disputed.** A small simulated study found that a [random subset of equal size](https://arxiv.org/abs/2611.22302) recovers most of the benefit credited to carefully selected human data.
- **Scene editing.** [Xiaomi-Robotics-U1](https://arxiv.org/abs/2612.01730) (December 2026) is an open 34B model that edits robot scenes consistently across several camera views for data augmentation.

**Sources:** [GR00T N1.5 (NVIDIA GEAR)](https://research.nvidia.com/labs/gear/gr00t-n1_5/) · [Cosmos Predict 2.5 and Transfer 2.5](https://arxiv.org/abs/2511.00062) · [Cosmos 3](https://arxiv.org/abs/2606.02800) · [UnifoLM-WMA-0 (Unitree)](https://raw.githubusercontent.com/unitreerobotics/unifolm-world-model-action/main/README.md) · [Human-to-robot transfer](https://arxiv.org/abs/2512.22414) · [Project Go-Big (Figure)](https://www.figure.ai/news/project-go-big) · [1X world model](https://www.1x.tech/discover/world-model-self-learning)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Domain Randomization | 2017 | sim-to-real method | Trains invariance by broad synthetic variation |
| RoboNet | 2019 | multi-robot dataset | Early large-scale heterogeneous robot video |
| DROID | 2024 | robot dataset | Collects diverse manipulation in many scenes |
| Open X-Embodiment | 2023 | data mixture | Established cross-robot co-training |
| Isaac Lab | 2024 | simulation stack | GPU-parallel robot learning workflows |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| DROID | in-the-wild manipulation | downstream success | Diverse scenes, tasks, and operators |
| BridgeData V2 | language-conditioned manipulation | policy success | Broad tabletop skills |
| RoboCasa | simulated household manipulation | task success | Large procedural scenes and tasks |
| RoboCasa365 | household mobile manipulation | task success | 365 tasks across 2,500 simulated kitchens |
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

- [Latent Action Pretraining from Videos (LAPA), ICLR 2025](https://arxiv.org/abs/2410.11758)
- [Latent Action Learning Requires Supervision in the Presence of Distractors, ICML 2025](https://arxiv.org/abs/2502.00379)
- [What Do Latent Action Models Actually Learn?, NeurIPS 2025](https://arxiv.org/abs/2506.15691)
- [Video PreTraining (VPT), arXiv 2022](https://arxiv.org/abs/2206.11795)
- [DreamGen: Unlocking Generalization in Robot Learning through Video World Models, arXiv 2025](https://arxiv.org/abs/2505.12705)
- [EgoMimic: Scaling Imitation Learning via Egocentric Video, ICRA 2025](https://arxiv.org/abs/2410.24221)
- [Phantom: Training Robots Without Robots Using Only Human Videos, CoRL 2025](https://arxiv.org/abs/2503.00779)
- [MimicGen: A Data Generation System for Scalable Robot Learning using Human Demonstrations, CoRL 2023](https://arxiv.org/abs/2310.17596)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
