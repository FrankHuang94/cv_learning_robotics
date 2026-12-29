"""Topic notes for 04_3d_and_spatial_understanding."""

NOTES = {
    "00_overview": r"""
### Choose the representation from the query

Start from the question the planner, controller or policy asks, then check that the answer refreshes as fast as the scene changes. The figures below come from different papers and hardware, so read them as orders of magnitude.

| Query | Representation | Cost (one published figure) | Update rate |
|---|---|---|---|
| Where am I? | Sparse landmarks or LiDAR submap, plus pose graph | cuVSLAM stereo tracking: 1.8 ms per frame on a Jetson AGX Orin (company-reported) | Camera or LiDAR rate |
| How far is the nearest surface, and in which direction? | TSDF fused into an ESDF on a voxel hash | nvblox: about 3 ns per batched distance query on a Jetson Xavier AGX | Depth-camera rate on a GPU |
| Is this volume free, occupied or unseen? | Log-odds octree (OctoMap) | 130 MB for a 292 × 167 × 28 m campus at 20 cm | About 10 Hz onboard a humanoid |
| Where can a foot or wheel go? | 2.5D elevation map | 6.9 ms per 43,000-point scan, 10 × 10 m at 4 cm, Jetson Xavier | 16–50 Hz |
| Which surface am I about to touch? | Segmented point cloud, or object mesh with a tracked pose | FoundationPose tracking: about 32 Hz | Camera rate |
| What would a camera see from there? | 3D Gaussians or NeRF | 734 MB and 42 min of fitting per Mip-NeRF 360 scene | Offline, or a few frames per second in Gaussian SLAM |
| Where is the thing the instruction names? | Object list or feature field | F3RM: 100 s of scanning plus 90 s of fitting | On keyframes |
| What will be where in a second? | Point tracks, scene flow, forecast occupancy | ZeroFlow: 29 ms per LiDAR scan pair on a V100 | 10–30 Hz |

The other notes in this section cover each row: [point clouds, voxels and meshes](../04_3d_and_spatial_understanding/01_point_clouds_voxels_meshes.md), [SLAM](../04_3d_and_spatial_understanding/02_sfm_slam_and_visual_odometry.md), [neural fields](../04_3d_and_spatial_understanding/03_neural_scene_representations.md), [Gaussian splatting](../04_3d_and_spatial_understanding/04_3d_gaussian_splatting_for_robotics.md), [4D scenes](../04_3d_and_spatial_understanding/05_dynamic_4d_scene_understanding.md) and [occupancy](../04_3d_and_spatial_understanding/06_occupancy_and_world_representation.md). Object lists and scene graphs are in [semantic mapping](../03_core_robotics_cv_problems/06_semantic_mapping_for_navigation.md).

### How representations convert into each other

| From | To | Method | Lost or assumed |
|---|---|---|---|
| Posed depth | Point cloud | Back-projection | Free-space rays, unless the sensor origin is stored |
| Posed depth | Occupancy or TSDF | Ray casting, weighted averaging | Detail below the voxel size |
| TSDF | ESDF | Distance propagation from the surface voxels | Inherits every TSDF gap |
| TSDF or neural SDF | Mesh | Marching cubes on a grid | The record of which space was unseen |
| Oriented points | Mesh | Poisson reconstruction | Invents surface across holes |
| Gaussians | Mesh | Render depth, fuse a TSDF, marching cubes | Semi-transparent and view-dependent effects |
| Images | Point map | Feed-forward network | Metric scale, unless the model or another sensor supplies it |

Most of these steps discard information that cannot be recovered. A mesh does not record which regions were never observed, and a point cloud without sensor origins cannot be turned back into free space. Store the posed depth keyframes as the source of truth. When a loop closure moves old poses, the derived layers have to be re-fused from those keyframes or corrected submap by submap.

### A reasonable default stack

For a mobile manipulator with one or more depth cameras and an onboard GPU:

- **State:** visual-inertial or LiDAR-inertial odometry, with loop closure in a separate thread. Everything below consumes its poses.
- **Collision layer:** TSDF and ESDF at 2–5 cm for the workspace, with people and other movers held in a separate decaying occupancy layer.
- **Object layer:** segmented instances with a mesh, pose, timestamp and feature vector. This is what language and task planning query.
- **Contact layer:** the live, unfused depth or wrist view, because map error after fusion is often larger than a grasp tolerance.
- **Offline layer:** splats or meshes reconstructed from logs for simulation and review.

Keep the layers in one frame tree and timestamp each of them. Many failures blamed on the map are pose or time offsets between layers.

### What is settled and what is contested

- **Settled:** collision checking uses distance or occupancy, and photorealistic rendering uses splats. Research planners that run directly on splats exist, but the common practice is a separate geometry layer.
- **Contested: whether manipulation policies need explicit 3D input.** Most vision-language-action models consume only RGB. In the other direction, 3D Diffusion Policy reported a 24.2% relative improvement over its baselines across 72 simulated tasks using sparse point clouds and as few as 10 demonstrations. That evidence comes from small datasets, and whether the gain survives at the data scale of the largest policies is open.
- **Contested: whether feed-forward point maps replace explicit mapping.** They remove calibration and feature matching. They do not yet give calibrated uncertainty, an explicit unknown state, or cheap correction after a loop closure, so current systems pair them with an optimizer.
""",
    "01_point_clouds_voxels_meshes": r"""
### What each format costs

- **Point cloud.** A 640 × 480 depth frame is 307,200 points, or 3.7 MB as three 32-bit floats per point and about 110 MB/s at 30 Hz. A 64-beam LiDAR with 1,024 columns at 10 Hz produces 655,360 points/s.
- **Dense voxels.** A 10 × 10 × 3 m room is 2.4 million voxels at 5 cm and 300 million at 1 cm. At 8 bytes per voxel (distance and weight) that is 19 MB and 2.4 GB.
- **Mesh.** A closed triangle mesh has about two faces per vertex, so 100,000 vertices need roughly 3.6 MB for positions and indices. Storage is small; changing the topology when the scene changes is the expensive part.

### Spatial index: KD-tree, voxel hash or octree

| Structure | Lookup | Good at | Weak at |
|---|---|---|---|
| KD-tree | Logarithmic, exact nearest neighbor | Registration and normals on uneven density | Rebuilding as points stream in |
| Voxel hash | Constant on average | Streaming fusion, GPU blocks, large scenes | One fixed resolution; collisions and block overhead |
| Octree (OctoMap) | Proportional to tree depth | Large free regions, multi-resolution queries, explicit free space | Slower insertion, poor GPU fit |

Published numbers show the trade. OctoMap stores a 44 × 18 × 3 m corridor at 5 cm in 42 MB against 79 MB for a dense grid, and a 292 × 167 × 28 m campus at 20 cm in 130 MB against 649 MB. With a 16-level tree, 1 cm voxels span 655 m. The ikd-Tree used by FAST-LIO2 inserts, deletes and rebalances incrementally, and used 4% of the running time of a static KD-tree in its authors' tests. Hashing in the style of Nießner et al. allocates blocks only near observed surfaces; nvblox uses 8 × 8 × 8 voxel blocks on the GPU.

### Normals

Take the 10–30 nearest neighbors of a point, or those within a radius, and compute their covariance. The eigenvector with the smallest eigenvalue is the normal, and the ratio of that eigenvalue to the sum of all three measures local curvature. The sign is arbitrary, so flip each normal toward the sensor. A small radius amplifies depth noise, while a large one rounds the edges a gripper needs. Remove flying pixels at depth discontinuities first, since they create false slanted surfaces between foreground and background.

### Registration

ICP alternates between matching points and solving for the transform \(T\). Point-to-plane ICP minimizes the error along the target normal \(n_i\):

\[
E_{\text{plane}}(T)=\sum_i \left(n_i^\top (T p_i - q_i)\right)^2
\]

Generalized ICP (RSS 2009) gives both sides a local covariance \(C_i\), which makes it a plane-to-plane method:

\[
E_{\text{GICP}}(T)=\sum_i d_i^\top \left(C_i^{q}+R\,C_i^{p}R^\top\right)^{-1} d_i,\qquad d_i=q_i-T p_i
\]

- **Point-to-point** needs no normals. KISS-ICP adds a motion model, an adaptive match threshold and a robust kernel, and reports 0.50% translational drift on KITTI sequences 00–10. It runs at about 38 Hz with motion compensation and uses one parameter set across sensors.
- **Point-to-plane and GICP** converge in fewer iterations on structured scenes. The small_gicp library is a good parallel implementation.
- **Global registration** is required when the initial guess is poor. Match FPFH or learned descriptors, solve robustly, then refine with ICP. TEASER++ tolerates more than 99% outlier correspondences and runs in milliseconds.
- **Degeneracy** is the main failure. In a tunnel or along a flat wall, one direction of \(T\) is unconstrained and ICP slides without a large residual. Check the smallest eigenvalues of the normal matrix and let the IMU or wheel odometry hold that direction.

### Learned backbones

PointNet++ (2017) samples centers, groups neighbors in balls and applies a shared MLP with max pooling. Sparse convolution networks such as MinkowskiNet convolve only over occupied voxels. Point Transformer V3 (CVPR 2024) replaces neighbor search with space-filling-curve ordering, so attention covers 1,024 points per patch.

| Backbone | ScanNet validation mIoU | nuScenes inference time | Memory |
|---|---|---|---|
| MinkUNet | 72.2 | 48 ms | 1.7 GB |
| Point Transformer V2 | 75.4 | 146 ms | 12.3 GB |
| Point Transformer V3 | 77.5 | 44 ms | 1.2 GB |

These are the PTv3 authors' measurements. LitePT (CVPR 2026) reports matching or better accuracy on a range of tasks with 3.6 times fewer parameters and twice the speed.

Segmentation rankings do not transfer to policy learning. In 3D Diffusion Policy's encoder ablation, a small MLP with max pooling averaged 78.3% success, while PointNet++, PointNeXt and Point Transformer trained from scratch stayed below 3%. The authors traced most of PointNet's own deficit to its T-Net and batch normalization layers.

### Meshing

- **Marching cubes** looks at the signs at the eight corners of each cell (256 cases, 15 up to symmetry) and interpolates the zero crossing. It needs a signed field and cannot represent structure thinner than about two voxels.
- **Poisson reconstruction** solves for an indicator function whose gradient matches the oriented normals. It resists noise and produces closed surfaces, so trim regions with low sample density or the robot will plan around invented geometry.

**Defaults:** voxel-hashed TSDF with marching cubes online; screened Poisson for clean offline object scans; voxel downsampling before any registration. Glass, polished metal and thin cables fail in every format because the depth sensor never measured them; see [depth, stereo and RGB-D](../02_robot_perception_foundations/03_depth_stereo_rgbd.md).
""",
    "02_sfm_slam_and_visual_odometry": r"""
### Three problems that share one geometry

- **Structure from motion (SfM)** takes an unordered image set and solves offline for cameras and points with global bundle adjustment.
- **Visual odometry (VO)** estimates motion from a recent window of frames. Its error grows without bound along the path.
- **SLAM** adds a persistent map, relocalization and loop closure, so error stays bounded in places the robot revisits.

### Front end and back end

The front end turns images into constraints: tracked features, photometric residuals, or learned matches. The back end finds the most probable states given all constraints, usually as a factor graph over poses, landmarks, velocities and IMU biases:

\[
X^{*}=\arg\min_{X}\sum_{k}\rho\!\left(r_k(X_k)^\top \Sigma_k^{-1} r_k(X_k)\right)
\]

The robust kernel \(\rho\) limits the damage from wrong matches. To keep cost constant, a sliding-window estimator marginalizes old states \(m\) into a prior on the kept states \(b\) through the Schur complement:

\[
\Lambda_{\text{prior}}=\Lambda_{bb}-\Lambda_{bm}\Lambda_{mm}^{-1}\Lambda_{mb}
\]

This freezes the linearization point of the removed states and couples the remaining ones. Repeated relinearization elsewhere then makes the filter overconfident, which is why estimators use first-estimate Jacobians or keep keyframes for re-optimization.

Front ends fall into three families:

- **Feature-based** (ORB-SLAM3) minimizes reprojection error on matched corners. The same descriptors serve relocalization and wide baselines. It fails on blank walls and motion blur.
- **Direct** (DSO) minimizes photometric error on high-gradient pixels. It uses weak texture better, and it needs small motion, photometric calibration and preferably a global shutter.
- **Learned** (DROID-SLAM, DPVO) predicts flow or patch updates and feeds them to a differentiable bundle adjustment layer. It loses track far less often and needs a GPU.

### Scale and inertial sensing

A single moving camera recovers translation only up to scale, and that scale drifts. Stereo baseline, depth, wheel odometry or an IMU fixes it. Visual-inertial odometry (VIO) also makes roll and pitch observable, while global position and yaw remain free. Scale from an IMU requires changing acceleration: a wheeled robot at constant velocity is a degenerate case, and starting a monocular VIO while standing still is the classic initialization failure. Preintegration compresses the IMU samples between two keyframes into one factor.

### Loop closure

Retrieve candidate places by image descriptor, verify them geometrically, add a relative-pose factor, optimize the pose graph, then optionally rerun bundle adjustment. One false loop in a building with repeated corridors can bend the whole map, so prefer missed loops to false ones and use robust or switchable loop factors. Mapping layers must be told when old poses move.

### Published accuracy

Mean absolute trajectory error (ATE) on the 11 EuRoC drone sequences:

| System | Input | Mean ATE | Remark |
|---|---|---|---|
| DSO | Monocular | 0.601 m | No loop closure; one sequence alone is 3.81 m |
| ORB-SLAM3 | Monocular | 0.041 m | Average excludes V203, which it fails |
| VINS-Mono | Monocular + IMU | 0.110 m | Run by the ORB-SLAM3 authors |
| ORB-SLAM3 | Stereo + IMU | 0.035 m | Completes all 11 |
| DROID-SLAM | Monocular | 0.022 m | 20 frames/s on two RTX 3090 GPUs |
| MASt3R-SLAM | Monocular | 0.041 m calibrated, 0.164 m uncalibrated | One RTX 4090 |

Monocular results are aligned with a similarity transform that removes scale error, so they flatter the method compared with stereo or inertial rows. EuRoC rooms are also small. On the 0.9–2.7 km outdoor TUM-VI sequences, stereo-inertial ORB-SLAM3 ends 5 to 55 m off. For LiDAR, drift of 0.5% of distance on KITTI is typical of good odometry. DSO's average shows why failure counts belong next to means.

### What feed-forward geometry changes

DUSt3R-style networks predict point maps that work across wide baselines and unknown cameras, where feature matching collapses. Limits are concrete. VGGT's backbone takes 3.1 s and 21 GB for 100 frames on an H100, and 40.6 GB for 200. VGGT-SLAM showed that uncalibrated submaps can differ by a 15-degree-of-freedom projective transform, so aligning them with rotation, translation and scale is insufficient. The current best use is as a matcher, initializer and relocalizer inside an optimizing SLAM system.

### What to run on a robot today

- **Jetson with stereo cameras:** cuVSLAM, one to several stereo pairs plus IMU. Switch the depth camera's infrared projector off on the frames used for tracking, because its dots move with the robot.
- **Vendor-neutral open source:** OpenVINS (an MSCKF filter) for light odometry, ORB-SLAM3 when map reuse matters (GPLv3 license), OKVIS2-X when you also want dense submaps, LiDAR or GNSS.
- **LiDAR:** FAST-LIO2 with an IMU, KISS-ICP without one, plus a pose graph for loops.
- **Multi-session RGB-D or LiDAR in ROS:** RTAB-Map.
- **Offline:** COLMAP, which has included the GLOMAP global pipeline since version 4.0 (March 2026).

Fuse wheel or leg odometry, log tracked-feature counts and innovation size, and stop the robot when they leave their normal range. Uncertainty handling is covered in [state estimation](../02_robot_perception_foundations/05_state_estimation_and_uncertainty.md).
""",
    "03_neural_scene_representations": r"""
### Radiance fields

A neural radiance field (NeRF) is a function from position \(x\) and view direction \(d\) to density \(\sigma\) and color \(c\). The color of a camera ray \(r(t)=o+td\) is

\[
C(r)=\int_{t_n}^{t_f} T(t)\,\sigma(r(t))\,c(r(t),d)\,dt,\qquad T(t)=\exp\!\left(-\int_{t_n}^{t}\sigma(r(s))\,ds\right)
\]

and is evaluated with samples spaced \(\delta_i\) apart:

\[
\hat C(r)=\sum_i T_i\left(1-e^{-\sigma_i\delta_i}\right)c_i,\qquad T_i=\exp\!\left(-\sum_{j=1}^{i-1}\sigma_j\delta_j\right)
\]

Posed images are the only supervision. The original model used 64 coarse and 128 additional fine samples per ray, occupied 5 MB and trained for one to two days on a V100. Instant-NGP replaced most of the network with a multiresolution hash grid of features and cut training to seconds or minutes.

Density has no natural surface. A mesh extracted at an arbitrary density threshold is noisy, which leads to the second family.

### Signed distance fields

Here the network outputs signed distance \(f(x)\), regularized toward \(\lVert\nabla f\rVert=1\) (the eikonal condition). NeuS and VolSDF convert \(f\) to density for image supervision, so the zero level set is the surface. On the DTU object benchmark NeuS reaches 0.84 mm mean Chamfer distance against 1.49 mm for NeRF, each with more than 12 hours of training.

With a depth camera, distance can be supervised directly. iSDF (RSS 2022) trains online from posed depth at 33 ms per step, stores about 1 MB of weights plus some 20 keyframes for a room, and stayed under 6 cm SDF error at the end of its test sequences. It supplies distances and gradients far from surfaces, where a truncated map has none. HIO-SDF, tested on other scenes, measured iSDF at 10.3 cm global error and its own grid-plus-network hybrid at 5.6 cm.

### Neural fields as a SLAM map

| System | Map | Tracking / mapping time | Mean ATE on three TUM RGB-D sequences |
|---|---|---|---|
| iMAP (ICCV 2021) | One MLP, 1 MB | 101 / 448 ms | 4.2 cm |
| NICE-SLAM (CVPR 2022) | Feature grids with pretrained decoders, 12 MB on Replica | 47 / 130 ms | 2.5 cm |
| ORB-SLAM2 (reference) | Sparse landmarks | Camera rate on a CPU | 1.0 cm |

A single network forgets old regions while it learns new ones, so iMAP replays selected keyframes. NICE-SLAM localizes updates by storing features in grids. Both fill small unobserved holes plausibly, which helps rendering and is dangerous for planning. Neither beat a sparse feature system on pose accuracy.

### Feature fields

A field can also output a feature vector trained to match a 2D foundation model in every view. LERF distills multi-scale CLIP features, so a text prompt produces a 3D relevancy map; the paper reports up to 45 minutes from phone capture to result and about 20 GB of GPU memory. F3RM adapts the idea to grasping. It scans a table with 50 images in 100 s, fits the field in about 90 s, and optimizes a 6-DoF gripper pose from two demonstrations. It succeeded on 31 of 50 language queries. Of the 19 failures, 13 came from CLIP treating phrases as bags of words ("mug on a can of spam" attracted it to the can).

The lasting lesson is that fusing 2D features across views in 3D cleans them up. The same recipe now runs on Gaussians and on object maps at lower cost.

### Why robotics mostly moved on

- **Rendering cost.** Each ray needs many network queries, whereas splats are rasterized. On the Mip-NeRF 360 scenes, Mip-NeRF 360 scores 27.69 dB at 0.06 frames/s after 48 h of training; 3D Gaussian Splatting scores 27.21 dB at 134 frames/s after 42 min.
- **Editing.** Moving a cup means retraining shared weights. Explicit primitives can be moved directly.
- **No unknown state.** The network returns a value everywhere, including places no camera saw.
- **Per-scene optimization.** Feed-forward models such as VGGT now return geometry for a handful of images in under a second.

### Where implicit fields still win

- **Smooth distance with gradients** for trajectory optimization, especially for the robot's own links: a learned link SDF is compact and differentiable, and configuration-space distance fields extend this to joint space.
- **Unknown objects from partial views.** BundleSDF tracks a novel object and builds its neural SDF at the same time. FoundationPose builds a neural object field when no CAD model exists.
- **Large LiDAR maps.** SHINE-Mapping stores features in a sparse octree. PIN-SLAM attaches them to neural points that move with the pose graph, so the map deforms correctly after a loop closure.
- **Transparent objects.** Dex-NeRF rendered depth from NeRF density and reached 90% and 100% grasp success in physical experiments on objects where the baselines failed.
- **Shape priors.** DeepSDF-style latent codes complete a category instance from a few points.

**Default choice:** use a fused TSDF or ESDF for navigation and arm collision checking, splats for appearance, and a neural SDF when you need object-level shape completion, a compact map for a low-bandwidth link, or gradients that a voxel grid cannot supply smoothly.
""",
    "04_3d_gaussian_splatting_for_robotics": r"""
### Primitive and image formation

The scene is a set of anisotropic Gaussians. Each has a mean \(\mu\), a rotation \(R\) (quaternion), a scale \(S\), an opacity \(\alpha\) and spherical-harmonic color coefficients:

\[
G(x)=\exp\!\left(-\tfrac{1}{2}(x-\mu)^\top\Sigma^{-1}(x-\mu)\right),\qquad \Sigma=RSS^\top R^\top
\]

With world-to-camera rotation \(W\) and the Jacobian \(J\) of the projection, each Gaussian becomes a 2D ellipse. Ellipses are sorted by depth and blended front to back:

\[
\Sigma'=JW\Sigma W^\top J^\top,\qquad C(p)=\sum_i c_i\,\alpha_i'(p)\prod_{j=1}^{i-1}\left(1-\alpha_j'(p)\right)
\]

Here \(\alpha_i'(p)\) is opacity times the 2D Gaussian evaluated at pixel \(p\). This is the same compositing rule as NeRF, computed by rasterization. With third-order harmonics a primitive has 59 parameters (3 position, 4 rotation, 3 scale, 1 opacity, 48 color), or 236 bytes, so one million Gaussians take 236 MB uncompressed.

### Densification

Optimization starts from SfM points and minimizes an L1 plus D-SSIM image loss. Every 100 iterations, Gaussians whose view-space position gradient exceeds 0.0002 are cloned if small or split in two if large, with scale divided by 1.6. Nearly transparent ones are pruned, and opacity is reset every 3,000 iterations to clear floaters.

Two consequences matter for robots. Primitives appear where image gradients are, so a blank wall may be covered by a few large, poorly placed Gaussians. Map size is also open-ended. 3DGS-MCMC recasts densification as sampling with a fixed primitive budget, which suits an onboard memory limit better.

### Cost on Mip-NeRF 360 scenes

| Method | PSNR | Training time | Rendering rate and model size |
|---|---|---|---|
| Mip-NeRF 360 | 27.69 dB | 48 h | 0.06 frames/s, 8.6 MB |
| Instant-NGP (Big) | 25.59 dB | 7.5 min | 9.4 frames/s, 48 MB |
| 3DGS, 30,000 iterations | 27.21 dB | 42 min | 134 frames/s, 734 MB |

The authors also report peak training memory above 20 GB on large scenes. LightGaussian compresses models about 15 times by pruning, lowering harmonic order and quantizing.

### Gaussian SLAM

SplaTAM (CVPR 2024) uses isotropic Gaussians and a rendered silhouette that tells it which pixels the map already explains. It reaches 0.36 cm ATE on synthetic Replica but 5.48 cm on five TUM RGB-D sequences, where ORB-SLAM2 has 1.98 cm. Tracking plus mapping takes about 2.4 s per frame on an RTX 3080 Ti, or about 0.5 s for its fast variant. MonoGS (CVPR 2024) handles monocular input live at about 3 frames/s, with 3.96 cm on three TUM sequences without loop closure and 1.47 cm given depth.

For a robot, take poses from a visual-inertial or LiDAR system and fit Gaussians to keyframes in a background process. Photometric tracking degrades under blur, exposure change and moving people, the conditions a robot meets most often.

### Getting geometry out

Gaussian centers are poor surface samples. On DTU, 3DGS has a mean Chamfer distance of 1.96 mm. 2DGS (SIGGRAPH 2024) flattens each primitive into an oriented disk, adds depth-distortion and normal-consistency losses, and reaches 0.80 mm in 11 minutes. Its mesh comes from rendering depth maps and fusing them into a TSDF. On the larger Tanks and Temples scenes 2DGS scores 0.32 F1 against 0.50 for Neuralangelo, which trains for over 24 hours.

### Language and physics

- **Language.** LangSplat stores compressed CLIP features supervised through SAM masks and answers queries 199 times faster than LERF at 1440 × 1080. GraspSplats builds a feature splat with depth supervision in under 60 s and samples grasps from the primitives.
- **Physics.** PhysGaussian moves Gaussians with a material point method solver. Physically Embodied Gaussians binds them to particles in a position-based simulator and corrects the particles with forces derived from image error, at 30 Hz with three cameras. Mass, friction and stiffness must still come from a prior or from interaction.
- **Simulation.** SplatSim trained RGB policies in splat-rendered scenes and transferred them zero-shot at 86.25% success, against 97.5% for policies trained on real data.

### The collision-safety problem

- **Opacity is a rendering weight.** Floaters block free space, and faint primitives can represent solid glass.
- **Extent is a choice.** A Gaussian has no boundary. Splat-Nav uses the one-sigma ellipsoid because the 99% ellipsoid proved too conservative, and leaves calibration of that cutoff to future work.
- **Unseen space contains no Gaussians,** so a naive checker calls it free. Splat-Nav's authors say plainly that their guarantee depends on the map being complete.

Planners such as Splat-Nav (replanning above 2 Hz) and the SAFER-Splat control barrier filter (15 Hz) are safe with respect to the map. Safety in the world needs a second source. The sensible design keeps a TSDF or [occupancy map](../04_3d_and_spatial_understanding/06_occupancy_and_world_representation.md) from the same depth stream as the authority for collision, and uses splats for appearance, relocalization, semantics and simulation assets.
""",
    "05_dynamic_4d_scene_understanding": r"""
### Ways to represent motion

| Representation | What it stores | Works well for | Breaks when |
|---|---|---|---|
| Scene flow | 3D displacement per point between two frames | Moving-object segmentation, driving | Occlusion; errors accumulate when chained |
| Deformation field | A canonical shape and a warp per time | Reconstructing one deforming subject | Topology changes, such as opening or cutting |
| 4D Gaussians | Primitives with trajectories or time-varying parameters | Replay, digital twins | One camera, fast motion |
| Point tracks | Long 2D or 3D paths with visibility | Manipulation, imitation from video | No texture, long occlusion |
| Object poses | A rigid transform per object over time | Rigid and articulated manipulation | Deformables, unknown parts |

Scene flow \(s_t\) relates to optical flow \(u\) through the camera motion \(T_{t+1\leftarrow t}\) and projection \(\pi\):

\[
u(p)=\pi\!\left(T_{t+1\leftarrow t}\left(X_t(p)+s_t(p)\right)\right)-p
\]

Any error in ego-motion or depth therefore appears as false object motion. Estimate the camera first, from the static background or from kinematics, and only then interpret the residual.

### Scene flow

RAFT-3D iteratively updates a field of rigid motions per pixel from RGB-D pairs, grouping pixels that move together. On LiDAR, optimization at test time works without labels but is slow: ZeroFlow (ICLR 2024) distilled NSFP, which needs about 26 s per scan pair, into a feed-forward network that takes 29 ms on a V100. Read the metric before the score. About 80% of points in driving scans are static background, so average endpoint error looks good for a model that predicts no motion. Prefer three-way error, which averages background, static foreground and moving foreground separately.

### Deformation fields and 4D Gaussians

DynamicFusion (CVPR 2015) already fused a depth stream into a canonical volume with a live warp field. D-NeRF brought the idea to radiance fields, and HyperNeRF added extra ambient dimensions so that topology can change. 4D-GS (CVPR 2024) deforms one set of Gaussians with a small network, rendering at 82 frames/s at 800 × 800 with about 18 MB.

Dynamic 3D Gaussians instead gives each primitive a persistent identity with local-rigidity losses. With 27 synchronized cameras it tracked points to 2.21 cm mean error over 150 time steps after two hours of training. Shape of Motion (ICCV 2025) works from one posed video by sharing a small set of rigid motion bases, and takes about two hours for 300 frames on an A100. "Monocular" claims deserve scrutiny: the DyCheck study found drops of 1–2 dB in masked PSNR without multi-view cues in the capture, and 4–5 dB on complex motion.

### Point tracking

Tracking any point (TAP) returns the path and visibility of a queried pixel through a video. TAPIR and CoTracker3 are the usual 2D baselines, and CoTracker3 has a sliding-window online version. TAPIP3D lifts features into a camera-stabilized 3D space and tracks 1,024 points at 10 frames/s on an L40S.

Depth is now the bottleneck. On the synthetic LSFOdyssey benchmark, TAPIP3D's 3D average Jaccard is 20.5 with depth from monocular video and 72.2 with ground-truth depth. With real depth-camera input on DexYCB hand-object videos it scores 30.3. A robot with a calibrated depth sensor should use that sensor and spend its effort on filtering the depth.

Tracks also serve as an interface between video and action. RoboTAP servoed on tracked points from a few demonstrations. Any-point Trajectory Modeling predicts future tracks from action-free video and conditions a policy on them, reporting an 80% average improvement over video-pretraining baselines across more than 130 tasks. Track2Act and Im2Flow2Act learn track or flow prediction from video, including human video, and condition robot policies on it.

### Tracking objects while the robot moves them

The arm hides the object at the moment its pose matters most. A workable design has these parts:

- **Initialize, then track.** FoundationPose needs about 1.3 s for a first pose and then tracks at about 32 Hz. BundleSDF does this for objects without a model.
- **Remove the robot.** Render the arm and gripper from the URDF and joint angles, and delete those pixels before fusion or tracking.
- **Switch the motion model at grasp.** Once the object is held, predict its pose as end-effector pose times grasp transform. Use vision to correct that prediction and to detect slip when the residual grows.
- **Match the state to the object.** A rigid object has 6 degrees of freedom and a drawer has 1. Cloth needs a particle or mesh state. DeformGS reports 3.3 mm median error on a textured 1.5 × 1.5 m cloth in simulation, using several synchronized cameras and offline optimization. More is in [deformable object perception](../03_core_robotics_cv_problems/08_deformable_object_perception.md).
- **Keep stale objects.** An occluded object keeps its last pose with growing uncertainty until something contradicts it.

### Feed-forward 4D

MonST3R fine-tuned DUSt3R to output a point map per time step, so moving regions no longer corrupt the geometry. That gives shape over time without correspondence. St4RTrack and Dynamic Point Maps predict point maps at a chosen reference time, which yields scene flow and 3D tracks directly. Open limits are metric scale, latency on onboard hardware, and long occlusions beyond the network's window.

### Settled and contested

- **Settled:** separate static from moving points before mapping. SLAM, TSDF fusion and splat fitting all fail quietly otherwise.
- **Contested:** whether a robot needs dense 4D reconstruction online. Sparse tracks and object poses cover most published manipulation results at a small fraction of the compute. Dense 4D is currently most useful offline, for turning videos into training data and simulation assets.
""",
    "06_occupancy_and_world_representation": r"""
### Occupancy grids and the log-odds update

Each cell \(m\) holds the probability of being occupied, stored as log-odds \(L\) so that Bayesian fusion becomes addition. With a neutral prior of 0.5 and measurement \(z_t\) taken from pose \(x_t\):

\[
L_t(m)=\mathrm{clip}\!\left(L_{t-1}(m)+\log\frac{p(m\mid z_t,x_t)}{1-p(m\mid z_t,x_t)},\;l_{\min},\;l_{\max}\right)
\]

Cells crossed by a ray receive a "miss" and the end cell a "hit". The OctoMap paper uses hit probability 0.7 (+0.85), miss probability 0.4 (−0.4), and clamps at −2 and 3.5. Those numbers set how fast the map forgets: a fully occupied cell needs 9 misses to fall back to even odds, while a fully free cell needs 3 hits to be believed occupied. Raise the miss weight or lower the clamp if people leave ghost trails.

The update assumes independent cells and a static world. Neighboring rays share errors in pose and calibration, so the stored probabilities are overconfident and should be treated as scores.

### Distance fields for planning

A truncated signed distance field (TSDF) averages measured distance \(d\) with weight \(w\):

\[
D\leftarrow\frac{W D+w\,d}{W+w},\qquad W\leftarrow W+w
\]

It gives sub-voxel surfaces and nothing beyond the truncation band. The Euclidean signed distance field (ESDF) extends distance everywhere, so a planner can read clearance and its gradient in one lookup. Cover the robot with spheres and the collision test is ESDF value minus sphere radius. Voxblox builds the ESDF incrementally on one CPU core. nvblox runs on the GPU, on average 31 times faster at a similar 6 cm median error, and answers 0.3 to 0.8 billion queries per second on a Jetson Xavier AGX. That rate makes batch planners practical on a robot.

| Map | Answers | Treatment of unknown | Typical use |
|---|---|---|---|
| Log-odds grid or octree | Occupied or free, with confidence | Explicit | Exploration, safety layers |
| TSDF + ESDF | Surface, clearance, gradient | Zero-weight voxels; the planner must check | Arm and mobile planning |
| Elevation map | One height per cell | Empty cells, often inpainted | Legged and off-road robots |
| Learned semantic occupancy | Class of every voxel, including occluded ones | Predicted, unless masked | Camera-based driving |

### Unknown space

Treating unknown as free is fast and unsafe. Treating it as occupied is safe and often leaves the robot stuck. FASTER plans an optimistic trajectory through unknown space while always holding a backup trajectory inside known-free space, and flew at up to 7.8 m/s that way. UFOMap stores unknown explicitly and still needed about 38% of OctoMap's memory.

Practical rules:

- Clear the volume under the robot at startup, because its sensors cannot see it.
- For arms, mark the shadow behind a grasped object as unknown, and look before moving into it.
- Hold moving things in a separate layer. nvblox decays people and dynamic objects toward 0.5 once they leave view. Its documentation warns that objects slower than odometry drift are not detected as dynamic.
- Never let hole filling write "free".

### Semantic occupancy in driving

Networks predict a labeled voxel grid from surround cameras, covering odd-shaped obstacles that boxes miss. Occ3D-nuScenes uses 0.4 m voxels over ±40 m and labels each voxel occupied, free or unobserved. SurroundOcc builds dense labels from accumulated LiDAR plus Poisson reconstruction on a 200 × 200 × 16 grid at 0.5 m. It scores 31.5 IoU and 20.3 mIoU, at 0.34 s per frame on an RTX 3090.

Read scores with care. Label pipelines and visibility masks differ, so mIoU does not compare across benchmarks. Voxel mIoU also punishes a thin wall predicted one voxel too deep as a complete miss. RayIoU, introduced with SparseOcc (ECCV 2024), casts rays and scores the first surface hit; SparseOcc reports 34.0 RayIoU at 17.3 frames/s.

### Occupancy forecasting

OccWorld predicts 3 s of future occupancy from 2 s of history with a transformer over scene tokens. Given ground-truth input, its mIoU is 25.8, 15.1 and 10.5 at 1, 2 and 3 s. Copying the current frame forward scores 14.9, 10.5 and 8.5. Always compare with that persistence baseline: most voxels are static, and the advantage shrinks to 2 points by 3 s. From cameras the 3 s score falls to 6.2. Cam4DOcc standardizes the camera-only task and scores movable objects separately.

### Elevation and traversability maps for legged robots

Each cell stores a height and variance updated with a Kalman filter, plus layers for slope, roughness and an upper bound for occluded ground. The GPU implementation from ETH Zurich processes a 43,000-point scan in 6.9 ms on a Jetson Xavier for a 10 × 10 m map at 4 cm. Leg-odometry height drift creates false steps, so the pipeline shifts the map to match each new scan.

- **Value of the map.** ANYmal's perceptive controller climbed steps up to 30.5 cm, while the blind baseline began failing at 20 cm.
- **When the map lies.** Snow, tall vegetation and reflective surfaces give wrong heights. The controller learned to discount the map and fall back on proprioception.
- **Overhangs.** One height per cell cannot represent a low ceiling. In the Gallant humanoid study, a height-map policy succeeded 5.3% of the time under ceilings in simulation, against 97.1% with a 32 × 32 × 40 LiDAR voxel grid at 5 cm.
- **Traversability.** Geometry marks tall grass as an obstacle. Wild Visual Navigation learns traversable appearance from the robot's own walking in under 5 minutes.

**Defaults:** ESDF at 2–5 cm for indoor robots with a GPU, OctoMap or UFOMap on a CPU, an elevation map for outdoor legged robots, and a local voxel grid when overhead clearance matters. Navigation use is covered in [perception for mobile navigation](../08_manipulation_navigation_and_control/02_perception_for_mobile_navigation.md).
""",
}

