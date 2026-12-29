"""Topic notes and reading lists for 05_multimodal_perception."""

NOTES = {
    "00_overview": r"""
### What each modality measures

The numbers below are for common example hardware and set the scale; they are not limits of the modality.

| Modality | What it observes and its usual role | Rate and range | Characteristic failure |
|---|---|---|---|
| RGB camera | Texture, colour, category. Finds objects and feeds VLM and VLA backbones | 30-60 Hz; no metric scale from a single view | Occlusion by the gripper, low light, motion blur |
| Active stereo depth ([RealSense D435](https://www.realsenseai.com/product-family/430-series/)) | Metric surfaces. Grasp and collision geometry | Up to 90 Hz; best at 0.3-3 m, vendor error below 2% at 2 m | Glass, mirrors, black or thin parts, holes at object edges |
| 3D LiDAR ([Livox Mid-360](https://www.livoxtech.com/mid-360/specs)) | Long-range geometry. Mapping and localization | 10 Hz; 40 m at 10% reflectivity, 2 cm (1 sigma) at 10 m | Too sparse for small objects and grasping |
| Event camera | Changes in log brightness. Fast tracking | Asynchronous, sub-millisecond | Silent when nothing moves, noisy in the dark |
| Joint encoders and torques | The robot's own configuration and load. Closes the control loop | About 1 kHz on research arms | Friction and model error corrupt external-force estimates |
| Wrist force/torque | Net wrench at the tool. Insertion, polishing, contact detection | Hundreds of Hz to 1 kHz | Sees tool weight and inertia; cannot tell where contact is |
| Fingertip tactile | Local contact shape, shear, slip | 25-60 Hz optical, 100-400 Hz magnetic; only in contact | Wear, variation between sensor copies |
| Contact microphone | Vibration from impact, sliding, pouring | Tens of kHz | Motor and ambient noise |
| Language | Goal, referent, constraints | Once per task or correction | Ambiguity, reference to things that are absent |

Vision is long-range and precedes contact. Force and touch exist only during contact, which is often a small part of an episode. That asymmetry drives most design problems in this section.

### Where to fuse

- **In a state estimator.** A Kalman filter or factor graph is the right tool when the measurement model is known, as for encoders, IMU, LiDAR and fiducials. See [Sensor Fusion](../02_robot_perception_foundations/06_sensor_fusion.md).
- **At the input.** Signals are placed in one geometric frame before encoding. [3D-ViTac](https://arxiv.org/abs/2410.24091) turns taxels into 3D points and merges them with the camera point cloud. This needs good extrinsics and kinematics.
- **At the token level.** Each modality becomes tokens and a transformer attends across them. It handles missing inputs well and needs the most data.
- **At the feature or policy level.** Separate encoders are concatenated, or separate policies are combined with learned weights. Modules can be replaced one at a time.
- **By rate.** A slow network plans from images while a fast one corrects from touch. [Reactive Diffusion Policy](https://arxiv.org/abs/2503.02881) (RDP) plans at 1-2 Hz and corrects at more than 20 Hz.

The fusion point can decide the result. In the ablation of [ForceVLA](https://arxiv.org/abs/2505.22159), the baseline reached 45% success. Injecting force into the pretrained VLM through a mixture-of-experts layer gave 0%, concatenating it after the VLM gave 60%, and mixture-of-experts fusion after the VLM gave 80%. The authors attribute the collapse to disturbed pretrained features. For a pretrained backbone, adding new signals after it is the safer default.

### When an extra modality does not help

- **Joint training is harder to optimize.** On Kinetics video classification, [Wang et al.](https://arxiv.org/abs/1905.12681) measured 72.6% top-1 for RGB alone, 71.4% for RGB plus audio, and 70.0% for RGB, optical flow and audio together. Modalities overfit at different rates, so one learning schedule suits none of them.
- **The loop is too slow to use the signal.** On a peeling task RDP reports scores of 0.44 for a vision-only diffusion policy and 0.39-0.41 after adding tactile input to the same chunked policy. The score rose to 0.90 only when tactile input drove a fast correction loop.
- **The signal is redundant.** A wrist camera that sees the contact and a compliant gripper may already solve the task.
- **The signal is rare.** Networks learn to ignore inputs that are nearly constant; see [RGB, Depth, Tactile and Proprioception](01_rgb_depth_tactile_proprioception.md).

A quick test uses three numbers: the best single-modality policy, the fused policy, and the fused policy when the new channel is replaced by a recording from another episode. If the last two match, the policy ignores the sensor.

### Sensible defaults

- **Pick and place:** one external and one wrist camera, end-effector pose, gripper width.
- **Insertion, wiping, assembly:** add wrist force/torque or joint-torque estimates, with a control loop fast enough to react.
- **Fragile, occluded or in-hand tasks:** add fingertip tactile sensing.
- **Mobile bases:** LiDAR or stereo depth with an IMU.
- **Objects moving at several metres per second:** consider an event camera.

### Settled and contested

It is settled that touch and force carry information that images lack after contact, and that timing errors can cancel the benefit. Three questions remain open:

- whether explicit depth is still needed once RGB policies are trained on enough data;
- where new signals should enter a pretrained VLA;
- whether giving a policy its own joint state helps or harms generalization.
""",
    "01_rgb_depth_tactile_proprioception": r"""
### Three ways to sense force

RGB and depth are treated in [Depth, Stereo and RGB-D](../02_robot_perception_foundations/03_depth_stereo_rgbd.md). The contact signals are less familiar and are often confused with one another.

| Source | What it measures | Strength | Blind spot |
|---|---|---|---|
| Joint torque | Load on each joint; external force after subtracting a dynamics model | Covers the whole arm; built into some arms | Friction and model error; poor near singularities |
| Wrist force/torque sensor | Six-axis net wrench between flange and tool | Direct and fast | Squeezing force between fingers cancels out; contact location unknown |
| Fingertip tactile | Distribution of contact over the pad | Shape, shear, slip, internal grasp force | Contacts away from the pad |

With joint-torque sensing, the external wrench is estimated from the residual:

\[
\hat F_{ext} = (J^\top)^{+}\left(\tau_{meas} - M(q)\ddot q - C(q,\dot q)\dot q - g(q) - \tau_{fric}\right)
\]

A wrist sensor needs a similar correction for the weight and acceleration of everything mounted beyond it.

Quality varies widely. The [UR5e datasheet](https://www.universal-robots.com/media/1807465/ur5e_e-series_datasheets_web.pdf) lists a built-in flange sensor with ±50 N range, ±3.5 N precision and ±4 N accuracy. A dedicated [ATI Nano17](https://www.ati-ia.com/products/ft/ft_models.aspx?id=Nano17) in its 12 N calibration resolves 1/320 N. The first can detect a collision. It cannot regulate a 1 N touch.

### Alignment in time

Typical rates are 1 kHz for [Franka joint data](https://frankarobotics.github.io/docs/overview.html), 100-400 Hz for magnetic skin, 25-60 Hz for optical tactile sensors, 30 Hz for cameras and 5-20 Hz for policies. Two calculations show why this matters:

- At a hand speed of 0.5 m/s, a 40 ms offset between image and pose is a 20 mm position error.
- With a contact stiffness of 10 N/mm and an approach speed of 20 mm/s, force grows by 20 N within one 100 ms policy step.

[UMI](https://arxiv.org/abs/2402.10329) measured this directly. The same trained tossing policy succeeded in 105 of 120 trials (87.5%) with latency matching and in 69 of 120 (57.5%) without it. Good practice follows from that result:

- timestamp at the sensor, not at the subscriber;
- measure the latency of every stream and align to the slowest one;
- pass a window of high-rate force samples, since a single sample aliases;
- reproduce the same alignment at deployment.

### Turning non-visual signals into tokens

| Signal | Common encoding | Example |
|---|---|---|
| Joint or end-effector state | Linear projection to a token | [pi0](https://arxiv.org/abs/2410.24164) |
| Joint or end-effector state | Discretized and written as text tokens | [pi0.5](https://arxiv.org/abs/2504.16054) |
| Joint or end-effector state | MLP and cross-attention to 16 tokens, the same count as for images | [HPT](https://arxiv.org/abs/2409.20537) |
| External joint torque | Separate force encoder, then cross-attention | [FACTR](https://arxiv.org/abs/2502.17432) |
| Optical tactile image | Pretrained vision transformer, or PCA of marker motion | [Sparsh](https://arxiv.org/abs/2410.24090), [RDP](https://arxiv.org/abs/2503.02881) |
| Taxel grid | 3D points in the camera frame, using forward kinematics | [3D-ViTac](https://arxiv.org/abs/2410.24091) |
| Contact audio | Mel spectrogram treated as an image | [See, Hear, and Feel](https://arxiv.org/abs/2212.03858) |

A state vector that becomes one token competes with hundreds of image tokens. Token count, input scale and learning rate all affect whether the network uses it.

### Policies that ignore touch

*Modality laziness* ([Du et al., 2023](https://arxiv.org/abs/2305.01233)) means that joint training stops learning features from the harder modality once the easier one reduces the loss. *Modality competition* ([Huang et al., 2022](https://arxiv.org/abs/2203.12221)) is a proof that jointly trained late-fusion networks can learn only a subset of the modalities. Robot data makes this worse, because force stays near zero for most of an episode.

- **FACTR, recovery in bimanual box lifting, unseen objects:** vision only 4/30, vision plus joint torque 16/30, the same inputs with a curriculum that blurs images early in training 27/30.
- **[Policy Consensus](https://arxiv.org/abs/2509.23468), picking a marker hidden in a bag:** RGB only 35%, RGB and tactile concatenated 5%, separate policies combined with learned weights 65%. Adding touch the simple way was worse than leaving it out.

### Policies that lean on proprioception

The opposite shortcut is also common. Joint state correlates strongly with the next action, so a policy can replay a trajectory without looking. This is a case of [causal confusion](https://arxiv.org/abs/1905.11979).

- [Octo](https://arxiv.org/abs/2405.12213) reports that policies trained with proprioception "seemed generally worse".
- [robomimic](https://arxiv.org/abs/2108.03298) found that adding end-effector velocity and joint information caused a 49-88% relative drop for low-dimensional agents. Image-based agents were more tolerant.
- [State-free policies](https://arxiv.org/abs/2509.18644) improved from 0% to 85% when the table height changed and from 6% to 64% under horizontal shifts. They relied on relative end-effector actions and two wide-angle wrist cameras, so the result does not transfer to a setup where the cameras miss the target.

### Defaults and open questions

- Start with gripper width and end-effector pose, relative actions, and no joint velocities.
- Blur, mask or drop images during training so that the contact signal carries some of the loss.
- Give contact signals their own encoder and a correction loop above 20 Hz.
- Check use by swapping the signal between episodes at test time.

Whether large, varied datasets remove the need for these measures is unresolved. Most evidence comes from single labs with 20-120 trials per condition.
""",
    "02_visuotactile_learning": r"""
### Optical tactile sensors

A camera looks at the back of a soft, coated gel that is lit from several directions. Pressing an object into the gel tilts its surface and changes the shading. With a height map \(z=f(x,y)\), [the GelSight model](https://www.mdpi.com/1424-8220/17/12/2762) is

\[
I(x,y) = R\left(\frac{\partial f}{\partial x}, \frac{\partial f}{\partial y}\right)
\]

where \(R\) is a per-sensor reflectance function with one channel per light colour. Pressing a ball of known size on the gel calibrates a lookup table for the inverse of \(R\). Integrating the recovered gradients gives depth. Finger-sized versions resolve about 30-100 microns.

Printed markers add force information. Under normal load they spread outward, under shear they move together, and under in-plane torque they rotate. Their motion is roughly proportional to load, so marker flow is a direct input for control.

Slip follows from friction. A grasp holds while \(\lVert F_t\rVert \le \mu F_n\). Before full slip, the rim of the contact starts to move while the centre still sticks, and the shear force stops growing. A controller that sees this can tighten the grip in time. [She et al.](https://arxiv.org/abs/1910.02860) used such feedback in a 60 Hz grip loop to follow a loose cable by touch.

### Sensor families

| Family | Output | Strength | Weakness |
|---|---|---|---|
| Optical: GelSight, [DIGIT](https://arxiv.org/abs/2005.14679) | Image; DIGIT gives 640×480 at 60 fps over 19×16 mm | Finest geometry; works with vision networks | Bulky, camera-rate, gel wears |
| Magnetic skin: [ReSkin](https://arxiv.org/abs/2111.00071), [AnySkin](https://arxiv.org/abs/2409.08276) | 15 values from five 3-axis magnetometers, up to 400 Hz | Thin, cheap, senses shear, replaceable skin | Little spatial detail; disturbed by nearby magnets and steel |
| Resistive taxel array: [3D-ViTac](https://arxiv.org/abs/2410.24091) | 16×16 pressure grid per pad, about 30 Hz | Flexible, covers large areas | Mainly normal force; needs per-pad calibration |
| Event-based optical: [Evetac](https://arxiv.org/abs/2312.01236) | Marker tracking at 1 kHz | Vibration up to 498 Hz, early slip cues | Research hardware |

### Where touch has been shown to help

| Task | Without touch | With touch | Source |
|---|---|---|---|
| Grasping 12 unseen objects, choosing grasps by predicted outcome | 80% | 94% | [Calandra et al., 2017](https://arxiv.org/abs/1710.05512) |
| Inserting a peg past bumps inside a box | 25% | 75%; 100% with audio too | [See, Hear, and Feel](https://arxiv.org/abs/2212.03858) |
| Plug insertion | 1.7 of 10 | 6.7 of 10 | [AnySkin](https://arxiv.org/abs/2409.08276) |
| Card swiping | 2.0 of 10 | 7.0 of 10 | [AnySkin](https://arxiv.org/abs/2409.08276) |
| Peeling (score from 0 to 1) | 0.44 | 0.90 with a fast tactile loop | [RDP](https://arxiv.org/abs/2503.02881) |

[NeuralFeels](https://arxiv.org/abs/2312.13469) fuses touch and vision to track objects in the hand. It reports a 4.7 mm average pose drift for novel objects and up to 94% better tracking than vision alone under heavy occlusion. The common factor in all of these tasks is occlusion or a tolerance finer than the camera can see. The sensor matters too: in the AnySkin study, a DIGIT raised plug insertion only to 2.3 of 10. Trial counts are small, and no shared benchmark compares methods across labs.

### Representation learning

Labels such as force and slip are expensive, so self-supervision is attractive. [Sparsh](https://arxiv.org/abs/2410.24090) pretrained on more than 460,000 tactile images. It reports a 95.1% average improvement over end-to-end models on its own benchmark when only 33-50% of the labels are used. [T3](https://arxiv.org/abs/2406.13640) trained sensor-specific encoders and a shared trunk on over 3 million samples from 13 sensors. On sub-millimetre insertion its success rate was 25% above encoders trained from scratch and 53% above no touch.

It is contested how much of this a policy needs. RDP found that a PCA of marker motion performed about as well as raw tactile images and tolerated gel damage and replacement better.

### Simulation

- **Rendering:** [Taxim](https://arxiv.org/abs/2109.04027) maps gel shape to images from calibration data and roughly halved the pixel error of an earlier simulator (mean absolute error 5.6 against 10.9 grey levels).
- **Speed:** [TacSL](https://arxiv.org/abs/2408.06506) simulates tactile images on the GPU, over 200 times faster than prior work according to its authors.
- **Transfer:** a TacSL peg-insertion policy succeeded in 67 of 81 real trials without fine-tuning. For object placement, feeding the difference from a no-contact image with colour augmentation gave 91.4%, against 27.2% without augmentation.
- **Coarsening:** [Qi et al.](https://arxiv.org/abs/2309.09979) reduced touch to a discrete contact location for in-hand rotation, which shrinks the gap at the cost of detail.

Normal indentation transfers well. Shear, stick-slip and gel ageing remain the weak points.

### Durability

Soft surfaces are consumables. [GelSlim](https://arxiv.org/abs/1803.00628) added a fabric skin and tracked its signal over more than 3,000 grasps. ReSkin's models stayed accurate beyond 50,000 interactions. Replacement is the harder issue, because a policy learns the quirks of one skin. After a swap, plug-insertion success with ReSkin fell by 43 percentage points, to the camera-only level. With AnySkin it fell by 13 points. Changing the skin took 12 seconds for AnySkin and 58 seconds for DIGIT.

### Sensible defaults

- Use an optical sensor for shape, texture or pose in the hand, and a magnetic skin for slip and insertion policies.
- Feed the difference from a no-contact reference image, taken again at every start.
- Record the skin's serial number and age with every episode, and train on several skins.
- Run tactile corrections above 20 Hz, outside the action chunk.
""",
    "03_language_grounded_perception": r"""
### Three tasks under one word

"Grounding" covers tasks with different outputs and different ways to fail.

- **Phrase grounding.** Every noun phrase in a caption is linked to a box. [Flickr30k Entities](https://arxiv.org/abs/1505.04870) has 276,000 boxes. The phrases describe the image, so a match always exists.
- **Referring expressions.** One expression selects one object among similar ones: "the mug behind the kettle". The [RefCOCO family](https://arxiv.org/abs/1608.00272) is standard. RefCOCO+ bans location words, so it tests appearance only. A prediction counts when box IoU exceeds 0.5.
- **Spatial grounding.** The target is a place, often an empty one: "the free area left of the plate". There is no object to detect. [Where2Place](https://arxiv.org/abs/2406.10721) tests this on 100 real images.

A command such as "put the red mug on the shelf next to the books" needs a referring expression for the mug and spatial grounding for the shelf. A model that is strong at one may be weak at the other.

### Which output to request

| Output | Good for | Weakness |
|---|---|---|
| Box | Cropping, detection, prompting a segmenter | Includes background; poor for thin or tilted objects |
| Mask | Object point cloud, grasp sampling, collision geometry | Boundary pixels carry wrong depth |
| Point | Pick point, placement in free space, handle or button | No extent and usually no confidence value |
| Mark index | Letting a VLM choose among proposals | Bounded by proposal quality |

A point becomes a robot target by back-projection with depth \(Z\), intrinsics \(K\) and the camera pose:

\[
P_{base} = T_{base,cam}\begin{bmatrix} Z\,K^{-1}[u, v, 1]^\top \\ 1 \end{bmatrix}
\]

A camera with an 87° horizontal field of view at 0.6 m covers about 1.14 m, so an error of 1% of the image width is about 11 mm. That is acceptable for a mug and too large for a USB plug. Read depth as a median over the mask or a small patch, because single pixels at an edge can fall on the background.

### Marks and points as prompts

- **Set-of-mark** ([Yang et al., 2023](https://arxiv.org/abs/2310.11441)) overlays numbered segments and asks the VLM for a number. On a subset of RefCOCOg, GPT-4V rose from 25.7% to 86.4% accuracy. With perfect masks, segmentation rose from 75.6 to 90.1 mIoU, so the segmenter was the limit.
- **[Molmo](https://arxiv.org/abs/2409.17146)** was trained on human pointing data and writes coordinates as text, normalized to 0-100. The data includes "not present" examples.
- **[RoboPoint](https://arxiv.org/abs/2406.10721)** fine-tuned a VLM mainly on automatically generated synthetic scenes. On Where2Place, 46.8% of its points fell in the target region, against 29.1% for GPT-4o.
- **[MOKA](https://arxiv.org/abs/2403.03174)** uses marks to let a VLM choose grasp points and waypoints, which turns grounding into a motion plan.

Points need no action labels and are easy to check, which is why they became the usual interface between a VLM and a controller.

### Negation and absent objects

This is the most dangerous weakness for a robot, because a wrong answer looks like a right one.

- [NegBench](https://arxiv.org/abs/2501.09425) reports that CLIP answered 82% of affirmative four-way questions on VOC2007 correctly and 3% of negated ones.
- [gRefCOCO](https://arxiv.org/abs/2306.00968) includes expressions with no target. The best model in that paper returned an empty mask for 56% of them, so it marked some object in the other 44%.
- [POPE](https://arxiv.org/abs/2305.10355) (2023) found that LLaVA answered "yes" to 95% of balanced present/absent questions. Newer models are better, so measure your own.
- [SayPlan](https://arxiv.org/abs/2307.06135) observed the same in text: its LLM planner consistently failed search instructions that involved negation.

The cause is mainly the data. Captions describe what is present, and classic referring datasets guarantee a target. The remedies that work are:

- a separate presence estimate, as in [SAM 3](https://arxiv.org/abs/2511.16719), which multiplies each detection score by the probability that the concept is in the image at all;
- hard negatives in training;
- a second model as a check;
- set logic outside the network: detect "cups" and "red cups", then subtract.

### Evaluation for robots

- **Localization:** accuracy at IoU 0.5 for objects, share of points inside the target mask for places, and millimetres in the robot base frame.
- **Existence:** no-target accuracy and target accuracy, reported together, since a model can win either one alone by always or never answering.
- **Link to action:** [PointArena](https://arxiv.org/abs/2505.09990) reports a correlation of \(R^2=0.92\) between pointing scores and real manipulation success. It rests on three agents, so it is suggestive only.

### Settled and contested

Common nouns in uncluttered views are largely solved. Relations from a named viewpoint ("on my left"), counting beyond a few items, and negation are unreliable. It is contested whether explicit points and masks will survive as interfaces or be absorbed into end-to-end policies. They remain the practical default because a person can inspect them and a planner can reject them.
""",
    "04_open_vocabulary_robot_perception": r"""
### How CLIP and SigLIP score a match

Both train an image encoder and a text encoder so that matching pairs have a high dot product. [CLIP](https://arxiv.org/abs/2103.00020) used 400 million pairs and a softmax over the batch \(B\). For normalized embeddings \(x_i\) (image) and \(y_j\) (text), the image-to-text part is

\[
\mathcal{L}_{CLIP} = -\frac{1}{|B|}\sum_i \log \frac{e^{t\,x_i\cdot y_i}}{\sum_j e^{t\,x_i\cdot y_j}}
\]

[SigLIP](https://arxiv.org/abs/2303.15343) treats every pair as a yes/no question, with \(z_{ij}=1\) for a match and \(-1\) otherwise:

\[
\mathcal{L}_{SigLIP} = -\frac{1}{|B|}\sum_i\sum_j \log \sigma\big(z_{ij}(t\,x_i\cdot y_j + b)\big)
\]

Two consequences matter on a robot:

- A CLIP probability depends on the list of candidate labels. Remove the correct label and another one takes its share. A SigLIP score stands alone, yet its training negatives were mostly random captions, so it is not calibrated for "red mug" against "blue mug".
- Both compress an image into one vector and behave partly like a [bag of words](https://arxiv.org/abs/2210.01936). Attributes and relations bind weakly.

### Detectors and segmenters

| System | Output | Reported result | Use |
|---|---|---|---|
| [Grounding DINO](https://arxiv.org/abs/2303.05499) | Boxes from phrases | 52.5 AP on COCO, zero-shot | Offline labelling, prompting SAM |
| [OWLv2](https://arxiv.org/abs/2306.09683) | Boxes from phrases or image examples | 44.6 AP on LVIS rare classes (L/14) | Presence check |
| [YOLO-World](https://arxiv.org/abs/2401.17270) | Boxes | 35.4 AP on LVIS at 52 FPS (V100) | On-board, high rate |
| [SAM 3](https://arxiv.org/abs/2511.16719) | Masks and tracks of all instances | 48.8 mask AP on LVIS; 30 ms per image on an H200 | Default where compute allows |

These numbers come from different protocols and do not rank the systems. Use a detector for a list of named objects. Use a segmenter when geometry follows. Use dense per-pixel embeddings when the queries are unknown at mapping time.

### Lifting features to 3D

A map stores the weighted average of the features seen from \(n\) views at each voxel or object:

\[
F(v) = \frac{\sum_{i=1}^{n} w_i\, f_i(v)}{\sum_{i=1}^{n} w_i}
\]

- **Dense maps** such as [OpenScene](https://arxiv.org/abs/2211.15654) and [ConceptFusion](https://arxiv.org/abs/2302.07241) answer queries nobody planned. A 768-dimensional float feature takes 3 KB, so one million voxels need about 3 GB.
- **Object maps** store one feature per segment. [HOV-SG](https://arxiv.org/abs/2403.17846) reports a 75% smaller map. In [ConceptGraphs](https://arxiv.org/abs/2309.16650), about 70% of node labels and 90% of edges were judged correct.

Averaging blurs features across object boundaries and mixes parts with wholes. Weight views by distance and mask confidence, and keep the best image crop so that a VLM can look again.

### What mobile manipulation results show

| System | Setting | Success | Main lesson |
|---|---|---|---|
| [HomeRobot](https://arxiv.org/abs/2306.11565) baseline, 2023 | Simulation | 14.8% with ground-truth masks, 0.4% with a detector | Perception dominated the loss |
| HomeRobot baseline, 2023 | Real apartment, 20 episodes | 20% | Simple skills transferred |
| [NeurIPS 2023 challenge](https://arxiv.org/abs/2407.06939) winner | Simulation, unseen homes | 10.8%; baseline 0.8% | Error detection and retries separated the teams |
| [OK-Robot](https://arxiv.org/abs/2401.12202), 2024 | 10 real homes, 171 trials | 58.5%; 82.4% after decluttering and better queries | Integration details matter most |
| [DynaMem](https://arxiv.org/abs/2411.04999), 2024 | Real rooms, objects moved, 30 queries | 70%; OK-Robot 30% | Maps must be able to forget |

OK-Robot's failure analysis is worth studying. The top causes were retrieving the wrong object from memory (9.3%), a hard grasp pose (8.0%) and robot hardware faults (7.5%), followed by a long tail. No single fix would have solved it. Four stages that each succeed 85% of the time give only 52% overall, so retries and verification often buy more than a better detector.

### Thresholds and calibration

The cosine scores have no fixed meaning. They shift with prompt wording, crop size, lighting and model version. A robot that returns the best match always finds something, including for an object that is absent.

- Compare the query with neutral phrases. [LERF](https://arxiv.org/abs/2303.09553) scores a location by how much closer it is to the query than to "object", "things", "stuff" and "texture".
- Verify in two stages. DynaMem finds the best voxel, then runs OWLv2 on the latest image of that place. Removing the check lowered its offline benchmark score from 70.6% to 59.2%.
- Calibrate on site. Collect 50-100 queries, half of them for absent objects, and set the threshold from the cost of a wrong fetch against the cost of asking.
- Recalibrate after every model or prompt change.

### Settled and contested

Open-vocabulary naming of common household objects works well enough to build on. Fine attributes, parts and absent objects do not. It is contested whether a persistent feature map is needed, or whether stored images plus a strong VLM at query time are enough. DynaMem's best offline variant (74.5%) combined the two.
""",
    "05_documentation_of_scene_memory": r"""
### What a robot should write down

Scene memory is the record that lets a robot answer "where is it, how do I know, and is that still true?" after the object has left the camera view. Six kinds of content are worth storing:

- **Objects:** identity, category, embedding, pose with covariance, extent, state (open, full, dirty).
- **Relations:** on, in, attached to, belongs to.
- **Places:** rooms, surfaces, containers, and how they connect.
- **Events:** who did what, when, and what changed.
- **Provenance:** which sensor, model version and frame produced each claim, and whether a person confirmed it.
- **Uncertainty:** probability that the object is still there, kept apart from the confidence in its label.

The last two are often missing, and their absence makes errors impossible to trace. A record could look like this:

```json
{
  "id": "obj_0412",
  "labels": [{"name": "blue mug", "p": 0.83, "source": "detector_v2"}],
  "pose": {"frame": "map", "xyz_m": [2.31, 0.84, 0.92], "sigma_m": 0.03},
  "relation": {"type": "on", "target": "counter_02"},
  "state": {"contains": "unknown"},
  "first_seen": "2026-12-01T08:12:04Z",
  "last_seen": "2026-12-01T10:40:51Z",
  "last_looked": "2026-12-01T12:41:10Z",
  "p_present": 0.22,
  "evidence": ["frame_88121.jpg", "frame_90377.jpg"],
  "events": [{"t": "2026-12-01T08:15:30Z", "actor": "robot", "action": "placed"}]
}
```

The field `last_looked` differs from `last_seen`. It records that the robot viewed the place and did not find the object.

### Structures

| Structure | Answers well | Weakness | Example |
|---|---|---|---|
| Voxel map with language features | "Where is something like X?" | Large; no identity or events | [DynaMem](https://arxiv.org/abs/2411.04999) |
| 3D scene graph | Relations, rooms, symbolic planning | Errors in merging objects persist | [Hydra](https://arxiv.org/abs/2201.13360), [ConceptGraphs](https://arxiv.org/abs/2309.16650) |
| Posed keyframes | Questions nobody anticipated; a VLM can look again | Expensive to query | [3D-Mem](https://arxiv.org/abs/2411.17735) |
| Captions with time and position | "When did you last see X?" | Limited to what the captioner mentioned | [ReMEmbR](https://arxiv.org/abs/2409.13682) |

The 3D scene graph was introduced by [Armeni et al. (2019)](https://arxiv.org/abs/1910.02527) with layers for building, room, object and camera. [Rosinol et al. (2020)](https://arxiv.org/abs/2002.06289) added moving agents and relations over time. Hydra builds the graph in real time and corrects it after loop closures.

### Episodic and semantic memory

Episodic memory holds dated observations: "at 08:15 the robot placed the mug on counter 2". Semantic memory holds what is usually true: "mugs live in the left cabinet". The second is built from the first by consolidation. Keep both, for two reasons:

- After an object is moved, the semantic prior tells the robot where to search next.
- A wrong generalization can be repaired only if the episodes behind it still exist.

Raw episodes grow without limit, so older ones are summarized while their event records are kept.

### Retrieval for LLM and VLM planners

A whole home does not fit usefully into a prompt.

- **Expand on demand.** [SayPlan](https://arxiv.org/abs/2307.06135) shows the LLM a collapsed graph and lets it open rooms. The office graph fell from 6,731 to 878 tokens and the home graph from 6,598 to 1,817.
- **Search by text, time and place.** ReMEmbR gives an LLM three retrieval functions over a vector database and lets it call them repeatedly. It took about 25 seconds per question on a 21.5-minute recording. On its longest recordings the average position error was still 46 m, so its answers need checking before the robot drives.
- **Let the policy choose keyframes.** [MemER](https://arxiv.org/abs/2510.20328) trains a high-level policy to select the frames to remember. Its authors note that it cannot yet delete them.

Return the time stamp and \(p_{present}\) with every retrieved fact. A planner cannot discount old information that looks current.

### Staleness and forgetting

Belief in presence should fall with time and fall sharply after a failed look. With departure rate \(\lambda\), missed-detection probability \(P_M\) and false-alarm probability \(P_F\):

\[
b^- = b\,e^{-\lambda \Delta t}, \qquad b^{+} = \frac{P_M\, b^-}{P_M\, b^- + (1-P_F)(1-b^-)}
\]

This is a simple case of the [persistence filter](https://research.google/pubs/towards-lifelong-feature-based-mapping-in-semi-static-environments/) (Rosen et al., ICRA 2016). Take \(b=0.9\), \(\lambda=0.1\) per hour, two hours elapsed, \(P_M=0.1\) and \(P_F=0.02\). The belief decays to 0.74, and one clear look at an empty spot takes it to 0.22, the value in the record above.

- Set \(\lambda\) by class: near zero for a sink, high for a cup or a phone.
- Update only if the place was visible. An occluded view is no evidence of absence. DynaMem casts rays through its voxels to decide what should have been seen.
- Lower the belief and keep the record. Deleting it also erases the history.

DynaMem shows the value of this. With objects moved between queries, 53% of trials with a static map failed because the object was no longer where the map said, against 6.7% with updates.

### Evaluation

- **Question answering:** [OpenEQA](https://open-eqa.github.io/) has over 1,600 questions from more than 180 real environments. Its paper reports 48.5% for GPT-4V and 85.9% for people. NaVQA, from ReMEmbR, scores position and time errors.
- **Change:** move, add and remove objects between visits, then measure how often the robot goes to an outdated location.
- **Absence:** ask for objects that were never there.
- **Growth:** plot query time, storage and accuracy against hours of operation.

There is no accepted benchmark over weeks of use with real people changing the scene. This is the main gap between published systems and products.
""",
    "06_event_cameras_and_high_speed_vision": r"""
### How events are generated

Each pixel works on its own. It remembers the log intensity \(L=\log I\) at its last event and fires when the change reaches a contrast threshold \(C\):

\[
\Delta L(\mathbf{x}_k,t_k) = L(\mathbf{x}_k,t_k) - L(\mathbf{x}_k,t_k-\Delta t_k) = p_k\,C, \qquad p_k\in\{+1,-1\}
\]

An event is the tuple \((\mathbf{x}_k, t_k, p_k)\). Under constant lighting, moving edges cause the change:

\[
\Delta L \approx -\nabla L\cdot \mathbf{v}\,\Delta t
\]

An edge parallel to its own motion therefore produces nothing, and neither does a static scene. An edge with a 2:1 brightness ratio and a threshold of 0.25 gives \(\ln 2/0.25\approx 2.8\), so about two events per pixel.

The gain is easy to estimate. An object crossing at 10 m/s and 3 m distance moves about 1,850 pixels per second in a camera with a 554-pixel focal length. A 10 ms exposure smears it over 18 pixels. A sensor latency of 1 ms corresponds to under 2 pixels.

### Sensor specifications

| Sensor | Resolution | Latency | Dynamic range |
|---|---|---|---|
| [Sony/Prophesee IMX636](https://www.prophesee.ai/event-based-sensor-imx636-sony-prophesee/) | 1280×720 | Below 100 µs at 1,000 lux; below 1,000 µs at 5 lux | Above 86 dB, or above 120 dB counted from the low-light cut-off |
| [iniVation DVXplorer](https://inivation.com/wp-content/uploads/2023/11/2023-11-iniVation-devices-Specifications.pdf) | 640×480 | Below 1 ms typical | About 90-110 dB |
| [iniVation DAVIS346](https://inivation.com/wp-content/uploads/2023/11/2023-11-iniVation-devices-Specifications.pdf) | 346×260, plus frames | Below 1 ms typical | About 120 dB for events, 55 dB for its frames |

All values are from the vendors. Latency grows tenfold in dim light, and two dynamic-range definitions give very different numbers for one chip. Compare data sheets with care.

### Representations

| Representation | Keeps | Loses | Typical use |
|---|---|---|---|
| Event frame (counts per pixel) | Edges | Timing inside the window | Reusing image networks |
| Time surface (time of last event per pixel) | Recency and direction of motion | Older events; suffers in dense texture | Corners, tracking, stereo |
| Voxel grid (\(B\) time bins) | Coarse timing | Exact timing | Optical flow, odometry, detection |
| Raw events (spiking, graph or point networks) | Everything | Mature tooling and pretrained weights | Low-power research |

The [voxel grid](https://arxiv.org/abs/1812.08156) spreads each event over neighbouring time bins:

\[
V(x,y,b) = \sum_k p_k \max\big(0, 1-|b-t_k^*|\big), \qquad t_k^* = (B-1)\frac{t_k-t_1}{t_N-t_1}
\]

with the sum over the events at pixel \((x,y)\). It is the usual default for learned methods.

### Contrast maximization

[Gallego et al. (2018)](https://arxiv.org/abs/1804.01306) estimate motion without frames or training. Warp events to a reference time under candidate motion \(\theta\), accumulate them, and maximize the variance of the result:

\[
\mathbf{x}_k' = \mathbf{W}(\mathbf{x}_k,t_k;\theta), \quad H(\mathbf{x};\theta)=\sum_k \delta(\mathbf{x}-\mathbf{x}_k'), \quad \theta^*=\arg\max_\theta \mathrm{Var}\big(H(\cdot;\theta)\big)
\]

The right motion lines the events up into sharp edges. It works well for rotation, planar motion and local flow. With warps that can contract, such as zoom, all events may pile onto a few pixels and give a false maximum. This is [event collapse](https://arxiv.org/abs/2207.04007), and it calls for regularization.

### Main algorithms

- **Reconstruction:** [E2VID](https://arxiv.org/abs/1906.07165) turns events into video, so that ordinary vision networks can be applied.
- **Optical flow:** [E-RAFT](https://arxiv.org/abs/2108.10552) cut end-point error by 23% on the MVSEC benchmark.
- **Odometry:** [Ultimate SLAM](https://arxiv.org/abs/1709.06310) fuses events, frames and an IMU, and reports 85% better accuracy than frames with an IMU. [DEVO](https://arxiv.org/abs/2312.09800) uses events only.
- **Detection:** [RVT](https://arxiv.org/abs/2212.05598) reaches 47.2% mAP on the Gen1 automotive set in under 12 ms on a T4 GPU.

### Robot results

| Task | Result | Source |
|---|---|---|
| Quadrotor avoiding fast-moving obstacles | 3.5 ms total latency, relative speed up to 10 m/s | [Falanga et al., 2020](https://doi.org/10.1126/scirobotics.aaz9712) |
| Quadruped catching with a net | 83% at up to 15 m/s from 4 m; 22 throws recorded | [Forrai et al., 2023](https://arxiv.org/abs/2303.17479) |
| Catching ping-pong balls | 81% at up to 13 m/s on a Jetson NX | [EV-Catcher, 2022](https://arxiv.org/abs/2304.07200) |
| Road-user detection with a 20 fps camera plus events | Latency of a 5,000 fps camera at the bandwidth of a 45 fps camera | [Gehrig and Scaramuzza, 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11136662/) |

### Why adoption is limited

- **Most robots do not need it.** Manipulation is slow and often pauses, and a paused scene gives no events. A well-lit global-shutter camera above 100 fps covers many fast tasks.
- **Sensing is one part of the delay.** The benefit appears only when computation and actuators are also fast.
- **The data rate depends on the scene.** Ego-motion over rich texture can flood the link. [Gehrig and Scaramuzza (2022)](https://arxiv.org/abs/2203.14672) found that lower-resolution sensors can do better in low light and at high speed.
- **Pretrained models expect frames.** Converting events to frames allows reuse and gives up part of the timing advantage.
- **Price.** iniVation's [online shop](https://shop.inivation.com/) listed single cameras at €1,400 to €5,900 in December 2026.

### Sensible defaults

Choose an event camera when relative motion exceeds a few metres per second, when lighting changes strongly, or when power is very tight. Pair it with frames and an IMU. Start with a voxel grid and a pretrained recurrent network, and use contrast maximization when training data is missing. Tune the threshold biases on site and check for flicker from LED lamps.
""",
}

