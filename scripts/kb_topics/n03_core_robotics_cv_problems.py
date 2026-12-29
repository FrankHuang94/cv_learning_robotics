"""Topic notes for 03_core_robotics_cv_problems (00-02, 04-07, 09, 10; 03 and 08 are covered elsewhere)."""

NOTES = {
    "00_task_map": r"""
Each perception task below hands one kind of state to one consumer. When you design a system, read the consumer column first, find the state it needs, then choose the task.

### Tasks, outputs and consumers

| Task | Output state | Consumer | Main metrics |
|---|---|---|---|
| [Object detection](01_object_detection_for_robotics.md) | Mask or box, class or phrase, instance ID | Target selection; cropping for pose and grasp models | AP, HOTA, false positives per absent-object query |
| [6D pose](02_pose_estimation_and_6d_pose.md) | Object frame in SE(3), ideally with several hypotheses | Grasp lookup, insertion, placement | ADD-S, BOP AR and AP, maximum surface error in mm |
| [Affordance](03_affordance_detection.md) | Contact region, motion direction | Skill selection, motion generation | Heatmap similarity, success of the proposed interaction |
| [Grasp perception](04_grasp_perception.md) | Gripper pose, width, score | Goal set of the motion planner | AP over friction levels, picks per hour |
| [Scene understanding](05_scene_understanding_for_manipulation.md) | Support, containment, joint state, hidden shape | Task planner, collision checker | Relation accuracy, joint error, amodal IoU |
| [Semantic mapping](06_semantic_mapping_for_navigation.md) | Labeled places and objects in a map frame | Global planner, language queries | SPL, retrieval recall, change-detection F1 |
| [Egocentric perception](07_egocentric_perception.md) | Head and hand pose, visible workspace | Policy input, retargeting, teleoperation | World-frame joint error, policy success |
| [Deformable objects](08_deformable_object_perception.md) | Keypoints, mesh or particles, topology | Folding, cable and bag skills | Coverage, keypoint error |
| [Human–robot scenes](09_human_robot_scene_understanding.md) | Body position, distance, intent | Safety controller, handover planner | Missed-detection rate, latency |
| [Failure detection](10_failure_modes_in_robot_perception.md) | Fault flag and its cause | Supervisor, recovery behavior | Lead time, false-alarm rate |

### Deriving requirements from a task

1. List every contact event, and write down the position and angle error each one tolerates.
2. Split the tolerance between calibration, perception and robot. For independent random errors plus a delay \(\Delta t\) at relative speed \(v\), the tolerance \(\delta\) must satisfy the inequality below.
3. Choose the output state that carries that tolerance. A box is enough to choose a target. Insertion needs a pose or a direct view of the hole.
4. Set the update rate from the speed term, and the operating threshold from the cost of a wrong action against the cost of a second look.
5. Define what the robot does when the estimate is missing, and test that branch.

\[
\delta \ \ge\ \sqrt{e_{\mathrm{cal}}^2+e_{\mathrm{perc}}^2+e_{\mathrm{robot}}^2}\;+\;v\,\Delta t
\]

### Worked example: loading a dishwasher

The geometry here is illustrative. A 260 mm plate with a 6 mm edge goes into a rack slot that is 12 mm wide, which leaves 3 mm on each side.

| Step | State needed | Tolerance | Perception choice |
|---|---|---|---|
| Find a dirty plate | Mask, instance count | Whole object | Open-vocabulary segmentation with absent-object tests |
| Pick from a stack | Rim pose, which plate is on top | About 5 mm along the approach | Wrist depth plus support order |
| Pull out the rack | Handle pose, sliding axis | About 10 mm with a compliant arm | Handle detector, axis refined by motion |
| Place in the slot | Free slot, slot pose, plate pose in the hand | 3 mm and 0.7° | Close wrist view, contact-guarded motion |
| Verify | Plate seated, gripper empty | Yes or no | Image after the action, gripper width |

Budget for the placement step:

- With 1.5 mm hand-eye error, 2 mm perception error and 0.5 mm robot error, the root sum is 2.5 mm. That leaves 0.5 mm for everything else.
- A rotation error of 0.7° moves the far edge of the plate by 3 mm and uses the whole tolerance alone.
- Open-loop placement from a fixed camera is therefore marginal. Two changes fix it: measure slot and plate again from close range after the grasp, and let the rack tines guide a compliant arm.

Three results transfer to other tasks. The tightest contact decides sensor placement. The pose of the object in the hand must be measured after the grasp, because closing the gripper moves the object. The detector, usually the first component people optimize, has the loosest tolerance here.

### Reliability multiplies

Five steps at 98% each give 90% per plate. Twelve plates without recovery then succeed 30% of the time. OK-Robot measured this effect with real modules: its pick-and-drop success was 58.5% in ten cluttered homes and 82.4% after decluttering. Verification and retry usually buy more than another point of detector accuracy.

### What is contested

An end-to-end policy can skip most of these intermediate states, and for short tasks with many demonstrations it often should. Explicit state remains the common choice when a cell must be audited, when a tolerance is below a few millimeters, or when the robot must answer "the object is not here". Many current systems combine both: explicit state for search, planning and safety, and a learned policy for the last centimeters.
""",
    "01_object_detection_for_robotics": r"""
### What the robot needs from a detector

A detector returns a set of instances, each with a region, a label or phrase, and a score. The robot uses the region to crop depth, so a mask is worth more than a box: a box around a mug also contains the table behind it. A common recipe erodes the mask by a few pixels and takes the median depth, which removes mixed pixels at the silhouette.

Image size limits everything else. An object of width \(X\) at distance \(Z\) covers \(fX/Z\) pixels. With \(f=600\) px, a 10 mm screw covers 6 px at 1 m and 20 px at 0.3 m. COCO counts anything below 32 × 32 px as small, so the usual remedy is a wrist camera or a tiled high-resolution crop.

### Method families

| Family | Examples | Use it when | Weak point |
|---|---|---|---|
| Closed-set, real time | Faster R-CNN, RT-DETR, RF-DETR | The item list is fixed and you can label images | Unknown items are missed or forced into a known class |
| Open-vocabulary | OWLv2, Grounding DINO, YOLO-World, SAM 3 | The item list changes or commands arrive as language | Scores shift with the prompt; absent objects are "found" |
| Class-agnostic instances | UOIS-Net, SAM 2 with prompts | Bins and clutter where identity does not matter | Touching items merge, printed patterns split |
| CAD or exemplar matching | CNOS | A catalog changes weekly and retraining is too slow | Similar or textureless items |

Reported speeds: RT-DETR-R50 reaches 53.1 AP on COCO at 108 FPS on a T4 GPU. YOLO-World reaches 35.4 AP on LVIS at 52 FPS on a V100 without training on LVIS. Meta reports 30 ms per image for SAM 3 on an H200 with more than 100 objects. An embedded robot computer is several times slower, so measure on the target.

### What average precision hides

\[
\mathrm{AP}=\frac{1}{10}\sum_{\tau\in\{0.50,0.55,\dots,0.95\}}\int_0^1 p_\tau(r)\,dr
\]

- **Threshold.** AP integrates over all confidence levels, but the robot runs at one. Report precision and recall at that operating point. SAM 3's authors changed their metric for this reason and score only predictions above 0.5.
- **Absent objects.** An image without the target contributes little to AP, while a robot sent to fetch a missing object acts on every false positive. Described Object Detection includes such negative cases. In a SAM 3 ablation, adding hard negative phrases raised the image-level presence correlation from 0.44 to 0.68.
- **Localization.** Two equal boxes of width \(w\), shifted sideways by \(d\), have \(\mathrm{IoU}=(w-d)/(w+d)\). An IoU of 0.5 means \(d=w/3\), and 0.75 means \(d=w/7\). For a 60 mm object that is 20 mm and 8.6 mm. A gripper with an 85 mm opening tolerates 12.5 mm, so a "correct" detection at IoU 0.5 can still cause a collision.
- **Identity.** To pick "the same cup" later you need tracking quality. HOTA combines detection and association accuracy as a geometric mean at each localization threshold.

### Confidence as a decision variable

Act when the expected cost of acting is lower than the cost of looking again:

\[
p \;>\; \frac{C_{\mathrm{FP}}}{C_{\mathrm{FP}}+C_{\mathrm{FN}}}
\]

If a wrong pick costs 30 s of recovery and an unnecessary second view costs 3 s, the threshold is 0.91. The rule only works if \(p\) is calibrated. Modern networks tend to be overconfident, and temperature scaling on a few held-out images from the robot is the simplest correction. Open-vocabulary models need this check for each prompt.

Consecutive frames share the same errors, so averaging ten frames from one viewpoint adds little evidence. Move the camera before you count a second vote. Keep low-score boxes for tracking: ByteTrack showed that many of them are occluded objects that belong to an existing track.

### Failure cases specific to detection

- Two identical boxes placed side by side become one mask, and the grasp lands on the seam.
- A photo of the product on packaging is detected as the product. Checking the depth relief inside the mask catches this.
- The gripper is detected as an object or hides the target. Mask it out with forward kinematics.
- Modal boxes cover the visible part only, so their center shifts under occlusion.
- Novel objects in open-set scenes receive confident known labels.

### Default choices

- **Fixed catalog:** fine-tune a real-time detector on your own images, including empty scenes, and tune the threshold on logged runs.
- **Open item list:** run an open-vocabulary segmenter at a low rate to initialize, and a mask tracker at frame rate.
- **Always:** compare the metric size from mask and depth with the expected object size before moving.

It is settled that common object categories are detectable at robot speed. It is contested whether a separate detector is needed once a policy consumes images directly. Detectors persist where a system must count items, log decisions or refuse a request.
""",
    "02_pose_estimation_and_6d_pose": r"""
The output is a rigid transform from the object frame to the camera frame. The robot multiplies it with the hand-eye transform and the arm kinematics, so all three errors reach the fingertip.

### Tolerance arithmetic

A pose error \((\Delta t,\Delta\theta)\) displaces a point at distance \(r\) from the object origin by at most

\[
e(r)\ \le\ \lVert\Delta t\rVert+2r\sin(\Delta\theta/2).
\]

- A 2° error on a 200 mm tool that is held at one end moves the other end by 7 mm.
- RGB alone measures depth through apparent size. A 100 mm object at 0.8 m covers 75 px when \(f=600\) px, and one pixel of size error becomes 11 mm of depth error. Lateral error for one pixel is 1.3 mm.
- Consequence: coarse picking works from one RGB-D view. Insertion with sub-millimeter clearance needs close-range views, compliance or touch.

### Metrics

| Metric | Measures | Suited to | Caveat |
|---|---|---|---|
| ADD | Mean distance between corresponding model points | Asymmetric objects | Punishes equivalent poses of symmetric objects |
| ADD-S | Mean distance to the closest model point | Symmetric objects | Optimistic: it can hide a large rotation error |
| VSD | Share of visible pixels whose depth disagrees by more than a tolerance | Views where occlusion makes poses indistinguishable | Needs rendering and visibility masks |
| MSSD | Largest vertex displacement, minimized over symmetries | Grasping and assembly | Needs a list of symmetries |
| MSPD | Largest projected displacement, minimized over symmetries | AR, RGB-only methods | Ignores error along the optical axis |

\[
e_{\mathrm{MSSD}}=\min_{S\in\mathcal{S}_M}\ \max_{x\in V_M}\ \lVert \hat{P}x-\bar{P}Sx\rVert_2
\]

The common ADD threshold is 10% of the object diameter, or 20 mm for a 200 mm object. BOP averages MSSD recall over thresholds from 5% to 50% of the diameter. A high benchmark score therefore says little about 2 mm accuracy. Also report recall at 2, 5 and 10 mm on your own parts.

### The BOP protocol

- **6D localization** tells the method which instances are visible. The score is average recall (AR), the mean over VSD, MSSD and MSPD.
- **6D detection** gives no such list and uses average precision (AP) over MSSD and MSPD. It is closer to robot use.
- **Unseen objects** must be onboarded in 5 minutes on one GPU, from a CAD model (model-based) or from reference videos (model-free).
- **BOP-Industrial**, added in 2025, covers cluttered industrial parts and allows several camera views.

### State of the benchmark

Values read from the public leaderboards on 2026-12-29. They are self-submitted, and run times come from different computers.

- **Unseen objects, localization on the seven core datasets:** the best entries reach 0.89 AR with multiple views and about 0.86 without a multi-view label. The challenge winners scored 0.674 in 2023 and 0.821 in 2024. FoundationPose is listed at 0.734.
- **Seen objects, same datasets:** 0.88. The accuracy gap to unseen objects has closed, but the leading unseen-object entries need about 6 to 60 s per image. One entry reaches 0.83 in 0.9 s.
- **Industrial parts, unseen, detection:** 0.92 AP for the best multi-view RGB method, 0.71 for the best single-view RGB-D method. The same method (FRTPose-WAPR.v2) rises from 0.71 to 0.83 when it may use several views.
- **Model-free detection on BOP-H3:** 0.51 AP, against 0.69 with CAD models.
- The 2024 report named 2D detection as the main bottleneck, at 52 AP for unseen against 80 AP for seen objects.

### Method families

- **Correspondences plus PnP** (PVNet, SurfEmb, GDRNPP) are trained per object set. They are fast and accurate when the catalog is fixed.
- **Render-and-compare** (DeepIM, CosyPose, MegaPose, FoundationPose) renders the CAD model at a hypothesis and predicts the correction. It generalizes to new objects, and its cost grows with the number of hypotheses. FoundationPose reports about 1.3 s to initialize one object and about 32 Hz tracking on an RTX 3090. Its public code is licensed for non-commercial use only.
- **Model-free** methods (OnePose, BundleSDF, Any6D) build a model from reference images or video first.
- **Category-level** methods (NOCS) predict pose and size in a shared canonical space, for tasks such as "any mug".
- **Distribution-valued** methods (Implicit-PDF, PoseRBPF) keep several modes. Use them when symmetry or occlusion leaves the pose ambiguous.

### Tracking and failure cases

Tracking refines the last pose and is much cheaper than initialization, but it drifts and can lock onto the wrong object. Render the tracked model every frame, compare it with the observed depth, and re-initialize when the overlap drops. Typical failures are a 180° flip when a handle or label is hidden, a rim-only view of a bowl, shiny metal with missing depth, a CAD model that differs from the real part, and occlusion by the robot's own fingers.

### Default choices

With a CAD model and RGB-D, start with a render-and-compare method, initialize once and track. For shiny industrial parts add a second view before changing the network. Without a model, ask first whether a grasp detector or a learned policy removes the need for pose at all. That question is open for general manipulation and settled for assembly, where a pose or an equivalent alignment signal is still required.
""",
    "04_grasp_perception": r"""
### When does a grasp hold?

Each contact can push only within its friction cone. Collect the forces and torques that contact \(i\) can apply as wrenches \(w_{i,1},\dots,w_{i,m}\). The grasp has **force closure** when the origin lies strictly inside their convex hull, so that some combination of contact forces resists any small disturbance. The **epsilon metric** of Ferrari and Canny (1992) measures the margin as the radius of the largest origin-centered ball inside the hull:

\[
\mathcal{W}=\mathrm{conv}\Big(\bigcup_i\{w_{i,1},\dots,w_{i,m}\}\Big),\qquad \epsilon=\min_{w\in\partial\mathcal{W}}\lVert w\rVert
\]

For two fingers this reduces to the antipodal test: the line between the contacts must lie inside both friction cones, whose half-angle is \(\arctan\mu\). For \(\mu=0.4\) that is 22°. The grip force needed to lift mass \(m\) with upward acceleration \(a\) is at least \(m(g+a)/(2\mu)\), about 9 N for 0.5 kg at 5 m/s².

The analysis assumes rigid bodies, known friction and quasi-static motion. It also mixes force and torque units, so \(\epsilon\) depends on a length scale. Scores rank candidates well and predict absolute success poorly.

### Method families

| Family | Output | Examples | Fits |
|---|---|---|---|
| Planar (4-DoF) | Image position, angle, width | GG-CNN, Dex-Net 2.0 | Top-down bins; GG-CNN runs closed loop at up to 50 Hz |
| 6-DoF, sample and score | Ranked candidate poses | GPD, 6-DOF GraspNet | Any approach direction, easy to inspect |
| 6-DoF, dense prediction | One grasp per scene point | Contact-GraspNet, GSNet, AnyGrasp | Clutter, whole scene in one pass |
| 6-DoF, generative | Diverse samples per segmented object | SE(3)-DiffusionFields, GraspGen | Large goal sets, several grippers |
| Suction | Point, normal, seal score | Dex-Net 3.0, SuctionNet-1Billion | Smooth boxes and bags; not porous or heavily curved surfaces |

Dexterous hands add many joints, so labels come from optimization in simulation. DexGraspNet contains 1.32 million ShadowHand grasps. DexGraspNet 2.0 reports 90.7% real-world success in clutter after training only in simulation. Several fingers must reach contact together, so these hands profit more from tactile feedback while closing than parallel jaws do.

### The GraspNet-1Billion protocol

- **Data:** 190 scenes, 97,280 RGB-D images from two cameras, 88 objects, over 1.1 billion annotated grasps. Test scenes are split into seen, similar and novel objects.
- **Scoring:** predictions pass non-maximum suppression (3 cm, 30°), and at most ten grasps per object are kept. Precision is computed for the top \(k\) grasps, \(k=1,\dots,50\), at friction coefficients 0.2 to 1.2 in steps of 0.2, and averaged. Grasps in collision count as failures.
- **Reading it:** AP at friction 0.4 is the strict column. GSNet with RealSense input scored 65.7, 53.8 and 24.0 AP on seen, similar and novel objects, so novelty costs more than half.
- **Not covered:** reachability, payload, motion of the object during closing, and execution. Use it to compare detectors, then count real picks.

### From detection to motion

1. Segment the target and drop grasps on other objects.
2. Check the swept volume of the open gripper against observed points. Treat unobserved space as occupied near the target.
3. Pass a set of grasps, for example the best 100, to the motion planner as alternative goals. A single best grasp is often unreachable.
4. Approach along the grasp axis from 5 to 10 cm away and re-detect from the wrist camera.
5. Confirm with gripper width and force, then lift slowly.

Step 3 explains many results in tight spaces. GraspGen (NVIDIA, 2025) reports 90.5% success on isolated objects and 71.4% on a shelf, where the planner filtered out most grasps. In the same small real-robot study AnyGrasp averaged 63.7% and M2T2 52.6%.

### When does a VLA replace the detector?

GraspVLA (2025) offers a direct comparison by its authors, against AnyGrasp combined with Grounding DINO:

| Test | GraspVLA | AnyGrasp |
|---|---|---|
| Language-specified object | 93.3% | 91.6% |
| Common objects, any grasp | 93.3% | 100% |
| Transparent objects, any grasp | 86.6% | 10.0% |
| Speed | 5 Hz | 37 Hz |

The learned policy wins where depth fails and where the grasp must fit the next action, for example holding a kettle by its handle. An explicit detector remains preferable for high throughput, for a new gripper without demonstrations, and where each motion must be checked for collision before it runs. Whether general policies will close these gaps is contested, and the published comparisons use tens of trials per condition.

### Default choices

- **Boxes and bags in logistics:** suction with a seal score.
- **Mixed rigid items:** a dense 6-DoF detector, a segmentation mask and a goal-set planner.
- **Clear or shiny items:** fix depth first, as described in [Scene Understanding for Manipulation](05_scene_understanding_for_manipulation.md).
- **Functional grasps:** combine the detector with [affordance regions](03_affordance_detection.md).
""",
    "05_scene_understanding_for_manipulation": r"""
A list of objects does not tell the robot which one it may move first. Manipulation needs relations and hidden state.

### The state a planner asks for

| State | Geometric test | Usual estimate | Typical error |
|---|---|---|---|
| Support, on(a, b) | Contact between a and b; center of mass of a projects inside the contact polygon | Fitted shapes plus a physics check, or a learned relation classifier | A 5 mm depth error creates or removes a contact |
| Containment, in(a, b) | Volume of a lies inside the hull of b; the opening is known | Completed shapes and free-space rays | Only the rim is visible |
| Articulation, open(j, q) | Joint type, axis, position, limits | Part segmentation, refined by moving the part | The axis is guessed from a closed door |
| Occlusion order, blocks(a, b) | Which surface is nearer along shared boundaries | Depth or an amodal network | Transparent occluders |

Relations change with every action, so store when and how each one was observed. "In the drawer, seen 40 minutes ago" and "in the drawer, inferred by a language model" deserve different treatment.

### Articulated objects

A closed cabinet rarely reveals its hinge. Estimate a prior from vision, start the motion compliantly, and refit the axis from the measured path. If the assumed hinge is off by \(d\), a gripper that follows the wrong arc through angle \(\theta\) deviates by

\[
e(\theta)=2d\,\sin(\theta/2).
\]

A 20 mm hinge error gives 28 mm at 90°. A stiff arm would damage the door or lose the handle. Impedance control and online refitting are the standard remedies.

Main approaches:

- **Part categories:** GAPartNet defines 9 actionable part classes, such as handles and lids, across 27 object categories, so a skill transfers by part.
- **Motion fields:** FlowBot3D predicts the direction in which each point would move.
- **Interaction:** Ditto reconstructs parts and joint from observations before and after a motion. This is the most reliable source when a first safe motion is possible.

### Scene graphs

A scene graph stores objects as nodes and relations as edges. A task planner can search it, and it can be written out as text for a language model. SayPlan showed that a hierarchical graph lets a language model plan over large buildings by expanding only relevant branches. RoboEXP builds an action-conditioned graph: the robot opens doors and lifts covers, then records what each action revealed. The weak point is edge quality. Relations proposed by a language model from labels are plausible defaults. Before a grasp, confirm the ones that matter with geometry.

### Amodal completion

A modal mask covers visible pixels, an amodal mask covers the whole object. Unseen-object amodal segmentation (UOAIS) predicts visible mask, amodal mask and occlusion together, which directly answers "what must be removed first". For 3D, SceneComplete chains segmentation, inpainting, image-to-3D generation and pose estimation to produce full meshes from one RGB-D view. In its evaluation 16% of generated grasps collided with real objects, against 53% when grasps were planned on partial geometry.

Completed surfaces are guesses. Mark them as inferred, move slowly near them, and never report them as observed free space.

### Clutter and hidden targets

The planner chooses between a new view, pushing, and removing an object. Mechanical Search studied heaps of 10 to 20 objects in 15,000 simulated and 300 physical trials. Its policies extracted the target in over 95% of cases, and the number of actions grew about linearly with heap size. A sound rule is to take a new view first when the camera can move, then remove the object with the largest overlap on the likely target position, starting from the top of the support order.

### Transparent and shiny objects

ClearGrasp separates two depth errors:

- **Type I:** missing depth, usually from specular highlights. It is visible as a hole.
- **Type II:** the sensor reports the background seen through the object. The value looks valid, so it is the more dangerous error.

Removing the depth inside a predicted transparency mask and re-estimating it raised ClearGrasp's picking success from 64% to 86% with suction and from 12% to 72% with a parallel jaw. Current options:

- depth completion trained on real data (TransCG: 57,715 images, 130 scenes);
- multi-view reconstruction (Dex-NeRF), which needs many calibrated views;
- learned stereo from RGB pairs, such as FoundationStereo. Its authors report 0.7 s per image on an A100 and note that their training set contains few fully transparent objects;
- policies that use RGB only.

### Default choices

Use instance masks plus depth for geometry, a small set of relations checked by geometry (on, in, blocks, open), and one verification image after each action. Add amodal completion when grasps are planned from a single view. Learned stereo is a sensible first upgrade when glass or metal is common.

Contested: whether planners should keep explicit relations, or whether a vision-language model can read them from the image when needed. Direct reading is flexible, but it forgets what is now hidden, so systems with drawers and stacks still keep a memory.
""",
    "06_semantic_mapping_for_navigation": r"""
### Three layers of map

| Layer | Stores | Answers | Main weakness |
|---|---|---|---|
| Metric | Occupancy or signed distance, usually 2 to 10 cm cells | Can the robot fit here? | Memory; deformation after loop closure |
| Topological | Places and the connections between them | Which route, at building scale? | No clearance information |
| Semantic | Labels, features or object nodes tied to positions | Where is the kettle? | Wrong or outdated labels |

A working robot uses all three: topological search for the route, the metric layer for motion, the semantic layer to select the goal.

### 3D scene graphs

A 3D scene graph links the layers in one hierarchy. Hydra builds five layers online: a semantic mesh, objects and agents, places, rooms, and buildings. When the robot recognizes a visited area, Hydra corrects all layers together, so objects move with the walls they stand next to.

Open-vocabulary versions replace fixed labels with features and captions:

- **ConceptGraphs** fuses 2D masks into 3D object nodes and lets a language model propose relations. Human raters judged about 70% of node labels and 90% of relations correct.
- **HOV-SG** organizes floors, rooms and objects, and reports a map 75% smaller than dense open-vocabulary maps.
- **Clio** decides which objects and regions to keep from the list of tasks, using the information bottleneck. A piano is one object for moving house and many keys for playing.

Storing a graph does not mean that a policy uses it. A November 2026 preprint replaced each episode's graph with another episode's graph and counted how many answers changed. Written out as text, the memory added 30 points on route questions. Fed through a graph encoder with pooled fusion, it was largely ignored.

### Language maps

VLMaps and CLIP-Fields attach a vision-language feature to each map location and answer a query \(q\) by similarity:

\[
x^\star=\arg\max_x\ \cos\big(f(x),\,t(q)\big)
\]

Two practical limits follow.

- **Memory:** a 512-dimensional half-precision feature takes 1 KB. Covering 400 m² of surface at 5 cm needs 160,000 cells, or about 160 MB. Five hundred object nodes need 0.5 MB.
- **Absence:** the maximum always exists, even when the object does not. Calibrate a threshold with queries for missing objects, and confirm the best candidate with a detector on the stored image.

Dense features keep small or oddly shaped things that a segmenter misses. Object nodes are compact, editable and easy to give to a planner. Object nodes are the more common choice for long-running robots.

### Keeping the map current

Homes change daily. DynaMem adds and removes voxels as the scene changes and reports 70% pick-and-drop success on objects that move, against 30% for a static-map system. Khronos separates short-term motion, such as a person walking past, from long-term change, such as a removed chair.

Use this rule: delete an object only when the camera has looked through the space it occupied. "Not seen lately" is weaker evidence and should lower confidence at a rate that depends on the class, fast for cups and slowly for sofas. Store the time of the last observation with each node.

### Measuring object navigation

\[
\mathrm{SPL}=\frac{1}{N}\sum_{i=1}^{N}S_i\,\frac{\ell_i}{\max(p_i,\ell_i)}
\]

Here \(S_i\) is success, \(\ell_i\) the shortest path and \(p_i\) the path taken. The ObjectNav guidelines count success only if the agent issues STOP itself, is about 1 m or less from the object, and the object is or could be in view. Their authors list known problems: stopping just outside the radius scores the same as never moving, variance is high, and turning in place is free. SoftSPL replaces the binary success with progress toward the goal. Report both, plus the distance to the goal.

Evidence to keep in mind:

- **Real homes:** Gervet et al. measured 90% success for a modular map-based system and 23% for an end-to-end policy that had reached 77% in simulation.
- **Open vocabulary:** HM3D-OVON tests 379 categories. VLFM, which uses an explicit map, held 32 to 35% success on seen and unseen categories, while trained end-to-end agents dropped on unseen ones.
- **Whole task:** in OK-Robot, retrieving the wrong object from memory was the largest single failure cause, at 9.3% of trials.

### Default choices

Run a proven SLAM system for pose, an occupancy or distance map for motion, and an object-level semantic layer with image crops, features and time stamps. Add rooms once the robot covers more than one. Do not build a dense feature field unless queries target parts or materials.

It is settled that explicit maps transfer to real buildings better than policies trained only in simulation. It is contested how much structure large video-language models will need, since some now navigate from image history alone.
""",
    "07_egocentric_perception": r"""
### What each viewpoint sees

| Camera | Sees well | Misses | Role |
|---|---|---|---|
| Head | Both hands, layout, the person being served | Contact hidden behind the hand; the view moves with the neck | Search and task context |
| Chest or torso | Stable workspace view | High shelves, floor | Steady policy input |
| Wrist | Contact zone at close range, same view for any arm base | Objects outside the approach direction | Final alignment and grasp |
| External | Whole scene with fixed calibration | Occluded by the robot; does not travel | Fixed cells, evaluation |

Hsu et al. (ICLR 2022) compared the views under distribution shift. In a simulated grasping task, a wrist-only policy had 92 to 100% fewer out-of-distribution failures than a third-person policy, and 45% fewer on a real robot. The advantage disappears when the wrist camera cannot see the task state. The usual design therefore combines one global view with one camera per wrist. UMI goes further and uses only wrist cameras with a 155° fisheye lens, which keeps enough context in the image.

A moving head also creates information. Vision in Action used a 6-DoF neck that imitates human gaze and reports 45% higher success than fixed or wrist cameras on three bimanual tasks with strong occlusion.

### Ego-motion

A hand detected in the camera frame becomes useful only after the camera's own motion is removed:

\[
{}^{w}p_{\mathrm{hand}}(t)={}^{w}T_{c}(t)\ {}^{c}p_{\mathrm{hand}}(t)
\]

A head rotation error of 1° moves a hand at 0.5 m by 9 mm. Glasses and headsets solve this with calibrated cameras and an IMU. Internet video has neither, so scale and trajectory are uncertain. Moving hands also fill much of the image and corrupt visual odometry unless they are masked.

The size of the problem shows in HaWoR's results on the HOT3D dataset. After aligning each hand to the ground truth, joint error was 5 to 11 mm for four of the five methods. When only the first frames were aligned, the error in world coordinates was 33 mm for HaWoR and 119 to 156 mm for pipelines that attach a hand model to a standard SLAM system. Read the metric name before you compare papers: PA-MPJPE hides exactly the error a robot would execute.

### Hand pose

Most methods regress the MANO hand model, a mesh controlled by joint rotations and a few shape parameters. HaMeR reports 6.0 mm aligned joint error on FreiHAND and 7.7 mm on HO3Dv2, which includes held objects. Remaining difficulties:

- the held object hides the fingertips that make contact;
- a fingertip error of 5 mm cannot separate touching from hovering, so contact needs a tactile glove, an object model or a learned contact classifier;
- hands leave the image while the arm still moves;
- force is invisible.

### From human hand to robot hand

Fingertip retargeting solves a small optimization for each frame. This is the form used by AnyTeleop:

\[
\min_{q_t}\ \sum_i\lVert \alpha\,v_t^i-f_i(q_t)\rVert^2+\beta\lVert q_t-q_{t-1}\rVert^2\quad\text{s.t.}\quad q_l\le q_t\le q_u
\]

The \(v_t^i\) are human keypoint vectors, \(f_i\) is the robot's forward kinematics, \(\alpha\) corrects hand size and \(\beta\) smooths the motion. In teleoperation the operator sees the result and corrects it. Recorded video has no such feedback, so small errors become failed grasps.

Options, from most to least direct:

- **Same tool:** a handheld gripper identical to the robot's (UMI) removes the mapping problem.
- **Reduced action:** keep wrist pose and thumb–finger opening, and drive a parallel gripper. Phantom also paints the human arm out of the video and renders a robot in its place. It reports up to 92% success on a task without any robot data.
- **Full-hand retargeting:** needed for in-hand manipulation, and most sensitive to pose error.
- **Shared policy:** EgoMimic trains one policy on aligned human and robot data, with improvements of 34 to 228% over robot data alone in its tasks.

### Failure cases

- The head camera sits higher or tilts differently in the robot than in the training data.
- Image and joint state carry different delays. UMI measures each delay and aligns the streams.
- Fast head turns blur the image just when the target changes.
- Human motions exceed the robot's reach or speed, so a correct trajectory cannot be followed.

### Default choices

Use one wide head or chest camera plus wrist cameras, with hardware time stamps. For data collection prefer devices with built-in tracking over plain video. Judge hand trackers by world-frame error over several seconds. Start with wrist pose and gripper opening before attempting full-hand transfer.

It is settled that wrist views help contact. It is contested how much robot data human video can replace, because most studies test few tasks and few robots.
""",
    "09_human_robot_scene_understanding": r"""
### What to estimate about a person

| Quantity | Typical method | Reported accuracy | Used for |
|---|---|---|---|
| Presence and distance | Safety laser scanner, light curtain, safety-rated 3D camera | Certified tolerance | Slowing and stopping |
| 2D keypoints | ViTPose | 80.9 AP on COCO test-dev | Attention, activity |
| 3D body | HMR 2.0 | 70 mm joint error on 3DPW, pelvis-aligned | Proximity by body part, prediction |
| Gaze target | Gaze-LLE | State of the art at CVPR 2025 | Who or what a person attends to |

The 70 mm excludes the error in the person's absolute position. For distance to the robot, combine keypoints with measured depth.

### Speed and separation monitoring

The robot may move while the distance to every person stays above the protective separation distance:

\[
S_p=S_h+S_r+S_s+C+Z_d+Z_r
\]

- \(S_h=v_h(T_r+T_s)\) is the distance the person covers while the system reacts and stops. The default approach speed is \(v_h=1.6\) m/s.
- \(S_r=v_rT_r\) is robot motion during the reaction time, and \(S_s\) is its stopping distance.
- \(C\) is how far a body part can intrude before it is sensed. \(Z_d\) and \(Z_r\) are the position uncertainties of person and robot.

Example with illustrative values: reaction time 0.2 s, stopping time 0.4 s, robot speed 1 m/s with linear braking, and 0.1 m for the last three terms. The sum is 0.96 + 0.20 + 0.20 + 0.10 = 1.46 m. Every extra 100 ms of perception delay adds 0.26 m. A published setup with a UR3 at 0.5 m/s, 28 ms reaction and 400 ms stopping time arrived at about 0.8 m. Latency therefore decides floor space, and a slower but more accurate network can make the cell worse.

The alternative is **power and force limiting**: contact is allowed below pressure and force limits for each body region. The two modes combine well. Slow down as a person approaches, and stop for the head, where contact is not accepted.

### Standards

ISO 10218-1 and -2 were revised in 2025 and absorbed most of ISO/TS 15066, which until then was a separate technical specification. This summary relies on a 2026 review article and a manufacturer interview, because the standards are sold commercially.

- Collaboration is now a property of the application. The term "collaborative robot" was dropped.
- Speed and separation monitoring, power and force limiting, and hand-guided control are described as safety functions. Required levels are PL d or SIL 2 for Class II robots and PL b or SIL 1 for the lighter Class I.
- The scope excludes domestic and medical use and robots on mobile platforms, so home humanoids need other standards.
- The EU Machinery Regulation applies from 20 January 2027.

A neural body tracker has no such safety rating. The accepted architecture has two layers. A certified sensor and controller guarantee the stop. The learned perception runs above it and makes stops rarer by slowing, replanning or waiting early.

### Motion and intent

For walking people, a constant-velocity model outperformed the learned predictors in a 2019 comparison, so always include it as a baseline. For reaching arms, useful horizons are short. Intent signals such as gaze, head direction and reach onset help to choose the robot's next task. A cautious design lets predictions enlarge the protected zone and never shrink it.

### Handover

A handover has two phases, and perception changes between them.

1. **Before contact:** detect that a person offers or requests an object, estimate object and hand pose, and choose a grasp that leaves the fingers clear. For robot-to-human handover, present the handle or a free side.
2. **During contact:** vision is occluded, so force decides. Release when the measured load shifts to the person, and hold when it does not.

HandoverSim provides a reproducible benchmark based on recorded human motion. It counts contact with the hand and dropping the object as failures.

### Privacy

Robots at home also record visitors and family members who never agreed to it. In 2022 MIT Technology Review reported that intimate images from development versions of iRobot's Roomba J7 had been posted online by contract labelers. iRobot said that its paid testers had signed consent agreements. Practical measures are to convert images to keypoints on the device, store no raw video by default, show when recording is active, and set deletion dates. The EU AI Act has prohibited emotion inference at the workplace since 2 February 2025, except for medical or safety reasons. That limits "worker state" features in industrial products.

### Failure cases and defaults

- A seated, crouching or partly hidden person is missed. Test these poses explicitly.
- A person carrying a large box no longer looks like a person. Distance sensing must not depend on classification.
- Mannequins, posters and mirrors cause false stops.
- Skin tone, clothing and wheelchairs belong in the test matrix.

Start with a certified scanner for the stop function, add depth-based distance per body part for smooth slowing, and treat gaze and intent as hints. How learned perception could itself earn a safety rating is unresolved.
""",
    "10_failure_modes_in_robot_perception": r"""
### Failure taxonomy

| Symptom | Root cause | Run-time detection | Mitigation |
|---|---|---|---|
| Gripper closes behind or through a glass | Refraction returns background depth; highlights leave holes | RGB mask and depth plane disagree; hole ratio inside the mask | Learned stereo, extra views, contact-guarded approach |
| All grasps miss by the same offset | Hand-eye drift or a bumped mount; 0.5° at 0.6 m is 5 mm | Project the known gripper into the image and track the residual | Automatic recalibration, wrist servoing |
| Miss distance grows with speed | Time stamps differ; 50 ms at 0.5 m/s is 25 mm | Cross-correlate image motion with joint velocity | Hardware trigger, delay compensation |
| Robot fetches a wrong object for a missing one | Open-vocabulary scores rank the best match, even a poor one | Presence score, second view, tests with absent objects | Abstain and ask |
| Target jumps to an identical neighbor | Association by appearance after occlusion | Position change larger than physics allows | Motion gating, keep identity in the map |
| Pose flips by 180° | Symmetry, or a hidden handle or label | Two hypotheses with similar scores | Symmetry-aware grasps, new viewpoint |
| Two items lifted as one | Touching objects merged in one mask | Mask volume or lifted weight too large | Push apart, suction on one face |
| Robot searches where the object used to be | Stale map | Camera rays pass through the stored box | Free-space deletion, time stamps |
| Robot stops for nothing | Flying pixels at edges, multipath, steam, dust, a second depth camera | Obstacle appears in one sensor or for few frames | Edge filter, voting over time and sensors |
| Smeared or skewed image in fast motion | Exposure and rolling shutter; 10 ms at 1 m/s is 10 mm | Gyro rate, sharpness score | Short exposure, more light, global shutter |
| Policy collapses after a camera or lamp was moved | Visual shortcut in training data | Embedding distance to training data | Vary viewpoints in training, fix the mount |
| Robot continues after dropping the object | No check of the result | Gripper width, force, image after the action | Explicit verification and retry |

### Documented cases

- **Lost history after relabeling (Uber test vehicle, Tempe, March 2018).** The NTSB report shows that the system detected the pedestrian 5.6 s before impact. Her label then alternated between vehicle, other and bicycle. Each change discarded the tracking history, so the system predicted a static object or motion within the neighboring lane. *Lesson:* keep motion state independent of class labels.
- **Wrong contact location (Cruise, San Francisco, October 2023).** Another car had thrown a pedestrian into the robotaxi's path. The engineering analysis found that its object-detection lidar saw only her raised leg just before impact. The system classified the collision as a side impact and pulled over instead of making an emergency stop, dragging her about 20 feet. *Lesson:* after any unexplained contact, the safe default is to stay still.
- **A long tail (OK-Robot, homes, 2024).** The three most frequent causes were a wrong object from memory (9.3% of trials), a difficult grasp pose (8.0%) and hardware faults (7.5%). No single fix would have removed most failures.
- **Hidden shortcuts (LIBERO-Plus, 2025).** Vision-language-action models that scored about 95% fell below 30% under modest changes of camera viewpoint and initial robot pose.

### Run-time monitors

**Consistency checks** cost little and need no training. For a tracked state with prediction \(\hat{x}\) and measurement \(z\), test the normalized residual:

\[
d^2=(z-h(\hat{x}))^\top S^{-1}(z-h(\hat{x}))
\]

For a three-dimensional position, \(d^2>11.3\) should occur in only 1% of cases if the error model is right. A rising average means that calibration, timing or the noise model has changed. The same idea applies to depth against a rendered model, and to vision against gripper width.

**Learned monitors** watch the policy:

- FAIL-Detect trains on successful runs only and sets a time-varying threshold by conformal prediction.
- SAFE reads the internal features of a vision-language-action model and predicts failure on tasks it was not trained on. It needs examples of failed runs.
- Sentinel combines two detectors: inconsistency between successive action chunks, and a vision-language model that asks whether the task progresses. The second one catches policies that are confidently wrong.

Conformal guarantees hold when deployment data resemble the calibration data. A new site breaks that assumption, so recalibrate there. Judge a monitor by warning time before damage and by false alarms per shift. At 500 episodes per day, a 1% false-alarm rate means five needless stops.

### Three quick field tests

1. **Repeat:** approach one fixed target 20 times. A constant offset points to calibration, scatter points to perception noise.
2. **Change speed:** run the same motion at 25% and 100%. An offset that scales with speed points to timing.
3. **Change distance:** measure at 0.4, 0.8 and 1.2 m. Error that grows linearly points to rotation or intrinsics. Quadratic growth points to stereo or structured-light depth.

### Settled and open

It is settled that networks report high confidence on unfamiliar input, so their own score is a weak alarm. Independent physical checks remain the best value. Open questions are how early learned monitors can warn before contact, and how to compare them, since each paper defines failure and detection time differently.
""",
}

