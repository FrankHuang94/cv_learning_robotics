# Research Glossary

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** Research notes need explicit definitions, reading order, update rules, and falsifiable questions to remain useful as the field changes.  
> **Related Sections:** [Reading Path for PhD Student](01_reading_path_for_phd_student.md), [Knowledge Base Index](../INDEX.md)

## Overview

A living survey should separate stable foundations from frontier claims, record source dates, distinguish author-reported from independently reproduced results, and connect every benchmark to a robotics capability. Terminology must expose hidden assumptions: 'generalization' needs a specified axis; 'world model' needs a prediction target and action conditioning; 'real time' needs measured end-to-end latency; and 'open world' needs a failure and abstention protocol.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

Terms are grouped by area and sorted alphabetically inside each group. Each entry gives the meaning used in this database, and a pitfall where the word is often misused.

### Geometry and calibration

- **Baseline (stereo).** The distance between the two camera centers of a stereo pair. Depth error grows with the square of distance and falls as the baseline grows. *Pitfall:* in experiments, "baseline" means a comparison method; say "stereo baseline" when both appear.
- **Bundle adjustment.** Joint optimization of camera poses and 3D points that minimizes reprojection error. *Pitfall:* a low residual does not prove the metric scale is right, because monocular solutions fit equally well at any scale.
- **Coordinate frame.** An origin and three axes to which numbers refer, such as camera, tool or robot base. *Pitfall:* most integration bugs are correct numbers in the wrong frame, so write the frame into the variable name.
- **Disparity.** The horizontal pixel shift of a point between rectified left and right images. Depth equals focal length times baseline divided by disparity.
- **Extrinsics.** The rigid transform between two sensors, or between a sensor and the robot. *Pitfall:* the direction (camera-to-base or base-to-camera) must be stated.
- **Hand-eye calibration.** Estimating the transform between a camera and the robot from several robot poses that view a fixed target. *Pitfall:* if all rotations share one axis, the translation along that axis cannot be determined.
- **Homogeneous transform.** A 4 by 4 matrix that holds a rotation and a translation, so that chaining frames becomes matrix multiplication.
- **Intrinsics.** Focal lengths, principal point and lens distortion of one camera. *Pitfall:* they change with resolution, crop, zoom and refocusing.
- **Pose.** Position and orientation together, six degrees of freedom for a rigid body. *Pitfall:* "human pose" usually means joint positions, a different quantity.
- **Reprojection error.** The pixel distance between a detected point and the projection of its estimated 3D position. *Pitfall:* a sub-pixel value on the calibration images says little about accuracy elsewhere in the workspace. Test on held-out poses in millimeters.
- **Rolling shutter.** Image rows are exposed one after another. A moving camera therefore sees a bent scene, which biases pose estimates that assume a single exposure time.
- **SE(3) and SO(3).** The groups of rigid motions and of rotations. *Pitfall:* adding or averaging rotation matrices or Euler angles leaves the group; average on the manifold.
- **Time offset.** The delay between the clocks or exposure times of two sensors. At 1 rad/s of rotation, a 10 ms offset looks like a 0.6 degree orientation error.

Notes: [Geometry and Coordinate Frames](../02_robot_perception_foundations/01_geometry_and_coordinate_frames.md), [Camera Models and Calibration](../02_robot_perception_foundations/02_camera_models_calibration.md).

### State estimation and mapping

- **Absolute trajectory error (ATE).** Root-mean-square position error after aligning the estimated and true trajectories. *Pitfall:* state the alignment used. Monocular results are aligned with a free scale factor and cannot be compared directly with stereo results.
- **Consistency.** An estimator is consistent when its covariance matches its actual errors. The usual test is the normalized estimation error squared (NEES), whose mean should equal the state dimension.
- **Data association.** Deciding which measurement belongs to which landmark, object or track. *Pitfall:* one wrong match can do more damage than many noisy ones, so robust losses or gating are needed.
- **Degeneracy.** A situation where the sensors cannot constrain some direction, such as LiDAR in a long smooth corridor.
- **Drift.** Error that accumulates with distance or time when only relative motion is measured, often given as a percentage of distance traveled.
- **Factor graph.** A graph whose nodes are unknown states and whose edges are measurements. Solving it gives the most probable states; most modern SLAM back ends use this form.
- **Loop closure.** Recognizing a place seen before and adding that constraint to remove drift. *Pitfall:* a false loop closure can bend the whole map.
- **Map frame and odometry frame.** In the ROS convention, the map frame is accurate over the long term but can jump, while the odometry frame is smooth but drifts. *Pitfall:* running a local controller in the map frame causes jerks.
- **Observability.** Whether a state can be recovered from the available measurements at all. Metric scale is unobservable with one camera and no other sensor.
- **Occupancy grid.** A map of cells, each with a probability of being occupied. *Pitfall:* "unknown" and "free" are different; planners that merge them drive into unseen obstacles.
- **Odometry.** Relative motion estimated from wheels, images, LiDAR or inertial data, without a global reference.
- **Relative pose error (RPE).** Trajectory error over fixed intervals of distance or time. It measures drift, while ATE measures global accuracy.
- **SLAM.** Simultaneous localization and mapping: estimating the robot's pose and a map together, normally with loop closure. *Pitfall:* a system without loop closure or map reuse is odometry.
- **TSDF and ESDF.** Voxel grids of signed distance to the nearest surface. A truncated field (TSDF) fuses depth images into surfaces. A Euclidean field (ESDF) gives true distances for collision checking. *Pitfall:* TSDF values are not valid clearances away from the surface.
- **Visual-inertial odometry (VIO).** Odometry from cameras and an inertial unit. The accelerometer makes metric scale observable once the platform accelerates enough.

