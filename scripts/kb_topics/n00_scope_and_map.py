"""Topic notes and reading lists for 00_scope_and_map."""

NOTES = {
    "00_overview": r"""
### The question behind this database

A robot has sensors and must change something in the world. Robotics computer vision (robotics CV) asks what must be estimated from sensor data, how accurately, and how fast, so that a controller can finish a physical task. The 97 notes are organized around that question. This page gives the shared frame: the ways vision connects to action, the error budget that decides whether the connection works, and the route through the directories.

### Three interfaces between vision and action

| Interface | What vision hands over | Examples | Typical failure |
|---|---|---|---|
| Explicit state | Object pose, grasp pose, map, free space | [FoundationPose](https://arxiv.org/abs/2312.08344), [AnyGrasp](https://arxiv.org/abs/2212.08333), [ORB-SLAM3](https://arxiv.org/abs/2007.11898) | A wrong or stale estimate is passed on without warning |
| Learned intermediate | Keypoints, value maps, pick and place heatmaps | [CLIPort](https://arxiv.org/abs/2109.12098), [VoxPoser](https://arxiv.org/abs/2307.05973) | The intermediate omits a variable the task needs, such as force |
| End-to-end policy | Pixels go in and an action chunk comes out | [ACT](https://arxiv.org/abs/2304.13705), [Diffusion Policy](https://arxiv.org/abs/2303.04137), [π0.5](https://arxiv.org/abs/2504.16054) | The policy drifts outside its training data and the cause is hard to locate |

Explicit state suits measurable geometry, hard safety limits and tasks with a CAD model or a map. End-to-end policies suit contact, cloth and other states that nobody can write down. Many deployed systems mix the two: a learned model chooses the target, and a planner or a compliant controller executes under limits.

### An error budget decides what vision must deliver

For a point at distance \(d\) from the camera, a first estimate of the position error at the gripper is

\[
\|\delta p\| \approx \sqrt{(d\,\delta\theta)^2 + \delta t^2 + \sigma_z^2 + (v\,\tau)^2},
\qquad \sigma_z \approx \frac{z^2}{f B}\,\sigma_d .
\]

Here \(\delta\theta\) and \(\delta t\) are the rotation and translation errors of the camera-to-robot calibration, \(\sigma_z\) is the stereo depth noise at depth \(z\) for focal length \(f\) (pixels), baseline \(B\) and disparity noise \(\sigma_d\), \(v\) is the object speed, and \(\tau\) is the delay from exposure to motion. The square root assumes independent errors. The delay term is a bias that prediction can partly remove.

A worked example with a wrist-sized stereo camera at 0.8 m:

- A calibration rotation error of 0.5 degrees gives 7 mm.
- With \(f = 640\) pixels, \(B = 50\) mm and \(\sigma_d = 0.1\) pixels, depth noise is 2 mm. Add 2 mm of translation error.
- Static object: about 7.5 mm in total. An 85 mm gripper closing on a 60 mm object has 12.5 mm of margin per side, so the grasp usually works.
- Object moving at 0.2 m/s with 100 ms of delay: 20 mm from delay alone and 21 mm in total. The grasp fails until the delay is cut or predicted.
- Peg insertion with 0.5 mm clearance: no open-loop vision system in this budget is good enough. [IndustReal](https://arxiv.org/abs/2305.17110) reports 83-99% real-world success over 600 trials at clearances of 0.5-0.6 mm with an ordinary RGB-D camera and arm. Vision only finds the parts; a contact policy trained in simulation handles the insertion.

The dominant term changes with the task: calibration for static picking, delay for moving targets, contact control for assembly. Improving a detector does nothing for the last two.

### What the evidence supports so far

- **Vision benchmarks predict robot performance weakly.** In a study of 15 pretrained models, [Burns et al.](https://arxiv.org/abs/2312.12444) found that ImageNet accuracy was a poorer predictor of robust manipulation than emergent segmentation ability. [VC-1](https://arxiv.org/abs/2303.18240) found no pretrained representation that wins on all 17 of its control tasks.
- **Diversity beats volume.** In more than 15,000 real rollouts, [Lin et al.](https://arxiv.org/abs/2410.18647) found that generalization grows roughly as a power law in the number of environments and objects. Extra demonstrations in the same environment soon stop helping.
- **Generalization is brittle.** On [THE COLOSSEUM](https://arxiv.org/abs/2402.08191), changing one factor such as lighting or distractors cut success by 30-50%, and several at once by at least 75%.
- **Reliability is the least measured quantity.** See [State of the Field](../10_frontier_2024_2026/00_state_of_the_field.md) for a breakdown by task.

### How the directories fit together

- **Where is everything?** [Foundations](../02_robot_perception_foundations/00_robot_perception_overview.md) and [3D understanding](../04_3d_and_spatial_understanding/00_overview.md).
- **What is it and what can be done with it?** [Core tasks](../03_core_robotics_cv_problems/00_task_map.md) and [multimodal perception](../05_multimodal_perception/00_overview.md).
- **What should the robot do next?** [VLA and foundation models](../06_vla_and_embodied_foundation_models/00_overview_roadmap.md) and [manipulation, navigation and control](../08_manipulation_navigation_and_control/00_overview.md).
- **Where does the data come from, and does the system work?** [Data, simulation and training](../07_data_simulation_and_training/00_overview.md).
- **On which machine?** [Platforms and hardware](../09_robot_platforms_and_hardware/00_overview.md).
- **What is changing?** [History](../01_history/00_timeline_overview.md), the frontier notes, and the [reading path](../12_meta/01_reading_path_for_phd_student.md), which gives an order for studying all of this.

Read [What Counts as Robotics CV](01_what_counts_as_robotics_cv.md) next for the boundary of the field, the [Field Map](02_field_map.md) for its parts, and [Major Debates](03_major_debates.md) for what is still disputed.
""",
    "01_what_counts_as_robotics_cv": r"""
### A working definition

Robotics CV is the part of computer vision whose output is consumed by a physical action and whose input is changed by that action. Two consequences follow. The output has units and a coordinate frame, because a motor command needs them. The data distribution depends on the robot's own behavior, because each action determines the next image.

### Four tests

A paper, dataset or product belongs in this database when it passes at least three of these tests.

1. **Consumer.** Does a planner, controller or policy use the output? Name the module and the variable it reads.
2. **Frame and time.** Is the output tied to a metric frame and a timestamp, or produced fast enough for the loop that uses it?
3. **Feedback.** Do the robot's motions or contacts change later observations, and does the method or its evaluation account for that?
4. **Consequence.** Is an error scored by what it causes, such as a missed grasp, a collision or a detour, in addition to label accuracy?

### Verdicts on borderline topics

| Topic | Verdict | Reason |
|---|---|---|
| ImageNet classification, image generation | Out | No consumer, frame or feedback. Relevant only as pretraining |
| Segmentation and tracking models such as [SAM 2](https://arxiv.org/abs/2408.00714) | Adjacent | General tools. They enter when a grasp, map or policy uses the mask and the result is measured |
| 6D pose on the [BOP](https://bop.felk.cvut.cz/home/) datasets | In | Metric output made for grasping and assembly, although BOP itself scores pose error offline |
| Visual SLAM and odometry | In | The robot's own motion creates the signal, and navigation consumes the pose |
| Feed-forward reconstruction such as [VGGT](https://arxiv.org/abs/2503.11651) | Adjacent, moving in | Gives cameras, depth and tracks in one pass. Metric scale and uncertainty must still be supplied for control |
| Human video for learning, as in [EgoMimic](https://arxiv.org/abs/2410.24221) | In | Human hand motion is used as action data for a robot policy |
| Legged locomotion from joint sensing alone | Out | No vision. [Perceptive locomotion](https://arxiv.org/abs/2201.08117), which fuses terrain maps with joint sensing, is in |
| Vision-language-action policies | In | Pixels to motor commands is the most direct coupling |
| Autonomous driving | Adjacent | Passes all four tests, but has its own datasets, regulation and literature. Covered here only where methods transfer |
| Video question answering | Out by default | Passes only if the answer is a location or decision that a robot then executes |

### Three levels of claim

Most disagreements about whether a result matters come from mixing levels.

- **Component claim:** "the pose error is 3 mm." Evidence: an offline benchmark with a stated frame, sensor and object set.
- **Interface claim:** "with this pose, the grasp planner succeeds more often." Evidence: the same downstream module run with the old and the new estimate, and with a ground-truth estimate as the upper bound.
- **System claim:** "the robot tidies unseen kitchens." Evidence: autonomous trials in places that were not used in development.

A component claim cannot stand in for a system claim. [Gervet et al.](https://arxiv.org/abs/2212.00922) give the clearest example. For finding objects in six unfamiliar homes, an end-to-end policy that reached 77% success in simulation fell to 23% on the robot, while a modular method reached 90%. The authors name two causes: the image gap between simulation and reality, and error modes that differ between the two.

### Why a high score on a vision benchmark can mislead

- **The average hides the case that matters.** Average precision pools easy and hard instances. A robot meets the one object in front of it, often transparent, cropped or 90% occluded by its own gripper.
- **The tolerance differs.** A box with intersection over union of 0.75 counts as correct at a common detection threshold. For a 60 mm object, that overlap allows a sideways error of about 9 mm, enough to break a tight grasp.
- **Pretraining for robots needs its own test.** [Burns et al.](https://arxiv.org/abs/2312.12444) found that representations built for manipulation did not reliably keep working under small changes in lighting and texture. [Silwal et al.](https://arxiv.org/abs/2310.02219) found the reassuring opposite for relative ranking: which representation is better in simulation generally agrees with which is better on real robots.

### Neighbors and how to tell them apart

- **Computer vision** optimizes prediction on a fixed dataset. Its methods arrive here as components.
- **State estimation** supplies filtering, observability and covariance. Robotics CV inherits its standards for metric claims.
- **Robot learning** studies policies in general, including those without images. The overlap is visuomotor learning.
- **Control** defines what accuracy and delay are tolerable. It sets the specification that perception must meet.

### Using the definition

For a new paper, write one sentence of the form "module M reads variable X in frame F every T milliseconds, and an error of size E causes failure K." If the sentence cannot be completed from the paper, treat the work as general vision and cite it only as a component. For an investment review, ask the company to fill in the same sentence for its own product. The [Field Map](02_field_map.md) lists the variables and metrics per subfield, and [Failure Modes](../03_core_robotics_cv_problems/10_failure_modes_in_robot_perception.md) lists the consequences.
""",
    "02_field_map": r"""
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
""",
    "03_major_debates": r"""
Each entry gives the strongest case on both sides, the best available evidence, and the experiment that would change minds. Results are author-reported unless noted.

### 1. Modular pipeline or end-to-end policy?

- **For modular.** Modules can be tested, reused without task data, and bounded by a planner. [Gervet et al.](https://arxiv.org/abs/2212.00922) searched for objects in six unfamiliar homes: a modular learned system succeeded 90% of the time, while an end-to-end policy fell from 77% in simulation to 23% on the robot. [OK-Robot](https://arxiv.org/abs/2401.12202) reached 58.5% on pick-and-drop in ten homes with no training.
- **For end-to-end.** Nobody can write down the state of a half-folded shirt. [ACT](https://arxiv.org/abs/2304.13705) learned tasks such as slotting a battery at 80-90% success from ten minutes of demonstrations, and [π0.5](https://arxiv.org/abs/2504.16054) carried out multi-stage cleaning in homes absent from its training data.
- **What would settle it.** One robot, one set of unseen homes and one data budget, with each side tuning its own system and logging the cause of every failure. The answer probably splits by task: modular for navigation, learned for contact.

### 2. Explicit 3D input or RGB images?

- **For 3D.** Depth removes viewpoint ambiguity. Across 125 simulated tasks, [Zhu et al.](https://arxiv.org/abs/2402.02500) found that point clouds often beat RGB and RGB-D, including under changed viewpoints. [DP3](https://arxiv.org/abs/2403.03954) handled most of 72 simulated tasks with ten demonstrations each.
- **For RGB.** Depth sensors fail on glass, shiny metal and thin parts, and most large robot datasets and pretrained encoders are RGB. [OpenVLA](https://arxiv.org/abs/2406.09246) and π0.5 generalize from images alone, and [RoboArena](https://arxiv.org/abs/2506.18123) evaluators observed that current image-based policies cope with varied viewpoints and backgrounds.
- **What would settle it.** A data-scaling curve for matched 2D and 3D policies on real robots, evaluated at new camera poses. If the 3D advantage shrinks to zero as data grows, 3D is a sample-efficiency tool.

### 3. Simulation or real demonstrations?

- **For simulation.** Labels and resets are free. Locomotion is largely solved this way: a controller trained in simulation took ANYmal on a [2.2 km mountain hike without a fall](https://arxiv.org/abs/2201.08117). [IndustReal](https://arxiv.org/abs/2305.17110) transferred assembly at 83-99% success over 600 trials.
- **For real data.** Contact with soft or varied household objects is hard to simulate, and scenes are costly to build. [Lin et al.](https://arxiv.org/abs/2410.18647) reached about 90% success in new environments with 32 real environments and 50 demonstrations in each.
- **Current synthesis.** [Co-training](https://arxiv.org/abs/2503.24361) on both improved real performance by 38% on average.
- **What would settle it.** An exchange rate: how many simulated hours replace one real hour at equal real success, reported per task class.

### 4. Does human video teach robots to act?

- **For.** Human video is cheap and varied. [EgoMimic](https://arxiv.org/abs/2410.24221) found one extra hour of hand data more valuable than one extra hour of robot data. [Kareer et al.](https://arxiv.org/abs/2512.22414) report that transfer from human video appears once robot pretraining is diverse enough, nearly doubling performance on settings seen only in human data.
- **Against.** Video carries no forces and the wrong hand. [Burns et al.](https://arxiv.org/abs/2312.12444) found that encoders pretrained on manipulation video did not reliably survive small changes in lighting or texture. The positive results also depend on hand tracking or large robot datasets.
- **What would settle it.** An ablation with a fixed robot dataset, adding human video in steps, tested on contact-heavy tasks as well as pick-and-place.

### 5. More demonstrations or learning from experience?

- **For demonstrations.** Imitation is stable and predictable. Success rises with the diversity of data, and [TRI](https://arxiv.org/abs/2507.05331) found in blind trials that multitask pretraining cuts the task data needed by a factor of 3-5.
- **For experience.** Demonstrations contain few failures, so policies do not learn to recover. [π\*0.6](https://arxiv.org/abs/2511.14759) used autonomous attempts and corrections to roughly halve failure rates on its hardest tasks. [HIL-SERL](https://arxiv.org/abs/2410.21845) reached near-perfect success on single tasks after 1-2.5 hours of real-robot reinforcement learning.
- **What would settle it.** Equal operator hours spent on either new demonstrations or corrected attempts, compared by failure rate above 95% success, where the two should differ most.

### 6. Why do diffusion and flow policies work?

- **Standard view.** They represent several valid actions at once, where regression averages them. [Diffusion Policy](https://arxiv.org/abs/2303.04137) improved on earlier methods by 46.9% on average over 12 tasks.
- **Challenge.** [Pan et al.](https://arxiv.org/abs/2512.01809) find that the gain comes from iterative computation with intermediate supervision. Their two-step regression policy matches flow policies on common benchmarks.
- **What would settle it.** Tasks with measured multimodality, comparing one-step, few-step and generative heads with the same backbone. The practical stake is inference delay.

### 7. Is touch necessary?

- **For.** The gripper hides the contact. [3D-ViTac](https://arxiv.org/abs/2410.24091) and [Reactive Diffusion Policy](https://arxiv.org/abs/2503.02881) outperform vision-only baselines on fragile and contact-rich tasks. In [Amazon's stowing robot](https://arxiv.org/abs/2505.04572), contact measurements cut the average bias in estimated free space from 36 mm to 0.15 mm, although the spread stayed near 35-40 mm.
- **Against.** Tactile skins wear out and vary between units. ACT slots batteries with cameras only, and IndustReal deliberately avoided force/torque sensors because of cost, noise and fragility.
- **What would settle it.** The same policy with touch removed and with touch replaced by a recording from another trial, tested over thousands of contacts so that sensor wear is included.

### 8. Can simulated evaluation replace real trials?

- **For.** [SIMPLER](https://arxiv.org/abs/2405.05941) shows strong correlation between simulated and real policy performance on common setups, and [THE COLOSSEUM](https://arxiv.org/abs/2402.08191) finds that perturbations in simulation and reality have correlated effects (R² of 0.614).
- **Against.** Gervet et al. found that failure causes differ between simulation and reality. A correlation measured on weak policies may not hold among strong ones, where the ranking matters.
- **What would settle it.** Preregistered simulator predictions of rankings among policies above 80% real success, checked by blind trials in the style of RoboArena.

### Related debates with their own notes

[Generalist versus Specialist](../06_vla_and_embodied_foundation_models/07_generalist_vs_specialist.md) and [World Model versus VLA](../10_frontier_2024_2026/05_world_model_vs_vla.md) are treated separately. Two points are close to settled: learned visual features beat hand-designed ones for recognition, and hard safety limits belong in a separate verified layer whatever the policy.
""",
}

