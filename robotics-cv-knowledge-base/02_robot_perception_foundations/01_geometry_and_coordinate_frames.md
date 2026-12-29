# Geometry and Coordinate Frames

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** Reliable robot behavior depends on calibrated geometry, temporal estimation, uncertainty, fusion, and timing; semantic accuracy alone cannot guarantee a physically valid action. Geometry and Coordinate Frames must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Robot Perception Overview](00_robot_perception_overview.md), [Camera Models Calibration](02_camera_models_calibration.md), [Knowledge Base Index](../INDEX.md)

## Overview

A robot estimates latent state from partial, noisy, asynchronous observations. Coordinate frames connect camera measurements to bodies, end effectors, maps, and objects. Bayesian filtering, factor graphs, bundle adjustment, and learned estimators trade model bias against data-driven flexibility. Observability is action-dependent: a robot can move its camera, touch an object, or change illumination to resolve ambiguity. Production systems must also timestamp, synchronize, reject outliers, and expose confidence to planning.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Rigid transforms and what the notation means

A rigid transform is an element of SE(3), a rotation and a translation:

```math
T_{ab}=\begin{bmatrix}R_{ab} & p_{ab}\\ 0 & 1\end{bmatrix},\qquad
p_a=T_{ab}\,p_b,\qquad
T_{ab}^{-1}=T_{ba}=\begin{bmatrix}R_{ab}^{\top} & -R_{ab}^{\top}p_{ab}\\ 0 & 1\end{bmatrix}.
```

Read $`T_{ab}`$ as "maps coordinates written in frame b into frame a". It is also the pose of frame b seen from frame a. With this naming, composition is a check on the subscripts: $`T_{ac}=T_{ab}T_{bc}`$ is valid because the inner letters match. Encode the pair in variable names (`T_base_cam`) and most frame bugs become visible in code review. In ROS, `lookupTransform(target, source)` returns $`T_{\mathrm{target},\mathrm{source}}`$, and a message with a parent frame and a child frame holds $`T_{\mathrm{parent},\mathrm{child}}`$.

### ROS frame conventions

