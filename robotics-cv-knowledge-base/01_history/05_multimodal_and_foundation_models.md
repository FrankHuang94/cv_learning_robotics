# Multimodal and Foundation Models

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** The history matters because today's foundation policies inherit unresolved assumptions from calibration, stereo, SLAM, recognition, and behavior cloning.  
> **Related Sections:** [Deep Robot Perception](04_deep_robot_perception.md), [Embodied AI 2024-2026](06_embodied_ai_2024_2026.md), [Knowledge Base Index](../INDEX.md)

## Overview

Robot vision evolved through overlapping regimes rather than clean replacement: engineered geometry and control; probabilistic state estimation; RGB-D reconstruction; deep discriminative perception; self-supervised representation learning; and multimodal policies. Classical methods remain inside modern systems as coordinate transforms, optimization, tracking, collision checks, and safety monitors. The decisive shift is from estimating a static world for a downstream planner toward learning representations jointly with language and action.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Three imports, 2021 to 2023

Robotics imported three things from outside: visual encoders pretrained without robot labels, image-text alignment, and language models. They arrived as separate modules and by mid-2023 had merged into one network.

CLIP (February 2021) supplied the alignment. An image encoder and a text encoder are trained on 400 million pairs so that matching embeddings $`u_i,v_i`$ score higher than mismatched ones:

```math
\mathcal L=-\frac{1}{2N}\sum_{i=1}^{N}\left[\log\frac{e^{u_i^{\top}v_i/\tau}}{\sum_{j}e^{u_i^{\top}v_j/\tau}}+\log\frac{e^{u_i^{\top}v_i/\tau}}{\sum_{j}e^{u_j^{\top}v_i/\tau}}\right].
```

It reached 76.2% zero-shot accuracy on ImageNet, equal to the original supervised ResNet-50. For a robot, the class list became a text string. The loss compares whole images with whole captions, so nothing in it asks for position, count or spatial relation. That gap explains most of the later design.

### How CLIP features entered robot policies

| Route | Example | What the robot gains | Limit |
|---|---|---|---|
| Frozen visual backbone | EmbCLIP (2021) | A frozen CLIP ResNet-50 and a small recurrent policy topped the RoboTHOR object-navigation board by 20 points | Tested in simulation |
| Semantic stream beside a spatial stream | CLIPort (2021) | CLIP says what, a Transporter network says where; nine real tasks from 179 image-action pairs | Planar pick and place |
| Text encoder only | PerAct (2022) | Language goal for a voxel policy; seven real tasks from 53 demonstrations | Vision still learned from scratch |
| Open-vocabulary detector as interface | MOO (2023) | OWL-ViT marks the named object, and the policy sees a mask | Limited to a few skill templates |
| Features stored in a map | VLMaps, CLIP-Fields (2022) | Search a building by text query | Static map; similarity gives no grasp |
| Trainable encoder inside a VLA | OpenVLA (2024) | SigLIP for semantics, DINOv2 for spatial detail | Trained on 970,000 robot demonstrations |

The two-encoder choice in OpenVLA is CLIPort's what-and-where split again. OK-Robot (January 2024) shows how far the modular route goes without training: 58.5% success at pick-and-drop in ten real homes, rising to 82.4% when clutter was removed. Its authors conclude that details of integration dominated the result.

### Does visual pretraining help control?

This was argued hard, and the evidence is mixed.

- **For.** R3M (2022), pretrained on Ego4D human video and frozen, improved success over training from scratch by more than 20% across 12 simulated tasks and beat CLIP features by more than 10%.
- **Against.** Hansen and colleagues (2022) found a small convolutional network with data augmentation competitive with frozen R3M and its peers. VC-1 (2023) tested 17 tasks and found no representation universally best.
- **Why.** Dasari and colleagues (2023) found on real robots that ImageNet, Kinetics and human-hand video beat Ego4D and RoboNet, about 40% against 30% success, and that the image distribution of the pretraining set matters more than its size. Burns and colleagues (2023) found that a vision transformer's segmentation ability predicts robustness better than ImageNet accuracy.

One result now looks settled for large policies: do not freeze. In OpenVLA's fine-tuning study, freezing the vision encoder gave 47.0% success against 69.7% for full fine-tuning.

### Language models as planners

SayCan (April 2022) combined two scores for each skill $`\pi`$ with text label $`\ell_\pi`$, given instruction $`i`$ and state $`s`$:

