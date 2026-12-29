# How to Update This Database

> **Last Updated:** 2026-12-29  
> **Level:** Foundational  
> **Why It Matters for Robotics:** Research notes need explicit definitions, reading order, update rules, and falsifiable questions to remain useful as the field changes.  
> **Related Sections:** [Reading Path for PhD Student](01_reading_path_for_phd_student.md), [Research Questions Backlog](03_research_questions_backlog.md), [Knowledge Base Index](../INDEX.md)

## Overview

A living survey should separate stable foundations from frontier claims, record source dates, distinguish author-reported from independently reproduced results, and connect every benchmark to a robotics capability. Terminology must expose hidden assumptions: 'generalization' needs a specified axis; 'world model' needs a prediction target and action conditioning; 'real time' needs measured end-to-end latency; and 'open world' needs a failure and abstention protocol.

The robotics-first question is not whether a model can describe an image, but whether it can maintain the right state for intervention. Relevant state includes pose, free space, articulation, support, containment, material, contact, uncertainty, and expected change under action. Because actions alter observations, perception and control form a coupled dynamical system. This makes calibration, temporal consistency, recovery, and out-of-distribution detection first-class research concerns.

## Topic Notes

Every file under `robotics-cv-knowledge-base/` and `Chinese translation/` is generated. A change made directly in those folders is lost at the next build. Edit the Python sources in `scripts/`, then rebuild both editions. The builders use only the standard library, so any recent Python 3 works.

### Where each kind of content lives

| Content | English source | Chinese source |
|---|---|---|
| List of notes and their order | `STRUCTURE` in `build_kb.py` | `kb_zh/titles.py` |
| Text shared by a directory: importance, core paragraph, formal problem | `DOMAIN` and `DOMAIN_FORMALISM` in `build_kb.py` | `kb_zh/domain.py`, `kb_zh/formalism.py` |
| Topic teaching text and its reading list | `kb_topics/n<directory>.py` (`NOTES`, `READING`) | `kb_zh/topics/n<directory>.py` (`NOTES`) |
| Dated developments and their sources | `RECENT_UPDATES` and `RECENT_SOURCES` in `kb_recent.py` | `kb_zh/recent_a.py` to `recent_e.py` |
| Extra analysis for selected notes | `SPECIAL` and `VLA_DEEP_DIVES` in `build_kb.py` | `kb_zh/special_a.py` to `special_c.py`, `kb_zh/vla_deep_dives_a.py` and `_b.py` |
| Rows in the systems and datasets tables | `DOMAIN`, `TOPIC_SYSTEMS`, `TOPIC_DATASETS` in `build_kb.py` | `kb_zh/phrases.py` |
| Wording common to all notes | `note()` and `research_depth()` in `build_kb.py` | `kb_zh/templates.py` |
| README and index pages | `make_readme()` and `make_index()` in `build_kb.py` | `kb_zh/pages.py` |

The root `README.md` is written by hand. Reading links are shared by both editions, so they need no translation.

### How keys work

- `NOTES` and `READING` use the slug alone, such as `03_major_debates`, because the file name supplies the directory.
- `RECENT_UPDATES` and `RECENT_SOURCES` use `directory/slug`.
- `SPECIAL` uses the slug without a directory. The slug `00_overview` exists in several directories, so an entry under it would appear in all of them.
- `TOPIC_SYSTEMS` and `TOPIC_DATASETS` match any slug that contains the key. The key `pose` therefore reaches every slug with that string in it. Check where a new key lands.

### Add or change something

1. Choose the right place. A fact that will still be true in two years goes into the topic text. A dated event goes into `kb_recent.py` with a source.
2. Edit the English source and add the source link.
3. Set `UPDATED` in `build_kb.py` to the date on which the sources were checked.
4. Edit the matching Chinese entry, following the term table in `scripts/kb_zh/GLOSSARY.md`.
5. Build and audit:

```bash
python3 scripts/build_kb.py      # writes the English edition
python3 scripts/build_kb_zh.py   # writes the Chinese edition
python3 scripts/check_kb.py      # audits both; add --urls to test external links
```

The Chinese builder stops if a translated entry or a table phrase is missing. The audit goes further. It compares headings, table rows, list items, links and formulas between the two languages, and reports broken internal links, uneven tables, developments without sources, notes without topic text, and pages that are older than their sources. It exits with an error code when it finds a problem, so it can run before each commit. It cannot tell whether a claim is true or a translation is good.

To add a note, put its slug in `STRUCTURE`, add its title to `kb_zh/titles.py`, and write topic text in both languages. A new directory also needs `DOMAIN` and `DOMAIN_FORMALISM` entries and their translations.

### Writing rules that the builders depend on

- Write inline formulas between backslash-parenthesis delimiters, and display formulas between backslash-bracket delimiters on lines of their own. The builder converts both to the form that GitHub renders. Keep formulas with a vertical bar out of tables.
- Use third-level headings and below, because the template supplies the second level.
- Do not type two "less than" signs in a row. The Chinese builder uses them as placeholders.
- Link to other notes with relative paths, such as `../12_meta/00_research_glossary.md`.
- When the period covered by the recent developments changes, edit the section heading in `recent_updates()` in `build_kb.py` and in `kb_zh/recent.py`.

