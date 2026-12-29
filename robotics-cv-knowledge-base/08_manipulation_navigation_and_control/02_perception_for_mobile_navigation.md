# Perception for Mobile Navigation

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Perception becomes useful only when it closes the loop: selecting goals, constraining plans, detecting contact and progress, and triggering recovery. Perception for Mobile Navigation must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Perception for Manipulation](01_perception_for_manipulation.md), [Bimanual and Dexterous Tasks](03_bimanual_and_dexterous_tasks.md), [Knowledge Base Index](../INDEX.md)

## Overview

Manipulation emphasizes pose, affordance, contact, and object-state change; navigation emphasizes localization, free space, semantics, and persistent memory. Long-horizon behavior needs both fast reactive feedback and slower task-level reasoning. Open-loop action chunks improve throughput but accumulate model error; fully reactive control can be myopic and computationally expensive. Practical systems mix learned visuomotor policies, geometric constraints, skill libraries, and explicit monitors.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

Metric maps answer where free space exists, topological maps encode connectivity, and semantic maps support task queries. Open-vocabulary maps attach language-aligned features to 3D locations, but similarity does not imply navigability or current object presence. Long-term robots need change detection, forgetting policies, provenance, and separate episodic from semantic memory.

## Topic Notes

### Localization: two frames for two needs

Navigation stacks keep two estimates. The odometry frame is smooth but drifts; the map frame is corrected by matching against a map or by loop closure, so it can jump. Controllers follow paths in the odometry frame, and goals are stored in the map frame. Drift of 1% of distance is harmless over 5 m and amounts to 1 m after 100 m, so long routes need a map or loop closure.

[ORB-SLAM3](https://arxiv.org/abs/2007.11898) reports 3.5 cm average error for stereo-inertial SLAM on the EuRoC drone sequences and 9 mm on hand-held sequences in one room. Expect worse in blank corridors, in crowds and under changing light.

### Costmaps and moving obstacles

A costmap is a grid that adds an obstacle layer from live sensors to a static map, then inflates obstacles by a safety margin. The [Nav2 defaults](https://raw.githubusercontent.com/ros-navigation/navigation2/main/nav2_bringup/params/nav2_params.yaml) (read in December 2026) use 5 cm cells, a 3 m by 3 m local window at 5 Hz, a 0.7 m inflation radius, and a 20 Hz sampling controller that scores 2,000 trajectories of 2.8 s each. The default speed limit is 0.5 m/s.

Stopping distance shows when these values must change:

```math
d_{\text{stop}} = v\,t_r + \frac{v^2}{2a}
```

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

```math
\text{SPL} = \frac{1}{N}\sum_{i=1}^{N} S_i\,\frac{\ell_i}{\max(p_i,\ell_i)}
```

where $`S_i`$ is success, $`\ell_i`$ the shortest path and $`p_i`$ the path taken. An agent that always succeeds with paths twice too long scores 0.5. SPL ignores turning and time, and has [high variance over episodes](https://arxiv.org/abs/2006.13171). Vision-and-language navigation adds navigation error in metres and nDTW, which measures fidelity to the described route.

### What transfers from simulation

- [Gervet et al.](https://arxiv.org/abs/2212.00922) tested ObjectNav in six unseen homes. A modular system rose from 81% in simulation to 90%, while an end-to-end policy fell from 77% to 23%. Most remaining modular errors came from depth sensing.
- [Kadian et al.](https://arxiv.org/abs/1912.06321) ran nine models in a room and in its simulated copy. Success in the two correlated at only 0.18, because agents exploited sliding along walls. Tuning the simulator raised this to 0.844.

It is contested whether end-to-end navigation is inherently fragile. Later RGB policies such as [SPOC](https://arxiv.org/abs/2312.02976) and NaVILA do transfer, using far more diverse data and pretrained encoders.

**Default choice:** lidar or stereo localization, a costmap with a sampling controller, and a semantic layer that only proposes goals.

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

Closed-loop performance follows the coupled dynamics
$`x_{t+1}=F(x_t,a_t,w_t)`$, $`o_t=G(x_t,v_t)`$, and
$`a_t=\pi_\theta(o_{0:t},g)`$. Perception, planning, and control cannot be
evaluated as independent blocks when their errors change the next observation.
For action chunks, the executed command is often
$`a_{t:t+h-1}`$ with $`h\leq H`$; choosing $`h`$ trades inference cost against
feedback and should be treated as an experimental variable.

For **Perception for Mobile Navigation**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for perception for mobile navigation, and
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

- **Navigation foundation models**
  - [NaVILA](https://arxiv.org/abs/2412.04453) and [Uni-NaVid](https://arxiv.org/abs/2412.06224) (both RSS 2025) apply VLAs to legged robots and to several navigation tasks at once.
  - [NavFoM](https://arxiv.org/abs/2509.12129) (ICLR 2026) trains one model on 8 million samples from quadrupeds, drones, wheeled robots and cars.
  - [DualVLN](https://arxiv.org/abs/2512.08186) (ICLR 2026) pairs a slow waypoint planner with a fast diffusion policy.
  - [Alpamayo 2 Edge for Robotics](https://huggingface.co/nvidia/Alpamayo2-Edge-Robotics) (NVIDIA, December 2026) reports 73.1% success on R2R-CE in simulation with 2.6B parameters.
- **An independent field test.** [A study of five navigation models](https://arxiv.org/abs/2603.25937) on two robots in five environments found frequent collisions, confusion between similar places, and failures under blur and sun glare.
- **New benchmarks.** [SidewalkBench](https://arxiv.org/abs/2606.16953) (CoRL 2026) tests nine models in simulated outdoor scenes and names pedestrians and long routes as the main bottlenecks. [NavVerse](https://arxiv.org/abs/2607.19695) runs 10,000 episodes from indoors to outdoors.

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| MoveIt | 2012 | planning framework | Connects perception to collision-aware manipulation |
| SayCan | 2022 | language planning | Grounds language plans with skill affordances |
| Diffusion Policy | 2023 | visuomotor policy | Models multimodal action sequences |
| Mobile ALOHA | 2024 | mobile manipulation | Demonstrates whole-body imitation learning |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| CALVIN | long-horizon manipulation | completed instruction chains | Stresses memory and sequencing |
| Habitat | embodied navigation | SPL, success | Scalable navigation evaluation |
| ManiSkill | simulated manipulation | task success | Standardized contact-rich tasks |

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

- [The Marathon 2: A Navigation System (Nav2), IROS 2020](https://arxiv.org/abs/2003.00368)
- [ViNT: A Foundation Model for Visual Navigation, CoRL 2023](https://arxiv.org/abs/2306.14846)
- [NoMaD: Goal Masked Diffusion Policies for Navigation and Exploration, 2023](https://arxiv.org/abs/2310.07896)
- [NaVILA: Legged Robot Vision-Language-Action Model for Navigation, 2024](https://arxiv.org/abs/2412.04453)
- [Elevation Mapping for Locomotion and Navigation using GPU, 2022](https://arxiv.org/abs/2204.12876)
- [Legged Locomotion in Challenging Terrains using Egocentric Vision, CoRL 2022](https://arxiv.org/abs/2211.07638)
- [Navigating to Objects in the Real World, 2022](https://arxiv.org/abs/2212.00922)
- [ObjectNav Revisited: On Evaluation of Embodied Agents Navigating to Objects, 2020](https://arxiv.org/abs/2006.13171)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
