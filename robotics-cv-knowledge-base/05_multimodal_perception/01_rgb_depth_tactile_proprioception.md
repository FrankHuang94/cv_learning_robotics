# RGB Depth Tactile Proprioception

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** Vision is informative before contact, but touch, force, proprioception, depth, and language resolve ambiguities that RGB alone cannot observe. RGB Depth Tactile Proprioception must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Overview](00_overview.md), [Visuotactile Learning](02_visuotactile_learning.md), [Knowledge Base Index](../INDEX.md)

## Overview

Multimodal fusion requires alignment in space, time, and semantics. Early fusion exposes cross-modal interactions but is sensitive to calibration and missing sensors; late fusion is modular but can discard fine correspondences; token-level fusion is flexible but computationally expensive. Tactile signals are local and contact-triggered, proprioception is high-rate but indirect, and language supplies task priors rather than physical truth. Robust systems model modality reliability and train with sensor dropout.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

Fusion should be reliability-aware rather than simple concatenation. RGB contributes texture and semantics; depth or LiDAR adds range; tactile and force reveal local contact; proprioception supplies kinematic context; IMU stabilizes motion estimation. Calibration, timestamp error, unequal sampling rates, and missing modalities can dominate network architecture. Training with modality dropout and explicit uncertainty is therefore essential.

## Topic Notes

### Three ways to sense force

RGB and depth are treated in [Depth, Stereo and RGB-D](../02_robot_perception_foundations/03_depth_stereo_rgbd.md). The contact signals are less familiar and are often confused with one another.

| Source | What it measures | Strength | Blind spot |
|---|---|---|---|
| Joint torque | Load on each joint; external force after subtracting a dynamics model | Covers the whole arm; built into some arms | Friction and model error; poor near singularities |
| Wrist force/torque sensor | Six-axis net wrench between flange and tool | Direct and fast | Squeezing force between fingers cancels out; contact location unknown |
| Fingertip tactile | Distribution of contact over the pad | Shape, shear, slip, internal grasp force | Contacts away from the pad |

With joint-torque sensing, the external wrench is estimated from the residual:

```math
\hat F_{ext} = (J^\top)^{+}\left(\tau_{meas} - M(q)\ddot q - C(q,\dot q)\dot q - g(q) - \tau_{fric}\right)
```

A wrist sensor needs a similar correction for the weight and acceleration of everything mounted beyond it.

