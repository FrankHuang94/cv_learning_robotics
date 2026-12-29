# Visuotactile Learning

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Vision is informative before contact, but touch, force, proprioception, depth, and language resolve ambiguities that RGB alone cannot observe. Visuotactile Learning must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [RGB Depth Tactile Proprioception](01_rgb_depth_tactile_proprioception.md), [Language Grounded Perception](03_language_grounded_perception.md), [Knowledge Base Index](../INDEX.md)

## Overview

Multimodal fusion requires alignment in space, time, and semantics. Early fusion exposes cross-modal interactions but is sensitive to calibration and missing sensors; late fusion is modular but can discard fine correspondences; token-level fusion is flexible but computationally expensive. Tactile signals are local and contact-triggered, proprioception is high-rate but indirect, and language supplies task priors rather than physical truth. Robust systems model modality reliability and train with sensor dropout.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

Fusion should be reliability-aware rather than simple concatenation. RGB contributes texture and semantics; depth or LiDAR adds range; tactile and force reveal local contact; proprioception supplies kinematic context; IMU stabilizes motion estimation. Calibration, timestamp error, unequal sampling rates, and missing modalities can dominate network architecture. Training with modality dropout and explicit uncertainty is therefore essential.

## Topic Notes

### Optical tactile sensors

A camera looks at the back of a soft, coated gel that is lit from several directions. Pressing an object into the gel tilts its surface and changes the shading. With a height map $`z=f(x,y)`$, [the GelSight model](https://www.mdpi.com/1424-8220/17/12/2762) is

```math
I(x,y) = R\left(\frac{\partial f}{\partial x}, \frac{\partial f}{\partial y}\right)
```

where $`R`$ is a per-sensor reflectance function with one channel per light colour. Pressing a ball of known size on the gel calibrates a lookup table for the inverse of $`R`$. Integrating the recovered gradients gives depth. Finger-sized versions resolve about 30-100 microns.

Printed markers add force information. Under normal load they spread outward, under shear they move together, and under in-plane torque they rotate. Their motion is roughly proportional to load, so marker flow is a direct input for control.

Slip follows from friction. A grasp holds while $`\lVert F_t\rVert \le \mu F_n`$. Before full slip, the rim of the contact starts to move while the centre still sticks, and the shear force stops growing. A controller that sees this can tighten the grip in time. [She et al.](https://arxiv.org/abs/1910.02860) used such feedback in a 60 Hz grip loop to follow a loose cable by touch.

### Sensor families

| Family | Output | Strength | Weakness |
|---|---|---|---|
| Optical: GelSight, [DIGIT](https://arxiv.org/abs/2005.14679) | Image; DIGIT gives 640×480 at 60 fps over 19×16 mm | Finest geometry; works with vision networks | Bulky, camera-rate, gel wears |
| Magnetic skin: [ReSkin](https://arxiv.org/abs/2111.00071), [AnySkin](https://arxiv.org/abs/2409.08276) | 15 values from five 3-axis magnetometers, up to 400 Hz | Thin, cheap, senses shear, replaceable skin | Little spatial detail; disturbed by nearby magnets and steel |
| Resistive taxel array: [3D-ViTac](https://arxiv.org/abs/2410.24091) | 16×16 pressure grid per pad, about 30 Hz | Flexible, covers large areas | Mainly normal force; needs per-pad calibration |
| Event-based optical: [Evetac](https://arxiv.org/abs/2312.01236) | Marker tracking at 1 kHz | Vibration up to 498 Hz, early slip cues | Research hardware |

### Where touch has been shown to help

| Task | Without touch | With touch | Source |
|---|---|---|---|
| Grasping 12 unseen objects, choosing grasps by predicted outcome | 80% | 94% | [Calandra et al., 2017](https://arxiv.org/abs/1710.05512) |
| Inserting a peg past bumps inside a box | 25% | 75%; 100% with audio too | [See, Hear, and Feel](https://arxiv.org/abs/2212.03858) |
| Plug insertion | 1.7 of 10 | 6.7 of 10 | [AnySkin](https://arxiv.org/abs/2409.08276) |
| Card swiping | 2.0 of 10 | 7.0 of 10 | [AnySkin](https://arxiv.org/abs/2409.08276) |
| Peeling (score from 0 to 1) | 0.44 | 0.90 with a fast tactile loop | [RDP](https://arxiv.org/abs/2503.02881) |

[NeuralFeels](https://arxiv.org/abs/2312.13469) fuses touch and vision to track objects in the hand. It reports a 4.7 mm average pose drift for novel objects and up to 94% better tracking than vision alone under heavy occlusion. The common factor in all of these tasks is occlusion or a tolerance finer than the camera can see. The sensor matters too: in the AnySkin study, a DIGIT raised plug insertion only to 2.3 of 10. Trial counts are small, and no shared benchmark compares methods across labs.

### Representation learning

Labels such as force and slip are expensive, so self-supervision is attractive. [Sparsh](https://arxiv.org/abs/2410.24090) pretrained on more than 460,000 tactile images. It reports a 95.1% average improvement over end-to-end models on its own benchmark when only 33-50% of the labels are used. [T3](https://arxiv.org/abs/2406.13640) trained sensor-specific encoders and a shared trunk on over 3 million samples from 13 sensors. On sub-millimetre insertion its success rate was 25% above encoders trained from scratch and 53% above no touch.

It is contested how much of this a policy needs. RDP found that a PCA of marker motion performed about as well as raw tactile images and tolerated gel damage and replacement better.

### Simulation

- **Rendering:** [Taxim](https://arxiv.org/abs/2109.04027) maps gel shape to images from calibration data and roughly halved the pixel error of an earlier simulator (mean absolute error 5.6 against 10.9 grey levels).
- **Speed:** [TacSL](https://arxiv.org/abs/2408.06506) simulates tactile images on the GPU, over 200 times faster than prior work according to its authors.
- **Transfer:** a TacSL peg-insertion policy succeeded in 67 of 81 real trials without fine-tuning. For object placement, feeding the difference from a no-contact image with colour augmentation gave 91.4%, against 27.2% without augmentation.
- **Coarsening:** [Qi et al.](https://arxiv.org/abs/2309.09979) reduced touch to a discrete contact location for in-hand rotation, which shrinks the gap at the cost of detail.

Normal indentation transfers well. Shear, stick-slip and gel ageing remain the weak points.

### Durability

Soft surfaces are consumables. [GelSlim](https://arxiv.org/abs/1803.00628) added a fabric skin and tracked its signal over more than 3,000 grasps. ReSkin's models stayed accurate beyond 50,000 interactions. Replacement is the harder issue, because a policy learns the quirks of one skin. After a swap, plug-insertion success with ReSkin fell by 43 percentage points, to the camera-only level. With AnySkin it fell by 13 points. Changing the skin took 12 seconds for AnySkin and 58 seconds for DIGIT.

### Sensible defaults

- Use an optical sensor for shape, texture or pose in the hand, and a magnetic skin for slip and insertion policies.
- Feed the difference from a no-contact reference image, taken again at every start.
- Record the skin's serial number and age with every episode, and train on several skins.
- Run tactile corrections above 20 Hz, outside the action chunk.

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

For **Visuotactile Learning**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for visuotactile learning, and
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

**Tactile sensing moved from research rigs toward products and foundation models.**

- **Representation learning**
  - Meta's Sparsh: self-supervised tactile representations.
  - Digit 360: a multimodal fingertip sensor announced in late 2024, with GelSight as manufacturer and distributor.
  - Sparsh-X (June 2025) fuses image, audio, motion and pressure signals from Digit 360. Its authors report 63% higher policy success than an end-to-end model using tactile images.
- **Commercial hardware and models**
  - Figure 03 added tactile fingertips.
  - Amazon's Vulcan stow-and-pick robot (May 2025) uses force and tactile sensing in production.
  - Microsoft's Rho-alpha (January 2026) adds tactile sensing to a VLA. According to secondary reporting, the tactile signal bypasses the vision-language backbone and is fused in the action expert.
- **Scaling preprints:** a cluster of 2026 preprints on visuo-tactile scaling has appeared, including visuo-tactile-language-action models and tactile world models. None had become a standard baseline by the end of 2026.

**Update: later 2025 and 2026**

- **Pretraining across sensors.** [LingBot-Touch](https://technology.robbyant.com/lingbot-touch) (November 2026) releases encoders trained on 4,983 hours from three sensor types.
- **Touch can hurt when it fails.** [RoboTouch](https://arxiv.org/abs/2612.24575) (December 2026, simulation) injected 14 kinds of tactile fault. Average success fell by 8.5-41.2%, and two of four models ended below their versions without touch.

**Sources:** [Sparsh](https://arxiv.org/abs/2410.24090) · [Digit 360 paper](https://arxiv.org/abs/2411.02479) · [Meta tactile release (GelSight, Wonik)](https://ai.meta.com/blog/fair-robotics-open-source/) · [Sparsh-X](https://arxiv.org/abs/2506.14754) · [Amazon Vulcan](https://www.aboutamazon.com/news/operations/amazon-vulcan-robot-pick-stow-touch) · [Microsoft Rho-alpha](https://www.microsoft.com/en-us/research/story/advancing-ai-for-the-physical-world/) · [Figure 03](https://www.figure.ai/news/introducing-figure-03) · [Heterogeneous Tactile Transformer](https://arxiv.org/abs/2606.29948) · [FTP-1](https://arxiv.org/abs/2606.13102)

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| CLIP | 2021 | vision-language model | Provides open-vocabulary semantic priors |
| GelSight | 2009 | tactile sensor | Captures high-resolution contact geometry |
| 3D-ViTac | 2024 | visuotactile policy | Fuses dense touch and vision in one 3D representation for bimanual manipulation |
| Grounding DINO | 2023 | open-set detector | Grounds free-form text in images |
| DINOv3 | 2025 | self-supervised backbone | Frozen dense features rival specialized models |
| SAM 3 | 2025 | concept segmentation | Segments and tracks every instance of a text or exemplar concept |
| GelSight | 2009 | tactile vision | High-resolution contact geometry |
| See to Touch | 2023 | visuotactile policy | Improves tactile dexterous policies with online RL on vision-based rewards |
| Sparsh | 2024 | tactile representation | Self-supervised touch encoders shared across vision-based tactile sensors |
| Reactive Diffusion Policy | 2025 | visuotactile policy | Slow latent diffusion plus fast tactile feedback for contact-rich tasks |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| Touch and Go | visuotactile learning | material classification and touch prediction | Pairs in-the-wild vision and touch |
| Ego4D | egocentric video | task-specific metrics | Provides first-person temporal priors |
| ObjectFolder 2.0 | multisensory objects | scale, contact, and shape error | Models vision, audio, and touch for 1,000 virtual objects |
| VisGel | vision-touch cross-modal prediction | contact-timing and deformation error | Paired visual and tactile observations |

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

- [GelSight: High-Resolution Robot Tactile Sensors for Estimating Geometry and Force, Sensors 2017](https://www.mdpi.com/1424-8220/17/12/2762)
- [The Feeling of Success: Does Touch Sensing Help Predict Grasp Outcomes?, CoRL 2017](https://arxiv.org/abs/1710.05512)
- [AnySkin: Plug-and-play Skin Sensing for Robotic Touch, 2024](https://arxiv.org/abs/2409.08276)
- [Sparsh: Self-supervised touch representations for vision-based tactile sensing, CoRL 2024](https://arxiv.org/abs/2410.24090)
- [Transferable Tactile Transformers (T3), CoRL 2024](https://arxiv.org/abs/2406.13640)
- [TacSL: A Library for Visuotactile Sensor Simulation and Learning, 2024](https://arxiv.org/abs/2408.06506)
- [Neural feels with neural fields: Visuo-tactile perception for in-hand manipulation, Science Robotics 2024](https://arxiv.org/abs/2312.13469)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
