# Documentation of Scene Memory

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Vision is informative before contact, but touch, force, proprioception, depth, and language resolve ambiguities that RGB alone cannot observe. Documentation of Scene Memory must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Open Vocabulary Robot Perception](04_open_vocabulary_robot_perception.md), [Event Cameras and High Speed Vision](06_event_cameras_and_high_speed_vision.md), [Knowledge Base Index](../INDEX.md)

## Overview

Multimodal fusion requires alignment in space, time, and semantics. Early fusion exposes cross-modal interactions but is sensitive to calibration and missing sensors; late fusion is modular but can discard fine correspondences; token-level fusion is flexible but computationally expensive. Tactile signals are local and contact-triggered, proprioception is high-rate but indirect, and language supplies task priors rather than physical truth. Robust systems model modality reliability and train with sensor dropout.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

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

Return the time stamp and $`p_{present}`$ with every retrieved fact. A planner cannot discount old information that looks current.

### Staleness and forgetting

Belief in presence should fall with time and fall sharply after a failed look. With departure rate $`\lambda`$, missed-detection probability $`P_M`$ and false-alarm probability $`P_F`$:

```math
b^- = b\,e^{-\lambda \Delta t}, \qquad b^{+} = \frac{P_M\, b^-}{P_M\, b^- + (1-P_F)(1-b^-)}
```

This is a simple case of the [persistence filter](https://research.google/pubs/towards-lifelong-feature-based-mapping-in-semi-static-environments/) (Rosen et al., ICRA 2016). Take $`b=0.9`$, $`\lambda=0.1`$ per hour, two hours elapsed, $`P_M=0.1`$ and $`P_F=0.02`$. The belief decays to 0.74, and one clear look at an empty spot takes it to 0.22, the value in the record above.

- Set $`\lambda`$ by class: near zero for a sink, high for a cup or a phone.
- Update only if the place was visible. An occluded view is no evidence of absence. DynaMem casts rays through its voxels to decide what should have been seen.
- Lower the belief and keep the record. Deleting it also erases the history.

DynaMem shows the value of this. With objects moved between queries, 53% of trials with a static map failed because the object was no longer where the map said, against 6.7% with updates.

### Evaluation

- **Question answering:** [OpenEQA](https://open-eqa.github.io/) has over 1,600 questions from more than 180 real environments. Its paper reports 48.5% for GPT-4V and 85.9% for people. NaVQA, from ReMEmbR, scores position and time errors.
- **Change:** move, add and remove objects between visits, then measure how often the robot goes to an outdated location.
- **Absence:** ask for objects that were never there.
- **Growth:** plot query time, storage and accuracy against hours of operation.

There is no accepted benchmark over weeks of use with real people changing the scene. This is the main gap between published systems and products.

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

For modalities $`o_t^{1:M}`$, fusion estimates
$`p(x_t\mid o_{1:t}^{1:M})`$ while accounting for asynchronous timestamps,
calibration, and modality-dependent failure. Conditional independence is rarely
valid: tactile observations depend on actions and contact, depth failure
correlates with material, and proprioception shares controller latency. A
robust fusion model should expose reliability variables $`r_t^m`$ and degrade
gracefully when one modality is delayed, saturated, absent, or inconsistent.

For **Documentation of Scene Memory**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for documentation of scene memory, and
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

- **[MomaGraph](https://arxiv.org/abs/2512.16909)** (ICLR 2026) joins spatial and functional relations, interactive parts and object state in one scene graph for mobile manipulation. It includes a dataset, a six-skill benchmark and a 7B model.
- **[FOUND-IT](https://arxiv.org/abs/2610.23622)** (October 2026) keeps a scene graph over several sessions on a mobile manipulator and detects changes.
- **[CROSS](https://arxiv.org/abs/2605.02227)** (NeurIPS 2026) verifies a place match geometrically before it may overwrite memory, which guards against corrupting a map with a wrong match.

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| CLIP | 2021 | vision-language model | Provides open-vocabulary semantic priors |
| GelSight | 2009 | tactile sensor | Captures high-resolution contact geometry |
| 3D-ViTac | 2024 | visuotactile policy | Fuses dense touch and vision in one 3D representation for bimanual manipulation |
| Grounding DINO | 2023 | open-set detector | Grounds free-form text in images |
| DINOv3 | 2025 | self-supervised backbone | Frozen dense features rival specialized models |
| SAM 3 | 2025 | concept segmentation | Segments and tracks every instance of a text or exemplar concept |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| Touch and Go | visuotactile learning | material classification and touch prediction | Pairs in-the-wild vision and touch |
| Ego4D | egocentric video | task-specific metrics | Provides first-person temporal priors |
| ObjectFolder 2.0 | multisensory objects | scale, contact, and shape error | Models vision, audio, and touch for 1,000 virtual objects |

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

- [3D Scene Graph: A Structure for Unified Semantics, 3D Space, and Camera, ICCV 2019](https://arxiv.org/abs/1910.02527)
- [Hydra: A Real-time Spatial Perception System for 3D Scene Graph Construction, RSS 2022](https://arxiv.org/abs/2201.13360)
- [SayPlan: Grounding Large Language Models using 3D Scene Graphs, CoRL 2023](https://arxiv.org/abs/2307.06135)
- [ReMEmbR: Building and Reasoning Over Long-Horizon Spatio-Temporal Memory, 2024](https://arxiv.org/abs/2409.13682)
- [Towards Lifelong Feature-Based Mapping in Semi-Static Environments, ICRA 2016](https://research.google/pubs/towards-lifelong-feature-based-mapping-in-semi-static-environments/)
- [Khronos: Spatio-Temporal Metric-Semantic SLAM in Dynamic Environments, RSS 2024](https://arxiv.org/abs/2402.13817)
- [OpenEQA: Embodied Question Answering in the Era of Foundation Models, CVPR 2024](https://open-eqa.github.io/)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