Notes: [State Estimation and Uncertainty](../02_robot_perception_foundations/05_state_estimation_and_uncertainty.md), [SfM, SLAM and Visual Odometry](../04_3d_and_spatial_understanding/02_sfm_slam_and_visual_odometry.md).

### Recognition and grounding

- **6D object pose.** The rotation and translation of a known object relative to a camera. *Pitfall:* for symmetric objects several poses are equally correct, so the error metric must account for symmetry.
- **Affordance.** An action that an object or place permits for a given robot, such as "graspable here" or "openable by pulling". *Pitfall:* it depends on the gripper and reach, so a label made for human hands may be false for the robot.
- **Average precision (AP).** Area under the precision-recall curve, averaged over classes and, in the COCO convention, over overlap thresholds from 0.50 to 0.95.
- **Grounding.** Linking words to a specific region, object or location in the sensed scene. *Pitfall:* correct grounding in the image still leaves the metric 3D position to be found.
- **Instance and semantic segmentation.** Semantic segmentation gives each pixel a class. Instance segmentation also separates individual objects, which grasping needs.
- **Open-vocabulary.** The set of categories is given as text at test time. *Pitfall:* it does not mean the model says "none of these". Many models return the best match even when the object is absent.
- **Open-world.** Objects and situations outside the training set will appear, and the system must notice them.
- **Scene graph.** Objects as nodes and relations such as "on" or "inside" as edges. *Pitfall:* the relations go stale as soon as something moves.
- **Tracking.** Keeping the identity or pose of a target over time. *Pitfall:* restarting detection on every frame loses identity, even when every box is correct.

Notes: [6D Pose](../03_core_robotics_cv_problems/02_pose_estimation_and_6d_pose.md), [Affordance Detection](../03_core_robotics_cv_problems/03_affordance_detection.md), [Open-Vocabulary Perception](../05_multimodal_perception/04_open_vocabulary_robot_perception.md).

### Manipulation and contact

- **Admittance control.** The controller measures force and commands motion. It suits stiff, position-controlled arms with a force sensor.
- **Antipodal grasp.** A two-finger grasp in which the line between the contacts lies inside both friction cones, so squeezing holds the object.
- **Clearance.** The gap between mating parts. It sets the accuracy that insertion requires.
- **Compliance.** Yielding under force, through springs, soft fingers or control. It absorbs position errors that vision cannot remove.
- **Force closure.** The contacts can resist an external wrench in any direction. *Pitfall:* it assumes known friction and enough grip force.
- **Impedance control.** The controller measures motion and commands force so that the arm behaves like a spring and damper. *Pitfall:* it is the counterpart of admittance control, and the two names are often swapped.
- **Loco-manipulation.** Manipulation in which walking or balancing takes part in the task.
- **Non-prehensile manipulation.** Moving objects without grasping them, by pushing, tilting or sliding.
- **Slip.** Relative motion at a contact. Early detection from shear or vibration allows the grip to be tightened before the object falls.
- **Tool center point (TCP).** The reference point on the end effector whose pose is commanded. *Pitfall:* changing fingers without updating it shifts every grasp.
- **Visual servoing.** Closing a control loop directly on image or pose error. Image-based servoing tolerates calibration error better than position-based servoing.
- **Visuotactile sensing.** Combining camera images with touch. *Pitfall:* it also names tactile sensors that contain a camera, such as GelSight, so say which is meant.
- **Wrench.** Three forces and three torques at a point. *Pitfall:* the numbers change with the reference point.

