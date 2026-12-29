"""Topic notes for 07_data_simulation_and_training (all slugs except 01 and 05)."""

NOTES = {
    "00_overview": r"""
This directory covers how robot policies get their training data, how the data is mixed, and how the result is measured. The central fact is a trade between quantity and relevance: the data that is easiest to collect says least about what motor command to send.

### The data pyramid

| Source | What it costs | What it teaches | What is missing |
|---|---|---|---|
| Web images and video | Almost nothing | Object names, scene layout, typical event order | Actions, contact, metric scale |
| Egocentric human video with hand tracking | One person-hour gave 1,400 demonstrations in EgoMimic, against 135 by teleoperation | Hand paths, grasp choice, task order | Robot kinematics, gripper commands |
| Handheld grippers and exoskeletons | About 3 times teleoperation speed (UMI, DexCap) | End-effector paths in many real places | Feasibility for the target arm |
| Simulation and synthesized demonstrations | Compute, plus asset and scene building | Coverage, reinforcement learning, rare states | True contact and appearance |
| Teleoperation on the target robot | One operator and one robot, in real time | Executable commands with correct timing | Scale and variety |
| Autonomous rollouts with interventions | A supervised fleet | Recovery from the policy's own mistakes | Anything the policy never reaches |

NVIDIA described this layering as a pyramid when it introduced GR00T N1 (March 2025). That model used 88 hours of in-house teleoperation at the top, about 827 hours of generated robot video, and 780,000 simulated trajectories equal to 6,500 hours, produced in 11 hours of compute time. π0.5 (April 2025) made the same point with real data: about 400 hours of mobile manipulation were only 2.4% of its first training phase, and removing the other sources clearly reduced performance.

### How sources are combined

There are three common patterns, and large systems use all of them.

1. **Pretrain, then fine-tune.** Broad data first, target-robot data last. Simple, but late fine-tuning can erase skills and language following.
2. **Co-train.** Sample simulated or foreign data and target-robot data in every batch.
3. **Label, then merge.** Action-free video gets pseudo-actions from an inverse dynamics model, a latent action model or hand retargeting, and then joins the robot data.

For co-training with simulation the loss is
\[
\mathcal{L}=\alpha\,\mathcal{L}_{\mathrm{sim}}+(1-\alpha)\,\mathcal{L}_{\mathrm{real}},
\]
where \(\alpha\) is the probability of drawing a simulated sample. Maddukuri et al. (RSS 2025) measured an average gain of 38% on real tasks. The ratio mattered: on one task with 20 real and 1,000 simulated demonstrations, \(\alpha=0.99\) was best and equal mixing was worse.

Weights between datasets matter as much as size. Re-Mix (CoRL 2024) learned domain weights for Open X-Embodiment data that beat uniform weights by 38% and expert-chosen weights by 32% on average. A quarter of the data, chosen with those weights, performed about as well as all of it.

### Reference quantities

- **One narrow task, one location.** 50 demonstrations, or 10–20 minutes of recorded data per task in the original ALOHA work.
- **One task, any room and any object of the category.** About 32 environments with 50 demonstrations each. Four collectors with handheld grippers did this in one afternoon (ICLR 2025).
- **An open multi-task policy.** Roughly 100,000 to 1,000,000 trajectories: OpenVLA used 970,000.
- **Industrial pretraining.** Tens of thousands of hours or more; see [Robot Data Bottleneck](01_robot_data_bottleneck.md) for company-reported figures.

### A working order of decisions

1. Write down the deployment distribution: rooms, objects, instructions, camera mounts and success criterion.
2. Pick the evaluation first, with enough trials to see the improvement you hope for. The arithmetic is in [Evaluation and Benchmarks](08_evaluation_and_benchmarks.md).
3. Collect a small set on the target robot and train a baseline. Its failures tell you which layer of the pyramid to buy next.
4. Failures on new rooms or objects call for diverse data from handheld devices or human video. Failures near contact call for target-robot demonstrations and interventions. Failures on rare states call for simulation.
5. Fix action conventions, normalization and time alignment before merging anything. Check these first when a merge makes a policy worse.
6. Tune mixture weights, then retrain and repeat from step 3.

### Where each topic is covered

- Collection hardware, quality control and interventions: [Teleoperation and Demonstrations](02_teleoperation_and_demonstrations.md).
- Public datasets, licences and format problems: [Cross Embodiment Datasets](03_cross_embodiment_datasets.md).
- Physics engines and how to choose one: [Simulation Platforms](04_simulation_platforms.md), and transfer methods in [Sim2real and Domain Randomization](05_sim2real_and_domain_randomization.md).
- Latent actions, retargeted video and augmentation: [Synthetic Data and Video Data](06_synthetic_data_and_video_data.md).
- Visual encoders: [Self Supervised Robot Perception](07_self_supervised_robot_perception.md).

### What is contested

Groups disagree on which layer should grow. Companies with fleets argue for real robot hours, others for egocentric human video, others for generated video or simulation. No public study compares them at equal cost on the same robot and tasks. Until one exists, treat a claim that one source is enough as a statement about that group's tasks.
""",
    "02_teleoperation_and_demonstrations": r"""
A demonstration is useful when the recorded action, replayed or imitated, would reproduce the recorded result. Collection interfaces differ in how close they come to that, how fast they are, and what they cost.

### Interfaces compared

| Interface | Speed and cost | Fidelity | Action label |
|---|---|---|---|
| Leader-follower arms (ALOHA, GELLO) | ALOHA: under $20,000 for the whole two-arm station; a GELLO controller: under $300 | High; the operator feels joint limits, but little contact force | Leader joint positions, exact |
| VR controller or hand tracking (DROID, Open Teach) | Headset about $300–500 | Medium; goes through inverse kinematics, no force feedback | End-effector pose or velocity, exact |
| Exoskeleton (AirExo, DexUMI) | AirExo about $600; DexUMI 3.2 times faster than teleoperation | Whole arm or finger motion; needs image editing to hide the human | Encoder joint angles |
| Handheld gripper (UMI) | $73 of printed parts plus a $298 camera kit; over 3 times faster than a 3D mouse | 6.1 mm and 3.5° mean tracking error in its motion-capture test | Relative end-effector path from SLAM |
| Human video with hand tracking (EgoMimic) | 1,400 demonstrations in an hour, against 135 on the robot | Lowest; pose noise and occlusion, no gripper state | Estimated, needs retargeting |

In GELLO's study, 12 people did five tasks on a two-arm station. Average success was 92% with GELLO, 72% with VR controllers and 63% with 3D mice. Kinesthetic teaching, where a person pushes the arm by hand, gave the cleanest data in a 2025 comparison (ICRA). It is tiring and every episode must be replayed, so users rejected it for large collections.

Choose leader-follower for precise two-arm work, VR for a robot moved across many sites, handheld grippers for variety of places, and exoskeletons for multi-finger hands.

### Details that change the data

- **Record the leader, not the follower.** With position-controlled arms, contact force comes from the gap between commanded and measured joints. ALOHA uses the leader joints as actions for this reason. Training on follower positions teaches the policy to touch without pressing.
- **Teleoperation rate.** ALOHA operators took 62% longer when the loop was slowed from 50 Hz to 5 Hz.
- **Handheld data needs filtering.** UMI's SLAM needs visual texture and fails when a drawer or door fills the view. Paths must also fit the target arm's joint limits.
- **Pauses.** Operators stop to think, and a policy trained on idle steps learns to freeze. Remove steps whose next action chunk is mostly idle, as the openpi code does for DROID.

### Operator variance

People differ in skill and in strategy, and the second is harder to fix. In robomimic (CoRL 2021), a recurrent policy trained on the simulated Square task reached 66% with data from the better operators and 39% with data from the worse ones, at equal dataset size. A 2025 AgiBot World study found that differences in movement speed between experts act as a hidden mode the policy cannot explain; removing that ambiguity gave 15%, which it equated to using 2.5 times the pretraining data.

For a small dataset, agree on one strategy per task, one grasp style and a target episode duration, and vary only the scene. For large pretraining sets, variety of strategy is acceptable, and fine-tuning data should still be consistent.

### Quality control

1. Replay a few episodes per session open-loop. If the robot cannot repeat its own recording, the timestamps or action definitions are wrong.
2. Plot command against measured position. A constant delay should be corrected; a varying one means dropped messages.
3. Reject or trim episodes with idle starts, hand-over errors or unlabeled failures. Keep failures in a separate split.
4. Do not select checkpoints by validation loss. On robomimic Square the best checkpoint scored 80.7%, and the one with the lowest validation loss scored 2.7%.
5. When data is plentiful, filter it. Demo-SCORE learns from policy rollouts which demonstrations are unreliable and gained 15–35 points of success. CUPID matched state-of-the-art diffusion policies on robomimic with under a third of the data.

### DAgger and intervention data

Behavior cloning is trained on states the expert visits and tested on states the policy visits. With per-step error \(\epsilon\) and horizon \(T\), the worst-case cost grows as \(O(\epsilon T^2)\). DAgger (2011) runs the policy, asks the expert to label the visited states, retrains, and reduces this to \(O(\epsilon T)\) under its assumptions.

Labeling actions without controlling the robot is awkward for people. In HG-DAgger (ICRA 2019) the human watches, takes over when needed, and only the takeover segments are added as expert data. BC-Z shows the value: with the same number of episodes, replacing half of the demonstrations by HG-DAgger data raised success from 27% to 53% on one task and from 23% to 47% on eight.

Practical rules for intervention data:

- Store who was in control at every step, or the data cannot be weighted.
- Down-weight or drop the seconds before a takeover, because they contain the mistake. Sirius (RSS 2023) sets their weight to zero and raises the weight of the corrections.
- For contact-rich tasks, interventions can also seed on-robot reinforcement learning. HIL-SERL (2024) reports near-perfect success on most of its tasks after 1–2.5 hours of training.

A sensible schedule is 50 demonstrations, a baseline policy, then two or three rounds of interventions before collecting more demonstrations.
""",
    "03_cross_embodiment_datasets": r"""
Public robot datasets differ in robot, sensors, collection rules and licence. Choosing one is mostly a question of whether its actions, cameras and terms match your use. Sizes below come from the dataset papers. Licences were checked on project or Hugging Face pages in December 2026.

### Comparison

| Dataset | Size | Robots, scenes and sensors | Licence |
|---|---|---|---|
| Open X-Embodiment (2023) | Over 1 million trajectories pooled from 60 datasets | 22 embodiments, 34 labs; mostly RGB, camera setups differ | CC BY 4.0 for the release; check each component |
| DROID (2024) | 76,000 trajectories, 350 hours | One Franka design at 13 institutions, 564 scenes; three stereo cameras | CC BY 4.0 |
| BridgeData V2 (2023) | 60,096 trajectories, of which 9,731 scripted | WidowX 250, 24 toy-kitchen and tabletop scenes; RGB, some depth, 5 Hz | CC BY 4.0 |
| RH20T (2023) | About 110,000 sequences, each with a human video | 4 arm types in 7 configurations; RGB-D, force-torque, audio | Split: CC BY-SA 4.0 part and non-commercial part |
| AgiBot World (2025) | 1,001,552 trajectories, 2,976 hours | Over 100 units of one dual-arm mobile robot, 106 scenes; some dexterous hands and tactile | CC BY-NC-SA 4.0 (paper) |
| Galaxea Open-World (2025) | 100,000 trajectories, 500 hours | One mobile dual-arm robot, 50 scenes at 11 sites; subtask labels | CC BY-NC-SA 4.0 |
| RoboMIND (2024) | 107,000 trajectories, 305 hours, plus 5,000 labeled failures | Franka, UR5e, AgileX dual-arm, Tien Kung humanoid; part simulated | Apache 2.0 |
| RoboCOIN (2025) | Over 180,000 demonstrations, 421 tasks | 15 dual-arm platforms, 16 environments | Apache 2.0 |

RoboMIND 2.0 (December 2025) extends the series to 310,000 dual-arm trajectories on six embodiments, with 12,000 tactile episodes.

For commercial work the non-commercial terms on AgiBot World, Galaxea and part of RH20T are the first filter. A permissive label on a collection does not override the terms of a component dataset.

### What to use for what

- **Language-conditioned tabletop policies on a low-cost arm:** BridgeData V2. It is small, consistent and well understood.
- **Scene diversity with one robot:** DROID, after filtering.
- **Two-arm and mobile manipulation:** AgiBot World or Galaxea for research; RoboCOIN or RoboMIND where the licence matters.
- **Contact and force:** RH20T.
- **Cross-robot pretraining:** a weighted subset of Open X-Embodiment. Octo used 25 of the datasets and RT-X used 12.

### Two storage formats

RLDS stores each episode as a sequence of steps in TensorFlow records. Open X-Embodiment and the main DROID release use it. It streams well at scale and ties you to `tf.data`. In the last step of an episode, action and reward are invalid by definition, and careless loaders train on them.

LeRobotDataset v3 stores low-dimensional signals in Parquet and cameras in MP4, with many episodes per file and an index in metadata. It is native to PyTorch, can stream from the Hugging Face Hub, and is easier for small teams. Its images are video-compressed, which is fine for policies and poor for photometric or depth work.

Conversion between the two is where errors enter. Check the frame count, the frame rate, the offset between action and observation, and the episode boundaries on at least ten episodes by eye.

### Known problems

- **The same numbers mean different actions.** In Open X-Embodiment the seven action values can be absolute, relative or velocity, and the end-effector frames are not aligned across datasets.
- **Gripper polarity flips.** Octo maps every dataset to 1 for open and 0 for closed. The openpi code for π0 uses 0 for open and 1 for closed. A wrong sign gives a policy that approaches correctly and never grasps.
- **No-op actions.** The original BridgeData V2 recorded an all-zero action at the first step of every demonstration, and OpenVLA trained on it froze at test time until those steps were removed. DROID contains many idle steps, and the openpi authors report that filtering them improves policies significantly.
- **Camera extrinsics.** DROID's authors released improved calibration for 36,000 episodes in April 2025. Treat the original extrinsics of the remaining episodes as approximate before using them for 3D policies.
- **Language labels.** BridgeData V2 instructions were written afterwards by crowd workers. DROID received a larger annotation release in December 2024, with three instructions for 95% of successful episodes. An older copy will lack it.
- **Size is a weak predictor of value.** OpenVLA gave DROID a 10% weight and removed it for the last third of training because the model was not fitting it. In Re-Mix, learned weights beat uniform ones by 38%.

### Before merging a dataset

1. Convert actions to one definition and one gripper sign, and write both down in the metadata.
2. Compute normalization statistics per dataset, after conversion.
3. Overlay projected end-effector positions on images for a sample of episodes. This exposes frame and calibration errors in minutes.
4. Remove idle steps and duplicates.
5. Train with and without the new dataset, and evaluate on the target robot only.

The effect of adding other robots is discussed in [Embodiment Scaling Questions](../06_vla_and_embodied_foundation_models/10_embodiment_scaling_questions.md).
""",
    "04_simulation_platforms": r"""
A robotics simulator combines three parts: a physics engine that computes motion and contact, a renderer that produces sensor data, and task code with assets. Choose by the part your project stresses most.

### How engines treat contact

Rigid contact has three textbook conditions. Bodies do not penetrate, contact force only pushes, and force is zero when bodies separate (the Signorini condition):
\[
0\le \phi \;\perp\; \lambda_n \ge 0 .
\]
Friction stays inside a cone, \(\|\lambda_t\|\le\mu\lambda_n\), and opposes sliding. Solving all three exactly is a nonlinear complementarity problem that is hard and sometimes has no unique solution, so every engine relaxes something.

- **Iterative hard contact** (PhysX, Bullet, ODE, DART). A projected Gauss-Seidel solver sweeps over contacts. It is fast, and can be stopped early at the price of residual error, which shows as jitter in stacks and slip in grasps.
- **Convex soft contact** (MuJoCo). Dropping strict complementarity makes the problem convex, with a unique solution and a well-defined inverse. Contacts become slightly compliant, and stiffness settings must be tuned to avoid visible penetration or creeping.
- **Compliant patches** (Drake hydroelastic). Force is a pressure distribution over a contact area, which gives stable grasps and realistic torsional friction at higher cost.

A 2023 comparison of these models concluded that no current approach is fully satisfactory: each gives up accuracy, robustness or speed.

### Platforms compared

| Platform and engine | Contact | GPU parallelism and rendering | Best for |
|---|---|---|---|
| MuJoCo, with MJX and MuJoCo Warp | Convex soft contact; cloth and soft bodies | Thousands of worlds on GPU; basic OpenGL, batch renderer in Playground | Control research, fast locomotion training, readable models |
| Isaac Lab on Isaac Sim (PhysX) | Hard contact, signed-distance collision for tight fits, FEM soft bodies | GPU physics, tiled ray-traced cameras | Large-scale RL with vision, assembly, humanoids |
| ManiSkill3 (SAPIEN, PhysX) | Hard contact | GPU physics and rendering, a different scene in each environment, 2–3 times less GPU memory than peers in its own tests | Visual manipulation RL, SimplerEnv |
| Newton (several solvers on Warp) | User picks MuJoCo Warp, VBD, MPM and others, and can couple them | GPU, partly differentiable | Mixed rigid, cloth and granular scenes |
| Genesis World | Rigid, FEM, MPM, particle and incremental-potential contact | GPU, several vendors; own renderer | Multi-material scenes |
| Drake | Point or hydroelastic contact | CPU; basic cameras | Planning, trajectory optimization, contact analysis |
| robosuite, RoboCasa, LIBERO (MuJoCo) | As MuJoCo | CPU instances, simple rendering | Imitation-learning benchmarks |
| OmniGibson for BEHAVIOR-1K (PhysX 5) | Rigid, cloth, fluids, object states such as cooked | About 60 frames per second for a house scene | Long household tasks |
| Habitat 3.0 (Bullet) | Mostly kinematic or simple rigid contact | About 1,190 frames per second with 16 environments on one GPU | Navigation, social navigation |

### Reading speed claims

Frames per second depends on contact count, substeps, scene reset, sensors and the number of parallel worlds. A Franka arm with nothing to touch is not a manipulation benchmark. The best-known example is the first Genesis release in December 2024, which advertised 43 million frames per second on a Franka scene. The author of ManiSkill3 reported that the figure fell to about 0.29 million after correcting the settings, and that Genesis was 3–10 times slower than his own simulator on cube picking. He is a competitor, his code is public, and the Genesis code has since been substantially developed, so rerun a benchmark on your own scene.

Ask for the time step, solver iterations, contacts per world and whether images were rendered. Rendering usually dominates in vision-based training.

### Choosing

1. **Legged or whole-body control from proprioception:** Isaac Lab or MuJoCo Playground. Both train in minutes to hours on one GPU.
2. **Vision-based manipulation with RL:** ManiSkill3 or Isaac Lab, because rendering runs on the GPU next to the physics.
3. **Imitation learning and comparison with published results:** the simulator that the benchmark uses. Changing engine changes the numbers.
4. **Insertion and assembly:** signed-distance collision in Isaac Lab, or Drake for analysis. Convex decomposition of a socket can close the hole.
5. **Cloth, cable, granular material:** Newton or Genesis World, after checking one real recording against simulation.
6. **Evaluating a real policy:** visual match matters more than physics detail for rigid pick-and-place. SimplerEnv obtained similar rankings with two different physics engines.

### Errors specific to simulation

- A time step that is too large lets thin objects tunnel through fingers. Halve it and check that success does not change.
- Large mass ratios, such as a 10 g screw held by a 2 kg gripper, make iterative solvers slip.
- Default friction and armature values are rarely measured. Identify joint friction, damping and delay from a real chirp or sine test before tuning a policy.
- Policies trained with RL exploit solver artifacts, such as squeezing an object until it is ejected toward the goal. Watch rollouts, and replay the policy in a second engine as a cheap test.

Transfer to hardware is covered in [Sim2real and Domain Randomization](05_sim2real_and_domain_randomization.md).
""",
    "06_synthetic_data_and_video_data": r"""
Video and synthetic data are attractive because they scale without robots. The technical problem is always the same: where does the action label come from? The methods below answer it differently, and their evidence should be compared on that basis.

### Six sources of extra data

| Approach | Where the action comes from | Reported evidence | Main limit |
|---|---|---|---|
| Video-prediction pretraining (GR-1, GR-2) | None; later robot fine-tuning adds it | GR-1: unseen-scene success on CALVIN from 53.3% to 85.4% | Helps representation, still needs robot data |
| Latent actions (LAPA) | Learned code between two frames | With human video only, beat a policy pretrained on BridgeData V2 on average | Weaker than real actions for fine grasping |
| Inverse dynamics labels (VPT, DreamGen) | Model trained on a small labeled set | VPT: 1,962 labeled hours labeled 70,000 hours of Minecraft video | Labels degrade outside the labeled domain |
| Tracked hands (EgoMimic, Phantom) | Hand pose retargeted to the gripper | EgoMimic: 34–228% better scores; Phantom: up to 92% success with no robot data | Tracking noise, grasps the robot cannot do |
| Generated robot video (DreamGen) | Inverse dynamics or latent model on the generated clip | New verbs from about 0% to 43.2%, and 28.5% in new rooms | Heavy compute, physical errors in clips |
| Synthesized demonstrations (MimicGen) | Replay of human segments moved to new object poses | About 200 demonstrations became over 50,000 in simulation | Needs object poses and a simulator |

### Inverse dynamics and latent actions

An inverse dynamics model is supervised: \(\hat a_t=f(o_t,o_{t+k})\). Because it sees the future frame, it needs far fewer labels than a policy. In VPT, 100 hours of labels were nearly enough.

A latent action model has no labels. An encoder compresses the change between frames into a code and a decoder must rebuild the next frame from it:
\[
z_t=q(o_t,o_{t+k}),\qquad \hat o_{t+k}=g(o_t,z_t).
\]
[Genie](https://arxiv.org/abs/2402.15391) (2024) used only 8 codes to learn controllable game worlds from 30,000 hours of video. LAPA pretrains a vision-language model to predict such codes, then replaces the output layer and fine-tunes on real actions.

The weakness is identifiability. The code stores whatever explains the pixel change, including a moving camera, a second person or a shadow. A NeurIPS 2025 analysis shows that a linear latent action model reduces to principal component analysis of the frame changes, so it recovers the action only when the action causes the largest change. In a study with distracting backgrounds (ICML 2025), adding true actions for only 2.5% of the data improved downstream performance 4.2 times on average. The practical rule is to supervise the latent with whatever robot actions you have.

### Human video as robot data

Two gaps must be closed. The *action gap* is handled by estimating hand pose, mapping thumb and index finger to a gripper, and expressing motion relative to the camera or to the current pose. The *appearance gap* is handled by masking the arm, or by painting it out and rendering a robot in its place, as Phantom does. EgoMimic co-trains one policy on both kinds of data with a shared encoder. Two hours of robot data plus one hour of hand data scored 128 points, against 74 for a policy trained on three hours of robot data alone.

Human video helps most with where to go and in which order. Fast regrasping, tool force and finger gaiting transfer poorly to a two-finger gripper.

### Generated video

DreamGen fine-tunes a video model on the target robot, prompts it with a first frame and an instruction, labels the result, and trains the policy on it. A humanoid whose real data contained only pick-and-place then performed 22 new behaviors with the success rates in the table. The cost is considerable: 240,000 samples for one simulated benchmark took 54 hours on 1,500 GPUs.

Filter generated clips before use. Reject those in which objects appear, vanish or change size, and those whose inferred actions exceed joint speed limits.

### Augmentation and simulated demonstrations

- **Image augmentation.** [GenAug](https://arxiv.org/abs/2302.06671) repaints backgrounds and objects while keeping the actions. Success rose from 38% to 80% in unseen environments, and from 8% to 54% with unseen objects to place on. It cannot create a new motion.
- **Demonstration synthesis.** In MimicGen, 200 synthetic demonstrations made from 10 human ones trained policies about as good as 200 human ones. Going from 1,000 to 5,000 gave diminishing returns. [DexMimicGen](https://arxiv.org/abs/2410.24185) extends this to two-arm, multi-finger tasks.
- **Co-training with simulation.** An average gain of 38% on real tasks [has been reported](https://arxiv.org/abs/2503.24361). On one task, success fell from 95% to 60% when the simulated share was pushed from 99% towards 99.9%, so keep real data in every batch.

### What to do

1. Exhaust cheap steps first: color jitter, random crops, background repainting, and MimicGen if you have a simulator.
2. If you need new places and objects, use handheld grippers before raw human video. Their action labels are measured.
3. Use human video when a task has many object variants and a two-finger grasp is adequate.
4. Use latent actions to exploit large unlabeled robot or human video for pretraining, with supervision from your labeled share.
5. Report the gain against a baseline with the same real data *and* the same number of training steps, so that longer training is not mistaken for better data.
""",
    "07_self_supervised_robot_perception": r"""
Robot datasets are small compared with web image collections, so policies usually start from a visual encoder trained elsewhere. The question for this note is which pretraining objective gives features that help control, and how to use them.

### What each objective keeps

- **Time-contrastive learning** pulls nearby video frames together and pushes distant ones apart. It encodes task progress.
- **Masked autoencoding** (MAE) hides about 75% of image patches and reconstructs them. It keeps fine spatial detail and little semantic grouping.
- **Self-distillation** (DINO, DINOv2) matches a student's view of an image to a teacher's view. Object boundaries and part correspondences emerge without labels.
- **Image-text contrast** (CLIP, SigLIP) aligns images with captions. It names objects well and localizes them less precisely.
- **Value learning** (VIP) treats the distance between a frame and a goal image as a value function, so the same feature gives a reward signal.

### The main encoders and their evidence

| Encoder | Training | Result reported | Caveat |
|---|---|---|---|
| R3M (CoRL 2022) | Time contrast and language on Ego4D video, ResNet-50 | Over 20% better than training from scratch on 12 simulated tasks | Weak on navigation |
| MVP (CoRL 2022) | MAE on 4.5 million images, ViT-L | Up to 75% better than CLIP over 981 real trials | Sensitive to distractors in later tests |
| VIP (ICLR 2023) | Value objective on human video, ResNet-50 | Rewards without task-specific tuning | Weak on mobile tasks |
| VC-1 (2023) | MAE on 5.6 million images, ViT-L | Best on average over 17 tasks, by 1.2% | Not best on every benchmark |
| DINOv2 (2023) | Self-distillation on curated web images | Used in OpenVLA, DINO-WM and many policies | Features are not metric |

### No single encoder dominates

VC-1's authors built CortexBench, 17 tasks across manipulation, locomotion and navigation, to find a universal encoder. They did not find one. Frozen R3M led on dexterous Adroit tasks (73.3%) and on MetaWorld (96.0%) and scored 30.6% on image-goal navigation, where the larger MVP reached 68.1%. More pretraining data helped on average and not on every task.

Later studies removed more assumptions:

- Dasari et al. (CoRL 2023) found that MAE on ImageNet or Kinetics competes with MAE on egocentric video. The image distribution mattered more than dataset size, and simulated benchmarks predicted real results poorly.
- [Hansen et al.](https://arxiv.org/abs/2212.05749) (ICML 2023) showed that a small network trained from scratch with strong augmentation competes with frozen encoders.
- Burns et al. (CoRL 2024) tested 15 models under changes of lighting, texture and distractors. Models built for robotics were not more robust. The best predictor was how well a transformer's attention segments objects.
- For model-based reinforcement learning, [a 2024 benchmark](https://arxiv.org/abs/2411.10175) found no gain in sample efficiency or generalization over learning from scratch.

### Freeze or fine-tune?

The answer depends on the amount of data, and published results conflict only until that is considered.

| Setting | Frozen | Fully fine-tuned |
|---|---|---|
| VC-1, few-demonstration imitation, Adroit | 59.3% | 15.9% |
| VC-1, large-scale RL, image-goal navigation | 70.3% | 81.6% |
| DINOv2 ViT-L, about 1,800 real demonstrations, pouring | 0.00 | 0.90 |

The last row is a normalized score from [Lin et al.](https://arxiv.org/abs/2410.18647) (ICLR 2025); LoRA adaptation reached 0.72 and a ViT-L from scratch 0.03. For small datasets VC-1's authors found a middle path: continue MAE training on images from the target task, then freeze. This raised Adroit from 59.3% to 72.0% and a real Franka setup from 70% to 85%.

### Using DINO features well

Keep the patch tokens. In DINO-WM, a world model on DINOv2 patch features solved 90% of a pushing task. The same model on the single global token solved 44%, and on R3M features 42%. Pooling discards position, which is the information a controller needs. OpenVLA concatenates DINOv2 with SigLIP features so that one supplies layout and the other names.

Two limits remain. Patches of 14 pixels blur objects a few pixels wide, so use a wrist camera or higher resolution for small parts. The features carry no metric depth, so 3D tasks need depth input or calibrated views.

### Pretraining on robot data

Several methods add what images lack. [RPT](https://arxiv.org/abs/2306.10007) (CoRL 2023) masks and predicts tokens from cameras, joint states and actions together. [MCR](https://arxiv.org/abs/2410.22325) (2024) aligns DROID images with robot state and action. [SPA](https://arxiv.org/abs/2410.08208) (2024) trains a vision transformer with neural rendering from several views and evaluates it on 268 simulated tasks. [Theia](https://arxiv.org/abs/2407.20179) (CoRL 2024) distills several vision models into one small network. They report gains over the encoders above, mostly in simulation, and independent head-to-head comparisons on real robots are scarce.

### What to use now

1. **Fine-tuning a VLA:** keep its encoder and train it with the rest at a low learning rate.
2. **A new policy with hundreds of demonstrations or more:** DINOv2 ViT-S or ViT-B, fully fine-tuned. Diffusion Policy used a tenth of the policy network's learning rate for the encoder.
3. **Under about 50 demonstrations:** a frozen encoder with spatial features, or LoRA, plus random crops and color jitter.
4. **Fast loops on small computers:** a ResNet-18 trained end to end. The original Diffusion Policy used this without pretraining.
5. Test the choice under changed lighting and with distractors. In-domain success hides most of the difference between encoders.
""",
    "08_evaluation_and_benchmarks": r"""
Robot evaluation is a measurement problem with few samples and binary outcomes. This section gives the arithmetic, what simulation can replace, and a protocol.

### Metrics

- **Success rate** needs a written predicate and a time limit. It hides near misses.
- **Staged or partial score** gives credit per completed subgoal. It separates "never reached the cup" from "dropped it at the end".
- **Throughput**, successes per hour including failures and resets, is what a deployment buys.
- **Mean time between interventions** suits continuous operation better than per-episode success.
- **Pairwise preference** gives a ranking through a Bradley-Terry or Elo model, even when evaluators choose their own tasks. It does not say how good the best policy is.

### How many trials?

Suppose a policy succeeds in 16 of 20 trials. The Wilson interval for \(k\) successes in \(n\) trials, with \(\hat p=k/n\) and \(z=1.96\), is
\[
\frac{\hat p+\frac{z^2}{2n}\pm z\sqrt{\frac{\hat p(1-\hat p)}{n}+\frac{z^2}{4n^2}}}{1+\frac{z^2}{n}} .
\]
For \(\hat p=0.8\) and \(n=20\) the center is 0.752 and the half-width 0.167, so the interval runs from 58% to 92%. "80% success" from 20 trials is compatible with a policy that fails two times in five.

| Trials at 80% observed | 95% interval |
|---|---|
| 10 | 49% to 94% |
| 20 | 58% to 92% |
| 50 | 67% to 89% |
| 100 | 71% to 87% |

Comparing two policies needs more. With 5% significance and 80% power, the trials required *per policy* are about 39 to separate 50% from 80%, 62 for 70% against 90%, 200 for 80% against 90%, and 290 for 70% against 80%. A result of 18/20 against 14/20 has a two-sided Fisher \(p\) of 0.24.

High reliability is the most expensive to show. If no failure occurs in \(n\) trials, the 95% lower bound on success is \(0.05^{1/n}\). Claiming 99% takes 298 consecutive successes.

Two habits save trials. Alternate the policies on the same photographed initial states, which removes shared variation. If you want to stop early, use a sequential test: adding trials until the result looks significant inflates false positives. STEP (2025) corrects for this with up to 32% fewer trials than earlier sequential tests.

### Can simulation replace real trials?

It can rank policies in narrow settings. SimplerEnv (CoRL 2024) rebuilt Google Robot and WidowX scenes, matched the controller by system identification, and pasted real backgrounds behind simulated objects. Two metrics describe the agreement:

- Pearson \(r\) between simulated and real success, which was 0.92 on average on the Google Robot tasks;
- mean maximum rank violation, the real performance lost through wrong ordering, which was 0.056 (0 is perfect).

Validation loss on the same six policies had \(r=0.31\), a poor basis for model selection. PolaRiS (December 2025) builds scenes from a short video scan by Gaussian splatting and co-trains policies on a little simulated data. It reports an average \(r=0.9\) with real tests and 0.98 with RoboArena scores.

Three cautions apply. Each correlation rests on a handful of policies. A wide spread of policy quality makes \(r\) large even if close competitors are misordered. The tasks are mostly rigid pick, place and drawer tasks. Use simulation to discard weak checkpoints and hardware to compare the last two or three.

### Benchmarks

| Benchmark | Content | Protocol | Watch for |
|---|---|---|---|
| LIBERO (2023) | 130 tasks, 50 demonstrations each | Success on training tasks, new initial states | Saturated and easy to memorize |
| CALVIN (2021) | 34 tasks in 4 related scenes | 1,000 chains of 5 instructions, average length completed | Train on ABC, test on D is the harder split |
| RLBench (2019) | 100 tasks with motion-planner demonstrations | Success, often on a task subset | Scripted data favors keyframe methods |
| RoboCasa (2024) | 100 kitchen tasks in 120 scenes | Success on atomic and composite tasks | Generated data quality |
| SimplerEnv (2024) | Digital copies of Bridge and Google Robot scenes | Success, compared with real results | Zero-shot policies only; rigid objects |
| LIBERO-Plus (2025) | 10,030 perturbed LIBERO tasks | Success for each of 7 perturbation types | Shares LIBERO's assets and motions |
| RoboArena (2025) | User-chosen tasks on DROID robots | Pairwise comparison; 612 in the paper | Franka with DROID cameras only |

### Memorization

LIBERO tests on its training tasks with tiny changes of object position, so replaying a trajectory can score well. LIBERO-PRO (October 2025) tested this directly. Models above 90% on the standard protocol fell to 0% in its generalized setting, which changes objects, initial states, instructions and environments, and they kept grasping after the target had been replaced. A high LIBERO score alone therefore shows little beyond working training code. Report LIBERO-Plus or LIBERO-PRO next to it. The separate perturbation results are listed in [Levels of Generalization](../06_vla_and_embodied_foundation_models/08_levels_of_generalization.md).

### A protocol that holds up

1. Fix the tasks, success predicate, time limit, initial states and number of trials before training ends.
2. Use simulation or an automated cell to select one checkpoint per method. AutoEval (2025) cut human supervision time by over 99% on its Bridge cells.
3. Run at least 50 real trials per policy for a headline claim, spread over at least five scenes or object sets, alternating policies and hiding which one is running.
4. Include one strong baseline that you fine-tuned on the same data, and one trivial control such as replaying a demonstration.
5. Test language with a counterfactual instruction, and one visual shift such as a moved camera.
6. Publish the trial table and all videos, including the failures.
""",
}

