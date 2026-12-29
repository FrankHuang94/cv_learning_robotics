# Classical Robot Vision

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** The history matters because today's foundation policies inherit unresolved assumptions from calibration, stereo, SLAM, recognition, and behavior cloning.  
> **Related Sections:** [Timeline Overview](00_timeline_overview.md), [Learning Based Robot Vision](02_learning_based_robot_vision.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot vision evolved through overlapping regimes rather than clean replacement: engineered geometry and control; probabilistic state estimation; RGB-D reconstruction; deep discriminative perception; self-supervised representation learning; and multimodal policies. Classical methods remain inside modern systems as coordinate transforms, optimization, tracking, collision checks, and safety monitors. The decisive shift is from estimating a static world for a downstream planner toward learning representations jointly with language and action.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Scope

Classical robot vision covers roughly 1963 to 2000: explicit geometric models, hand-designed features and a designed controller. It produced the calibration and servoing theory that current robots still run. Mapping and SLAM are covered in [SfM SLAM and Visual Odometry](../04_3d_and_spatial_understanding/02_sfm_slam_and_visual_odometry.md).

### From block worlds to conveyor belts

Early laboratory systems assumed polyhedra, clean backgrounds and controlled light. Roberts (1963) recovered three-dimensional solids from images. Shakey (1966 to 1972) moved among large blocks in prepared rooms. Freddy II (1973 to 1976) located wooden parts with a video camera and assembled toy cars and boats. The cost of leaving the prepared room was visible in the Stanford Cart: Moravec's 1980 thesis reports about one meter every 10 to 15 minutes and roughly five hours for a 20-meter indoor course. Outdoors it hit an obstacle, and the thesis blames harsh light and shadows that moved between stops.

Industry took the opposite route and engineered the scene. CONSIGHT-I (1979) picked parts from conveyors by controlling the lighting. Horn and Ikeuchi (1984) described picking randomly oriented parts from a bin. The lesson that lasted is practical: an hour spent on lighting and fixtures often buys more reliability than a better algorithm.

### Visual servoing

Visual servoing closes the loop on image measurements. Hill and Park introduced the term in 1979 to separate it from systems that alternated between taking a picture and moving. Let $`\mathbf s`$ be a feature vector, $`\mathbf s^{*}`$ its goal and $`\mathbf v_c`$ the camera's six-dimensional velocity. For a static target,

```math
\mathbf e=\mathbf s-\mathbf s^{*},\qquad \dot{\mathbf s}=L_s\,\mathbf v_c,\qquad \mathbf v_c=-\lambda\,\widehat{L_s}^{+}\,\mathbf e .
```

$`L_s`$ is the interaction matrix, also called the image Jacobian, and $`\widehat{L_s}^{+}`$ is the pseudoinverse of its estimate. For a point at normalized image coordinates $`(x,y)`$ and depth $`Z`$,

```math
L_{x}=\begin{bmatrix}-\frac{1}{Z}&0&\frac{x}{Z}&xy&-(1+x^{2})&y\\0&-\frac{1}{Z}&\frac{y}{Z}&1+y^{2}&-xy&-x\end{bmatrix}.
```

Three facts follow from this matrix.

- Depth appears only in the translation columns. A depth estimate with the wrong scale changes speed and path, and the loop still converges if the error is moderate.
- Each point gives two rows, so six degrees of freedom need at least three points. Three points have singular configurations and four distinct camera poses with zero error, so use four or more.
- With more than six feature rows the pseudoinverse has a null space. Image-based control is then only locally stable and can stop in a local minimum.

The two archetypes differ in the choice of $`\mathbf s`$.

| | Image-based (IBVS) | Position-based (PBVS) |
|---|---|---|
| Feature | Pixel coordinates of points or lines | Camera pose relative to the object |
| Needs | Rough depth and intrinsics | Calibrated camera and an object model |
| Behavior | Near-straight image paths; camera path can be odd | Direct 3D path; features may leave the view |
| Typical failure | Large rotation about the optical axis makes the camera retreat | Pose error becomes final positioning error |
| Stability | Local | Global, if the estimated pose is exact |

Weiss, Sanderson and Neuman published image-based schemes from 1985, Espiau, Chaumette and Rives gave the interaction matrix its general form in 1992, and Hutchinson, Hager and Corke wrote the standard tutorial in 1996. Hybrid 2-1/2D servoing (Malis and colleagues, 1999) controls part of the motion in the image and the rest in 3D to avoid both failures. If you teach the goal by showing it, IBVS cancels constant calibration errors, which is why it remains the default for the last centimeters of an insertion or docking motion.

### Calibration as enabling technology

PBVS and every open-loop "see, plan, move" system rest on two calibrations. Tsai (1987) calibrated off-the-shelf cameras for metrology, and Zhang (2000) reduced the requirement to a few views of a plane. Tsai and Lenz (1989) solved the hand-eye problem: for robot motions $`A_i`$ and matching camera motions $`B_i`$, find the fixed transform $`X`$ with

```math
A_iX=XB_i .
```

At least two motions with non-parallel rotation axes are required. In practice, 15 to 30 poses with large, varied rotations are a sensible starting point. An orientation error of 0.5 degrees in $`X`$ shifts a target one meter away by about 9 mm, so rotation error usually dominates.

### What failed

- **Bottom-up reconstruction.** The plan of segmenting edges, recovering surfaces and then recognizing objects broke on texture, shadow and clutter. Errors made early could not be undone later.
- **Correspondence.** Servoing assumed that each feature was found and identified in every frame. Laboratory work used dots and markers to guarantee this.
- **Model dependence.** PBVS needed a geometric model for each object, which ruled out unstructured homes.
- **Open-loop use of vision.** One look followed by a blind motion transfers every calibration and actuation error to the gripper. Brooks's "Intelligence without representation" (1991) and Bajcsy's "Active perception" (1988) both attacked passive, one-shot perception.

### What survives

Current learned systems keep more of this than they advertise. Checkerboard or marker-board calibration precedes almost every depth-based pipeline. Marker tracking still provides ground truth. Eye-in-hand cameras on learned policies recover the main benefit of IBVS, since error shrinks in the image as the gripper approaches. Policies that output end-effector velocity from a wrist image are visual servo controllers whose features and gain matrix are learned. Two questions from this era remain useful for auditing them: which image error does the policy drive to zero, and what happens when that feature leaves the view?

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

The history can be organized as successive factorizations of the same latent
state-estimation problem. Geometric systems specify an observation model
$`p(o_t\mid x_t)`$ and transition model $`p(x_t\mid x_{t-1},a_{t-1})`$;
discriminative systems estimate task variables directly; foundation models
learn broad priors before robot adaptation. These are not mutually exclusive.
Modern systems still solve coordinate transforms, correspondence, filtering,
and constrained optimization even when those operations are embedded in a
neural network.

For **Classical Robot Vision**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for classical robot vision, and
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
| Shakey | 1969 | mobile robot | Linked perception, symbolic planning, and action |
| SIFT | 1999 | feature method | Enabled robust correspondence and localization |
| KinectFusion | 2011 | RGB-D mapping | Made dense online reconstruction practical |
| AlexNet | 2012 | deep vision | Accelerated learned perception |
| RT-1 | 2022 | robot transformer | Demonstrated broad multi-task policy scaling |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| KITTI | autonomous driving perception | relative pose error, AP | Standardized real mobile perception |
| NYU Depth V2 | indoor RGB-D | depth error, mIoU | Supported indoor geometry and semantics |
| ImageNet | visual pretraining | top-1 | Supplied transferable visual features, though not embodied supervision |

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

- [Chaumette and Hutchinson, Visual Servo Control Part I: Basic Approaches, IEEE Robotics and Automation Magazine 2006](https://rainbow-doc.irisa.fr/pdf/2006_ieee_ram_chaumette.pdf)
- [Hutchinson, Hager and Corke, A Tutorial on Visual Servo Control, IEEE Transactions on Robotics and Automation 1996](https://faculty.cc.gatech.edu/~seth/ResPages/pdfs/HutHagCor96.pdf)
- [Zhang, A Flexible New Technique for Camera Calibration, IEEE TPAMI 2000](https://www.microsoft.com/en-us/research/publication/a-flexible-new-technique-for-camera-calibration/)
- [Moravec, Obstacle Avoidance and Navigation in the Real World by a Seeing Robot Rover, Stanford 1980](https://frc.ri.cmu.edu/~hpm/project.archive/robot.papers/1975.cart/1980.html.thesis/)
- [Lowe, Object Recognition from Local Scale-Invariant Features, ICCV 1999](https://www.cs.ubc.ca/~lowe/papers/iccv99.pdf)
- [Roberts, Machine Perception of Three-Dimensional Solids, MIT PhD thesis 1963](https://dspace.mit.edu/handle/1721.1/11589)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