READING = {
    "00_overview": [
        ("What Makes Training Multi-Modal Classification Networks Hard?, CVPR 2020", "https://arxiv.org/abs/1905.12681"),
        ("Making Sense of Vision and Touch, ICRA 2019", "https://arxiv.org/abs/1810.10191"),
        ("Reactive Diffusion Policy: Slow-Fast Visual-Tactile Policy Learning, RSS 2025", "https://arxiv.org/abs/2503.02881"),
        ("ForceVLA: Force-aware MoE for Contact-rich Manipulation, NeurIPS 2025", "https://arxiv.org/abs/2505.22159"),
        ("3D-ViTac: Learning Fine-Grained Manipulation with Visuo-Tactile Sensing, CoRL 2024", "https://arxiv.org/abs/2410.24091"),
    ],
    "01_rgb_depth_tactile_proprioception": [
        ("FACTR: Force-Attending Curriculum Training for Contact-Rich Policy Learning, 2025", "https://arxiv.org/abs/2502.17432"),
        ("Multi-Modal Manipulation via Multi-Modal Policy Consensus, 2025", "https://arxiv.org/abs/2509.23468"),
        ("Do You Need Proprioceptive States in Visuomotor Policies?, 2025", "https://arxiv.org/abs/2509.18644"),
        ("Causal Confusion in Imitation Learning, NeurIPS 2019", "https://arxiv.org/abs/1905.11979"),
        ("On Uni-Modal Feature Learning in Supervised Multi-Modal Learning, ICML 2023", "https://arxiv.org/abs/2305.01233"),
        ("Universal Manipulation Interface, RSS 2024", "https://arxiv.org/abs/2402.10329"),
        ("Scaling Proprioceptive-Visual Learning with Heterogeneous Pre-trained Transformers, NeurIPS 2024", "https://arxiv.org/abs/2409.20537"),
    ],
    "02_visuotactile_learning": [
        ("GelSight: High-Resolution Robot Tactile Sensors for Estimating Geometry and Force, Sensors 2017", "https://www.mdpi.com/1424-8220/17/12/2762"),
        ("The Feeling of Success: Does Touch Sensing Help Predict Grasp Outcomes?, CoRL 2017", "https://arxiv.org/abs/1710.05512"),
        ("AnySkin: Plug-and-play Skin Sensing for Robotic Touch, 2024", "https://arxiv.org/abs/2409.08276"),
        ("Sparsh: Self-supervised touch representations for vision-based tactile sensing, CoRL 2024", "https://arxiv.org/abs/2410.24090"),
        ("Transferable Tactile Transformers (T3), CoRL 2024", "https://arxiv.org/abs/2406.13640"),
        ("TacSL: A Library for Visuotactile Sensor Simulation and Learning, 2024", "https://arxiv.org/abs/2408.06506"),
        ("Neural feels with neural fields: Visuo-tactile perception for in-hand manipulation, Science Robotics 2024", "https://arxiv.org/abs/2312.13469"),
    ],
    "03_language_grounded_perception": [
        ("Modeling Context in Referring Expressions, ECCV 2016", "https://arxiv.org/abs/1608.00272"),
        ("GRES: Generalized Referring Expression Segmentation, CVPR 2023", "https://arxiv.org/abs/2306.00968"),
        ("Set-of-Mark Prompting Unleashes Extraordinary Visual Grounding in GPT-4V, 2023", "https://arxiv.org/abs/2310.11441"),
        ("RoboPoint: A Vision-Language Model for Spatial Affordance Prediction, CoRL 2024", "https://arxiv.org/abs/2406.10721"),
        ("Molmo and PixMo: Open Weights and Open Data for Vision-Language Models, 2024", "https://arxiv.org/abs/2409.17146"),
        ("Vision-Language Models Do Not Understand Negation, CVPR 2025", "https://arxiv.org/abs/2501.09425"),
        ("PointArena: Probing Multimodal Grounding Through Language-Guided Pointing, 2025", "https://arxiv.org/abs/2505.09990"),
    ],
    "04_open_vocabulary_robot_perception": [
        ("Learning Transferable Visual Models From Natural Language Supervision (CLIP), 2021", "https://arxiv.org/abs/2103.00020"),
        ("Sigmoid Loss for Language Image Pre-Training (SigLIP), ICCV 2023", "https://arxiv.org/abs/2303.15343"),
        ("HomeRobot: Open-Vocabulary Mobile Manipulation, CoRL 2023", "https://arxiv.org/abs/2306.11565"),
        ("Lessons from the NeurIPS 2023 HomeRobot OVMM Challenge, 2024", "https://arxiv.org/abs/2407.06939"),
        ("OK-Robot: What Really Matters in Integrating Open-Knowledge Models for Robotics, 2024", "https://arxiv.org/abs/2401.12202"),
        ("DynaMem: Online Dynamic Spatio-Semantic Memory for Open World Mobile Manipulation, 2024", "https://arxiv.org/abs/2411.04999"),
        ("ConceptFusion: Open-set Multimodal 3D Mapping, RSS 2023", "https://arxiv.org/abs/2302.07241"),
    ],
    "05_documentation_of_scene_memory": [
        ("3D Scene Graph: A Structure for Unified Semantics, 3D Space, and Camera, ICCV 2019", "https://arxiv.org/abs/1910.02527"),
        ("Hydra: A Real-time Spatial Perception System for 3D Scene Graph Construction, RSS 2022", "https://arxiv.org/abs/2201.13360"),
        ("SayPlan: Grounding Large Language Models using 3D Scene Graphs, CoRL 2023", "https://arxiv.org/abs/2307.06135"),
        ("ReMEmbR: Building and Reasoning Over Long-Horizon Spatio-Temporal Memory, 2024", "https://arxiv.org/abs/2409.13682"),
        ("Towards Lifelong Feature-Based Mapping in Semi-Static Environments, ICRA 2016", "https://research.google/pubs/towards-lifelong-feature-based-mapping-in-semi-static-environments/"),
        ("Khronos: Spatio-Temporal Metric-Semantic SLAM in Dynamic Environments, RSS 2024", "https://arxiv.org/abs/2402.13817"),
        ("OpenEQA: Embodied Question Answering in the Era of Foundation Models, CVPR 2024", "https://open-eqa.github.io/"),
    ],
    "06_event_cameras_and_high_speed_vision": [
        ("Event-based Vision: A Survey, TPAMI 2020", "https://arxiv.org/abs/1904.08405"),
        ("A Unifying Contrast Maximization Framework for Event Cameras, CVPR 2018", "https://arxiv.org/abs/1804.01306"),
        ("Unsupervised Event-based Learning of Optical Flow, Depth, and Egomotion, CVPR 2019", "https://arxiv.org/abs/1812.08156"),
        ("Low-latency automotive vision with event cameras, Nature 2024", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11136662/"),
        ("Event-based Agile Object Catching with a Quadrupedal Robot, ICRA 2023", "https://arxiv.org/abs/2303.17479"),
        ("Are High-Resolution Event Cameras Really Needed?, 2022", "https://arxiv.org/abs/2203.14672"),
        ("Recurrent Vision Transformers for Object Detection with Event Cameras, CVPR 2023", "https://arxiv.org/abs/2212.05598"),
    ],
}