Notes: [Grasp Perception](../03_core_robotics_cv_problems/04_grasp_perception.md), [Visuotactile Learning](../05_multimodal_perception/02_visuotactile_learning.md), [Closed-Loop Robot Vision](../08_manipulation_navigation_and_control/07_closed_loop_robot_vision.md).

### Policy learning

- **Action chunking.** The policy predicts a sequence of future actions and runs part or all of it before looking again. Longer chunks give smoother motion and slower reaction. *Pitfall:* report the predicted length and the executed length separately.
- **Action space.** What the policy outputs, such as joint positions, end-effector motion or torques, and in which frame. *Pitfall:* results change when it changes, so it must match in comparisons.
- **Action tokenization.** Converting continuous actions into discrete symbols for an autoregressive model, by binning or by compression.
- **Behavior cloning (BC).** Supervised learning of actions from observations in demonstrations.
- **Closed-loop and open-loop.** In closed-loop execution new observations correct the motion. *Pitfall:* "open-loop evaluation" often means error against recorded actions, which predicts real success poorly.
- **Covariate shift.** The policy's own small errors lead to states that the demonstrations never covered, where its errors grow.
- **Cross-embodiment.** Training or transfer across robots with different bodies. *Pitfall:* state whether the target robot appeared in the training data.
- **DAgger.** An algorithm that runs the current policy, asks an expert for the right actions in the states it reaches, and retrains on the combined data.
- **Diffusion policy.** A policy that generates an action sequence by gradually removing noise, conditioned on observations. With capitals, it names the 2023 method by Chi et al.
- **Embodiment.** The robot's body: joints, hand, sensors, their placement and control interface.
- **Flow matching.** Training a network to predict the velocity that carries noise to data. Policies built on it need few integration steps at run time.
- **Policy.** A mapping from observations, and possibly memory and a goal, to actions.
- **Proprioception.** Sensing of the robot's own joints, forces and motion. *Pitfall:* a policy can memorize trajectories from joint state and ignore the camera; test by moving the object.
- **Receding horizon.** Plan or predict several steps, execute the first few, then repeat with new observations.
- **System 1 and System 2.** A fast motor policy and a slow reasoning model working together. *Pitfall:* the labels are a metaphor from psychology. Report the actual rates.
- **Temporal ensembling.** Averaging overlapping action predictions made at different times. *Pitfall:* averaging two valid but different motions can give an invalid one.
- **Vision-language-action model (VLA).** A policy built on a pretrained vision-language model that outputs robot actions. *Pitfall:* the term is also used for any language-conditioned policy, so name the backbone and the training data.

Notes: [Diffusion Policy and Action Generation](../06_vla_and_embodied_foundation_models/06_diffusion_policy_and_action_generation.md), [VLA Model Architectures](../06_vla_and_embodied_foundation_models/01_vla_model_architectures.md).

### World models

- **Action-conditioned.** The prediction depends on the action taken. *Pitfall:* a video model without action input cannot compare two candidate actions.
- **Compounding error.** Small one-step errors grow when predictions are fed back as inputs. Report error against horizon.
- **Inverse dynamics model.** A network that infers the action between two observations. It can add approximate action labels to video.
- **Latent dynamics.** Prediction in a learned compact space in place of pixels.
- **Model exploitation.** An optimizer finds actions that look good only because the model is wrong there.
- **Model predictive control (MPC).** Repeatedly optimizing a short action sequence through a model and executing its first part.
- **World action model.** A model that predicts future observations and actions jointly. The term spread in 2026 with systems such as DreamZero.
- **World model.** A model that predicts how observations or state change, usually given actions. *Pitfall:* the term covers video generators, latent predictors, simulators and even 3D maps. State the prediction target, the horizon and the action input.

Notes: [World Models for Robotics](../06_vla_and_embodied_foundation_models/05_world_models_for_robotics.md), [World Model vs VLA](../10_frontier_2024_2026/05_world_model_vs_vla.md).

### Data and evaluation

