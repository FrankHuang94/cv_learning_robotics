"""Topic notes and reading lists for 08_manipulation_navigation_and_control."""

NOTES = {
    "00_overview": r"""
### The control stack as nested loops

A robot closes several loops at once. Each inner loop should be clearly faster than the one around it (a common rule is 5 to 10 times), so that the outer loop can treat the inner one as already settled. Camera information enters in the middle and upper layers.

| Layer | Typical rate | What it decides | What it needs to perceive |
|---|---|---|---|
| Joint torque and impedance | 400 Hz to 1 kHz | Motor torques that track a pose, velocity or force | Encoders, joint torque, wrist force |
| Learned policy or visual servo | 10 to 200 Hz | Next joint or gripper targets | Low-latency images, hand-to-object pose |
| Local planner | 5 to 20 Hz | Collision-free motion for the next few seconds | Nearby geometry, moving obstacles |
| Semantic model or VLA backbone | 1 to 10 Hz | Current subgoal | Which objects, which instruction, which stage |
| Task planner | On events | Order of skills, recovery | Object relations, result of the last step |

Published systems fit this pattern:

- [Franka's control interface](https://frankarobotics.github.io/docs/overview.html) exchanges commands and state at 1 kHz.
- [HIL-SERL](https://arxiv.org/abs/2410.21845) sends 10 Hz setpoints to a 1 kHz impedance controller.
- [Diffusion Policy](https://arxiv.org/abs/2303.04137) predicts 10 Hz commands and interpolates them to 125 Hz.
- [Legged locomotion from egocentric depth](https://arxiv.org/abs/2211.07638) uses a camera frame about every 100 ms, a 50 Hz policy and a 400 Hz joint controller.
- [Helix](https://www.figure.ai/news/helix) runs a semantic model at 7 to 9 Hz and an action model at 200 Hz (company-reported, February 2025).

### What fixes the rate of each layer

Motion during the sensing delay turns directly into position error:

\[
e_{\text{stale}} \approx v_{\text{rel}}\,\tau, \qquad \tau = t_{\text{capture}} + t_{\text{inference}} + t_{\text{actuation}}
\]

With \(\tau = 150\) ms, an arm moving at 0.25 m/s is 38 mm away from where the image says it is. At 2 cm/s the error is 3 mm. This is why arms slow down before contact. A mobile base at 1 m/s accumulates 15 cm, which many navigation tasks tolerate.

Contact sets a stricter limit. If the effective stiffness is \(10^4\) N/m and the arm advances at 2 cm/s, a 100 ms visual delay adds 2 mm of penetration and 20 N of force. Force therefore has to be regulated below the vision loop, by impedance control or by a fast tactile loop.

### Where manipulation and navigation differ

| Property | Manipulation | Navigation |
|---|---|---|
| Role of contact | Contact is the goal | Contact is avoided, except at feet and wheels |
| Useful accuracy | 1 to 10 mm, below 1 mm for tight insertion | 5 to 25 cm |
| Frame that matters | Object relative to gripper | Robot relative to map and to nearby obstacles |
| Extent of the world model | Under 1 m, seconds to minutes | Tens of metres, minutes to months |
| Dominant error sources | Occlusion by the hand, depth on shiny parts, slip | Drift, outdated map, moving people |
| Usual metric | Success over repeated trials, cycle time | Success, path efficiency (SPL), collisions |

The [default Nav2 parameters](https://raw.githubusercontent.com/ros-navigation/navigation2/main/nav2_bringup/params/nav2_params.yaml) show the navigation scale: 5 cm map cells, a 25 cm goal tolerance, a 20 Hz controller, a local costmap at 5 Hz and a global one at 1 Hz. No comparable default exists for manipulation, because the tolerance depends on the task.

### The hand-over inside mobile manipulation

A base that stops within 25 cm of its goal leaves the arm with a 25 cm error to absorb. [Mobile ALOHA](https://arxiv.org/abs/2401.02117) measured more than 10 cm of error when replaying base motions for a 180-degree turn of 1 m radius, and every open-loop replay of its tasks failed. The standard remedy has three steps: stop or slow the base, estimate the target again in the camera or gripper frame, then move the arm relative to that estimate.

Chained errors are visible in whole-system tests:

- [OK-Robot](https://arxiv.org/abs/2401.12202) (2024) completed 58.5% of pick-and-drop tasks in 10 real homes and 82.4% after clutter was removed. Manipulation caused more failures than navigation.
- The [HomeRobot](https://arxiv.org/abs/2306.11565) reinforcement learning baseline (2023) found the object in 70% of 20 real episodes, picked it up in 45%, and finished 20%.

### What is settled and what is contested

It is settled that torque or impedance control sits underneath vision, that geometric navigation with maps is dependable indoors, and that contact cannot be handled at camera rate alone.

Two questions remain open. The first is where a learned model should stop: at subgoals in language, at waypoints, or at joint targets. The second is whether explicit geometric state is still needed between perception and action once enough robot data is available.

### Where to read next

- Tolerances by phase of a manipulation: [Perception for Manipulation](01_perception_for_manipulation.md)
- Maps, costmaps and learned navigation: [Perception for Mobile Navigation](02_perception_for_mobile_navigation.md)
- Delay, stability and safety filters: [Closed Loop Robot Vision](07_closed_loop_robot_vision.md)
- Timing on real hardware: [Compute, Latency and Deployment](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md)
""",
    "01_perception_for_manipulation": r"""
### Phases and what each must know

One pick-and-place passes through phases with very different perception needs. The accuracy column gives working estimates for hand-sized objects and a parallel-jaw gripper. The real tolerance follows from the task, for example half of the gap between gripper opening and object width.

| Phase | Question for perception | Working accuracy | Typical source |
|---|---|---|---|
| Search | Which object, and is it hidden? | 2 to 5 cm | Scene camera, open-vocabulary detector |
| Approach | Where are the obstacles? | 1 to 2 cm | Scene depth, point cloud |
| Pre-contact | Where is the grasp in the gripper frame? | 2 to 5 mm, a few degrees | Wrist camera, refined object pose |
| Contact | Did the fingers touch, and is the object slipping? | Force threshold within tens of ms | Gripper current, force/torque, tactile |
| Transport | How does the object sit in the hand? | 5 to 10 mm | In-hand view, joint encoders |
| Place or insert | Where is the held part relative to its target? | 5 mm on a shelf, the clearance for insertion | Wrist camera, then force |
| Verify | Did the intended change happen? | Yes or no, with few false positives | Any unobstructed view |

[kPAM](https://arxiv.org/abs/1903.06684) shows how sharply tolerance decides success. The same keypoint pipeline hung regular mugs on a rack in 100% of trials and small-handled mugs in 50%, where the total error allowed was about 1 to 1.5 cm. The authors blame object motion while the fingers close, an error that arises after the last image.

### Error budget

Independent errors add in quadrature:

\[
\sigma_{\text{total}}^2 = \sigma_{\text{calib}}^2 + \sigma_{\text{pose}}^2 + \sigma_{\text{grasp}}^2 + \sigma_{\text{robot}}^2
\]

With 2 mm from calibration, 2 mm from pose, 3 mm from grasp slip and 1 mm from the arm, the total is 4.2 mm. That is enough for a bowl on a table and about eight times too large for a peg with 0.5 mm of clearance. Improving only the pose estimator to zero error still leaves 3.7 mm. Tight fits need compliance, a search motion or tactile feedback as well.

Depth noise from stereo grows with the square of distance:

\[
\sigma_Z \approx \frac{Z^2}{f\,b}\,\sigma_d
\]

For a RealSense D435 (50 mm baseline, focal length about 674 pixels at 1280 pixels width) and a disparity error of 0.1 pixel, this gives 0.7 mm at 0.5 m, 3 mm at 1 m and 12 mm at 2 m. The [vendor's tuning guide](https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance/) expects below 0.1 pixel only on well-textured targets. On glass the reading is often wrong altogether: [ClearGrasp](https://arxiv.org/abs/1910.02550) raised parallel-jaw success on transparent objects from 12% to 72% by reconstructing their depth.

### Wrist camera or fixed camera

- **Fixed camera.** It sees the whole scene and does not move, but the arm blocks the view near contact. An extrinsic rotation error of 1 degree at 1 m shifts the target by 17 mm.
- **Wrist camera.** The same 1 degree at 0.2 m costs 3.5 mm, and the error shrinks as the hand approaches. It sees little of the scene, may blur, can be blocked by a held object, and loses depth when too close. The D435 needs about 20 cm; the [D405](https://www.realsenseai.com/products/d405/) is specified for 7 to 50 cm.

[Hsu et al.](https://arxiv.org/abs/2203.12677) (ICLR 2022) compared the two views for learned grasping. The wrist view cut out-of-distribution failures by 92 to 100% in simulation and 45% on a real robot, provided the task was visible from the hand. When it was not, a third-person view was necessary but hurt generalization. Common practice follows from this: [DROID](https://arxiv.org/abs/2403.12945) uses two external stereo cameras and one on the wrist, and ALOHA uses a front, a top and two wrist cameras.

### Detecting success

- **Gripper state.** After closing, a width above the empty-hand value means something is held. This is nearly free and misses wrong objects and bad poses.
- **Force signature.** A snap, a hard stop or the added weight confirms insertion or lifting.
- **Geometric test.** The estimated object pose lies in the goal region.
- **Learned detector.** [Du et al.](https://arxiv.org/abs/2303.07280) (2023) fine-tuned a 3B vision-language model on gear tasks. It reached 94 to 96% balanced accuracy on insertion and 82 to 87% on removal. With a new camera viewpoint it lost 4 to 8 points, while task-specific detectors lost 11 to 48.

False positives cost more than false negatives, because the robot continues from a state that does not exist. Check after motion has stopped, and combine two independent signals.

### Classic failures and sensible defaults

Typical failures are objects shifted by the closing fingers, depth bleeding at object edges, a wrist image in which the held object hides the target, and extrinsics that drift after a collision.

- Use one or two scene cameras plus one wrist camera per arm, and check the extrinsics every day with a fixed marker.
- Estimate the target again at the pre-grasp pose, about 10 cm away.
- Hand control to force or impedance for the last few millimetres.
- Verify after every grasp and every placement.

Whether explicit poses are needed is contested. Imitation policies often skip them and learn the relative motion from wrist images. Poses remain the practical choice when a CAD model exists, the tolerance is specified, or results must be audited. See [Pose Estimation and 6D Pose](../03_core_robotics_cv_problems/02_pose_estimation_and_6d_pose.md) and [Grasp Perception](../03_core_robotics_cv_problems/04_grasp_perception.md).
""",
    "02_perception_for_mobile_navigation": r"""
### Localization: two frames for two needs

Navigation stacks keep two estimates. The odometry frame is smooth but drifts; the map frame is corrected by matching against a map or by loop closure, so it can jump. Controllers follow paths in the odometry frame, and goals are stored in the map frame. Drift of 1% of distance is harmless over 5 m and amounts to 1 m after 100 m, so long routes need a map or loop closure.

[ORB-SLAM3](https://arxiv.org/abs/2007.11898) reports 3.5 cm average error for stereo-inertial SLAM on the EuRoC drone sequences and 9 mm on hand-held sequences in one room. Expect worse in blank corridors, in crowds and under changing light.

### Costmaps and moving obstacles

A costmap is a grid that adds an obstacle layer from live sensors to a static map, then inflates obstacles by a safety margin. The [Nav2 defaults](https://raw.githubusercontent.com/ros-navigation/navigation2/main/nav2_bringup/params/nav2_params.yaml) (read in December 2026) use 5 cm cells, a 3 m by 3 m local window at 5 Hz, a 0.7 m inflation radius, and a 20 Hz sampling controller that scores 2,000 trajectories of 2.8 s each. The default speed limit is 0.5 m/s.

Stopping distance shows when these values must change:

\[
d_{\text{stop}} = v\,t_r + \frac{v^2}{2a}
\]

At 1.5 m/s, with 0.3 s reaction time and 1 m/s² braking, the robot needs 1.6 m. The local window reaches only 1.5 m ahead. A person walking toward it at 1.4 m/s covers another 2.5 m in the 1.8 s until it stops. Faster robots therefore need a larger window and predicted motion of people.

Common faults are cells that are never cleared because no ray passes through them again, glass and mirrors, table tops above a 2D lidar plane, and drop-offs below it.

### Which representation for which task

| Representation | Works well for | Breaks on | Typical rate |
|---|---|---|---|
| 2D costmap | Wheeled bases on flat floors | Overhangs, stairs, glass | 5 to 20 Hz |
| Elevation map (2.5D) | Legged robots on rough ground | Vegetation, snow, drift, overhangs | 15 to 50 Hz |
| Egocentric depth policy | Gaps, stairs, parkour | Terrain unlike the simulator, missing depth | Camera 10 Hz, policy 50 Hz |
| Goal-image policy | Repeating a known route from RGB | Changed scenes; no metric guarantee | About 4 Hz |
| Vision-language model | Following instructions | Latency, long routes, error correction | About 1 to 3 Hz |

### Learned visual navigation

- **[ViNT](https://arxiv.org/abs/2306.14846)** (CoRL 2023) is a 31M-parameter transformer trained on over 100 hours of data from 8 robot platforms. It takes a goal image, outputs waypoints at 4 Hz, and reaches distant goals through a topological graph of images.
- **[NoMaD](https://arxiv.org/abs/2310.07896)** (2023) uses one diffusion policy for exploration and goal reaching. With 19M parameters it reported 98% exploration success and 0.2 collisions per run, against 77% and 1.7 for a 335M-parameter subgoal-diffusion baseline.
- **[NaVILA](https://arxiv.org/abs/2412.04453)** (2024) lets a vision-language model output short commands such as "turn right 30 degrees", which a reinforcement-learned walking policy executes. It reached 54% success on the R2R-CE benchmark from a single RGB view and 88% on 25 real instructions. The model runs at roughly 1 frame per second on an RTX 4090.

None of these gives a clearance guarantee, so a geometric collision check should remain underneath.

### Perception for legged robots

[Miki et al.](https://arxiv.org/abs/2201.08117) (Science Robotics 2022) sample terrain heights around each foot from a 20 Hz elevation map and feed a 50 Hz policy. The controller climbed steps of 30.5 cm reliably; a proprioception-only baseline degraded at 20 cm. It also finished a 2.2 km mountain hike without a fall. Training with corrupted heights taught the policy to fall back on proprioception when the map is wrong.

[Agarwal et al.](https://arxiv.org/abs/2211.07638) (CoRL 2022) removed the map. A front depth camera feeds a recurrent policy that must remember terrain now under the hind feet. A robot 40 cm tall climbed 26 cm obstacles. Maps are easier to inspect and share with a planner; depth policies tolerate drift and react faster.

### Metrics

ObjectNav asks an agent to find an instance of a category. Success usually requires stopping within about 1 m of the object, with the object visible, and issuing an explicit stop. Efficiency is measured by

\[
\text{SPL} = \frac{1}{N}\sum_{i=1}^{N} S_i\,\frac{\ell_i}{\max(p_i,\ell_i)}
\]

where \(S_i\) is success, \(\ell_i\) the shortest path and \(p_i\) the path taken. An agent that always succeeds with paths twice too long scores 0.5. SPL ignores turning and time, and has [high variance over episodes](https://arxiv.org/abs/2006.13171). Vision-and-language navigation adds navigation error in metres and nDTW, which measures fidelity to the described route.

### What transfers from simulation

- [Gervet et al.](https://arxiv.org/abs/2212.00922) tested ObjectNav in six unseen homes. A modular system rose from 81% in simulation to 90%, while an end-to-end policy fell from 77% to 23%. Most remaining modular errors came from depth sensing.
- [Kadian et al.](https://arxiv.org/abs/1912.06321) ran nine models in a room and in its simulated copy. Success in the two correlated at only 0.18, because agents exploited sliding along walls. Tuning the simulator raised this to 0.844.

It is contested whether end-to-end navigation is inherently fragile. Later RGB policies such as [SPOC](https://arxiv.org/abs/2312.02976) and NaVILA do transfer, using far more diverse data and pretrained encoders.

**Default choice:** lidar or stereo localization, a costmap with a sampling controller, and a semantic layer that only proposes goals.
""",
    "03_bimanual_and_dexterous_tasks": r"""
### Types of two-handed coordination

The [taxonomy of Krebs and Asfour](https://h2t.iar.kit.edu/pdf/Krebs2022.pdf) (RA-L 2022) separates uncoordinated from coordinated actions, then splits the coordinated ones by coupling and symmetry.

| Type | Example | What must be controlled |
|---|---|---|
| Uncoordinated | Each arm picks its own object | Collision between arms |
| Loosely coupled | One hand holds a door while the other loads | Timing and shared space |
| Tightly coupled, asymmetric | One hand holds a jar, the other turns the lid | Pose of one hand relative to the other |
| Tightly coupled, symmetric | Both hands lift a tray or use a rolling pin | Relative pose and internal force |

For tight coupling the useful variable is the relative pose of the two grippers:

\[
{}^{L}T_{R} = \left({}^{B}T_{L}\right)^{-1}\,{}^{B}T_{R}
\]

When both hands grasp a rigid object, part of the applied force does no work and only squeezes it. With a combined stiffness of 5,000 N/m, a relative error of 2 mm adds 10 N of squeeze. At least one arm should therefore be compliant. Perception must also cover the pose of the object in each hand, which the fingers hide.

### Hand morphology

A parallel-jaw gripper has one degree of freedom, is strong and easy to teleoperate, and changes a grasp only by putting the object down or using the other hand. Multi-finger hands can reorient objects in the palm. The [Shadow Dexterous Hand](https://shadowrobot.com/dexterous-hand-series/) has 20 actuated and 4 coupled degrees of freedom driven by tendons. The Allegro and LEAP hands have 16 motors in four fingers; [LEAP](https://arxiv.org/abs/2309.06440) can be built for about 2,000 US dollars. More joints bring weaker fingers, more calibration, more self-occlusion and harder teleoperation, so grippers still dominate deployed systems.

### In-hand reorientation: a short history

| System | Setup | Reported result |
|---|---|---|
| [OpenAI Dactyl](https://arxiv.org/abs/1808.00177), 2018 | Shadow Hand, policy from simulation | Median of 13 consecutive goals with motion capture, 11.5 with vision, trials capped at 50; 0 without randomization |
| [OpenAI Rubik's Cube](https://arxiv.org/abs/1910.07113), 2019 | Same hand, automatic domain randomization, sensors inside the cube | Hard scramble finished in 20% of 10 trials; about 13,000 years of simulated experience |
| [DeXtreme](https://arxiv.org/abs/2210.13702), 2022 | Allegro Hand, three RGB cameras | Best run 112 goals; daily medians 12 to 20.5; policy trained in 2.5 days |
| [Visual Dexterity](https://arxiv.org/abs/2211.11744), 2023 | One depth camera, hand facing down | Within 0.4 rad in 81% of tests on training shapes and 45% on new ones; one hard shape dropped in 56% of trials |

The work shows that reinforcement learning with randomization transfers to real hands and that compute needs fell sharply. It also shows wide spread between trials, and dropping is still common. Later systems add touch, for example [RotateIt](https://arxiv.org/abs/2309.09979), because fingers block the camera exactly when contact matters.

### Imitation on two arms: the ALOHA line

[ACT](https://arxiv.org/abs/2304.13705) (RSS 2023) learned from 50 demonstrations per task (100 for one) at 50 Hz, on arms with 5 to 8 mm accuracy. It reached 96% on slotting a battery and 92% on putting on a shoe, and only 20% on threading a velcro tie. Predicting chunks of 100 actions instead of one raised average success from 1% to 44% in the ablation, because fewer decisions leave less room for compounding error.

[Mobile ALOHA](https://arxiv.org/abs/2401.02117) (2024) found that co-training with static two-arm data lifted "call elevator" from 0% to 95%. [ALOHA Unleashed](https://arxiv.org/abs/2410.13126) (2024) scaled to 26,000 demonstrations over five tasks: 70 to 75% on hanging a shirt, 40 to 70% on tying laces, and 40% on inserting three gears. Success on hard tasks grew with data and then flattened. With crumpled shirts, 2,164 demonstrations gave 0% and 6,493 gave 70%, the same as 8,658.

### Contact-rich assembly

- **[IndustReal](https://arxiv.org/abs/2305.17110)** (RSS 2023) transferred policies from simulation for parts with 0.5 to 0.6 mm clearance. With up to 2 mm of position noise it fully inserted pegs in 76.7% of trials and gears in 92.5%. Failures came from slip in the gripper and from wedging.
- **[AutoMate](https://arxiv.org/abs/2407.08028)** (2024) covers 100 assemblies and reports 84.5 to 86.5% real-world success over 20 of them.
- **[HIL-SERL](https://arxiv.org/abs/2410.21845)** (2024) trains on the real robot with human corrections. It reports 100% over 100 trials on tasks such as RAM insertion after 1 to 2.5 hours in most cases (6 hours for a timing belt). The imitation baselines averaged 49.7%. Each policy covers one task and one setup.

### Why precision stays hard

1. Errors of several millimetres from calibration, grasp and arm exceed sub-millimetre clearances; see the error budget in [Perception for Manipulation](01_perception_for_manipulation.md).
2. The first grasp propagates. ACT's authors note that a few millimetres at the first grasp became more than 10 mm at insertion.
3. Contact is stiff and switches on and off, so small position errors cause large force changes.
4. Demonstrations average over human variation, while a tight fit accepts only a narrow band.

Compliance and force feedback at the last millimetre are settled practice. It is contested whether more demonstrations, real-world reinforcement learning or better touch sensing closes the remaining gap. A sensible start is two compliant arms with grippers, wrist cameras, chunked imitation from 50 to 200 demonstrations, and reinforcement learning only for the one or two precise steps.
""",
    "04_long_horizon_task_execution": r"""
### The arithmetic of long tasks

If a task needs \(n\) steps in sequence, its success rate is the product of the step rates:

\[
P(\text{task}) = \prod_{i=1}^{n} p_i
\]

| Success per step | 10 steps | 20 steps | 50 steps |
|---|---|---|---|
| 95% | 60% | 36% | 8% |
| 98% | 82% | 67% | 36% |
| 99% | 90% | 82% | 61% |
| 99.9% | 99% | 98% | 95% |

This assumes independent steps, which is optimistic. In the original [CALVIN](https://arxiv.org/abs/2112.03227) paper the best baseline completed the first instruction in 48.9% of chains. Independence would predict 2.8% for five in a row; the measured value was 0.08%. Each skill leaves the scene in a state the next one has rarely seen. The same effect exists inside a policy: [Ross et al.](https://arxiv.org/abs/1011.0686) show that the cost of behavior cloning can grow with the square of the horizon when the learner drifts away from expert states.

Retrying changes the picture. Let \(d\) be the probability that a failure is detected and can still be repaired. One retry gives

\[
p' = p + (1-p)\,d\,p
\]

With \(p = 0.9\) and \(d = 0.8\), a step rises to 0.972, and a 20-step task from 12% to 57%. Detecting failures is usually cheaper than making every skill almost perfect.

### Who decides the next step

| Sequencer | Strength | Weakness |
|---|---|---|
| State machine | Simple, easy to certify | Transitions multiply as recovery cases are added |
| Behavior tree | Modular; retries and fallbacks are explicit | Needs a reliable condition check for every branch |
| Symbolic planner (PDDL) | Finds new orders, respects preconditions | Needs a complete symbolic state |
| Language model | Handles open instructions and unusual cases | May propose infeasible steps |
| Policy that predicts its own subtask | One model, trained end to end | Hard to inspect; learns only demonstrated orders |

A [behavior tree](https://arxiv.org/abs/2005.05842) sends a tick from the root at a fixed rate, and each node returns success, failure or running. Because conditions are checked again on every tick, the tree reacts when an earlier result is undone. Nav2 uses this structure.

Language models need external checks. In [Valmeekam et al.](https://arxiv.org/abs/2305.15771) (NeurIPS 2023), GPT-4 produced executable plans in about 12% of cases on average across planning domains. [SayCan](https://arxiv.org/abs/2204.01691) scored candidate skills with learned value functions and chose correct sequences for 84% of 101 instructions; it executed 74%. For its long-horizon group the figures were 73% and 47%. Newer models plan better, and execution is now more often the bottleneck. [π0.5](https://arxiv.org/abs/2504.16054) (2025) predicts a subtask in text before acting and performed cleaning behaviors of 10 to 15 minutes in homes absent from training.

### Knowing when a step is finished

A step can end too early, leaving a false state, or never end. Useful signals are:

- **Predicate checks:** object in the gripper, door angle above a threshold, item inside the bin.
- **Timeouts:** a limit such as two to three times the median duration of successful runs.
- **Progress estimates:** [Generative Value Learning](https://arxiv.org/abs/2411.04549) asks a vision-language model to order shuffled frames by progress, which avoids the trivial answer that later frames are always better.
- **Policy consistency:** [Sentinel](https://arxiv.org/abs/2410.04640) (CoRL 2024) detects erratic behavior from disagreement between successive action chunks and uses a slower vision-language model to find stalled progress. In a real test with 20 rollouts it reached 95% detection accuracy.

[Inner Monologue](https://arxiv.org/abs/2207.05608) shows the value of feedback. Over 120 real evaluations, with and without human disturbances, SayCan alone completed 30.8%. Adding success detection gave 48.7%, and adding object recognition as well gave 60.4%. The object feedback was supplied by humans.

### Recovery and memory

Recovery should escalate: repeat the skill, change the grasp or viewpoint, undo to a known state, replan, then ask for help. Skill chaining methods such as [T-STAR](https://arxiv.org/abs/2111.07999) and [Sequential Dexterity](https://arxiv.org/abs/2309.00987) reduce failures at the joints by training skills to end in states from which the next can start.

Memory matters once different moments look the same. On the [BEHAVIOR-1K](https://arxiv.org/abs/2403.09227) trash-collection task, adding three steps of observation history raised success from 42% to 63%, because the robot must know which places it has already cleaned. A minimal record holds completed steps, the last seen location and time of each object, and the number of failed attempts per step.

### What benchmarks show

- **[FurnitureBench](https://arxiv.org/abs/2305.12821)** (RSS 2023): real assembly lasting 60 to 230 s. Neither imitation nor offline reinforcement learning joined a single pair of parts in the full task; insertion alone succeeded in 0 to 20% of trials.
- **BEHAVIOR-1K** (2024 paper): end-to-end reinforcement learning scored 0% on three household activities, while policies choosing among action primitives exceeded 40%. On a real robot the learned policy scored 0%, and an ideal action sequence chosen by a human reached about 22%.

These results predate current VLA models, and scores have risen since. The structural lesson holds: abstraction shortens the horizon, and low-level reliability sets the ceiling.

**Default choice:** a behavior tree or short program as the backbone, learned skills as leaves, a check after every step, and a language model for interpreting requests and unusual failures. Report success per step as well as per task, together with the number of retries.
""",
    "05_task_and_motion_interface": r"""
### Two coupled searches

Task and motion planning (TAMP) chooses a sequence of actions and the continuous values that make it work: grasps, placements, joint paths. A plan skeleton fixes the actions and leaves the values open:

\[
\text{find } a_{1:n},\,\theta_{1:n} \quad \text{s.t.} \quad s_i = f(s_{i-1},a_i,\theta_i),\;\; C_{a_i}(s_{i-1},\theta_i) \le 0,\;\; s_n \in G
\]

The two levels depend on each other. To put a mug on a crowded shelf, the robot may need to open a door first (a symbolic fact), and a grasp from above may fail because the shelf leaves no room for the hand (a geometric fact). A purely symbolic plan misses the second problem, and a motion planner alone never thinks of the door.

[Garrett et al.](https://arxiv.org/abs/2010.01083) (2021 survey) order the methods by when the continuous values are solved:

- **Sequence first:** find a skeleton, then solve its constraints. Efficient when most skeletons are feasible.
- **Satisfaction first:** sample many grasps, placements and paths, then search over them.
- **Interleaved:** add actions and values together, and prune partial plans early.

### Solving the constraints

**Sampling.** [PDDLStream](https://arxiv.org/abs/1802.08705) (ICAPS 2020) extends the planning language PDDL with streams. A stream is a sampler that declares its inputs, its outputs and the facts it certifies, for example "this configuration reaches this grasp". The planner first assumes optimistic outputs, finds a plan, and only then runs the samplers that plan needs. It is general and slows down when valid values are rare.

**Optimization.** The skeleton becomes a trajectory problem with contact switches. Graphics processors have made this practical: [cuRobo](https://arxiv.org/abs/2310.17274) solves collision-free arm motions in 50 ms on average, and [cuTAMP](https://arxiv.org/abs/2411.11833) (RSS 2025) refines thousands of candidate solutions for one skeleton in parallel and handles highly constrained problems in seconds. It can stop in local minima and still needs a skeleton.

### What perception has to deliver

| Planner needs | Perception output | Typical failure |
|---|---|---|
| Objects and symbols such as On, In, Open | Instance masks, relation or state classifiers | A wrong relation makes a goal look finished |
| Collision geometry | Completed meshes, signed distance field, unknown space marked | Hidden space treated as free |
| Candidate grasps and placements | Scored poses, reachable from the current base | High score, but no arm solution |
| Articulation | Joint axis, limits, current angle | Axis off by a few degrees jams the door |
| Trust | Confidence, timestamp, last confirming view | Old facts used as current |

[Curtis et al.](https://arxiv.org/abs/2108.04145) (2021) connected learned segmentation, shape completion and grasp prediction to PDDLStream. The robot handled unknown objects and reached the goal in 24 of 25 trials over five tasks. Each iteration took 30 to 48 s of perception and 18 to 42 s of planning in that implementation.

### Learned interfaces

| System | What passes between task and motion | Reported behavior | Main limit |
|---|---|---|---|
| [SayCan](https://arxiv.org/abs/2204.01691), 2022 | One score per skill | 84% correct plans, 74% executed | Chooses one skill at a time |
| [Text2Motion](https://arxiv.org/abs/2303.12153), 2023 | Feasibility of a whole skill sequence | 82% against 13% for earlier language planners | Fixed skill library |
| [VoxPoser](https://arxiv.org/abs/2307.05973), 2023 | 3D value maps written by a language model | 88% on real tasks, 70% with disturbances; replans at 5 Hz | Coarse 100-cube grid, misses fine object geometry |
| [ReKep](https://arxiv.org/abs/2409.01652), 2024 | Cost functions over tracked 3D keypoints | 69% with annotated constraints, 44% fully automatic | Point tracking under occlusion |

SayCan multiplies a language score by a value function that estimates whether the skill can succeed from the current state:

\[
\pi^\ast = \arg\max_{\pi}\; p(\ell_\pi \mid i)\; p(c_\pi \mid s,\ell_\pi)
\]

Here \(i\) is the instruction, \(\ell_\pi\) the skill description and \(c_\pi\) the event that it succeeds. The product is greedy. It cannot see that a grasp chosen now blocks a placement later, which is the gap Text2Motion addresses.

VoxPoser and ReKep move the interface from symbols to geometry. A language model writes code that places attraction, avoidance or keypoint constraints in the observed scene, and an optimizer produces the motion. ReKep solves its problem at about 10 Hz after a first solution of about 1 s, so it can react when the object moves.

### Stale state

A plan is valid for the world at the time of the last observation. Three situations break it: a person moves an object, an earlier action has a side effect, or the first look was wrong. OK-Robot, for example, builds its map from one scan of the home and does not update it, which its authors list as a limitation.

A fact expires when the object could have moved farther than the tolerance:

\[
T_{\max} \approx \delta / v
\]

For \(\delta = 1\) cm and a hand moving an object at 0.2 m/s this is 50 ms, so shared workspaces need continuous tracking. For a cup in a closed cabinet, checking on arrival is enough. Practical rules:

- Store a timestamp and a confidence with every symbolic fact.
- Check the preconditions just before each action, and the effects just after it.
- Replan from the new state, and reuse the rest of the old plan if it is still valid. [Garrett et al.](https://arxiv.org/abs/1911.04577) (ICRA 2020) do this in belief space, where opening a drawer to look inside is itself a planned action.

### Settled and contested

It is settled that long tasks with tight geometry need reasoning about both levels, and that language models alone are unreliable feasibility checkers. It is contested whether the interface should stay explicit. End-to-end policies avoid it, at the cost of guarantees and easy goal changes. Use TAMP when geometry is tight and goals vary, a learned interface when objects are open-ended and tolerances loose, and a plain skill sequence when the order never changes.
""",
    "06_planning_with_visual_representations": r"""
### One recipe, many state spaces

Visual planning encodes the current image, predicts the results of candidate actions with a learned model, scores them against a goal, executes the first few actions and repeats:

\[
\min_{a_{0:H-1}} \; \sum_{t=1}^{H} c(\hat z_t, z_g) \quad \text{s.t.} \quad \hat z_0 = e(o_0), \;\; \hat z_{t+1} = f_\theta(\hat z_t, a_t)
\]

Most systems solve this by sampling. The cross-entropy method (CEM) draws \(N\) action sequences, keeps the best, refits a Gaussian and repeats \(I\) times. MPPI uses a weighted average in place of the hard selection. One decision costs about \(N \cdot I \cdot H\) model steps, which is why the size of the model decides the control rate.

### Choosing the state

| State | Works well for | Weak point | Example |
|---|---|---|---|
| Pixels | Any object, no labels | Slow, blurry, wrong contacts | [Visual Foresight](https://arxiv.org/abs/1812.00568) |
| Learned latent | Fast control, contact | Needs a reward; fails outside its data | [TD-MPC2](https://arxiv.org/abs/2310.16828) |
| Frozen visual features | New goals from offline data | Feature distance is a crude cost | [DINO-WM](https://arxiv.org/abs/2411.04983), [V-JEPA 2-AC](https://arxiv.org/abs/2506.09985) |
| Keypoints | Precise geometric goals, new instances of a category | Occlusion, soft objects | [kPAM](https://arxiv.org/abs/1903.06684), [ReKep](https://arxiv.org/abs/2409.01652) |
| Particles | Dough, grains, piles | Needs good 3D input; hidden parts | [RoboCraft](https://arxiv.org/abs/2205.02909), [RoboCook](https://arxiv.org/abs/2306.14447) |
| Value maps | Goals stated in language | No dynamics, coarse resolution | [VoxPoser](https://arxiv.org/abs/2307.05973) |

Structured states need less data because the physics is simpler to express. RoboCraft learned to shape dough from 10 minutes of robot interaction. Visual Foresight collected 35,000 trajectories autonomously to learn pushing and grasping in pixel space.

### Cost design decides more than expected

The clearest evidence comes from Visual Foresight. With one prediction model and planner, only the cost was changed. Success on short pushes was 83% for every variant. On long pushes it was 20% when the target pixel was tracked by the model's own predictions, 45% with a standard tracker, and 66% when a learned registration step located the object again after each replanning.

- **Pixel or feature distance to a goal image.** Needs no labels. It also rewards matching the arm pose, the light and the background. It is often flat far from the goal.
- **Learned reward or value.** TD-MPC2 plans only 3 steps ahead and adds a learned value for everything after. This needs reward labels and training per task family.
- **Geometric cost.** A distance between keypoints or to a surface is easy to inspect and has useful gradients. It depends on tracking.
- **Regularizers.** Penalties on large or unfamiliar actions keep the optimizer inside the data. Without them it finds errors in the model and exploits them.

Goal images are convenient in the lab and awkward in use, since someone must produce a picture of the finished state. Options are a human-arranged photo, a generated subgoal image as in [SuSIE](https://arxiv.org/abs/2310.10639), or a goal in language. A single goal image is often not enough for multi-stage tasks. For pick-and-place, V-JEPA 2-AC was given images of the grasped and the transported object as sub-goals, because its one-step planner is greedy and does not look ahead to the final placement.

### Compute at run time

| System | Search per decision | Reported time | Result |
|---|---|---|---|
| TD-MPC2, 2023 | 512 samples, 6 iterations, horizon 3 | Small latent model | One setting for 104 simulated tasks |
| DINO-WM, 2024 | 100 samples, 10 iterations | 53 s per plan on an A6000 | 90% on Push-T and 98% on a point maze in simulation |
| V-JEPA 2-AC, 2025 | 800 samples, 10 iterations, horizon 1 | 16 s per action on an RTX 4090 | Real pick-and-place: 80% cup, 50% box |
| Cosmos video model, tested by the V-JEPA 2 authors | 80 samples, 10 iterations, horizon 1 | 4 min per action | 80% reaching, 0% pick-and-place |
| [Navigation World Models](https://arxiv.org/abs/2412.03572), 2024 | Simulate one candidate path | 30 s, cut to 0.4 s by distillation and time skipping | Ranks 32 candidate paths of 4 s |

V-JEPA 2-AC used less than 62 hours of unlabeled robot video, and its success rates come from 10 trials per skill. The table explains why large world models usually serve offline today, as evaluators or data generators, while small latent models run in the loop.

Common ways to save time:

- start the search from the previous solution shifted by one step;
- sample around a learned policy;
- predict features without decoding images;
- distill the planner into a policy.

### Horizon and replanning

Prediction error grows with \(H\), and a short horizon misses delayed effects. Replanning hides model error when the scene is forgiving. DINO-WM improved from 74% to 96% on its wall task when it replanned during execution. The usual compromise is a horizon of a few steps to a few seconds, a terminal value or subgoal beyond it, and replanning as often as compute allows.

### Settled and contested

It is settled that predicting pixels is unnecessary for control when a compact state exists, and that closed-loop replanning beats executing one long plan. It is contested whether planning beats a policy trained on the same data. Planning offers new goals and constraints at test time without retraining. Policies answer in milliseconds and need no cost function.

**Default choice:** keypoints with an optimizer for rigid objects, particles for deformable material, a latent model such as TD-MPC2 when a reward exists, and a feature-space model when only offline data and goal images are available. See [World Models for Robotics](../06_vla_and_embodied_foundation_models/05_world_models_for_robotics.md).
""",
    "07_closed_loop_robot_vision": r"""
### Visual servoing: the reference case

Image-based visual servoing (IBVS) drives the error between observed and desired image features, \(e = s - s^\ast\), to zero. For a camera moving with velocity \(v_c\) (linear, then angular), a static point at normalized image position \((x, y)\) and depth \(Z\) moves as \(\dot s = L\,v_c\) with the interaction matrix

\[
L = \begin{bmatrix} -\frac{1}{Z} & 0 & \frac{x}{Z} & xy & -(1+x^2) & y \\ 0 & -\frac{1}{Z} & \frac{y}{Z} & 1+y^2 & -xy & -x \end{bmatrix}
\]

Asking for exponential decay \(\dot e = -\lambda e\) gives the control law

\[
v_c = -\lambda\,\hat L^{+}\,e
\]

Three points are the minimum for six degrees of freedom, but they allow several solutions and singular cases, so four or more are used. Depth enters only the translational columns, and a rough estimate usually still converges. The [tutorial by Chaumette and Hutchinson](https://www.irisa.fr/lagadic/pdf/2006_ieee_ram_chaumette.pdf) (2006) is the standard reference.

| Variant | Strength | Weakness |
|---|---|---|
| Image-based (IBVS) | Tolerates calibration error; features stay in view more easily | Odd camera paths; for a large roll the camera backs away |
| Position-based (PBVS) | Direct 3D path; uses any 6D pose tracker | Inherits pose and calibration bias; target may leave the view |
| Learned policy | No hand-made features, handles clutter | No convergence proof; depends on training views |

### Delay limits the gain

With total delay \(\tau\) from exposure to motion, the scalar loop is \(\dot x(t) = -\lambda\,x(t-\tau)\). It is stable only if \(\lambda\tau < \pi/2\), and it converges without oscillation only if \(\lambda\tau \le 1/e\).

| Delay | Unstable above | No oscillation up to |
|---|---|---|
| 50 ms | 31 per second | 7.4 per second |
| 100 ms | 16 per second | 3.7 per second |
| 200 ms | 7.9 per second | 1.8 per second |

A 200 ms delay therefore forces a time constant above half a second. For a moving target the steady lag is about \(v/\lambda\): at 10 cm/s and \(\lambda = 3\) per second it is 33 mm unless target velocity is fed forward. Remedies, in order of value:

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

A safety filter changes the command as little as needed to keep the state in a safe set \(h(x) \ge 0\). The [control barrier function](https://arxiv.org/abs/1903.11199) form is

\[
u^\ast = \arg\min_u \; \tfrac{1}{2}\lVert u - u_{\text{policy}} \rVert^2 \quad \text{s.t.} \quad L_f h(x) + L_g h(x)\,u \ge -\alpha(h(x))
\]

If \(h\) is the distance to an obstacle and \(\alpha(h) = 2h\), the closing speed at 10 cm is limited to 0.2 m/s. The guarantee is only as good as the measured \(h\). Subtract the perception error bound and the distance covered during the delay; [measurement-robust barrier functions](https://arxiv.org/abs/2010.16001) formalize this. An obstacle that perception misses creates no constraint, so an independent, safety-rated stop must remain.

### Settled and contested

The delay limits, the value of timestamps and the need for a fast inner loop are settled. How long a chunk should be, and whether learned monitors are reliable enough to act on without a human, are contested.

**Default choice:** a vision update at 10 Hz or more with a measured end-to-end delay, chunks of 0.3 to 0.8 s with asynchronous inference, a force loop underneath, and a distance-based filter on every command. See [Real Time Constraints](../02_robot_perception_foundations/07_real_time_constraints.md).
""",
}

