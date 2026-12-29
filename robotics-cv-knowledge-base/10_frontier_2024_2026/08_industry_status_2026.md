# Industry Status 2026

> **Last Updated:** 2026-12-29  
> **Level:** Frontier  
> **Why It Matters for Robotics:** This is a very recent, rapidly changing area; claims here are dated and should be distinguished from independently reproduced evidence. Industry Status 2026 must be evaluated by its effect on physical decisions, not only by passive recognition accuracy.  
> **Related Sections:** [Future Roadmaps](07_future_roadmaps.md), [Knowledge Base Index](../INDEX.md)

> **Frontier note:** Very recent / subject to rapid change. Company-reported demonstrations are treated as evidence of a direction, not as independent proof of general capability.

## Overview

The frontier is converging on heterogeneous co-training, continuous action generators, hierarchical reasoning, cross-embodiment transfer, open-world semantics, and predictive scene models. Demonstrations have improved faster than standardized evaluation. Key unknowns include whether scaling curves persist outside curated setups, how much autonomy is present in company videos, whether learned policies recover from rare contact failures, and how reliability changes over hours rather than short episodes. 2026 evidence should therefore be read as provisional unless accompanied by methods, data, and repeatable tests.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

This snapshot is dated December 29, 2026. Funding amounts, capacities and performance figures are company-reported unless a filing, a government body or an independent source is named.

### Where the industry stands