[REP 103](https://reps.openrobotics.org/rep-0103/) fixes SI units and right-handed frames with x forward, y left, z up for bodies. Camera frames with the `_optical` suffix use z forward, x right, y down. Mixing the two permutes the axes of the point cloud and is a very common first-day error.

[REP 105](https://reps.openrobotics.org/rep-0105/) defines the chain `map` → `odom` → `base_link`. The pose in `odom` is continuous but drifts without bound. The pose in `map` does not drift but can jump when localisation corrects itself. Local control and obstacle avoidance should therefore run in `odom`, and stored goals belong in `map`. The localisation node publishes the `map` to `odom` correction, because each frame may have only one parent.

### Rotation representations

| Representation | Numbers | Failure mode | Good use |
|---|---|---|---|
| Euler angles | 3 | Gimbal lock, 24 conventions, wrap at 180 degrees | Human display |
| Rotation vector | 3 | Ambiguous near 180 degrees | Small increments, filter error states |
| Unit quaternion | 4 | Double cover: q and -q are the same rotation | Storage, interpolation, messages |
| 6D (two columns) | 6 | Needs Gram-Schmidt | Network outputs |
| Matrix with SVD | 9 | Must be projected back to a rotation | Network outputs, averaging |

[Zhou et al. (CVPR 2019)](https://arxiv.org/abs/1812.07035) showed that every representation of 3D rotation with four or fewer real dimensions is discontinuous, and that continuous ones exist in five and six. A network regressing Euler angles must jump from 179 to -179 degrees for a tiny motion, and it averages the two into zero. The 6D recipe takes two raw vectors and orthonormalises them:

```math
b_1=\frac{a_1}{\lVert a_1\rVert},\quad
b_2=\frac{a_2-(b_1^{\top}a_2)b_1}{\lVert a_2-(b_1^{\top}a_2)b_1\rVert},\quad
b_3=b_1\times b_2.
```

[Geist et al. (ICML 2024)](https://arxiv.org/abs/2404.11735) survey the evidence. They recommend 9D with SVD or 6D with Gram-Schmidt when rotations are predicted, and accept quaternions restricted to a half-space when all target rotations are small. Discontinuity matters much less when a rotation is only an input.

Quaternions bring two extra traps. Component order differs: ROS messages use (x, y, z, w), while other libraries put w first. The multiplication convention also differs: [Sommer et al.](https://arxiv.org/abs/1801.07478) document the Hamilton and the flipped (JPL) products, and OpenVINS, for example, uses the JPL form. Compare rotations by geodesic angle, which handles the sign ambiguity:

```math
\theta(q_1,q_2)=2\arccos\left(\lvert q_1^{\top}q_2\rvert\right).
```

### Perturbations, velocities and the adjoint

Estimators and policies need small motions. Write them with the exponential map as $`T=\hat T\,\mathrm{Exp}(\xi)`$, with $`\xi=(\delta t,\delta\phi)`$ expressed in the body frame, or as $`T=\mathrm{Exp}(\xi)\hat T`$ in the reference frame. The two differ by the adjoint. Ordered as linear then angular,

```math
V_a=\mathrm{Ad}_{T_{ab}}V_b,\qquad
\mathrm{Ad}_{T_{ab}}=\begin{bmatrix}R_{ab} & [p_{ab}]_{\times}R_{ab}\\ 0 & R_{ab}\end{bmatrix}.
```

The same matrix moves covariances: $`\Sigma_a=\mathrm{Ad}\,\Sigma_b\,\mathrm{Ad}^{\top}`$. The off-diagonal block causes surprises. A mobile base turning in place at 1 rad/s, 10 m from the map origin, has a spatial twist with a 10 m/s linear part, because that part is the velocity of the point passing through the origin. Always state the frame a twist is expressed in and the point it refers to. Some textbooks order the twist as angular then linear, which permutes the blocks. [Solà et al.](https://arxiv.org/abs/1812.01537) give a compact reference with all Jacobians.

### How a hand-eye error becomes a grasp error

A wrist camera sees an object at $`p_c`$. The hand-eye estimate has a small error $`(\delta t,\delta\phi)`$ in the camera frame. To first order, the object lands at the wrong place by

```math
e\approx R_{bc}\left(\delta t+\delta\phi\times p_c\right).
```

Take a rotation error of 0.5 degrees, a translation error of 2 mm and an object 0.6 m away. The rotation contributes $`0.6\ \mathrm{m}\times 0.0087=5.2\ \mathrm{mm}`$. Together the error is 5.6 mm as a root sum of squares and 7.2 mm in the worst case. An 85 mm gripper closing on a 70 mm box has 7.5 mm of clearance per side, so nearly all the margin is gone before any perception error. Repeating the look from 0.2 m cuts the rotational part to 1.7 mm.

The error pattern identifies the cause:

- An offset that is constant in the gripper frame points to the hand-eye transform.
- An offset that is constant in the base frame points to a static camera's extrinsics.
- An offset along the viewing ray points to depth or focal length.

### Practical defaults

- Store quaternions, optimise with rotation vectors around a current estimate, and predict 6D or 9D from networks.
- Re-normalise after repeated multiplication, and average rotations by summing matrices and projecting with an SVD.
- Interpolate rotation with slerp and look up transforms at the image capture time, never at "latest".
- Unit-test one known point through the whole chain on the real robot: touch it with the tool tip and compare with the camera estimate.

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

The canonical formulation is Bayesian filtering:

```math
p(x_t\mid o_{1:t},a_{1:t-1}) \propto
p(o_t\mid x_t)\int p(x_t\mid x_{t-1},a_{t-1})
p(x_{t-1}\mid o_{1:t-1},a_{1:t-2})\,dx_{t-1}.
```

The state $`x_t`$ may contain camera pose, object pose, velocity, calibration,
contact, or map variables. A learned estimator changes the parameterization,
but it does not remove observability, synchronization, or uncertainty. The
important question is which latent variables are identifiable under the
available sensor trajectory and which require active motion or contact.

For **Geometry and Coordinate Frames**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for geometry and coordinate frames, and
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
| Kalman filter | 1960 | estimator | Canonical recursive uncertainty propagation |
| ORB-SLAM3 | 2021 | visual-inertial SLAM | Strong geometry baseline across sensor configurations |
| AprilTag 3 | 2019 | fiducial system | High-reliability calibration and pose reference |
| Factor graphs / GTSAM | 2012 | optimization | Unifies multi-sensor state estimation |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| EuRoC MAV | visual-inertial odometry | ATE, RPE | Tests aggressive motion and synchronization |
| TUM RGB-D | RGB-D SLAM | ATE, RPE | Provides indoor trajectories and ground truth |
| M2DGR | multi-modal localization | trajectory error | Stresses fusion across cameras, LiDAR, GNSS, and IMU |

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

- [A micro Lie theory for state estimation in robotics, 2018](https://arxiv.org/abs/1812.01537)
- [On the Continuity of Rotation Representations in Neural Networks, CVPR 2019](https://arxiv.org/abs/1812.07035)
- [Learning with 3D rotations, a hitchhiker's guide to SO(3), ICML 2024](https://arxiv.org/abs/2404.11735)
- [An Analysis of SVD for Deep Rotation Estimation, 2020](https://arxiv.org/abs/2006.14616)
- [Why and How to Avoid the Flipped Quaternion Multiplication, 2018](https://arxiv.org/abs/1801.07478)
- [REP 103: Standard Units of Measure and Coordinate Conventions](https://reps.openrobotics.org/rep-0103/)
- [REP 105: Coordinate Frames for Mobile Platforms](https://reps.openrobotics.org/rep-0105/)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
