# Open Source Ecosystem

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** A research database is useful only if it distinguishes landmark evidence, reproducible resources, institutional incentives, and benchmark blind spots.  
> **Related Sections:** [Major Labs and Companies](02_major_labs_and_companies.md), [Conference Map](04_conference_map.md), [Knowledge Base Index](../INDEX.md)

## Overview

Resources should be selected by the decision they enable. Dataset size alone hides environment diversity, operator diversity, failure coverage, action semantics, embodiment, sensor calibration, and licensing. Papers should be read with protocols and negative results, not only headline demonstrations. Lab and company maps should separate open publications from proprietary claims. Conferences provide different evidence cultures: CV venues emphasize perception metrics, robotics venues emphasize systems and hardware, and ML venues emphasize learning principles.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### The stack, layer by layer

Licences were read in the repositories on 2026-12-29. Maturity is a judgment: *production* means long use in products, *research-standard* means widely used in papers with changing interfaces.

| Layer | Default choices | Licence | Maturity and remarks |
|---|---|---|---|
| Middleware | [ROS 2](https://doi.org/10.1126/scirobotics.abm6074); [Zenoh](https://zenoh.io/) as an alternative transport to DDS | Apache-2.0; Zenoh is EPL-2.0 or Apache-2.0 | Production. Jazzy is the conservative choice, Lyrical (May 2026) the newest long-term release |
| Hardware control | [ros2_control](https://control.ros.org/jazzy/index.html), vendor drivers such as [libfranka](https://frankarobotics.github.io/docs/) | Mostly Apache-2.0 | Production. Keep loops above 500 Hz out of Python |
| Motion planning | [MoveIt 2](https://moveit.ai/) with [OMPL](https://ompl.kavrakilab.org/); [cuRobo](https://curobo.org/) on GPU | BSD-3; cuRobo v2 is Apache-2.0 | MoveIt is production. cuRobo is fast and its interface changed in v2 |
| Dynamics and optimization | [Pinocchio](https://stack-of-tasks.github.io/pinocchio/), [Drake](https://drake.mit.edu/) | BSD-2; BSD-3 | Mature. Use for whole-body control and verification |
| Navigation and SLAM | [Nav2](https://docs.nav2.org/rolling/), SLAM Toolbox, [RTAB-Map](https://introlab.github.io/rtabmap/), [GTSAM](https://gtsam.org/) | Mixed: Apache-2.0, BSD, LGPL-2.1 | Production for wheeled robots |
| Simulation | [MuJoCo](https://mujoco.org/), [Isaac Lab](https://isaac-sim.github.io/IsaacLab/), [ManiSkill3](https://www.maniskill.ai/), [Habitat](https://aihabitat.org/) | Apache-2.0; BSD-3 for Isaac Lab; MIT for Habitat-Sim | Research-standard. Isaac Sim code is Apache-2.0 but needs NVIDIA components under other terms |
| Perception | [Open3D](https://www.open3d.org/), [COLMAP](https://colmap.github.io/), Segment Anything 2, Grounding DINO, FoundationPose | MIT, BSD, Apache-2.0; see the traps below | Libraries are mature, models change yearly |
| Robot learning | [LeRobot](https://huggingface.co/docs/lerobot/index), [OpenVLA](https://openvla.github.io/), openpi, Diffusion Policy | Apache-2.0 or MIT for code | Research-standard. Pin commits |
| Data and logging | [MCAP](https://mcap.dev/), [LeRobotDataset v3](https://huggingface.co/docs/lerobot/lerobot-dataset-v3), [Rerun](https://rerun.io/) | MIT; Apache-2.0; MIT or Apache-2.0 | MCAP is the default ROS 2 recording format |

### Why the data layer matters most

Code can be swapped in a week. Recorded data cannot be re-collected. Two formats cover most needs:

- **MCAP** stores raw, timestamped messages from every sensor. Use it as the archive. It keeps the original rates and lets you rebuild any training set.
- **LeRobotDataset v3** stores synchronized frames at a fixed rate, with states and actions in Parquet, images as MP4, and many episodes per file so that large sets can be streamed. Use it for training.

Write a tested converter from the first to the second and record the synchronization rule, the action definition and the calibration version as metadata. RLDS, the TensorFlow format behind Open X-Embodiment, remains common in older code.

### Licence traps

- **Strong copyleft.** ORB-SLAM3 is GPL-3.0. FAST-LIO and FAST-LIVO2 are GPL-2.0. Shipping a product that links them obliges you to release source, unless the authors grant another licence. KISS-ICP (MIT) is a permissive choice for LiDAR odometry. Cartographer is Apache-2.0 but its repository states that it is no longer actively maintained.
- **Non-commercial research code.** FoundationPose and FoundationStereo use an NVIDIA licence limited to non-commercial use. DUSt3R is CC BY-NC-SA.
- **Custom model licences.** VGGT and SAM 3 come with Meta licences that differ from the usual open-source ones. GR00T N1.7 code is Apache-2.0 and its weights use the NVIDIA Open Model License.
- **Training data.** A model with permissive weights may have been trained on non-commercial data. The legal effect is unsettled. Keep a record of what went in.

### A starter stack

For a two-arm manipulation project in 2027 with a small team:

1. Ubuntu with ROS 2 Jazzy for drivers, transforms and recording. MCAP for every session.
2. Vendor driver at the highest rate it supports, in C++, with joint and force limits enforced there.
3. MuJoCo for quick checks and Isaac Lab or ManiSkill3 only if you need thousands of parallel environments.
4. MoveIt 2 or cuRobo for free-space motion and resets.
5. LeRobot for data format, teleoperation and baseline policies. Train ACT or Diffusion Policy first, then fine-tune a pretrained VLA.
6. Rerun or Foxglove for looking at data. Look at it daily.

For a mobile robot replace steps 4 and 5 with Nav2, SLAM Toolbox and a LiDAR-inertial odometry package whose licence fits your plans.

### Judging a repository in ten minutes

Check the date of the last release, whether issues get answers, whether a test suite runs, whether the paper's results can be reproduced from the listed command, the licence of code and of weights separately, and who pays the maintainers. A project with one departing PhD student as maintainer is a dependency you will soon own.

### Gaps

Open tools are weakest where robots meet products: long-term calibration management, fleet logging with privacy control, functional safety, tactile drivers with a common interface, and standard success detection for real-world evaluation. These are good places for a thesis chapter or a company. Simulation choices are treated in more depth in [simulation platforms](../07_data_simulation_and_training/04_simulation_platforms.md).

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

A resource map is useful when it records comparability, not only names.
For each dataset or paper, define the observation space, action convention,
embodiment, collection policy, train-test unit, evaluation protocol, license,
and known leakage. For each result, distinguish within-distribution performance,
adaptation performance, and zero-shot transfer. Missing metadata is itself a
research limitation because it prevents controlled aggregation and replication.

For **Open Source Ecosystem**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for open source ecosystem, and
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

**Open-source additions since mid-2025**

- **Models:**
  - `openpi`: π0, π0-FAST and π0.5 in JAX and PyTorch.
  - SmolVLA.
  - GR00T N1.5, N1.6 and N1.7. N1.5 is limited to non-commercial use, while N1.7 is commercially licensable.
  - X-VLA.
  - RDT2.
  - Galaxea G0.
  - LingBot-VLA.
  - MolmoAct.
  - Unitree's UnifoLM-WMA-0.
  - V-JEPA 2.
  - Cosmos Predict 2.5 and Cosmos 3.
- **Tooling:**
  - LeRobot v0.6.0 with world-model policies, reward models, `lerobot-eval` and DAgger rollouts.
  - RLinf for large-scale embodied RL.
  - Newton physics.
  - MuJoCo Playground and MuJoCo Warp.
  - ManiSkill3.
- **Evaluation:** community arenas RoboArena and RoboChallenge.

**Licenses.** Licensing is now a practical research variable. Several model families mix Apache-2.0 code with non-commercial weights, and some repositories, such as Galaxea's, have changed license after release.

**Update: October to December 2026**

- **Tooling:** [LeRobot v0.7.0](https://huggingface.co/blog/lerobot/lerobot-release-v070), Isaac Lab 3.0, [MuJoCo 4](https://mujoco.readthedocs.io/en/stable/changelog.html) and the [Steel](https://www.skild.ai/blogs/steel) solver for Newton.
- **Models:** [MolmoAct 2](https://arxiv.org/abs/2605.02881), [Molmo 3](https://allenai.org/blog/molmo3), [Optimist](https://maxsobolmark.com/optimist/) and [LingBot-Touch](https://technology.robbyant.com/lingbot-touch).
- **Data:** [NVIDIA Human-1M-100K](https://huggingface.co/datasets/nvidia/PhysicalAI-Human-1M-100K), 100,000 hours of egocentric video under CC-BY-4.0.
- **Governance:** NVIDIA agreed in September 2026 to buy Hugging Face, which hosts LeRobot and most open robot checkpoints. Closing is expected in the first half of 2027.

**Sources:** [openpi](https://raw.githubusercontent.com/Physical-Intelligence/openpi/main/README.md) · [Isaac GR00T](https://raw.githubusercontent.com/NVIDIA/Isaac-GR00T/main/README.md) · [RDT2](https://raw.githubusercontent.com/thu-ml/RDT2/main/README.md) · [LingBot-VLA](https://raw.githubusercontent.com/robbyant/lingbot-vla/main/README.md) · [GalaxeaVLA](https://raw.githubusercontent.com/OpenGalaxea/GalaxeaVLA/main/README.md) · [Cosmos 3](https://huggingface.co/nvidia/Cosmos3-Nano) · [LeRobot v0.6.0](https://huggingface.co/blog/lerobot-release-v060) · [RLinf](https://arxiv.org/abs/2509.15965) · [Newton](https://raw.githubusercontent.com/newton-physics/newton/main/README.md) · [RoboChallenge](https://arxiv.org/abs/2510.17950)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Papers with Code | 2018 | index | Linked methods, code, and benchmarks; shut down in July 2025, relaunched at paperswithcode.co in May 2026 |
| Hugging Face LeRobot | 2024 | open ecosystem | Standardizes datasets, policies, and hardware interfaces |
| Open X-Embodiment | 2023 | community dataset | Coordinates cross-institution robot data |
| ROS 2 | 2017 | middleware | Production-oriented communication and tooling |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| Open X-Embodiment | generalist policies | downstream success | Largest influential cross-robot mixture |
| Ego4D | egocentric video | episodic and interaction metrics | Human first-person priors |
| GraspNet-1Billion | grasp perception | grasp AP | Dense cluttered-scene supervision |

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

- [Robot Operating System 2: Design, architecture, and uses in the wild, Science Robotics 2022](https://doi.org/10.1126/scirobotics.abm6074)
- [LeRobot documentation](https://huggingface.co/docs/lerobot/index)
- [MuJoCo documentation: overview](https://mujoco.readthedocs.io/en/stable/overview.html)
- [Isaac Lab documentation](https://isaac-sim.github.io/IsaacLab/main/index.html)
- [MCAP: open container format for robotics logs](https://mcap.dev/)
- [Newton Physics documentation](https://newton-physics.github.io/newton/latest/)
- [cuRobo documentation](https://nvlabs.github.io/curobo/latest/)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
