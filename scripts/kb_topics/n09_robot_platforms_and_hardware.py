"""Topic notes for 09_robot_platforms_and_hardware (specifications and prices checked 2026-12-29)."""

NOTES = {
    "00_overview": r"""
### Four choices that fix most of the system

1. **Workspace and payload.** Subtract the mass of the hand, the wrist camera and the cables from the rated payload before comparing arms. A 4.3 kg Shadow hand already exceeds the 3 kg payload of a Franka FR3.
2. **Control interface.** The lowest-level command you can stream (joint torque, joint position, or only a trajectory) sets which contact behaviors are possible. Franka accepts torque commands at 1 kHz. A hobby servo bus accepts position targets.
3. **Sensing geometry.** Camera baseline, focal length and working distance fix the depth error before any learning starts.
4. **Existing data.** A policy pretrained on your embodiment needs less new data. DROID was collected with Franka arms, two ZED 2 cameras and a wrist ZED Mini. ALOHA data assume two 6-DoF arms with parallel grippers and four webcams. Copying a known rig, including its camera placement, is often worth more than a better arm.

### A worked error budget

For an open-loop top-down grasp from a fixed external camera at distance \(Z\), the lateral and depth errors combine roughly as

\[
\sigma_{\mathrm{grasp}}^2 \approx \sigma_{\mathrm{depth}}^2(Z) + (Z\,\sigma_{\theta})^2 + \sigma_{t}^2 + \sigma_{\mathrm{rep}}^2,
\qquad
\sigma_{\mathrm{depth}} = \frac{Z^2\,\sigma_{d}}{f\,B},
\]

where \(\sigma_{\theta}\) and \(\sigma_{t}\) are hand-eye rotation and translation errors, \(\sigma_{\mathrm{rep}}\) is arm repeatability, \(f\) is the focal length in pixels, \(B\) the stereo baseline, and \(\sigma_d\) the subpixel matching noise.

Take a RealSense D435 at 848 pixels wide (\(f \approx 424\), \(B = 50\) mm) with \(\sigma_d = 0.08\), the value used in RealSense's tuning guide. Assume a hand-eye error of 0.2 degrees and 1 mm.

| Setup | Depth term | Rotation term | Total |
|---|---|---|---|
| Camera at 1.0 m, arm repeatability 0.1 mm | 3.8 mm | 3.5 mm | 5.2 mm |
| Camera at 1.0 m, arm repeatability 1 mm | 3.8 mm | 3.5 mm | 5.3 mm |
| Camera at 0.5 m, arm repeatability 1 mm | 0.9 mm | 1.7 mm | 2.4 mm |

Two lessons follow. A tenfold better arm changes almost nothing while the camera dominates. Halving the camera distance halves the total error. This is why wrist cameras and closed-loop correction let imprecise arms do fine work: they shrink \(Z\) as the gripper approaches and cancel the constant part of the calibration error.

### What a platform costs

List prices seen on vendor pages on 2026-12-29, without tax, shipping or computer:

| Tier | Example and price | What it is suited to |
|---|---|---|
| Learning kit | SO-101 leader and follower: about 230 USD of parts | Teaching, first imitation-learning runs, light objects |
| Research arm, low cost | YAM 2,999 USD; WidowX AI from 4,546 USD; xArm series from 5,299 USD | Data collection at scale, tabletop policies |
| Mobile manipulator | Stretch 4: 29,950 USD | Homes, semantic navigation, assistive tasks |
| Humanoid | Unitree G1 from 13,500 USD | Locomotion and whole-body research |

Read the small print. Unitree's comparison table lists secondary development (programming access) only for the G1 EDU version, whose price is on request. Franka, Universal Robots and most humanoid makers quote on request. The arm is rarely the full cost: cameras, mounts, a safety stop, spares and a GPU workstation follow.

### A sensible order of decisions

Start from the task tolerance and the objects, choose the gripper, then the camera and its distance, then the arm that carries both, and the base last. Teams that begin with the robot usually discover too late that the head camera cannot see the fingers or that the payload is used up by the hand.

- **Fixed, repetitive, tight tolerance:** industrial cobot, structured-light or close-range stereo camera, classical calibration.
- **Many tasks, moderate tolerance, learning-based:** two low-cost or research arms, wrist cameras plus one scene camera, a teleoperation leader.
- **Navigation first:** wheeled base with a LiDAR or stereo ring, arm added later.
- **Stairs or human-shaped workspaces:** legged base or humanoid, with the reliability cost that comes with balance.

The notes in this directory cover each choice: [arms](01_robot_arms_and_manipulators.md), [humanoids](02_humanoid_platforms.md), [mobile bases](03_mobile_robots_and_navigation_stacks.md), [sensors](04_sensor_suites.md) and [compute](05_compute_latency_and_deployment.md).

### Contested points

- **Cheap versus precise arms.** ALOHA showed that arms with 5 to 8 mm accuracy can do fine bimanual tasks when a policy closes the loop through cameras. Whether this holds for insertion at sub-millimeter clearance without force sensing is still open.
- **Humanoid versus wheels plus two arms.** On flat floors a wheeled base is simpler, cheaper and has no fall risk. The humanoid argument rests on stairs, narrow spaces and the reuse of human motion data.
""",
    "01_robot_arms_and_manipulators": r"""
### Three classes of arm

- **Industrial cobots** (UR5e, xArm) use geared joints with position control inside and expose streaming position, velocity or trajectory interfaces. They are stiff, repeatable and built for long duty cycles.
- **Torque-controlled research arms** (Franka FR3, Kinova Gen3, KUKA LBR iiwa) have a torque sensor in every joint. The controller can regulate force and impedance along the whole arm and detect contact anywhere on it.
- **Low-cost arms** (ViperX, WidowX AI, PiPER, YAM, SO-101) use smart servos or compact brushless actuators with modest gear ratios. They trade precision for price and tolerate being backdriven by an operator, which makes leader-follower teleoperation cheap.

### Common research arms

Manufacturer figures, checked 2026-12-29. "n/p" means not published on the pages opened.

| Arm | DoF, payload, reach | Repeatability | Control interface |
|---|---|---|---|
| Franka FR3 | 7, 3 kg, 855 mm | ±0.1 mm | FCI: 1 kHz joint torque, position, velocity, Cartesian |
| Universal Robots UR5e | 6, 5 kg, 850 mm | ±0.03 mm | RTDE, up to 500 Hz; force/torque sensor at the tool flange |
| UFACTORY xArm 7 | 7, 3.5 kg, 700 mm | ±0.1 mm | Vendor SDK, ROS 2 packages |
| Kinova Gen3 (7-DoF) | 7, 2 kg full range or 4 kg mid-range, 902 mm | 1.0 mm at 2σ (0.1 mm for the 6-DoF version) | Kortex API, 1 kHz low-level including torque |
| Trossen ViperX 300 S | 6, 0.75 kg, 750 mm | 1 mm | Serial servo bus; ALOHA drives it at 50 Hz |
| Trossen WidowX AI | 6, 1.5 kg, 700 mm | 1 mm | Vendor SDK |
| AgileX PiPER | 6, 1.5 kg, 626 mm | ±0.1 mm | CAN bus |
| I2RT YAM | 6, 2 kg nominal, 750 mm | n/p | CAN bus at 1 Mbit/s, joint PD with gravity compensation |
| SO-101 | 5 plus gripper, n/p, n/p | n/p | Six STS3215 serial servos |

In late 2026 Universal Robots lists the UR7e (7.5 kg) where the UR5e used to be. Its reach appears as 850 mm or, under a revised measuring method, 920 mm. Many papers still report the UR5e.

Repeatability is the spread when returning to the same joint command. It says nothing about absolute accuracy, which is usually worse and depends on calibration. The ALOHA paper quotes 5 to 8 mm accuracy for arms whose data sheet states 1 mm repeatability.

### Feeling contact

The joint dynamics with contact are

\[
\tau = M(q)\ddot q + C(q,\dot q)\dot q + g(q) + \tau_f - J(q)^{\top} F_{\mathrm{ext}}.
\]

To recover \(F_{\mathrm{ext}}\) you need a good estimate of \(\tau\) and of friction \(\tau_f\). Three options exist:

1. **Link-side joint torque sensors** (Franka, Kinova) measure after the gearbox, so friction largely drops out.
2. **A wrist force/torque sensor** (built into the UR e-Series) is clean at the tool but blind to contact on the forearm.
3. **Motor current** (most low-cost arms) is free but contaminated by gear friction. It detects a collision and little more, unless gear ratios are low.

**Backdrivability** follows from the reflected inertia \(N^2 I_m\) for gear ratio \(N\) and rotor inertia \(I_m\), plus friction. A 100:1 strain-wave gear multiplies rotor inertia by 10,000. A 9:1 planetary multiplies it by 81. High-ratio arms can still feel soft, but only through active torque control, which has limited bandwidth on impact.

### Grippers and hands

- **Parallel jaw** is the default. The Robotiq 2F-85 opens 85 mm and grips with 20 to 235 N. One actuated degree of freedom keeps grasp planning and policy learning simple.
- **Suction** beats jaws on flat, sealed surfaces and fails on porous or wrinkled ones.
- **Multi-finger hands** add in-hand reorientation and tool use. LEAP Hand can be built for about 2,000 USD according to its authors, the Allegro V5 has 16 degrees of freedom, Sharpa's Wave has 22 active and weighs 1.3 kg, and the Shadow hand has 20 actuated and weighs 4.3 kg. Check the mass against the arm payload first.

Hands are contested. They widen the task range and allow use of human video, yet they also multiply the action dimension, occlude the object, and wear faster. For pick, place and simple insertion a good parallel gripper remains the stronger baseline.

### What the arm means for vision

- **Camera on the wrist or outside.** A wrist camera sees the contact region and needs a gripper-to-camera transform. An external camera sees the scene and needs a base-to-camera transform. Bimanual rigs normally use both.
- **Calibration relies on forward kinematics.** With a 1 mm arm, hand-eye calibration cannot be better than the kinematic error that enters it. Use more poses with large rotations, and recalibrate after a collision.
- **Fingers block the view.** ALOHA replaced the stock fingers with see-through ones for this reason. Long, thin fingers and an offset camera help more than higher resolution.
- **Joint limits and singularities restrict viewpoints.** A seventh joint lets the arm move the elbow out of the camera's line of sight without moving the tool.
- **Control rate and camera rate differ by 10 to 30 times.** Interpolate policy targets and keep compliance in the inner loop, as described in [closed-loop robot vision](../08_manipulation_navigation_and_control/07_closed_loop_robot_vision.md).

### Sensible defaults

For contact-rich research with force control, use a Franka-class arm. For large demonstration collection, use two low-cost arms with matched leaders (ALOHA or GELLO style). For a product with tight cycle time, use an industrial cobot with a wrist force sensor.
""",
    "02_humanoid_platforms": r"""
### Design axes

**Actuation** decides how the robot handles impact, how strong it is and how quiet it is.

| Actuator | Strength | Cost |
|---|---|---|
| Quasi-direct drive: high-torque motor, roughly 6:1 to 10:1 planetary gear | Transparent to impact, torque estimated from current, easy to simulate | Heavy for its torque; runs hot when holding a pose |
| Strain-wave ("harmonic") gear, 50:1 to 160:1 | Compact, near-zero backlash, high torque density | Friction, low backdrivability, damaged by shock loads; needs a torque sensor |
| Roller-screw linear actuator with a linkage | High thrust and stiffness for knees and ankles, good static holding | Expensive to make, joint-dependent leverage, high reflected inertia |
| Tendon drive | Keeps motors away from the moving limb, soft on contact | Stretch, wear and routing friction |

The argument for low gearing comes from legged robots: the MIT Cheetah actuator work (Wensing et al., 2017) formalized impact mitigation as a design metric. Humanoids mix the types, for example low gearing in the legs and compact high-ratio gears in the wrists.

**Hands** range from a clamp to more than 20 active joints, and hand joints dominate many headline DoF counts. **Head cameras** are usually a wide-angle stereo pair, sometimes with LiDAR. **Energy** is scarce, as the published figures show.

### Published specifications

Manufacturer pages, checked 2026-12-29:

| Robot | Joints, mass, height | Battery and runtime | Exteroception listed |
|---|---|---|---|
| Unitree G1 | 23 to 43, about 35 kg, 1.32 m | 9 Ah pack, about 2 h | Depth camera, 3D LiDAR |
| Unitree H2 | 31 without hands, about 70 kg, 1.82 m | 0.972 kWh, about 3 h | Wide-angle binocular camera |
| Boston Dynamics Atlas | 56, 90 kg, 1.9 m | 4 h, self-swapped battery | 360-degree cameras, tactile |
| 1X NEO | 75 (22 per hand), 30 kg, 1.68 m | 842 Wh, 4 h | Dual 8.85 MP, 90 Hz stereo fisheye |

Dividing energy by runtime gives an average draw of about 210 W for NEO and 320 W for H2. A Jetson Thor module may use up to 130 W, so onboard inference is a real part of the energy budget. It also implies that quoted runtimes assume light work.

### What perception must handle

- **Gait-induced camera motion.** With focal length \(f\) in pixels, angular rate \(\omega\) and exposure \(t_e\), blur is about \(f\,\omega\,t_e\). At 600 px, 1 rad/s and 10 ms this is 6 pixels. Heel strikes add impulses that a rolling shutter turns into image shear. Use global shutter, short exposure and an IMU rigidly mounted to the cameras.
- **Long kinematic chain.** The transform from head camera to hand passes through neck, waist and arm. One degree of unmodeled neck pitch moves a target at 0.7 m by 12 mm. Calibrate the whole body, or track the hand visually.
- **Self-occlusion.** Arms and hands cover the workspace exactly when contact starts, so palm or wrist cameras are now common.
- **Balance.** Foot placement needs terrain height a step or two ahead. PIM (Long et al., 2024) feeds a robot-centered elevation map to the policy and argues that humanoids, unlike quadrupeds, cannot rely on a blind policy on difficult terrain.
- **Base state.** The pelvis has no direct position measurement. Filters fuse IMU, leg kinematics with contact estimates, LiDAR and vision. Foot slip and wrong contact flags are the classic failures. KILVO (2026) is one tightly coupled example.
- **Falls.** Viewpoint, lighting and contacts change completely during a fall, so recovery needs its own training distribution.

### Whole-body control in layers

1. **Joint loop**, about 1 kHz: torque or PD control on the motor drives.
2. **Whole-body controller or learned tracking policy**, about 50 to 500 Hz. Classical versions solve a quadratic program over joint accelerations and contact forces under friction-cone and torque limits, often beneath a model-predictive controller that plans reaction forces. Learned versions output joint targets: Radosavovic et al. (2023) ran a transformer policy at 50 Hz over a 1 kHz PD loop.
3. **Command interface**: root velocity, hand poses, or a full reference motion. HOVER (ICRA 2025) distills several of these modes into one policy.
4. **Task layer**, a few hertz to tens of hertz: a VLA, planner or teleoperator.

The interface in step 3 is the main open design question. Hand poses are easy to learn but let the lower layer decide posture. Full-body references carry more information and are harder to obtain at scale.

### Reading a spec sheet or a demo

- **DoF:** does the number include the hands? Are the joints independent or coupled?
- **Payload:** peak or rated, and at what reach? Unitree gives H2 arms about 15 kg peak and 7 kg rated.
- **Torque:** usually the largest single joint at its peak, not a continuous value.
- **Runtime:** standing, walking or working?
- **Access:** is there a low-level API? The base G1 does not list secondary development.
- **Autonomy:** look for a statement that no person was teleoperating. 1X says openly that a remote expert can supervise NEO on chores it does not know.
- **Evidence:** a continuous shot at normal speed, visible resets, number of attempts, unseen objects, and time between interventions. A single success proves that the hardware can do the motion and little about reliability.

For dated company news see the landscape section of this note and [industry status 2026](../10_frontier_2024_2026/08_industry_status_2026.md).
""",
    "03_mobile_robots_and_navigation_stacks": r"""
### Platform classes

| Class | Motion model | Suited to | Typical trouble |
|---|---|---|---|
| Differential drive | Forward and turn; can rotate in place | Indoor research, warehouses | Cannot move sideways; caster and wheel slip |
| Omnidirectional | Any planar velocity | Mobile manipulation in tight rooms | Small rollers, poor on thresholds, slip-prone odometry |
| Ackermann | Car-like, minimum turning radius | Outdoor and road vehicles | Needs planners that respect curvature |
| Skid steer or tracked | Turns by slipping | Field work, rubble | Wheel odometry is unreliable by design |
| Legged | Discrete footholds | Stairs, rough terrain | Energy use, vibration, falls |

### Example platforms

Manufacturer documentation, checked 2026-12-29 ("n/p": not published there):

| Robot | Mass, payload | Speed, runtime | Notes |
|---|---|---|---|
| TurtleBot 4 | 3.9 kg, 9 kg | 0.31 m/s in safe mode, n/p | 2D RPLIDAR A1, OAK-D-Pro, Raspberry Pi 4, ROS 2 |
| Clearpath Jackal | 17 kg, 20 kg | 2.0 m/s, 4 h | Outdoor skid steer |
| Clearpath Husky A300 | 80 kg, 100 kg | 2.0 m/s, 8 h | Outdoor, IP54 |
| Hello Robot Stretch 4 | 46 kg, 2.5 kg at full reach | n/p, 8 h light load | Omnidirectional base with extending arm |
| Boston Dynamics Spot | 32.5 kg, 14 kg | 1.6 m/s, 90 min | Five stereo pairs, 4 m sensing range |
| Unitree Go2 | about 15 kg, about 8 kg | up to 3.7 m/s or more by version, 2 to 4 h | 360 by 96 degree LiDAR |

### The ROS 2 stack

**Frames first.** The convention is `map -> odom -> base_link`. Odometry (wheels, IMU, visual or LiDAR odometry) publishes `odom -> base_link`, which must be smooth and may drift. Localization publishes `map -> odom`, which is drift-free and may jump. Controllers work in `odom`, global goals live in `map`. Mixing the two is the most frequent integration bug.

**Nav2** (the ROS 2 navigation framework) is a set of servers called by a behavior tree:

- **Mapping and localization:** SLAM Toolbox builds a 2D pose-graph map; AMCL is a particle filter that localizes in a stored map.
- **Costmaps:** layers for the static map, obstacles, 3D voxels and inflation. A separate denoise layer and a decaying voxel layer help against ghost obstacles.
- **Global planner:** NavFn (A* or Dijkstra) treats the robot as a disc. Smac Hybrid-A* and the state-lattice planner respect turning radius and footprint shape.
- **Controller:** Regulated Pure Pursuit follows the path simply and slows in tight spots. DWB scores sampled velocities. MPPI samples 1,000 to 2,000 rollouts per cycle against a set of cost critics; its documentation reports more than 50 Hz on a fourth-generation Core i5.
- **Recovery behaviors:** clear the costmap, spin, back up, wait.
- **Collision monitor:** a node outside the planner that slows or stops the robot from raw sensor data. Keep it on.

As of December 2026 the supported long-term ROS 2 releases are Humble (until May 2027), Jazzy and Lyrical (until May 2031). Kilted ends this month.

A useful check is the stopping distance

\[
d_{\mathrm{stop}} = v\,t_{\mathrm{lat}} + \frac{v^2}{2a}.
\]

At 2 m/s with 0.3 s total latency and 1.5 m/s² braking, the robot needs 1.9 m. Sensor range minus that distance is the margin for detection. Speed limits come from here, not from the motors.

### LiDAR or vision

- **LiDAR** gives direct range in any light. A Livox Mid-360 covers 360 by 59 degrees at 200,000 points per second, reaches 40 m on 10% reflective targets, and weighs 265 g. FAST-LIO2 reports odometry and mapping at up to 100 Hz. Weak points are glass, mirrors, black surfaces, rain and featureless corridors. A 2D scanner sees one plane and misses table tops, forklift tines and open stairs.
- **Cameras** give semantics, floor markings, door handles and signs at low cost. Depth from stereo degrades with the square of distance and on blank walls. GPU mapping such as nvblox turns depth images into distance fields for Nav2, and Nav2 documents a LiDAR-free setup.
- **Default:** LiDAR for localization and safety, cameras for meaning and for the obstacles LiDAR misses. Camera-only is reasonable when cost, weight or appearance matter and speeds are low. Certified safety functions for people normally rely on a safety-rated laser scanner.

### Legged platforms

A trained locomotion policy usually accepts a velocity command, so Nav2 can drive a quadruped like an omnidirectional base. Three things change. The body pitches and shakes, so scans need motion compensation. Traversability depends on height, so a 2D costmap is replaced by an elevation map. The policy must cope with wrong maps: Miki et al. (Science Robotics, 2022) trained an ANYmal controller that falls back on touch when snow or grass deceives its depth sensors.

### Learned navigation

ViNT and NoMaD drive several robot types toward image goals from camera input alone, using a topological graph of images in place of a metric map. They handle appearance and social cues better than costmaps. They lack guarantees on clearance, so current practice keeps a geometric safety layer underneath. See [perception for mobile navigation](../08_manipulation_navigation_and_control/02_perception_for_mobile_navigation.md).

### Failures to test on site

Glass doors, overhanging edges, down-stairs, long repetitive corridors, crowds that hide the mapped walls, wet or dusty floors, elevators, and lighting changes between day and night. Record a bag for each before tuning anything.
""",
    "04_sensor_suites": r"""
### Choosing a camera

**Shutter.** A global shutter exposes all rows at once. A rolling shutter reads rows in sequence, so rotation at \(\omega\) shears the image by about \(f\,\omega\,t_r\) pixels over readout time \(t_r\). With \(f = 600\) px, 1 rad/s and 30 ms the shear is 18 pixels. Use global shutter on wrists, heads and vehicles. Rolling shutter is acceptable for a static scene camera, and usually has better low-light quality per dollar.

**Field of view and resolution** trade against each other through the focal length in pixels, \(f = W / (2\tan(\mathrm{HFOV}/2))\). An object of size \(s\) at distance \(Z\) covers \(f s / Z\) pixels. A 5 mm screw head at 0.5 m seen by a 640-pixel, 87-degree camera covers 3.4 pixels, too few for reliable detection. Many policies downsample to 224 pixels, which makes this three times worse. Move the camera closer or crop before buying megapixels.

**Baseline.** Stereo depth noise is \(\sigma_Z = Z^2 \sigma_d / (fB)\). Doubling the baseline halves the noise and roughly doubles the minimum distance. Wrist cameras need short baselines, navigation needs long ones.

**Exposure, sync and link.** Fix exposure and white balance when training policies. Hardware trigger all cameras that feed one estimate. USB is convenient on a bench. GMSL links suit moving robots with long cables.

### Placement patterns

- **External, fixed.** Stable background and one calibration. Arms occlude the scene. DROID uses two adjustable ZED 2 cameras beside the arm, plus a ZED Mini on the wrist.
- **Wrist.** Close view of contact, small depth error, strong motion. Offset it so that both fingertips and the object below them are visible.
- **Top-down.** Best for bins and trays.
- **Head stereo.** Human-like view that matches teleoperation headsets and egocentric video.
- **ALOHA layout.** Two wrist cameras, one front, one top, all ordinary webcams at 480 by 640. It remains the common starting point for bimanual learning.

### Sensors compared

Manufacturer figures, checked 2026-12-29:

| Sensor | Key specifications | Good for | Weak point |
|---|---|---|---|
| RealSense D405 (stereo) | 7 to 50 cm, 87 by 58 degrees, global shutter, up to 90 fps, 60 g | Wrist, close grasping | No projector: needs texture |
| RealSense D435 (active stereo) | 50 mm baseline, under 2% error at 2 m | General indoor use | Noise beyond 2 to 3 m |
| RealSense D455 (active stereo) | 95 mm baseline, 0.6 to 6 m, under 2% at 4 m, IMU | Mobile bases | Blind close up |
| ZED X (passive stereo) | 120 mm baseline, 2 x 1920 by 1200 at 60 fps, global shutter, GMSL2, IP67 | Outdoor, vehicles, humanoid heads | Depth computed on the host GPU |
| Orbbec Femto Bolt (time of flight) | 0.25 to 5.46 m, up to 120 degrees, error under 11 mm + 0.1% | Indoor scenes, blank walls | Sunlight, multipath in corners |
| Livox Mid-360 (LiDAR) | 360 by 59 degrees, 40 m at 10% reflectivity, 265 g | Mapping, legged robots | Sparse, non-repeating pattern |
| Ouster OS1, Rev8 (LiDAR) | 90 m at 10%, 45 degrees vertical, up to 128 channels | Outdoor vehicles | Cost, size |
| GelSight Mini (optical tactile) | 8 MP camera, 25 fps | Texture, slip, fine geometry | Slow, gel wears |
| ATI Mini45 (six-axis force/torque) | ±580 N lateral, ±20 Nm, 92 g | Insertion, polishing | Drift, overload |
| Bosch BMI088 (IMU) | Gyro noise 0.014 deg/s/√Hz, offset ±1 deg/s | Drones, legged robots | Bias must be estimated |

### What each modality measures

- **Active stereo** projects infrared texture, so it works on blank walls. The pattern is weak in sunlight and vanishes on black or shiny surfaces.
- **Time of flight** measures phase or arrival time. Its noise grows more slowly with distance than stereo. Light that bounces twice bends inside corners.
- **Structured light** (industrial 3D cameras) reaches sub-millimeter accuracy on static parts and needs a still scene.
- **Glass and clear plastic** defeat all three. Learned stereo or depth completion helps; see [depth, stereo and RGB-D](../02_robot_perception_foundations/03_depth_stereo_rgbd.md).
- **Tactile.** Camera-based gels give images of the contact patch and suit pretrained vision networks. Meta's Digit 360 research fingertip reports spatial features down to 7 µm and normal-force resolution near 1 mN. Magnetic skins such as AnySkin are thin and replaceable, with far lower spatial detail.
- **Force/torque.** Put the sensor between wrist and tool, subtract the tool's gravity load as the arm rotates, and re-zero often.
- **IMU.** Integrating white gyro noise \(N\) for time \(t\) gives an angle error \(N\sqrt{t}\): 0.11 degrees after one minute for the BMI088. An uncorrected 1 deg/s offset gives 60 degrees in the same minute. Bias estimation matters far more than noise.

### Settled and contested

Settled: wrist cameras help manipulation policies, and an IMU helps any moving camera. Contested: whether policies need depth input at all. Several strong VLAs use RGB only, since depth sensors fail on shiny and clear objects and pretrained encoders expect RGB. Explicit depth still wins for collision avoidance and for small datasets.

### Starter kit

One global-shutter stereo camera for the scene, one close-range camera on each wrist, joint encoders, and a wrist force/torque sensor if the task has insertion. Add LiDAR when the base moves, and tactile when slip or fit is the failure you observe.
""",
    "05_compute_latency_and_deployment": r"""
### Accelerators

Vendor figures, checked 2026-12-29:

| Module | Vendor AI figure | Memory and bandwidth | Power |
|---|---|---|---|
| Jetson Orin Nano 8GB (Super) | 67 TOPS | 8 GB, 102 GB/s | 7 to 25 W |
| Jetson Orin NX 16GB | 157 TOPS | 16 GB, 102 GB/s | 10 to 40 W |
| Jetson AGX Orin 64GB | 275 TOPS | 64 GB, 205 GB/s | 15 to 60 W |
| Jetson T4000 (Thor) | 1,200 TFLOPS, sparse FP4 | 64 GB, 273 GB/s | 40 to 70 W |
| Jetson T5000 (Thor) | 2,070 TFLOPS, sparse FP4 | 128 GB, 273 GB/s | 40 to 130 W |
| Hailo-8 | 26 TOPS | On-chip only | about 2.5 W typical |
| Hailo-10H | 40 TOPS INT4 | External LPDDR4 | about 2.5 W typical |

Do not compare these numbers across rows. Orin's TOPS and Thor's sparse FP4 TFLOPS count different operations. Between AGX Orin and T5000 the headline grows 7.5 times and memory bandwidth 1.3 times. A transformer that reads all its weights for every token is often limited by bandwidth.

NVIDIA's own benchmark shows the practical gap. For GR00T N1.7 (batch 1, two 256-pixel images, four denoising steps, 40-step horizon), the median time per policy call is:

| Device | PyTorch eager | TensorRT | TensorRT with mixed FP4 |
|---|---|---|---|
| Jetson Orin | 357.9 ms | 149.0 ms | not reported |
| AGX Thor | 106.8 ms | 76.8 ms | 35.6 ms |
| L40 | 123.7 ms | 35.0 ms | not reported |
| H100 | 101.5 ms | 22.9 ms | not reported |

Software matters as much as silicon: compilation alone gains 1.4 to 4.4 times.

Small vision networks such as detectors and segmenters fit on Orin NX or a Hailo chip. A 2 to 4 billion parameter VLA needs AGX Orin or Thor, or a workstation GPU.

### Making a model fast

1. **Compile.** Export to ONNX or TensorRT with fixed input shapes, then check outputs against the original.
2. **Lower precision.** FP16 is close to free. INT8 needs calibration data that covers the deployment scenes. FP8 and FP4 need hardware support.
3. **Do less work.** Reduce image tokens, denoising steps or cameras. Distill the policy.
4. **Reuse.** Cache the vision-language prefix and run only the action head at each denoising step.

Quantization can hurt through speed alone. In the OpenVLA paper, on eight BridgeData V2 tasks, bfloat16 reached 71.3% success with 16.8 GB, 4-bit reached 71.9% with 7.0 GB, and 8-bit fell to 58.1% with 10.2 GB. The authors trace the drop to 8-bit overhead: it ran at 1.2 Hz on their A5000, too slow for a 5 Hz controller. Always measure closed-loop success after quantizing.

### Published VLA inference speeds

| Model | Hardware | Reported speed |
|---|---|---|
| OpenVLA (7B) | RTX 4090 | about 6 Hz, one action per call |
| OpenVLA-OFT, 8-step chunk | A100 | 73 ms per chunk, against 240 ms per action for the base model |
| π0 (3B) | RTX 4090 | 73 ms on board, 86 ms over a network |
| π0.5, 5 denoising steps | RTX 4090 | 76 ms; 97 ms with real-time chunking |
| GR00T N1.7 | AGX Thor | about 28 Hz, optimized |

Hertz can mean calls per second or actions per second. OpenVLA-OFT produces 110 actions per second from fewer than 14 calls per second. The first number sets smoothness and the second sets reaction time.

### Latency accounting

Measure from photon to motion, stage by stage: exposure midpoint, readout, transfer, decoding and preprocessing, inference, postprocessing, command transport, and actuator response. A cheap end-to-end test is to film an LED that the robot loop switches on when the camera sees a trigger.

With control period \(\Delta t\) and total delay \(\delta\), an action chunk is already \(d = \lceil \delta / \Delta t \rceil\) steps old on arrival. At 50 Hz and 100 ms that is five steps. The controller must have at least \(d\) actions left in the previous chunk, and the new chunk must agree with them at the seam. An object moving at 0.5 m/s travels 50 mm in that time, so moving targets need prediction or a fast local loop.

Report the 99th percentile. Common causes of a long tail are thermal throttling, garbage collection, dynamic shapes, shared GPU memory with a visualizer, and default DDS settings with large images. NVIDIA warns that the MAXN mode throttles when module power exceeds its limit, so benchmark in the power mode you will ship, after 20 minutes of load.

### On board or off board

- **On board:** joint control, balance, collision stop, state estimation. These must survive a lost network. Run them on a real-time kernel or a separate controller.
- **Local server over wired or good Wi-Fi link:** VLA inference in the lab. π0 measured 13 ms of network time; the real-time chunking paper reports 10 to 20 ms on a LAN.
- **Cloud:** task planning, logging, retraining. Round trips vary too much for reactive control.

Whatever runs remotely needs a timeout and a safe behavior for silence, such as holding position under impedance control. See [real-time constraints](../02_robot_perception_foundations/07_real_time_constraints.md).

### Default path

Develop on a workstation GPU next to the robot. Fix the interface as timestamped observations in, action chunks out. Move to Thor or AGX Orin once the policy is stable, and compile only then.
""",
}