READING = {
    "00_task_map": [
        ("BOP benchmark task definitions", "https://bop.felk.cvut.cz/tasks/"),
        ("GraspNet project and benchmark", "https://graspnet.net/"),
        ("On Evaluation of Embodied Navigation Agents, 2018", "https://arxiv.org/abs/1807.06757"),
        ("OK-Robot: What Really Matters in Integrating Open-Knowledge Models for Robotics, 2024", "https://arxiv.org/abs/2401.12202"),
        ("Decomposing the Generalization Gap in Imitation Learning for Visual Robotic Manipulation, 2023", "https://arxiv.org/abs/2307.03659"),
    ],
    "01_object_detection_for_robotics": [
        ("SAM 3: Segment Anything with Concepts, 2025", "https://arxiv.org/abs/2511.16719"),
        ("DETRs Beat YOLOs on Real-time Object Detection (RT-DETR), 2023", "https://arxiv.org/abs/2304.08069"),
        ("Grounding DINO, 2023", "https://arxiv.org/abs/2303.05499"),
        ("Described Object Detection, NeurIPS 2023", "https://arxiv.org/abs/2307.12813"),
        ("CNOS: CAD-based Novel Object Segmentation, ICCV 2023 workshop", "https://arxiv.org/abs/2307.11067"),
        ("On Calibration of Modern Neural Networks, ICML 2017", "https://arxiv.org/abs/1706.04599"),
        ("TIDE: A General Toolbox for Identifying Object Detection Errors, 2020", "https://arxiv.org/abs/2008.08115"),
        ("ByteTrack, 2021", "https://arxiv.org/abs/2110.06864"),
    ],
    "02_pose_estimation_and_6d_pose": [
        ("BOP leaderboards", "https://bop.felk.cvut.cz/leaderboards/"),
        ("BOP Challenge 2024 on Model-Based and Model-Free 6D Object Pose Estimation, CVPR 2025 workshop", "https://arxiv.org/abs/2504.02812"),
        ("BOP Challenge 2020 on 6D Object Localization (metric definitions), ECCV 2020 workshop", "https://arxiv.org/abs/2009.07378"),
        ("FoundationPose, CVPR 2024", "https://arxiv.org/abs/2312.08344"),
        ("MegaPose, CoRL 2022", "https://arxiv.org/abs/2212.06870"),
        ("Normalized Object Coordinate Space (NOCS), CVPR 2019", "https://arxiv.org/abs/1901.02970"),
        ("BundleSDF, CVPR 2023", "https://arxiv.org/abs/2303.14158"),
        ("Implicit-PDF, 2021", "https://arxiv.org/abs/2106.05965"),
    ],
    "04_grasp_perception": [
        ("Planning Optimal Grasps (Ferrari and Canny), ICRA 1992", "https://people.eecs.berkeley.edu/~jfc/papers/92/FCicra92.pdf"),
        ("GraspNet-1Billion project and benchmark, CVPR 2020", "https://graspnet.net/"),
        ("Graspness Discovery in Clutters (GSNet), ICCV 2021", "https://arxiv.org/abs/2406.11142"),
        ("AnyGrasp, T-RO 2023", "https://arxiv.org/abs/2212.08333"),
        ("GraspGen: Diffusion-based 6-DOF Grasping, 2025", "https://arxiv.org/abs/2507.13097"),
        ("Dex-Net 3.0 (suction), ICRA 2018", "https://arxiv.org/abs/1709.06670"),
        ("DexGraspNet 2.0, 2024", "https://arxiv.org/abs/2410.23004"),
        ("GraspVLA, 2025", "https://arxiv.org/abs/2505.03233"),
    ],
    "05_scene_understanding_for_manipulation": [
        ("RoboEXP: Action-Conditioned Scene Graph via Interactive Exploration, 2024", "https://arxiv.org/abs/2402.15487"),
        ("SceneComplete: Open-World 3D Scene Completion, 2024", "https://arxiv.org/abs/2410.23643"),
        ("Unseen Object Amodal Instance Segmentation (UOAIS), ICRA 2022", "https://arxiv.org/abs/2109.11103"),
        ("GAPartNet, CVPR 2023", "https://arxiv.org/abs/2211.05272"),
        ("Ditto: Digital Twins of Articulated Objects from Interaction, CVPR 2022", "https://arxiv.org/abs/2202.08227"),
        ("Mechanical Search, ICRA 2019", "https://arxiv.org/abs/1903.01588"),
        ("ClearGrasp, 2019", "https://arxiv.org/abs/1910.02550"),
        ("FoundationStereo, CVPR 2025", "https://arxiv.org/abs/2501.09898"),
    ],
    "06_semantic_mapping_for_navigation": [
        ("Hydra: Real-time 3D Scene Graph Construction, RSS 2022", "https://arxiv.org/abs/2201.13360"),
        ("ConceptGraphs: Open-Vocabulary 3D Scene Graphs, 2023", "https://arxiv.org/abs/2309.16650"),
        ("Visual Language Maps for Robot Navigation, ICRA 2023", "https://arxiv.org/abs/2210.05714"),
        ("Clio: Task-Driven Open-Set 3D Scene Graphs, 2024", "https://arxiv.org/abs/2404.13696"),
        ("DynaMem: Dynamic Spatio-Semantic Memory, 2024", "https://arxiv.org/abs/2411.04999"),
        ("ObjectNav Revisited, 2020", "https://arxiv.org/abs/2006.13171"),
        ("Navigating to Objects in the Real World, 2022", "https://arxiv.org/abs/2212.00922"),
        ("Do Embodied VLMs Actually Use Their Scene-Graph Memory?, 2026", "https://arxiv.org/abs/2611.02056"),
    ],
    "07_egocentric_perception": [
        ("Vision-Based Manipulators Need to Also See from Their Hands, ICLR 2022", "https://arxiv.org/abs/2203.12677"),
        ("Vision in Action: Learning Active Perception from Human Demonstrations, 2025", "https://arxiv.org/abs/2506.15666"),
        ("HaWoR: World-Space Hand Motion Reconstruction, 2025", "https://arxiv.org/abs/2501.02973"),
        ("HaMeR: Reconstructing Hands in 3D with Transformers, 2023", "https://arxiv.org/abs/2312.05251"),
        ("AnyTeleop, RSS 2023", "https://arxiv.org/abs/2307.04577"),
        ("Universal Manipulation Interface (UMI), 2024", "https://arxiv.org/abs/2402.10329"),
        ("EgoMimic, 2024", "https://arxiv.org/abs/2410.24221"),
        ("Phantom: Training Robots Without Robots, CoRL 2025", "https://arxiv.org/abs/2503.00779"),
    ],
    "09_human_robot_scene_understanding": [
        ("Comparative Analysis of ISO 10218 (2011 vs. 2025) and Integration of ISO/TS 15066, 2026", "https://arxiv.org/abs/2602.17822"),
        ("Safe Physical HRI: Speed and Separation Monitoring with Power and Force Limiting, IROS 2019", "https://arxiv.org/abs/1908.03046"),
        ("Vision-Based Safety System for Barrierless Human-Robot Collaboration, IROS 2022", "https://arxiv.org/abs/2208.02010"),
        ("Object Handovers: a Review for Robotics, 2020", "https://arxiv.org/abs/2007.12952"),
        ("HandoverSim, ICRA 2022", "https://arxiv.org/abs/2205.09747"),
        ("What the Constant Velocity Model Can Teach Us About Pedestrian Motion Prediction, 2019", "https://arxiv.org/abs/1903.07933"),
        ("Humans in 4D (HMR 2.0), ICCV 2023", "https://arxiv.org/abs/2305.20091"),
        ("A Roomba recorded a woman on the toilet, MIT Technology Review 2022", "https://www.technologyreview.com/2022/12/19/1065306/roomba-irobot-robot-vacuums-artificial-intelligence-training-data-privacy/"),
    ],
    "10_failure_modes_in_robot_perception": [
        ("NTSB report HAR-19/03 on the Tempe collision, 2019", "https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf"),
        ("Quinn Emanuel and Exponent report on the Cruise accident, 2024", "https://assets.ctfassets.net/95kuvdv8zn1v/1mb55pLYkkXVn0nXxEXz7w/9fb0e4938a89dc5cc09bf39e86ce5b9c/2024.01.24_Quinn_Emanuel_Report_re_Cruise.pdf"),
        ("LIBERO-Plus: In-depth Robustness Analysis of VLA Models, 2025", "https://arxiv.org/abs/2510.13626"),
        ("Can We Detect Failures Without Failure Data? (FAIL-Detect), RSS 2025", "https://arxiv.org/abs/2503.08558"),
        ("SAFE: Multitask Failure Detection for VLA Models, NeurIPS 2025", "https://arxiv.org/abs/2506.09937"),
        ("Unpacking Failure Modes of Generative Policies (Sentinel), CoRL 2024", "https://arxiv.org/abs/2410.04640"),
        ("Introspective Perception: Learning to Predict Failures in Vision Systems, IROS 2016", "https://arxiv.org/abs/1607.08665"),
        ("A Gentle Introduction to Conformal Prediction, 2021", "https://arxiv.org/abs/2107.07511"),
    ],
}
