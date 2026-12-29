# Open Vocabulary Robot Perception

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Vision is informative before contact, but touch, force, proprioception, depth, and language resolve ambiguities that RGB alone cannot observe. Open Vocabulary Robot Perception must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Language Grounded Perception](03_language_grounded_perception.md), [Documentation of Scene Memory](05_documentation_of_scene_memory.md), [Knowledge Base Index](../INDEX.md)

## Overview

Multimodal fusion requires alignment in space, time, and semantics. Early fusion exposes cross-modal interactions but is sensitive to calibration and missing sensors; late fusion is modular but can discard fine correspondences; token-level fusion is flexible but computationally expensive. Tactile signals are local and contact-triggered, proprioception is high-rate but indirect, and language supplies task priors rather than physical truth. Robust systems model modality reliability and train with sensor dropout.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### How CLIP and SigLIP score a match

Both train an image encoder and a text encoder so that matching pairs have a high dot product. [CLIP](https://arxiv.org/abs/2103.00020) used 400 million pairs and a softmax over the batch $`B`$. For normalized embeddings $`x_i`$ (image) and $`y_j`$ (text), the image-to-text part is

```math
\mathcal{L}_{CLIP} = -\frac{1}{|B|}\sum_i \log \frac{e^{t\,x_i\cdot y_i}}{\sum_j e^{t\,x_i\cdot y_j}}
```

[SigLIP](https://arxiv.org/abs/2303.15343) treats every pair as a yes/no question, with $`z_{ij}=1`$ for a match and $`-1`$ otherwise:

```math
\mathcal{L}_{SigLIP} = -\frac{1}{|B|}\sum_i\sum_j \log \sigma\big(z_{ij}(t\,x_i\cdot y_j + b)\big)
```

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

A map stores the weighted average of the features seen from $`n`$ views at each voxel or object:

```math
F(v) = \frac{\sum_{i=1}^{n} w_i\, f_i(v)}{\sum_{i=1}^{n} w_i}
```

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

For **Open Vocabulary Robot Perception**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for open vocabulary robot perception, and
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

**The open-vocabulary stack of 2026**

- **Backbones:**
  - DINOv3 for dense self-supervised features;
  - SigLIP 2 or Perception Encoder for language-aligned features.
- **Concept segmentation and tracking:** SAM 3.
- **Single-image object and scene reconstruction:** SAM 3D.
- **3D lifting:** feed-forward geometry (VGGT, MapAnything).

**Where the bottleneck now sits**

- Recognition breadth is no longer the bottleneck.
- The bottleneck is:
  - linking concepts to affordances and reachability;
  - maintaining identity through manipulation;
  - rejecting queries for absent objects.

**OVMM-style evaluation** remains the right test, because it connects semantic search to physical pickup.

**Update: later 2025 and 2026**

- **[C-RADIOv4](https://arxiv.org/abs/2601.17237)** (NVIDIA, January 2026) distills SigLIP 2, DINOv3 and SAM 3 into one backbone, which saves running three encoders on a robot.
- **SAM 3.1** (March 2026) is the current version of SAM 3 and is about twice as fast on video.

**Sources:** [DINOv3](https://arxiv.org/abs/2508.10104) · [SigLIP 2](https://arxiv.org/abs/2502.14786) · [Perception Encoder](https://arxiv.org/abs/2504.13181) · [SAM 3](https://arxiv.org/abs/2511.16719) · [SAM 3D](https://arxiv.org/abs/2511.16624) · [Locate 3D](https://arxiv.org/abs/2504.14151)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| CLIP | 2021 | vision-language model | Provides open-vocabulary semantic priors |
| GelSight | 2009 | tactile sensor | Captures high-resolution contact geometry |
| 3D-ViTac | 2024 | visuotactile policy | Fuses dense touch and vision in one 3D representation for bimanual manipulation |
| Grounding DINO | 2023 | open-set detector | Grounds free-form text in images |
| DINOv3 | 2025 | self-supervised backbone | Frozen dense features rival specialized models |
| SAM 3 | 2025 | concept segmentation | Segments and tracks every instance of a text or exemplar concept |
| OWL-ViT | 2022 | open-vocabulary detector | Text-query detection |
| ConceptFusion | 2023 | 3D mapping | Open-set multimodal 3D maps |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| Touch and Go | visuotactile learning | material classification and touch prediction | Pairs in-the-wild vision and touch |
| Ego4D | egocentric video | task-specific metrics | Provides first-person temporal priors |
| ObjectFolder 2.0 | multisensory objects | scale, contact, and shape error | Models vision, audio, and touch for 1,000 virtual objects |
| OVMM | open-vocabulary mobile manipulation | task success | Connects semantic search to physical pickup |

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

- [Learning Transferable Visual Models From Natural Language Supervision (CLIP), 2021](https://arxiv.org/abs/2103.00020)
- [Sigmoid Loss for Language Image Pre-Training (SigLIP), ICCV 2023](https://arxiv.org/abs/2303.15343)
- [HomeRobot: Open-Vocabulary Mobile Manipulation, CoRL 2023](https://arxiv.org/abs/2306.11565)
- [Lessons from the NeurIPS 2023 HomeRobot OVMM Challenge, 2024](https://arxiv.org/abs/2407.06939)
- [OK-Robot: What Really Matters in Integrating Open-Knowledge Models for Robotics, 2024](https://arxiv.org/abs/2401.12202)
- [DynaMem: Online Dynamic Spatio-Semantic Memory for Open World Mobile Manipulation, 2024](https://arxiv.org/abs/2411.04999)
- [ConceptFusion: Open-set Multimodal 3D Mapping, RSS 2023](https://arxiv.org/abs/2302.07241)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
