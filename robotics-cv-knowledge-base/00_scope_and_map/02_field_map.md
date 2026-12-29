# Field Map

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** This topic establishes what belongs in a robotics-first vision agenda and prevents passive-image benchmark logic from substituting for embodied evidence.  
> **Related Sections:** [What Counts as Robotics CV](01_what_counts_as_robotics_cv.md), [Major Debates](03_major_debates.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robotics CV is best understood as estimation for intervention. A representation is valuable when it preserves geometry, uncertainty, temporal persistence, and task-conditioned semantics well enough to select and monitor actions. The field therefore spans calibration, state estimation, mapping, grounding, affordances, active perception, contact sensing, and learned control. It overlaps mainstream CV, but differs in observability, distribution shift, latency, safety, and the causal effect of camera motion and robot action.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### How to read the map

Each row states what a subfield turns into what, how it is scored, where it is mainly published, and which notes cover it. The four tables run from geometry to decisions. Venue lists give the usual homes, not every home. Abbreviations: ATE is absolute trajectory error, RPE relative pose error, AP average precision, IoU intersection over union, SPL success weighted by path length.

### Geometry and state

| Subfield | Input → estimate | Metric; venues | Notes |
|---|---|---|---|
| Calibration | Target images and joint readings → intrinsics, extrinsics, time offset | Reprojection error in pixels, held-out point error in mm; ICRA, IROS, RA-L | [Frames](../02_robot_perception_foundations/01_geometry_and_coordinate_frames.md), [Calibration](../02_robot_perception_foundations/02_camera_models_calibration.md) |
| Depth and stereo | Image pairs, projected pattern or time of flight → metric depth | Relative depth error, share of bad pixels; CVPR, ICCV, RA-L | [Depth](../02_robot_perception_foundations/03_depth_stereo_rgbd.md) |
| State estimation and fusion | IMU, cameras, LiDAR, encoders → pose, velocity, covariance | ATE, RPE, filter consistency; T-RO, IJRR, ICRA | [Estimation](../02_robot_perception_foundations/05_state_estimation_and_uncertainty.md), [Fusion](../02_robot_perception_foundations/06_sensor_fusion.md) |
| Odometry and SLAM | Image or LiDAR stream → trajectory and map | ATE, drift per distance; T-RO, ICRA, CVPR | [SfM, SLAM, VO](../04_3d_and_spatial_understanding/02_sfm_slam_and_visual_odometry.md) |
| Scene representation | Posed images or depth → mesh, occupancy, radiance field, splats | PSNR for rendering, F-score or occupancy IoU for geometry; CVPR, ECCV, SIGGRAPH | [Point clouds and meshes](../04_3d_and_spatial_understanding/01_point_clouds_voxels_meshes.md), [Neural scenes](../04_3d_and_spatial_understanding/03_neural_scene_representations.md), [Splatting](../04_3d_and_spatial_understanding/04_3d_gaussian_splatting_for_robotics.md), [Occupancy](../04_3d_and_spatial_understanding/06_occupancy_and_world_representation.md) |
| Motion and dynamic scenes | Video or events → flow, point tracks, 4D geometry | Endpoint error, track accuracy; CVPR, ICCV | [Motion](../02_robot_perception_foundations/04_motion_and_temporal_perception.md), [4D scenes](../04_3d_and_spatial_understanding/05_dynamic_4d_scene_understanding.md), [Event cameras](../05_multimodal_perception/06_event_cameras_and_high_speed_vision.md) |

### Objects and meaning

| Subfield | Input → estimate | Metric; venues | Notes |
|---|---|---|---|
| Detection and segmentation | RGB, optionally text → boxes and masks | AP, mask IoU; CVPR, ICCV, NeurIPS | [Detection](../03_core_robotics_cv_problems/01_object_detection_for_robotics.md), [Open vocabulary](../05_multimodal_perception/04_open_vocabulary_robot_perception.md) |
| 6D object pose | RGB-D plus CAD model or reference views → rotation and translation | BOP average recall and AP; CVPR, ICRA | [6D pose](../03_core_robotics_cv_problems/02_pose_estimation_and_6d_pose.md) |
| Affordance and language grounding | Image and instruction → region, point or possible action | Point or region accuracy, downstream success; CoRL, RSS, CVPR | [Affordance](../03_core_robotics_cv_problems/03_affordance_detection.md), [Language grounding](../05_multimodal_perception/03_language_grounded_perception.md) |
| Semantic mapping and memory | Posed images over time → object map or scene graph | Retrieval recall, SPL on goal search; ICRA, RSS, CoRL | [Semantic mapping](../03_core_robotics_cv_problems/06_semantic_mapping_for_navigation.md), [Scene memory](../05_multimodal_perception/05_documentation_of_scene_memory.md) |
| Human and egocentric perception | Head, wrist or external video → body and hand pose, intent | Joint position error in mm, anticipation recall; CVPR, HRI | [Egocentric](../03_core_robotics_cv_problems/07_egocentric_perception.md), [Human-robot scenes](../03_core_robotics_cv_problems/09_human_robot_scene_understanding.md) |

### Physical interaction

| Subfield | Input → estimate | Metric; venues | Notes |
|---|---|---|---|
| Grasp perception | Depth or point cloud → scored gripper poses | Grasp success, picks per hour; ICRA, RSS, CoRL | [Grasping](../03_core_robotics_cv_problems/04_grasp_perception.md) |
| Deformable objects | Images of cloth, rope, bags → mesh, keypoints, dynamics | Coverage, folds per hour, task success; CoRL, ICRA | [Deformables](../03_core_robotics_cv_problems/08_deformable_object_perception.md) |
| Touch and force | Tactile images, wrench, joint torque → contact patch, slip, stiffness | Force error in N, gain in success over vision only; ICRA, RA-L, CoRL | [Modalities](../05_multimodal_perception/01_rgb_depth_tactile_proprioception.md), [Visuotactile](../05_multimodal_perception/02_visuotactile_learning.md) |
| Navigation perception | Depth, map, goal → free space, traversability, route | Success, SPL, collisions; ICRA, IROS, CoRL | [Mobile navigation](../08_manipulation_navigation_and_control/02_perception_for_mobile_navigation.md) |

### Decisions, data and systems

| Subfield | Input → estimate | Metric; venues | Notes |
|---|---|---|---|
| Visuomotor policies | Images and robot state → action chunk | Success with confidence interval; CoRL, RSS | [Action generation](../06_vla_and_embodied_foundation_models/06_diffusion_policy_and_action_generation.md), [Closed loop](../08_manipulation_navigation_and_control/07_closed_loop_robot_vision.md) |
| Vision-language-action models | Images, robot state, instruction → actions | Success on held-out tasks and scenes; CoRL, RSS, ICLR | [Architectures](../06_vla_and_embodied_foundation_models/01_vla_model_architectures.md) |
| World models | Observations and actions → future observations or latent state | Prediction error, planning success; NeurIPS, ICLR, CoRL | [World models](../06_vla_and_embodied_foundation_models/05_world_models_for_robotics.md) |
| Data and evaluation | Demonstrations, assets, trials → training set, policy ranking | Agreement of ranking with real trials; CoRL, RSS | [Data bottleneck](../07_data_simulation_and_training/01_robot_data_bottleneck.md), [Evaluation](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md) |
| Real-time systems | Sensors, compute, network → delay and uptime budget | 95th and 99th percentile delay, interventions per hour; ICRA, IROS, Science Robotics | [Real-time limits](../02_robot_perception_foundations/07_real_time_constraints.md), [Compute](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md) |

### How the parts connect

**Errors flow downward.** Calibration error enters every metric estimate below it. A map built with a wrong time offset places correctly recognized objects in the wrong spot. When a grasp fails, check in this order: timestamps, extrinsics, depth at the contact point, pose or grasp score, controller.

**Two loops run at different speeds.** The slow loop (0.1-2 Hz) recognizes, maps and plans. The fast loop (20-1,000 Hz) tracks, servos and controls force. Touch, proprioception and odometry live in the fast loop. Language models live in the slow one. Many system bugs are a slow result used as if it were fresh.

**Borders are moving.** [VGGT](https://arxiv.org/abs/2503.11651) predicts cameras, depth, point maps and tracks in one network, merging four rows of the first table. [FoundationPose](https://arxiv.org/abs/2312.08344) handles new objects without retraining. Visuomotor policies absorb grasping and pose estimation for tasks with enough demonstrations. The metrics of the absorbed rows remain useful as diagnostics.

**Some rows are isolated.** Tactile sensing and event cameras have few shared datasets with the policy rows, so progress there transfers slowly. The link from semantic mapping to manipulation is also thin: [OK-Robot](https://arxiv.org/abs/2401.12202) joined existing detection, navigation and grasping modules and reached 58.5% success on pick-and-drop in ten homes, with the authors stressing integration details as the main lesson.

### Choosing where to work

- **Mature, with strong baselines:** SLAM in static scenes, detection of known objects, 6D pose of rigid objects with CAD models. New work needs a harder condition, such as dynamics or no calibration.
- **Active, with fast turnover:** VLA models, world models, feed-forward 3D. New work needs compute or a sharp question.
- **Open, with weak benchmarks:** contact sensing, long-term scene memory, failure detection, evaluation itself. New work can define the measurement.

The [Research Questions Backlog](../12_meta/03_research_questions_backlog.md) lists concrete starting points for each group.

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

For **Field Map**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for field map, and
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

- [Computer Vision: Algorithms and Applications, 2nd ed. (Szeliski)](https://szeliski.org/Book/)
- [Robotic Manipulation: Perception, Planning, and Control (Tedrake, MIT course notes)](https://manipulation.csail.mit.edu/)
- [On Evaluation of Embodied Navigation Agents (defines SPL), 2018](https://arxiv.org/abs/1807.06757)
- [BOP Challenge 2024 on Model-Based and Model-Free 6D Object Pose Estimation, 2025](https://arxiv.org/abs/2504.02812)
- [OK-Robot: What Really Matters in Integrating Open-Knowledge Models for Robotics, 2024](https://arxiv.org/abs/2401.12202)
- [VGGT: Visual Geometry Grounded Transformer, CVPR 2025](https://arxiv.org/abs/2503.11651)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
