# Camera Models Calibration

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** Reliable robot behavior depends on calibrated geometry, temporal estimation, uncertainty, fusion, and timing; semantic accuracy alone cannot guarantee a physically valid action. Camera Models Calibration must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Geometry and Coordinate Frames](01_geometry_and_coordinate_frames.md), [Depth Stereo RGB-D](03_depth_stereo_rgbd.md), [Knowledge Base Index](../INDEX.md)

## Overview

A robot estimates latent state from partial, noisy, asynchronous observations. Coordinate frames connect camera measurements to bodies, end effectors, maps, and objects. Bayesian filtering, factor graphs, bundle adjustment, and learned estimators trade model bias against data-driven flexibility. Observability is action-dependent: a robot can move its camera, touch an object, or change illumination to resolve ambiguity. Production systems must also timestamp, synchronize, reject outliers, and expose confidence to planning.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Projection model

A point $`(X,Y,Z)`$ in the camera frame is normalised, distorted and scaled:

```math
x=\frac{X}{Z},\quad y=\frac{Y}{Z},\qquad u=f_x x_d+c_x,\quad v=f_y y_d+c_y.
```

The radial-tangential (Brown-Conrady) model used by OpenCV and ROS for normal lenses is, with $`r^2=x^2+y^2`$,

```math
\begin{aligned}
x_d&=x(1+k_1r^2+k_2r^4+k_3r^6)+2p_1xy+p_2(r^2+2x^2),\\
y_d&=y(1+k_1r^2+k_2r^4+k_3r^6)+p_1(r^2+2y^2)+2p_2xy.
\end{aligned}
```

Wide lenses need another model, because $`X/Z`$ diverges at 90 degrees from the optical axis. The Kannala-Brandt fisheye model, which OpenCV implements in its fisheye module, works on the incidence angle $`\theta`$:

```math
\theta_d=\theta\left(1+k_1\theta^2+k_2\theta^4+k_3\theta^6+k_4\theta^8\right).
```

