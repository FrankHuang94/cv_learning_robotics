"""Topic notes and reading lists for the 01_history directory."""

NOTES = {
    "00_timeline_overview": r"""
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
""",
    "01_classical_robot_vision": r"""
### Scope

Classical robot vision covers roughly 1963 to 2000: explicit geometric models, hand-designed features and a designed controller. It produced the calibration and servoing theory that current robots still run. Mapping and SLAM are covered in [SfM SLAM and Visual Odometry](../04_3d_and_spatial_understanding/02_sfm_slam_and_visual_odometry.md).

### From block worlds to conveyor belts

Early laboratory systems assumed polyhedra, clean backgrounds and controlled light. Roberts (1963) recovered three-dimensional solids from images. Shakey (1966 to 1972) moved among large blocks in prepared rooms. Freddy II (1973 to 1976) located wooden parts with a video camera and assembled toy cars and boats. The cost of leaving the prepared room was visible in the Stanford Cart: Moravec's 1980 thesis reports about one meter every 10 to 15 minutes and roughly five hours for a 20-meter indoor course. Outdoors it hit an obstacle, and the thesis blames harsh light and shadows that moved between stops.

Industry took the opposite route and engineered the scene. CONSIGHT-I (1979) picked parts from conveyors by controlling the lighting. Horn and Ikeuchi (1984) described picking randomly oriented parts from a bin. The lesson that lasted is practical: an hour spent on lighting and fixtures often buys more reliability than a better algorithm.

### Visual servoing

Visual servoing closes the loop on image measurements. Hill and Park introduced the term in 1979 to separate it from systems that alternated between taking a picture and moving. Let \(\mathbf s\) be a feature vector, \(\mathbf s^{*}\) its goal and \(\mathbf v_c\) the camera's six-dimensional velocity. For a static target,

\[
\mathbf e=\mathbf s-\mathbf s^{*},\qquad \dot{\mathbf s}=L_s\,\mathbf v_c,\qquad \mathbf v_c=-\lambda\,\widehat{L_s}^{+}\,\mathbf e .
\]

\(L_s\) is the interaction matrix, also called the image Jacobian, and \(\widehat{L_s}^{+}\) is the pseudoinverse of its estimate. For a point at normalized image coordinates \((x,y)\) and depth \(Z\),

\[
L_{x}=\begin{bmatrix}-\frac{1}{Z}&0&\frac{x}{Z}&xy&-(1+x^{2})&y\\0&-\frac{1}{Z}&\frac{y}{Z}&1+y^{2}&-xy&-x\end{bmatrix}.
\]

Three facts follow from this matrix.

- Depth appears only in the translation columns. A depth estimate with the wrong scale changes speed and path, and the loop still converges if the error is moderate.
- Each point gives two rows, so six degrees of freedom need at least three points. Three points have singular configurations and four distinct camera poses with zero error, so use four or more.
- With more than six feature rows the pseudoinverse has a null space. Image-based control is then only locally stable and can stop in a local minimum.

The two archetypes differ in the choice of \(\mathbf s\).

| | Image-based (IBVS) | Position-based (PBVS) |
|---|---|---|
| Feature | Pixel coordinates of points or lines | Camera pose relative to the object |
| Needs | Rough depth and intrinsics | Calibrated camera and an object model |
| Behavior | Near-straight image paths; camera path can be odd | Direct 3D path; features may leave the view |
| Typical failure | Large rotation about the optical axis makes the camera retreat | Pose error becomes final positioning error |
| Stability | Local | Global, if the estimated pose is exact |

Weiss, Sanderson and Neuman published image-based schemes from 1985, Espiau, Chaumette and Rives gave the interaction matrix its general form in 1992, and Hutchinson, Hager and Corke wrote the standard tutorial in 1996. Hybrid 2-1/2D servoing (Malis and colleagues, 1999) controls part of the motion in the image and the rest in 3D to avoid both failures. If you teach the goal by showing it, IBVS cancels constant calibration errors, which is why it remains the default for the last centimeters of an insertion or docking motion.

### Calibration as enabling technology

PBVS and every open-loop "see, plan, move" system rest on two calibrations. Tsai (1987) calibrated off-the-shelf cameras for metrology, and Zhang (2000) reduced the requirement to a few views of a plane. Tsai and Lenz (1989) solved the hand-eye problem: for robot motions \(A_i\) and matching camera motions \(B_i\), find the fixed transform \(X\) with

\[
A_iX=XB_i .
\]

At least two motions with non-parallel rotation axes are required. In practice, 15 to 30 poses with large, varied rotations are a sensible starting point. An orientation error of 0.5 degrees in \(X\) shifts a target one meter away by about 9 mm, so rotation error usually dominates.

### What failed

- **Bottom-up reconstruction.** The plan of segmenting edges, recovering surfaces and then recognizing objects broke on texture, shadow and clutter. Errors made early could not be undone later.
- **Correspondence.** Servoing assumed that each feature was found and identified in every frame. Laboratory work used dots and markers to guarantee this.
- **Model dependence.** PBVS needed a geometric model for each object, which ruled out unstructured homes.
- **Open-loop use of vision.** One look followed by a blind motion transfers every calibration and actuation error to the gripper. Brooks's "Intelligence without representation" (1991) and Bajcsy's "Active perception" (1988) both attacked passive, one-shot perception.

### What survives

Current learned systems keep more of this than they advertise. Checkerboard or marker-board calibration precedes almost every depth-based pipeline. Marker tracking still provides ground truth. Eye-in-hand cameras on learned policies recover the main benefit of IBVS, since error shrinks in the image as the gripper approaches. Policies that output end-effector velocity from a wrist image are visual servo controllers whose features and gain matrix are learned. Two questions from this era remain useful for auditing them: which image error does the policy drive to zero, and what happens when that feature leaves the view?
""",
    "02_learning_based_robot_vision": r"""
### Scope

This note covers 1988 to about 2012, when learning entered robot vision with small models, designed features and little compute. Deep networks are covered in [Deep Robot Perception](04_deep_robot_perception.md). It is where distribution shift, cheap supervision and synthetic training images were first studied on robots.

### Road following: ALVINN and what replaced it

ALVINN (Pomerleau, NIPS 1988) was a three-layer network. Its 1217 inputs were a 30 by 32 video image, an 8 by 32 laser range image and one road-brightness feedback unit. It had 29 hidden units and 45 output units spread over steering curvature, so the answer was read from a peak of activity instead of a single number. It was trained on 1200 simulated road images and drove CMU's Navlab at 0.5 m/s along a 400 m wooded path.

In 1995 Navlab 5 steered 2797 of 2849 miles (98.2%) from Pittsburgh to San Diego. The program was RALPH, which estimated road curvature and compared the current brightness profile across the road with a stored template to find the lane offset. The network came first, and a narrower engineered method took over for the long demonstration.

### Why cloned policies drift

A cloned policy is trained on states the expert visits and tested on states it causes. Let \(\epsilon\) be its error rate on expert states, \(T\) the horizon and \(J\) the expected total cost with per-step cost at most 1. Ross and Bagnell showed that

\[
J(\hat\pi)\le J(\pi^{*})+T^{2}\epsilon ,
\]

and that the bound is tight for some problems: one mistake early can spoil every later step. DAgger (posted 2010) runs the learner, asks the expert to label the states the learner reached, adds them to the dataset and retrains. Its guarantee grows close to linearly in \(T\) when the expert can recover cheaply from the learner's mistakes. The price is an expert who labels states without controlling the robot, which is awkward for people. Later systems let the person take over and record the correction.

### Letting one sensor label another

Off-road driving supplied the era's best idea about data: a short-range, reliable sensor labels a long-range, ambiguous one.

- **Stanley (2005).** Lasers found obstacles reliably to about 22 m, which was safe only up to 25 mph, and the team estimated that the race needed 35 mph. Pixels inside the laser-confirmed drivable area trained a mixture of Gaussians over color, updated online. Classifying the rest of the image extended the road map beyond 70 m.
- **LAGR (DARPA's Learning Applied to Ground Robots).** Stereo was dependable only to 10 or 12 m, so planners drove "in a fog" into dead ends. Hadsell, LeCun and colleagues used stereo labels to train a classifier online over features from a deep network, and saw obstacles and paths from 5 m to beyond 100 m. It ran at 1 to 2 Hz beside an 8 to 10 Hz stereo avoidance loop, an early two-rate design.

### Learned grasping and recognition

| Problem | Features and learner | Reported result |
|---|---|---|
| Grasp point on novel objects (Saxena, 2006) | 459 edge, texture and color features; logistic regression; rendered training images | 87.5% grasp success on novel objects, 90% on familiar types |
| Pedestrian detection (Dalal and Triggs, 2005) | Histograms of oriented gradients; linear SVM | More than ten times fewer false positives than the best Haar wavelet detector tested |
| Place recognition (FAB-MAP, 2008) | Visual words with a tree model of co-occurrence | 48% and 37% recall at 100% precision on two outdoor datasets |
| Grasp rectangle (Jiang and colleagues, 2011) | Oriented rectangle in an RGB-D image; learned ranking | Representation later used by the Cornell dataset and early deep detectors |

Saxena's system predicted where to grasp directly from image patches and triangulated the point from two or more views, with no object model and no pose estimate. It skipped reconstruction, the step on which classical systems had failed. FAB-MAP made a different point. In mapping, a wrong loop closure can destroy the map, so the useful metric is recall at 100% precision, and the model must be able to say "I have not been here."

### What failed

- **Features set the ceiling.** With 459 numbers per patch, more data stopped helping early. Each new sensor or object class needed new feature design.
- **Small, private datasets.** Results came from tens of objects and one laboratory, so methods could not be compared.
- **Appearance shortcuts.** Color models trained online failed when obstacle and road shared a color. The LAGR authors cite this fragility as the reason for learning features.
- **Planar grasping.** The rectangle representation assumes a top-down approach, and neither points nor rectangles account for the hand colliding with clutter.

### What survives

- **Correction data.** Human takeover during deployment, now used in post-training of large policies, is DAgger with a more natural interface.
- **Discretized action outputs.** Predicting a distribution over bins reappears in RT-1 and RT-2, which use 256 bins per action dimension.
- **Cross-sensor labels.** Lidar-labeled camera networks and depth-supervised image models apply the Stanley recipe at larger scale.
- **Two-rate control.** A slow, far-seeing model above a fast, local loop is now the common layout for large models on robots.
- **Bag-of-words retrieval.** ORB-SLAM (2015) uses it for relocalization and loop detection.

A useful habit from the period is to plot closed-loop cost against horizon. If success falls much faster than per-step accuracy predicts, collect corrections from the learner's own states before collecting more expert demonstrations.
""",
    "03_rgbd_and_3d_perception": r"""
### Before cheap depth

Three-dimensional perception had good algorithms and expensive sensors. ICP (Besl and McKay, 1992) aligned two point sets by alternating nearest-neighbor matching with a rigid fit. Curless and Levoy (1996) averaged range scans into a volumetric signed distance function. Spin images (Johnson and Hebert, 1999) and FPFH (Rusu and colleagues, 2009) described local surface shape so that a model could be found without an initial guess. Robots fed these methods from laser scanners, often a planar lidar on a slow tilting mount.

### What Kinect measured, and where it failed

Kinect went on sale on November 4, 2010 as a game controller. It projects a fixed infrared speckle pattern, correlates the camera image with a stored reference image, and triangulates. With focal length \(f\) in pixels, baseline \(b\) and disparity \(d\),

\[
Z=\frac{fb}{d},\qquad \sigma_Z\approx\frac{Z^{2}}{fb}\,\sigma_d .
\]

Depth noise therefore grows with the square of range. Khoshelham and Elberink (2012) measured a random error from a few millimeters at 0.5 m to about 4 cm at 5 m, and a spacing between depth levels of about 7 cm at 5 m. A 640 by 480 depth image arrived at 30 Hz.

The failures follow from the measurement principle.

- **Sunlight** washes out the speckle, so in practice the sensor is for indoor use.
- **Glossy, dark and transparent surfaces** reflect the pattern away, absorb it or pass it through. The result is a hole or, for glass, the depth of whatever stands behind.
- **Shadows at depth edges.** The projector and camera see different sides of an object, which leaves a band of missing depth exactly where a gripper wants to place a finger.
- **Thin objects** smaller than the correlation window disappear.

The second-generation Kinect (November 2013) switched to time of flight. That removed the correlation window and introduced other errors, such as flying pixels at edges and multipath bias in corners.

### KinectFusion

KinectFusion (Newcombe and colleagues, ISMAR 2011) combined two older ideas on a GPU. It tracks each frame by ICP against the fused model instead of the previous frame, which removes most frame-to-frame drift, and it fuses depth into a truncated signed distance function. Each voxel \(p\) keeps a value and a weight:

\[
F_k(p)=\frac{W_{k-1}(p)\,F_{k-1}(p)+w_k(p)\,f_k(p)}{W_{k-1}(p)+w_k(p)},\qquad W_k(p)=W_{k-1}(p)+w_k(p).
\]

Here \(f_k(p)\) is the signed distance from the voxel to the surface seen in frame \(k\), cut off at a truncation band. Averaging many noisy frames yields a surface smoother than any single one. A \(512^3\) update took about 2 ms. At 16 bits each for value and weight, that volume needs 512 MiB, and spread over a 3 m room each voxel is about 6 mm wide.

The limits set the next five years of work.

| Limit of KinectFusion | Response |
|---|---|
| Memory grows with the cube of room size | Voxel hashing (Niessner and colleagues, 2013) stores blocks near surfaces only |
| Drift, with no loop closure | ElasticFusion (2015) deforms a surfel map; BundleFusion (2016) re-integrates frames after global pose optimization |
| Static scenes only | DynamicFusion (2015) estimates a warp field for non-rigid motion |
| Tracking is unconstrained when facing one flat wall | Add color, features or inertial measurements to the tracker |

### Depth in manipulation

The tabletop recipe of 2011 to 2015 was: fit the table plane with RANSAC, remove it, cluster the remaining points, match a model, refine with ICP, then plan a grasp. The Point Cloud Library (2011) packaged these steps. LINEMOD (2011) handled textureless objects, on which SIFT finds few keypoints, by matching templates of image gradients and surface normals.

The first Amazon Picking Challenge (2015) shows how standard this became: 22 of 26 teams used 3D sensing, and 20 of those used structured light or time of flight. It also exposed the weaknesses. Packages with reflective covers defeated many depth sensors, and one team taped an umbrella to its robot to block the overhead light.

PointNet (posted December 2016) then made point clouds a native network input. It applies one shared network to each point and combines the results with a maximum, so point order does not matter. 6-DOF GraspNet (2019) and Contact-GraspNet (2021) used such backbones to propose full 6-DoF grasps from a partial cloud, ending the reliance on object models.

### What failed

Depth alone did not solve semantics: a point cloud cluster has no name, and touching objects merge. Methods tuned to one sensor degraded on the next, because noise statistics differ between cameras. Mapping benchmarks reward global alignment, while a grasp needs an accurate local surface, so progress on one did not carry to the other.

### What survives

- **Signed distance fields as collision worlds.** nvblox builds them incrementally on the GPU for path planning, and planners such as cuRobo query distances and gradients.
- **Render or match, then refine.** ICP remains the last step in many industrial cells. FoundationPose (2023) keeps the loop and learns the comparison.
- **Learned repair of depth.** ClearGrasp (2019) estimates the geometry of transparent objects from color plus broken depth.
- **Active stereo with learned matching.** FoundationStereo (CVPR 2025) trains on one million synthetic stereo pairs and replaces the correlation step.

Contested today is whether policies need depth at all. Many large vision-language-action models take only color images, while voxel and point-based policies report better data efficiency on precise tasks. A fair test fixes the number of demonstrations and moves the camera, since viewpoint change is where explicit 3D should help. For sensor choice see [Depth Stereo RGB-D](../02_robot_perception_foundations/03_depth_stereo_rgbd.md).
""",
    "04_deep_robot_perception": r"""
### The import: pretrained features

AlexNet won the 2012 ImageNet challenge with 15.3% top-5 error against 26.2% for the runner-up. The result that mattered for robotics came a year later. R-CNN (posted November 2013) showed that a network trained on ImageNet classification, then fine-tuned on a small detection dataset, raised mean average precision on PASCAL VOC 2012 by more than 30% relative, to 53.3%. Its stated insight was a recipe: when labeled data is scarce, pretrain on a large auxiliary task and fine-tune. Robotics always has scarce labels.

### How the recipe entered manipulation

| System | Role of the network | Result |
|---|---|---|
| Lenz, Lee and Saxena (2013) | Two networks in cascade score grasp rectangles in RGB-D; trained with autoencoder pretraining | 84% success on Baxter, 89% on PR2 |
| Redmon and Angelova (2014) | ImageNet-pretrained AlexNet regresses grasps in one pass; depth replaces the blue channel | 88% on the Cornell dataset, 76 ms per image against 13.5 s for the Lenz detector |
| Pinto and Gupta (2015) | AlexNet convolution layers with an 18-way output over gripper angles; 50,000 self-labeled tries in 700 robot hours | 66% success on novel objects |
| Zeng and colleagues (2017) | Fully convolutional networks score suction and grasp at every pixel, before recognition | First place in the stowing task of the 2017 Amazon Robotics Challenge |

The blue-channel trick deserves attention. Adding a fourth input channel would have discarded the pretrained first layer, so the authors overwrote blue with depth, and features tuned on blue still helped. Pretrained weights had become more valuable than a clean input design. The same logic explains why robot policies today accept 224-pixel color images.

Zeng's order of operations also reversed the classical pipeline. Grasp first, then hold the object up and identify it. Grasping needs local geometry, which generalizes; naming needs instance knowledge, which does not.

### Robots that label their own data

Human grasp labels are biased and ambiguous, so groups let the robot try. Levine and colleagues (2016) collected more than 800,000 grasps over two months with 6 to 14 arms. Their network predicts the probability that a candidate gripper motion will end in a successful grasp, and a sampler picks the best motion at 2 to 5 Hz. Because the camera sees the gripper, no camera-to-robot calibration is needed. The failure rate was 20% with this continuous correction and 43% for an open-loop version. QT-Opt (2018) replaced the one-step target with Q-learning, used 580,000 grasps and about 800 robot hours on 7 robots, and reported 96% success on unseen objects, including learned regrasps.

These numbers also show the ceiling. Hundreds of robot hours bought one skill, for one gripper, over one kind of bin.

### Pixels to torques

Levine, Finn and colleagues (posted April 2015) trained a 92,000-parameter network from 240 by 240 images to joint torques on a PR2, using trajectory optimizers as teachers. Its lasting part is the spatial softmax, which turns each feature map \(a_c\) into one image coordinate:

\[
s_{cij}=\frac{e^{a_{cij}}}{\sum_{i',j'}e^{a_{ci'j'}}},\qquad \mathbf f_c=\sum_{i,j}s_{cij}\,(x_{ij},y_{ij}).
\]

The controller receives 32 learned points, a deliberate echo of visual servoing. The layer is cheap and data-efficient, and it fails when two similar objects are visible, because the expected coordinate lands between them.

### Synthetic supervision

- **Analytic labels.** Dex-Net 2.0 (2017) trained on 6.7 million synthetic depth images with grasp robustness computed from mechanics. It reported 93% on eight known adversarial objects. Depth has a smaller appearance gap than color.
- **Domain randomization.** Tobin and colleagues (2017) randomized textures, lights and cameras until reality looked like another sample. Localization reached 1.5 cm from simulated color images alone.
- **Pose estimation.** PoseCNN (2017) introduced YCB-Video, with 133,827 real frames, and still refined with ICP when depth was available. DOPE (2018), trained only on synthetic images, beat it on four of five objects and treated 2 cm as the largest error its gripper could absorb.
- **Contact.** OpenAI (2018) randomized friction and appearance together and transferred in-hand reorientation to a Shadow Hand.

### What failed

- **One network per task.** Changing the gripper, camera or bin meant new data.
- **Closed label sets.** Detectors knew their training classes; a robot in a home meets objects outside them.
- **Benchmark drift.** Accuracy on Cornell rectangles rose toward saturation, while real clutter stayed hard. Zeng's group measured about 80% for Dex-Net grasps on its own data, against more than 90% in the original reports, and blamed heavier, more varied objects and noisier commodity depth.
- **Confident errors.** Softmax scores were used as success probabilities without calibration, so a robot repeated the same failed grasp. Zeng's system needed an explicit rule against retrying.

### What survives

Class-agnostic instance segmentation remains a common front end for bin picking; Danielczuk and colleagues (2018) showed that Mask R-CNN can learn it from rendered depth alone. Per-pixel or per-point grasp scoring is still the default for parallel jaws and suction. Randomization is standard in simulation training. The spatial softmax remains a common pooling layer in small imitation policies. The largest inheritance is economic: this period established that pretraining comes from the internet, geometry from simulation, and only the last correction from the robot. The next step, adding language, is covered in [Multimodal and Foundation Models](05_multimodal_and_foundation_models.md).
""",
    "05_multimodal_and_foundation_models": r"""
### Three imports, 2021 to 2023

Robotics imported three things from outside: visual encoders pretrained without robot labels, image-text alignment, and language models. They arrived as separate modules and by mid-2023 had merged into one network.

CLIP (February 2021) supplied the alignment. An image encoder and a text encoder are trained on 400 million pairs so that matching embeddings \(u_i,v_i\) score higher than mismatched ones:

\[
\mathcal L=-\frac{1}{2N}\sum_{i=1}^{N}\left[\log\frac{e^{u_i^{\top}v_i/\tau}}{\sum_{j}e^{u_i^{\top}v_j/\tau}}+\log\frac{e^{u_i^{\top}v_i/\tau}}{\sum_{j}e^{u_j^{\top}v_i/\tau}}\right].
\]

It reached 76.2% zero-shot accuracy on ImageNet, equal to the original supervised ResNet-50. For a robot, the class list became a text string. The loss compares whole images with whole captions, so nothing in it asks for position, count or spatial relation. That gap explains most of the later design.

### How CLIP features entered robot policies

| Route | Example | What the robot gains | Limit |
|---|---|---|---|
| Frozen visual backbone | EmbCLIP (2021) | A frozen CLIP ResNet-50 and a small recurrent policy topped the RoboTHOR object-navigation board by 20 points | Tested in simulation |
| Semantic stream beside a spatial stream | CLIPort (2021) | CLIP says what, a Transporter network says where; nine real tasks from 179 image-action pairs | Planar pick and place |
| Text encoder only | PerAct (2022) | Language goal for a voxel policy; seven real tasks from 53 demonstrations | Vision still learned from scratch |
| Open-vocabulary detector as interface | MOO (2023) | OWL-ViT marks the named object, and the policy sees a mask | Limited to a few skill templates |
| Features stored in a map | VLMaps, CLIP-Fields (2022) | Search a building by text query | Static map; similarity gives no grasp |
| Trainable encoder inside a VLA | OpenVLA (2024) | SigLIP for semantics, DINOv2 for spatial detail | Trained on 970,000 robot demonstrations |

The two-encoder choice in OpenVLA is CLIPort's what-and-where split again. OK-Robot (January 2024) shows how far the modular route goes without training: 58.5% success at pick-and-drop in ten real homes, rising to 82.4% when clutter was removed. Its authors conclude that details of integration dominated the result.

### Does visual pretraining help control?

This was argued hard, and the evidence is mixed.

- **For.** R3M (2022), pretrained on Ego4D human video and frozen, improved success over training from scratch by more than 20% across 12 simulated tasks and beat CLIP features by more than 10%.
- **Against.** Hansen and colleagues (2022) found a small convolutional network with data augmentation competitive with frozen R3M and its peers. VC-1 (2023) tested 17 tasks and found no representation universally best.
- **Why.** Dasari and colleagues (2023) found on real robots that ImageNet, Kinetics and human-hand video beat Ego4D and RoboNet, about 40% against 30% success, and that the image distribution of the pretraining set matters more than its size. Burns and colleagues (2023) found that a vision transformer's segmentation ability predicts robustness better than ImageNet accuracy.

One result now looks settled for large policies: do not freeze. In OpenVLA's fine-tuning study, freezing the vision encoder gave 47.0% success against 69.7% for full fine-tuning.

### Language models as planners

SayCan (April 2022) combined two scores for each skill \(\pi\) with text label \(\ell_\pi\), given instruction \(i\) and state \(s\):

\[
\pi^{*}=\arg\max_{\pi}\;p(c_\pi\mid s,\ell_\pi)\;p(\ell_\pi\mid i).
\]

The language model rates usefulness and a learned value function rates feasibility. It planned correctly on 84% of 101 instructions and executed 74%. Code as Policies (2022) let the model write programs that call perception and control functions. VoxPoser (2023) had it compose 3D value maps for a motion planner. All three depended on a fixed skill library or perception API, and the planner learned of a physical failure only if someone built that feedback. Inner Monologue (2022) was the attempt to add it.

### Convergence on one network

RT-1 (December 2022) kept the parts separate inside one model: an ImageNet-pretrained EfficientNet, modulated by a sentence embedding, feeding a transformer. It had 35 million parameters, ran at 3 Hz, and learned from about 130,000 episodes gathered by 13 robots over 17 months. RT-2 (July 2023) wrote actions as text tokens, 256 bins per dimension, and co-trained a vision-language model on web data and robot data. It roughly doubled generalization over RT-1 and MOO. Its largest version, 55 billion parameters, ran at 1 to 3 Hz from the cloud. That rate set the agenda for the next phase, described in [Embodied AI 2024-2026](06_embodied_ai_2024_2026.md).

### What failed

- **Similarity as understanding.** Yuksekgonul and colleagues (2022) showed that contrastive models often ignore word order and relations, behaving like bags of words. "The cup left of the plate" and its reverse can score alike.
- **Frozen maps of features.** They go stale when objects move, and thresholds on similarity need tuning per building.
- **Text as the only interface.** Force, timing and exact contact location do not pass well through a sentence.

### What survives

CLIP-family encoders remain the vision front end of many VLAs; OpenVLA and π0 both use SigLIP. Open-vocabulary detection and promptable segmentation (Segment Anything, 2023) are the default way to name an object for a classical planner. High-level planning by a language model over a learned low-level policy is standard in long tasks, with the skill library replaced by a language-conditioned policy.
""",
    "06_embodied_ai_2024_2026": r"""
### The argument

The core ideas of this period were published by the end of 2023: actions as tokens on a vision-language model (RT-2), action chunks (ACT), diffusion over actions (Diffusion Policy) and pooled robot data (Open X-Embodiment). General robot policies then spread because six inputs became cheap or available within a few years, and each removed a different bottleneck.

### Six causes

| Input | Evidence | Bottleneck removed |
|---|---|---|
| Open data | Open X-Embodiment (October 2023): over 1M trajectories from 22 embodiments; DROID (March 2024): 76,000 trajectories in 564 scenes | A laboratory could pretrain without a fleet |
| Open VLM backbones | Prismatic and PaliGemma (2024); OpenVLA trained on 64 A100 GPUs for 14 days | Semantics no longer had to come from robot data |
| Cheap bimanual hardware | ALOHA under $20,000 and Mobile ALOHA $32,000, where a PR2 cost over $200,000; UMI gripper $73 plus a $298 camera kit | Dexterous data from many operators |
| Chunked flow and diffusion heads | ACT: 1% success at chunk length 1, 44% at 100; π0 drives robots at up to 50 Hz | Speed and multimodal actions |
| GPU simulation | Isaac Gym (2021); a quadruped policy for flat ground in under four minutes | Locomotion and whole-body control |
| Capital | Figure $675M (February 2024); Physical Intelligence $400M (November 2024) | Private datasets of 10,000 hours and more |

### How they combined

**Backbone plus action head.** RT-2 showed that web semantics transfer to actions, at 1 to 3 Hz with coarse bins. ACT and Diffusion Policy showed smooth dexterous control, one task at a time. π0 (October 2024) joined them: a 3-billion-parameter PaliGemma reads images and text, and a 300-million-parameter expert generates a chunk \(A\) by flow matching. With noise \(A_0\), data \(A_1\) and \(A_\tau=(1-\tau)A_0+\tau A_1\), it minimizes

\[
\mathbb E_{\tau,A_0,A_1}\left\|v_\theta(A_\tau,\tau,o)-(A_1-A_0)\right\|^{2}.
\]

The large model runs once per chunk, and only the small expert repeats, for ten integration steps. This reuse made a multi-billion-parameter model usable on a 50 Hz robot. The robot executes about half a second of actions between calls, so reaction to surprise is slower than the action rate suggests.

**Open data as the seed, private data as the bulk.** Open data proved that pooling helps: on small datasets, RT-1-X averaged 50% higher success, in relative terms, than the methods of the laboratories that supplied them. It also proved a condition. On Google's large dataset the same small model fell from 92% to 73%, and only the 55-billion-parameter RT-2-X recovered 91%. Capacity and data volume must rise together. In π0's training mixture open datasets were 9.1%; the rest was about 10,000 hours of its own. This is where capital entered the causal chain.

**Diversity over repetition.** Lin and colleagues (October 2024) ran more than 15,000 real rollouts and found that generalization follows roughly a power law in the number of environments and objects, while extra demonstrations per environment soon stop helping. π0.5 (April 2025) applied this at scale. Only 2.4% of the examples in its first training phase came from mobile manipulators doing household tasks, about 400 hours from around 100 homes, and it worked in homes it had not seen.

**From imitation to improvement.** Imitation is bounded by the demonstrator and leaves a long tail of failures. By late 2025 a leading recipe added reinforcement learning on the robot's own experience plus human corrections. Physical Intelligence reports that this (π\*0.6, November 2025) more than doubled throughput on some of its hardest tasks and roughly halved failures.

### A second lineage: legs

Walking and whole-body humanoid control followed a different path: large-scale reinforcement learning in GPU simulation, proprioception first, then transfer with randomized dynamics. It needed no web data and little teleoperation. It works because rigid-body contact with the ground is simulated well enough, and rewards for walking are easy to write. Neither holds for folding cloth. Many humanoid systems now stack the two: a controller trained in simulation below, a visual policy trained by imitation above. Unitree's G1, sold from about $16,000 in 2024, made such a body affordable, much as ALOHA had for arms.

### How strong is each causal claim?

- **Well supported:** action chunking, by ablation. Pretraining on many tasks: Toyota Research Institute's blind, randomized trials (July 2025) found that fine-tuned multitask policies need 3 to 5 times less data than training from scratch for equal performance.
- **Plausible, confounded:** the VLM backbone. π0's comparison model without VLM initialization is also much smaller, 470 million parameters, and the authors say they could not separate the two effects.
- **Contested:** whether a language-centered backbone is the right one. DreamZero (February 2026) builds on a video model and reports more than twice the generalization of leading VLAs to new tasks and environments. That claim comes from its authors.
- **Weak:** company capability claims without trial counts. Distributed, double-blind comparison such as RoboArena (2025) began only after the models had spread.

### What did not follow

Three expected effects had not appeared in published evidence by December 2026. The field did not gain a shared data flywheel, because the largest datasets stayed private. Generality did not bring industrial reliability, which still takes separate task-specific training. And semantic generalization ran ahead of physical generalization: a policy may recognize an unfamiliar tool and still have no motion for it. Each gap points to an input that is still expensive: public deployment data, supervised recovery from failure, and varied contact experience. [World Model vs VLA](../10_frontier_2024_2026/05_world_model_vs_vla.md) follows the technical side, and [Industry Status 2026](../10_frontier_2024_2026/08_industry_status_2026.md) covers funding and deployments.
""",
}

