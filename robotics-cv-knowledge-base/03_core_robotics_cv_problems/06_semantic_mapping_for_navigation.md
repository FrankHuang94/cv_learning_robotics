# Semantic Mapping for Navigation

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** This problem converts visual evidence into state variables that manipulation, navigation, and interaction policies can use under clutter, occlusion, contact, and time pressure. Semantic Mapping for Navigation must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Scene Understanding for Manipulation](05_scene_understanding_for_manipulation.md), [Egocentric Perception](07_egocentric_perception.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot perception tasks should be defined by downstream decision sufficiency, not annotation convenience. Detection without metric pose may be useless for grasping; a perfect mask may omit material, articulation, support, or reachability; a map may be geometrically accurate but stale after interaction. Strong systems combine object-level semantics, dense geometry, temporal tracking, uncertainty, and action-conditioned queries. Evaluation should include closed-loop task success and calibrated failure detection alongside offline accuracy.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

Metric maps answer where free space exists, topological maps encode connectivity, and semantic maps support task queries. Open-vocabulary maps attach language-aligned features to 3D locations, but similarity does not imply navigability or current object presence. Long-term robots need change detection, forgetting policies, provenance, and separate episodic from semantic memory.

## Topic Notes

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

VLMaps and CLIP-Fields attach a vision-language feature to each map location and answer a query $`q`$ by similarity:

```math
x^\star=\arg\max_x\ \cos\big(f(x),\,t(q)\big)
```

Two practical limits follow.

- **Memory:** a 512-dimensional half-precision feature takes 1 KB. Covering 400 m² of surface at 5 cm needs 160,000 cells, or about 160 MB. Five hundred object nodes need 0.5 MB.
- **Absence:** the maximum always exists, even when the object does not. Calibrate a threshold with queries for missing objects, and confirm the best candidate with a detector on the stored image.

Dense features keep small or oddly shaped things that a segmenter misses. Object nodes are compact, editable and easy to give to a planner. Object nodes are the more common choice for long-running robots.

### Keeping the map current

Homes change daily. DynaMem adds and removes voxels as the scene changes and reports 70% pick-and-drop success on objects that move, against 30% for a static-map system. Khronos separates short-term motion, such as a person walking past, from long-term change, such as a removed chair.

Use this rule: delete an object only when the camera has looked through the space it occupied. "Not seen lately" is weaker evidence and should lower confidence at a rate that depends on the class, fast for cups and slowly for sofas. Store the time of the last observation with each node.

### Measuring object navigation

```math
\mathrm{SPL}=\frac{1}{N}\sum_{i=1}^{N}S_i\,\frac{\ell_i}{\max(p_i,\ell_i)}
```

Here $`S_i`$ is success, $`\ell_i`$ the shortest path and $`p_i`$ the path taken. The ObjectNav guidelines count success only if the agent issues STOP itself, is about 1 m or less from the object, and the object is or could be in view. Their authors list known problems: stopping just outside the radius scores the same as never moving, variance is high, and turning in place is free. SoftSPL replaces the binary success with progress toward the goal. Report both, plus the distance to the goal.

Evidence to keep in mind:

- **Real homes:** Gervet et al. measured 90% success for a modular map-based system and 23% for an end-to-end policy that had reached 77% in simulation.
- **Open vocabulary:** HM3D-OVON tests 379 categories. VLFM, which uses an explicit map, held 32 to 35% success on seen and unseen categories, while trained end-to-end agents dropped on unseen ones.
- **Whole task:** in OK-Robot, retrieving the wrong object from memory was the largest single failure cause, at 9.3% of trials.

### Default choices

Run a proven SLAM system for pose, an occupancy or distance map for motion, and an object-level semantic layer with image crops, features and time stamps. Add rooms once the robot covers more than one. Do not build a dense feature field unless queries target parts or materials.

It is settled that explicit maps transfer to real buildings better than policies trained only in simulation. It is contested how much structure large video-language models will need, since some now navigate from image history alone.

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

For a perception output $`y=f_\theta(o)`$, the correct objective is not merely
$`\ell(y,y^\star)`$ but expected downstream regret:

```math
\mathcal{R}(\theta)=\mathbb{E}\left[
J(\pi^\star,x)-J(\pi(f_\theta(o)),x)\right].
```

This exposes why annotation metrics can be misleading. A small mask error on a
background pixel may be irrelevant, while a similar error at a grasp contact,
door edge, or traversability boundary changes the feasible action set. Research
should therefore report both task-native perception metrics and decision-aware
metrics that weight errors by their physical consequence.

For **Semantic Mapping for Navigation**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for semantic mapping for navigation, and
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

- **Maps that survive change.** [CROSS](https://arxiv.org/abs/2605.02227) (NeurIPS 2026) checks each visual place match as a pose hypothesis before it may alter the map.
- **Scene graphs on a real manipulator.** [FOUND-IT](https://arxiv.org/abs/2610.23622) (October 2026) builds an open-set 3D scene graph from one uncalibrated camera in real time and uses it for change detection, mapping over several sessions and grasping. The authors also report its limits.
- **Finding objects from phrases.** [Locate 3D](https://arxiv.org/abs/2504.14151) (Meta, April 2025) finds objects such as "the small coffee table between the sofa and the lamp" directly in posed RGB-D streams.

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Mask R-CNN | 2017 | instance segmentation | Established strong object masks for manipulation pipelines |
| DenseFusion | 2019 | 6D pose | Fused RGB and depth at pixel level |
| Contact-GraspNet | 2021 | grasp perception | Generated collision-aware 6-DoF grasps in clutter |
| Grounded SAM | 2023 | open-vocabulary segmentation | Composed language grounding with segmentation |
| SAM 2 | 2024 | video segmentation | Promptable segmentation with streaming memory for real-time video |
| SemanticFusion | 2017 | semantic SLAM | Fused CNN semantics into dense maps |
| VLMaps | 2023 | language map | Language-indexed spatial maps for navigation |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| YCB-Video | 6D object pose | ADD-S, AUC | Tests cluttered tabletop pose |
| GraspNet-1Billion | 6-DoF grasping | AP under friction thresholds | Large-scale cluttered grasp evaluation |
| BEHAVIOR-1K | interactive household tasks | task success | Evaluates state changes and long-horizon perception |
| HM3D | indoor navigation | SPL and success | Large scanned-space navigation |
| Matterport3D | semantic indoor mapping | mIoU and navigation metrics | Real multistory environments |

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

- [Hydra: Real-time 3D Scene Graph Construction, RSS 2022](https://arxiv.org/abs/2201.13360)
- [ConceptGraphs: Open-Vocabulary 3D Scene Graphs, 2023](https://arxiv.org/abs/2309.16650)
- [Visual Language Maps for Robot Navigation, ICRA 2023](https://arxiv.org/abs/2210.05714)
- [Clio: Task-Driven Open-Set 3D Scene Graphs, 2024](https://arxiv.org/abs/2404.13696)
- [DynaMem: Dynamic Spatio-Semantic Memory, 2024](https://arxiv.org/abs/2411.04999)
- [ObjectNav Revisited, 2020](https://arxiv.org/abs/2006.13171)
- [Navigating to Objects in the Real World, 2022](https://arxiv.org/abs/2212.00922)
- [Do Embodied VLMs Actually Use Their Scene-Graph Memory?, 2026](https://arxiv.org/abs/2611.02056)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