READING = {
    "00_overview": [
        ("Past, Present, and Future of SLAM, IEEE T-RO 2016", "https://arxiv.org/abs/1606.05830"),
        ("nvblox: GPU-Accelerated Incremental Signed Distance Field Mapping, ICRA 2024", "https://arxiv.org/abs/2311.00626"),
        ("Neural Fields in Robotics: A Survey, arXiv 2024", "https://arxiv.org/abs/2410.20220"),
        ("How NeRFs and 3D Gaussian Splatting are Reshaping SLAM: a Survey, arXiv 2024", "https://arxiv.org/abs/2402.13255"),
        ("3D Diffusion Policy, RSS 2024", "https://arxiv.org/abs/2403.03954"),
        ("VGGT: Visual Geometry Grounded Transformer, CVPR 2025", "https://arxiv.org/abs/2503.11651"),
    ],
    "01_point_clouds_voxels_meshes": [
        ("Generalized-ICP, RSS 2009", "https://www.roboticsproceedings.org/rss05/p21.html"),
        ("KISS-ICP: In Defense of Point-to-Point ICP, RA-L 2023", "https://arxiv.org/abs/2209.15397"),
        ("TEASER: Fast and Certifiable Point Cloud Registration, IEEE T-RO 2020", "https://arxiv.org/abs/2001.07715"),
        ("Real-time 3D Reconstruction at Scale using Voxel Hashing, ACM TOG 2013", "https://niessnerlab.org/projects/niessner2013hashing.html"),
        ("ikd-Tree: An Incremental K-D Tree for Robotic Applications, arXiv 2021", "https://arxiv.org/abs/2102.10808"),
        ("Point Transformer V3, CVPR 2024", "https://arxiv.org/abs/2312.10035"),
        ("LitePT: Lighter Yet Stronger Point Transformer, CVPR 2026", "https://arxiv.org/abs/2512.13689"),
        ("Poisson Surface Reconstruction, SGP 2006", "https://hhoppe.com/proj/poissonrecon/"),
    ],
    "02_sfm_slam_and_visual_odometry": [
        ("ORB-SLAM3, IEEE T-RO 2021", "https://arxiv.org/abs/2007.11898"),
        ("DROID-SLAM, NeurIPS 2021", "https://arxiv.org/abs/2108.10869"),
        ("On-Manifold Preintegration for Real-Time Visual-Inertial Odometry, IEEE T-RO 2016", "https://arxiv.org/abs/1512.02363"),
        ("MASt3R-SLAM, CVPR 2025", "https://arxiv.org/abs/2412.12392"),
        ("VGGT-SLAM: Dense RGB SLAM Optimized on the SL(4) Manifold, NeurIPS 2025", "https://arxiv.org/abs/2505.12549"),
        ("cuVSLAM: CUDA accelerated visual odometry and mapping, arXiv 2025", "https://arxiv.org/abs/2506.04359"),
        ("FAST-LIO2: Fast Direct LiDAR-inertial Odometry, IEEE T-RO 2022", "https://arxiv.org/abs/2107.06829"),
        ("COLMAP documentation and changelog", "https://colmap.github.io/changelog.html"),
    ],
    "03_neural_scene_representations": [
        ("NeRF, ECCV 2020", "https://arxiv.org/abs/2003.08934"),
        ("NeuS: Learning Neural Implicit Surfaces by Volume Rendering, NeurIPS 2021", "https://arxiv.org/abs/2106.10689"),
        ("iMAP: Implicit Mapping and Positioning in Real-Time, ICCV 2021", "https://arxiv.org/abs/2103.12352"),
        ("NICE-SLAM, CVPR 2022", "https://arxiv.org/abs/2112.12130"),
        ("iSDF: Real-Time Neural Signed Distance Fields for Robot Perception, RSS 2022", "https://arxiv.org/abs/2204.02296"),
        ("LERF: Language Embedded Radiance Fields, ICCV 2023", "https://arxiv.org/abs/2303.09553"),
        ("F3RM: Distilled Feature Fields Enable Few-Shot Language-Guided Manipulation, CoRL 2023", "https://arxiv.org/abs/2308.07931"),
        ("PIN-SLAM, IEEE T-RO 2024", "https://arxiv.org/abs/2401.09101"),
    ],
    "04_3d_gaussian_splatting_for_robotics": [
        ("3D Gaussian Splatting for Real-Time Radiance Field Rendering, ACM TOG 2023", "https://arxiv.org/abs/2308.04079"),
        ("3D Gaussian Splatting as Markov Chain Monte Carlo, NeurIPS 2024", "https://arxiv.org/abs/2404.09591"),
        ("SplaTAM, CVPR 2024", "https://arxiv.org/abs/2312.02126"),
        ("Gaussian Splatting SLAM (MonoGS), CVPR 2024", "https://arxiv.org/abs/2312.06741"),
        ("2D Gaussian Splatting for Geometrically Accurate Radiance Fields, SIGGRAPH 2024", "https://arxiv.org/abs/2403.17888"),
        ("Physically Embodied Gaussian Splatting, CoRL 2024", "https://arxiv.org/abs/2406.10788"),
        ("Splat-Nav: Safe Real-Time Robot Navigation in Gaussian Splatting Maps, IEEE T-RO 2025", "https://arxiv.org/abs/2403.02751"),
        ("SplatSim: Zero-Shot Sim2Real Transfer of RGB Manipulation Policies, ICRA 2025", "https://arxiv.org/abs/2409.10161"),
    ],
    "05_dynamic_4d_scene_understanding": [
        ("RAFT-3D: Scene Flow using Rigid-Motion Embeddings, CVPR 2021", "https://arxiv.org/abs/2012.00726"),
        ("ZeroFlow: Scalable Scene Flow via Distillation, ICLR 2024", "https://arxiv.org/abs/2305.10424"),
        ("Dynamic 3D Gaussians: Tracking by Persistent Dynamic View Synthesis, 3DV 2024", "https://arxiv.org/abs/2308.09713"),
        ("Monocular Dynamic View Synthesis: A Reality Check, NeurIPS 2022", "https://arxiv.org/abs/2210.13445"),
        ("TAPIP3D: Tracking Any Point in Persistent 3D Geometry, NeurIPS 2025", "https://arxiv.org/abs/2504.14717"),
        ("Any-point Trajectory Modeling for Policy Learning, RSS 2024", "https://arxiv.org/abs/2401.00025"),
        ("FoundationPose, CVPR 2024", "https://arxiv.org/abs/2312.08344"),
        ("MonST3R, ICLR 2025", "https://arxiv.org/abs/2410.03825"),
    ],
    "06_occupancy_and_world_representation": [
        ("OctoMap project page and paper, Autonomous Robots 2013", "https://octomap.github.io/"),
        ("Voxblox: Incremental 3D Euclidean Signed Distance Fields for On-Board MAV Planning, IROS 2017", "https://arxiv.org/abs/1611.03631"),
        ("nvblox technical details, NVIDIA Isaac ROS documentation", "https://nvidia-isaac-ros.github.io/concepts/scene_reconstruction/nvblox/technical_details.html"),
        ("FASTER: Fast and Safe Trajectory Planner for Navigation in Unknown Environments, IEEE T-RO 2022", "https://arxiv.org/abs/2001.04420"),
        ("Occ3D: A Large-Scale 3D Occupancy Prediction Benchmark, NeurIPS 2023", "https://arxiv.org/abs/2304.14365"),
        ("OccWorld: Learning a 3D Occupancy World Model for Autonomous Driving, ECCV 2024", "https://arxiv.org/abs/2311.16038"),
        ("Elevation Mapping for Locomotion and Navigation using GPU, IROS 2022", "https://arxiv.org/abs/2204.12876"),
        ("Gallant: Voxel Grid-based Humanoid Locomotion and Local-navigation, CVPR 2026", "https://arxiv.org/abs/2511.14625"),
    ],
}