READING = {
    "00_overview": [
        ("Robotic Manipulation: Perception, Planning, and Control (Tedrake, MIT course notes)", "https://manipulation.csail.mit.edu/"),
        ("Data Scaling Laws in Imitation Learning for Robotic Manipulation, 2024", "https://arxiv.org/abs/2410.18647"),
        ("What Makes Pre-Trained Visual Representations Successful for Robust Manipulation?, 2023", "https://arxiv.org/abs/2312.12444"),
        ("THE COLOSSEUM: A Benchmark for Evaluating Generalization for Robotic Manipulation, RSS 2024", "https://arxiv.org/abs/2402.08191"),
        ("IndustReal: Transferring Contact-Rich Assembly Tasks from Simulation to Reality, RSS 2023", "https://arxiv.org/abs/2305.17110"),
    ],
    "01_what_counts_as_robotics_cv": [
        ("Navigating to Objects in the Real World, 2022", "https://arxiv.org/abs/2212.00922"),
        ("Where are we in the search for an Artificial Visual Cortex for Embodied Intelligence? (VC-1), 2023", "https://arxiv.org/abs/2303.18240"),
        ("What do we learn from a large-scale study of pre-trained visual representations in sim and real environments?, 2023", "https://arxiv.org/abs/2310.02219"),
        ("The Unsurprising Effectiveness of Pre-Trained Vision Models for Control, ICML 2022", "https://arxiv.org/abs/2203.03580"),
        ("BOP: Benchmark for 6D Object Pose Estimation", "https://bop.felk.cvut.cz/home/"),
    ],
    "02_field_map": [
        ("Computer Vision: Algorithms and Applications, 2nd ed. (Szeliski)", "https://szeliski.org/Book/"),
        ("Robotic Manipulation: Perception, Planning, and Control (Tedrake, MIT course notes)", "https://manipulation.csail.mit.edu/"),
        ("On Evaluation of Embodied Navigation Agents (defines SPL), 2018", "https://arxiv.org/abs/1807.06757"),
        ("BOP Challenge 2024 on Model-Based and Model-Free 6D Object Pose Estimation, 2025", "https://arxiv.org/abs/2504.02812"),
        ("OK-Robot: What Really Matters in Integrating Open-Knowledge Models for Robotics, 2024", "https://arxiv.org/abs/2401.12202"),
        ("VGGT: Visual Geometry Grounded Transformer, CVPR 2025", "https://arxiv.org/abs/2503.11651"),
    ],
    "03_major_debates": [
        ("Navigating to Objects in the Real World, 2022", "https://arxiv.org/abs/2212.00922"),
        ("Point Cloud Matters: Rethinking the Impact of Different Observation Spaces on Robot Learning, NeurIPS 2024", "https://arxiv.org/abs/2402.02500"),
        ("Sim-and-Real Co-Training: A Simple Recipe for Vision-Based Robotic Manipulation, 2025", "https://arxiv.org/abs/2503.24361"),
        ("Emergence of Human to Robot Transfer in Vision-Language-Action Models, 2025", "https://arxiv.org/abs/2512.22414"),
        ("A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation, 2025", "https://arxiv.org/abs/2507.05331"),
        ("Much Ado About Noising: Dispelling the Myths of Generative Robotic Control, 2025", "https://arxiv.org/abs/2512.01809"),
        ("Stow: Robotic Packing of Items into Fabric Pods, 2025", "https://arxiv.org/abs/2505.04572"),
        ("Evaluating Real-World Robot Manipulation Policies in Simulation (SIMPLER), 2024", "https://arxiv.org/abs/2405.05941"),
    ],
}
