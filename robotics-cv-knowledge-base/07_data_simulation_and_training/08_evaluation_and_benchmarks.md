# Evaluation and Benchmarks

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Robot learning is constrained less by raw model capacity than by expensive action-labeled trajectories, inconsistent embodiments, sparse failures, and weak evaluation. Evaluation and Benchmarks must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Self Supervised Robot Perception](07_self_supervised_robot_perception.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot data couples observations to actions, timing, embodiment, controller settings, and outcomes. Teleoperation yields grounded demonstrations but embeds operator strategy and hardware quirks. Simulation offers scale and privileged labels, yet visual, contact, dynamics, and behavior-policy gaps compound. Passive video supplies semantic and physical priors without executable actions. Effective training mixtures use web data for semantics, robot data for control, simulation for coverage, and autonomous rollouts for hard cases, while tracking provenance and leakage.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

Robot evaluation is a measurement problem with few samples and binary outcomes. This section gives the arithmetic, what simulation can replace, and a protocol.

### Metrics

- **Success rate** needs a written predicate and a time limit. It hides near misses.
- **Staged or partial score** gives credit per completed subgoal. It separates "never reached the cup" from "dropped it at the end".
- **Throughput**, successes per hour including failures and resets, is what a deployment buys.
- **Mean time between interventions** suits continuous operation better than per-episode success.
- **Pairwise preference** gives a ranking through a Bradley-Terry or Elo model, even when evaluators choose their own tasks. It does not say how good the best policy is.

### How many trials?

Suppose a policy succeeds in 16 of 20 trials. The Wilson interval for $`k`$ successes in $`n`$ trials, with $`\hat p=k/n`$ and $`z=1.96`$, is

```math
\frac{\hat p+\frac{z^2}{2n}\pm z\sqrt{\frac{\hat p(1-\hat p)}{n}+\frac{z^2}{4n^2}}}{1+\frac{z^2}{n}} .
```

For $`\hat p=0.8`$ and $`n=20`$ the center is 0.752 and the half-width 0.167, so the interval runs from 58% to 92%. "80% success" from 20 trials is compatible with a policy that fails two times in five.

| Trials at 80% observed | 95% interval |
|---|---|
| 10 | 49% to 94% |
| 20 | 58% to 92% |
| 50 | 67% to 89% |
| 100 | 71% to 87% |

Comparing two policies needs more. With 5% significance and 80% power, the trials required *per policy* are about 39 to separate 50% from 80%, 62 for 70% against 90%, 200 for 80% against 90%, and 290 for 70% against 80%. A result of 18/20 against 14/20 has a two-sided Fisher $`p`$ of 0.24.

High reliability is the most expensive to show. If no failure occurs in $`n`$ trials, the 95% lower bound on success is $`0.05^{1/n}`$. Claiming 99% takes 298 consecutive successes.

Two habits save trials. Alternate the policies on the same photographed initial states, which removes shared variation. If you want to stop early, use a sequential test: adding trials until the result looks significant inflates false positives. STEP (2025) corrects for this with up to 32% fewer trials than earlier sequential tests.

### Can simulation replace real trials?

It can rank policies in narrow settings. SimplerEnv (CoRL 2024) rebuilt Google Robot and WidowX scenes, matched the controller by system identification, and pasted real backgrounds behind simulated objects. Two metrics describe the agreement:

- Pearson $`r`$ between simulated and real success, which was 0.92 on average on the Google Robot tasks;
- mean maximum rank violation, the real performance lost through wrong ordering, which was 0.056 (0 is perfect).

Validation loss on the same six policies had $`r=0.31`$, a poor basis for model selection. PolaRiS (December 2025) builds scenes from a short video scan by Gaussian splatting and co-trains policies on a little simulated data. It reports an average $`r=0.9`$ with real tests and 0.98 with RoboArena scores.

Three cautions apply. Each correlation rests on a handful of policies. A wide spread of policy quality makes $`r`$ large even if close competitors are misordered. The tasks are mostly rigid pick, place and drawer tasks. Use simulation to discard weak checkpoints and hardware to compare the last two or three.

### Benchmarks

| Benchmark | Content | Protocol | Watch for |
|---|---|---|---|
| LIBERO (2023) | 130 tasks, 50 demonstrations each | Success on training tasks, new initial states | Saturated and easy to memorize |
| CALVIN (2021) | 34 tasks in 4 related scenes | 1,000 chains of 5 instructions, average length completed | Train on ABC, test on D is the harder split |
| RLBench (2019) | 100 tasks with motion-planner demonstrations | Success, often on a task subset | Scripted data favors keyframe methods |
| RoboCasa (2024) | 100 kitchen tasks in 120 scenes | Success on atomic and composite tasks | Generated data quality |
| SimplerEnv (2024) | Digital copies of Bridge and Google Robot scenes | Success, compared with real results | Zero-shot policies only; rigid objects |
| LIBERO-Plus (2025) | 10,030 perturbed LIBERO tasks | Success for each of 7 perturbation types | Shares LIBERO's assets and motions |
| RoboArena (2025) | User-chosen tasks on DROID robots | Pairwise comparison; 612 in the paper | Franka with DROID cameras only |

### Memorization

LIBERO tests on its training tasks with tiny changes of object position, so replaying a trajectory can score well. LIBERO-PRO (October 2025) tested this directly. Models above 90% on the standard protocol fell to 0% in its generalized setting, which changes objects, initial states, instructions and environments, and they kept grasping after the target had been replaced. A high LIBERO score alone therefore shows little beyond working training code. Report LIBERO-Plus or LIBERO-PRO next to it. The separate perturbation results are listed in [Levels of Generalization](../06_vla_and_embodied_foundation_models/08_levels_of_generalization.md).

### A protocol that holds up

1. Fix the tasks, success predicate, time limit, initial states and number of trials before training ends.
2. Use simulation or an automated cell to select one checkpoint per method. AutoEval (2025) cut human supervision time by over 99% on its Bridge cells.
3. Run at least 50 real trials per policy for a headline claim, spread over at least five scenes or object sets, alternating policies and hiding which one is running.
4. Include one strong baseline that you fine-tuned on the same data, and one trivial control such as replaying a demonstration.
5. Test language with a counterfactual instruction, and one visual shift such as a moved camera.
6. Publish the trial table and all videos, including the failures.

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

For **Evaluation and Benchmarks**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for evaluation and benchmarks, and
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

Evaluation infrastructure changed more in 2025–2026 than at any time since the release of LIBERO and CALVIN.

**Distributed real-robot evaluation**

- **RoboArena** (arXiv 2506.18123, CoRL 2025)
  - Evaluators choose their own tasks and scenes and run blind pairwise A/B comparisons on DROID setups.
  - Preferences are aggregated into a global ranking.
- **RoboChallenge / Table30** (arXiv 2510.17950): hosts physical robots online. Participants run their own policies against them through an API, without handing over model weights.

**Large standardized suites**

- **BEHAVIOR Challenge 2025** (NeurIPS 2025)
  - 50 full-length household tasks in simulation, scored with a partial-credit Q-score.
  - The winner, a π0.5-based entry, scored about 26% (arXiv 2512.06951), showing how far long-horizon household autonomy remains.
- **GM-100** (Shanghai Jiao Tong University, arXiv 2601.11421): 100 real-world tasks, used in Ant Group's LingBot-VLA evaluations.

**Learned evaluators**

- Veo-based evaluation of Gemini Robotics policies.
- Ctrl-World.
- RoboJEPA's imagination-error proxy.
- These promise cheap policy ranking but require periodic validation against physical trials.

**Saturation and fresh claims**

- LIBERO is effectively saturated, with reported averages of 98% and above.
- Company leaderboard claims on RoboArena or other arenas (for example, for DreamZero) should be checked against the arena's own published rankings and dates.

**Update: October to December 2026**

**Benchmarks under audit**

- [A CoRL 2026 oral](https://arxiv.org/abs/2606.04233) audits five simulation benchmarks. A 0.09B probe with no language encoder scores at or near the best reported results on LIBERO, and most reported LIBERO gains are not provably significant.
- [LIBERO-PRO](https://arxiv.org/abs/2510.03827) shows models above 90% falling to 0% under reasonable changes.
- [A sensitivity study](https://arxiv.org/abs/2611.38676) found two policies equal at about 98% on LIBERO-Object and at 22.1% and 89.5% on other feasible placements.

**Physical trials**

- [PhAIL](https://arxiv.org/abs/2612.16633): 3,800 trials on 289 tasks with 95% intervals. Autonomous systems complete at most 37% of multi-step tasks, against 95.6% overall for human teleoperators.
- [RoboArena](https://robo-arena.github.io/): on December 29, 2026 Spirit v1.6 and DreamZero led with overlapping intervals. The site showed no policy server online during the previous 30 days, so the ranking may be frozen.

**Long tasks**

- [The 2026 BEHAVIOR Challenge](https://behavior.stanford.edu/challenge/) had 100 simulated household tasks. The winner reached a Q-score of 0.683 and completed 48.2% of tasks fully. The task set differs from 2025, so the scores cannot be compared directly.
- The [winning system](https://arxiv.org/abs/2612.35965) lets a frozen vision-language agent write and revise classical perception and planning programs, and calls learned policies when they fit.

**Simulation as a substitute**

- [TRI's Raiden study](https://arxiv.org/abs/2612.36361) paired 3,150 real rollouts with simulated ones and found a mean per-task correlation of 0.82 to 0.86.
- PhAIL found only weak agreement (Kendall tau 0.42-0.50) between public simulator leaderboards and its physical ranking.

**Sources:** [RoboArena](https://arxiv.org/abs/2506.18123) · [RoboChallenge / Table30](https://arxiv.org/abs/2510.17950) · [BEHAVIOR Challenge 2025](https://behavior.stanford.edu/challenge/archive/2025/index.html) · [BEHAVIOR 2025 winning entry](https://arxiv.org/abs/2512.06951) · [GM-100](https://arxiv.org/abs/2601.11421) · [Veo policy evaluator](https://arxiv.org/abs/2512.10675) · [Ctrl-World](https://arxiv.org/abs/2510.10125) · [RoboJEPA](https://arxiv.org/abs/2610.10515)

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

- [Robot Learning as an Empirical Science: Best Practices for Policy Evaluation, arXiv 2024](https://arxiv.org/abs/2409.09491)
- [Is Your Imitation Learning Policy Better than Mine? Policy Comparison with Near-Optimal Stopping (STEP), arXiv 2025](https://arxiv.org/abs/2503.10966)
- [Evaluating Real-World Robot Manipulation Policies in Simulation (SimplerEnv), CoRL 2024](https://arxiv.org/abs/2405.05941)
- [PolaRiS: Scalable Real-to-Sim Evaluations for Generalist Robot Policies, arXiv 2025](https://arxiv.org/abs/2512.16881)
- [RoboArena: Distributed Real-World Evaluation of Generalist Robot Policies, CoRL 2025](https://arxiv.org/abs/2506.18123)
- [LIBERO-PRO: Towards Robust and Fair Evaluation of Vision-Language-Action Models Beyond Memorization, arXiv 2025](https://arxiv.org/abs/2510.03827)
- [LIBERO: Benchmarking Knowledge Transfer for Lifelong Robot Learning, NeurIPS 2023](https://arxiv.org/abs/2306.03310)
- [AutoEval: Autonomous Evaluation of Generalist Robot Manipulation Policies in the Real World, arXiv 2025](https://arxiv.org/abs/2503.24278)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