As a rule of thumb, use radial-tangential up to roughly 100 degrees field of view and a fisheye model above that. The [Double Sphere paper](https://arxiv.org/abs/1807.08957) compares fisheye models and offers one with a closed-form inverse. Never pass fisheye coefficients to a radial-tangential undistortion function; the code runs and the result is wrong near the borders.

### Intrinsic calibration practice

[Zhang's method](https://www.microsoft.com/en-us/research/publication/a-flexible-new-technique-for-camera-calibration/) (2000) uses several views of a plane: a closed-form start, then nonlinear least squares. Quality depends on the data:

- Use a flat, stiff board. Paper on foam bends, and the solver absorbs the bend into the lens parameters.
- Fill the frame, including the corners. Distortion is unconstrained where no corners were observed.
- Tilt the board. Frontal views cannot separate focal length from distance.
- Lock focus, zoom and image stabilisation. Calibrate at the resolution and focus used in operation.
- Collect 20 to 50 sharp views. The OpenCV tutorial suggests at least 10; the [mrcal guide](https://mrcal.secretsauce.net/how-to-calibrate.html) explains why tilted close-ups are the most informative.

### What reprojection error tells you

A low root-mean-square reprojection error says the model fits the corners it was given. It does not say the parameters are right. The number falls when difficult images are removed or when more distortion terms are added. The [mrcal documentation](https://mrcal.secretsauce.net/uncertainty.html) makes this point and proposes propagating corner noise into projection uncertainty. A useful routine has three steps:

1. Evaluate on held-out images.
2. Plot residual vectors over the image and look for systematic patterns, which indicate a wrong model.
3. Calibrate twice on separate data and compare where the two results project the same rays.

Model choice is still debated. [Schöps et al. (CVPR 2020)](https://arxiv.org/abs/1912.02908) fitted generic models with thousands of parameters and found that common parametric models leave biases of up to about 0.2 px. For a RealSense D435 at about 2 m this produced depth errors of around half a centimetre, above 1 cm in places. Most robots still use parametric models because every library supports them.

### Hand-eye calibration

An **eye-in-hand** camera moves with the gripper, and the unknown is $`X=T_{gc}`$. An **eye-to-hand** camera is fixed in the cell and sees a target on the gripper, and the unknown is $`X=T_{bc}`$. In the first case the target is fixed in the base frame, so for two robot poses i and j

```math
T_{bg,i}\,X\,T_{ct,i}=T_{bg,j}\,X\,T_{ct,j}
\;\Rightarrow\;
\underbrace{T_{bg,j}^{-1}T_{bg,i}}_{A}X=X\underbrace{T_{ct,j}T_{ct,i}^{-1}}_{B}.
```

The eye-to-hand case has the same form after inverting the robot poses. At least two motions with non-parallel rotation axes are required. In practice, 15 to 30 poses with rotations of 30 degrees or more about different axes work well, while pure translations give no information about rotation. OpenCV ships five solvers, including Tsai-Lenz, Park-Martin and Daniilidis. Use one as a starting point, then refine all poses jointly on pixel error. The variant $`AX=ZB`$ also solves for the target or base pose, as in [Tabb and Ahmad](https://arxiv.org/abs/1907.12425).

Markerless methods use the robot itself as the target. [DREAM](https://arxiv.org/abs/1911.09231) detects arm keypoints and solves a perspective-n-point problem. [EasyHeC](https://arxiv.org/abs/2305.01191) aligns a rendered arm to the image; in its simulated tests, error fell from 0.32 degrees and 0.5 cm with one view to 0.08 degrees and 0.2 cm with five.

Validate in millimetres: compute the target position in the base frame from held-out poses and report the spread, or touch a marked point with the tool.

### Camera-IMU, time offset and rolling shutter

[Kalibr](https://github.com/ethz-asl/kalibr/wiki/camera-imu-calibration) estimates camera-IMU extrinsics and the time shift from one recording. Its guide reports good results with 20 Hz images and 200 Hz IMU data, short exposures and motion that excites all rotation and translation axes.

Time offset is an extrinsic parameter in disguise. At 60 degrees per second, a 5 ms offset is 0.3 degrees, or 3.1 px at a 600 px focal length. [Qin and Shen (IROS 2018)](https://arxiv.org/abs/1808.00692) estimate the offset online. On one EuRoC sequence they found that an uncorrected VINS-Mono tolerated only about 6 ms.

Rolling-shutter cameras expose rows one after another. With a 20 ms readout at the same rate, the top and bottom rows differ by 1.2 degrees, or 12.6 px. Either model it with a row time $`t(v)=t_0+v\,t_{\mathrm{row}}`$, or buy global shutter for fast wrist and drone cameras.

### Monitoring drift

Calibration changes with temperature, collisions and remounting. Cheap checks catch it:

- View a fiducial fixed to the base at the start of each shift and alarm when its pose moves by more than a set threshold. About 2 mm is a reasonable starting point; derive the real value from the task tolerance.
- Track the vertical disparity of stereo matches after rectification; its median should stay near zero.
- Fit a plane to a textured flat wall. [RealSense guidance](https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance/) suggests recalibrating when the plane-fit error exceeds about 0.2 px.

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

For **Camera Models Calibration**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for camera models calibration, and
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

**Calibration as a learned input**

Feed-forward geometry models now estimate intrinsics and poses jointly with depth, and accept known calibration when it is available:

- VGGT (CVPR 2025 Best Paper);
- MapAnything (3DV 2026), which accepts optional intrinsics, poses or depth;
- Depth Anything 3 (November 2025), which predicts depth, pose and intrinsics from any number of views.

Calibration is therefore becoming a soft input rather than a hard prerequisite.

**Camera geometry as a policy input**

On the policy side, ICRA 2026's Best Paper on Robot Learning, "Do You Know Where Your Camera Is? View-Invariant Policy Learning with Camera Conditioning", conditions imitation policies on camera extrinsics. Explicit camera geometry improves viewpoint robustness of learned policies.

**Implication**

Calibration quality has become a variable to report and perturb, not a setup step to omit.

**Sources:** [VGGT](https://arxiv.org/abs/2503.11651) · [MapAnything](https://arxiv.org/abs/2509.13414) · [Depth Anything 3](https://arxiv.org/abs/2511.10647) · [Do You Know Where Your Camera Is?](https://arxiv.org/abs/2510.02268) · [Know Your Camera project page (ICRA 2026 award)](https://ripl.github.io/know_your_camera/)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Kalman filter | 1960 | estimator | Canonical recursive uncertainty propagation |
| ORB-SLAM3 | 2021 | visual-inertial SLAM | Strong geometry baseline across sensor configurations |
| AprilTag 3 | 2019 | fiducial system | High-reliability calibration and pose reference |
| Factor graphs / GTSAM | 2012 | optimization | Unifies multi-sensor state estimation |
| Zhang calibration | 2000 | calibration | Standard planar-target camera calibration |
| Kalibr | 2013 | toolkit | Camera-IMU and multi-camera calibration |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| EuRoC MAV | visual-inertial odometry | ATE, RPE | Tests aggressive motion and synchronization |
| TUM RGB-D | RGB-D SLAM | ATE, RPE | Provides indoor trajectories and ground truth |
| M2DGR | multi-modal localization | trajectory error | Stresses fusion across cameras, LiDAR, GNSS, and IMU |
| TUM VI | visual-inertial calibration and odometry | ATE | Difficult fisheye and inertial sequences |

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

- [A Flexible New Technique for Camera Calibration, IEEE TPAMI 2000](https://www.microsoft.com/en-us/research/publication/a-flexible-new-technique-for-camera-calibration/)
- [Why Having 10,000 Parameters in Your Camera Model is Better Than Twelve, CVPR 2020](https://arxiv.org/abs/1912.02908)
- [The Double Sphere Camera Model, 2018](https://arxiv.org/abs/1807.08957)
- [mrcal: how to run a calibration](https://mrcal.secretsauce.net/how-to-calibrate.html)
- [Kalibr: camera-IMU calibration guide](https://github.com/ethz-asl/kalibr/wiki/camera-imu-calibration)
- [OpenCV calib3d reference (camera models and hand-eye solvers)](https://github.com/opencv/opencv/blob/4.x/modules/calib3d/include/opencv2/calib3d.hpp)
- [EasyHeC: markerless hand-eye calibration, IEEE RA-L 2023](https://arxiv.org/abs/2305.01191)
- [Online Temporal Calibration for Monocular Visual-Inertial Systems, IROS 2018](https://arxiv.org/abs/1808.00692)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
