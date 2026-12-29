# Cross Embodiment Datasets

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Robot learning is constrained less by raw model capacity than by expensive action-labeled trajectories, inconsistent embodiments, sparse failures, and weak evaluation. Cross Embodiment Datasets must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Teleoperation and Demonstrations](02_teleoperation_and_demonstrations.md), [Simulation Platforms](04_simulation_platforms.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot data couples observations to actions, timing, embodiment, controller settings, and outcomes. Teleoperation yields grounded demonstrations but embeds operator strategy and hardware quirks. Simulation offers scale and privileged labels, yet visual, contact, dynamics, and behavior-policy gaps compound. Passive video supplies semantic and physical priors without executable actions. Effective training mixtures use web data for semantics, robot data for control, simulation for coverage, and autonomous rollouts for hard cases, while tracking provenance and leakage.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

Public robot datasets differ in robot, sensors, collection rules and licence. Choosing one is mostly a question of whether its actions, cameras and terms match your use. Sizes below come from the dataset papers. Licences were checked on project or Hugging Face pages in December 2026.

### Comparison

| Dataset | Size | Robots, scenes and sensors | Licence |
|---|---|---|---|
| Open X-Embodiment (2023) | Over 1 million trajectories pooled from 60 datasets | 22 embodiments, 34 labs; mostly RGB, camera setups differ | CC BY 4.0 for the release; check each component |
| DROID (2024) | 76,000 trajectories, 350 hours | One Franka design at 13 institutions, 564 scenes; three stereo cameras | CC BY 4.0 |
| BridgeData V2 (2023) | 60,096 trajectories, of which 9,731 scripted | WidowX 250, 24 toy-kitchen and tabletop scenes; RGB, some depth, 5 Hz | CC BY 4.0 |
| RH20T (2023) | About 110,000 sequences, each with a human video | 4 arm types in 7 configurations; RGB-D, force-torque, audio | Split: CC BY-SA 4.0 part and non-commercial part |
| AgiBot World (2025) | 1,001,552 trajectories, 2,976 hours | Over 100 units of one dual-arm mobile robot, 106 scenes; some dexterous hands and tactile | CC BY-NC-SA 4.0 (paper) |
| Galaxea Open-World (2025) | 100,000 trajectories, 500 hours | One mobile dual-arm robot, 50 scenes at 11 sites; subtask labels | CC BY-NC-SA 4.0 |
| RoboMIND (2024) | 107,000 trajectories, 305 hours, plus 5,000 labeled failures | Franka, UR5e, AgileX dual-arm, Tien Kung humanoid; part simulated | Apache 2.0 |
| RoboCOIN (2025) | Over 180,000 demonstrations, 421 tasks | 15 dual-arm platforms, 16 environments | Apache 2.0 |

RoboMIND 2.0 (December 2025) extends the series to 310,000 dual-arm trajectories on six embodiments, with 12,000 tactile episodes.

For commercial work the non-commercial terms on AgiBot World, Galaxea and part of RH20T are the first filter. A permissive label on a collection does not override the terms of a component dataset.

### What to use for what

- **Language-conditioned tabletop policies on a low-cost arm:** BridgeData V2. It is small, consistent and well understood.
- **Scene diversity with one robot:** DROID, after filtering.
- **Two-arm and mobile manipulation:** AgiBot World or Galaxea for research; RoboCOIN or RoboMIND where the licence matters.
- **Contact and force:** RH20T.
- **Cross-robot pretraining:** a weighted subset of Open X-Embodiment. Octo used 25 of the datasets and RT-X used 12.

### Two storage formats

RLDS stores each episode as a sequence of steps in TensorFlow records. Open X-Embodiment and the main DROID release use it. It streams well at scale and ties you to `tf.data`. In the last step of an episode, action and reward are invalid by definition, and careless loaders train on them.

LeRobotDataset v3 stores low-dimensional signals in Parquet and cameras in MP4, with many episodes per file and an index in metadata. It is native to PyTorch, can stream from the Hugging Face Hub, and is easier for small teams. Its images are video-compressed, which is fine for policies and poor for photometric or depth work.

Conversion between the two is where errors enter. Check the frame count, the frame rate, the offset between action and observation, and the episode boundaries on at least ten episodes by eye.

### Known problems

- **The same numbers mean different actions.** In Open X-Embodiment the seven action values can be absolute, relative or velocity, and the end-effector frames are not aligned across datasets.
- **Gripper polarity flips.** Octo maps every dataset to 1 for open and 0 for closed. The openpi code for π0 uses 0 for open and 1 for closed. A wrong sign gives a policy that approaches correctly and never grasps.
- **No-op actions.** The original BridgeData V2 recorded an all-zero action at the first step of every demonstration, and OpenVLA trained on it froze at test time until those steps were removed. DROID contains many idle steps, and the openpi authors report that filtering them improves policies significantly.
- **Camera extrinsics.** DROID's authors released improved calibration for 36,000 episodes in April 2025. Treat the original extrinsics of the remaining episodes as approximate before using them for 3D policies.
- **Language labels.** BridgeData V2 instructions were written afterwards by crowd workers. DROID received a larger annotation release in December 2024, with three instructions for 95% of successful episodes. An older copy will lack it.
- **Size is a weak predictor of value.** OpenVLA gave DROID a 10% weight and removed it for the last third of training because the model was not fitting it. In Re-Mix, learned weights beat uniform ones by 38%.

### Before merging a dataset

1. Convert actions to one definition and one gripper sign, and write both down in the metadata.
2. Compute normalization statistics per dataset, after conversion.
3. Overlay projected end-effector positions on images for a sample of episodes. This exposes frame and calibration errors in minutes.
4. Remove idle steps and duplicates.
5. Train with and without the new dataset, and evaluate on the target robot only.

The effect of adding other robots is discussed in [Embodiment Scaling Questions](../06_vla_and_embodied_foundation_models/10_embodiment_scaling_questions.md).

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

For **Cross Embodiment Datasets**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for cross embodiment datasets, and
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

**Large heterogeneous datasets released or expanded in 2025–2026**

- **Galaxea Open-World Dataset:** more than 500 hours of mobile bimanual data across about 50 scenes.
- **AgiBot's datasets and Genie Sim tooling.**
- **LeRobot community datasets** on the Hugging Face Hub.
- **BEHAVIOR-1K challenge data:** 10,000 teleoperated demonstrations, more than 1,200 hours.
- **Multi-embodiment pretraining corpora behind open VLAs:**
  - LingBot-VLA: about 20,000 hours from nine dual-arm robots.
  - RDT2: UMI human demonstrations intended for zero-shot transfer to unseen arms.

**Persistent comparability problems**

Action conventions, camera layouts, success labels and licenses differ across sources. Galaxea, for example, moved its model repository from Apache-2.0 to non-commercial community licenses during 2026, and its dataset card lists CC BY-NC-SA 4.0.

Embodiment-aware model components absorb heterogeneity rather than removing it. Examples are X-VLA soft prompts, GR00T embodiment modules and π-style action experts.

**Update: October to December 2026**

- **[NVIDIA Human-1M-100K](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K):** 100,000 hours of egocentric human video, CC-BY-4.0.
- **[Qwen-RobotManip](https://arxiv.org/abs/2606.17846)** shows that about 38,100 hours can be assembled from open sources alone.
- **[ZETA](https://arxiv.org/abs/2609.02546)** measures zero-shot transfer to 14 held-out embodiments under controlled conditions.

**Sources:** [Galaxea dataset and G0](https://arxiv.org/abs/2509.00576) · [Galaxea dataset card](https://huggingface.co/datasets/OpenGalaxea/Galaxea-Open-World-Dataset) · [BEHAVIOR Challenge 2025](https://behavior.stanford.edu/challenge/archive/2025/index.html) · [LingBot-VLA](https://arxiv.org/abs/2601.18692) · [RDT2](https://arxiv.org/abs/2602.03310) · [X-VLA](https://arxiv.org/abs/2510.10274)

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

- [Open X-Embodiment: Robotic Learning Datasets and RT-X Models, ICRA 2024](https://arxiv.org/abs/2310.08864)
- [DROID: A Large-Scale In-The-Wild Robot Manipulation Dataset, RSS 2024](https://arxiv.org/abs/2403.12945)
- [DROID project page with calibration and annotation updates](https://droid-dataset.github.io/)
- [BridgeData V2: A Dataset for Robot Learning at Scale, CoRL 2023](https://arxiv.org/abs/2308.12952)
- [AgiBot World Colosseo, arXiv 2025](https://arxiv.org/abs/2503.06669)
- [RoboMIND: Benchmark on Multi-embodiment Intelligence Normative Data, RSS 2025](https://arxiv.org/abs/2412.13877)
- [LeRobotDataset v3.0 documentation](https://huggingface.co/docs/lerobot/lerobot-dataset-v3)
- [RLDS format specification](https://github.com/google-research/rlds)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