- **Autonomous.** No human input that affects the robot during the trial. *Pitfall:* remote help, resets and restarts are often left out of the description.
- **Confidence interval.** A range that would contain the true success rate in, say, 95% of repeated experiments. For 18 successes in 20 trials the Wilson interval is 70-97%.
- **Co-training.** Training one model on several data sources at once, such as simulation and real data, with chosen mixing weights.
- **Demonstration.** A recorded example of a task, usually by teleoperation, a handheld gripper or human video. *Pitfall:* give the number of tasks, scenes and operators as well as hours.
- **Distribution shift.** Test conditions differ from training conditions. Name the factor that differs.
- **Domain randomization.** Varying textures, lighting, masses or friction in simulation so that reality looks like one more variation.
- **Generalization.** Performance on conditions absent from training. *Pitfall:* the word is empty without the axis, such as new objects, scenes, tasks or robots.
- **Intervention.** A human action that changes the outcome of an autonomous run. Report interventions per hour or per task.
- **Leakage.** Information from the test set reaches training, for example adjacent frames of one episode in both splits.
- **Rollout.** One execution of a policy in simulation, reality or a world model.
- **Sim-to-real gap.** The loss of performance when moving from simulation to the robot. Its parts are appearance, dynamics, sensing and timing.
- **SPL.** Success weighted by path length: each success counts as the shortest path length divided by the longer of that and the path taken. *Pitfall:* it ignores time and collisions.
- **Success rate.** Successful trials divided by all trials. *Pitfall:* it means little without the number of trials, the success rule and the reset procedure.
- **Zero-shot.** Tested without any training data from the target task or setting. *Pitfall:* prompting, calibration on the target scene or similar tasks in pretraining may weaken the claim.

Notes: [Evaluation and Benchmarks](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md), [Sim2real and Domain Randomization](../07_data_simulation_and_training/05_sim2real_and_domain_randomization.md).

### Hardware and deployment

- **Accuracy and repeatability.** Repeatability is the spread when returning to the same taught pose. Accuracy is the distance to a commanded pose in absolute coordinates. *Pitfall:* data sheets usually quote repeatability, while vision-guided motion depends on accuracy.
- **Control frequency.** How often commands are updated. *Pitfall:* policy rate, interpolation rate and motor loop rate can differ by a factor of 100. Report each one.
- **End effector.** The device at the end of the arm: gripper, suction cup or hand.
- **End-to-end latency.** Time from light reaching the sensor to the resulting motion. *Pitfall:* model inference time is only one part of it.
- **Jitter.** Variation in latency from cycle to cycle. Control loops are often hurt more by jitter than by a constant delay.
- **Payload.** The load a robot can carry within its rated performance. *Pitfall:* the gripper and camera count against it, and it falls with reach.
- **Real time.** Results always arrive before their deadline. *Pitfall:* "30 frames per second on average" says nothing about the worst case.
- **RGB-D camera.** A camera that delivers color and depth aligned to the same view, by stereo, structured light or time of flight.
- **Safety-rated.** A function designed and certified to a stated reliability level under a safety standard. *Pitfall:* high accuracy alone does not make a person detector safety-rated.
- **Teleoperation.** A human controls the robot remotely, for data collection or as a fallback. *Pitfall:* videos should state whether it was used.
- **Throughput.** Completed tasks per unit of time, counting the time lost to failures and retries. *Pitfall:* it is separate from latency; pipelining raises throughput and can also raise latency.

Notes: [Sensor Suites](../09_robot_platforms_and_hardware/04_sensor_suites.md), [Compute, Latency and Deployment](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md), [Real-Time Constraints](../02_robot_perception_foundations/07_real_time_constraints.md).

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

A research note should encode an argument, not a bibliography. Its minimal
structure is: problem definition, assumptions, formal objective, evidence,
counter-evidence, failure modes, and falsifiable next experiments. Confidence
should be tied to source quality and replication status. Updating a note means
changing the claim graph when evidence changes, preserving dates and unresolved
contradictions rather than silently replacing old conclusions.

For **Research Glossary**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for research glossary, and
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
| PRISMA 2020 | 2021 | review protocol | Provides transparent literature selection practices |
| Semantic Scholar | 2015 | literature graph | Supports citation tracing |
| Connected Papers | 2020 | discovery tool | Maps neighboring literature |
| Zotero | 2006 | reference manager | Maintains source metadata and snapshots |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| Database completion audit | coverage | files and sections complete | Prevents hollow scaffolding |
| Citation freshness audit | recency | age and source class | Flags unstable claims |
| Replication audit | evidence quality | independent confirmations | Separates demonstrations from established capability |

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

- [Modern Robotics: Mechanics, Planning, and Control (Lynch and Park)](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [REP 105: Coordinate Frames for Mobile Platforms (ROS)](https://reps.openrobotics.org/rep-0105/)
- [A micro Lie theory for state estimation in robotics, 2018](https://arxiv.org/abs/1812.01537)
- [Camera Calibration and 3D Reconstruction (OpenCV documentation)](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html)
- [On Evaluation of Embodied Navigation Agents (defines SPL), 2018](https://arxiv.org/abs/1807.06757)
- [A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning (DAgger), AISTATS 2011](https://arxiv.org/abs/1011.0686)
- [World Action Models are Zero-shot Policies (DreamZero), 2026](https://arxiv.org/abs/2602.15922)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
