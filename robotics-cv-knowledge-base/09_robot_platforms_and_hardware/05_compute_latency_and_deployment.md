# Compute Latency and Deployment

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Embodiment determines observability, action space, control rate, data compatibility, and which visual errors become dangerous. Compute Latency and Deployment must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Sensor Suites](04_sensor_suites.md), [Knowledge Base Index](../INDEX.md)

## Overview

Hardware is part of the learning problem. Camera placement trades field of view against occlusion and calibration stability; wrist cameras provide local detail but move rapidly; head cameras support global context but suffer self-occlusion. Depth and LiDAR add geometry with material and range failure modes. Tactile and force sensing reveal contact after vision becomes least reliable. Compute budgets constrain image resolution, model size, thermal envelope, determinism, and control latency.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Accelerators

Vendor figures, checked 2026-12-29:

| Module | Vendor AI figure | Memory and bandwidth | Power |
|---|---|---|---|
| Jetson Orin Nano 8GB (Super) | 67 TOPS | 8 GB, 102 GB/s | 7 to 25 W |
| Jetson Orin NX 16GB | 157 TOPS | 16 GB, 102 GB/s | 10 to 40 W |
| Jetson AGX Orin 64GB | 275 TOPS | 64 GB, 205 GB/s | 15 to 60 W |
| Jetson T4000 (Thor) | 1,200 TFLOPS, sparse FP4 | 64 GB, 273 GB/s | 40 to 70 W |
| Jetson T5000 (Thor) | 2,070 TFLOPS, sparse FP4 | 128 GB, 273 GB/s | 40 to 130 W |
| Hailo-8 | 26 TOPS | On-chip only | about 2.5 W typical |
| Hailo-10H | 40 TOPS INT4 | External LPDDR4 | about 2.5 W typical |

Do not compare these numbers across rows. Orin's TOPS and Thor's sparse FP4 TFLOPS count different operations. Between AGX Orin and T5000 the headline grows 7.5 times and memory bandwidth 1.3 times. A transformer that reads all its weights for every token is often limited by bandwidth.

NVIDIA's own benchmark shows the practical gap. For GR00T N1.7 (batch 1, two 256-pixel images, four denoising steps, 40-step horizon), the median time per policy call is:

| Device | PyTorch eager | TensorRT | TensorRT with mixed FP4 |
|---|---|---|---|
| Jetson Orin | 357.9 ms | 149.0 ms | not reported |
| AGX Thor | 106.8 ms | 76.8 ms | 35.6 ms |
| L40 | 123.7 ms | 35.0 ms | not reported |
| H100 | 101.5 ms | 22.9 ms | not reported |

Software matters as much as silicon: compilation alone gains 1.4 to 4.4 times.

Small vision networks such as detectors and segmenters fit on Orin NX or a Hailo chip. A 2 to 4 billion parameter VLA needs AGX Orin or Thor, or a workstation GPU.

### Making a model fast

1. **Compile.** Export to ONNX or TensorRT with fixed input shapes, then check outputs against the original.
2. **Lower precision.** FP16 is close to free. INT8 needs calibration data that covers the deployment scenes. FP8 and FP4 need hardware support.
3. **Do less work.** Reduce image tokens, denoising steps or cameras. Distill the policy.
4. **Reuse.** Cache the vision-language prefix and run only the action head at each denoising step.

Quantization can hurt through speed alone. In the OpenVLA paper, on eight BridgeData V2 tasks, bfloat16 reached 71.3% success with 16.8 GB, 4-bit reached 71.9% with 7.0 GB, and 8-bit fell to 58.1% with 10.2 GB. The authors trace the drop to 8-bit overhead: it ran at 1.2 Hz on their A5000, too slow for a 5 Hz controller. Always measure closed-loop success after quantizing.

### Published VLA inference speeds

| Model | Hardware | Reported speed |
|---|---|---|
| OpenVLA (7B) | RTX 4090 | about 6 Hz, one action per call |
| OpenVLA-OFT, 8-step chunk | A100 | 73 ms per chunk, against 240 ms per action for the base model |
| π0 (3B) | RTX 4090 | 73 ms on board, 86 ms over a network |
| π0.5, 5 denoising steps | RTX 4090 | 76 ms; 97 ms with real-time chunking |
| GR00T N1.7 | AGX Thor | about 28 Hz, optimized |

Hertz can mean calls per second or actions per second. OpenVLA-OFT produces 110 actions per second from fewer than 14 calls per second. The first number sets smoothness and the second sets reaction time.

### Latency accounting

Measure from photon to motion, stage by stage: exposure midpoint, readout, transfer, decoding and preprocessing, inference, postprocessing, command transport, and actuator response. A cheap end-to-end test is to film an LED that the robot loop switches on when the camera sees a trigger.

With control period $`\Delta t`$ and total delay $`\delta`$, an action chunk is already $`d = \lceil \delta / \Delta t \rceil`$ steps old on arrival. At 50 Hz and 100 ms that is five steps. The controller must have at least $`d`$ actions left in the previous chunk, and the new chunk must agree with them at the seam. An object moving at 0.5 m/s travels 50 mm in that time, so moving targets need prediction or a fast local loop.

