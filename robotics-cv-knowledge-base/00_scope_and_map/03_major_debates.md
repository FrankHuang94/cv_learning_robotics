# Major Debates

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** This topic establishes what belongs in a robotics-first vision agenda and prevents passive-image benchmark logic from substituting for embodied evidence.  
> **Related Sections:** [Field Map](02_field_map.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robotics CV is best understood as estimation for intervention. A representation is valuable when it preserves geometry, uncertainty, temporal persistence, and task-conditioned semantics well enough to select and monitor actions. The field therefore spans calibration, state estimation, mapping, grounding, affordances, active perception, contact sensing, and learned control. It overlaps mainstream CV, but differs in observability, distribution shift, latency, safety, and the causal effect of camera motion and robot action.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

Each entry gives the strongest case on both sides, the best available evidence, and the experiment that would change minds. Results are author-reported unless noted.

### 1. Modular pipeline or end-to-end policy?

- **For modular.** Modules can be tested, reused without task data, and bounded by a planner. [Gervet et al.](https://arxiv.org/abs/2212.00922) searched for objects in six unfamiliar homes: a modular learned system succeeded 90% of the time, while an end-to-end policy fell from 77% in simulation to 23% on the robot. [OK-Robot](https://arxiv.org/abs/2401.12202) reached 58.5% on pick-and-drop in ten homes with no training.
- **For end-to-end.** Nobody can write down the state of a half-folded shirt. [ACT](https://arxiv.org/abs/2304.13705) learned tasks such as slotting a battery at 80-90% success from ten minutes of demonstrations, and [π0.5](https://arxiv.org/abs/2504.16054) carried out multi-stage cleaning in homes absent from its training data.
- **What would settle it.** One robot, one set of unseen homes and one data budget, with each side tuning its own system and logging the cause of every failure. The answer probably splits by task: modular for navigation, learned for contact.

### 2. Explicit 3D input or RGB images?

- **For 3D.** Depth removes viewpoint ambiguity. Across 125 simulated tasks, [Zhu et al.](https://arxiv.org/abs/2402.02500) found that point clouds often beat RGB and RGB-D, including under changed viewpoints. [DP3](https://arxiv.org/abs/2403.03954) handled most of 72 simulated tasks with ten demonstrations each.
- **For RGB.** Depth sensors fail on glass, shiny metal and thin parts, and most large robot datasets and pretrained encoders are RGB. [OpenVLA](https://arxiv.org/abs/2406.09246) and π0.5 generalize from images alone, and [RoboArena](https://arxiv.org/abs/2506.18123) evaluators observed that current image-based policies cope with varied viewpoints and backgrounds.
- **What would settle it.** A data-scaling curve for matched 2D and 3D policies on real robots, evaluated at new camera poses. If the 3D advantage shrinks to zero as data grows, 3D is a sample-efficiency tool.

### 3. Simulation or real demonstrations?

- **For simulation.** Labels and resets are free. Locomotion is largely solved this way: a controller trained in simulation took ANYmal on a [2.2 km mountain hike without a fall](https://arxiv.org/abs/2201.08117). [IndustReal](https://arxiv.org/abs/2305.17110) transferred assembly at 83-99% success over 600 trials.
- **For real data.** Contact with soft or varied household objects is hard to simulate, and scenes are costly to build. [Lin et al.](https://arxiv.org/abs/2410.18647) reached about 90% success in new environments with 32 real environments and 50 demonstrations in each.
- **Current synthesis.** [Co-training](https://arxiv.org/abs/2503.24361) on both improved real performance by 38% on average.
- **What would settle it.** An exchange rate: how many simulated hours replace one real hour at equal real success, reported per task class.

### 4. Does human video teach robots to act?

- **For.** Human video is cheap and varied. [EgoMimic](https://arxiv.org/abs/2410.24221) found one extra hour of hand data more valuable than one extra hour of robot data. [Kareer et al.](https://arxiv.org/abs/2512.22414) report that transfer from human video appears once robot pretraining is diverse enough, nearly doubling performance on settings seen only in human data.
- **Against.** Video carries no forces and the wrong hand. [Burns et al.](https://arxiv.org/abs/2312.12444) found that encoders pretrained on manipulation video did not reliably survive small changes in lighting or texture. The positive results also depend on hand tracking or large robot datasets.
- **What would settle it.** An ablation with a fixed robot dataset, adding human video in steps, tested on contact-heavy tasks as well as pick-and-place.

### 5. More demonstrations or learning from experience?

- **For demonstrations.** Imitation is stable and predictable. Success rises with the diversity of data, and [TRI](https://arxiv.org/abs/2507.05331) found in blind trials that multitask pretraining cuts the task data needed by a factor of 3-5.
- **For experience.** Demonstrations contain few failures, so policies do not learn to recover. [π\*0.6](https://arxiv.org/abs/2511.14759) used autonomous attempts and corrections to roughly halve failure rates on its hardest tasks. [HIL-SERL](https://arxiv.org/abs/2410.21845) reached near-perfect success on single tasks after 1-2.5 hours of real-robot reinforcement learning.
- **What would settle it.** Equal operator hours spent on either new demonstrations or corrected attempts, compared by failure rate above 95% success, where the two should differ most.

### 6. Why do diffusion and flow policies work?

- **Standard view.** They represent several valid actions at once, where regression averages them. [Diffusion Policy](https://arxiv.org/abs/2303.04137) improved on earlier methods by 46.9% on average over 12 tasks.
- **Challenge.** [Pan et al.](https://arxiv.org/abs/2512.01809) find that the gain comes from iterative computation with intermediate supervision. Their two-step regression policy matches flow policies on common benchmarks.
- **What would settle it.** Tasks with measured multimodality, comparing one-step, few-step and generative heads with the same backbone. The practical stake is inference delay.

### 7. Is touch necessary?

- **For.** The gripper hides the contact. [3D-ViTac](https://arxiv.org/abs/2410.24091) and [Reactive Diffusion Policy](https://arxiv.org/abs/2503.02881) outperform vision-only baselines on fragile and contact-rich tasks. In [Amazon's stowing robot](https://arxiv.org/abs/2505.04572), contact measurements cut the average bias in estimated free space from 36 mm to 0.15 mm, although the spread stayed near 35-40 mm.
- **Against.** Tactile skins wear out and vary between units. ACT slots batteries with cameras only, and IndustReal deliberately avoided force/torque sensors because of cost, noise and fragility.
- **What would settle it.** The same policy with touch removed and with touch replaced by a recording from another trial, tested over thousands of contacts so that sensor wear is included.

### 8. Can simulated evaluation replace real trials?

- **For.** [SIMPLER](https://arxiv.org/abs/2405.05941) shows strong correlation between simulated and real policy performance on common setups, and [THE COLOSSEUM](https://arxiv.org/abs/2402.08191) finds that perturbations in simulation and reality have correlated effects (R² of 0.614).
- **Against.** Gervet et al. found that failure causes differ between simulation and reality. A correlation measured on weak policies may not hold among strong ones, where the ranking matters.
- **What would settle it.** Preregistered simulator predictions of rankings among policies above 80% real success, checked by blind trials in the style of RoboArena.

### Related debates with their own notes

[Generalist versus Specialist](../06_vla_and_embodied_foundation_models/07_generalist_vs_specialist.md) and [World Model versus VLA](../10_frontier_2024_2026/05_world_model_vs_vla.md) are treated separately. Two points are close to settled: learned visual features beat hand-designed ones for recognition, and hard safety limits belong in a separate verified layer whatever the policy.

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

Let a robot receive observations $`o_{0:t}`$, execute actions $`a_{0:t-1}`$, and
operate under a task variable $`g`$. A robotics-vision representation
$`z_t=f_\theta(o_{0:t},a_{0:t-1},g)`$ is useful only insofar as it supports a
decision rule $`\pi(a_t\mid z_t,g)`$ with low task risk. This definition is
deliberately stricter than requiring high mutual information with image labels.
It asks whether $`z_t`$ preserves the geometry, temporal state, uncertainty, and
causal structure needed by the action. Two representations can be equivalent
for classification yet radically different for collision avoidance or contact.

For **Major Debates**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for major debates, and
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
| Marr's vision framework | 1982 | theory | Separated computational goals, representations, and algorithms |
| Active Vision | 1988 | paradigm | Made sensing an action-selection problem |
| SayCan | 2022 | robot system | Combined language-model priors with grounded skill values |
| RT-2 | 2023 | VLA | Connected web-scale visual-language knowledge to robot actions |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| RoboTHOR / AI2-THOR | embodied navigation | SPL, success | Tests perception under action and viewpoint change |
| BEHAVIOR-1K | household activities | task success | Requires semantics, geometry, and state changes |
| Open X-Embodiment | cross-robot manipulation | policy success | Exposes embodiment and data-mixture effects |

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

- [Navigating to Objects in the Real World, 2022](https://arxiv.org/abs/2212.00922)
- [Point Cloud Matters: Rethinking the Impact of Different Observation Spaces on Robot Learning, NeurIPS 2024](https://arxiv.org/abs/2402.02500)
- [Sim-and-Real Co-Training: A Simple Recipe for Vision-Based Robotic Manipulation, 2025](https://arxiv.org/abs/2503.24361)
- [Emergence of Human to Robot Transfer in Vision-Language-Action Models, 2025](https://arxiv.org/abs/2512.22414)
- [A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation, 2025](https://arxiv.org/abs/2507.05331)
- [Much Ado About Noising: Dispelling the Myths of Generative Robotic Control, 2025](https://arxiv.org/abs/2512.01809)
- [Stow: Robotic Packing of Items into Fabric Pods, 2025](https://arxiv.org/abs/2505.04572)
- [Evaluating Real-World Robot Manipulation Policies in Simulation (SIMPLER), 2024](https://arxiv.org/abs/2405.05941)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
