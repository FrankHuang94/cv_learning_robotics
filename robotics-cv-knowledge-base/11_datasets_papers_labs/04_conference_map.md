# Conference Map

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** A research database is useful only if it distinguishes landmark evidence, reproducible resources, institutional incentives, and benchmark blind spots.  
> **Related Sections:** [Open Source Ecosystem](03_open_source_ecosystem.md), [Knowledge Base Index](../INDEX.md)

## Overview

Resources should be selected by the decision they enable. Dataset size alone hides environment diversity, operator diversity, failure coverage, action semantics, embodiment, sensor calibration, and licensing. Papers should be read with protocols and negative results, not only headline demonstrations. Lab and company maps should separate open publications from proprietary claims. Conferences provide different evidence cultures: CV venues emphasize perception metrics, robotics venues emphasize systems and hardware, and ML venues emphasize learning principles.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Conferences

Dates come from official pages opened on 2026-12-29. "Cycle" gives the usual deadline month and conference month.

| Venue | Focus | Cycle and next edition | Size and acceptance |
|---|---|---|---|
| [CVPR](https://cvpr.thecvf.com/Conferences/2027/Dates) | Computer vision; now lists embodied vision and physical AI | Nov to June. 2027: papers due 16 Nov 2026; Seattle, 20 to 24 June | 2026: 4,089 of 16,092, about 25% |
| [ICCV](https://iccv.thecvf.com/Conferences/2027/Dates) | Computer vision, odd years | Mar to Oct. 2027: enrollment 4 Mar, papers 11 Mar; Hong Kong, 3 to 7 Oct | not checked |
| [ECCV](https://eccv.ecva.net/) | Computer vision, even years | Mar to Sept. 2026 was in Malmö, 8 to 12 Sept; next in 2028 | not checked |
| [3DV](https://3dvconf.github.io/2027/) | 3D vision, small and single-track | Aug to spring. 2027: Thessaloniki, 6 to 9 Apr | not checked |
| [ICRA](https://2027.ieee-icra.org/) | All of robotics | Sept to May or June. 2027: papers were due 16 Sept 2026; Seoul, 24 to 28 May | 2026: 5,088 submissions; about 38% accepted (rate from a secondary source) |
| [IROS](https://2027.ieee-iros.org/) | All of robotics, systems and applications | Mar to Sept or Oct. 2027: Florence, 27 Sept to 1 Oct; paper deadline not posted | 2026: 1,900+ contributed papers |
| [RSS](https://roboticsconference.org/information/cfp/) | Robotics science | 2027: extended abstract 4 Dec 2026, final paper 16 Apr; Athens, 6 to 11 July | small; rate not published on the page |
| [CoRL](https://www.corl.org/) | Robot learning | May to Nov. 2026: Austin, 9 to 12 Nov; 2027 not announced there | 2026: 687 of 2,094, 33% (submission count from the organizers' social media post) |
| [Humanoids](https://2026.ieee-humanoids.org/) | Humanoid hardware, control, interaction | July to Nov or Dec. 2026: Santa Clara, 6 to 9 Dec; 2027 planned for Europe, Middle East or Africa | 2026: 130 of 338, 38.5% |
| [NeurIPS](https://neurips.cc/Conferences/2026) | Machine learning | May to Dec. 2027 page not online | 2025: 5,290 of 21,575, 24.5%; 30,709 submissions in 2026 |
| [ICML](https://icml.cc/Conferences/2027/Dates) | Machine learning | Jan to July or Aug. 2027: abstract 14 Jan, paper 22 Jan; Rio de Janeiro, 31 July to 6 Aug | 2026: 6,352 of 23,918, 26.6% (press) |
| [ICLR](https://iclr.cc/Conferences/2027/Dates) | Representation learning | Sept to Apr or May. 2027: papers were due 25 Sept 2026; San Francisco, 26 to 30 Apr | 2026: 5,357 of 19,525, 27% |

### Journals

| Journal | Character | Timing |
|---|---|---|
| [RA-L](https://www.ieee-ras.org/publications/ra-l/) | Short papers; accepted ones can be presented at ICRA, IROS and other RAS conferences | Rolling; final decision within six months |
| [T-RO](https://www.ieee-ras.org/publications/t-ro/) | Full-length, complete methods with theory or thorough experiments | Rolling; conference presentation option |
| [IJRR](https://journals.sagepub.com/home/ijr) | Long, archival papers and dataset papers such as KITTI and EuRoC | Rolling |
| [Science Robotics](https://www.science.org/journal/scirobotics) | Results of broad interest with strong demonstrations | Rolling, editor screening first |

### What reviewers expect

- **CVPR, ICCV, ECCV, 3DV.** A clear technical idea, comparison on public benchmarks, ablations. CVPR's reviewer guidelines state that failing to beat the best number is not in itself a reason to reject. Real robot runs help and are rarely required. A robotics claim without closed-loop evidence is a common reason for a low score from robotics reviewers.
- **ICRA, IROS, RA-L.** A working system or a method validated on hardware, honest baselines, and a video. Incremental but solid work is accepted.
- **RSS.** A scientific claim about robots, supported by analysis or decisive experiments. The 2027 process is new. Authors submit a six-page extended abstract, and invited papers receive a written list of required additions. The call says papers will not be rejected for negative experimental results.
- **CoRL.** Learning plus a core robotics problem. The 2026 call encourages real-robot experiments or convincing evidence that simulation results transfer, and requires a limitations section. Submissions without a robotics focus are returned without review.
- **NeurIPS, ICML, ICLR.** A general learning insight, several environments, seeds and statistics. Simulation is accepted. A pure robot system fits poorly.
- **Humanoids (the conference).** Hardware detail, balance and whole-body control, human-robot interaction. Good exposure for platform papers.
- **T-RO, IJRR.** Completeness: proofs or extensive trials, comparison with several methods, long-term tests.
- **Science Robotics.** A capability not shown before, with quantitative evidence that non-specialists can follow.

### Planning a year

The deadlines form a chain: ICRA and ICLR in September, CVPR in November, RSS in December, ICML in January, IROS and ICCV in March, NeurIPS and CoRL in May, 3DV in August. Two practical consequences:

1. **Work backward from robot time.** A real-robot study with several hundred trials and two baselines needs weeks of uninterrupted hardware access. Fix that window before choosing the venue.
2. **Have a second venue in mind.** An ICRA rejection arrives at the end of January, in time for IROS. A CVPR rejection arrives at the end of February, in time for ICCV. A CoRL rejection arrives around the ICRA deadline. None of these venues allows the same paper to be under review elsewhere at the same time.

RA-L fits projects that finish between deadlines, because it runs all year and still gives a conference talk.

### Following without attending

Papers are free for CVPR and ICCV through the CVF site, for CoRL and ICML in the Proceedings of Machine Learning Research, for ICLR on OpenReview (with reviews), and for RSS on its proceedings site. Reading the reviews of ten accepted and ten rejected ICLR papers is the fastest way to learn how reviewers argue.

### Contested

Submission counts have grown so quickly that acceptance is noisy. NeurIPS submissions rose 42% in one year and CoRL's nearly tripled. Preprints, code and videos now spread results before review. For careers a few complete, reproducible papers weigh more in robotics than a long list. For investors an acceptance says that a claim was checked by a few volunteers, which is weaker than an independent reproduction.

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

For **Conference Map**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for conference map, and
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

**Awards and highlights, mid-2025 to July 2026**

- **CoRL 2025 (Seoul)**
  - Best Papers: UniFP (unified position and force control for legged loco-manipulation) and Fabrica (dual-arm multi-part assembly).
  - Best Student Paper: VideoMimic (visual imitation for contextual humanoid control).
- **NeurIPS 2025:** hosted the first BEHAVIOR Challenge.
- **ICRA 2026 (Vienna)**
  - Best Conference Paper: OmniRetarget and SymSkill (two awards). OmniRetarget also won Best Paper on Robot Manipulation and Locomotion.
  - Best Paper on Robot Learning: "Do You Know Where Your Camera Is?"
- **CVPR 2026 (Denver)**
  - Best Paper: D4RT.
  - Best Student Paper: "Native and Compact Structured Latents for 3D Generation" (TRELLIS.2).
  - SAM 3D received an honorable mention.
  - The Embodied AI workshop took world models as its theme.
- **RSS 2025 (Los Angeles):** Outstanding Paper went to FEAST.
- **ICCV 2025:** the Marr Prize went to BrickGPT.
- **CVPR 2025:** Best Paper went to VGGT, a feed-forward multi-view geometry model. MegaSaM and Navigation World Models received honorable mentions.
- **RSS 2026 (Sydney)**
  - Outstanding Paper: FlashSAC (fast, stable off-policy RL for high-dimensional control).
  - Outstanding Systems Paper (in memory of Seth Teller): NeuralActuator. Outstanding Student Paper: Muninn.

**CoRL 2026 and NeurIPS 2026**

- **CoRL 2026 (Austin, November 9-12)**
  - Best Paper: SuperMimic, stated on the [first author's page](https://qiayuanl.github.io/). Best Student Paper: RoboTTT, stated on the [laboratory's publication list](https://ut-austin-rpl.github.io/publications/). The official page still listed only finalists on December 29.
  - The [official list](https://2026.corl.org/program/accepted-papers) has 687 accepted papers, with 21 orals and 72 spotlights.
  - It hosted the 2026 BEHAVIOR Challenge.
- **NeurIPS 2026 (December)**
  - [7,899 of 30,709 main-track submissions were accepted](https://blog.neurips.cc/2026/12/04/reflections-on-the-neurips-2026-main-track-review-process/). None of the five Best Papers is a robotics paper.
  - [HABIT](https://arxiv.org/abs/2606.31682), a manipulation dataset recorded with people present, was a runner-up in the Evaluations and Datasets track.

**Sources:** [CoRL 2025 awards](https://2025.corl.org/program/awards) · [ICRA Best Conference Paper Award (IEEE RAS)](https://www.ieee-ras.org/awards-recognition/conference-awards/ieee-icra-best-conference-paper-award/) · [ICRA Best Paper on Robot Learning (IEEE RAS)](https://www.ieee-ras.org/awards-recognition/conference-awards/ieee-icra-best-paper-award-on-robot-learning/) · [CVPR 2026 best papers](https://cvpr.thecvf.com/Conferences/2026/News/Best_Papers) · [CVPR 2025 best papers](https://cvpr.thecvf.com/Conferences/2025/News/Awards_Press) · [CVPR 2026 Embodied AI workshop](https://embodied-ai.org/cvpr2026/) · [RSS 2025 awards](https://roboticsconference.org/2025/program/awards/) · [RSS 2026 awards](https://roboticsconference.org/2026/program/awards/) · [ICCV Marr Prize list (CVF)](https://www.thecvf.com/?page_id=413) · [CoRL 2026](https://www.corl.org/)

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

- [CVPR 2026 reviewer guidelines](https://cvpr.thecvf.com/Conferences/2026/ReviewerGuidelines)
- [CoRL call for papers](https://www.corl.org/contributions/call-for-papers)
- [RSS 2027 call for papers (two-stage process)](https://roboticsconference.org/information/cfp/)
- [ICRA 2027 call for papers](https://2027.ieee-icra.org/contribute/call-for-icra-2027-papers-now-accepting-submissions/)
- [RA-L information for reviewers](https://www.ieee-ras.org/publications/ra-l/ra-l-information-for-reviewers/)
- [ICLR 2026 fact sheet](https://media.iclr.cc/Conferences/ICLR2026/ICLR2026_Fact_Sheet.pdf)
- [NeurIPS 2025 review process reflections](https://blog.neurips.cc/2025/09/30/reflections-on-the-2025-review-process-from-the-program-committee-chairs/)
- [CVPR 2026 closing news with submission statistics](https://cvpr.thecvf.com/Conferences/2026/News/Closing)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