- **Output grew several-fold.** Counterpoint counted more than [38,000 humanoids shipped in the first nine months of 2026](https://counterpointresearch.com/en/insights/global-humanoid-robot-shipments-top-16000-units-in-q3-2026-as-service). IDC expects [about 70,000 for the full year, against 18,000 in 2025](https://finance.jrj.com.cn/2026/12/27231059673138.shtml).
- **Most buyers are not factories.** IDC attributes [69% of first-half 2026 units](https://www.idc.com/resource-center/blog/%E5%8D%8A%E5%B9%B4%E5%87%BA%E8%B4%A7-2-5-%E4%B8%87%E5%8F%B0%EF%BC%8C%E5%90%8C%E6%AF%94%E5%A2%9E%E9%95%BF432-1%EF%BC%9A%E5%85%A8%E7%90%83%E4%BA%BA%E5%BD%A2%E6%9C%BA%E5%99%A8%E4%BA%BA%E5%95%86%E4%B8%9A/) to research and education, shows and exhibitions, and government data-collection centers. The share was 83.8% for all of 2025, so industrial, retail and logistics use is growing.
- **Factory evidence is thin and mostly from pilots.** The most detailed published figures come from Boston Dynamics' one-week Atlas pilot at Hyundai's Georgia plant: [98% of part sequences completed, about one intervention every 20 minutes, and roughly half the required speed](https://bostondynamics.com/blog/actions-and-agents-for-long-horizon-work/).
- **Capital is at a record.** No full-year total had been published by December 29, and the available counts use different definitions.

### Shipments: why the numbers disagree

| Period | Counterpoint | IDC | Omdia |
|---|---|---|---|
| 2025 | about 16,000 | 18,000 | 13,317 in January 2026; later cited at about 15,000 |
| First half of 2026 | more than 22,000 | nearly 25,000 | about 18,500 (Chinese makers only) |
| 2026 forecast | above 50,000 | about 70,000 | not found |

Analysts differ on whether wheeled-base robots count as humanoids and on whether they count production, shipments or deliveries. China's industry ministry reports production: [more than 40,000 units in the first half, with more than 100,000 expected for the year](https://www.bjnews.com.cn/detail/1792402526129647.html). Counterpoint's third-quarter shares were AgiBot 28.8%, Unitree 26.1%, UBTech 19.8%, Booster 5.3% and Galbot 5.0%.

### Deployments, separated by evidence

- **Paid commercial operation.** Agility reports more than 80,000 Digit operating hours, yet expects ["negligible" 2026 revenue against about $183M of expenses](https://www.therobotreport.com/agility-robotics-expects-183m-in-expenses-in-2026-with-negligible-revenue/). Its widely quoted $300M backlog is [one milestone-dependent contract with a related party](https://www.humanoidsdaily.com/news/agility-s-numbers-are-in-1-8m-in-sales-a-138m-loss-and-a-backlog-owed-to-an-insider). UBTech sold [1,079 full-size humanoids in 2025](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0331/2026033102607.pdf) and 921 in the first half of 2026.
- **Pilots and proofs of concept.** Atlas at Hyundai; Apptronik Apollo 2 on Mercedes-Benz lines, where Google DeepMind reports [96% pick-and-pack success](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence); and a conditional [GXO letter of intent for up to 1,000 Apollo robots](https://gxo.com/news_article/gxo-apptronik-expand-humanoid-robotics-partnership/).
- **A cautionary case.** A 2025 Figure 02 pilot at BMW's Spartanburg plant did support vehicle production, with one robot working at a time. BMW announced a Figure 03 project there in June 2026. In October it told Forbes that this project had been [a non-production test with two or three robots, that it had ended, and that no Figure robots were operating at the plant](https://www.forbes.com.au/news/innovation/brett-adcock-net-worth-figure-ai-humanoid-robots/).
- **Not yet delivered.** 1X had [announced no NEO home deliveries by December 28](https://www.humanoidsdaily.com/news/1x-neo-update-hints-bornich-christmas-present). Tesla says [Optimus production began in Fremont](https://assets-ir.tesla.com/tesla-contents/IR/TSLA-Q3-2026-Update.pdf), but [outside deliveries are targeted for around the end of 2027](https://electrek.co/2026/10/22/tesla-optimus-delivery-late-2027-hands-ai-problems/) and the V3 design has not been shown. XPeng plans to train IRON robots in its own stores in early 2027.

### Capital and public markets

- **Private rounds.**
  - Figure: more than $1B at $39B (September 2025).
  - Skild AI: about $1.4B at more than $14B (January 2026).
  - Physical Intelligence: a reported [$1.5B or more at $20.6B](https://thenextweb.com/news/physical-intelligence-1-5bn-20-6bn-valuation-pi1) (December 2026, not announced by the company).
  - Agile Robots: [$500M at $8.5B](https://www.agile-robots.com/en/news/detail/physical-ai-leader-agile-robots-raises-500-million-series-f-funding/) (November 2026).
  - NEURA Robotics: up to $1.4B, paid by milestone (June 2026).
  - Generalist AI: $400M at $2B, then [nearly $200M more at a reported $3B](https://techcrunch.com/2026/08/25/robotics-startup-generalist-reaches-3b-valuation-sources-say/) (August 2026).
  - Genesis AI: $500M at $3.5B (November 2026).
- **Funding totals.** Crunchbase counted [$18.8B up to about mid-June 2026](https://news.crunchbase.com/robotics/startup-venture-funding-surges-2026-data/), already above $15B for all of 2025, and [$9.9B in the third quarter alone](https://news.crunchbase.com/venture/q3-2026-us-china-robotics-startup-funding-jumps-physical-ai-push/) in a series that excludes defense. The two series cannot be added.
- **Listings.**
  - UBTech has traded in Hong Kong since December 2023.
  - Unitree listed in Shanghai on August 19, 2026 at 150.80 CNY and [closed its first day at 845 CNY](https://www.globaltimes.cn/page/202608/1368573.shtml). It traded near 682 CNY on December 29. Third-quarter revenue rose 70% while [net profit fell 17.4%](https://wincountry.com/2026/10/28/unitrees-q3-profit-down-17-4-on-year-in-test-for-chinas-robotics-sector/).
  - Agility [began trading on Nasdaq on November 5, 2026](https://www.agilityrobotics.com/content/agility-becomes-first-u-s-publicly-listed-pure-play-humanoid-robotics-company-begins-trading-today-on-nasdaq-as-aglt) after a SPAC merger that raised about $465M gross, less than the $600M or more first projected.
  - AgiBot started a Hong Kong listing process in July 2026 and had not listed by year end.
- **Acquisitions.**
  - NVIDIA agreed to buy [Hugging Face, the home of LeRobot](https://www.sec.gov/Archives/edgar/data/0001045810/000104581026000078/nvda-20260902.htm), with closing expected in the first half of 2027.
  - Mobileye [completed its purchase of Mentee Robotics](https://www.sec.gov/Archives/edgar/data/0001910139/000110465926047712/mbly-20260328x10q.htm) in February 2026.
  - SoftBank's $5.375B purchase of ABB Robotics is not closed: [China prohibited the acquisition of ABB's robotics business in China](https://group.softbank/en/news/press/20261106) on November 4, 2026.

### Model and platform suppliers

- **NVIDIA** presented [GR00T 2](https://research.nvidia.com/labs/gear/gr00t-2/) and Isaac Lab 3.0 at CoRL on November 9, 2026. As of December 29 the project page still listed the code as coming in December.
- **Google DeepMind** released Gemini Robotics 2.5 to partners on November 10, 2026.
- **Physical Intelligence** opened an API beta in October 2026 and released π1 on December 16.
- **OpenAI** [dissolved its stand-alone robotics team](https://fortune.com/2026/11/13/openai-disbands-robotics-team-as-its-general-models-start-running-robots/) in November 2026 and now reports robot control as a capability of its general models.
- **Compute costs rose.** The Jetson AGX Thor developer kit went [from $3,499 to $5,499 in July 2026](https://www.cnx-software.com/2026/07/22/nvidia-increases-the-price-of-jetson-modules-and-devkits-by-up-to-101/).

### Policy, trade and safety

- **United States.** Since July 28, 2026, [new foreign-made mobile robots, including humanoids and quadrupeds, need conditional approval](https://docs.fcc.gov/public/attachments/DOC-423682A1.txt) before the FCC will authorize them. Models that were already authorized are unaffected. Laboratories that rely on Unitree hardware should check the status of the exact model.
- **China.** Since December 29, 2026, [certain legged robots, high-torque joints and related software and technology need an export license](http://www.xinhuanet.com/fortune/20261130/f60cc97f4bca4de198c1aa3b063125aa/c.html). The industry ministry and eight other departments also issued [2026 guidelines for a humanoid standards system](https://global.chinadaily.com.cn/a/202612/22/WS6b29ca31e4b03ebf851a3a51.html). In November 2025 the state planning agency had [warned of a bubble among more than 150 humanoid companies](https://fortune.com/2025/11/28/china-warns-of-bubble-risks-in-booming-humanoid-robots-arena/).
- **Standards.** ISO 25785-1, for robots that must actively balance, is [still a committee draft](https://genorma.com/en/standards/iso-cd-25785-1). For conventional industrial robots, [ANSI/A3 R15.06-2025](https://www.therobotreport.com/now-available-full-403-page-ansi-a3-r15-06-2025-robot-safety-standard/) adopts ISO 10218:2025.

### Autonomous driving, the adjacent benchmark for scale

Waymo ended 2026 with [more than 925,000 rides a week, 15 cities and more than 7,000 vehicles](https://waymo.com/blog/2026/12/2026-year-in-review/), just short of its goal of one million. Tesla operates in eight markets in Texas and Florida and an [independent estimate based on its public counter exceeds 19 million unsupervised miles](https://teslanorth.com/2026/12/27/tesla-robotaxi-counter-19-million-estimated-miles/). Driving shows what mature deployment evidence looks like: miles, incidents and service area reported over years. Humanoid makers publish little of this kind.

### How to read claims in this industry

- Production, shipment, delivery and productive use are four different counts. Ask which one is quoted.
- Ask for the intervention rate and the speed relative to a human worker. A 98% completion rate at half speed with frequent prompts is a pilot result.
- Treat a letter of intent, a capacity target and a related-party order as different from customer revenue.
- Check who was present. BMW said Figure sent five to ten people to support one video shoot.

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

Frontier evidence should be represented as a set of dated claims
$`C=\{(c_i,s_i,t_i,r_i)\}`$, where $`s_i`$ is the source, $`t_i`$ the date, and
$`r_i`$ a reproducibility level. A peer-reviewed paper, an open checkpoint, a
company technical report, and a demonstration video provide different evidence.
They should not be collapsed into a single capability ranking. Claims about
generality require explicit train-test boundaries and claims about autonomy
require accounting for resets, interventions, remote operation, and selection.

For **Industry Status 2026**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for industry status 2026, and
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
| OpenVLA | 2024 | open VLA | Made VLA training and adaptation inspectable |
| pi0 | 2024 | flow VLA | Joined pretrained semantics with continuous action generation |
| Gemini Robotics | 2025 | VLA | Extended a multimodal model toward dexterous physical action |
| Helix | 2025 | humanoid VLA | Demonstrated asynchronous semantic and 200 Hz control |
| pi0.5 | 2025 | VLA | Targeted unseen-home generalization with heterogeneous co-training |
| pi\*0.6 (RECAP) | 2025 | RL-refined VLA | Advantage-conditioned RL from experience and interventions |
| Gemini Robotics 1.5 / 2 | 2025 | reasoner + VLA | Pairs an embodied-reasoning planner with a VLA; version 2 adds whole-body humanoid control |
| V-JEPA 2 | 2025 | latent world model | Self-supervised video model with action-conditioned planning |
| Helix 02 | 2026 | humanoid VLA | Adds a 1 kHz learned whole-body controller beneath the 200 Hz policy |
| Cosmos 3 | 2026 | world foundation model | Open model unifying physical reasoning, video generation, and actions |
| GR00T 2 | 2026 | world action model | Predicts future video and actions together across grippers, hands, and humanoids |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| SimplerEnv | VLA evaluation | real-to-sim correlation and success | Attempts scalable policy comparison |
| LIBERO | knowledge transfer | task success | Tests several generalization regimes |
| BEHAVIOR-1K | household activities | task and predicate success | Moves evaluation toward long-horizon physical state change |
| RoboArena | distributed real-robot evaluation | pairwise preference ranking | Crowd-sourced blind A/B comparisons of generalist policies |
| BEHAVIOR Challenge 2025 | long-horizon household tasks | partial-credit Q-score | Fifty full-length tasks expose the long-horizon gap |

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

- [Open X-Embodiment / RT-X](https://robotics-transformer-x.github.io/)
- [OpenVLA](https://openvla.github.io/)
- [Octo](https://octo-models.github.io/)
- [Physical Intelligence pi0](https://www.pi.website/blog/pi0)
- [Physical Intelligence pi0.5](https://www.pi.website/blog/pi05)
- [Figure Helix](https://www.figure.ai/news/helix)
- [Gemini Robotics](https://deepmind.google/blog/gemini-robotics-brings-ai-into-the-physical-world/)
- [NVIDIA GR00T](https://developer.nvidia.com/isaac/gr00t)
- [Physical Intelligence pi\*0.6 (RECAP)](https://arxiv.org/abs/2511.14759)
- [Gemini Robotics 1.5](https://deepmind.google/blog/gemini-robotics-15-brings-ai-agents-into-the-physical-world/)
- [V-JEPA 2](https://arxiv.org/abs/2506.09985)
- [RoboArena](https://arxiv.org/abs/2506.18123)
- [NVIDIA Cosmos](https://nvidianews.nvidia.com/news/nvidia-launches-cosmos-3-the-open-frontier-foundation-model-for-physical-ai)
- [NVIDIA GR00T 2](https://research.nvidia.com/labs/gear/gr00t-2/)
- [PhAIL real-robot benchmark](https://arxiv.org/abs/2612.16633)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
