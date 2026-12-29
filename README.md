# Computer Vision for Robotics Research Database

A PhD-level, robotics-first knowledge base on robot perception, embodied AI,
3D/4D spatial understanding, multimodal sensing, vision-language-action models,
world models, robot data, simulation, and closed-loop control.

**Last updated: 2026-12-29.** 97 research notes, in English and Simplified Chinese.

| Start here | English | 简体中文 |
|---|---|---|
| Index of all notes | [INDEX](robotics-cv-knowledge-base/INDEX.md) | [索引](Chinese%20translation/INDEX.md) |
| 24-week reading path, with a two-week investor version | [Reading path](robotics-cv-knowledge-base/12_meta/01_reading_path_for_phd_student.md) | [阅读路线](Chinese%20translation/12_meta/01_reading_path_for_phd_student.md) |
| Research frontier at the end of 2026 | [2026 frontier](robotics-cv-knowledge-base/10_frontier_2024_2026/03_2026_current_frontier.md) | [2026 年前沿](Chinese%20translation/10_frontier_2024_2026/03_2026_current_frontier.md) |
| Industry snapshot | [Industry status](robotics-cv-knowledge-base/10_frontier_2024_2026/08_industry_status_2026.md) | [产业现状](Chinese%20translation/10_frontier_2024_2026/08_industry_status_2026.md) |
| Terms | [Glossary](robotics-cv-knowledge-base/12_meta/00_research_glossary.md) | [术语表](Chinese%20translation/12_meta/00_research_glossary.md) |

## What a note contains

- Teaching material on its own topic: definitions, equations, numbers from cited papers, comparison tables, and default choices.
- Dated recent developments with links to sources, for the 45 notes on moving topics.
- A shared research-method template: problem formulation, experimental design, leakage controls, statistics, ablations, and a reproducibility checklist.
- Tables of reference systems and benchmarks, and a reading list.

Company-reported results are labelled as such. Most performance figures in this
field still come from the developers of the systems, so check the linked source
before relying on a number.

## Rebuild and check

Both editions are generated from the Python files in `scripts/`. Do not edit the
two output folders by hand; see
[How to Update This Database](robotics-cv-knowledge-base/12_meta/02_how_to_update_this_database.md).

```bash
python3 scripts/build_kb.py      # English edition
python3 scripts/build_kb_zh.py   # Simplified Chinese edition
python3 scripts/check_kb.py      # audit content, links, and translation parity
```
