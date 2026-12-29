# Task and Motion Interface

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Perception becomes useful only when it closes the loop: selecting goals, constraining plans, detecting contact and progress, and triggering recovery. Task and Motion Interface must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Long Horizon Task Execution](04_long_horizon_task_execution.md), [Planning with Visual Representations](06_planning_with_visual_representations.md), [Knowledge Base Index](../INDEX.md)

## Overview

Manipulation emphasizes pose, affordance, contact, and object-state change; navigation emphasizes localization, free space, semantics, and persistent memory. Long-horizon behavior needs both fast reactive feedback and slower task-level reasoning. Open-loop action chunks improve throughput but accumulate model error; fully reactive control can be myopic and computationally expensive. Practical systems mix learned visuomotor policies, geometric constraints, skill libraries, and explicit monitors.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Two coupled searches

Task and motion planning (TAMP) chooses a sequence of actions and the continuous values that make it work: grasps, placements, joint paths. A plan skeleton fixes the actions and leaves the values open:

```math
\text{find } a_{1:n},\,\theta_{1:n} \quad \text{s.t.} \quad s_i = f(s_{i-1},a_i,\theta_i),\;\; C_{a_i}(s_{i-1},\theta_i) \le 0,\;\; s_n \in G
```

The two levels depend on each other. To put a mug on a crowded shelf, the robot may need to open a door first (a symbolic fact), and a grasp from above may fail because the shelf leaves no room for the hand (a geometric fact). A purely symbolic plan misses the second problem, and a motion planner alone never thinks of the door.

