# Major Labs and Companies

> **Last Updated:** 2026-12-29  
> **Level:** Intermediate  
> **Why It Matters for Robotics:** A research database is useful only if it distinguishes landmark evidence, reproducible resources, institutional incentives, and benchmark blind spots.  
> **Related Sections:** [Must Read Papers](01_must_read_papers.md), [Open Source Ecosystem](03_open_source_ecosystem.md), [Knowledge Base Index](../INDEX.md)

## Overview

Resources should be selected by the decision they enable. Dataset size alone hides environment diversity, operator diversity, failure coverage, action semantics, embodiment, sensor calibration, and licensing. Papers should be read with protocols and negative results, not only headline demonstrations. Lab and company maps should separate open publications from proprietary claims. Conferences provide different evidence cultures: CV venues emphasize perception metrics, robotics venues emphasize systems and hardware, and ML venues emphasize learning principles.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

### Academic groups

Leads and affiliations were checked on the groups' own pages on 2026-12-29. The list favors groups whose code, data or methods are widely reused. It is not a ranking.

| Group | Lead | Focus | Reused output or industry tie |
|---|---|---|---|
| [IRIS, Stanford](https://irislab.stanford.edu/) | Chelsea Finn | Robot learning at scale | Co-founder of Physical Intelligence |
| [REAL, Stanford](https://real.stanford.edu/) | Shuran Song | Manipulation, data collection devices | Diffusion Policy, UMI |
| [IPRL, Stanford](https://web.stanford.edu/~bohg/) | Jeannette Bohg | Perception and touch for manipulation | Interactive perception |
| [SVL, Stanford](https://svl.stanford.edu/) | Fei-Fei Li, Jiajun Wu and others | Scene and object understanding, simulation | BEHAVIOR, ObjectFolder |
| [RAIL, Berkeley](https://rail.eecs.berkeley.edu/) | Sergey Levine | Reinforcement and offline learning | BridgeData V2 |
| [Robot Locomotion Group, MIT](https://locomotion.csail.mit.edu/) | Russ Tedrake | Optimization-based planning and control | Drake |
| [Improbable AI, MIT](https://people.csail.mit.edu/pulkitag/) | Pulkit Agrawal | Dexterity, legged control | Co-founder of Eka Robotics |
| [SPARK, MIT](https://web.mit.edu/sparklab/) | Luca Carlone | Robust estimation, metric-semantic mapping | Certifiable perception, 3D scene graphs |
| [AirLab, CMU](https://theairlab.org/) | Sebastian Scherer | Field autonomy, learned SLAM | TartanAir, MAC-VO |
| [Pathak group, CMU](https://deepakpathak.com/) | Deepak Pathak | Sim-to-real, low-cost hands | LEAP Hand; CEO of Skild AI |
| [RPL, UT Austin](https://ut-austin-rpl.github.io/) | Yuke Zhu | Generalist robots, simulation | robosuite, RoboCasa; co-leads NVIDIA GEAR |
| [RSE, Washington](https://rse-lab.cs.washington.edu/) | Dieter Fox | State estimation, manipulation | PoseCNN and YCB-Video; also at Ai2 |
| [WEIRD, Washington](https://weirdlab.cs.washington.edu/) | Abhishek Gupta | Home manipulation, learning on real robots | Real-world reinforcement learning methods |
| [GRAIL, New York University](https://www.lerrelpinto.com/) | Lerrel Pinto | Affordable robots, touch, homes | AnySkin; also at Meta |
| [RoboPIL, Columbia](https://yunzhuli.github.io/) | Yunzhu Li | Learned dynamics, 3D interaction | Leads robotics at World Labs |
| [RSL, ETH Zurich](https://rsl.ethz.ch/) | Marco Hutter | Legged and field robots | legged_gym, elevation mapping |
| [ASL, ETH Zurich](https://asl.ethz.ch/) | Roland Siegwart | Mapping, drones, localization | EuRoC dataset |
| [Robot Vision, Imperial](https://www.doc.ic.ac.uk/~ajd/) | Andrew Davison | Real-time SLAM, neural maps | MonoSLAM line of work |
| [Robot Learning Lab, Imperial](https://www.imperial.ac.uk/robot-learning/) | Edward Johns | Learning from few demonstrations | In-context imitation |
| [Computer Vision Group, TU Munich](https://cvg.cit.tum.de/) | Daniel Cremers | Direct SLAM, 3D reconstruction | LSD-SLAM, TUM RGB-D |
| [H2T, Karlsruhe](https://h2t.iar.kit.edu/) | Tamim Asfour | Humanoids for human environments | ARMAR robot family |
| [MVIG, Shanghai Jiao Tong](https://www.mvig.org/) | Cewu Lu | Grasping, contact-rich data | GraspNet-1Billion, RH20T |
| [EPIC, Peking University](https://hughw19.github.io/) | He Wang | Dexterous grasping, synthetic data | DexGraspNet; founder and CTO of Galbot |
| [OpenDriveLab, Hong Kong](https://opendrivelab.com/) | Hongyang Li | Embodied AI and driving | AgiBot World |

The line between university and company has thinned. In this table alone, eight leads hold a role in a company or nonprofit lab. For a student this means fast access to hardware and compute, and also a higher chance that results stay unpublished or that the lead is part-time. Ask about both before joining.

### Corporate groups by strategy

| Strategy | Examples | What they publish | What to look for |
|---|---|---|---|
| Model vendor: sell or license the policy | Physical Intelligence, Skild AI, Google DeepMind robotics | Technical reports, videos; sometimes weights | Trial counts, unseen homes, third-party evaluation |
| Vertical integrator: own robot, model and data | Figure, Tesla, 1X | Videos, launch posts, few papers | Hours between interventions, paying customers |
| Platform supplier: sell compute and tools | NVIDIA | Open code, models, benchmarks | Whether results hold without their hardware |
| Robot maker: sell hardware | Unitree, AgiBot, Universal Robots, Franka | Data sheets, filings, some open models | Shipments by use case, SDK quality, spares |
| Industrial research lab | Toyota Research Institute, RAI Institute, Ai2 | Peer-reviewed papers, open data, careful trials | Method detail; usually the most reproducible |
| Operator: use robots in its own business | Amazon, BMW, logistics firms | Fleet counts, case studies | Tasks actually automated, downtime |

Financing, launches and shipments are in the status table of this note and in [industry status 2026](../10_frontier_2024_2026/08_industry_status_2026.md).

### Reading incentives

- **Who benefits if the number is believed?** A start-up raising money, a chip maker selling modules and a university group seeking citations each have a preferred metric. Ask for the metric they did not report.
- **Ladder of evidence**, weakest first: rendered or edited video, uncut video, technical report with trial counts, peer-reviewed paper, released code and weights, result reproduced by another group, paid deployment with intervention rates.
- **Open release is a strategy.** Hardware and compute sellers gain when models are free. Model vendors usually release an earlier generation. Check the date and the licence of the weights, not only of the code.
- **Benchmarks hosted by the winner** need a second source. Community arenas such as [RoboArena](https://robo-arena.github.io/) and [RoboChallenge](https://robochallenge.ai/) run policies on robots that the authors do not control.
- **Negative results** come mostly from academic and nonprofit labs. If a method is absent from later work by its own authors, that is informative.
- **Hiring and equipment** often reveal direction earlier than papers: tactile engineers, teleoperation operators, safety certification staff.

### Contested

Whether scaling needs a company is open. Industry holds most large proprietary demonstration sets and most training compute. Academic groups still originated much of what industry uses, including action chunking, diffusion policies, parallel-simulation locomotion and hand-held data collection.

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

For **Major Labs and Companies**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for major labs and companies, and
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

Company status on December 29, 2026. Funding figures are as reported at announcement.

| Organization | Focus | Latest milestones |
|--------------|-------|-------------------|
| Physical Intelligence | VLA foundation models | π0.7 (Apr 2026), API beta (Oct 2026), π1 (Dec 2026); reported round of $1.5B or more at $20.6B (Dec 2026, not announced by the company) |
| Google DeepMind | Gemini Robotics VLA and embodied reasoning | Gemini Robotics 2 (Jul 2026) and 2.5 (Nov 2026, partners only); partners include Apptronik, Boston Dynamics and Agile Robots |
| NVIDIA | Compute, simulation, GR00T, Cosmos | Cosmos 3 (May 2026), GR00T 2 and Isaac Lab 3.0 (autumn 2026); agreed to buy Hugging Face (Sep 2026, closing expected in the first half of 2027) |
| Figure AI | Humanoids and Helix | $39B valuation (Sep 2025); Helix 02 (Jan 2026); Figure 03 test at BMW ended, according to BMW (Oct 2026); fleet RL "The Loop" (Dec 2026) |
| Tesla | Optimus | Early production in Fremont (Oct 2026); outside deliveries targeted for around the end of 2027; V3 not yet shown |
| Boston Dynamics / Hyundai | Electric Atlas | Production Atlas (Jan 2026); Georgia plant pilot (Dec 2026); Rohit Prasad became CEO (Oct 2026) |
| Skild AI | One model for many robot bodies | About $1.4B at more than $14B (Jan 2026) |
| Generalist AI | Large-scale human-recorded manipulation data | GEN-1 (Apr 2026), GEN-1.6 (Dec 2026); reported $3B valuation (Aug 2026) |
| 1X | NEO home humanoid, world model | Preorders (Oct 2025); Hayward factory (Apr 2026); no announced home delivery by Dec 28, 2026 |
| Agility Robotics | Digit logistics humanoid | Nasdaq listing (Nov 5, 2026); negligible 2026 revenue expected |
| Apptronik | Apollo humanoid | $520M Series A extension (Feb 2026); GXO letter of intent for up to 1,000 units (Nov 2026) |
| Agile Robots | Industrial robots and humanoids | $500M at $8.5B (Nov 2026) |
| Unitree | Low-cost humanoids and quadrupeds | Shanghai listing (Aug 19, 2026); third-quarter revenue up 70%, net profit down 17.4% |
| AgiBot | Humanoids and GO-series models | GO-2 (Apr 2026); largest share of third-quarter 2026 shipments (Counterpoint); Hong Kong listing process started (Jul 2026) |
| UBTech | Walker S industrial humanoids | 1,079 full-size humanoids sold in 2025; Walker S3 (Nov 2026) |
| Toyota Research Institute | Large behavior models | LBM study (Jul 2025); Walden Robotics spun out under Russ Tedrake (Jul 2026) |
| Meta FAIR / AMI Labs | Latent world models | V-JEPA 2 (Jun 2025); AMI Labs $1.03B seed (Mar 2026) |
| OpenAI | General models applied to robots | Stand-alone robotics team dissolved (Nov 2026); GPT-Ada reported gains on internal robot tasks (Dec 2026) |
| Amazon | Warehouse automation | One million robots and DeepFleet (Jul 2025); FAR-1 manipulation model, said to run about 500 robots (Dec 2026) |
| Hugging Face | Open tooling | LeRobot v0.6.0 (Jul 2026); acquisition by NVIDIA pending |

Other notable moves:

- SoftBank's $5.375B purchase of ABB Robotics had not closed. China prohibited the acquisition of ABB's robotics business in China on November 4, 2026.
- Mobileye completed its purchase of Mentee Robotics in February 2026.
- SoftBank completed its purchase of the RAI Institute in November 2026.
- Microsoft entered robotics with Rho-alpha in January 2026.

**Sources:** [Figure Series C](https://www.figure.ai/news/series-c) · [Skild AI Series C](https://techcrunch.com/2026/01/14/robotic-software-maker-skild-ai-hits-14b-valuation/) · [TNW: Physical Intelligence round and pi1](https://thenextweb.com/news/physical-intelligence-1-5bn-20-6bn-valuation-pi1) · [Generalist valuation report](https://techcrunch.com/2026/08/25/robotics-startup-generalist-reaches-3b-valuation-sources-say/) · [Apptronik Series A extension](https://techcrunch.com/2026/02/11/humanoid-robot-startup-apptronik-has-now-raised-935m-at-a-5b-valuation/) · [AMI Labs seed](https://techcrunch.com/2026/03/09/yann-lecuns-ami-labs-raises-1-03-billion-to-build-world-models/) · [Agile Robots Series F](https://www.agile-robots.com/en/news/detail/physical-ai-leader-agile-robots-raises-500-million-series-f-funding/) · [Google DeepMind: Gemini Robotics 2.5](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence) · [OpenAI Voyager and GPT-Ada](https://openai.com/index/voyager/) · [Fortune: OpenAI robotics team reorganized](https://fortune.com/2026/11/13/openai-disbands-robotics-team-as-its-general-models-start-running-robots/) · [NVIDIA 8-K: Hugging Face acquisition](https://www.sec.gov/Archives/edgar/data/0001045810/000104581026000078/nvda-20260902.htm) · [ABB: update on Robotics divestment](https://resources.news.e.abb.com/attachments/published/140154/en-US/0A15DBC92198/20261105_Update_on_divestment_of_ABB_Robotics_EN.pdf) · [IEEE Spectrum: Walden Robotics, TRI spinout](https://spectrum.ieee.org/humanoid-robots-walden-robotics-toyota) · [Boston Dynamics: new CEO](https://bostondynamics.com/news/boston-dynamics-appoints-rohit-prasad-as-chief-executive-officer/) · [Microsoft Rho-alpha](https://www.microsoft.com/en-us/research/story/advancing-ai-for-the-physical-world/)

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

- [RoboArena: distributed real-world evaluation](https://robo-arena.github.io/)
- [RoboChallenge: online real-robot testing](https://robochallenge.ai/)
- [Toyota Research Institute, robotics](https://www.tri.global/our-work/robotics)
- [Ai2 robotics: open models, simulation and data](https://allenai.org/robotics)
- [Robotics and AI Institute](https://rai-inst.com/)
- [NVIDIA GEAR: Generalist Embodied Agent Research](https://research.nvidia.com/labs/gear/)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