### Evidence labels

| Wording | Meaning | Minimum source |
|---|---|---|
| Stated without qualifier | Measured result in a paper, or a fact anyone can check | Paper, dataset page, standard or filing |
| "Preprint" | Not yet peer-reviewed | arXiv page |
| "Company-reported" | The number comes from the seller or developer | Company page, with date |
| "Reported" | Known only through secondary coverage | Named outlet, to be replaced by a primary source |
| "Unverified" | No adequate source found | Keep only if readers will meet the claim elsewhere |

The A to D classes in [State of the Field](../10_frontier_2024_2026/00_state_of_the_field.md) grade how a capability was tested. These labels grade where a sentence comes from. A claim can need both.

### Checklist for one entry

- Open the primary source. Confirm title, date, venue and each number on that page.
- Record the task, robot, sensors, number of trials, success rule, and whether people intervened.
- Say what was held out: objects, scenes, tasks or robots.
- Add one limitation that the authors state, or one that the protocol implies.
- Look for a result that contradicts the claim and link it.
- Update notes that the entry makes outdated, including the [glossary](00_research_glossary.md) if a new term appears.

### Update cadence

- **Monthly:** scan arXiv and company releases for the VLA, world-model and industry notes. Add only results that change a conclusion.
- **After ICRA, RSS, CVPR, IROS and CoRL:** replace preprint labels with venues, and refresh the datasets and papers notes.
- **Every quarter:** recheck each entry marked "reported" or "unverified", and run the audit with `--urls`.
- **Every year:** freeze the yearly frontier note, start the next one, and review the maturity tables and the [backlog](03_research_questions_backlog.md).

When evidence overturns a statement, correct the topic text and keep a dated line in the recent developments that says what changed and why.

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

A research note should encode an argument, not a bibliography. Its minimal
structure is: problem definition, assumptions, formal objective, evidence,
counter-evidence, failure modes, and falsifiable next experiments. Confidence
should be tied to source quality and replication status. Updating a note means
changing the claim graph when evidence changes, preserving dates and unresolved
contradictions rather than silently replacing old conclusions.

For **How to Update This Database**, the paper-level specification should name the random variables,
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

1. Which latent variables are necessary and sufficient for how to update this database, and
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

**December 2026 refresh**

- The claims added in October 2026 were rechecked, and most were traced to a primary source. A few product details, such as launch prices, were not rechecked. Wrong or overstated claims were corrected in place, and sources were added to each "Recent Developments" section.
- Developments from October 18 to December 29, 2026 were added. Ten notes gained their first "Recent Developments" section.
- 77 notes received their own "Topic Notes" section. Before this, most of them held only the shared template.
- Table rows from the June 2026 build were checked, and wrong years, metrics and descriptions were fixed.
- Formulas now use [delimiters that GitHub renders](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/writing-mathematical-expressions).

**Known limits**

- Some sites refuse automated reading, including Physical Intelligence's own site and several news agencies. Facts from them rest on arXiv versions or on named secondary coverage.
- Most performance figures are still reported by the developers themselves.

## Key Systems / Methods / Papers

| Name | Year | Type | Why It Matters |
|------|------|------|----------------|
| PRISMA 2020 | 2021 | review protocol | Provides transparent literature selection practices |
| Semantic Scholar | 2015 | literature graph | Supports citation tracing |
| Connected Papers | 2020 | discovery tool | Maps neighboring literature |
| Zotero | 2006 | reference manager | Maintains source metadata and snapshots |

These systems should not be read as a linear leaderboard. They make different assumptions about calibration, data access, action spaces, environment structure, and evaluation. The most useful comparison asks which assumptions remain valid in the target robot deployment.

## Benchmarks / Datasets / Evaluation

| Benchmark or Dataset | Task | Metric | Why It Matters |
|----------------------|------|--------|----------------|
| Database completion audit | coverage | files and sections complete | Prevents hollow scaffolding |
| Citation freshness audit | recency | age and source class | Flags unstable claims |
| Replication audit | evidence quality | independent confirmations | Separates demonstrations from established capability |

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

- [Robot Learning as an Empirical Science: Best Practices for Policy Evaluation, 2024](https://arxiv.org/abs/2409.09491)
- [arXiv API user manual](https://info.arxiv.org/help/api/user-manual.html)
- [Writing mathematical expressions (GitHub documentation)](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/writing-mathematical-expressions)
- [Probabilistic Robotics](https://mitpress.mit.edu/9780262201629/probabilistic-robotics/)
- [Modern Robotics](https://hades.mech.northwestern.edu/index.php/Modern_Robotics)
- [Annual Review of Control, Robotics, and Autonomous Systems](https://www.annualreviews.org/journal/control)
- [IEEE Robotics and Automation Letters](https://www.ieee-ras.org/publications/ra-l)
- [Robotics: Science and Systems proceedings](https://www.roboticsproceedings.org/)
- [CoRL 2025 proceedings](https://proceedings.mlr.press/v305/)