Report the 99th percentile. Common causes of a long tail are thermal throttling, garbage collection, dynamic shapes, shared GPU memory with a visualizer, and default DDS settings with large images. NVIDIA warns that the MAXN mode throttles when module power exceeds its limit, so benchmark in the power mode you will ship, after 20 minutes of load.

### On board or off board

- **On board:** joint control, balance, collision stop, state estimation. These must survive a lost network. Run them on a real-time kernel or a separate controller.
- **Local server over wired or good Wi-Fi link:** VLA inference in the lab. π0 measured 13 ms of network time; the real-time chunking paper reports 10 to 20 ms on a LAN.
- **Cloud:** task planning, logging, retraining. Round trips vary too much for reactive control.

Whatever runs remotely needs a timeout and a safe behavior for silence, such as holding position under impedance control. See [real-time constraints](../02_robot_perception_foundations/07_real_time_constraints.md).

### Default path

Develop on a workstation GPU next to the robot. Fix the interface as timestamped observations in, action chunks out. Move to Thor or AGX Orin once the policy is stable, and compile only then.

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

For **Compute Latency and Deployment**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for compute latency and deployment, and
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

**Onboard compute.** NVIDIA's Jetson AGX Thor, a Blackwell GPU with 128 GB of memory, became generally available on August 25, 2025. It is now a common onboard computer for humanoids. Smaller T3000 (32 GB) and T2000 modules were announced in July 2026, with modules due in the first quarter of 2027.

**Cost.** In July 2026 NVIDIA raised Jetson prices without an announcement. The Thor developer kit went from $3,499 to $5,499, and some items in the line rose by up to 101%. Trade press attributed the rise to memory costs. Edge compute is therefore a real line in a research budget.

**Model-side responses to latency**

- **On-device VLAs:** Gemini Robotics On-Device (June 2025) and On-Device 2 (July 2026).
- **Compact models:** SmolVLA (450M) and X-VLA (0.9B).
- **Asynchronous execution:** Real-Time Chunking.
- **Explicit rate hierarchies:** Helix 02 runs S0 at 1 kHz, S1 at 200 Hz and S2 more slowly.
- **Off-robot inference for slow layers:** Boston Dynamics ran the reasoning layer of its Atlas pilot off the robot, and Physical Intelligence sells hosted inference through its API beta.

**What to report.** Deployment papers should state which layers run onboard and which run elsewhere, and the tail latency of each.

**Sources:** [NVIDIA: Jetson Thor general availability](https://nvidianews.nvidia.com/news/nvidia-blackwell-powered-jetson-thor-now-available-accelerating-the-age-of-general-robotics) · [CNX Software: Jetson price increase](https://www.cnx-software.com/2026/07/22/nvidia-increases-the-price-of-jetson-modules-and-devkits-by-up-to-101/) · [NVIDIA: Jetson T3000 and T2000](https://blogs.nvidia.com/blog/jetson-thor-robotics-edge-ai-agent/) · [NVIDIA GEAR: GR00T 2](https://research.nvidia.com/labs/gear/gr00t-2/) · [Physical Intelligence API beta](https://www.unite.ai/physical-intelligence-opens-pi-api-beta-for-robot-foundation-models/) · [Boston Dynamics: Atlas control stack and off-robot reasoning](https://bostondynamics.com/blog/actions-and-agents-for-long-horizon-work/)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Franka Emika Panda | 2017 | manipulator | Common research arm with torque sensing |
| Stretch RE1 | 2020 | mobile manipulator | Accessible platform for household navigation and manipulation |
| ALOHA | 2023 | bimanual platform | Low-cost teleoperation and imitation learning |
| Figure 02 | 2024 | humanoid | High-dimensional onboard visual control platform |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| ALOHA demonstrations | bimanual manipulation | task success | Captures synchronized dual-arm behavior |
| TartanAir | visual navigation | trajectory error | Provides difficult synthetic motion and appearance |
| KITTI-360 | mobile 3D perception | mapping and detection metrics | Long-range multi-sensor urban sequences |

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

- [NVIDIA Jetson Thor specifications](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-thor/)
- [NVIDIA Jetson Orin specifications](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/)
- [Isaac GR00T deployment guide and benchmark](https://raw.githubusercontent.com/NVIDIA/Isaac-GR00T/main/scripts/deployment/README.md)
- [OpenVLA: An Open-Source Vision-Language-Action Model, 2024](https://arxiv.org/abs/2406.09246)
- [Fine-Tuning Vision-Language-Action Models: Optimizing Speed and Success, RSS 2025](https://arxiv.org/abs/2502.19645)
- [Real-Time Execution of Action Chunking Flow Policies, NeurIPS 2025](https://arxiv.org/abs/2506.07339)
- [TensorRT: working with quantized types](https://docs.nvidia.com/deeplearning/tensorrt/latest/inference-library/work-with-quantized-types.html)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
