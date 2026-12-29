# Teleoperation and Demonstrations

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Robot learning is constrained less by raw model capacity than by expensive action-labeled trajectories, inconsistent embodiments, sparse failures, and weak evaluation. Teleoperation and Demonstrations must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Robot Data Bottleneck](01_robot_data_bottleneck.md), [Cross Embodiment Datasets](03_cross_embodiment_datasets.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot data couples observations to actions, timing, embodiment, controller settings, and outcomes. Teleoperation yields grounded demonstrations but embeds operator strategy and hardware quirks. Simulation offers scale and privileged labels, yet visual, contact, dynamics, and behavior-policy gaps compound. Passive video supplies semantic and physical priors without executable actions. Effective training mixtures use web data for semantics, robot data for control, simulation for coverage, and autonomous rollouts for hard cases, while tracking provenance and leakage.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

A demonstration is useful when the recorded action, replayed or imitated, would reproduce the recorded result. Collection interfaces differ in how close they come to that, how fast they are, and what they cost.

### Interfaces compared

| Interface | Speed and cost | Fidelity | Action label |
|---|---|---|---|
| Leader-follower arms (ALOHA, GELLO) | ALOHA: under $20,000 for the whole two-arm station; a GELLO controller: under $300 | High; the operator feels joint limits, but little contact force | Leader joint positions, exact |
| VR controller or hand tracking (DROID, Open Teach) | Headset about $300–500 | Medium; goes through inverse kinematics, no force feedback | End-effector pose or velocity, exact |
| Exoskeleton (AirExo, DexUMI) | AirExo about $600; DexUMI 3.2 times faster than teleoperation | Whole arm or finger motion; needs image editing to hide the human | Encoder joint angles |
| Handheld gripper (UMI) | $73 of printed parts plus a $298 camera kit; over 3 times faster than a 3D mouse | 6.1 mm and 3.5° mean tracking error in its motion-capture test | Relative end-effector path from SLAM |
| Human video with hand tracking (EgoMimic) | 1,400 demonstrations in an hour, against 135 on the robot | Lowest; pose noise and occlusion, no gripper state | Estimated, needs retargeting |

In GELLO's study, 12 people did five tasks on a two-arm station. Average success was 92% with GELLO, 72% with VR controllers and 63% with 3D mice. Kinesthetic teaching, where a person pushes the arm by hand, gave the cleanest data in a 2025 comparison (ICRA). It is tiring and every episode must be replayed, so users rejected it for large collections.

Choose leader-follower for precise two-arm work, VR for a robot moved across many sites, handheld grippers for variety of places, and exoskeletons for multi-finger hands.

### Details that change the data

- **Record the leader, not the follower.** With position-controlled arms, contact force comes from the gap between commanded and measured joints. ALOHA uses the leader joints as actions for this reason. Training on follower positions teaches the policy to touch without pressing.
- **Teleoperation rate.** ALOHA operators took 62% longer when the loop was slowed from 50 Hz to 5 Hz.
- **Handheld data needs filtering.** UMI's SLAM needs visual texture and fails when a drawer or door fills the view. Paths must also fit the target arm's joint limits.
- **Pauses.** Operators stop to think, and a policy trained on idle steps learns to freeze. Remove steps whose next action chunk is mostly idle, as the openpi code does for DROID.

### Operator variance

People differ in skill and in strategy, and the second is harder to fix. In robomimic (CoRL 2021), a recurrent policy trained on the simulated Square task reached 66% with data from the better operators and 39% with data from the worse ones, at equal dataset size. A 2025 AgiBot World study found that differences in movement speed between experts act as a hidden mode the policy cannot explain; removing that ambiguity gave 15%, which it equated to using 2.5 times the pretraining data.

For a small dataset, agree on one strategy per task, one grasp style and a target episode duration, and vary only the scene. For large pretraining sets, variety of strategy is acceptable, and fine-tuning data should still be consistent.

### Quality control

1. Replay a few episodes per session open-loop. If the robot cannot repeat its own recording, the timestamps or action definitions are wrong.
2. Plot command against measured position. A constant delay should be corrected; a varying one means dropped messages.
3. Reject or trim episodes with idle starts, hand-over errors or unlabeled failures. Keep failures in a separate split.
4. Do not select checkpoints by validation loss. On robomimic Square the best checkpoint scored 80.7%, and the one with the lowest validation loss scored 2.7%.
5. When data is plentiful, filter it. Demo-SCORE learns from policy rollouts which demonstrations are unreliable and gained 15–35 points of success. CUPID matched state-of-the-art diffusion policies on robomimic with under a third of the data.

### DAgger and intervention data

Behavior cloning is trained on states the expert visits and tested on states the policy visits. With per-step error $`\epsilon`$ and horizon $`T`$, the worst-case cost grows as $`O(\epsilon T^2)`$. DAgger (2011) runs the policy, asks the expert to label the visited states, retrains, and reduces this to $`O(\epsilon T)`$ under its assumptions.

Labeling actions without controlling the robot is awkward for people. In HG-DAgger (ICRA 2019) the human watches, takes over when needed, and only the takeover segments are added as expert data. BC-Z shows the value: with the same number of episodes, replacing half of the demonstrations by HG-DAgger data raised success from 27% to 53% on one task and from 23% to 47% on eight.

Practical rules for intervention data:

- Store who was in control at every step, or the data cannot be weighted.
- Down-weight or drop the seconds before a takeover, because they contain the mistake. Sirius (RSS 2023) sets their weight to zero and raises the weight of the corrections.
- For contact-rich tasks, interventions can also seed on-robot reinforcement learning. HIL-SERL (2024) reports near-perfect success on most of its tasks after 1–2.5 hours of training.

A sensible schedule is 50 demonstrations, a baseline policy, then two or three rounds of interventions before collecting more demonstrations.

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

For **Teleoperation and Demonstrations**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for teleoperation and demonstrations, and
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
| Domain Randomization | 2017 | sim-to-real method | Trains invariance by broad synthetic variation |
| RoboNet | 2019 | multi-robot dataset | Early large-scale heterogeneous robot video |
| DROID | 2024 | robot dataset | Collects diverse manipulation in many scenes |
| Open X-Embodiment | 2023 | data mixture | Established cross-robot co-training |
| Isaac Lab | 2024 | simulation stack | GPU-parallel robot learning workflows |
| ALOHA | 2023 | teleoperation | Low-cost bimanual data collection |
| UMI | 2024 | demonstration interface | Portable in-the-wild manipulation capture |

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
| DROID | teleoperated manipulation | downstream success | Diverse operators and environments |
| RH20T | multimodal manipulation | policy success | Large multi-sensor real robot collection |
| AgiBot World | large-scale manipulation | policy success | Over one million trajectories across 217 tasks |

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

- [Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware (ALOHA), RSS 2023](https://arxiv.org/abs/2304.13705)
- [GELLO: A General, Low-Cost, and Intuitive Teleoperation Framework for Robot Manipulators, IROS 2024](https://arxiv.org/abs/2309.13037)
- [Universal Manipulation Interface, RSS 2024](https://arxiv.org/abs/2402.10329)
- [What Matters in Learning from Offline Human Demonstrations for Robot Manipulation (robomimic), CoRL 2021](https://arxiv.org/abs/2108.03298)
- [A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning (DAgger), AISTATS 2011](https://arxiv.org/abs/1011.0686)
- [HG-DAgger: Interactive Imitation Learning with Human Experts, ICRA 2019](https://arxiv.org/abs/1810.02890)
- [Robot Learning on the Job (Sirius), RSS 2023](https://arxiv.org/abs/2211.08416)
- [How to Train Your Robots? The Impact of Demonstration Modality on Imitation Learning, ICRA 2025](https://arxiv.org/abs/2503.07017)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
