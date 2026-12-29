"""Topic notes and reading lists for 02_robot_perception_foundations."""

NOTES = {
    "00_robot_perception_overview": r"""
### What the perception stack delivers

A robot's perception stack turns sensor streams into a few quantities that planners and controllers read:

- **Ego state:** pose, velocity and gravity direction, needed at 100 to 1000 Hz.
- **Metric geometry:** depth, free space and collision surfaces, at 10 to 60 Hz.
- **Object state:** identity, 6D pose or mask, joint angle of a door or drawer, at 1 to 30 Hz.
- **Contact state:** force, slip and touch, at 30 Hz to 1 kHz.

Every one of these needs four labels: a reference frame, a timestamp, a unit and an uncertainty. A pose without a frame or a capture time cannot be used safely by a controller, however accurate it is.

### Sensors and what each one is bad at

| Sensor | Typical rate | Main contribution | Characteristic weakness |
|---|---|---|---|
| RGB camera | 30-60 Hz | Texture and semantics at low cost | No metric scale from one view, motion blur |
| Stereo or RGB-D | 30-90 Hz | Dense metric range near the robot | Error grows with distance, fails on glass and dark metal |
| LiDAR | 10-20 Hz | Centimetre range error at tens of metres | Sparse on small objects |
| IMU | 200-1000 Hz | Motion between frames, gravity direction | Bias, position drift within seconds |
| Joint encoders | 500-1000 Hz | Precise relative arm pose | Blind to link flex and base motion |
| Force and tactile | 30-1000 Hz | Contact that cameras cannot see | Local, available only after touch |

The weaknesses hardly overlap, which is the practical reason robots carry several sensors. [Sensor Fusion](06_sensor_fusion.md) covers how to combine them.

### A worked error budget

Consider a pick from 0.6 m with a small-baseline stereo camera. The values below are illustrative assumptions; the stereo row uses the vendor's 0.08 px subpixel figure for a RealSense D435.

| Source | Assumption | Position error |
|---|---|---|
| Stereo noise | 0.08 px disparity noise | 1.4 mm |
| Intrinsic calibration bias | 0.05 px disparity bias | 0.8 mm |
| Hand-eye rotation | 0.5 degrees at 0.6 m | 5.2 mm |
| Hand-eye translation | direct offset | 2.0 mm |
| Object pose estimate | network output | 3.0 mm |
| Arm absolute accuracy | after kinematic calibration | 1.0 mm |

The root sum of squares is

\[
\sigma_{\mathrm{total}}=\sqrt{1.4^2+0.8^2+5.2^2+2.0^2+3.0^2+1.0^2}\approx 6.6\ \mathrm{mm}.
\]

Improving the pose network from 3 mm to 1 mm lowers the total only to 6.0 mm. Halving the hand-eye rotation error lowers it to 4.8 mm. If the object also moves at 0.1 m/s and 100 ms of latency is not compensated, that adds 10 mm and exceeds everything else in the table. Doing this arithmetic before choosing a model usually changes what a team works on.

Two cautions apply. The formula assumes independent, zero-mean errors, while calibration errors are biases: they repeat on every trial and do not average out. The budget also covers position only; orientation needs its own.

### Three ways to organise the stack

- **Modular estimation.** Separate modules produce depth, pose and map, and a planner consumes them. It is the standard for drones, mobile bases and industrial picking, because each interface can be measured. Its weakness is that errors and lost information accumulate at the interfaces.
- **Learned front end with a geometric back end.** Networks supply matches, depth or masks with a confidence, and an optimiser or filter enforces rigid motion and known calibration. This pattern dominates current visual SLAM and pose estimation research.
- **End-to-end policy.** Images and proprioception map directly to actions. [Levine et al.](https://arxiv.org/abs/1504.00702) mapped raw images to motor torques with a 92,000-parameter network in 2015; current vision-language-action models are the large-scale descendants. No intermediate state is available for inspection.

End-to-end policies still rest on classical foundations. They read encoder-based poses, their actions are tracked by a joint or impedance controller, and their latency has to be compensated. Some remove a dependency by design: [UMI](https://arxiv.org/abs/2402.10329) expresses observations and actions relative to the current gripper pose, so no camera-to-base calibration is needed.

What is settled: state estimation for flying and driving robots is geometric and probabilistic, with learned components inside. What is contested: whether manipulation policies need explicit depth and calibrated cameras once they have enough data. Published comparisons differ in camera placement, data volume and tasks, so they do not yet decide the question.

### Perception as an action

A robot can choose its next measurement. Moving a wrist camera from 0.6 m to 0.3 m cuts stereo noise by a factor of four and halves the effect of hand-eye rotation error. A second viewpoint resolves many occlusions that no single-image network can. [Bajcsy, Aloimonos and Tsotsos](https://arxiv.org/abs/1603.02729) review this idea, called active perception. It is often cheaper than a better model.

### Sensible defaults and reading order

1. Fix frame and timestamp conventions before writing any model code: [Geometry and Coordinate Frames](01_geometry_and_coordinate_frames.md).
2. Calibrate, then verify in millimetres at the working distance: [Camera Models Calibration](02_camera_models_calibration.md).
3. Choose the depth sensor by surface material and range: [Depth Stereo RGB-D](03_depth_stereo_rgbd.md).
4. Add motion and state estimation with covariances: [Motion and Temporal Perception](04_motion_and_temporal_perception.md) and [State Estimation and Uncertainty](05_state_estimation_and_uncertainty.md).
5. Measure end-to-end latency on the real robot: [Real Time Constraints](07_real_time_constraints.md).
6. Log raw sensor data with hardware timestamps from the first day. Processed logs cannot be re-estimated later.
""",
    "01_geometry_and_coordinate_frames": r"""
### Rigid transforms and what the notation means

A rigid transform is an element of SE(3), a rotation and a translation:

\[
T_{ab}=\begin{bmatrix}R_{ab} & p_{ab}\\ 0 & 1\end{bmatrix},\qquad
p_a=T_{ab}\,p_b,\qquad
T_{ab}^{-1}=T_{ba}=\begin{bmatrix}R_{ab}^{\top} & -R_{ab}^{\top}p_{ab}\\ 0 & 1\end{bmatrix}.
\]

Read \(T_{ab}\) as "maps coordinates written in frame b into frame a". It is also the pose of frame b seen from frame a. With this naming, composition is a check on the subscripts: \(T_{ac}=T_{ab}T_{bc}\) is valid because the inner letters match. Encode the pair in variable names (`T_base_cam`) and most frame bugs become visible in code review. In ROS, `lookupTransform(target, source)` returns \(T_{\mathrm{target},\mathrm{source}}\), and a message with a parent frame and a child frame holds \(T_{\mathrm{parent},\mathrm{child}}\).

### ROS frame conventions

[REP 103](https://reps.openrobotics.org/rep-0103/) fixes SI units and right-handed frames with x forward, y left, z up for bodies. Camera frames with the `_optical` suffix use z forward, x right, y down. Mixing the two permutes the axes of the point cloud and is a very common first-day error.

[REP 105](https://reps.openrobotics.org/rep-0105/) defines the chain `map` → `odom` → `base_link`. The pose in `odom` is continuous but drifts without bound. The pose in `map` does not drift but can jump when localisation corrects itself. Local control and obstacle avoidance should therefore run in `odom`, and stored goals belong in `map`. The localisation node publishes the `map` to `odom` correction, because each frame may have only one parent.

### Rotation representations

| Representation | Numbers | Failure mode | Good use |
|---|---|---|---|
| Euler angles | 3 | Gimbal lock, 24 conventions, wrap at 180 degrees | Human display |
| Rotation vector | 3 | Ambiguous near 180 degrees | Small increments, filter error states |
| Unit quaternion | 4 | Double cover: q and -q are the same rotation | Storage, interpolation, messages |
| 6D (two columns) | 6 | Needs Gram-Schmidt | Network outputs |
| Matrix with SVD | 9 | Must be projected back to a rotation | Network outputs, averaging |

[Zhou et al. (CVPR 2019)](https://arxiv.org/abs/1812.07035) showed that every representation of 3D rotation with four or fewer real dimensions is discontinuous, and that continuous ones exist in five and six. A network regressing Euler angles must jump from 179 to -179 degrees for a tiny motion, and it averages the two into zero. The 6D recipe takes two raw vectors and orthonormalises them:

\[
b_1=\frac{a_1}{\lVert a_1\rVert},\quad
b_2=\frac{a_2-(b_1^{\top}a_2)b_1}{\lVert a_2-(b_1^{\top}a_2)b_1\rVert},\quad
b_3=b_1\times b_2.
\]

[Geist et al. (ICML 2024)](https://arxiv.org/abs/2404.11735) survey the evidence. They recommend 9D with SVD or 6D with Gram-Schmidt when rotations are predicted, and accept quaternions restricted to a half-space when all target rotations are small. Discontinuity matters much less when a rotation is only an input.

Quaternions bring two extra traps. Component order differs: ROS messages use (x, y, z, w), while other libraries put w first. The multiplication convention also differs: [Sommer et al.](https://arxiv.org/abs/1801.07478) document the Hamilton and the flipped (JPL) products, and OpenVINS, for example, uses the JPL form. Compare rotations by geodesic angle, which handles the sign ambiguity:

\[
\theta(q_1,q_2)=2\arccos\left(\lvert q_1^{\top}q_2\rvert\right).
\]

### Perturbations, velocities and the adjoint

Estimators and policies need small motions. Write them with the exponential map as \(T=\hat T\,\mathrm{Exp}(\xi)\), with \(\xi=(\delta t,\delta\phi)\) expressed in the body frame, or as \(T=\mathrm{Exp}(\xi)\hat T\) in the reference frame. The two differ by the adjoint. Ordered as linear then angular,

\[
V_a=\mathrm{Ad}_{T_{ab}}V_b,\qquad
\mathrm{Ad}_{T_{ab}}=\begin{bmatrix}R_{ab} & [p_{ab}]_{\times}R_{ab}\\ 0 & R_{ab}\end{bmatrix}.
\]

The same matrix moves covariances: \(\Sigma_a=\mathrm{Ad}\,\Sigma_b\,\mathrm{Ad}^{\top}\). The off-diagonal block causes surprises. A mobile base turning in place at 1 rad/s, 10 m from the map origin, has a spatial twist with a 10 m/s linear part, because that part is the velocity of the point passing through the origin. Always state the frame a twist is expressed in and the point it refers to. Some textbooks order the twist as angular then linear, which permutes the blocks. [Solà et al.](https://arxiv.org/abs/1812.01537) give a compact reference with all Jacobians.

### How a hand-eye error becomes a grasp error

A wrist camera sees an object at \(p_c\). The hand-eye estimate has a small error \((\delta t,\delta\phi)\) in the camera frame. To first order, the object lands at the wrong place by

\[
e\approx R_{bc}\left(\delta t+\delta\phi\times p_c\right).
\]

Take a rotation error of 0.5 degrees, a translation error of 2 mm and an object 0.6 m away. The rotation contributes \(0.6\ \mathrm{m}\times 0.0087=5.2\ \mathrm{mm}\). Together the error is 5.6 mm as a root sum of squares and 7.2 mm in the worst case. An 85 mm gripper closing on a 70 mm box has 7.5 mm of clearance per side, so nearly all the margin is gone before any perception error. Repeating the look from 0.2 m cuts the rotational part to 1.7 mm.

The error pattern identifies the cause:

- An offset that is constant in the gripper frame points to the hand-eye transform.
- An offset that is constant in the base frame points to a static camera's extrinsics.
- An offset along the viewing ray points to depth or focal length.

### Practical defaults

- Store quaternions, optimise with rotation vectors around a current estimate, and predict 6D or 9D from networks.
- Re-normalise after repeated multiplication, and average rotations by summing matrices and projecting with an SVD.
- Interpolate rotation with slerp and look up transforms at the image capture time, never at "latest".
- Unit-test one known point through the whole chain on the real robot: touch it with the tool tip and compare with the camera estimate.
""",
    "02_camera_models_calibration": r"""
### Projection model

A point \((X,Y,Z)\) in the camera frame is normalised, distorted and scaled:

\[
x=\frac{X}{Z},\quad y=\frac{Y}{Z},\qquad u=f_x x_d+c_x,\quad v=f_y y_d+c_y.
\]

The radial-tangential (Brown-Conrady) model used by OpenCV and ROS for normal lenses is, with \(r^2=x^2+y^2\),

\[
\begin{aligned}
x_d&=x(1+k_1r^2+k_2r^4+k_3r^6)+2p_1xy+p_2(r^2+2x^2),\\
y_d&=y(1+k_1r^2+k_2r^4+k_3r^6)+p_1(r^2+2y^2)+2p_2xy.
\end{aligned}
\]

Wide lenses need another model, because \(X/Z\) diverges at 90 degrees from the optical axis. The Kannala-Brandt fisheye model, which OpenCV implements in its fisheye module, works on the incidence angle \(\theta\):

\[
\theta_d=\theta\left(1+k_1\theta^2+k_2\theta^4+k_3\theta^6+k_4\theta^8\right).
\]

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

An **eye-in-hand** camera moves with the gripper, and the unknown is \(X=T_{gc}\). An **eye-to-hand** camera is fixed in the cell and sees a target on the gripper, and the unknown is \(X=T_{bc}\). In the first case the target is fixed in the base frame, so for two robot poses i and j

\[
T_{bg,i}\,X\,T_{ct,i}=T_{bg,j}\,X\,T_{ct,j}
\;\Rightarrow\;
\underbrace{T_{bg,j}^{-1}T_{bg,i}}_{A}X=X\underbrace{T_{ct,j}T_{ct,i}^{-1}}_{B}.
\]

The eye-to-hand case has the same form after inverting the robot poses. At least two motions with non-parallel rotation axes are required. In practice, 15 to 30 poses with rotations of 30 degrees or more about different axes work well, while pure translations give no information about rotation. OpenCV ships five solvers, including Tsai-Lenz, Park-Martin and Daniilidis. Use one as a starting point, then refine all poses jointly on pixel error. The variant \(AX=ZB\) also solves for the target or base pose, as in [Tabb and Ahmad](https://arxiv.org/abs/1907.12425).

Markerless methods use the robot itself as the target. [DREAM](https://arxiv.org/abs/1911.09231) detects arm keypoints and solves a perspective-n-point problem. [EasyHeC](https://arxiv.org/abs/2305.01191) aligns a rendered arm to the image; in its simulated tests, error fell from 0.32 degrees and 0.5 cm with one view to 0.08 degrees and 0.2 cm with five.

Validate in millimetres: compute the target position in the base frame from held-out poses and report the spread, or touch a marked point with the tool.

### Camera-IMU, time offset and rolling shutter

[Kalibr](https://github.com/ethz-asl/kalibr/wiki/camera-imu-calibration) estimates camera-IMU extrinsics and the time shift from one recording. Its guide reports good results with 20 Hz images and 200 Hz IMU data, short exposures and motion that excites all rotation and translation axes.

Time offset is an extrinsic parameter in disguise. At 60 degrees per second, a 5 ms offset is 0.3 degrees, or 3.1 px at a 600 px focal length. [Qin and Shen (IROS 2018)](https://arxiv.org/abs/1808.00692) estimate the offset online. On one EuRoC sequence they found that an uncorrected VINS-Mono tolerated only about 6 ms.

Rolling-shutter cameras expose rows one after another. With a 20 ms readout at the same rate, the top and bottom rows differ by 1.2 degrees, or 12.6 px. Either model it with a row time \(t(v)=t_0+v\,t_{\mathrm{row}}\), or buy global shutter for fast wrist and drone cameras.

### Monitoring drift

Calibration changes with temperature, collisions and remounting. Cheap checks catch it:

- View a fiducial fixed to the base at the start of each shift and alarm when its pose moves by more than a set threshold. About 2 mm is a reasonable starting point; derive the real value from the task tolerance.
- Track the vertical disparity of stereo matches after rectification; its median should stay near zero.
- Fit a plane to a textured flat wall. [RealSense guidance](https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance/) suggests recalibrating when the plane-fit error exceeds about 0.2 px.
""",
    "03_depth_stereo_rgbd": r"""
### Stereo geometry and the square law

After rectification, a point seen by two cameras with baseline \(B\) and focal length \(f\) (in pixels) shifts by a disparity \(d\):

\[
Z=\frac{fB}{d},\qquad \sigma_Z\approx\frac{Z^2}{fB}\,\sigma_d.
\]

Matching error is roughly constant in pixels, so depth error grows with the square of distance. Doubling the baseline or the pixel focal length halves it. A longer baseline also raises the minimum range and enlarges the region that only one camera sees.

**Worked example.** The [RealSense tuning guide](https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance/) describes the D435 at 848 px width, 90 degrees horizontal field of view, 50 mm baseline and 0.08 px subpixel noise. Then \(f=424\ \mathrm{px}\) and \(fB=21.2\ \mathrm{px\,m}\). The D455 has a [95 mm baseline](https://www.realsenseai.com/product-family/450-series/) and an 87 degree field of view, so \(fB\approx 42.4\ \mathrm{px\,m}\).

| Distance | D435 depth noise | D455 depth noise | D435 bias from 0.05 px |
|---|---|---|---|
| 0.5 m | 0.9 mm | 0.5 mm | 0.6 mm |
| 1 m | 3.8 mm | 1.9 mm | 2.4 mm |
| 2 m | 15 mm | 7.5 mm | 9.4 mm |
| 4 m | 60 mm | 30 mm | 38 mm |

These are best-case values for well-textured targets. The last column matters most: averaging frames reduces noise, but a calibration bias stays. The error is also anisotropic. At 2 m the D435 is good to a few millimetres sideways and about 15 mm along the ray, so a grasp planner should use a covariance stretched along the viewing direction.

### How the sensor families work

- **Passive stereo** matches natural texture. It works outdoors and at any range the baseline allows, and it fails on blank walls.
- **Active infrared stereo** projects a dot pattern to add texture. The pattern needs no calibration, several cameras can share a scene, and in sunlight the camera falls back to passive stereo.
- **Structured light** projects known coded patterns and triangulates between projector and camera. It is the most precise option at short range. It needs a static scene during the pattern sequence and suffers from strong ambient light.
- **Indirect time of flight (iToF)** sends modulated light and measures the phase shift.
- **Direct time of flight (dToF)** times individual pulses with fast detectors. One centimetre of depth is 67 ps of round-trip time.
- **LiDAR** is dToF or frequency-modulated ranging with scanned or arrayed beams, built for tens of metres.

For iToF, depth follows from the phase \(\varphi\) and wraps at half the modulation wavelength:

\[
Z=\frac{c\,\varphi}{4\pi f_{\mathrm{mod}}},\qquad Z_{\max}=\frac{c}{2f_{\mathrm{mod}}}.
\]

At 100 MHz the depth is ambiguous every 1.5 m, so cameras combine several frequencies. Light that reaches a pixel by two paths, for example in a concave corner, mixes the phases, and a sharp corner comes out rounded. This multipath error is systematic.

### Comparison

| Sensor type | Published example | Best at | Typical failure |
|---|---|---|---|
| Active stereo | D435: about 4 mm noise at 1 m | Mobile manipulation, 0.2-3 m | Glass, mirrors, repeated texture |
| Structured light | Zivid 2+ MR60: 80 µm point precision, 350-900 mm optimal range, 25-1500 ms capture | Fixed bin picking and assembly | Motion, shiny parts |
| iToF | Azure Kinect: random error up to 17 mm, systematic below 11 mm + 0.1% of distance | Indoor bodies and rooms | Multipath, dark surfaces, sunlight |
| LiDAR | Livox Mid-360: up to 2 cm (1 sigma) at 10 m, 200,000 points/s | Navigation and mapping | Sparse returns on small objects |

The figures come from vendor pages ([Zivid](https://www.zivid.com/compare-and-select-3d), [Microsoft](https://learn.microsoft.com/en-us/previous-versions/azure/kinect-dk/hardware-specification), [Livox](https://www.livoxtech.com/mid-360/specs)) and use different definitions of precision, so compare orders of magnitude only.

### Surfaces that break depth

**Transparent objects** produce two distinct errors, named in [ClearGrasp](https://arxiv.org/abs/1910.02550). Type I is missing depth, usually caused by specular highlights. Type II is a confident wrong value, because light passes through the glass and the sensor reports the background. Type II is the dangerous one, since the point cloud looks complete.

**Mirrors and polished metal** return a virtual scene behind the surface. **Black rubber, dark cloth and hair** return too little infrared light. **Thin wires and object edges** give "flying pixels" that average foreground and background. The [Booster dataset](https://arxiv.org/abs/2206.04671) (CVPR 2022) was built because specular and transparent surfaces remain the main failure of stereo networks.

Common remedies are:

- learned stereo or completion trained on simulated transparent objects, such as [D3RoMa](https://arxiv.org/abs/2409.14365);
- several viewpoints, since a highlight moves with the camera;
- touch, or a guarded move that stops on contact;
- a mask that marks known-bad materials as "unknown" instead of free space.

### Using depth in a robot

- Keep invalid pixels invalid. Hole filling turns "unknown" into a surface, and the RealSense guide itself advises a high-accuracy preset for autonomous robots because false depth is worse than missing depth.
- Erode depth edges by one or two pixels before building a point cloud.
- Register colour to depth with the calibrated extrinsics, and expect parallax holes at close range.
- Test on your own materials. Record the fill rate and the plane-fit error at your working distance for each material class.
- Check the minimum range. For a wrist camera, the last 20 cm of a grasp is often blind.

Defaults: active stereo for general mobile manipulation, structured light for a fixed precision cell, LiDAR with an IMU for navigation. Learned stereo on ordinary camera pairs is now a real alternative indoors. Whether it can replace active sensors on difficult materials is still open, and it costs GPU time that the policy also wants.
""",
    "04_motion_and_temporal_perception": r"""
### What image motion contains

Image motion mixes two causes: the camera moved, or something in the scene moved. For a static point at depth \(Z\) and normalised coordinates \((x,y)\), a camera with linear velocity \((v_x,v_y,v_z)\) and angular velocity \((\omega_x,\omega_y,\omega_z)\) sees

\[
\begin{aligned}
\dot x&=\frac{-v_x+x v_z}{Z}+xy\,\omega_x-(1+x^2)\,\omega_y+y\,\omega_z,\\
\dot y&=\frac{-v_y+y v_z}{Z}+(1+y^2)\,\omega_x-xy\,\omega_y-x\,\omega_z.
\end{aligned}
\]

Three facts follow. Rotational flow does not depend on depth, so a gyroscope can predict and remove it. Translational flow scales with inverse depth, which is why monocular motion gives structure only up to scale. The same matrix is the interaction matrix of visual servoing, used in [Closed Loop Robot Vision](../08_manipulation_navigation_and_control/07_closed_loop_robot_vision.md).

### KLT: the classical tracker

Lucas-Kanade assumes constant brightness and one displacement \(\delta\) per small window. Linearising gives a two-by-two system:

\[
\underbrace{\sum_{w}\begin{bmatrix}I_x^2 & I_xI_y\\ I_xI_y & I_y^2\end{bmatrix}}_{G}\delta=-\sum_{w}I_t\begin{bmatrix}I_x\\ I_y\end{bmatrix}.
\]

The eigenvalues of \(G\) say whether the patch is trackable. Two large eigenvalues mean a corner. One means an edge, where motion along the edge is invisible (the aperture problem). KLT picks points by the smaller eigenvalue, tracks them coarse to fine on an image pyramid, and rejects points whose forward-backward track does not return to its start. It runs at camera rate on a CPU, gives subpixel accuracy on texture, and remains the front end of systems such as VINS-Mono and OpenVINS. It fails under motion blur, lighting change and large appearance change. [Baker and Matthews](https://www.ri.cmu.edu/publications/lucas-kanade-20-years-on-a-unifying-framework/) unify the variants.

### Method families

| Family | Output | Representative and speed | Use it for |
|---|---|---|---|
| Sparse KLT | Hundreds of 2D tracks | CPU, camera rate | Odometry, stabilisation |
| Dense optical flow | 2D vector per pixel, two frames | SEA-RAFT: 21 fps on 1080p input, RTX 3090 | Motion masks, short-term warping |
| Scene flow | 3D motion per pixel or point | RAFT-3D, from RGB-D or stereo pairs | Moving objects near the robot |
| Point tracking | Long 2D tracks with visibility | TAPNext: about 5 ms per frame for 256 points, H100 | Object motion through occlusion |

**Optical flow.** [RAFT](https://arxiv.org/abs/2003.12039) (ECCV 2020) set the current design: correlation between all pixel pairs, then recurrent refinement. [SEA-RAFT](https://arxiv.org/abs/2405.14793) (2024) made it faster and predicts a mixture distribution per pixel, which serves as a confidence. Two-frame flow has no memory, so chaining it over many frames drifts and breaks at occlusions.

**Point tracking** follows a chosen surface point through a whole video. [TAP-Vid](https://arxiv.org/abs/2211.03726) defined the task. Its position metric averages accuracy at 1, 2, 4, 8 and 16 px on frames resized to 256 by 256, so a high score can still mean several pixels of error at full resolution. For robots the key distinction is online or offline. Many trackers read the whole clip. [CoTracker3](https://arxiv.org/abs/2410.11831) has an online variant that works on short windows. [TAPNext](https://arxiv.org/abs/2504.05579) emits one frame at a time; its paper reports 5 ms worst-case latency on an H100 against 80 ms for online CoTracker3, which must first fill an 8-frame buffer.

**Scene flow.** [RAFT-3D](https://arxiv.org/abs/2012.00726) estimates a rigid motion per pixel and softly groups pixels into objects. The depth component is weak. With 3.8 mm depth noise at 1 m, differencing two frames at 30 Hz gives

\[
\sigma_{v_z}=\sqrt{2}\times 3.8\ \mathrm{mm}\times 30\ \mathrm{Hz}\approx 160\ \mathrm{mm/s}.
\]

That is as fast as many objects move on a table. Filter over at least 5 to 10 frames, or fit one rigid motion to all points of the object.

### Separating object motion from ego motion

With depth and a camera pose change, predict the flow a static world would produce and subtract it. The residual marks independent motion. The recipe has known holes:

- Small pose errors produce residuals everywhere, largest on near surfaces. Threshold relative to predicted uncertainty.
- Without depth only the epipolar constraint remains. An object moving along its epipolar line, like a car straight ahead at matching heading, looks static.
- The robot's own arm and gripper move in the image. Mask them with the kinematic model.
- An object that stopped is still movable. Semantics must supply that.

Recent work such as [Segment Any Motion in Videos](https://arxiv.org/abs/2503.22268) (CVPR 2025) combines long tracks with semantic features and uses SAM 2 for dense masks. It is strong offline; online use needs checking.

### Blur and latency

Blur length in pixels is \(f\,v\,t_{\mathrm{exp}}/Z\). A wrist camera with a 600 px focal length moving at 0.5 m/s, 0.5 m from the scene, with a 10 ms exposure, smears by 6 px. Shorter exposure with more light is worth more than a better tracker. Very fast motion is the case for event cameras; see [Event Cameras and High Speed Vision](../05_multimodal_perception/06_event_cameras_and_high_speed_vision.md).

Every track is a statement about the past. Propagate it to the time when the action will take effect, using the estimated velocity and the measured delay. For 100 ms and constant velocity this removes most of the lag; for a caught or bouncing object the motion model matters more than the tracker.

### How policies use motion

- **Tracks as the interface.** [ATM](https://arxiv.org/abs/2401.00025) predicts future point trajectories from video and conditions a policy on them. [Im2Flow2Act](https://arxiv.org/abs/2407.15208) uses object flow to transfer from human video. [RoboTAP](https://arxiv.org/abs/2308.15975) servoes on tracked points after a few demonstrations.
- **Raw frame history.** Adding past frames can hurt imitation. [Wen et al.](https://arxiv.org/abs/2010.14876) describe the "copycat" failure, in which a policy learns to repeat its previous action because it is predictable from history. This is one reason why many manipulation policies use only one or two frames.

How much history a policy should see, and in what form, remains open. Compact motion features such as tracks are one candidate answer, because they carry velocity without the full appearance history.
""",
    "05_state_estimation_and_uncertainty": r"""
### From the Bayes recursion to algorithms

The formal problem section of this note gives the Bayes filter: predict with a motion model, then correct with a measurement. Practical estimators differ in how they represent the belief.

| Estimator | Belief | Strength | Weak point |
|---|---|---|---|
| Kalman filter (KF) | Gaussian, linear models | Optimal and cheap | Real sensors are nonlinear |
| Extended KF (EKF) | Gaussian, linearised once | Fast, standard on flight controllers | Linearisation error, overconfidence |
| Unscented KF (UKF) | Gaussian, sigma points | No Jacobians, better for strong curvature | Costlier, still unimodal |
| Particle filter | Weighted samples | Multimodal, handles global localisation | Samples grow exponentially with dimension |
| Factor graph smoother | Gaussian around an optimum over many states | Relinearises, natural for loop closure | More compute and memory |

The EKF update shows the quantities reused below. With innovation \(\nu\) and innovation covariance \(S\),

\[
\nu=z-h(\hat x^-),\quad S=HP^-H^{\top}+R,\quad K=P^-H^{\top}S^{-1},\quad \hat x=\hat x^-+K\nu,\quad P=(I-KH)P^-.
\]

For pose, keep the mean on SE(3) and the covariance on a small error vector (the error-state filter, derived in [Solà](https://arxiv.org/abs/1711.02508)). Adding increments to a quaternion component by component breaks the unit norm and the covariance.

### Factor graphs and preintegration

A factor graph states the maximum a posteriori problem as a sum of local terms:

\[
X^{*}=\arg\min_X\sum_i\left\lVert h_i(X_i)-z_i\right\rVert^2_{\Sigma_i}.
\]

Each camera match, IMU segment, wheel reading or loop closure is one factor touching a few variables, so the problem is sparse. Incremental solvers update only the affected part. [Dellaert and Kaess](https://www.cs.cmu.edu/~kaess/pub/Dellaert17fnt.pdf) is the standard introduction. Filters fold the past into one Gaussian; smoothers keep recent states and can correct old linearisation points. That is the main argument for optimisation-based visual-inertial systems, at the price of more compute.

An IMU at 200 Hz or more would add too many states. **Preintegration** ([Forster et al.](https://arxiv.org/abs/1512.02363)) summarises all readings between keyframes i and j into one relative constraint that is independent of the global state:

\[
\Delta R_{ij}=\prod_{k=i}^{j-1}\mathrm{Exp}\left((\tilde\omega_k-b_g)\Delta t\right),\qquad
\Delta v_{ij}=\sum_{k=i}^{j-1}\Delta R_{ik}(\tilde a_k-b_a)\Delta t.
\]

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

\[
\epsilon_{\mathrm{NEES}}=e^{\top}P^{-1}e,\qquad \epsilon_{\mathrm{NIS}}=\nu^{\top}S^{-1}\nu.
\]

The normalised estimation error squared (NEES) needs ground truth; its mean should equal the state dimension. The normalised innovation squared (NIS) needs only the measurements and can run on the deployed robot; its mean should equal the measurement dimension. For 6-DoF pose averaged over 50 independent runs, the 95% interval is 5.1 to 7.0. A value of 20 means errors are about 1.8 times larger than claimed. Low values mean the filter is too cautious. Typical causes of high NEES are correlated measurements treated as independent, unmodelled time offset, and process noise tuned for a smooth plot.

### Uncertainty from neural networks

**Aleatoric** uncertainty comes from the data (blur, occlusion) and stays with more training. **Epistemic** uncertainty comes from missing training data and shrinks with it. [Kendall and Gal](https://arxiv.org/abs/1703.04977) learn the first by predicting a variance \(\sigma^2=e^{s}\) under the loss

\[
L=\tfrac12 e^{-s}\lVert y-\hat y\rVert^2+\tfrac12 s.
\]

That variance says nothing reliable about unfamiliar inputs. [Deep ensembles](https://arxiv.org/abs/1612.01474) address this through disagreement between independently trained models. [Ovadia et al.](https://arxiv.org/abs/1906.02530) compared methods under dataset shift: calibration tuned on clean data degraded, ensembles held up best, and about five members were enough. Five forward passes are often too expensive on a robot, so common compromises are a shared backbone with several heads or a distance in feature space.

A network variance that enters a filter as \(R\) must be checked with NIS like any other sensor.

### Conformal prediction and its assumption

Split conformal prediction wraps any model. Compute an error score \(s_i\) on \(n\) held-out examples and take the quantile

\[
\hat q=s_{(k)},\quad k=\lceil(n+1)(1-\alpha)\rceil,\qquad
P\left(s_{\mathrm{new}}\le\hat q\right)\ge 1-\alpha.
\]

Here \(s_{(k)}\) is the k-th smallest score. No distributional form is needed. The [tutorial by Angelopoulos and Bates](https://arxiv.org/abs/2107.07511) covers variants. The limits matter for robots:

- The guarantee is an average over situations. The method can be right 95% of the time overall and fail on every glass object.
- It needs **exchangeable** data. Frames from one trajectory are correlated, so 10,000 frames from 20 episodes may carry little more information than 20 samples.
- In closed loop, acting on the prediction changes which states are visited next, so calibration data from another policy no longer matches.

Partial remedies exist. Calibrate with one score per episode, for instance the maximum error over the horizon, as in the spirit of [Lindemann et al.](https://arxiv.org/abs/2210.10254). [Adaptive conformal inference](https://arxiv.org/abs/2106.00170) adjusts the level online, \(\alpha_{t+1}=\alpha_t+\gamma(\alpha-\mathrm{err}_t)\), and secures the long-run error frequency under arbitrary shift, with no promise for a given moment. Recalibrate whenever the policy, camera or site changes.

### Defaults

Use an error-state EKF or a small sliding-window smoother for ego motion, gate every update by NIS, and log NIS in production. Report calibration for every learned uncertainty on data from the robot's own closed-loop runs.
""",
    "06_sensor_fusion": r"""
### Loose and tight coupling

**Loosely coupled** fusion lets each sensor produce its own estimate, for example a pose from visual odometry and a pose from wheel odometry, and combines the results. It is modular, easy to debug and can absorb a closed vendor module. It throws away information: a camera that sees only three features cannot compute a pose and contributes nothing.

**Tightly coupled** fusion puts raw measurements (feature pixels, LiDAR points, IMU rates) into one estimator with a shared state. Three features then still constrain the state. Biases are estimated from all sensors together, and robustness in weak scenes improves. The price is calibration, timing and code complexity. Tight coupling is the standard for visual-inertial and LiDAR-inertial odometry; loose coupling remains sensible for adding GNSS, wheel odometry or a second complete system.

Loose coupling has one classic mistake: treating two estimates as independent when both used the same IMU. The fused covariance becomes too small. If the correlation is unknown, covariance intersection gives a safe result for a weight \(0\le w\le 1\):

\[
P^{-1}=wP_a^{-1}+(1-w)P_b^{-1},\qquad
\hat x=P\left(wP_a^{-1}\hat x_a+(1-w)P_b^{-1}\hat x_b\right).
\]

### Time synchronisation

At 60 degrees per second, a 5 ms error rotates a point 3 m away by 16 mm. Timing is often a larger error than sensor noise.

| Method | Typical accuracy | Notes |
|---|---|---|
| Arrival time on the host | Milliseconds, with jitter from USB and scheduling | Avoid for fusion |
| NTP on a local network | A few hundred microseconds | Aligns computer clocks only |
| PTP (IEEE 1588) | Sub-microsecond with hardware timestamps | Standard for LiDAR and Ethernet cameras |
| Hardware trigger line | Microseconds | Best for cameras with an IMU |
| Estimated offset | About a millisecond or better | Needs motion, assumes a stable offset |

Three rules avoid most trouble:

- **Timestamp the middle of the exposure.** Auto-exposure changes the capture time from frame to frame. [VersaVIS](https://arxiv.org/abs/1912.02469) is an open design that triggers cameras, compensates for exposure and reaches sub-millisecond accuracy.
- **Synchronised clocks do not mean simultaneous capture.** Two PTP cameras can still expose 15 ms apart. Trigger them together or interpolate.
- **Undistort LiDAR scans.** A 10 Hz scan spreads points over 100 ms. At 1 m/s the scan is smeared by 10 cm unless each point is moved to a common time with IMU motion.

[Qin and Shen](https://arxiv.org/abs/1808.00692) show the cost of neglect. With a 30 ms offset on EuRoC sequence MH_03, the error of OKVIS, which does not estimate the offset, rose from 0.28 m (at 5 ms) to 2.8 m, while online estimation kept it at 0.19 m.

### Extrinsics

Each sensor pair needs a transform with its own uncertainty. Calibrate offline, then keep small extrinsic corrections in the state when motion makes them observable. Freeze them on a robot that drives on flat ground at constant speed, because the data cannot separate extrinsic error from motion, and the estimate wanders. Methods are in [Camera Models Calibration](02_camera_models_calibration.md).

### Visual-inertial fusion

Camera and IMU fail differently. The IMU survives blur, darkness and textureless walls for a second or so and gives gravity and scale. The camera removes IMU drift. Reference designs:

- [OpenVINS](https://docs.openvins.com/): a filter (MSCKF) that marginalises features and keeps computation low.
- [VINS-Mono](https://arxiv.org/abs/1708.03852): sliding-window optimisation with one camera, plus loop closure in four degrees of freedom.
- [ORB-SLAM3](https://arxiv.org/abs/2007.11898): full map reuse; its authors report 3.6 cm average error for stereo-inertial on EuRoC drone sequences.

Expect trouble at start-up without motion, on elevators and vehicles (the IMU feels motion the camera does not see), and when a moving object fills the view.

### LiDAR-inertial fusion

The IMU predicts motion within a scan, and scan points then correct the state. [LIO-SAM](https://arxiv.org/abs/2007.00258) uses a factor graph, which makes GPS and loop closures easy to add. [FAST-LIO2](https://arxiv.org/abs/2107.06829) registers raw points to the map in an iterated Kalman filter and reports up to 100 Hz and rotation rates up to 1000 degrees per second. Long corridors and tunnels leave motion along the axis unconstrained. The fix is to detect small eigenvalues of the registration Hessian and to rely on other sensors in those directions. [FAST-LIVO2](https://arxiv.org/abs/2408.14035) adds a camera to the same filter, which helps where geometry is flat but textured.

### Learned fusion

Networks fuse features in a shared space. [BEVFusion](https://arxiv.org/abs/2205.13542) lifts camera features into the bird's-eye view of the LiDAR. In manipulation, [See, Hear, and Feel](https://arxiv.org/abs/2212.03858) fuses vision, audio and touch with attention for packing and pouring. A third pattern keeps the filter and learns one measurement: [TLIO](https://arxiv.org/abs/2007.01867) regresses displacement and its covariance from IMU data and feeds both to an EKF.

More inputs do not guarantee better results:

- [Wang et al. (CVPR 2020)](https://arxiv.org/abs/1905.12681) found the best single-modality network beating the jointly trained multimodal one, because modalities overfit at different speeds.
- [Yu et al.](https://arxiv.org/abs/2205.14951) found that most camera-LiDAR detectors fail when the LiDAR input is disrupted, since they lean on it.
- [Zhao et al. (2025)](https://arxiv.org/abs/2509.18644) removed proprioceptive state from visuomotor policies and reported success under changed table height rising from 0% to 85%. The state input had let policies memorise trajectories. Their setup used relative actions and wide-angle wrist cameras, so the result should not be read as a general rule.

Test for this directly: drop, freeze and delay each modality in turn and record task success.

### Gating by reliability

Before using a measurement, compare its innovation with what the filter expects:

\[
\nu^{\top}S^{-1}\nu\le\chi^2_{m,0.95}.
\]

The threshold is 5.99 for a 2D pixel measurement and 7.81 for a 3D point. A robust loss such as Huber or Cauchy softens the cut. Add physical checks the filter cannot see: image blur, exposure saturation, number of valid depth pixels, LiDAR point count and time since the last message.

One hazard deserves a rule. If the filter is wrong and overconfident, it rejects every correct measurement and drifts away. Count consecutive rejections, inflate the covariance after a set number, and re-initialise if that fails.

### Defaults

Start with a hardware-triggered stereo camera and IMU for indoor or flying robots, and LiDAR with IMU and wheel odometry for ground robots. Use PTP on Ethernet, a published open-source tightly coupled estimator, and a watchdog that reports which sensor the current estimate depends on.
""",
    "07_real_time_constraints": r"""
### Latency, throughput and jitter

**Latency** is the age of the information behind an action. **Throughput** is how many results arrive per second. A pipelined network can run at 30 Hz with 200 ms latency, and the robot still acts on old data. **Jitter** is the variation of latency. A constant delay can be modelled and compensated; an unpredictable one cannot. A real-time system meets its deadlines in the worst case; a fast average is a separate goal.

### A worked budget from exposure to motion

This example is a 30 Hz USB camera, a vision-language-action policy on a workstation over a local network, and a position-controlled arm. The policy figure is the 76 ms that [Black et al.](https://arxiv.org/abs/2506.07339) report for \(\pi_{0.5}\) with five denoising steps on an RTX 4090, and they report 10 to 20 ms for the network. The 100 ms arm lag is the value shown in the [UMI paper](https://arxiv.org/abs/2402.10329). The other rows are assumptions.

| Stage | Assumption | Time |
|---|---|---|
| Mid-exposure to end of exposure | 10 ms exposure | 5 ms |
| Sensor readout and USB transfer | 1280 x 720 YUV, 1.8 MB | 10 ms |
| Driver, copies, message passing | one process boundary | 3 ms |
| Resize, normalise, upload | three cameras | 5 ms |
| Policy inference | reported value | 76 ms |
| Network round trip | wired local network | 15 ms |
| Wait for next control tick | half of a 20 ms period | 10 ms |
| Arm follows the command | reported value | 100 ms |
| Total | | 224 ms |

An object moving at 0.2 m/s travels 45 mm in that time. An event also waits on average 17 ms for the next frame. If the robot executes a 0.5 s action chunk before looking again, the reaction to a surprise can take 0.7 s.

A policy twice as fast saves 38 ms. Predicting arm lag and sending commands ahead of time can recover much of the 100 ms at no computing cost.

### Why slow perception limits control

A pure delay \(\tau\) subtracts phase from a feedback loop. At crossover frequency \(f_c\) the loss is

\[
\Delta\varphi=360^{\circ}\, f_c\,\tau.
\]

If 30 degrees can be given up, a 100 ms delay limits the loop to 0.8 Hz of bandwidth and a 5 ms delay allows 17 Hz. This is why contact is stabilised by local force or impedance loops, and vision sets their targets.

| Layer | Typical rate | If a deadline is missed |
|---|---|---|
| Motor current loop, in firmware | 10-40 kHz | Drive faults |
| Joint torque or impedance control | 1 kHz | Protective stop, vibration |
| State estimation output | 100-1000 Hz | Stale feedback, instability |
| Trajectory and whole-body control | 50-500 Hz | Tracking error |
| Visual policy, action chunks | 1-50 Hz inference, 10-50 Hz actions | Pause or outdated motion |
| Language planner | 0.1-2 Hz | Slower task, no danger if held |

The Franka interface runs at [1 kHz](https://frankarobotics.github.io/docs/overview.html), and its [documentation](https://frankarobotics.github.io/docs/troubleshooting.html) asks that the time between reading state and writing a command stay within 500 µs. By contrast, the ROS 2 controller manager [defaults to 100 Hz](https://control.ros.org/rolling/doc/ros2_control/controller_manager/doc/userdoc.html), which must be raised deliberately.

### Asynchronous inference and action chunks

Predicting a chunk of future actions decouples the slow policy from the fast controller. [ACT](https://arxiv.org/abs/2304.13705) predicts 100 steps at 50 Hz. [Diffusion Policy](https://arxiv.org/abs/2303.04137) found an execution horizon of 8 steps best on most of its tasks, and interpolated 10 Hz commands to 125 Hz on a UR5. Longer execution hides latency and slows reaction.

There are three ways to run it:

- **Synchronous:** stop, infer, move. It is simple and safe for quasi-static tasks, with visible pauses.
- **Naive asynchronous:** infer while moving and switch when ready. The new chunk was planned from an old state, so motion jumps at the seam.
- **Conditioned asynchronous:** [real-time chunking](https://arxiv.org/abs/2506.07339) fixes the actions that will execute during inference and generates the rest to match them. It tolerated injected delays of 200 ms. A [later version](https://arxiv.org/abs/2512.05964) moves this conditioning into training and removes the runtime overhead.

Timestamps make all of this work. Drop actions whose execution time has passed, and align every observation stream to the slowest one. When UMI turned its latency matching off, success on a tossing task fell from 87.5% to 57.5%.

### ROS 2, DDS and the kernel

- **Message size.** [Kronauer et al.](https://arxiv.org/abs/2101.02074) found ROS 2 latency growing with payload above the 64 KB UDP fragment size, and up to 50% overhead over raw DDS. Raw images are far larger, so put camera driver and preprocessing in one process with intra-process or shared-memory transport.
- **Quality of service.** The [sensor data profile](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Concepts/Intermediate/About-Quality-of-Service-Settings.rst) uses best-effort delivery and a short queue. For control, keep a queue of one: the newest message is the useful one.
- **Executors.** Standard ROS 2 executors give no explicit control over callback order. A long image callback can delay a short control callback in the same executor. Separate them into threads with different priorities.
- **Kernel.** PREEMPT_RT became part of [mainline Linux in version 6.12](https://kernelnewbies.org/Linux_6.12) (November 2024). It bounds scheduling delay for real-time threads. It does nothing for GPU queues, page faults or memory allocation in your own loop.
- **Placement.** Keep the 1 kHz loop on isolated CPU cores or a separate controller, with locked memory, fixed CPU frequency and no logging inside the loop.

### How to measure

1. **Camera latency:** film a screen that shows the current time as a QR code and subtract, as UMI describes.
2. **Actuator latency:** command a sinusoid, record the measured motion and find the shift with cross-correlation.
3. **Software chain:** trace it. [ros2_tracing](https://arxiv.org/abs/2201.00393) adds 0.0033 ms per message on average.
4. **Scheduling:** run `cyclictest` for hours under full GPU, disk and network load.
5. **Report** median, 95th, 99th percentile and maximum, and log deadline misses during real tasks.

For perception modules, score accuracy at the moment the result arrives. [Li et al. (ECCV 2020)](https://arxiv.org/abs/2005.10420) did this for detection: an accurate detector fell from 38.0 to 6.2 AP once the world was allowed to move during inference. Choosing a faster model and adding tracking and forecasting raised the result to 17.8.

### Defaults

Give every message a capture time and every command an execution time. Compensate measured constant delays, bound the variable ones with a timeout, and define what the robot does when the policy is late: hold position, slow down, or finish a safe chunk. Hardware choices are covered in [Compute Latency and Deployment](../09_robot_platforms_and_hardware/05_compute_latency_and_deployment.md).
""",
}