Quality varies widely. The [UR5e datasheet](https://www.universal-robots.com/media/1807465/ur5e_e-series_datasheets_web.pdf) lists a built-in flange sensor with ±50 N range, ±3.5 N precision and ±4 N accuracy. A dedicated [ATI Nano17](https://www.ati-ia.com/products/ft/ft_models.aspx?id=Nano17) in its 12 N calibration resolves 1/320 N. The first can detect a collision. It cannot regulate a 1 N touch.

### Alignment in time

Typical rates are 1 kHz for [Franka joint data](https://frankarobotics.github.io/docs/overview.html), 100-400 Hz for magnetic skin, 25-60 Hz for optical tactile sensors, 30 Hz for cameras and 5-20 Hz for policies. Two calculations show why this matters:

- At a hand speed of 0.5 m/s, a 40 ms offset between image and pose is a 20 mm position error.
- With a contact stiffness of 10 N/mm and an approach speed of 20 mm/s, force grows by 20 N within one 100 ms policy step.

[UMI](https://arxiv.org/abs/2402.10329) measured this directly. The same trained tossing policy succeeded in 105 of 120 trials (87.5%) with latency matching and in 69 of 120 (57.5%) without it. Good practice follows from that result:

- timestamp at the sensor, not at the subscriber;
- measure the latency of every stream and align to the slowest one;
- pass a window of high-rate force samples, since a single sample aliases;
- reproduce the same alignment at deployment.

### Turning non-visual signals into tokens

| Signal | Common encoding | Example |
|---|---|---|
| Joint or end-effector state | Linear projection to a token | [pi0](https://arxiv.org/abs/2410.24164) |
| Joint or end-effector state | Discretized and written as text tokens | [pi0.5](https://arxiv.org/abs/2504.16054) |
| Joint or end-effector state | MLP and cross-attention to 16 tokens, the same count as for images | [HPT](https://arxiv.org/abs/2409.20537) |
| External joint torque | Separate force encoder, then cross-attention | [FACTR](https://arxiv.org/abs/2502.17432) |
| Optical tactile image | Pretrained vision transformer, or PCA of marker motion | [Sparsh](https://arxiv.org/abs/2410.24090), [RDP](https://arxiv.org/abs/2503.02881) |
| Taxel grid | 3D points in the camera frame, using forward kinematics | [3D-ViTac](https://arxiv.org/abs/2410.24091) |
| Contact audio | Mel spectrogram treated as an image | [See, Hear, and Feel](https://arxiv.org/abs/2212.03858) |

A state vector that becomes one token competes with hundreds of image tokens. Token count, input scale and learning rate all affect whether the network uses it.

### Policies that ignore touch

*Modality laziness* ([Du et al., 2023](https://arxiv.org/abs/2305.01233)) means that joint training stops learning features from the harder modality once the easier one reduces the loss. *Modality competition* ([Huang et al., 2022](https://arxiv.org/abs/2203.12221)) is a proof that jointly trained late-fusion networks can learn only a subset of the modalities. Robot data makes this worse, because force stays near zero for most of an episode.

- **FACTR, recovery in bimanual box lifting, unseen objects:** vision only 4/30, vision plus joint torque 16/30, the same inputs with a curriculum that blurs images early in training 27/30.
- **[Policy Consensus](https://arxiv.org/abs/2509.23468), picking a marker hidden in a bag:** RGB only 35%, RGB and tactile concatenated 5%, separate policies combined with learned weights 65%. Adding touch the simple way was worse than leaving it out.

### Policies that lean on proprioception

The opposite shortcut is also common. Joint state correlates strongly with the next action, so a policy can replay a trajectory without looking. This is a case of [causal confusion](https://arxiv.org/abs/1905.11979).

- [Octo](https://arxiv.org/abs/2405.12213) reports that policies trained with proprioception "seemed generally worse".
- [robomimic](https://arxiv.org/abs/2108.03298) found that adding end-effector velocity and joint information caused a 49-88% relative drop for low-dimensional agents. Image-based agents were more tolerant.
- [State-free policies](https://arxiv.org/abs/2509.18644) improved from 0% to 85% when the table height changed and from 6% to 64% under horizontal shifts. They relied on relative end-effector actions and two wide-angle wrist cameras, so the result does not transfer to a setup where the cameras miss the target.

### Defaults and open questions

- Start with gripper width and end-effector pose, relative actions, and no joint velocities.
- Blur, mask or drop images during training so that the contact signal carries some of the loss.
- Give contact signals their own encoder and a correction loop above 20 Hz.
- Check use by swapping the signal between episodes at test time.

Whether large, varied datasets remove the need for these measures is unresolved. Most evidence comes from single labs with 20-120 trials per condition.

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

For **RGB Depth Tactile Proprioception**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for RGB depth tactile proprioception, and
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
| CLIP | 2021 | vision-language model | Provides open-vocabulary semantic priors |
| GelSight | 2009 | tactile sensor | Captures high-resolution contact geometry |
| 3D-ViTac | 2024 | visuotactile policy | Fuses dense touch and vision in one 3D representation for bimanual manipulation |
| Grounding DINO | 2023 | open-set detector | Grounds free-form text in images |
| DINOv3 | 2025 | self-supervised backbone | Frozen dense features rival specialized models |
| SAM 3 | 2025 | concept segmentation | Segments and tracks every instance of a text or exemplar concept |
| Semi-Global Matching | 2008 | stereo | Strong classical dense correspondence |
| RAFT-Stereo | 2021 | learned stereo | Iterative high-accuracy disparity estimation |
| FoundationStereo | 2025 | stereo foundation model | Zero-shot stereo depth without per-domain fine-tuning |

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

- [FACTR: Force-Attending Curriculum Training for Contact-Rich Policy Learning, 2025](https://arxiv.org/abs/2502.17432)
- [Multi-Modal Manipulation via Multi-Modal Policy Consensus, 2025](https://arxiv.org/abs/2509.23468)
- [Do You Need Proprioceptive States in Visuomotor Policies?, 2025](https://arxiv.org/abs/2509.18644)
- [Causal Confusion in Imitation Learning, NeurIPS 2019](https://arxiv.org/abs/1905.11979)
- [On Uni-Modal Feature Learning in Supervised Multi-Modal Learning, ICML 2023](https://arxiv.org/abs/2305.01233)
- [Universal Manipulation Interface, RSS 2024](https://arxiv.org/abs/2402.10329)
- [Scaling Proprioceptive-Visual Learning with Heterogeneous Pre-trained Transformers, NeurIPS 2024](https://arxiv.org/abs/2409.20537)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
