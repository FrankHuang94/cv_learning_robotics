# Humanoid Platforms

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Embodiment determines observability, action space, control rate, data compatibility, and which visual errors become dangerous. Humanoid Platforms must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Robot Arms and Manipulators](01_robot_arms_and_manipulators.md), [Mobile Robots and Navigation Stacks](03_mobile_robots_and_navigation_stacks.md), [Knowledge Base Index](../INDEX.md)

## Overview

Hardware is part of the learning problem. Camera placement trades field of view against occlusion and calibration stability; wrist cameras provide local detail but move rapidly; head cameras support global context but suffer self-occlusion. Depth and LiDAR add geometry with material and range failure modes. Tactile and force sensing reveal contact after vision becomes least reliable. Compute budgets constrain image resolution, model size, thermal envelope, determinism, and control latency.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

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

- **Gait-induced camera motion.** With focal length $`f`$ in pixels, angular rate $`\omega`$ and exposure $`t_e`$, blur is about $`f\,\omega\,t_e`$. At 600 px, 1 rad/s and 10 ms this is 6 pixels. Heel strikes add impulses that a rolling shutter turns into image shear. Use global shutter, short exposure and an IMU rigidly mounted to the cameras.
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

Deployment feasibility is constrained by a latency budget

```math
T_{\mathrm{sense}}+T_{\mathrm{transfer}}+T_{\mathrm{infer}}+
T_{\mathrm{plan}}+T_{\mathrm{actuate}} \leq T_{\mathrm{deadline}}.
```

Average throughput does not establish this inequality. Tail latency, thermal
throttling, sensor jitter, dropped frames, and asynchronous clocks determine
whether the robot observes and reacts to the same physical event. Hardware
comparisons should normalize image resolution, precision, batch size, power
mode, controller interface, and the portion of computation performed offboard.

For **Humanoid Platforms**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for humanoid platforms, and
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

The humanoid platform landscape on December 29, 2026. Unless labelled otherwise, figures are company statements.

**United States and Europe**

- **Figure 03** (October 2025) was designed for volume manufacturing.
  - Figure said it had built more than 350 units by late April 2026. Forbes put the total at about 1,000 by October, with the number deployed unclear.
  - A 2025 pilot with the earlier Figure 02 supported production at BMW's Spartanburg plant. BMW told Forbes in October 2026 that the later Figure 03 project there had been a non-production test with two or three robots, that it had ended, and that no Figure robots were operating at the plant.
  - In December Figure showed "The Loop", in which 400 robots practise dishwasher loading with real-world reinforcement learning. It published no success rate.
- **Boston Dynamics production electric Atlas** (January 2026)
  - 56 DoF. All 2026 units went to Hyundai and Google DeepMind.
  - In a one-week sequencing pilot at Hyundai's Georgia plant, Atlas completed 98% of part sequences with about one intervention every 20 minutes, at roughly half the required speed.
  - Hyundai plans capacity for 30,000 robots per year by 2028.
- **Apptronik Apollo 2** is the main humanoid for Gemini Robotics 2 and 2.5. GXO signed a conditional letter of intent for up to 1,000 units, with first deployment in late 2027.
- **Agility Digit** works in several logistics sites and passed 80,000 operating hours. Agility listed on Nasdaq in November 2026 and expects negligible revenue for the year.
- **1X NEO** opened preorders in October 2025 ($20,000 or $499 per month). No home delivery had been announced by December 28, 2026.
- **Tesla Optimus** entered early production in Fremont in the third quarter of 2026. Tesla targets outside deliveries around the end of 2027. The V3 design had not been shown by December 28.
- **NVIDIA's Isaac GR00T Reference Humanoid** (May 2026) packages a Unitree H2 Plus, Sharpa Wave hands and Jetson Thor for research.

**China**

- **Unitree** sells the R1, G1 and H2 lines, mostly to research, education and entertainment buyers.
- **AgiBot** led Counterpoint's third-quarter 2026 count with 28.8% of shipments, ahead of Unitree with 26.1% and UBTech with 19.8%.
- **UBTech** reported 921 full-size humanoids sold in the first half of 2026 and unveiled the Walker S3 in November.
- **XPeng** showed a production IRON with 76 DoF in November 2026. It plans to train robots in its own stores in early 2027 before a wider release.

**Constraints for laboratories**

- New foreign-made mobile robots need conditional approval for US equipment authorization since July 28, 2026. Already authorized models are unaffected.
- China requires export licenses for certain legged robots, joints and related software since December 29, 2026.

**Assessment**