READING = {
    "00_overview": [
        ("Learning robust perceptive locomotion for quadrupedal robots in the wild, Science Robotics 2022", "https://arxiv.org/abs/2201.08117"),
        ("OK-Robot: What Really Matters in Integrating Open-Knowledge Models for Robotics, 2024", "https://arxiv.org/abs/2401.12202"),
        ("HomeRobot: Open-Vocabulary Mobile Manipulation, 2023", "https://arxiv.org/abs/2306.11565"),
        ("Mobile ALOHA: Learning Bimanual Mobile Manipulation with Low-Cost Whole-Body Teleoperation, 2024", "https://arxiv.org/abs/2401.02117"),
        ("The Marathon 2: A Navigation System (Nav2), IROS 2020", "https://arxiv.org/abs/2003.00368"),
        ("Franka Control Interface documentation", "https://frankarobotics.github.io/docs/overview.html"),
    ],
    "01_perception_for_manipulation": [
        ("Vision-Based Manipulators Need to Also See from Their Hands, ICLR 2022", "https://arxiv.org/abs/2203.12677"),
        ("kPAM: KeyPoint Affordances for Category-Level Robotic Manipulation, 2019", "https://arxiv.org/abs/1903.06684"),
        ("Vision-Language Models as Success Detectors, 2023", "https://arxiv.org/abs/2303.07280"),
        ("ClearGrasp: 3D Shape Estimation of Transparent Objects for Manipulation, 2019", "https://arxiv.org/abs/1910.02550"),
        ("FoundationPose: Unified 6D Pose Estimation and Tracking of Novel Objects, 2023", "https://arxiv.org/abs/2312.08344"),
        ("AnyGrasp: Robust and Efficient Grasp Perception in Spatial and Temporal Domains, T-RO", "https://arxiv.org/abs/2212.08333"),
        ("Tuning RealSense depth cameras for best performance (vendor guide)", "https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance/"),
    ],
    "02_perception_for_mobile_navigation": [
        ("The Marathon 2: A Navigation System (Nav2), IROS 2020", "https://arxiv.org/abs/2003.00368"),
        ("ViNT: A Foundation Model for Visual Navigation, CoRL 2023", "https://arxiv.org/abs/2306.14846"),
        ("NoMaD: Goal Masked Diffusion Policies for Navigation and Exploration, 2023", "https://arxiv.org/abs/2310.07896"),
        ("NaVILA: Legged Robot Vision-Language-Action Model for Navigation, 2024", "https://arxiv.org/abs/2412.04453"),
        ("Elevation Mapping for Locomotion and Navigation using GPU, 2022", "https://arxiv.org/abs/2204.12876"),
        ("Legged Locomotion in Challenging Terrains using Egocentric Vision, CoRL 2022", "https://arxiv.org/abs/2211.07638"),
        ("Navigating to Objects in the Real World, 2022", "https://arxiv.org/abs/2212.00922"),
        ("ObjectNav Revisited: On Evaluation of Embodied Agents Navigating to Objects, 2020", "https://arxiv.org/abs/2006.13171"),
    ],
    "03_bimanual_and_dexterous_tasks": [
        ("A Bimanual Manipulation Taxonomy, RA-L 2022", "https://h2t.iar.kit.edu/pdf/Krebs2022.pdf"),
        ("Learning Dexterous In-Hand Manipulation, 2018", "https://arxiv.org/abs/1808.00177"),
        ("DeXtreme: Transfer of Agile In-hand Manipulation from Simulation to Reality, 2022", "https://arxiv.org/abs/2210.13702"),
        ("Visual Dexterity: In-Hand Reorientation of Novel and Complex Object Shapes, Science Robotics 2023", "https://arxiv.org/abs/2211.11744"),
        ("Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware (ACT and ALOHA), 2023", "https://arxiv.org/abs/2304.13705"),
        ("ALOHA Unleashed: A Simple Recipe for Robot Dexterity, 2024", "https://arxiv.org/abs/2410.13126"),
        ("IndustReal: Transferring Contact-Rich Assembly Tasks from Simulation to Reality, RSS 2023", "https://arxiv.org/abs/2305.17110"),
        ("Precise and Dexterous Robotic Manipulation via Human-in-the-Loop Reinforcement Learning (HIL-SERL), 2024", "https://arxiv.org/abs/2410.21845"),
    ],
    "04_long_horizon_task_execution": [
        ("A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning (DAgger), AISTATS 2011", "https://arxiv.org/abs/1011.0686"),
        ("A Survey of Behavior Trees in Robotics and AI, 2020", "https://arxiv.org/abs/2005.05842"),
        ("Inner Monologue: Embodied Reasoning through Planning with Language Models, 2022", "https://arxiv.org/abs/2207.05608"),
        ("CALVIN: A Benchmark for Language-Conditioned Policy Learning for Long-Horizon Robot Manipulation Tasks, RA-L", "https://arxiv.org/abs/2112.03227"),
        ("FurnitureBench: Reproducible Real-World Benchmark for Long-Horizon Complex Manipulation, RSS 2023", "https://arxiv.org/abs/2305.12821"),
        ("BEHAVIOR-1K: A Human-Centered, Embodied AI Benchmark, 2024", "https://arxiv.org/abs/2403.09227"),
        ("Yell At Your Robot: Improving On-the-Fly from Language Corrections, 2024", "https://arxiv.org/abs/2403.12910"),
        ("Unpacking Failure Modes of Generative Policies: Runtime Monitoring of Consistency and Progress (Sentinel), CoRL 2024", "https://arxiv.org/abs/2410.04640"),
    ],
    "05_task_and_motion_interface": [
        ("Integrated Task and Motion Planning, Annual Review of Control, Robotics, and Autonomous Systems 2021", "https://arxiv.org/abs/2010.01083"),
        ("PDDLStream: Integrating Symbolic Planners and Blackbox Samplers via Optimistic Adaptive Planning, ICAPS 2020", "https://arxiv.org/abs/1802.08705"),
        ("Long-Horizon Manipulation of Unknown Objects via Task and Motion Planning with Estimated Affordances, 2021", "https://arxiv.org/abs/2108.04145"),
        ("Do As I Can, Not As I Say: Grounding Language in Robotic Affordances (SayCan), 2022", "https://arxiv.org/abs/2204.01691"),
        ("VoxPoser: Composable 3D Value Maps for Robotic Manipulation with Language Models, 2023", "https://arxiv.org/abs/2307.05973"),
        ("ReKep: Spatio-Temporal Reasoning of Relational Keypoint Constraints for Robotic Manipulation, 2024", "https://arxiv.org/abs/2409.01652"),
        ("Online Replanning in Belief Space for Partially Observable Task and Motion Problems, ICRA 2020", "https://arxiv.org/abs/1911.04577"),
        ("Differentiable GPU-Parallelized Task and Motion Planning (cuTAMP), RSS 2025", "https://arxiv.org/abs/2411.11833"),
    ],
    "06_planning_with_visual_representations": [
        ("Visual Foresight: Model-Based Deep Reinforcement Learning for Vision-Based Robotic Control, 2018", "https://arxiv.org/abs/1812.00568"),
        ("TD-MPC2: Scalable, Robust World Models for Continuous Control, ICLR 2024", "https://arxiv.org/abs/2310.16828"),
        ("DINO-WM: World Models on Pre-trained Visual Features enable Zero-shot Planning, 2024", "https://arxiv.org/abs/2411.04983"),
        ("V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning, 2025", "https://arxiv.org/abs/2506.09985"),
        ("Keypoints into the Future: Self-Supervised Correspondence in Model-Based Reinforcement Learning, 2020", "https://arxiv.org/abs/2009.05085"),
        ("RoboCraft: Learning to See, Simulate, and Shape Elasto-Plastic Objects with Graph Networks, RSS 2022", "https://arxiv.org/abs/2205.02909"),
        ("Navigation World Models, CVPR 2025", "https://arxiv.org/abs/2412.03572"),
    ],
    "07_closed_loop_robot_vision": [
        ("Visual Servo Control, Part I: Basic Approaches, IEEE Robotics and Automation Magazine 2006", "https://www.irisa.fr/lagadic/pdf/2006_ieee_ram_chaumette.pdf"),
        ("ViSP tutorial: Image-based visual servo", "https://visp-doc.inria.fr/doxygen/visp-daily/tutorial-ibvs.html"),
        ("Closing the Loop for Robotic Grasping (GG-CNN), RSS 2018", "https://arxiv.org/abs/1804.05172"),
        ("Real-Time Execution of Action Chunking Flow Policies, NeurIPS 2025", "https://arxiv.org/abs/2506.07339"),
        ("Reactive Diffusion Policy: Slow-Fast Visual-Tactile Policy Learning for Contact-Rich Manipulation, RSS 2025", "https://arxiv.org/abs/2503.02881"),
        ("Control Barrier Functions: Theory and Applications, 2019", "https://arxiv.org/abs/1903.11199"),
        ("Can We Detect Failures Without Failure Data? (FAIL-Detect), RSS 2025", "https://arxiv.org/abs/2503.08558"),
        ("Guaranteeing Safety of Learned Perception Modules via Measurement-Robust Control Barrier Functions, 2020", "https://arxiv.org/abs/2010.16001"),
    ],
}