READING = {
    "00_timeline_overview": [
        ("Roberts, Machine Perception of Three-Dimensional Solids, MIT PhD thesis 1963", "https://dspace.mit.edu/handle/1721.1/11589"),
        ("Papert, The Summer Vision Project, MIT AI Memo 100, 1966", "https://dspace.mit.edu/handle/1721.1/6125"),
        ("SRI International, Shakey the Robot (project history)", "https://www.sri.com/hoi/shakey-the-robot/"),
        ("Moravec, Obstacle Avoidance and Navigation in the Real World by a Seeing Robot Rover, Stanford 1980", "https://frc.ri.cmu.edu/~hpm/project.archive/robot.papers/1975.cart/1980.html.thesis/"),
        ("Thrun et al., Stanley: The Robot that Won the DARPA Grand Challenge, Journal of Field Robotics 2006", "http://robots.stanford.edu/papers/thrun.stanley05.pdf"),
        ("Krizhevsky et al., ImageNet Classification with Deep Convolutional Neural Networks, NIPS 2012", "https://papers.nips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf"),
        ("Open X-Embodiment: Robotic Learning Datasets and RT-X Models, 2023", "https://arxiv.org/abs/2310.08864"),
        ("RoboJEPA: Scaling Robotic Latent World Models, 2026", "https://arxiv.org/abs/2610.10515"),
    ],
    "01_classical_robot_vision": [
        ("Chaumette and Hutchinson, Visual Servo Control Part I: Basic Approaches, IEEE Robotics and Automation Magazine 2006", "https://rainbow-doc.irisa.fr/pdf/2006_ieee_ram_chaumette.pdf"),
        ("Hutchinson, Hager and Corke, A Tutorial on Visual Servo Control, IEEE Transactions on Robotics and Automation 1996", "https://faculty.cc.gatech.edu/~seth/ResPages/pdfs/HutHagCor96.pdf"),
        ("Zhang, A Flexible New Technique for Camera Calibration, IEEE TPAMI 2000", "https://www.microsoft.com/en-us/research/publication/a-flexible-new-technique-for-camera-calibration/"),
        ("Moravec, Obstacle Avoidance and Navigation in the Real World by a Seeing Robot Rover, Stanford 1980", "https://frc.ri.cmu.edu/~hpm/project.archive/robot.papers/1975.cart/1980.html.thesis/"),
        ("Lowe, Object Recognition from Local Scale-Invariant Features, ICCV 1999", "https://www.cs.ubc.ca/~lowe/papers/iccv99.pdf"),
        ("Roberts, Machine Perception of Three-Dimensional Solids, MIT PhD thesis 1963", "https://dspace.mit.edu/handle/1721.1/11589"),
    ],
    "02_learning_based_robot_vision": [
        ("Pomerleau, ALVINN: An Autonomous Land Vehicle in a Neural Network, NIPS 1988", "https://papers.nips.cc/paper/1988/hash/812b4ba287f5ee0bc9d43bbf5bbe87fb-Abstract.html"),
        ("Ross, Gordon and Bagnell, A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning (DAgger), 2010", "https://arxiv.org/abs/1011.0686"),
        ("Saxena et al., Robotic Grasping of Novel Objects, NIPS 2006", "https://papers.nips.cc/paper_files/paper/2006/hash/22722a343513ed45f14905eb07621686-Abstract.html"),
        ("Thrun et al., Stanley: The Robot that Won the DARPA Grand Challenge, Journal of Field Robotics 2006", "http://robots.stanford.edu/papers/thrun.stanley05.pdf"),
        ("Hadsell et al., Learning Long-Range Vision for Autonomous Off-Road Driving, Journal of Field Robotics 2009", "http://yann.lecun.com/exdb/publis/pdf/hadsell-jfr-09.pdf"),
        ("Cummins and Newman, FAB-MAP: Probabilistic Localization and Mapping in the Space of Appearance, IJRR 2008", "https://www.robots.ox.ac.uk/~mobile/Papers/IJRR_2008_FabMap.pdf"),
        ("Dalal and Triggs, Histograms of Oriented Gradients for Human Detection, CVPR 2005", "https://lear.inrialpes.fr/people/triggs/pubs/Dalal-cvpr05.pdf"),
        ("No Hands Across America home page, Carnegie Mellon 1995", "https://www.cs.cmu.edu/~tjochem/nhaa/nhaa_home_page.html"),
    ],
    "03_rgbd_and_3d_perception": [
        ("Newcombe et al., KinectFusion: Real-Time Dense Surface Mapping and Tracking, ISMAR 2011", "https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/ismar2011.pdf"),
        ("Khoshelham and Elberink, Accuracy and Resolution of Kinect Depth Data for Indoor Mapping Applications, Sensors 2012", "https://www.mdpi.com/1424-8220/12/2/1437"),
        ("Whelan et al., ElasticFusion: Dense SLAM Without A Pose Graph, RSS 2015", "https://www.roboticsproceedings.org/rss11/p01.html"),
        ("Dai et al., BundleFusion: Real-time Globally Consistent 3D Reconstruction using On-the-fly Surface Re-integration, 2016", "https://arxiv.org/abs/1604.01093"),
        ("Qi et al., PointNet: Deep Learning on Point Sets for 3D Classification and Segmentation, CVPR 2017", "https://arxiv.org/abs/1612.00593"),
        ("Sajjan et al., ClearGrasp: 3D Shape Estimation of Transparent Objects for Manipulation, 2019", "https://arxiv.org/abs/1910.02550"),
        ("Millane et al., nvblox: GPU-Accelerated Incremental Signed Distance Field Mapping, ICRA 2024", "https://arxiv.org/abs/2311.00626"),
        ("Wen et al., FoundationStereo: Zero-Shot Stereo Matching, CVPR 2025", "https://arxiv.org/abs/2501.09898"),
    ],
    "04_deep_robot_perception": [
        ("Girshick et al., Rich Feature Hierarchies for Accurate Object Detection and Semantic Segmentation (R-CNN), CVPR 2014", "https://arxiv.org/abs/1311.2524"),
        ("Lenz, Lee and Saxena, Deep Learning for Detecting Robotic Grasps, 2013", "https://arxiv.org/abs/1301.3592"),
        ("Redmon and Angelova, Real-Time Grasp Detection Using Convolutional Neural Networks, ICRA 2015", "https://arxiv.org/abs/1412.3128"),
        ("Levine et al., End-to-End Training of Deep Visuomotor Policies, 2015", "https://arxiv.org/abs/1504.00702"),
        ("Levine et al., Learning Hand-Eye Coordination for Robotic Grasping with Deep Learning and Large-Scale Data Collection, 2016", "https://arxiv.org/abs/1603.02199"),
        ("Tobin et al., Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World, 2017", "https://arxiv.org/abs/1703.06907"),
        ("Mahler et al., Dex-Net 2.0, RSS 2017", "https://arxiv.org/abs/1703.09312"),
        ("Zeng et al., Robotic Pick-and-Place of Novel Objects in Clutter with Multi-Affordance Grasping and Cross-Domain Image Matching, 2017", "https://arxiv.org/abs/1710.01330"),
    ],
    "05_multimodal_and_foundation_models": [
        ("Radford et al., Learning Transferable Visual Models From Natural Language Supervision (CLIP), 2021", "https://arxiv.org/abs/2103.00020"),
        ("Shridhar et al., CLIPort: What and Where Pathways for Robotic Manipulation, CoRL 2021", "https://arxiv.org/abs/2109.12098"),
        ("Khandelwal et al., Simple but Effective: CLIP Embeddings for Embodied AI, CVPR 2022", "https://arxiv.org/abs/2111.09888"),
        ("Ahn et al., Do As I Can, Not As I Say: Grounding Language in Robotic Affordances (SayCan), 2022", "https://arxiv.org/abs/2204.01691"),
        ("Majumdar et al., Where Are We in the Search for an Artificial Visual Cortex for Embodied Intelligence? (VC-1), 2023", "https://arxiv.org/abs/2303.18240"),
        ("Dasari et al., An Unbiased Look at Datasets for Visuo-Motor Pre-Training, CoRL 2023", "https://arxiv.org/abs/2310.09289"),
        ("RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control, 2023", "https://arxiv.org/abs/2307.15818"),
        ("Liu et al., OK-Robot: What Really Matters in Integrating Open-Knowledge Models for Robotics, 2024", "https://arxiv.org/abs/2401.12202"),
    ],
    "06_embodied_ai_2024_2026": [
        ("Zhao et al., Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware (ALOHA, ACT), 2023", "https://arxiv.org/abs/2304.13705"),
        ("Black et al., π0: A Vision-Language-Action Flow Model for General Robot Control, RSS 2025", "https://arxiv.org/abs/2410.24164"),
        ("Lin et al., Data Scaling Laws in Imitation Learning for Robotic Manipulation, 2024", "https://arxiv.org/abs/2410.18647"),
        ("Physical Intelligence, π0.5: a Vision-Language-Action Model with Open-World Generalization, 2025", "https://arxiv.org/abs/2504.16054"),
        ("TRI LBM Team, A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation, 2025", "https://arxiv.org/abs/2507.05331"),
        ("Rudin et al., Learning to Walk in Minutes Using Massively Parallel Deep Reinforcement Learning, CoRL 2021", "https://arxiv.org/abs/2109.11978"),
        ("World Action Models are Zero-shot Policies (DreamZero), 2026", "https://arxiv.org/abs/2602.15922"),
    ],
}
