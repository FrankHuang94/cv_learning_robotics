# State Estimation and Uncertainty

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** Reliable robot behavior depends on calibrated geometry, temporal estimation, uncertainty, fusion, and timing; semantic accuracy alone cannot guarantee a physically valid action. State Estimation and Uncertainty must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Motion and Temporal Perception](04_motion_and_temporal_perception.md), [Sensor Fusion](06_sensor_fusion.md), [Knowledge Base Index](../INDEX.md)

## Overview

A robot estimates latent state from partial, noisy, asynchronous observations. Coordinate frames connect camera measurements to bodies, end effectors, maps, and objects. Bayesian filtering, factor graphs, bundle adjustment, and learned estimators trade model bias against data-driven flexibility. Observability is action-dependent: a robot can move its camera, touch an object, or change illumination to resolve ambiguity. Production systems must also timestamp, synchronize, reject outliers, and expose confidence to planning.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### From the Bayes recursion to algorithms

The formal problem section of this note gives the Bayes filter: predict with a motion model, then correct with a measurement. Practical estimators differ in how they represent the belief.

| Estimator | Belief | Strength | Weak point |
|---|---|---|---|
| Kalman filter (KF) | Gaussian, linear models | Optimal and cheap | Real sensors are nonlinear |
| Extended KF (EKF) | Gaussian, linearised once | Fast, standard on flight controllers | Linearisation error, overconfidence |
| Unscented KF (UKF) | Gaussian, sigma points | No Jacobians, better for strong curvature | Costlier, still unimodal |
| Particle filter | Weighted samples | Multimodal, handles global localisation | Samples grow exponentially with dimension |
| Factor graph smoother | Gaussian around an optimum over many states | Relinearises, natural for loop closure | More compute and memory |

The EKF update shows the quantities reused below. With innovation $`\nu`$ and innovation covariance $`S`$,

```math
\nu=z-h(\hat x^-),\quad S=HP^-H^{\top}+R,\quad K=P^-H^{\top}S^{-1},\quad \hat x=\hat x^-+K\nu,\quad P=(I-KH)P^-.
```

