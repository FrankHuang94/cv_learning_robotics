# Overview

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Robot learning is constrained less by raw model capacity than by expensive action-labeled trajectories, inconsistent embodiments, sparse failures, and weak evaluation. Overview must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Robot Data Bottleneck](01_robot_data_bottleneck.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot data couples observations to actions, timing, embodiment, controller settings, and outcomes. Teleoperation yields grounded demonstrations but embeds operator strategy and hardware quirks. Simulation offers scale and privileged labels, yet visual, contact, dynamics, and behavior-policy gaps compound. Passive video supplies semantic and physical priors without executable actions. Effective training mixtures use web data for semantics, robot data for control, simulation for coverage, and autonomous rollouts for hard cases, while tracking provenance and leakage.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

This directory covers how robot policies get their training data, how the data is mixed, and how the result is measured. The central fact is a trade between quantity and relevance: the data that is easiest to collect says least about what motor command to send.

### The data pyramid

| Source | What it costs | What it teaches | What is missing |
|---|---|---|---|
| Web images and video | Almost nothing | Object names, scene layout, typical event order | Actions, contact, metric scale |
| Egocentric human video with hand tracking | One person-hour gave 1,400 demonstrations in EgoMimic, against 135 by teleoperation | Hand paths, grasp choice, task order | Robot kinematics, gripper commands |
| Handheld grippers and exoskeletons | About 3 times teleoperation speed (UMI, DexCap) | End-effector paths in many real places | Feasibility for the target arm |
| Simulation and synthesized demonstrations | Compute, plus asset and scene building | Coverage, reinforcement learning, rare states | True contact and appearance |
| Teleoperation on the target robot | One operator and one robot, in real time | Executable commands with correct timing | Scale and variety |
| Autonomous rollouts with interventions | A supervised fleet | Recovery from the policy's own mistakes | Anything the policy never reaches |

NVIDIA described this layering as a pyramid when it introduced GR00T N1 (March 2025). That model used 88 hours of in-house teleoperation at the top, about 827 hours of generated robot video, and 780,000 simulated trajectories equal to 6,500 hours, produced in 11 hours of compute time. π0.5 (April 2025) made the same point with real data: about 400 hours of mobile manipulation were only 2.4% of its first training phase, and removing the other sources clearly reduced performance.

### How sources are combined

There are three common patterns, and large systems use all of them.

1. **Pretrain, then fine-tune.** Broad data first, target-robot data last. Simple, but late fine-tuning can erase skills and language following.
2. **Co-train.** Sample simulated or foreign data and target-robot data in every batch.
3. **Label, then merge.** Action-free video gets pseudo-actions from an inverse dynamics model, a latent action model or hand retargeting, and then joins the robot data.

For co-training with simulation the loss is

```math
\mathcal{L}=\alpha\,\mathcal{L}_{\mathrm{sim}}+(1-\alpha)\,\mathcal{L}_{\mathrm{real}},
```

where $`\alpha`$ is the probability of drawing a simulated sample. Maddukuri et al. (RSS 2025) measured an average gain of 38% on real tasks. The ratio mattered: on one task with 20 real and 1,000 simulated demonstrations, $`\alpha=0.99`$ was best and equal mixing was worse.

Weights between datasets matter as much as size. Re-Mix (CoRL 2024) learned domain weights for Open X-Embodiment data that beat uniform weights by 38% and expert-chosen weights by 32% on average. A quarter of the data, chosen with those weights, performed about as well as all of it.

### Reference quantities

- **One narrow task, one location.** 50 demonstrations, or 10–20 minutes of recorded data per task in the original ALOHA work.
- **One task, any room and any object of the category.** About 32 environments with 50 demonstrations each. Four collectors with handheld grippers did this in one afternoon (ICLR 2025).
- **An open multi-task policy.** Roughly 100,000 to 1,000,000 trajectories: OpenVLA used 970,000.
- **Industrial pretraining.** Tens of thousands of hours or more; see [Robot Data Bottleneck](01_robot_data_bottleneck.md) for company-reported figures.

### A working order of decisions

1. Write down the deployment distribution: rooms, objects, instructions, camera mounts and success criterion.
2. Pick the evaluation first, with enough trials to see the improvement you hope for. The arithmetic is in [Evaluation and Benchmarks](08_evaluation_and_benchmarks.md).
3. Collect a small set on the target robot and train a baseline. Its failures tell you which layer of the pyramid to buy next.
4. Failures on new rooms or objects call for diverse data from handheld devices or human video. Failures near contact call for target-robot demonstrations and interventions. Failures on rare states call for simulation.
5. Fix action conventions, normalization and time alignment before merging anything. Check these first when a merge makes a policy worse.
6. Tune mixture weights, then retrain and repeat from step 3.

### Where each topic is covered

- Collection hardware, quality control and interventions: [Teleoperation and Demonstrations](02_teleoperation_and_demonstrations.md).
- Public datasets, licences and format problems: [Cross Embodiment Datasets](03_cross_embodiment_datasets.md).
- Physics engines and how to choose one: [Simulation Platforms](04_simulation_platforms.md), and transfer methods in [Sim2real and Domain Randomization](05_sim2real_and_domain_randomization.md).
- Latent actions, retargeted video and augmentation: [Synthetic Data and Video Data](06_synthetic_data_and_video_data.md).
- Visual encoders: [Self Supervised Robot Perception](07_self_supervised_robot_perception.md).

### What is contested

Groups disagree on which layer should grow. Companies with fleets argue for real robot hours, others for egocentric human video, others for generated video or simulation. No public study compares them at equal cost on the same robot and tasks. Until one exists, treat a claim that one source is enough as a statement about that group's tasks.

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

For **Overview**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for overview, and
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

- [GR00T N1: An Open Foundation Model for Generalist Humanoid Robots, arXiv 2025](https://arxiv.org/abs/2503.14734)
- [Sim-and-Real Co-Training: A Simple Recipe for Vision-Based Robotic Manipulation, RSS 2025](https://arxiv.org/abs/2503.24361)
- [Re-Mix: Optimizing Data Mixtures for Large Scale Imitation Learning, CoRL 2024](https://arxiv.org/abs/2408.14037)
- [Data Scaling Laws in Imitation Learning for Robotic Manipulation, ICLR 2025](https://arxiv.org/abs/2410.18647)
- [π0.5: a Vision-Language-Action Model with Open-World Generalization, arXiv 2025](https://arxiv.org/abs/2504.16054)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
