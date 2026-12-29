# Simulation Platforms

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Robot learning is constrained less by raw model capacity than by expensive action-labeled trajectories, inconsistent embodiments, sparse failures, and weak evaluation. Simulation Platforms must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Cross Embodiment Datasets](03_cross_embodiment_datasets.md), [Sim2real and Domain Randomization](05_sim2real_and_domain_randomization.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot data couples observations to actions, timing, embodiment, controller settings, and outcomes. Teleoperation yields grounded demonstrations but embeds operator strategy and hardware quirks. Simulation offers scale and privileged labels, yet visual, contact, dynamics, and behavior-policy gaps compound. Passive video supplies semantic and physical priors without executable actions. Effective training mixtures use web data for semantics, robot data for control, simulation for coverage, and autonomous rollouts for hard cases, while tracking provenance and leakage.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

A robotics simulator combines three parts: a physics engine that computes motion and contact, a renderer that produces sensor data, and task code with assets. Choose by the part your project stresses most.

### How engines treat contact

Rigid contact has three textbook conditions. Bodies do not penetrate, contact force only pushes, and force is zero when bodies separate (the Signorini condition):

```math
0\le \phi \;\perp\; \lambda_n \ge 0 .
```

Friction stays inside a cone, $`\|\lambda_t\|\le\mu\lambda_n`$, and opposes sliding. Solving all three exactly is a nonlinear complementarity problem that is hard and sometimes has no unique solution, so every engine relaxes something.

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

## Core Technical Ideas

1. **Task-conditioned sufficiency.** Representations should retain variables required by the controller while excluding nuisance variation. The sufficient state differs for collision avoidance, insertion, cloth folding, and language-conditioned search.
2. **Geometry plus semantics.** Metric structure supports reachability and collision checking; semantics identifies task-relevant entities and likely functions. Either alone is inadequate in open-world scenes.
3. **Temporal and causal grounding.** Tracking and memory distinguish persistent state from transient appearance. Action-conditioned observations reveal articulation, mass, friction, compliance, and hidden constraints.
4. **Uncertainty and abstention.** Robots need calibrated confidence, anomaly detection, and information-gathering actions. A plausible but wrong prediction is more dangerous than an explicit request for another view or human help.
5. **Closed-loop evaluation.** Dataset metrics isolate components, but deployment requires measuring task success, intervention rate, recovery, latency, and performance across hours, scenes, and hardware conditions.

Architecturally, modular pipelines expose intermediate state and allow geometric verification, while end-to-end policies optimize the final behavior and can exploit cues that annotations omit. Hybrid systems use pretrained visual-language features for semantics, explicit maps or object memories for persistence, learned action generators for local control, and classical safety or motion constraints around execution.

## Why This Matters in Robotics

Manipulation converts millimeter-scale pose, depth, or contact errors into missed grasps and collisions. Navigation compounds localization drift and stale semantic memory over long trajectories. Human-robot interaction adds uncertain intent and safety margins. Real robots also face reflective and transparent materials, self-occlusion, changing illumination, sensor dropout, actuator delay, and objects absent from training.

Consequently, a credible result should state the embodiment, sensors, control frequency, inference hardware, environment split, number of trials, reset policy, intervention policy, and failure taxonomy. Generalization claims should name the axis held out: objects, layouts, tasks, instructions, embodiments, dynamics, or time. Aggregating these axes into a single success number conceals where the system actually transfers.

## Formal Problem Formulation

Robot data are samples from a behavior policy, not an independent and
identically distributed image corpus. A trajectory
$`\tau=(o_0,a_0,\ldots,o_T)\sim p_{\mu,e,\mathcal{E}}(\tau)`$ depends on the
operator or collection policy $`\mu`$, embodiment $`e`$, and environment
$`\mathcal{E}`$. Dataset scaling changes this mixture and therefore changes both
coverage and bias. Effective sample size can be far smaller than frame count
because adjacent observations, repeated resets, and scripted demonstrations are
strongly correlated.

For **Simulation Platforms**, the paper-level specification should name the random variables,
coordinate frames, prediction horizon, and decision interface. It should also
state assumptions that are often hidden: static versus dynamic scene,
calibrated versus drifting sensors, known versus open-set objects, rigid versus
deformable interactions, and whether test-time adaptation or human correction
is allowed. These assumptions define the actual problem more precisely than the
model name.

## Experimental Design at a CVPR / Robotics Research Standard

### Hypotheses and Baselines

Begin with a falsifiable hypothesis, not “our model improves performance.” A
strong hypothesis identifies a mechanism: temporal memory should improve
performance specifically after occlusion; metric 3D state should improve
viewpoint transfer; tactile input should help after first contact; heterogeneous
pretraining should reduce target-domain sample complexity. Select baselines that
isolate that mechanism: a matched-capacity model without the component, a
classical or modular alternative, and a strong current system evaluated through
the same observation and action interface.

Match data, optimization steps, augmentations, action horizon, and deployment
frequency wherever possible. Parameter count alone is not a sufficient control
because frozen pretraining, context length, image resolution, and sampling steps
change effective compute. Report training FLOPs or accelerator-hours and
measured inference latency. When exact matching is impossible, disclose the
asymmetry and include a resource-performance curve rather than a single point.

### Splits, Leakage, and Generalization

The experimental unit should be the factor intended to generalize: object
instance, physical scene, building, operator, task template, robot, or collection
day. Randomly splitting adjacent frames leaks appearance and state. Randomly
splitting demonstrations from the same reset can leak trajectories. Language
templates can leak task identity even when object instances are new. Construct
grouped splits before training and publish the group identifiers.

Report in-distribution performance separately from each held-out axis and from
their composition. “Unseen” must say unseen in what sense. A novel object in a
known category and pose is different from an unknown category, and an unseen
instruction paraphrase is different from a new physical skill. For pretrained
models, audit likely overlap with public datasets and avoid claiming strict
zero-shot novelty when pretraining provenance is unknown.

### Statistics and Reporting

Closed-loop trials are Bernoulli or ordinal outcomes with substantial
environmental variation. Report the numerator and denominator, not only a
percentage. Include confidence intervals such as Wilson intervals for success
rates, stratify by scene or task, and use hierarchical bootstrap when trials are
nested within objects or environments. Run enough independent seeds to expose
optimization variance and enough physical trials to expose deployment variance.
Do not treat thousands of video frames from one episode as independent samples.

Average success should be accompanied by worst-group performance, time to
completion, interventions, safety violations, recovery success, and a failure
taxonomy. Pre-register success criteria for ambiguous tasks and score videos
blind to method when human judgment is required. Preserve failed runs and
timeouts in the released logs.

## Diagnostic Ablations and Failure Analysis

Ablations should remove information or capacity in a way that tests the claimed
causal story. Useful interventions include removing temporal context, shuffling
language, withholding proprioception, perturbing calibration, delaying one
modality, replacing predicted geometry with ground truth, and replacing the
planner or controller with an oracle. Oracle studies locate the bottleneck:
ground-truth pose tests the perception gap, ground-truth subgoals test the
reasoning gap, and replay under a validated controller tests the action gap.

Stress tests should vary lighting, clutter, occlusion, camera pose, distractors,
reflective or transparent materials, actuator delay, and scene rearrangement.
For each failure, record the earliest observable precursor and whether the
system's confidence changed before the physical error. A useful taxonomy
separates sensing failure, state-estimation failure, grounding failure, planning
failure, control failure, and invalid evaluation assumptions. “Policy failed”
is not an analysis.

## Reproducibility Checklist

- Publish exact train, validation, and test episode identifiers.
- Record robot model, end effector, sensors, calibration procedure, and control interface.
- State observation rate, policy rate, action horizon, executed chunk length, and latency distribution.
- Release action normalization, coordinate-frame conventions, preprocessing, and success predicates.
- Report model initialization, frozen modules, optimizer, schedule, augmentations, seeds, and compute.
- Preserve per-trial outcomes, intervention logs, reset policy, exclusions, and representative failures.
- Distinguish simulation, replay, human teleoperation, autonomous execution, and post-selected video.
- Document licenses, privacy constraints, safety limits, and any unavailable proprietary training data.

## Thesis-Level Research Questions

1. Which latent variables are necessary and sufficient for simulation platforms, and
   how can sufficiency be tested through interventions rather than probes alone?
2. Under which distribution shifts does the proposed representation fail
   gracefully, become miscalibrated, or produce confidently unsafe actions?
3. What is gained by end-to-end learning after matching data, compute, control
   rate, and privileged geometric information against a modular baseline?
4. Can active perception or contact reduce uncertainty more efficiently than
   increasing model size or demonstration count?
5. How does performance scale with independent changes in task diversity,
   environment diversity, embodiment diversity, and trajectory count?
6. Which failures are detectable early enough for abstention, replanning, or
   human assistance, and what is the cost of those safeguards?

## Recent Developments (Mid-2025 to December 2026)

Simulation consolidated around GPU-parallel physics, open standards and learned world simulators.

**Physics engines and simulators**

- **Newton:** an open GPU physics engine built on NVIDIA Warp and OpenUSD by Disney Research, Google DeepMind and NVIDIA. It was contributed to the Linux Foundation in September 2025. Newton is an umbrella layer over several solvers, MuJoCo Warp among them, and NVIDIA's Isaac Lab and Isaac Sim can use it as a physics backend.
- **NVIDIA Isaac Sim and Isaac Lab:**
  - Isaac Sim 5.0 and Isaac Lab 2.2 reached general availability at SIGGRAPH (August 2025), with the Isaac Sim extensions open-sourced.
  - Isaac Lab 3.0 entered early access in March 2026 and became generally available in October 2026, with switchable PhysX and Newton backends.
  - Isaac Sim 6.0 became generally available on June 8, 2026, with experimental support for the Newton backend. Version 6.3 followed on December 18, 2026.
- **MuJoCo Playground** (RSS 2025) combines MJX with batch rendering and reports zero-shot sim-to-real transfer from both state and pixels.
- **ManiSkill3** reports up to 30,000 FPS or more in its benchmarked manipulation environments.
- **Genesis:** its company, Genesis AI, launched in July 2025 with a $105M seed.

**Task suites**

- **RoboCasa365** (ICLR 2026) scales household manipulation to 365 tasks and 2,500 kitchens, with more than 600 hours of human demonstrations and 1,600 hours of synthetic demonstrations, plus a leaderboard.
- **AgiBot's Genie Sim 3.0** is used for sim-only training that the company reports transfers to real robots.
- **LeRobot v0.6** adds six simulation benchmarks under the `lerobot-eval` command.

**Learned simulators**

Learned simulators are now a complementary category: Veo-based policy evaluation, Ctrl-World, Cosmos and Genie. So are real-to-sim twins built from Gaussian splats; arXiv 2511.04665 reports a Pearson correlation above 0.9 between simulated and real success on three soft-body tasks, against 0.24 to 0.65 for an Isaac Lab baseline. These provide appearance realism and cheap evaluation, but contact fidelity remains the open question.

**Update: October to December 2026**

- **Isaac Lab 3.0** was announced as [available on October 29, 2026](https://forums.developer.nvidia.com/t/nvidia-isaac-lab-3-0-now-available/387354), and version 3.1 followed in December.
- **MuJoCo 4.0** (November 2026) adds [plasticity and speculative contact](https://mujoco.readthedocs.io/en/stable/changelog.html). Version 4.2 followed in December.
- **[Steel](https://www.skild.ai/blogs/steel)**, an open rigid-body solver for Newton by Skild AI and NVIDIA, reports 3.8 times the throughput of PhysX on average over 20 tasks. The figure covers simulation speed only.

**Sources:** [Newton joins the Linux Foundation](https://www.linuxfoundation.org/press/linux-foundation-announces-contribution-of-newton-by-disney-research-google-deepmind-and-nvidia-to-accelerate-open-robot-learning) · [Isaac Sim 5.0 and Isaac Lab 2.2 GA (NVIDIA)](https://developer.nvidia.com/blog/isaac-sim-and-isaac-lab-are-now-available-for-early-developer-preview/) · [Isaac Sim 6.0 release notes](https://docs.isaacsim.omniverse.nvidia.com/6.0.0/overview/release_notes.html) · [MuJoCo Playground](https://arxiv.org/abs/2502.08844) · [ManiSkill3](https://arxiv.org/abs/2410.00425) · [RoboCasa365](https://arxiv.org/abs/2603.04356) · [Genie Sim 3.0](https://arxiv.org/abs/2601.02078) · [LeRobot v0.6.0](https://huggingface.co/blog/lerobot-release-v060) · [Gaussian-splat policy evaluation](https://arxiv.org/abs/2511.04665) · [Newton 1.0](https://developer.nvidia.com/blog/newton-adds-contact-rich-manipulation-and-locomotion-capabilities-for-industrial-robotics/) · [Isaac Sim 6.3 release notes](https://docs.isaacsim.omniverse.nvidia.com/6.3.0/overview/release_notes.html) · [MuJoCo changelog](https://mujoco.readthedocs.io/en/4.2.0/changelog.html)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Domain Randomization | 2017 | sim-to-real method | Trains invariance by broad synthetic variation |
| RoboNet | 2019 | multi-robot dataset | Early large-scale heterogeneous robot video |
| DROID | 2024 | robot dataset | Collects diverse manipulation in many scenes |
| Open X-Embodiment | 2023 | data mixture | Established cross-robot co-training |
| Isaac Lab | 2024 | simulation stack | GPU-parallel robot learning workflows |
| MuJoCo | 2012 | simulator | Contact-rich dynamics and control |
| Isaac Lab | 2024 | simulator | GPU-parallel robot learning workflows |
| ManiSkill3 | 2024 | simulator | GPU-parallel simulation and rendering for contact-rich manipulation |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| DROID | in-the-wild manipulation | downstream success | Diverse scenes, tasks, and operators |
| BridgeData V2 | language-conditioned manipulation | policy success | Broad tabletop skills |
| RoboCasa | simulated household manipulation | task success | Large procedural scenes and tasks |
| RoboCasa365 | household mobile manipulation | task success | 365 tasks across 2,500 simulated kitchens |
| RoboArena | distributed real-robot evaluation | pairwise preference ranking | Crowd-sourced blind A/B comparisons of generalist policies |
| BEHAVIOR Challenge 2025 | long-horizon household tasks | partial-credit Q-score | Fifty full-length tasks expose the long-horizon gap |

Offline metrics are necessary for diagnosis but insufficient for robotics. Add closed-loop success, time-to-completion, collision or damage rate, human interventions, recovery success, calibration error, worst-group performance, and confidence calibration. Report uncertainty across trials and environments rather than selecting demonstration videos.

## Pros, Limits, and Failure Modes

| Dimension | Strength | Limitation |
|-----------|----------|------------|
| Learned representations | Transfer semantics and exploit large heterogeneous datasets | Can encode dataset shortcuts and lose metric consistency |
| Explicit geometry | Interpretable, measurable, and compatible with planning | Brittle under missing depth, dynamics, deformability, and calibration error |
| End-to-end policies | Optimize behavior and reduce hand-designed interfaces | Difficult to audit; failures couple perception, reasoning, and control |
| Modular systems | Components can be tested, replaced, and safety-checked | Interface errors and task-irrelevant objectives can cap performance |
| Simulation | Scalable labels, interventions, and rare-event generation | Appearance, contact, dynamics, and behavior gaps can compound |
| Open-vocabulary models | Recognize long-tail concepts and flexible instructions | Semantic similarity does not establish pose, reachability, or affordance |

Common failures include occlusion-induced identity switches, reference-frame confusion, stale memory after an object moves, confidently hallucinated objects, depth failure on transparent surfaces, temporal lag during contact, and policies that succeed only from narrow reset distributions. Recovery behavior is often undertrained because datasets overrepresent successful demonstrations.

## Open Problems

- Build persistent 3D/4D memory that updates after robot and human interventions without catastrophic drift.
- Calibrate semantic, geometric, and action uncertainty into a common decision-relevant quantity.
- Learn affordances and contact dynamics that transfer across object instances, materials, and embodiments.
- Evaluate long-horizon autonomy with transparent resets, interventions, failures, and confidence intervals.
- Combine web-scale priors with robot data without importing visual shortcuts or unsafe commonsense assumptions.
- Adapt online to sensor, calibration, environment, and hardware change without forgetting safety constraints.
- Develop representations for deformables, transparent objects, articulated mechanisms, and multi-agent interaction.

## Connections to Neighboring Topics

This topic sits between sensing and control. It depends on the foundations in `02_robot_perception_foundations`, gains spatial structure from `04_3d_and_spatial_understanding`, and connects semantics and contact through `05_multimodal_perception`. Its ultimate value is tested in `08_manipulation_navigation_and_control`; data and reproducibility constraints are covered in `07_data_simulation_and_training`.

## Further Reading

- [Contact Models in Robotics: a Comparative Analysis, arXiv 2023](https://arxiv.org/abs/2304.06372)
- [MuJoCo documentation: Computation](https://mujoco.readthedocs.io/en/stable/computation/index.html)
- [Isaac Lab: A GPU-Accelerated Simulation Framework for Multi-Modal Robot Learning, arXiv 2025](https://arxiv.org/abs/2511.04831)
- [ManiSkill3: GPU Parallelized Robotics Simulation and Rendering for Generalizable Embodied AI, RSS 2025](https://arxiv.org/abs/2410.00425)
- [MuJoCo Playground, arXiv 2025](https://arxiv.org/abs/2502.08844)
- [Newton physics engine](https://github.com/newton-physics/newton)
- [Drake: Hydroelastic Contact User Guide](https://drake.mit.edu/doxygen_cxx/group__hydroelastic__user__guide.html)
- [Analysis of the first Genesis speed claims, December 2024](https://stoneztao.substack.com/p/the-new-hyped-genesis-simulator-is)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