[Garrett et al.](https://arxiv.org/abs/2010.01083) (2021 survey) order the methods by when the continuous values are solved:

- **Sequence first:** find a skeleton, then solve its constraints. Efficient when most skeletons are feasible.
- **Satisfaction first:** sample many grasps, placements and paths, then search over them.
- **Interleaved:** add actions and values together, and prune partial plans early.

### Solving the constraints

**Sampling.** [PDDLStream](https://arxiv.org/abs/1802.08705) (ICAPS 2020) extends the planning language PDDL with streams. A stream is a sampler that declares its inputs, its outputs and the facts it certifies, for example "this configuration reaches this grasp". The planner first assumes optimistic outputs, finds a plan, and only then runs the samplers that plan needs. It is general and slows down when valid values are rare.

**Optimization.** The skeleton becomes a trajectory problem with contact switches. Graphics processors have made this practical: [cuRobo](https://arxiv.org/abs/2310.17274) solves collision-free arm motions in 50 ms on average, and [cuTAMP](https://arxiv.org/abs/2411.11833) (RSS 2025) refines thousands of candidate solutions for one skeleton in parallel and handles highly constrained problems in seconds. It can stop in local minima and still needs a skeleton.

### What perception has to deliver

| Planner needs | Perception output | Typical failure |
|---|---|---|
| Objects and symbols such as On, In, Open | Instance masks, relation or state classifiers | A wrong relation makes a goal look finished |
| Collision geometry | Completed meshes, signed distance field, unknown space marked | Hidden space treated as free |
| Candidate grasps and placements | Scored poses, reachable from the current base | High score, but no arm solution |
| Articulation | Joint axis, limits, current angle | Axis off by a few degrees jams the door |
| Trust | Confidence, timestamp, last confirming view | Old facts used as current |

[Curtis et al.](https://arxiv.org/abs/2108.04145) (2021) connected learned segmentation, shape completion and grasp prediction to PDDLStream. The robot handled unknown objects and reached the goal in 24 of 25 trials over five tasks. Each iteration took 30 to 48 s of perception and 18 to 42 s of planning in that implementation.

### Learned interfaces

| System | What passes between task and motion | Reported behavior | Main limit |
|---|---|---|---|
| [SayCan](https://arxiv.org/abs/2204.01691), 2022 | One score per skill | 84% correct plans, 74% executed | Chooses one skill at a time |
| [Text2Motion](https://arxiv.org/abs/2303.12153), 2023 | Feasibility of a whole skill sequence | 82% against 13% for earlier language planners | Fixed skill library |
| [VoxPoser](https://arxiv.org/abs/2307.05973), 2023 | 3D value maps written by a language model | 88% on real tasks, 70% with disturbances; replans at 5 Hz | Coarse 100-cube grid, misses fine object geometry |
| [ReKep](https://arxiv.org/abs/2409.01652), 2024 | Cost functions over tracked 3D keypoints | 69% with annotated constraints, 44% fully automatic | Point tracking under occlusion |

SayCan multiplies a language score by a value function that estimates whether the skill can succeed from the current state:

```math
\pi^\ast = \arg\max_{\pi}\; p(\ell_\pi \mid i)\; p(c_\pi \mid s,\ell_\pi)
```

Here $`i`$ is the instruction, $`\ell_\pi`$ the skill description and $`c_\pi`$ the event that it succeeds. The product is greedy. It cannot see that a grasp chosen now blocks a placement later, which is the gap Text2Motion addresses.

VoxPoser and ReKep move the interface from symbols to geometry. A language model writes code that places attraction, avoidance or keypoint constraints in the observed scene, and an optimizer produces the motion. ReKep solves its problem at about 10 Hz after a first solution of about 1 s, so it can react when the object moves.

### Stale state

A plan is valid for the world at the time of the last observation. Three situations break it: a person moves an object, an earlier action has a side effect, or the first look was wrong. OK-Robot, for example, builds its map from one scan of the home and does not update it, which its authors list as a limitation.

A fact expires when the object could have moved farther than the tolerance:

```math
T_{\max} \approx \delta / v
```

For $`\delta = 1`$ cm and a hand moving an object at 0.2 m/s this is 50 ms, so shared workspaces need continuous tracking. For a cup in a closed cabinet, checking on arrival is enough. Practical rules:

- Store a timestamp and a confidence with every symbolic fact.
- Check the preconditions just before each action, and the effects just after it.
- Replan from the new state, and reuse the rest of the old plan if it is still valid. [Garrett et al.](https://arxiv.org/abs/1911.04577) (ICRA 2020) do this in belief space, where opening a drawer to look inside is itself a planned action.

### Settled and contested

It is settled that long tasks with tight geometry need reasoning about both levels, and that language models alone are unreliable feasibility checkers. It is contested whether the interface should stay explicit. End-to-end policies avoid it, at the cost of guarantees and easy goal changes. Use TAMP when geometry is tight and goals vary, a learned interface when objects are open-ended and tolerances loose, and a plain skill sequence when the order never changes.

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

Closed-loop performance follows the coupled dynamics
$`x_{t+1}=F(x_t,a_t,w_t)`$, $`o_t=G(x_t,v_t)`$, and
$`a_t=\pi_\theta(o_{0:t},g)`$. Perception, planning, and control cannot be
evaluated as independent blocks when their errors change the next observation.
For action chunks, the executed command is often
$`a_{t:t+h-1}`$ with $`h\leq H`$; choosing $`h`$ trades inference cost against
feedback and should be treated as an experimental variable.

For **Task and Motion Interface**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for task and motion interface, and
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
| MoveIt | 2012 | planning framework | Connects perception to collision-aware manipulation |
| SayCan | 2022 | language planning | Grounds language plans with skill affordances |
| Diffusion Policy | 2023 | visuomotor policy | Models multimodal action sequences |
| Mobile ALOHA | 2024 | mobile manipulation | Demonstrates whole-body imitation learning |
| RAFT | 2020 | optical flow | Iterative dense motion estimation |
| TAPIR | 2023 | tracking | Long-range point tracking through occlusion |
| CoTracker3 | 2024 | point tracking | Tracks visible and occluded points after pseudo-label training on real video |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| CALVIN | long-horizon manipulation | completed instruction chains | Stresses memory and sequencing |
| Habitat | embodied navigation | SPL, success | Scalable navigation evaluation |
| ManiSkill | simulated manipulation | task success | Standardized contact-rich tasks |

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

- [Integrated Task and Motion Planning, Annual Review of Control, Robotics, and Autonomous Systems 2021](https://arxiv.org/abs/2010.01083)
- [PDDLStream: Integrating Symbolic Planners and Blackbox Samplers via Optimistic Adaptive Planning, ICAPS 2020](https://arxiv.org/abs/1802.08705)
- [Long-Horizon Manipulation of Unknown Objects via Task and Motion Planning with Estimated Affordances, 2021](https://arxiv.org/abs/2108.04145)
- [Do As I Can, Not As I Say: Grounding Language in Robotic Affordances (SayCan), 2022](https://arxiv.org/abs/2204.01691)
- [VoxPoser: Composable 3D Value Maps for Robotic Manipulation with Language Models, 2023](https://arxiv.org/abs/2307.05973)
- [ReKep: Spatio-Temporal Reasoning of Relational Keypoint Constraints for Robotic Manipulation, 2024](https://arxiv.org/abs/2409.01652)
- [Online Replanning in Belief Space for Partially Observable Task and Motion Problems, ICRA 2020](https://arxiv.org/abs/1911.04577)
- [Differentiable GPU-Parallelized Task and Motion Planning (cuTAMP), RSS 2025](https://arxiv.org/abs/2411.11833)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
