# Research Questions Backlog

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** Research notes need explicit definitions, reading order, update rules, and falsifiable questions to remain useful as the field changes.  
> **Related Sections:** [How to Update This Database](02_how_to_update_this_database.md), [Knowledge Base Index](../INDEX.md)

## Overview

A living survey should separate stable foundations from frontier claims, record source dates, distinguish author-reported from independently reproduced results, and connect every benchmark to a robotics capability. Terminology must expose hidden assumptions: 'generalization' needs a specified axis; 'world model' needs a prediction target and action conditioning; 'real time' needs measured end-to-end latency; and 'open world' needs a failure and abstention protocol.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

Each question names a minimal experiment and the result that should change your mind. Thresholds are proposals; fix your own before collecting data. "Points" means percentage points of success.

Sizes: **S** is one person for up to a month with public data, simulation or logged trials. **M** is two to four months with one robot and a few GPUs. **L** is six months or more with several robots, sites or large compute.

### Calibration and geometry

- **G1 (S). Do image-based policies need extrinsic calibration?** *Experiment:* rotate the external camera by 0, 1, 2, 5 and 10 degrees at test time and run 50 trials each for an RGB policy and a point-cloud policy with updated extrinsics. *Change of mind:* if the RGB policy loses under 5 points at 5 degrees, calibration matters less than this database claims. [Zhu et al.](https://arxiv.org/abs/2402.02500) saw losses at 5 degrees in simulation.
- **G2 (S). Can calibration be maintained without a target?** *Experiment:* nudge a fixed camera by 0.5-2 degrees at random times for a month, refine from arm motion alone, and check weekly against a target. *Change of mind:* if the held-out error stays below 2 mm, drop scheduled calibration.
- **G3 (M). Can feed-forward reconstruction replace a depth camera for grasping?** *Experiment:* give one grasp planner sensor depth, learned stereo, and [VGGT](https://arxiv.org/abs/2503.11651) scaled by the known arm geometry; 200 grasps each, one quarter on transparent objects. *Change of mind:* if VGGT is within 3 points on opaque objects and ahead on transparent ones, the depth camera is optional.
- **G4 (S). Is predicted depth uncertainty useful for refusing a grasp?** *Experiment:* rank logged grasps by uncertainty at the contact points and plot failure rate against the share of grasps kept. *Change of mind:* if rejecting the worst 20% removes less than 30% of failures, the uncertainty is not decision-relevant.

Background: [Camera Models and Calibration](../02_robot_perception_foundations/02_camera_models_calibration.md).

### Mapping and memory

- **M1 (M). How fast does an object map go stale in a lived-in home?** *Experiment:* scan three homes daily for 30 days and fit the half-life of each object category. *Change of mind:* if small objects stay put for two weeks at the median, periodic rebuilding is enough and probabilistic memory is unnecessary.
- **M2 (S). Does an explicit scene graph beat a long-context video model for object search?** *Experiment:* 100 queries on the same recorded tours, with equal answer delay, scored by SPL. *Change of mind:* if the video model matches the graph, graph building is overhead for this task.
- **M3 (S). Do learned place descriptors reduce false loop closures in repetitive buildings?** *Experiment:* compare with a bag-of-words baseline at equal recall on corridors and warehouses, with the same geometric check. *Change of mind:* if false closures per kilometer do not halve, invest in the geometric check.
- **M4 (M). Can a Gaussian splat map support collision checking?** *Experiment:* test 1,000 planned arm motions against a splat map, a TSDF and a laser scan. *Change of mind:* if the splat map misses no more collisions than the TSDF at equal compute, one map can serve rendering and planning.

Background: [Scene Memory](../05_multimodal_perception/05_documentation_of_scene_memory.md).

### Recognition and grounding

- **R1 (S). Can open-vocabulary detectors say that an object is absent?** *Experiment:* query 200 scenes, half without the object, and tune one threshold on other scenes. *Change of mind:* if false accepts stay under 5% at 90% recall, a separate verification step is unnecessary.
- **R2 (S). Which offline metric predicts grasp success?** *Experiment:* for 500 logged grasps, correlate success with mask IoU, boundary error, depth error at contact and pose error. *Change of mind:* if mask IoU predicts best, ordinary segmentation benchmarks are good proxies after all.
- **R3 (M). Do VLMs choose functional grasps or merely visible ones?** *Experiment:* 15 tools, each with a use and a handover instruction, compared with a geometric planner and a part-labeled oracle. *Change of mind:* if the VLM comes within 5 points of the oracle, part-level affordance training is redundant.

Background: [Open-Vocabulary Robot Perception](../05_multimodal_perception/04_open_vocabulary_robot_perception.md).

### Contact and touch

- **T1 (M). At what clearance does touch start to matter?** *Experiment:* insertion at 2, 1, 0.5 and 0.2 mm with a compliant arm, with and without touch, 100 trials per cell. *Change of mind:* if the two curves overlap down to 0.2 mm, compliance is enough.
- **T2 (S). Do published visuotactile policies use touch?** *Experiment:* feed released checkpoints a touch recording from another trial. *Change of mind:* if success holds for most of them, reported gains come from something else, such as extra parameters.
- **T3 (M). Do tactile policies survive a sensor swap?** *Experiment:* train on one sensor unit, test on five others, then retest after 5,000 contacts. *Change of mind:* if the loss is under 5 points, variation between units does not block shared tactile datasets.

Background: [Visuotactile Learning](../05_multimodal_perception/02_visuotactile_learning.md).

### Policies and action generation

- **P1 (S). Do generative action heads need multimodal data to win?** *Experiment:* build a task with one, two or four equally valid solutions, and compare regression, two-step and flow heads on one backbone. *Change of mind:* if regression keeps up at four solutions, choose heads by delay alone. See [Pan et al.](https://arxiv.org/abs/2512.01809).
- **P2 (S). Is there one good chunk length?** *Experiment:* sweep the executed length from 0.1 to 1 s while adding delay and pushing the object mid-motion. *Change of mind:* if one setting stays within 3 points of the best everywhere, adaptive chunking is not worth building.
- **P3 (M). Do VLAs follow the instruction or the scene?** *Experiment:* put two plausible targets in view, ask for the less usual one, and repeat with wrong instructions. *Change of mind:* if success on the usual target is the same with a wrong instruction, the language input is ignored.
- **P4 (M). How many recovery demonstrations are best?** *Experiment:* keep operator hours fixed and vary the share of recovery data over 0, 10, 25 and 50%; score success after an induced slip. *Change of mind:* if no share helps, use corrections during autonomous runs instead.
- **P5 (L). Is cross-embodiment gain due to actions or to images?** *Experiment:* co-train with other robots' data, once with their actions and once with the actions masked. *Change of mind:* if both help equally, buy scene diversity, not robot diversity.

Background: [Diffusion Policy and Action Generation](../06_vla_and_embodied_foundation_models/06_diffusion_policy_and_action_generation.md).

### World models

- **W1 (M). Do video world models predict failure?** *Experiment:* condition on 300 recorded actions that missed by 1-3 cm and score the predicted outcome blind. *Change of mind:* if fewer than 10% of real failures are shown as successes, imagined rollouts can screen actions.
- **W2 (M). Can imagined rollouts rank strong policies?** *Experiment:* rank eight policies with real success above 70% in the model and on the robot. *Change of mind:* if the rank correlation exceeds 0.8, use the model for selection; below 0.5, use it only for debugging.
- **W3 (M). What limits video-then-inverse-dynamics control: the video or the inverse model?** *Experiment:* replace the generated future with a real recorded one. *Change of mind:* if success rises by less than 10 points, improve the inverse model first.

Background: [World Models for Robotics](../06_vla_and_embodied_foundation_models/05_world_models_for_robotics.md).

### Data and simulation

- **D1 (M). What is the exchange rate between simulated and real data?** *Experiment:* for one rigid and one deformable task, find the number of simulated demonstrations that matches 50, 100 and 200 real ones. *Change of mind:* if the rate is similar for both tasks, simulating soft contact is less of a barrier than assumed.
- **D2 (S). Is a new scene worth more than a new object?** *Experiment:* take logged data with both factors, and train on equal-sized subsets that vary one or the other. *Change of mind:* if the two are equal, collect whichever is cheaper. See [Lin et al.](https://arxiv.org/abs/2410.18647).
- **D3 (L). Does human video help when contact force matters?** *Experiment:* add 0, 10, 50 and 200 hours of egocentric video to a fixed robot dataset, and test wiping and insertion next to pick-and-place. *Change of mind:* if contact tasks gain as much as pick-and-place, missing force data is not the limit.
- **D4 (S). How much benchmark success is memorized?** *Experiment:* on a saturated simulation suite, shift object positions beyond the training range and paraphrase instructions. *Change of mind:* if top policies lose under 10 points, saturation reflects skill.

Background: [Robot Data Bottleneck](../07_data_simulation_and_training/01_robot_data_bottleneck.md).

### Evaluation and deployment

- **E1 (S). How many published comparisons survive a confidence interval?** *Experiment:* recompute intervals for the main claim in 100 recent papers that report trial counts. *Change of mind:* if over 70% remain significant, small samples are not the main problem.
- **E2 (M). Does a checkpoint perform the same in another laboratory?** *Experiment:* run one policy on three [DROID](https://droid-dataset.github.io/) setups with shared objects, 100 trials each. *Change of mind:* if the spread between sites is smaller than between policies, single-site results can be trusted.
- **E3 (M). How early can a robot tell that it is about to fail?** *Experiment:* train a detector on policy features and measure warning time at one false alarm per hour. *Change of mind:* if the median warning exceeds 2 s, asking for help is a practical safety layer.
- **E4 (M). Is the failure rate constant over a week?** *Experiment:* eight hours a day for five days, logging every intervention by cause. *Change of mind:* if the hourly rate stays within its interval, short tests extrapolate to long runs.
- **E5 (S). Can a VLM replace a human judge of success?** *Experiment:* label 1,000 clips blind, one third of them near misses. *Change of mind:* if agreement on near misses matches that between two people, automatic scoring is safe to use.
- **E6 (S). Does jitter hurt more than constant delay?** *Experiment:* give a policy a constant 80 ms delay, then a variable delay with the same mean. *Change of mind:* if success is equal, reduce average delay first.

Background: [Evaluation and Benchmarks](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md), [Compute, Latency and Deployment](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md).

### How to pick one

Start with an S question whose answer would change what you build next. Do a power calculation before the first trial: separating 60% from 80% takes about 80 trials per arm, and 80% from 90% about 200. Write down the threshold, the exclusion rules and the person who scores the trials. Report the result either way, and add it to this page.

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

A research note should encode an argument, not a bibliography. Its minimal
structure is: problem definition, assumptions, formal objective, evidence,
counter-evidence, failure modes, and falsifiable next experiments. Confidence
should be tied to source quality and replication status. Updating a note means
changing the claim graph when evidence changes, preserving dates and unresolved
contradictions rather than silently replacing old conclusions.

For **Research Questions Backlog**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for research questions backlog, and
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
| PRISMA 2020 | 2021 | review protocol | Provides transparent literature selection practices |
| Semantic Scholar | 2015 | literature graph | Supports citation tracing |
| Connected Papers | 2020 | discovery tool | Maps neighboring literature |
| Zotero | 2006 | reference manager | Maintains source metadata and snapshots |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| Database completion audit | coverage | files and sections complete | Prevents hollow scaffolding |
| Citation freshness audit | recency | age and source class | Flags unstable claims |
| Replication audit | evidence quality | independent confirmations | Separates demonstrations from established capability |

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

- [Is Your Imitation Learning Policy Better than Mine? Policy Comparison with Near-Optimal Stopping, RSS 2025](https://arxiv.org/abs/2503.10966)
- [Robot Learning as an Empirical Science: Best Practices for Policy Evaluation, 2024](https://arxiv.org/abs/2409.09491)
- [AutoEval: Autonomous Evaluation of Generalist Robot Manipulation Policies in the Real World, 2025](https://arxiv.org/abs/2503.24278)
- [Point Cloud Matters: Rethinking the Impact of Different Observation Spaces on Robot Learning, NeurIPS 2024](https://arxiv.org/abs/2402.02500)
- [Data Scaling Laws in Imitation Learning for Robotic Manipulation, 2024](https://arxiv.org/abs/2410.18647)
- [DROID: A Large-Scale In-The-Wild Robot Manipulation Dataset, 2024](https://arxiv.org/abs/2403.12945)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
