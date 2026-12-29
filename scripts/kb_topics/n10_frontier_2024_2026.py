"""Topic notes and reading lists for 10_frontier_2024_2026."""

NOTES = {
    "00_state_of_the_field": r"""
### What this page tracks

This is a maturity map by task class. It asks what a robot can do dependably, what it can do under favorable conditions, and what it cannot do yet, and it names the evidence. The numbers come from papers, so they change slowly. News, funding and product releases are under Recent Developments and in [Industry Status 2026](08_industry_status_2026.md).

Evidence classes used below:

- **A:** operation at scale, with attempts and failures counted and published.
- **B:** controlled trials with a published protocol. **B+** means blind, multi-site or scored on a public evaluation server.
- **C:** a company figure without a protocol.
- **D:** a demonstration video.

The class measures how much is known about a result. Many impressive systems are only at C or D.

### What works reliably

| Task class | Evidence | Class | What makes it work |
|---|---|---|---|
| Driverless rides in a defined service area | [56.7 million rider-only miles](https://arxiv.org/abs/2505.01515) through January 2025, with 85% fewer serious-injury crashes than a human benchmark (95% interval 39-99%, Waymo's own study) | A | Restricted area, redundant sensors, years of failure data |
| Walking on rough ground | [ANYmal](https://arxiv.org/abs/2201.08117) finished a 2.2 km mountain hike without a fall | B | Accurate joint sensing, training in simulation, ability to ignore a wrong terrain map |
| Localization and mapping in mostly static scenes | [ORB-SLAM3](https://arxiv.org/abs/2007.11898) averages 3.6 cm error on EuRoC drone sequences with stereo and IMU | B | Texture, calibration, synchronized sensors |
| Picking varied rigid items from a bin | [AnyGrasp](https://arxiv.org/abs/2212.08333) cleared bins of over 300 unseen objects at 93.3% success and more than 900 picks per hour | B | Any stable grasp counts and a retry is cheap |
| Pose of rigid objects with a CAD model | In [BOP 2024](https://arxiv.org/abs/2504.02812) the best method for unseen objects came within 4% of the best 2023 method trained on its objects, at 24.9 s per image; a faster method needs 0.8 s | B+ | Known geometry, large synthetic training sets |

### What works under conditions

| Task class | Evidence | Class | Limiting condition |
|---|---|---|---|
| Stowing items into packed shelves | [Amazon](https://arxiv.org/abs/2505.04572) counted 100,000 attempts: 85.9% success, 4.8% defects, and 224 units per hour against 243 for people | A | Defect rate, thin and deformable items |
| Assembly with sub-millimeter clearance | [IndustReal](https://arxiv.org/abs/2305.17110): 83-99% over 600 trials. [HIL-SERL](https://arxiv.org/abs/2410.21845): near-perfect after 1-2.5 hours of on-robot training | B | One policy per part or task |
| Folding a crumpled garment | [SpeedFolding](https://arxiv.org/abs/2208.10552): 93% success, under 120 s on average | B | Flat table, clear view, one garment at a time |
| One skill in new rooms with new objects | [Lin et al.](https://arxiv.org/abs/2410.18647): about 90% after collecting in 32 environments | B | Data collection repeated for each skill |
| Fetching a named object in a home | [OK-Robot](https://arxiv.org/abs/2401.12202): 58.5% in ten homes, 82% after decluttering | B | Clutter, wrong object match, unreachable grasp |

### What does not work yet

- **Long household activities.** The winner of the 2025 BEHAVIOR Challenge earned [26% of the available credit](https://arxiv.org/abs/2512.06951) over 50 simulated tasks (B+).
- **New skills from an instruction alone.** In [RoboArena](https://arxiv.org/abs/2506.18123)'s blind multi-site trials, generalist policies handled pick-and-place far better than tool use, cloth, precise alignment or multi-step tasks (B+).
- **Several changes at once.** On [THE COLOSSEUM](https://arxiv.org/abs/2402.08191), combined changes in lighting, color, distractors and camera pose removed at least 75% of success (B, simulation with a real-world check).
- **Unattended work for a full shift by a general-purpose robot.** The most detailed intervention count found is Boston Dynamics' [one-week Atlas pilot](https://bostondynamics.com/blog/actions-and-agents-for-long-horizon-work/) in December 2026: about one intervention every 20 minutes at roughly half the required speed (C).

### Four variables that explain the table

1. **Price of a retry.** Bin picking tolerates a 7% miss rate because the next attempt takes seconds. A dropped plate does not.
2. **Whether the state can be measured.** Rigid objects and terrain have compact geometry. Cloth, food and cables do not.
3. **Whether simulation can supply the data.** It can for walking and rigid contact. It is weak for soft contact and household variety.
4. **Number of steps.** If step \(i\) succeeds with probability \(p_i\), and a failure is detected and repaired with probability \(r_i\), then for independent steps

\[
P_{\text{task}} = \prod_{i=1}^{n} \bigl( p_i + (1 - p_i)\, r_i \bigr).
\]

Ten steps at 95% give 60% without recovery. If 80% of failures are repaired, each step rises to 99% and the task to 90%. Recovery therefore buys as much as a fivefold cut in the raw failure rate, and it is the capability with the least published evidence.

### How much evidence a claim needs

Twenty successes in twenty trials are consistent with a true rate as low as 84% (95% Wilson interval). With no failures in \(n\) trials, the 95% upper bound on the failure rate is about \(3/n\), so claiming 99.9% needs roughly 3,000 clean trials. Laboratory papers rarely run more than a few hundred, so they can show that a method is better, but cannot show industrial reliability.

### Moving a task up the table

- **D to C:** state the number of attempts and the success rule.
- **C to B:** publish starting conditions, resets, interventions and every failure.
- **B to B+:** let someone else choose the objects and run the trials.
- **B+ to A:** run for months and publish failures per thousand attempts by cause.

### Settled and contested

Three findings are well supported: diversity of environments and objects matters more than the number of demonstrations, pretraining on many tasks lowers the data needed for a new one ([TRI's blind study](https://arxiv.org/abs/2507.05331) reports 3-5 times less), and learned policies lose much of their performance under visual shift. Two questions remain open: whether more data alone brings failure rates from 10% to 0.1%, or whether that needs reinforcement learning and explicit checks, and whether results from one laboratory's robot hold on another's. See [Major Debates](../00_scope_and_map/03_major_debates.md) and [Evaluation and Benchmarks](../07_data_simulation_and_training/08_evaluation_and_benchmarks.md).
""",
}

READING = {
    "00_state_of_the_field": [
        ("Robot Learning as an Empirical Science: Best Practices for Policy Evaluation, 2024", "https://arxiv.org/abs/2409.09491"),
        ("RoboArena: Distributed Real-World Evaluation of Generalist Robot Policies, 2025", "https://arxiv.org/abs/2506.18123"),
        ("A Careful Examination of Large Behavior Models for Multitask Dexterous Manipulation, 2025", "https://arxiv.org/abs/2507.05331"),
        ("Stow: Robotic Packing of Items into Fabric Pods, 2025", "https://arxiv.org/abs/2505.04572"),
        ("BOP Challenge 2024 on Model-Based and Model-Free 6D Object Pose Estimation, 2025", "https://arxiv.org/abs/2504.02812"),
        ("Comparison of Waymo Rider-Only Crash Rates by Crash Type to Human Benchmarks at 56.7 Million Miles, 2025", "https://arxiv.org/abs/2505.01515"),
        ("Task adaptation of Vision-Language-Action model: 1st Place Solution for the 2025 BEHAVIOR Challenge, 2025", "https://arxiv.org/abs/2512.06951"),
    ],
}
