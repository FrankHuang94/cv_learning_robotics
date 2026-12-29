"""Topic notes and reading lists for 12_meta."""

NOTES = {
    "00_research_glossary": r"""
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
""",
    "01_reading_path_for_phd_student": r"""
The path takes 24 weeks at roughly 12 hours a week: 4 for reading, 6 for the project, 2 for writing. Each stage ends with something you can show and a test you can fail. A robot arm helps from stage 3 onward, but every project also works in simulation.

### Stage 1, weeks 1-4: geometry and calibration

- **Goals.** Move points between camera, tool and base frames without sign errors. Predict how calibration error becomes position error.
- **Notes.** [Geometry and Coordinate Frames](../02_robot_perception_foundations/01_geometry_and_coordinate_frames.md), [Camera Models and Calibration](../02_robot_perception_foundations/02_camera_models_calibration.md), [State Estimation and Uncertainty](../02_robot_perception_foundations/05_state_estimation_and_uncertainty.md).
- **Read.** The rigid-body motion chapter of [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics), [Solà et al. on Lie theory](https://arxiv.org/abs/1812.01537), and the camera geometry chapters of [Szeliski](https://szeliski.org/Book/).
- **Project.** Calibrate a camera to an arm, real or simulated with noise, using [AprilTags](https://april.eecs.umich.edu/software/apriltag). Deliver a script and a plot of held-out point error in millimeters for 5, 10 and 20 calibration poses.
- **Exit test.** Predict the error caused by a 0.5 degree rotation error at 0.6 m (about 5 mm), inject that error, and confirm the prediction.

### Stage 2, weeks 5-8: state estimation and mapping

- **Goals.** Run odometry and SLAM, and judge a trajectory properly.
- **Notes.** [SfM, SLAM and Visual Odometry](../04_3d_and_spatial_understanding/02_sfm_slam_and_visual_odometry.md), [Sensor Fusion](../02_robot_perception_foundations/06_sensor_fusion.md), [Occupancy and World Representation](../04_3d_and_spatial_understanding/06_occupancy_and_world_representation.md).
- **Read.** The estimation part of [Barfoot's book](https://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser24.pdf), [ORB-SLAM3](https://arxiv.org/abs/2007.11898), [FAST-LIO2](https://arxiv.org/abs/2107.06829), [MASt3R-SLAM](https://arxiv.org/abs/2412.12392).
- **Project.** Run two systems on [EuRoC](https://projects.asl.ethz.ch/datasets/euroc-mav/) and write your own ATE and RPE code. Deliver a table and a plot of error when the IMU clock is shifted by 5, 10 and 20 ms.
- **Exit test.** Explain why monocular results need scale alignment, and name a motion for which visual-inertial scale cannot be observed (constant velocity).

### Stage 3, weeks 9-12: objects, language and grasps

- **Goals.** Turn a sentence into a grasp and find out why it fails.
- **Notes.** [Object Detection](../03_core_robotics_cv_problems/01_object_detection_for_robotics.md), [6D Pose](../03_core_robotics_cv_problems/02_pose_estimation_and_6d_pose.md), [Grasp Perception](../03_core_robotics_cv_problems/04_grasp_perception.md), [Failure Modes](../03_core_robotics_cv_problems/10_failure_modes_in_robot_perception.md).
- **Read.** [SAM 2](https://arxiv.org/abs/2408.00714), [Grounding DINO](https://arxiv.org/abs/2303.05499), [FoundationPose](https://arxiv.org/abs/2312.08344), [AnyGrasp](https://arxiv.org/abs/2212.08333), [OK-Robot](https://arxiv.org/abs/2401.12202).
- **Project.** Connect text, mask, grasp and motion for ten objects. Deliver 50 trials and a table that assigns each failure to one module.
- **Exit test.** Replace one module with ground truth and state how many points of success it returns. The largest gain is the bottleneck.

### Stage 4, weeks 13-16: imitation learning

- **Goals.** Train a visuomotor policy and evaluate it honestly.
- **Notes.** [Diffusion Policy and Action Generation](../06_vla_and_embodied_foundation_models/06_diffusion_policy_and_action_generation.md), [Teleoperation and Demonstrations](../07_data_simulation_and_training/02_teleoperation_and_demonstrations.md).
- **Read.** [DAgger](https://arxiv.org/abs/1011.0686), [ACT](https://arxiv.org/abs/2304.13705), [Diffusion Policy](https://arxiv.org/abs/2303.04137), [the robomimic study](https://arxiv.org/abs/2108.03298), [Much Ado About Noising](https://arxiv.org/abs/2512.01809).
- **Project.** Train ACT and Diffusion Policy with [LeRobot](https://huggingface.co/docs/lerobot/index) on one task with 50 demonstrations. Deliver 50 trials per policy, confidence intervals, and every failure video.
- **Exit test.** Say whether your data support ranking the two. With 50 trials each, 80% against 90% does not; about 200 per policy are needed for 80% power.

### Stage 5, weeks 17-20: generalist policies and world models

- **Goals.** Know what pretraining buys and what it costs.
- **Notes.** [VLA Roadmap](../06_vla_and_embodied_foundation_models/00_overview_roadmap.md), [VLA Model Architectures](../06_vla_and_embodied_foundation_models/01_vla_model_architectures.md), [World Models](../06_vla_and_embodied_foundation_models/05_world_models_for_robotics.md), [Robot Data Bottleneck](../07_data_simulation_and_training/01_robot_data_bottleneck.md).
- **Read.** [OpenVLA](https://arxiv.org/abs/2406.09246), [π0.5](https://arxiv.org/abs/2504.16054), [Data Scaling Laws](https://arxiv.org/abs/2410.18647), [V-JEPA 2](https://arxiv.org/abs/2506.09985), [DreamZero](https://arxiv.org/abs/2602.15922).
- **Project.** Fine-tune [SmolVLA](https://huggingface.co/docs/lerobot/smolvla) on 10, 25 and 50 of the stage 4 demonstrations. Deliver success curves against the stage 4 policy, plus measured latency.
- **Exit test.** Name the axis (objects, scenes, language) on which pretraining helped, with numbers.

### Stage 6, weeks 21-24: evaluation and your own question

- **Goals.** Design an experiment whose result could prove you wrong.
- **Notes.** [Evaluation and Benchmarks](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md), [Major Debates](../00_scope_and_map/03_major_debates.md), [Research Questions Backlog](03_research_questions_backlog.md).
- **Read.** [Best practices for policy evaluation](https://arxiv.org/abs/2409.09491), [policy comparison with near-optimal stopping](https://arxiv.org/abs/2503.10966), [RoboArena](https://arxiv.org/abs/2506.18123), [SIMPLER](https://arxiv.org/abs/2405.05941).
- **Project.** Choose one small question from the backlog, write the protocol before collecting data, and deliver a four-page paper with raw logs.
- **Exit test.** A colleague reproduces your main number from the repository within a day.

### Three tracks

| Track | Change the schedule | Add these notes and papers | Final project |
|---|---|---|---|
| Manipulation | Cut stage 2 to two weeks; add two weeks on contact after stage 4 | [Visuotactile Learning](../05_multimodal_perception/02_visuotactile_learning.md), [Bimanual and Dexterous Tasks](../08_manipulation_navigation_and_control/03_bimanual_and_dexterous_tasks.md), [Reactive Diffusion Policy](https://arxiv.org/abs/2503.02881), [HIL-SERL](https://arxiv.org/abs/2410.21845) | Remove and scramble the touch channel on one insertion task |
| Navigation and SLAM | Extend stage 2 to eight weeks; cut stages 4 and 5 to two weeks each | [Semantic Mapping](../03_core_robotics_cv_problems/06_semantic_mapping_for_navigation.md), [Mobile Navigation](../08_manipulation_navigation_and_control/02_perception_for_mobile_navigation.md), [DROID-SLAM](https://arxiv.org/abs/2108.10869), [ConceptGraphs](https://arxiv.org/abs/2309.16650), [Navigating to Objects](https://arxiv.org/abs/2212.00922) | Object search in a map after 20% of objects have moved |
| VLA | Compress stages 1-3 into eight weeks; double stage 5 | [pi0, GR00T, Helix](../06_vla_and_embodied_foundation_models/04_pi0_gr00t_helix.md), [Levels of Generalization](../06_vla_and_embodied_foundation_models/08_levels_of_generalization.md), [FAST](https://arxiv.org/abs/2501.09747), [Real-Time Chunking](https://arxiv.org/abs/2506.07339) | One generalization axis, tested at five levels of difficulty |

### Two weeks for a technical investor

- **Days 1-3.** [Scope Overview](../00_scope_and_map/00_overview.md) and [State of the Field](../10_frontier_2024_2026/00_state_of_the_field.md). Learn the evidence classes.
- **Days 4-6.** [Robot Data Bottleneck](../07_data_simulation_and_training/01_robot_data_bottleneck.md), [Generalist vs Specialist](../06_vla_and_embodied_foundation_models/07_generalist_vs_specialist.md), [Evaluation and Benchmarks](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md).
- **Days 7-9.** [Industry Status 2026](../10_frontier_2024_2026/08_industry_status_2026.md), [Humanoid Platforms](../09_robot_platforms_and_hardware/02_humanoid_platforms.md), [Compute, Latency and Deployment](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md).
- **Days 10-11.** Read two papers in full: [Amazon's stowing robot](https://arxiv.org/abs/2505.04572), as a model of honest deployment reporting, and [RoboArena](https://arxiv.org/abs/2506.18123).
- **Days 12-14.** Write a two-page memo that grades every claim of one company from A to D. For each claim ask how many attempts were made, who chose the objects, how many interventions occurred, what one failure costs, and what must be collected again at the next site.
""",
    "02_how_to_update_this_database": r"""
Every file under `robotics-cv-knowledge-base/` and `Chinese translation/` is generated. A change made directly in those folders is lost at the next build. Edit the Python sources in `scripts/`, then rebuild both editions. The builders use only the standard library, so any recent Python 3 works.

### Where each kind of content lives

| Content | English source | Chinese source |
|---|---|---|
| List of notes and their order | `STRUCTURE` in `build_kb.py` | `kb_zh/titles.py` |
| Text shared by a directory: importance, core paragraph, formal problem | `DOMAIN` and `DOMAIN_FORMALISM` in `build_kb.py` | `kb_zh/domain.py`, `kb_zh/formalism.py` |
| Topic teaching text and its reading list | `kb_topics/n<directory>.py` (`NOTES`, `READING`) | `kb_zh/topics/n<directory>.py` (`NOTES`) |
| Dated developments and their sources | `RECENT_UPDATES` and `RECENT_SOURCES` in `kb_recent.py` | `kb_zh/recent_a.py` to `recent_d.py` |
| Extra analysis for selected notes | `SPECIAL` and `VLA_DEEP_DIVES` in `build_kb.py` | `kb_zh/special_a.py` to `special_c.py`, `kb_zh/vla_deep_dives_a.py` and `_b.py` |
| Rows in the systems and datasets tables | `DOMAIN`, `TOPIC_SYSTEMS`, `TOPIC_DATASETS` in `build_kb.py` | `kb_zh/phrases.py` |
| Wording common to all notes | `note()` and `research_depth()` in `build_kb.py` | `kb_zh/templates.py` |
| README and index pages | `make_readme()` and `make_index()` in `build_kb.py` | `kb_zh/pages.py` |

The root `README.md` is written by hand. Reading links are shared by both editions, so they need no translation.

### How keys work

- `NOTES` and `READING` use the slug alone, such as `03_major_debates`, because the file name supplies the directory.
- `RECENT_UPDATES` and `RECENT_SOURCES` use `directory/slug`.
- `SPECIAL` uses the slug without a directory. The slug `00_overview` exists in several directories, so an entry under it would appear in all of them.
- `TOPIC_SYSTEMS` and `TOPIC_DATASETS` match any slug that contains the key. The key `pose` therefore reaches every slug with that string in it. Check where a new key lands.

### Add or change something

1. Choose the right place. A fact that will still be true in two years goes into the topic text. A dated event goes into `kb_recent.py` with a source.
2. Edit the English source and add the source link.
3. Set `UPDATED` in `build_kb.py` to the date on which the sources were checked.
4. Edit the matching Chinese entry, following the term table in `scripts/kb_zh/GLOSSARY.md`.
5. Build and audit:

```bash
python3 scripts/build_kb.py      # writes the English edition
python3 scripts/build_kb_zh.py   # writes the Chinese edition
python3 scripts/check_kb.py      # audits both; add --urls to test external links
```

The Chinese builder stops if a translated entry or a table phrase is missing. The audit goes further. It compares headings, table rows, list items, links and formulas between the two languages, and reports broken internal links, uneven tables, developments without sources, notes without topic text, and pages that are older than their sources. It exits with an error code when it finds a problem, so it can run before each commit. It cannot tell whether a claim is true or a translation is good.

To add a note, put its slug in `STRUCTURE`, add its title to `kb_zh/titles.py`, and write topic text in both languages. A new directory also needs `DOMAIN` and `DOMAIN_FORMALISM` entries and their translations.

### Writing rules that the builders depend on

- Write inline formulas between backslash-parenthesis delimiters, and display formulas between backslash-bracket delimiters on lines of their own. The builder converts both to the form that GitHub renders. Keep formulas with a vertical bar out of tables.
- Use third-level headings and below, because the template supplies the second level.
- Do not type two "less than" signs in a row. The Chinese builder uses them as placeholders.
- Link to other notes with relative paths, such as `../12_meta/00_research_glossary.md`.
- When the period covered by the recent developments changes, edit the section heading in `recent_updates()` in `build_kb.py` and in `kb_zh/recent.py`.

### Evidence labels

| Wording | Meaning | Minimum source |
|---|---|---|
| Stated without qualifier | Measured result in a paper, or a fact anyone can check | Paper, dataset page, standard or filing |
| "Preprint" | Not yet peer-reviewed | arXiv page |
| "Company-reported" | The number comes from the seller or developer | Company page, with date |
| "Reported" | Known only through secondary coverage | Named outlet, to be replaced by a primary source |
| "Unverified" | No adequate source found | Keep only if readers will meet the claim elsewhere |

The A to D classes in [State of the Field](../10_frontier_2024_2026/00_state_of_the_field.md) grade how a capability was tested. These labels grade where a sentence comes from. A claim can need both.

### Checklist for one entry

- Open the primary source. Confirm title, date, venue and each number on that page.
- Record the task, robot, sensors, number of trials, success rule, and whether people intervened.
- Say what was held out: objects, scenes, tasks or robots.
- Add one limitation that the authors state, or one that the protocol implies.
- Look for a result that contradicts the claim and link it.
- Update notes that the entry makes outdated, including the [glossary](00_research_glossary.md) if a new term appears.

### Update cadence

- **Monthly:** scan arXiv and company releases for the VLA, world-model and industry notes. Add only results that change a conclusion.
- **After ICRA, RSS, CVPR, IROS and CoRL:** replace preprint labels with venues, and refresh the datasets and papers notes.
- **Every quarter:** recheck each entry marked "reported" or "unverified", and run the audit with `--urls`.
- **Every year:** freeze the yearly frontier note, start the next one, and review the maturity tables and the [backlog](03_research_questions_backlog.md).

When evidence overturns a statement, correct the topic text and keep a dated line in the recent developments that says what changed and why.
""",
    "03_research_questions_backlog": r"""
Each question names a minimal experiment and the result that should change your mind. Thresholds are proposals; fix your own before collecting data. "Points" means percentage points of success.

Sizes: **S** is one person for up to a month with public data, simulation or logged trials. **M** is two to four months with one robot and a few GPUs. **L** is six months or more with several robots, sites or large compute.

### Calibration and geometry

- **G1 (S). Do image-based policies need extrinsic calibration?** *Experiment:* rotate the external camera by 0, 1, 2, 5 and 10 degrees at test time and run 50 trials each for an RGB policy and a point-cloud policy with updated extrinsics. *Change of mind:* if the RGB policy loses under 5 points at 5 degrees, calibration matters less than this database claims. [Zhu et al.](https://arxiv.org/abs/2402.02500) saw losses at 5 degrees in simulation.
- **G2 (S). Can calibration be maintained without a target?** *Experiment:* nudge a fixed camera by 0.5-2 degrees at random times for a month, refine from arm motion alone, and check weekly against a target. *Change of mind:* if the held-out error stays below 2 mm, drop scheduled calibration.
- **G3 (M). Can feed-forward reconstruction replace a depth camera for grasping?** *Experiment:* give one grasp planner sensor depth, learned stereo, and [VGGT](https://arxiv.org/abs/2503.11651) scaled by the known arm geometry; 200 grasps each, one quarter on transparent objects. *Change of mind:* if VGGT is within 3 points on opaque objects and ahead on transparent ones, the depth camera is optional.
- **G4 (S). Is predicted depth uncertainty useful for refusing a grasp?** *Experiment:* rank logged grasps by uncertainty at the contact points and plot failure rate against the share of grasps kept. *Change of mind:* if rejecting the worst 20% removes less than 30% of failures, the uncertainty is not decision-relevant.

Background: [Camera Models and Calibration](../02_robot_perception_foundations/02_camera_models_calibration.md).

### Mapping and memory

- **M1 (M). How fast does an object map go stale in a lived-in home?** *Experiment:* scan three homes daily for 30 days and fit the half-life of each object category. *Change of mind:* if small objects stay put for two weeks at the median, periodic rebuilding is enough and probabilistic memory is unnecessary.
- **M2 (S). Does an explicit scene graph beat a long-context video model for object search?** *Experiment:* 100 queries on the same recorded tours, with equal answer delay, scored by SPL. *Change of mind:* if the video model matches the graph, graph building is overhead for this task.
- **M3 (S). Do learned place descriptors reduce false loop closures in repetitive buildings?** *Experiment:* compare with a bag-of-words baseline at equal recall on corridors and warehouses, with the same geometric check. *Change of mind:* if false closures per kilometer do not halve, invest in the geometric check.
- **M4 (M). Can a Gaussian splat map support collision checking?** *Experiment:* test 1,000 planned arm motions against a splat map, a TSDF and a laser scan. *Change of mind:* if the splat map misses no more collisions than the TSDF at equal compute, one map can serve rendering and planning.

Background: [Scene Memory](../05_multimodal_perception/05_documentation_of_scene_memory.md).

### Recognition and grounding

- **R1 (S). Can open-vocabulary detectors say that an object is absent?** *Experiment:* query 200 scenes, half without the object, and tune one threshold on other scenes. *Change of mind:* if false accepts stay under 5% at 90% recall, a separate verification step is unnecessary.
- **R2 (S). Which offline metric predicts grasp success?** *Experiment:* for 500 logged grasps, correlate success with mask IoU, boundary error, depth error at contact and pose error. *Change of mind:* if mask IoU predicts best, ordinary segmentation benchmarks are good proxies after all.
- **R3 (M). Do VLMs choose functional grasps or merely visible ones?** *Experiment:* 15 tools, each with a use and a handover instruction, compared with a geometric planner and a part-labeled oracle. *Change of mind:* if the VLM comes within 5 points of the oracle, part-level affordance training is redundant.

Background: [Open-Vocabulary Robot Perception](../05_multimodal_perception/04_open_vocabulary_robot_perception.md).

### Contact and touch

- **T1 (M). At what clearance does touch start to matter?** *Experiment:* insertion at 2, 1, 0.5 and 0.2 mm with a compliant arm, with and without touch, 100 trials per cell. *Change of mind:* if the two curves overlap down to 0.2 mm, compliance is enough.
- **T2 (S). Do published visuotactile policies use touch?** *Experiment:* feed released checkpoints a touch recording from another trial. *Change of mind:* if success holds for most of them, reported gains come from something else, such as extra parameters.
- **T3 (M). Do tactile policies survive a sensor swap?** *Experiment:* train on one sensor unit, test on five others, then retest after 5,000 contacts. *Change of mind:* if the loss is under 5 points, variation between units does not block shared tactile datasets.

Background: [Visuotactile Learning](../05_multimodal_perception/02_visuotactile_learning.md).

### Policies and action generation

- **P1 (S). Do generative action heads need multimodal data to win?** *Experiment:* build a task with one, two or four equally valid solutions, and compare regression, two-step and flow heads on one backbone. *Change of mind:* if regression keeps up at four solutions, choose heads by delay alone. See [Pan et al.](https://arxiv.org/abs/2512.01809).
- **P2 (S). Is there one good chunk length?** *Experiment:* sweep the executed length from 0.1 to 1 s while adding delay and pushing the object mid-motion. *Change of mind:* if one setting stays within 3 points of the best everywhere, adaptive chunking is not worth building.
- **P3 (M). Do VLAs follow the instruction or the scene?** *Experiment:* put two plausible targets in view, ask for the less usual one, and repeat with wrong instructions. *Change of mind:* if success on the usual target is the same with a wrong instruction, the language input is ignored.
- **P4 (M). How many recovery demonstrations are best?** *Experiment:* keep operator hours fixed and vary the share of recovery data over 0, 10, 25 and 50%; score success after an induced slip. *Change of mind:* if no share helps, use corrections during autonomous runs instead.
- **P5 (L). Is cross-embodiment gain due to actions or to images?** *Experiment:* co-train with other robots' data, once with their actions and once with the actions masked. *Change of mind:* if both help equally, buy scene diversity, not robot diversity.

Background: [Diffusion Policy and Action Generation](../06_vla_and_embodied_foundation_models/06_diffusion_policy_and_action_generation.md).

### World models

- **W1 (M). Do video world models predict failure?** *Experiment:* condition on 300 recorded actions that missed by 1-3 cm and score the predicted outcome blind. *Change of mind:* if fewer than 10% of real failures are shown as successes, imagined rollouts can screen actions.
- **W2 (M). Can imagined rollouts rank strong policies?** *Experiment:* rank eight policies with real success above 70% in the model and on the robot. *Change of mind:* if the rank correlation exceeds 0.8, use the model for selection; below 0.5, use it only for debugging.
- **W3 (M). What limits video-then-inverse-dynamics control: the video or the inverse model?** *Experiment:* replace the generated future with a real recorded one. *Change of mind:* if success rises by less than 10 points, improve the inverse model first.

Background: [World Models for Robotics](../06_vla_and_embodied_foundation_models/05_world_models_for_robotics.md).

### Data and simulation

- **D1 (M). What is the exchange rate between simulated and real data?** *Experiment:* for one rigid and one deformable task, find the number of simulated demonstrations that matches 50, 100 and 200 real ones. *Change of mind:* if the rate is similar for both tasks, simulating soft contact is less of a barrier than assumed.
- **D2 (S). Is a new scene worth more than a new object?** *Experiment:* take logged data with both factors, and train on equal-sized subsets that vary one or the other. *Change of mind:* if the two are equal, collect whichever is cheaper. See [Lin et al.](https://arxiv.org/abs/2410.18647).
- **D3 (L). Does human video help when contact force matters?** *Experiment:* add 0, 10, 50 and 200 hours of egocentric video to a fixed robot dataset, and test wiping and insertion next to pick-and-place. *Change of mind:* if contact tasks gain as much as pick-and-place, missing force data is not the limit.
- **D4 (S). How much benchmark success is memorized?** *Experiment:* on a saturated simulation suite, shift object positions beyond the training range and paraphrase instructions. *Change of mind:* if top policies lose under 10 points, saturation reflects skill.

Background: [Robot Data Bottleneck](../07_data_simulation_and_training/01_robot_data_bottleneck.md).

### Evaluation and deployment

- **E1 (S). How many published comparisons survive a confidence interval?** *Experiment:* recompute intervals for the main claim in 100 recent papers that report trial counts. *Change of mind:* if over 70% remain significant, small samples are not the main problem.
- **E2 (M). Does a checkpoint perform the same in another laboratory?** *Experiment:* run one policy on three [DROID](https://droid-dataset.github.io/) setups with shared objects, 100 trials each. *Change of mind:* if the spread between sites is smaller than between policies, single-site results can be trusted.
- **E3 (M). How early can a robot tell that it is about to fail?** *Experiment:* train a detector on policy features and measure warning time at one false alarm per hour. *Change of mind:* if the median warning exceeds 2 s, asking for help is a practical safety layer.
- **E4 (M). Is the failure rate constant over a week?** *Experiment:* eight hours a day for five days, logging every intervention by cause. *Change of mind:* if the hourly rate stays within its interval, short tests extrapolate to long runs.
- **E5 (S). Can a VLM replace a human judge of success?** *Experiment:* label 1,000 clips blind, one third of them near misses. *Change of mind:* if agreement on near misses matches that between two people, automatic scoring is safe to use.
- **E6 (S). Does jitter hurt more than constant delay?** *Experiment:* give a policy a constant 80 ms delay, then a variable delay with the same mean. *Change of mind:* if success is equal, reduce average delay first.

Background: [Evaluation and Benchmarks](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md), [Compute, Latency and Deployment](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md).

### How to pick one

Start with an S question whose answer would change what you build next. Do a power calculation before the first trial: separating 60% from 80% takes about 80 trials per arm, and 80% from 90% about 200. Write down the threshold, the exclusion rules and the person who scores the trials. Report the result either way, and add it to this page.
""",
}