READING = {
    "00_overview": [
        ("GR00T N1: An Open Foundation Model for Generalist Humanoid Robots, arXiv 2025", "https://arxiv.org/abs/2503.14734"),
        ("Sim-and-Real Co-Training: A Simple Recipe for Vision-Based Robotic Manipulation, RSS 2025", "https://arxiv.org/abs/2503.24361"),
        ("Re-Mix: Optimizing Data Mixtures for Large Scale Imitation Learning, CoRL 2024", "https://arxiv.org/abs/2408.14037"),
        ("Data Scaling Laws in Imitation Learning for Robotic Manipulation, ICLR 2025", "https://arxiv.org/abs/2410.18647"),
        ("π0.5: a Vision-Language-Action Model with Open-World Generalization, arXiv 2025", "https://arxiv.org/abs/2504.16054"),
    ],
    "02_teleoperation_and_demonstrations": [
        ("Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware (ALOHA), RSS 2023", "https://arxiv.org/abs/2304.13705"),
        ("GELLO: A General, Low-Cost, and Intuitive Teleoperation Framework for Robot Manipulators, IROS 2024", "https://arxiv.org/abs/2309.13037"),
        ("Universal Manipulation Interface, RSS 2024", "https://arxiv.org/abs/2402.10329"),
        ("What Matters in Learning from Offline Human Demonstrations for Robot Manipulation (robomimic), CoRL 2021", "https://arxiv.org/abs/2108.03298"),
        ("A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning (DAgger), AISTATS 2011", "https://arxiv.org/abs/1011.0686"),
        ("HG-DAgger: Interactive Imitation Learning with Human Experts, ICRA 2019", "https://arxiv.org/abs/1810.02890"),
        ("Robot Learning on the Job (Sirius), RSS 2023", "https://arxiv.org/abs/2211.08416"),
        ("How to Train Your Robots? The Impact of Demonstration Modality on Imitation Learning, ICRA 2025", "https://arxiv.org/abs/2503.07017"),
    ],
    "03_cross_embodiment_datasets": [
        ("Open X-Embodiment: Robotic Learning Datasets and RT-X Models, ICRA 2024", "https://arxiv.org/abs/2310.08864"),
        ("DROID: A Large-Scale In-The-Wild Robot Manipulation Dataset, RSS 2024", "https://arxiv.org/abs/2403.12945"),
        ("DROID project page with calibration and annotation updates", "https://droid-dataset.github.io/"),
        ("BridgeData V2: A Dataset for Robot Learning at Scale, CoRL 2023", "https://arxiv.org/abs/2308.12952"),
        ("AgiBot World Colosseo, arXiv 2025", "https://arxiv.org/abs/2503.06669"),
        ("RoboMIND: Benchmark on Multi-embodiment Intelligence Normative Data, RSS 2025", "https://arxiv.org/abs/2412.13877"),
        ("LeRobotDataset v3.0 documentation", "https://huggingface.co/docs/lerobot/lerobot-dataset-v3"),
        ("RLDS format specification", "https://github.com/google-research/rlds"),
    ],
    "04_simulation_platforms": [
        ("Contact Models in Robotics: a Comparative Analysis, arXiv 2023", "https://arxiv.org/abs/2304.06372"),
        ("MuJoCo documentation: Computation", "https://mujoco.readthedocs.io/en/stable/computation/index.html"),
        ("Isaac Lab: A GPU-Accelerated Simulation Framework for Multi-Modal Robot Learning, arXiv 2025", "https://arxiv.org/abs/2511.04831"),
        ("ManiSkill3: GPU Parallelized Robotics Simulation and Rendering for Generalizable Embodied AI, RSS 2025", "https://arxiv.org/abs/2410.00425"),
        ("MuJoCo Playground, arXiv 2025", "https://arxiv.org/abs/2502.08844"),
        ("Newton physics engine", "https://github.com/newton-physics/newton"),
        ("Drake: Hydroelastic Contact User Guide", "https://drake.mit.edu/doxygen_cxx/group__hydroelastic__user__guide.html"),
        ("Analysis of the first Genesis speed claims, December 2024", "https://stoneztao.substack.com/p/the-new-hyped-genesis-simulator-is"),
    ],
    "06_synthetic_data_and_video_data": [
        ("Latent Action Pretraining from Videos (LAPA), ICLR 2025", "https://arxiv.org/abs/2410.11758"),
        ("Latent Action Learning Requires Supervision in the Presence of Distractors, ICML 2025", "https://arxiv.org/abs/2502.00379"),
        ("What Do Latent Action Models Actually Learn?, NeurIPS 2025", "https://arxiv.org/abs/2506.15691"),
        ("Video PreTraining (VPT), arXiv 2022", "https://arxiv.org/abs/2206.11795"),
        ("DreamGen: Unlocking Generalization in Robot Learning through Video World Models, arXiv 2025", "https://arxiv.org/abs/2505.12705"),
        ("EgoMimic: Scaling Imitation Learning via Egocentric Video, ICRA 2025", "https://arxiv.org/abs/2410.24221"),
        ("Phantom: Training Robots Without Robots Using Only Human Videos, CoRL 2025", "https://arxiv.org/abs/2503.00779"),
        ("MimicGen: A Data Generation System for Scalable Robot Learning using Human Demonstrations, CoRL 2023", "https://arxiv.org/abs/2310.17596"),
    ],
    "07_self_supervised_robot_perception": [
        ("Where are we in the search for an Artificial Visual Cortex for Embodied Intelligence? (VC-1), NeurIPS 2023", "https://arxiv.org/abs/2303.18240"),
        ("R3M: A Universal Visual Representation for Robot Manipulation, CoRL 2022", "https://arxiv.org/abs/2203.12601"),
        ("Real-World Robot Learning with Masked Visual Pre-training (MVP), CoRL 2022", "https://arxiv.org/abs/2210.03109"),
        ("VIP: Towards Universal Visual Reward and Representation via Value-Implicit Pre-Training, ICLR 2023", "https://arxiv.org/abs/2210.00030"),
        ("An Unbiased Look at Datasets for Visuo-Motor Pre-Training, CoRL 2023", "https://arxiv.org/abs/2310.09289"),
        ("What Makes Pre-Trained Visual Representations Successful for Robust Manipulation?, CoRL 2024", "https://arxiv.org/abs/2312.12444"),
        ("DINOv2: Learning Robust Visual Features without Supervision, TMLR 2024", "https://arxiv.org/abs/2304.07193"),
        ("DINO-WM: World Models on Pre-trained Visual Features enable Zero-shot Planning, arXiv 2024", "https://arxiv.org/abs/2411.04983"),
    ],
    "08_evaluation_and_benchmarks": [
        ("Robot Learning as an Empirical Science: Best Practices for Policy Evaluation, arXiv 2024", "https://arxiv.org/abs/2409.09491"),
        ("Is Your Imitation Learning Policy Better than Mine? Policy Comparison with Near-Optimal Stopping (STEP), arXiv 2025", "https://arxiv.org/abs/2503.10966"),
        ("Evaluating Real-World Robot Manipulation Policies in Simulation (SimplerEnv), CoRL 2024", "https://arxiv.org/abs/2405.05941"),
        ("PolaRiS: Scalable Real-to-Sim Evaluations for Generalist Robot Policies, arXiv 2025", "https://arxiv.org/abs/2512.16881"),
        ("RoboArena: Distributed Real-World Evaluation of Generalist Robot Policies, CoRL 2025", "https://arxiv.org/abs/2506.18123"),
        ("LIBERO-PRO: Towards Robust and Fair Evaluation of Vision-Language-Action Models Beyond Memorization, arXiv 2025", "https://arxiv.org/abs/2510.03827"),
        ("LIBERO: Benchmarking Knowledge Transfer for Lifelong Robot Learning, NeurIPS 2023", "https://arxiv.org/abs/2306.03310"),
        ("AutoEval: Autonomous Evaluation of Generalist Robot Manipulation Policies in the Real World, arXiv 2025", "https://arxiv.org/abs/2503.24278"),
    ],
}