For pose, keep the mean on SE(3) and the covariance on a small error vector (the error-state filter, derived in [Solà](https://arxiv.org/abs/1711.02508)). Adding increments to a quaternion component by component breaks the unit norm and the covariance.

### Factor graphs and preintegration

A factor graph states the maximum a posteriori problem as a sum of local terms:

```math
X^{*}=\arg\min_X\sum_i\left\lVert h_i(X_i)-z_i\right\rVert^2_{\Sigma_i}.
```

Each camera match, IMU segment, wheel reading or loop closure is one factor touching a few variables, so the problem is sparse. Incremental solvers update only the affected part. [Dellaert and Kaess](https://www.cs.cmu.edu/~kaess/pub/Dellaert17fnt.pdf) is the standard introduction. Filters fold the past into one Gaussian; smoothers keep recent states and can correct old linearisation points. That is the main argument for optimisation-based visual-inertial systems, at the price of more compute.

An IMU at 200 Hz or more would add too many states. **Preintegration** ([Forster et al.](https://arxiv.org/abs/1512.02363)) summarises all readings between keyframes i and j into one relative constraint that is independent of the global state:

```math
\Delta R_{ij}=\prod_{k=i}^{j-1}\mathrm{Exp}\left((\tilde\omega_k-b_g)\Delta t\right),\qquad
\Delta v_{ij}=\sum_{k=i}^{j-1}\Delta R_{ik}(\tilde a_k-b_a)\Delta t.
```

A position term follows the same pattern. When the bias estimate changes, a first-order correction updates the summary without repeating the integration.

### Observability

Some states cannot be recovered from the available measurements, whatever the algorithm:

- Visual-inertial odometry cannot observe global position and yaw: four directions. Roll and pitch are observable from gravity. VINS-Mono therefore optimises its pose graph in four degrees of freedom.
- With one camera and an IMU, metric scale needs acceleration. At constant velocity, scale is poorly constrained.
- Camera-IMU extrinsics need rotation about more than one axis.
- An accelerometer bias of 0.05 m/s² integrates to 2.5 cm of position error in 1 s and 2.5 m in 10 s, if nothing corrects it.

A naive EKF linearises at changing estimates and gains false information along unobservable directions, so its yaw covariance shrinks when it should not. [First-estimate Jacobians](https://docs.openvins.com/fej.html) and [invariant filters](https://arxiv.org/abs/1410.1465) are the standard remedies.

### Testing whether the covariance is honest

A filter is consistent when its errors match its reported covariance. Two statistics test this:

```math
\epsilon_{\mathrm{NEES}}=e^{\top}P^{-1}e,\qquad \epsilon_{\mathrm{NIS}}=\nu^{\top}S^{-1}\nu.
```

The normalised estimation error squared (NEES) needs ground truth; its mean should equal the state dimension. The normalised innovation squared (NIS) needs only the measurements and can run on the deployed robot; its mean should equal the measurement dimension. For 6-DoF pose averaged over 50 independent runs, the 95% interval is 5.1 to 7.0. A value of 20 means errors are about 1.8 times larger than claimed. Low values mean the filter is too cautious. Typical causes of high NEES are correlated measurements treated as independent, unmodelled time offset, and process noise tuned for a smooth plot.

### Uncertainty from neural networks

**Aleatoric** uncertainty comes from the data (blur, occlusion) and stays with more training. **Epistemic** uncertainty comes from missing training data and shrinks with it. [Kendall and Gal](https://arxiv.org/abs/1703.04977) learn the first by predicting a variance $`\sigma^2=e^{s}`$ under the loss

```math
L=\tfrac12 e^{-s}\lVert y-\hat y\rVert^2+\tfrac12 s.
```

That variance says nothing reliable about unfamiliar inputs. [Deep ensembles](https://arxiv.org/abs/1612.01474) address this through disagreement between independently trained models. [Ovadia et al.](https://arxiv.org/abs/1906.02530) compared methods under dataset shift: calibration tuned on clean data degraded, ensembles held up best, and about five members were enough. Five forward passes are often too expensive on a robot, so common compromises are a shared backbone with several heads or a distance in feature space.

A network variance that enters a filter as $`R`$ must be checked with NIS like any other sensor.

### Conformal prediction and its assumption

Split conformal prediction wraps any model. Compute an error score $`s_i`$ on $`n`$ held-out examples and take the quantile

```math
\hat q=s_{(k)},\quad k=\lceil(n+1)(1-\alpha)\rceil,\qquad
P\left(s_{\mathrm{new}}\le\hat q\right)\ge 1-\alpha.
```

Here $`s_{(k)}`$ is the k-th smallest score. No distributional form is needed. The [tutorial by Angelopoulos and Bates](https://arxiv.org/abs/2107.07511) covers variants. The limits matter for robots:

- The guarantee is an average over situations. The method can be right 95% of the time overall and fail on every glass object.
- It needs **exchangeable** data. Frames from one trajectory are correlated, so 10,000 frames from 20 episodes may carry little more information than 20 samples.
- In closed loop, acting on the prediction changes which states are visited next, so calibration data from another policy no longer matches.

Partial remedies exist. Calibrate with one score per episode, for instance the maximum error over the horizon, as in the spirit of [Lindemann et al.](https://arxiv.org/abs/2210.10254). [Adaptive conformal inference](https://arxiv.org/abs/2106.00170) adjusts the level online, $`\alpha_{t+1}=\alpha_t+\gamma(\alpha-\mathrm{err}_t)`$, and secures the long-run error frequency under arbitrary shift, with no promise for a given moment. Recalibrate whenever the policy, camera or site changes.

### Defaults

Use an error-state EKF or a small sliding-window smoother for ego motion, gate every update by NIS, and log NIS in production. Report calibration for every learned uncertainty on data from the robot's own closed-loop runs.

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

For **State Estimation and Uncertainty**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for state estimation and uncertainty, and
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
| Deep Ensembles | 2017 | uncertainty | Practical epistemic uncertainty baseline |
| Conformal prediction | 2005 | calibration | Finite-sample coverage framework |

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

- [State Estimation for Robotics (Barfoot), 2nd edition draft PDF](https://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser24.pdf)
- [Factor Graphs for Robot Perception, 2017](https://www.cs.cmu.edu/~kaess/pub/Dellaert17fnt.pdf)
- [On-Manifold Preintegration for Real-Time Visual-Inertial Odometry, IEEE T-RO 2016](https://arxiv.org/abs/1512.02363)
- [OpenVINS evaluation metrics (ATE, RPE, NEES)](https://docs.openvins.com/eval-metrics.html)
- [What Uncertainties Do We Need in Bayesian Deep Learning?, NIPS 2017](https://arxiv.org/abs/1703.04977)
- [Can You Trust Your Model's Uncertainty?, NeurIPS 2019](https://arxiv.org/abs/1906.02530)
- [A Gentle Introduction to Conformal Prediction, 2021](https://arxiv.org/abs/2107.07511)
- [Conformal prediction beyond exchangeability, 2022](https://arxiv.org/abs/2202.13415)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