READING = {
    "00_research_glossary": [
        ("Modern Robotics: Mechanics, Planning, and Control (Lynch and Park)", "https://hades.mech.northwestern.edu/index.php/Modern_Robotics"),
        ("REP 105: Coordinate Frames for Mobile Platforms (ROS)", "https://reps.openrobotics.org/rep-0105/"),
        ("A micro Lie theory for state estimation in robotics, 2018", "https://arxiv.org/abs/1812.01537"),
        ("Camera Calibration and 3D Reconstruction (OpenCV documentation)", "https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html"),
        ("On Evaluation of Embodied Navigation Agents (defines SPL), 2018", "https://arxiv.org/abs/1807.06757"),
        ("A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning (DAgger), AISTATS 2011", "https://arxiv.org/abs/1011.0686"),
        ("World Action Models are Zero-shot Policies (DreamZero), 2026", "https://arxiv.org/abs/2602.15922"),
    ],
    "01_reading_path_for_phd_student": [
        ("State Estimation for Robotics, 2nd ed. (Barfoot), 2024", "https://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser24.pdf"),
        ("Computer Vision: Algorithms and Applications, 2nd ed. (Szeliski)", "https://szeliski.org/Book/"),
        ("Robotic Manipulation: Perception, Planning, and Control (Tedrake, MIT course notes)", "https://manipulation.csail.mit.edu/"),
        ("Deep Reinforcement Learning (UC Berkeley CS 185/285)", "https://rail.eecs.berkeley.edu/deeprlcourse/"),
        ("LeRobot documentation", "https://huggingface.co/docs/lerobot/index"),
        ("SO-101 low-cost arm: assembly and calibration guide", "https://huggingface.co/docs/lerobot/so101"),
    ],
    "02_how_to_update_this_database": [
        ("Robot Learning as an Empirical Science: Best Practices for Policy Evaluation, 2024", "https://arxiv.org/abs/2409.09491"),
        ("arXiv API user manual", "https://info.arxiv.org/help/api/user-manual.html"),
        ("Writing mathematical expressions (GitHub documentation)", "https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/writing-mathematical-expressions"),
    ],
    "03_research_questions_backlog": [
        ("Is Your Imitation Learning Policy Better than Mine? Policy Comparison with Near-Optimal Stopping, RSS 2025", "https://arxiv.org/abs/2503.10966"),
        ("Robot Learning as an Empirical Science: Best Practices for Policy Evaluation, 2024", "https://arxiv.org/abs/2409.09491"),
        ("AutoEval: Autonomous Evaluation of Generalist Robot Manipulation Policies in the Real World, 2025", "https://arxiv.org/abs/2503.24278"),
        ("Point Cloud Matters: Rethinking the Impact of Different Observation Spaces on Robot Learning, NeurIPS 2024", "https://arxiv.org/abs/2402.02500"),
        ("Data Scaling Laws in Imitation Learning for Robotic Manipulation, 2024", "https://arxiv.org/abs/2410.18647"),
        ("DROID: A Large-Scale In-The-Wild Robot Manipulation Dataset, 2024", "https://arxiv.org/abs/2403.12945"),
    ],
}
