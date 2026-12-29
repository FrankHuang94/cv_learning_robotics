# Closed Loop Robot Vision

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Perception becomes useful only when it closes the loop: selecting goals, constraining plans, detecting contact and progress, and triggering recovery. Closed Loop Robot Vision must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Planning with Visual Representations](06_planning_with_visual_representations.md), [Knowledge Base Index](../INDEX.md)

## Overview

Manipulation emphasizes pose, affordance, contact, and object-state change; navigation emphasizes localization, free space, semantics, and persistent memory. Long-horizon behavior needs both fast reactive feedback and slower task-level reasoning. Open-loop action chunks improve throughput but accumulate model error; fully reactive control can be myopic and computationally expensive. Practical systems mix learned visuomotor policies, geometric constraints, skill libraries, and explicit monitors.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Visual servoing: the reference case

Image-based visual servoing (IBVS) drives the error between observed and desired image features, $`e = s - s^\ast`$, to zero. For a camera moving with velocity $`v_c`$ (linear, then angular), a static point at normalized image position $`(x, y)`$ and depth $`Z`$ moves as $`\dot s = L\,v_c`$ with the interaction matrix

```math
L = \begin{bmatrix} -\frac{1}{Z} & 0 & \frac{x}{Z} & xy & -(1+x^2) & y \\ 0 & -\frac{1}{Z} & \frac{y}{Z} & 1+y^2 & -xy & -x \end{bmatrix}
```

Asking for exponential decay $`\dot e = -\lambda e`$ gives the control law

```math
v_c = -\lambda\,\hat L^{+}\,e
```