Annual volume moved from about 13,000 to 18,000 units in 2025, depending on the analyst, to a forecast of 50,000 to 70,000 in 2026. The published reliability evidence did not grow at the same pace. Perception hardware has converged on multi-camera RGB heads, wrist or palm cameras, depth for navigation, and increasingly tactile fingertips.

**Sources:** [Figure: The Loop](https://www.figure.ai/news/introducing-the-loop-real-world-reinforcement-learning-at-fleet-scale) · [Figure: ramping Figure 03 production](https://www.figure.ai/news/ramping-figure-03-production) · [Boston Dynamics: production Atlas](https://bostondynamics.com/blog/boston-dynamics-unveils-new-atlas-robot-to-revolutionize-industry/) · [Hyundai: AI robotics strategy at CES 2026](https://www.hyundai.com/worldwide/en/newsroom/detail/0000001100) · [Boston Dynamics: Atlas sequencing pilot results](https://bostondynamics.com/blog/actions-and-agents-for-long-horizon-work/) · [GXO and Apptronik letter of intent](https://gxo.com/news_article/gxo-apptronik-expand-humanoid-robotics-partnership/) · [Agility: 2026 expenses and Digit 5 costs](https://www.therobotreport.com/agility-robotics-expects-183m-in-expenses-in-2026-with-negligible-revenue/) · [1X NEO order page](https://www.1x.tech/order) · [Humanoids Daily: NEO delivery status](https://www.humanoidsdaily.com/news/1x-neo-update-hints-bornich-christmas-present) · [Electrek: Optimus timeline](https://electrek.co/2026/10/22/tesla-optimus-delivery-late-2027-hands-ai-problems/) · [XPeng: IRON at AI Day 2026](https://www.xpeng.com/news/01a212b0d830a1e838d68a02a2110174) · [Counterpoint: Q3 2026 humanoid shipments](https://counterpointresearch.com/en/insights/global-humanoid-robot-shipments-top-16000-units-in-q3-2026-as-service) · [Counterpoint: H1 2026 humanoid shipments](https://counterpointresearch.com/en/insights/global-humanoid-robot-shipments-soar-nearly-300-percent-yoy-in-h1-2026) · [Omdia 2025 ranking via VnExpress](https://e.vnexpress.net/news/tech/tech-news/china-s-agibot-tops-global-humanoid-robot-shipments-in-2025-5004681.html)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Franka Emika Panda | 2017 | manipulator | Common research arm with torque sensing |
| Stretch RE1 | 2020 | mobile manipulator | Accessible platform for household navigation and manipulation |
| ALOHA | 2023 | bimanual platform | Low-cost teleoperation and imitation learning |
| Figure 02 | 2024 | humanoid | High-dimensional onboard visual control platform |
| Digit | 2020 | humanoid platform | Commercial bipedal logistics embodiment |
| Apollo | 2023 | humanoid platform | General-purpose industrial humanoid |
| Unitree G1 | 2024 | humanoid platform | Low-cost humanoid widely used in research, listed from 16,000 USD at launch |
| SONIC | 2025 | whole-body controller | Scales motion tracking into a generalist humanoid controller |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| ALOHA demonstrations | bimanual manipulation | task success | Captures synchronized dual-arm behavior |
| TartanAir | visual navigation | trajectory error | Provides difficult synthetic motion and appearance |
| KITTI-360 | mobile 3D perception | mapping and detection metrics | Long-range multi-sensor urban sequences |
| HumanoidBench | whole-body control | task reward | Standardized simulated humanoid tasks |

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

- [Humanoid Locomotion and Manipulation: Current Progress and Challenges, 2025](https://arxiv.org/abs/2501.02116)
- [Perception for Humanoid Robots, Current Robotics Reports 2023](https://arxiv.org/abs/2309.15616)
- [Proprioceptive Actuator Design in the MIT Cheetah, T-RO 2017](https://doi.org/10.1109/TRO.2016.2640183)
- [Real-World Humanoid Locomotion with Reinforcement Learning, 2023](https://arxiv.org/abs/2303.03381)
- [HOVER: Versatile Neural Whole-Body Controller, ICRA 2025](https://arxiv.org/abs/2410.21229)
- [Learning Humanoid Locomotion with Perceptive Internal Model, 2024](https://arxiv.org/abs/2411.14386)
- [KILVO: Kinematic-Inertial-LiDAR-Visual Odometry for Humanoid Robots, T-MECH 2026](https://arxiv.org/abs/2608.05647)
- [Berkeley Humanoid Lite: open-source 3D-printed humanoid, RSS 2025](https://arxiv.org/abs/2504.17249)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