READING = {
    "00_overview": [
        ("DROID: robot platform and dataset, 2024", "https://droid-dataset.github.io/"),
        ("RealSense: tuning depth cameras for best performance", "https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance"),
        ("Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware (ALOHA), 2023", "https://arxiv.org/abs/2304.13705"),
        ("Unitree G1 specifications and version comparison", "https://www.unitree.com/g1/"),
    ],
    "01_robot_arms_and_manipulators": [
        ("Franka Control Interface documentation", "https://frankarobotics.github.io/docs/overview.html"),
        ("Universal Robots RTDE guide", "https://docs.universal-robots.com/tutorials/communication-protocol-tutorials/rtde-guide.html"),
        ("LeRobot: SO-101 build and calibration", "https://huggingface.co/docs/lerobot/so101"),
        ("I2RT YAM documentation", "https://doc.i2rt.com/products/yam"),
        ("GELLO: A General, Low-Cost, and Intuitive Teleoperation Framework, 2023", "https://arxiv.org/abs/2309.13037"),
        ("LEAP Hand: Low-Cost, Efficient, and Anthropomorphic Hand for Robot Learning, 2023", "https://arxiv.org/abs/2309.06440"),
    ],
    "02_humanoid_platforms": [
        ("Humanoid Locomotion and Manipulation: Current Progress and Challenges, 2025", "https://arxiv.org/abs/2501.02116"),
        ("Perception for Humanoid Robots, Current Robotics Reports 2023", "https://arxiv.org/abs/2309.15616"),
        ("Proprioceptive Actuator Design in the MIT Cheetah, T-RO 2017", "https://doi.org/10.1109/TRO.2016.2640183"),
        ("Real-World Humanoid Locomotion with Reinforcement Learning, 2023", "https://arxiv.org/abs/2303.03381"),
        ("HOVER: Versatile Neural Whole-Body Controller, ICRA 2025", "https://arxiv.org/abs/2410.21229"),
        ("Learning Humanoid Locomotion with Perceptive Internal Model, 2024", "https://arxiv.org/abs/2411.14386"),
        ("KILVO: Kinematic-Inertial-LiDAR-Visual Odometry for Humanoid Robots, T-MECH 2026", "https://arxiv.org/abs/2608.05647"),
        ("Berkeley Humanoid Lite: open-source 3D-printed humanoid, RSS 2025", "https://arxiv.org/abs/2504.17249"),
    ],
    "03_mobile_robots_and_navigation_stacks": [
        ("Nav2 documentation", "https://docs.nav2.org/rolling/"),
        ("Robot Operating System 2: Design, architecture, and uses in the wild, Science Robotics 2022", "https://doi.org/10.1126/scirobotics.abm6074"),
        ("FAST-LIO2: Fast Direct LiDAR-inertial Odometry, 2021", "https://arxiv.org/abs/2107.06829"),
        ("nvblox: GPU-Accelerated Incremental Signed Distance Field Mapping, ICRA 2024", "https://arxiv.org/abs/2311.00626"),
        ("Learning robust perceptive locomotion for quadrupedal robots in the wild, Science Robotics 2022", "https://arxiv.org/abs/2201.08117"),
        ("Elevation Mapping for Locomotion and Navigation using GPU, 2022", "https://arxiv.org/abs/2204.12876"),
        ("ViNT: A Foundation Model for Visual Navigation, CoRL 2023", "https://arxiv.org/abs/2306.14846"),
        ("NoMaD: Goal Masked Diffusion Policies for Navigation and Exploration, 2023", "https://arxiv.org/abs/2310.07896"),
    ],
    "04_sensor_suites": [
        ("RealSense: tuning depth cameras for best performance", "https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance"),
        ("Stereolabs: how stereo depth works and its limits", "https://docs.stereolabs.com/docs/development/zed-sdk/modules/depth-sensing"),
        ("GelSight: High-Resolution Robot Tactile Sensors for Estimating Geometry and Force, Sensors 2017", "https://doi.org/10.3390/s17122762"),
        ("Digitizing Touch with an Artificial Multimodal Fingertip (Digit 360), 2024", "https://arxiv.org/abs/2411.02479"),
        ("AnySkin: Plug-and-play Skin Sensing for Robotic Touch, 2024", "https://arxiv.org/abs/2409.08276"),
        ("Livox Mid-360 specifications", "https://www.livoxtech.com/mid-360/specs"),
    ],
    "05_compute_latency_and_deployment": [
        ("NVIDIA Jetson Thor specifications", "https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-thor/"),
        ("NVIDIA Jetson Orin specifications", "https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/"),
        ("Isaac GR00T deployment guide and benchmark", "https://raw.githubusercontent.com/NVIDIA/Isaac-GR00T/main/scripts/deployment/README.md"),
        ("OpenVLA: An Open-Source Vision-Language-Action Model, 2024", "https://arxiv.org/abs/2406.09246"),
        ("Fine-Tuning Vision-Language-Action Models: Optimizing Speed and Success, RSS 2025", "https://arxiv.org/abs/2502.19645"),
        ("Real-Time Execution of Action Chunking Flow Policies, NeurIPS 2025", "https://arxiv.org/abs/2506.07339"),
        ("TensorRT: working with quantized types", "https://docs.nvidia.com/deeplearning/tensorrt/latest/inference-library/work-with-quantized-types.html"),
    ],
}