Three points are the minimum for six degrees of freedom, but they allow several solutions and singular cases, so four or more are used. Depth enters only the translational columns, and a rough estimate usually still converges. The [tutorial by Chaumette and Hutchinson](https://www.irisa.fr/lagadic/pdf/2006_ieee_ram_chaumette.pdf) (2006) is the standard reference.

| Variant | Strength | Weakness |
|---|---|---|
| Image-based (IBVS) | Tolerates calibration error; features stay in view more easily | Odd camera paths; for a large roll the camera backs away |
| Position-based (PBVS) | Direct 3D path; uses any 6D pose tracker | Inherits pose and calibration bias; target may leave the view |
| Learned policy | No hand-made features, handles clutter | No convergence proof; depends on training views |

### Delay limits the gain

With total delay $`\tau`$ from exposure to motion, the scalar loop is $`\dot x(t) = -\lambda\,x(t-\tau)`$. It is stable only if $`\lambda\tau < \pi/2`$, and it converges without oscillation only if $`\lambda\tau \le 1/e`$.

| Delay | Unstable above | No oscillation up to |
|---|---|---|
| 50 ms | 31 per second | 7.4 per second |
| 100 ms | 16 per second | 3.7 per second |
| 200 ms | 7.9 per second | 1.8 per second |

A 200 ms delay therefore forces a time constant above half a second. For a moving target the steady lag is about $`v/\lambda`$: at 10 cm/s and $`\lambda = 3`$ per second it is 33 mm unless target velocity is fed forward. Remedies, in order of value:

- timestamp images at exposure and use the arm pose of that instant;
- shorten the pipeline;
- predict the target to the moment of actuation;
- lower the gain.

A higher frame rate without lower delay helps little.

### High-rate loops and action chunks

Imitation policies often predict a chunk of actions and execute part of it without looking again.

| System | How often vision enters | Time without new vision |
|---|---|---|
| [GG-CNN](https://arxiv.org/abs/1804.05172) grasping | Up to 50 Hz, 19 ms per frame | About one frame |
| [Diffusion Policy](https://arxiv.org/abs/2303.04137) | Every 8 actions at 10 Hz | 0.8 s |
| [π0](https://arxiv.org/abs/2410.24164) | Every 25 of 50 predicted actions at 50 Hz | 0.5 s |
| [Reactive Diffusion Policy](https://arxiv.org/abs/2503.02881) | Vision 1 to 2 Hz, tactile above 20 Hz | 0.5 to 1 s, bridged by touch |

Chunks keep motion consistent and reduce compounding error. During 0.5 s of blind execution, an object moving at 10 cm/s travels 5 cm. Short chunks suit dynamic scenes, and long chunks suit static precise ones.

Inference time adds a second problem: the robot pauses, or the new chunk disagrees with the motion already under way. [Real-time chunking](https://arxiv.org/abs/2506.07339) (NeurIPS 2025) computes the next chunk while the current one runs and fixes the actions that will already have been executed. With 100 and 200 ms of added delay its task throughput did not degrade, while averaging overlapping chunks caused oscillations that triggered the robot's protective stop.

### Moving the camera to see better

Active perception chooses views that reduce uncertainty relevant to the task. In [Multi-View Picking](https://arxiv.org/abs/1809.08564) (ICRA 2019), a wrist camera picked its next view from the spread of predicted grasps and reached 80% success in clutter, 12% better than a single view. The gain has to be weighed against the extra seconds. Demonstrations rarely contain deliberate looking, so imitation policies seldom learn it.

### Reactive grasping

GG-CNN grasped household objects in 88% of trials although each object was moved by at least 10 cm during the approach, about the same as for static objects. With errors injected into the arm's motion, its worst case was 68% closed-loop and 38% open-loop. [QT-Opt](https://arxiv.org/abs/1806.10293) (2018) learned from 580,000 real attempts and reached 96% on unseen objects, including regrasping after a slip. The weak spot is the end of the approach. GG-CNN gets no valid depth within about 7 cm of the object, so it cannot correct errors there; touch or RGB must take over.

### Monitors and safety filters

A monitor detects that the policy is failing:

- **[FAIL-Detect](https://arxiv.org/abs/2503.08558)** (RSS 2025) learns from successful runs only and sets its thresholds with conformal prediction.
- **[SAFE](https://arxiv.org/abs/2506.09937)** (NeurIPS 2025) reads the internal features of a VLA and generalizes to tasks not seen in training.

A safety filter changes the command as little as needed to keep the state in a safe set $`h(x) \ge 0`$. The [control barrier function](https://arxiv.org/abs/1903.11199) form is

```math
u^\ast = \arg\min_u \; \tfrac{1}{2}\lVert u - u_{\text{policy}} \rVert^2 \quad \text{s.t.} \quad L_f h(x) + L_g h(x)\,u \ge -\alpha(h(x))
```

If $`h`$ is the distance to an obstacle and $`\alpha(h) = 2h`$, the closing speed at 10 cm is limited to 0.2 m/s. The guarantee is only as good as the measured $`h`$. Subtract the perception error bound and the distance covered during the delay; [measurement-robust barrier functions](https://arxiv.org/abs/2010.16001) formalize this. An obstacle that perception misses creates no constraint, so an independent, safety-rated stop must remain.

### Settled and contested

The delay limits, the value of timestamps and the need for a fast inner loop are settled. How long a chunk should be, and whether learned monitors are reliable enough to act on without a human, are contested.

**Default choice:** a vision update at 10 Hz or more with a measured end-to-end delay, chunks of 0.3 to 0.8 s with asynchronous inference, a force loop underneath, and a distance-based filter on every command. See [Real Time Constraints](../02_robot_perception_foundations/07_real_time_constraints.md).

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

For **Closed Loop Robot Vision**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for closed loop robot vision, and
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

- [Visual Servo Control, Part I: Basic Approaches, IEEE Robotics and Automation Magazine 2006](https://www.irisa.fr/lagadic/pdf/2006_ieee_ram_chaumette.pdf)
- [ViSP tutorial: Image-based visual servo](https://visp-doc.inria.fr/doxygen/visp-daily/tutorial-ibvs.html)
- [Closing the Loop for Robotic Grasping (GG-CNN), RSS 2018](https://arxiv.org/abs/1804.05172)
- [Real-Time Execution of Action Chunking Flow Policies, NeurIPS 2025](https://arxiv.org/abs/2506.07339)
- [Reactive Diffusion Policy: Slow-Fast Visual-Tactile Policy Learning for Contact-Rich Manipulation, RSS 2025](https://arxiv.org/abs/2503.02881)
- [Control Barrier Functions: Theory and Applications, 2019](https://arxiv.org/abs/1903.11199)
- [Can We Detect Failures Without Failure Data? (FAIL-Detect), RSS 2025](https://arxiv.org/abs/2503.08558)
- [Guaranteeing Safety of Learned Perception Modules via Measurement-Robust Control Barrier Functions, 2020](https://arxiv.org/abs/2010.16001)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
