# Timeline Overview

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** The history matters because today's foundation policies inherit unresolved assumptions from calibration, stereo, SLAM, recognition, and behavior cloning.  
> **Related Sections:** [Classical Robot Vision](01_classical_robot_vision.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot vision evolved through overlapping regimes rather than clean replacement: engineered geometry and control; probabilistic state estimation; RGB-D reconstruction; deep discriminative perception; self-supervised representation learning; and multimodal policies. Classical methods remain inside modern systems as coordinate transforms, optimization, tracking, collision checks, and safety monitors. The decisive shift is from estimating a static world for a downstream planner toward learning representations jointly with language and action.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Dated timeline, 1961 to 2026

Dates are the year a system ran, a paper appeared at its venue, or a preprint was posted. Where several events share a year, months are given.

| Year | Milestone | Why it changed robot vision |
|---|---|---|
| 1961 | Unimate starts work at a General Motors plant in Ewing Township, New Jersey | Arms replaying taught positions made money with no camera, so vision had to compete with fixtures |
| 1963 | Lawrence Roberts's MIT thesis, "Machine perception of three-dimensional solids" | Treated an image as a projection of 3D models that software could fit |
| 1966 | MIT AI Memo 100, "The Summer Vision Project" | Planned a significant part of a visual system for one summer; the problem took decades |
| 1966-1972 | Shakey at SRI | Joined a TV camera, a symbolic planner and a mobile base in one loop |
| 1973-1976 | Freddy II at Edinburgh | Used a video camera to locate wooden parts and assemble toy cars and boats |
| 1979 | CONSIGHT-I at General Motors | Vision-controlled transfer of parts from a moving conveyor |
| 1980 | Hans Moravec's Stanford Cart thesis | Visual obstacle avoidance at about one meter every 10 to 15 minutes |
| 1981 | RANSAC (Fischler and Bolles) and Lucas-Kanade registration | Robust fitting and gradient tracking, still inside most visual odometry |
| 1985 | Occupancy grids from sonar (Moravec and Elfes) | A map that stores belief per cell and fuses noisy ranges |
| 1986-1987 | VaMoRs drives itself, up to 96 km/h by 1987 | Dickmanns showed that a motion model plus prediction makes road vision real-time |
| 1987 | Tsai camera calibration; Weiss, Sanderson and Neuman on visual feedback control | Off-the-shelf cameras became metric; vision entered the servo loop |
| 1988 | ALVINN (Pomerleau, NIPS) | A small neural network maps road images to steering |
| 1989 | Tsai-Lenz hand-eye calibration | A closed procedure for the camera-to-gripper transform |
| 1992 | Espiau, Chaumette and Rives on visual servoing; Besl and McKay publish ICP | Image error became a control law; 3D shapes could be registered automatically |
| 1995 | No Hands Across America | CMU's Navlab 5 steers 2797 of 2849 miles by video |
| 1999 | SIFT (Lowe, ICCV) | Features that match across scale and viewpoint |
| 2000 | Zhang's planar calibration | Anyone with a printed checkerboard can calibrate |
| 2003 | Davison's single-camera SLAM (ICCV) | Real-time localization and mapping from one moving camera |
| 2004 | Spirit and Opportunity land on Mars | Stereo visual odometry becomes flight software |
| 2005 | Stanley wins the DARPA Grand Challenge (October 8) | Laser labels train a road-appearance model online |
| 2006 | Saxena and colleagues, grasping novel objects (NIPS) | Learned grasp points, trained on synthetic images, work on real objects |
| 2007 | PTAM; Boss wins the DARPA Urban Challenge | Parallel tracking and bundle adjustment; perception in traffic |
| 2008 | FAB-MAP | Place recognition with an explicit probability of "new place" |
| 2010 | ROS 1.0 (January); Kinect (November 4) | Shared software and a consumer depth camera |
| 2011 | Point Cloud Library; KinectFusion; LINEMOD | Dense depth gets a toolbox, real-time mapping and template pose estimation |
| 2012 | AlexNet; KITTI | Learned features win recognition; driving gets a benchmark |
| 2013 | Lenz, Lee and Saxena on deep grasp detection (January); R-CNN (November) | Deep features reach grasping and object detection |
| 2015 | First Amazon Picking Challenge; end-to-end visuomotor policies; ORB-SLAM | Field test of perception; pixels to torques; complete feature SLAM |
| 2016 | Google trains grasping on more than 800,000 attempts | Robots label their own data at scale |
| 2017 | Domain randomization; Dex-Net 2.0; PointNet | Synthetic training transfers; networks read point sets directly |
| 2018 | QT-Opt; OpenAI's in-hand manipulation | Large-scale vision-based reinforcement learning on hardware |
| 2020 | NeRF | Scenes as differentiable radiance fields |
| 2021 | CLIP (February); Isaac Gym (August); CLIPort (September) | Language-aligned features, GPU simulation, and CLIP features inside a manipulation policy |
| 2022 | SayCan (April); RT-1 (December) | Language-model planning; one transformer for over 700 instructions |
| 2023 | Diffusion Policy, ACT with ALOHA, Segment Anything, RT-2, 3D Gaussian Splatting, Open X-Embodiment | Generative action heads, cheap bimanual data, the first model named a VLA, pooled robot data |
| 2024 | UMI, DROID, OpenVLA (June), π0 (October) | Open weights and data; flow matching on a vision-language backbone |
| 2025 | Gemini Robotics, GR00T N1, π0.5, π\*0.6 | Heterogeneous co-training, then reinforcement learning after deployment |
| February 2026 | DreamZero, a "world action model" | Video prediction competes with language models as the pretrained backbone |
| August 19, 2026 | Unitree lists in Shanghai at CNY 341.7 billion | A public market prices humanoids; by September 9 the shares were 39% below the first close |
| October 2026 | RoboJEPA | Reports scaling laws for a latent world model across 12 embodiments |

### Five inflection points

**1981 to 2000: images become measurements.** RANSAC tolerated bad matches, Tsai and Zhang made calibration routine, and SIFT supplied matches. After this, a robot could state a camera pose with an error bar.

**2003 to 2007: estimation becomes real-time.** Davison filtered camera and map together. PTAM split tracking from mapping and ran batch optimization on keyframes, which handled thousands of points. That split is still the standard SLAM architecture.

**2010 to 2011: depth becomes cheap.** Kinect sold eight million units in its first 60 days. Within a year it had a library and a dense real-time mapper, and tabletop manipulation moved from color images to point clouds.

**2012 to 2018: features are learned, then behavior.** ImageNet pretraining replaced hand-built descriptors. Robots then ran for months to label grasps, which showed that supervision was the scarce input.

**2021 to 2024: semantics arrive pretrained.** CLIP and vision-language models brought object and instruction knowledge that no robot dataset contained. Diffusion and flow heads turned those features into smooth, multimodal action sequences.

### How to read the table

Lags are long and irregular. RANSAC and gradient tracking date from 1981, and real-time mapping from one camera arrived between 2003 and 2007. ALVINN mapped images to steering 27 years before end-to-end visuomotor policies ran on real arms. In both cases the missing ingredients were compute and data. When judging a 2026 method, ask which input has recently become cheap, because that has predicted past transitions better than novelty of the idea. This reading is an interpretation, and it suffers from survivorship: the table omits ideas whose enabling input never came.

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

For **Timeline Overview**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for timeline overview, and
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

- [Roberts, Machine Perception of Three-Dimensional Solids, MIT PhD thesis 1963](https://dspace.mit.edu/handle/1721.1/11589)
- [Papert, The Summer Vision Project, MIT AI Memo 100, 1966](https://dspace.mit.edu/handle/1721.1/6125)
- [SRI International, Shakey the Robot (project history)](https://www.sri.com/hoi/shakey-the-robot/)
- [Moravec, Obstacle Avoidance and Navigation in the Real World by a Seeing Robot Rover, Stanford 1980](https://frc.ri.cmu.edu/~hpm/project.archive/robot.papers/1975.cart/1980.html.thesis/)
- [Thrun et al., Stanley: The Robot that Won the DARPA Grand Challenge, Journal of Field Robotics 2006](http://robots.stanford.edu/papers/thrun.stanley05.pdf)
- [Krizhevsky et al., ImageNet Classification with Deep Convolutional Neural Networks, NIPS 2012](https://papers.nips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf)
- [Open X-Embodiment: Robotic Learning Datasets and RT-X Models, 2023](https://arxiv.org/abs/2310.08864)
- [RoboJEPA: Scaling Robotic Latent World Models, 2026](https://arxiv.org/abs/2610.10515)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