```math
\pi^{*}=\arg\max_{\pi}\;p(c_\pi\mid s,\ell_\pi)\;p(\ell_\pi\mid i).
```

The language model rates usefulness and a learned value function rates feasibility. It planned correctly on 84% of 101 instructions and executed 74%. Code as Policies (2022) let the model write programs that call perception and control functions. VoxPoser (2023) had it compose 3D value maps for a motion planner. All three depended on a fixed skill library or perception API, and the planner learned of a physical failure only if someone built that feedback. Inner Monologue (2022) was the attempt to add it.

### Convergence on one network

RT-1 (December 2022) kept the parts separate inside one model: an ImageNet-pretrained EfficientNet, modulated by a sentence embedding, feeding a transformer. It had 35 million parameters, ran at 3 Hz, and learned from about 130,000 episodes gathered by 13 robots over 17 months. RT-2 (July 2023) wrote actions as text tokens, 256 bins per dimension, and co-trained a vision-language model on web data and robot data. It roughly doubled generalization over RT-1 and MOO. Its largest version, 55 billion parameters, ran at 1 to 3 Hz from the cloud. That rate set the agenda for the next phase, described in [Embodied AI 2024-2026](06_embodied_ai_2024_2026.md).

### What failed

- **Similarity as understanding.** Yuksekgonul and colleagues (2022) showed that contrastive models often ignore word order and relations, behaving like bags of words. "The cup left of the plate" and its reverse can score alike.
- **Frozen maps of features.** They go stale when objects move, and thresholds on similarity need tuning per building.
- **Text as the only interface.** Force, timing and exact contact location do not pass well through a sentence.

### What survives

CLIP-family encoders remain the vision front end of many VLAs; OpenVLA and π0 both use SigLIP. Open-vocabulary detection and promptable segmentation (Segment Anything, 2023) are the default way to name an object for a classical planner. High-level planning by a language model over a learned low-level policy is standard in long tasks, with the skill library replaced by a language-conditioned policy.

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

The history can be organized as successive factorizations of the same latent
state-estimation problem. Geometric systems specify an observation model
$`p(o_t\mid x_t)`$ and transition model $`p(x_t\mid x_{t-1},a_{t-1})`$;
discriminative systems estimate task variables directly; foundation models
learn broad priors before robot adaptation. These are not mutually exclusive.
Modern systems still solve coordinate transforms, correspondence, filtering,
and constrained optimization even when those operations are embedded in a
neural network.

For **Multimodal and Foundation Models**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for multimodal and foundation models, and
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

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| Shakey | 1969 | mobile robot | Linked perception, symbolic planning, and action |
| SIFT | 1999 | feature method | Enabled robust correspondence and localization |
| KinectFusion | 2011 | RGB-D mapping | Made dense online reconstruction practical |
| AlexNet | 2012 | deep vision | Accelerated learned perception |
| RT-1 | 2022 | robot transformer | Demonstrated broad multi-task policy scaling |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| KITTI | autonomous driving perception | relative pose error, AP | Standardized real mobile perception |
| NYU Depth V2 | indoor RGB-D | depth error, mIoU | Supported indoor geometry and semantics |
| ImageNet | visual pretraining | top-1 | Supplied transferable visual features, though not embodied supervision |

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

- [Radford et al., Learning Transferable Visual Models From Natural Language Supervision (CLIP), 2021](https://arxiv.org/abs/2103.00020)
- [Shridhar et al., CLIPort: What and Where Pathways for Robotic Manipulation, CoRL 2021](https://arxiv.org/abs/2109.12098)
- [Khandelwal et al., Simple but Effective: CLIP Embeddings for Embodied AI, CVPR 2022](https://arxiv.org/abs/2111.09888)
- [Ahn et al., Do As I Can, Not As I Say: Grounding Language in Robotic Affordances (SayCan), 2022](https://arxiv.org/abs/2204.01691)
- [Majumdar et al., Where Are We in the Search for an Artificial Visual Cortex for Embodied Intelligence? (VC-1), 2023](https://arxiv.org/abs/2303.18240)
- [Dasari et al., An Unbiased Look at Datasets for Visuo-Motor Pre-Training, CoRL 2023](https://arxiv.org/abs/2310.09289)
- [RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control, 2023](https://arxiv.org/abs/2307.15818)
- [Liu et al., OK-Robot: What Really Matters in Integrating Open-Knowledge Models for Robotics, 2024](https://arxiv.org/abs/2401.12202)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