READING = {
    "00_robot_perception_overview": [
        ("State Estimation for Robotics (Barfoot), 2nd edition draft PDF", "https://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser24.pdf"),
        ("Computer Vision: Algorithms and Applications (Szeliski), 2nd edition", "https://szeliski.org/Book/"),
        ("Past, Present, and Future of SLAM, IEEE T-RO 2016", "https://arxiv.org/abs/1606.05830"),
        ("Revisiting Active Perception, 2016", "https://arxiv.org/abs/1603.02729"),
        ("End-to-End Training of Deep Visuomotor Policies, 2015", "https://arxiv.org/abs/1504.00702"),
        ("Universal Manipulation Interface, 2024", "https://arxiv.org/abs/2402.10329"),
    ],
    "01_geometry_and_coordinate_frames": [
        ("A micro Lie theory for state estimation in robotics, 2018", "https://arxiv.org/abs/1812.01537"),
        ("On the Continuity of Rotation Representations in Neural Networks, CVPR 2019", "https://arxiv.org/abs/1812.07035"),
        ("Learning with 3D rotations, a hitchhiker's guide to SO(3), ICML 2024", "https://arxiv.org/abs/2404.11735"),
        ("An Analysis of SVD for Deep Rotation Estimation, 2020", "https://arxiv.org/abs/2006.14616"),
        ("Why and How to Avoid the Flipped Quaternion Multiplication, 2018", "https://arxiv.org/abs/1801.07478"),
        ("REP 103: Standard Units of Measure and Coordinate Conventions", "https://reps.openrobotics.org/rep-0103/"),
        ("REP 105: Coordinate Frames for Mobile Platforms", "https://reps.openrobotics.org/rep-0105/"),
    ],
    "02_camera_models_calibration": [
        ("A Flexible New Technique for Camera Calibration, IEEE TPAMI 2000", "https://www.microsoft.com/en-us/research/publication/a-flexible-new-technique-for-camera-calibration/"),
        ("Why Having 10,000 Parameters in Your Camera Model is Better Than Twelve, CVPR 2020", "https://arxiv.org/abs/1912.02908"),
        ("The Double Sphere Camera Model, 2018", "https://arxiv.org/abs/1807.08957"),
        ("mrcal: how to run a calibration", "https://mrcal.secretsauce.net/how-to-calibrate.html"),
        ("Kalibr: camera-IMU calibration guide", "https://github.com/ethz-asl/kalibr/wiki/camera-imu-calibration"),
        ("OpenCV calib3d reference (camera models and hand-eye solvers)", "https://github.com/opencv/opencv/blob/4.x/modules/calib3d/include/opencv2/calib3d.hpp"),
        ("EasyHeC: markerless hand-eye calibration, IEEE RA-L 2023", "https://arxiv.org/abs/2305.01191"),
        ("Online Temporal Calibration for Monocular Visual-Inertial Systems, IROS 2018", "https://arxiv.org/abs/1808.00692"),
    ],
    "03_depth_stereo_rgbd": [
        ("Intel RealSense Stereoscopic Depth Cameras, CVPR Workshops 2017", "https://arxiv.org/abs/1705.05548"),
        ("Tuning RealSense depth cameras for best performance", "https://dev.realsenseai.com/docs/tuning-depth-cameras-for-best-performance/"),
        ("Azure Kinect DK hardware specifications", "https://learn.microsoft.com/en-us/previous-versions/azure/kinect-dk/hardware-specification"),
        ("Open Challenges in Deep Stereo: the Booster Dataset, CVPR 2022", "https://arxiv.org/abs/2206.04671"),
        ("ClearGrasp: 3D Shape Estimation of Transparent Objects, 2019", "https://arxiv.org/abs/1910.02550"),
        ("D3RoMa: Disparity Diffusion-based Depth Sensing, 2024", "https://arxiv.org/abs/2409.14365"),
        ("FoundationStereo: Zero-Shot Stereo Matching, CVPR 2025", "https://arxiv.org/abs/2501.09898"),
    ],
    "04_motion_and_temporal_perception": [
        ("Lucas-Kanade 20 Years On: A Unifying Framework, 2004", "https://www.ri.cmu.edu/publications/lucas-kanade-20-years-on-a-unifying-framework/"),
        ("RAFT: Recurrent All-Pairs Field Transforms for Optical Flow, 2020", "https://arxiv.org/abs/2003.12039"),
        ("SEA-RAFT: Simple, Efficient, Accurate RAFT, 2024", "https://arxiv.org/abs/2405.14793"),
        ("RAFT-3D: Scene Flow using Rigid-Motion Embeddings, 2020", "https://arxiv.org/abs/2012.00726"),
        ("TAP-Vid: A Benchmark for Tracking Any Point, NeurIPS 2022", "https://arxiv.org/abs/2211.03726"),
        ("CoTracker3, 2024", "https://arxiv.org/abs/2410.11831"),
        ("TAPNext: Tracking Any Point as Next Token Prediction, 2025", "https://arxiv.org/abs/2504.05579"),
        ("Any-point Trajectory Modeling for Policy Learning, 2023", "https://arxiv.org/abs/2401.00025"),
    ],
    "05_state_estimation_and_uncertainty": [
        ("State Estimation for Robotics (Barfoot), 2nd edition draft PDF", "https://asrl.utias.utoronto.ca/~tdb/bib/barfoot_ser24.pdf"),
        ("Factor Graphs for Robot Perception, 2017", "https://www.cs.cmu.edu/~kaess/pub/Dellaert17fnt.pdf"),
        ("On-Manifold Preintegration for Real-Time Visual-Inertial Odometry, IEEE T-RO 2016", "https://arxiv.org/abs/1512.02363"),
        ("OpenVINS evaluation metrics (ATE, RPE, NEES)", "https://docs.openvins.com/eval-metrics.html"),
        ("What Uncertainties Do We Need in Bayesian Deep Learning?, NIPS 2017", "https://arxiv.org/abs/1703.04977"),
        ("Can You Trust Your Model's Uncertainty?, NeurIPS 2019", "https://arxiv.org/abs/1906.02530"),
        ("A Gentle Introduction to Conformal Prediction, 2021", "https://arxiv.org/abs/2107.07511"),
        ("Conformal prediction beyond exchangeability, 2022", "https://arxiv.org/abs/2202.13415"),
    ],
    "06_sensor_fusion": [
        ("VINS-Mono, 2017", "https://arxiv.org/abs/1708.03852"),
        ("OpenVINS documentation", "https://docs.openvins.com/"),
        ("FAST-LIO2: Fast Direct LiDAR-inertial Odometry, 2021", "https://arxiv.org/abs/2107.06829"),
        ("LIO-SAM, IROS 2020", "https://arxiv.org/abs/2007.00258"),
        ("VersaVIS: synchronised multi-camera visual-inertial sensor suite, Sensors 2020", "https://arxiv.org/abs/1912.02469"),
        ("IEEE 1588-2019 Precision Clock Synchronization Protocol", "https://standards.ieee.org/ieee/1588/6825/"),
        ("What Makes Training Multi-Modal Classification Networks Hard?, CVPR 2020", "https://arxiv.org/abs/1905.12681"),
        ("See, Hear, and Feel: Smart Sensory Fusion for Robotic Manipulation, CoRL 2022", "https://arxiv.org/abs/2212.03858"),
    ],
    "07_real_time_constraints": [
        ("Real-Time Execution of Action Chunking Flow Policies, NeurIPS 2025", "https://arxiv.org/abs/2506.07339"),
        ("Towards Streaming Perception, ECCV 2020", "https://arxiv.org/abs/2005.10420"),
        ("How Fast Is Too Fast? The Role of Perception Latency, IEEE RA-L 2019", "https://infoscience.epfl.ch/record/265878"),
        ("Latency Analysis of ROS2 Multi-Node Systems, 2021", "https://arxiv.org/abs/2101.02074"),
        ("ros2_tracing, IEEE RA-L 2022", "https://arxiv.org/abs/2201.00393"),
        ("Linux kernel documentation: real-time preemption", "https://docs.kernel.org/core-api/real-time/index.html"),
        ("ros2_control controller manager", "https://control.ros.org/rolling/doc/ros2_control/controller_manager/doc/userdoc.html"),
    ],
}
