"""Topic notes for 06_vla_and_embodied_foundation_models (slugs 06, 08, 09 and 10)."""

NOTES = {
    "06_diffusion_policy_and_action_generation": r"""
An action decoder turns an observation embedding \(c\) into a chunk \(a\in\mathbb{R}^{H\times d}\) of future commands. The formal section below derives the diffusion objective. This section covers how to choose a decoder, which settings published systems use, and what usually breaks.

### Decoder families

Flow matching trains a velocity field along straight lines from noise \(\epsilon\) to data \(a\):
\[
x_\tau=\tau a+(1-\tau)\epsilon,\qquad
\mathcal{L}=\mathbb{E}\,\|v_\theta(x_\tau,\tau,c)-(a-\epsilon)\|^2.
\]
Sampling integrates \(v_\theta\) from \(\tau=0\) to \(\tau=1\) with a few Euler steps. DDIM reaches a similar step count by taking a deterministic, subsampled path through a trained diffusion model. Consistency and distilled policies compress that path to one to three passes. FAST applies a discrete cosine transform to the chunk, quantizes it and compresses it with byte-pair encoding, so a language model can predict actions as tokens.

| Family | Passes and reported latency | Several valid actions? | Training cost |
|---|---|---|---|
| Diffusion with DDIM | 100 training steps, 10 at inference: 0.1 s on an RTX 3080 (Diffusion Policy) | Yes | Stable loss; OpenVLA-OFT needed 100,000–250,000 steps |
| Flow matching | 10 Euler steps: 73 ms on an RTX 4090 (π0); 4 steps: 63.9 ms for 16 actions on an L40 (GR00T N1) | Yes | Similar to diffusion |
| Consistency or one-step distillation | 1–3 passes: 21 ms against 192 ms for DDIM on a laptop GPU (Consistency Policy) | Mostly; Consistency Policy drops on the hardest tasks | Needs a trained teacher; OneDP adds 2–10% |
| FAST tokens, autoregressive | 30–60 tokens: about 750 ms per one-second chunk, against 100 ms for π0 | Yes, by sampling | About 5 times fewer GPU-hours than π0 |
| L1 regression, parallel decoding | 1 pass: 73 ms on an A100 (OpenVLA-OFT) | No, it learns a median action | 50,000–150,000 steps in the same study |

The cleanest same-backbone comparison is in OpenVLA-OFT. On LIBERO-Long, a diffusion head reached 91.1% with 50 steps (1.9 s), 90.0% with 5 steps (0.23 s) and 0% with a single step. L1 regression reached 90.7% in 73 ms. Fewer sampling steps are safe down to about five; one step needs distillation.

### Is multimodality the reason generative decoders work?

This is contested. Diffusion Policy (2023) named multimodal action modelling as a main reason for its 46.9% average gain over earlier methods. "Much Ado About Noising" (December 2025) gave regression policies the same architectures on 28 behavior-cloning benchmarks. Regression matched flow on most of them, and flow led by more than 5% on only a handful of high-precision tasks. A two-step regression policy closed most of that gap. The practical reading is to choose by latency and convergence speed, and to pay for a generative head when demonstrations really contain conflicting strategies or the task needs insertion-level precision.

### Published chunk settings

| System | Predicted steps | Executed steps | Command rate |
|---|---|---|---|
| Diffusion Policy | 16 | 8 (6 on real Push-T) | 10 Hz, interpolated to 125 Hz |
| ACT on ALOHA | 100 | 1, averaged over overlapping chunks | 50 Hz |
| π0 | 50 | 16 at 20 Hz, 25 at 50 Hz | 20 or 50 Hz |
| OpenVLA-OFT | 8 (LIBERO), 25 (ALOHA) | The full chunk | 25 Hz on ALOHA |

In seconds these agree: most policies run 0.5–1 s open-loop and predict one to three times that. ACT rose from 1% success with \(k=1\) to 44% with \(k=100\) and then declined slightly. Diffusion Policy found 8 executed steps best on most tasks. Bidirectional Decoding (2024) explains the disagreement between studies: long chunks help when demonstrations contain pauses and other temporal dependencies, and short ones help when the scene is stochastic.

### Implementation mistakes that cost the most

- **Normalizing with the wrong statistics.** Diffusion samplers clip to \([-1,1]\), so mean-variance scaling makes part of the action range unreachable. Use per-dimension min-max scaling, or the 1st and 99th percentiles that FAST recommends when the data contain outliers. If actions are converted to relative form, recompute the statistics after the conversion.
- **Choosing the wrong reference frame.** *Absolute* targets need a consistent base frame. *Delta* actions, each relative to the previous one, accumulate error. *Chunk-relative* actions are all expressed relative to the pose at inference time. On UMI's cup task these scored 5/20, 16/20 and 20/20 respectively; the absolute result suffered from frame calibration error. ACT, with leader-follower joint data, found absolute joint targets better than deltas.
- **Regressing discontinuous rotations.** Quaternions and Euler angles have jumps that averaging cannot handle. The continuous 6D representation (first two columns of the rotation matrix) avoids this.
- **Applying temporal ensembling by default.** Averaging overlapping chunks gave ACT 3.3 points and hurt π0. If two chunks choose different sides of an obstacle, the average goes through it.
- **Ignoring latency.** Actions whose timestamps have already passed must be skipped. Turning off latency matching cut UMI's tossing success from 87.5% to 57.5%.

### A sensible default

For one task with 50–200 consistent demonstrations, train ACT or a small diffusion policy with about one second of open-loop execution. For fine-tuning a VLA, start from its native head, use 4–10 flow steps, and try an L1 head as a cheap baseline. For large-scale pretraining, tokens converge faster, and π0.5 combines both: FAST tokens in pretraining, then a flow head for deployment.
""",
    "08_levels_of_generalization": r"""
"Generalizes to unseen environments" can describe a moved cup or a new house. The ladder below is a teaching device for this note, built from the axes used in STAR-Gen, The Colosseum, LIBERO-Plus and the RT-2 and π0.5 evaluations. Each level adds one kind of novelty, and each has its own test. The trial minimums and the 2026 status column are this database's own judgement.

### A six-level ladder

| Level | What is new at test time | Test design | Typical status in 2026 |
|---|---|---|---|
| L0 | Nothing beyond reset noise | Training objects and poses, at least 50 trials | Solved for many tasks |
| L1 | Pose, lighting, distractors, camera | Change one factor at a time, then two together | Brittle to camera and start pose |
| L2 | Object instances of a known category | At least 10 held-out instances, varied size and shape | Good with 30 or more training objects |
| L3 | Whole scenes or buildings | At least 5 unseen rooms, no data from them | Reached for some pick, place and tidy tasks |
| L4 | Instructions, object-skill combinations | Same scene, several feasible commands | Weak; policies often ignore the command |
| L5 | A motion never demonstrated, or a new body | Verb or robot absent from all training data | Rare, mostly shown for simple motions |

The levels are not strictly ordered in difficulty. A policy can pass L3 and fail L1 if the wrist camera is remounted.

STAR-Gen (2025) gives the finer vocabulary. It splits perturbations into visual, semantic and behavioral, defines 22 axes from combinations of the three, and asks one practical question per axis: does the change alter only the input, or does it also require different motion? A new tablecloth is visual. "Put the carrot in the sink" in place of "on the plate" is semantic and behavioral. Behavioral novelty is the hardest because pretrained vision and language features cannot supply new motor commands.

### Published claims placed on the ladder

- **L1, simulation.** The Colosseum (RSS 2024) perturbed 20 tasks along 14 factors. Success of five models fell by 30–50% per factor and by at least 75% when factors were combined.
- **L1, simulation.** LIBERO-Plus (October 2025) moved OpenVLA-OFT from 97.1% to 59.7% with camera changes and to 37.2% with different robot initial states. π0 fell from 94.2% to 15.8% and 6.6%.
- **L2 and L3 for a single task.** Lin et al. (ICLR 2025) trained on 32 environments, each with one distinct object and 50 demonstrations. The policies reached about 90% success in new environments with new objects of the same category.
- **L3 for multi-stage tasks.** π0.5 (April 2025, company authors) was tested in three real homes absent from training. A model trained on 104 locations performed about as well as a control that had data from the test homes. The mobile-manipulation data behind it was about 400 hours, 2.4% of the first training phase.
- **L2 to L4 semantics.** RT-2 (CoRL 2023) averaged 62% on unseen objects, backgrounds and environments, against 32% for RT-1. Its authors state that it gained no new motions, so this is not an L5 result.
- **L4 across robots.** RT-2-X (55B) scored 75.8% on skills that its robot had never demonstrated but another robot in the mixture had. RT-2 scored 27.3%. Removing that robot's data gave 42.8%.

### Designing a test for one level

1. Write the base task and record its L0 score with the same operator, robot and day.
2. Perturb a single factor. Keep the others fixed, and photograph each initial state so that all policies face the same one.
3. Report the ratio of perturbed to base success as well as the raw score. A policy that falls from 95% to 60% and one that falls from 65% to 60% have different problems.
4. For L4, use commands that are all feasible in the same scene. If only one action is possible, success says nothing about language.
5. For L5, publish a search of the training data for the verb and the object pair. Overlap in a large mixture is the usual reason that a claimed L5 result is really L2.

BridgeV2-STAR in the STAR-Gen paper is a worked example, with 55 perturbed conditions covering 13 axes on a WidowX arm. With few trials per condition, individual cells are noisy, and the pattern across axes is what can be trusted.

### What is settled and what is not

Settled: scene and object diversity buys L2 and L3 far more efficiently than repeated demonstrations in one place, and scores from the training scenes do not predict L1.

Contested: whether web-pretrained language transfers to action at L4 without robot data that forces the policy to listen, and whether any L5 result survives a careful audit of training overlap. Evidence for the first is collected in [Language Conditioned Control](09_language_conditioned_control.md).
""",
    "09_language_conditioned_control": r"""
A language-conditioned policy \(\pi(a\mid o,\ell)\) must react differently to the same image when the instruction changes. Many trained policies do not. This section explains how language enters the network, why it gets ignored, how to detect that, and which interfaces make language useful.

### How language enters the network

| Mechanism | How it works | Used in | Main property |
|---|---|---|---|
| FiLM | An instruction embedding scales and shifts visual feature channels | BC-Z, RT-1, OpenVLA-OFT+ | Cheap; visual features depend on the command before the policy sees them |
| Cross-attention | Action tokens query text tokens | RDT-1B, GR00T N1 | Handles long text; image tokens can crowd it out |
| Joint token sequence | Text and image tokens share one transformer | RT-2, Octo, OpenVLA, π0 | Inherits VLM knowledge; attention to text is not guaranteed |
| Goal image or pointed pixel | Language is grounded by another model first | Octo goal images, Steerable Policies | Precise; needs a grounding stage |

FiLM computes \(\gamma(\ell)\odot F+\beta(\ell)\) for a feature map \(F\). RDT-1B alternates image and text cross-attention between layers because injecting both in every layer let the far more numerous image tokens overshadow the text.

### Evidence that policies ignore language

- **Blank instructions.** In [LIBERO-Plus](https://arxiv.org/abs/2510.13626) (2025), OpenVLA-OFT on the object suite performed almost as well with the instruction removed.
- **Nonsense instructions.** In [LIBERO-PRO](https://arxiv.org/abs/2510.03827) (2025), replacing the command with random characters left the trajectories nearly unchanged.
- **Counterfactual instructions.** LIBERO-CF (CoRL 2026) keeps the scene and asks for a different, feasible task. OpenVLA-OFT approached the requested object 4.7% of the time and performed the original training task 78.6% of the time. π0.5 was best among the baselines, with 30.8% grounding and 13.2% success.
- **Real robots.** [OpenVLA-OFT](https://arxiv.org/abs/2502.19645) without FiLM followed the instruction 33% of the time in two ALOHA tasks, which is what random choice among the options gives. With FiLM it had the best grounding of all systems tested.

The cause is in the data. If every training image of a closed drawer is paired with "open the drawer", the image alone predicts the action, and gradient descent has no reason to use \(\ell\). CAST calls this posterior collapse. Standard LIBERO scores rarely reveal it, because in most suites each scene layout belongs to one task. LIBERO-Goal, where one scene hosts ten goals, is the exception, and vision-only scores are lower there.

### Testing it

Fix the scene and run \(M\) instructions, all feasible. Record two numbers separately:

- the **grounding rate**, the fraction of trials in which the robot approaches the object or location named in the command;
- the **success rate**, the fraction in which it also completes the task.

Compare grounding with chance level \(1/M\), and add a blank-instruction control. A policy with high grounding and low success has a motor problem. A policy with high success on the training command and chance-level grounding has a language problem. Ten trials for each of four instructions already separates 25% from 80%.

### Fixes, from cheapest to most expensive

1. **Relabel existing data.** CAST asks a VLM what other instruction could apply at a given state and attaches matching atomic actions. It doubled success over the same VLA without relabeling, with no new robot data.
2. **Strengthen conditioning at inference.** Counterfactual Action Guidance runs a language-free branch and amplifies the difference between the two action predictions. On LIBERO-CF it raised π0.5 grounding by 9.7 points without training and by 15.5 with a separate vision-action model.
3. **Change the architecture.** Add FiLM or alternate the conditioning, as described above.
4. **Collect several tasks per scene.** BridgeData V2 did this deliberately. It is the most reliable fix, because it removes the shortcut at the source.

### Hierarchical interfaces

Long instructions are usually split. A high-level model reads the user's request and the image and emits a short command; a low-level policy executes it. The design choice is how fine the command is:

- **Skills** ("pick up the sponge"). [SayCan](https://arxiv.org/abs/2204.01691) (2022) chose among a fixed skill list. Hi Robot (2025) uses a VLM to produce these commands and to react to interjections such as "leave it alone".
- **Language motions** ("move arm forward"). RT-H predicts them as an intermediate step. It beat RT-2 by 15% on diverse tasks, because dissimilar tasks share the same small motions.
- **Mixed levels.** Steerable Policies (2026) accept subtasks, motions and pixel coordinates, so the high-level model can choose the level that the low-level policy handles best.

Finer commands generalize better and are easier to correct, and they demand more calls to the high-level model.

### Corrections

Spoken corrections cost far less than teleoperated ones. YAY Robot reports gains from 15% to 50% on long bimanual tasks when a person gave live verbal corrections, and to 45% without the person after the high-level policy was fine-tuned on those corrections. RT-H fine-tuned on language-motion corrections beat RT-2 fine-tuned on teleoperated interventions by 50%. This works only if the low-level policy already obeys small commands, so pass the grounding test first.

### Default choice

Start from a pretrained VLA, collect at least two feasible tasks in every scene, log grounding separately from success, and add a VLM planner once single commands are followed reliably. How to split test conditions is covered in [Levels of Generalization](08_levels_of_generalization.md).
""",
    "10_embodiment_scaling_questions": r"""
Two claims are often merged. The first is that more robot data improves a policy. The second is that data from other robots improves a policy on this robot. The evidence for the first is strong and specific. The evidence for the second depends on model size, target-data size and how the action spaces are joined.

### What has been measured

| Study | Setup | Result | Limit |
|---|---|---|---|
| Open X-Embodiment (ICRA 2024) | 9 manipulators, 3,600 trials | RT-1-X beat the original single-robot methods by 50% on average on small datasets | On the large RT-1 dataset it fell to 73% from 92%; the 55B RT-2-X reached 91% |
| HPT (NeurIPS 2024) | 52 datasets, about 200,000 trajectories | Pretraining improved fine-tuned success by over 20% on unseen tasks | Scaling curves are validation loss, not robot success |
| CrossFormer (CoRL 2024) | 900,000 trajectories, 20 embodiments | 73% average, against 67% for single-robot training | Authors report no significant positive transfer |
| Lin et al. (ICLR 2025) | One robot, 40,000 demonstrations, 15,000 rollouts | Error follows a power law in the number of environments and objects | Single tasks, with a handheld gripper |
| Embodiment scaling (CoRL 2025) | About 1,000 generated legged robots | More bodies helped more than more data on few bodies | Locomotion with proprioception only |
| EgoScale (2026) | 20,854 hours of human video | Validation loss was log-linear in hours (\(R^2=0.998\)) and tracked robot scores | One group (NVIDIA-led), one recipe |

Three patterns are consistent across these results.

**Transfer helps where target data is scarce.** RT-1-X improved four of five small datasets and got worse on the two large ones. A larger model removed the penalty, so part of what looked like negative transfer was underfitting.

**Diversity beats repetition.** Lin et al. fit \(1-s=\beta N^{\alpha}\) with \(\alpha\lt 0\), where \(s\) is the normalized score and \(N\) the number of training environments or objects. Demonstrations per environment saturate at roughly 50. Their extrapolation says that 99% on the mouse-arrangement task would need 1,191 environment-object pairs, which shows how expensive the last points are. The legged-robot study found the same with bodies: with 5% of the bodies, adding trajectories stopped helping at about 20% of the available data.

**More embodiments are not always required.** "Is Diversity All You Need?" (2025, AgiBot World authors) pretrained the same model on one robot with consistent, high-quality data and on Open X-Embodiment, which already contained the test robots. With 125 fine-tuning samples per task the Open X-Embodiment model was slightly ahead. At 250 samples the two were level, and beyond that the single-robot model led. This conflicts with a simple reading of the Open X-Embodiment result. The two studies differ in data quality, collection protocol and model, so neither isolates embodiment count.

### How to join action spaces

| Strategy | Example | Advantage | Cost |
|---|---|---|---|
| Shared end-effector action | RT-X: 7 values, frames not aligned | Simple; one head | The same numbers mean different motions on different robots |
| Zero-padding to the largest robot | π0: 18 dimensions | No extra modules | Slot meaning is only a convention |
| Physically named slots | RDT-1B: 128 dimensions, unused ones flagged | Slots keep their units | Many empty dimensions |
| Per-embodiment encoders and heads | HPT stems, GR00T N1, CrossFormer's 4 heads | Any sensor or rate fits | A new robot needs a new head and data |
| Learned discrete actions | UniAct codebook, latent actions from video | Can use data without actions | The code may capture camera motion |

Padding or named slots work for arms with grippers. Separate heads are safer when the bodies differ in kind, such as an arm and a quadruped. Hands with different finger counts are the unsolved middle case; a common workaround is to retarget to fingertip or keypoint positions.

### Reading a scaling claim

- **Which metric is on the vertical axis?** Validation loss is smooth and easy to fit. Its link to success must be shown on robots, as EgoScale did, and it holds only within one recipe.
- **How many points support the exponent?** Lin et al. had six per curve and declined to fit an error floor for that reason.
- **What was held fixed?** If hours, tasks and robots all grow together, the curve describes a collection program and gives no advice on what to collect next.
- **Is the baseline tuned?** CrossFormer trained smaller models for the single-robot baseline to avoid overfitting. Comparing one large model on little data exaggerates transfer.

### Practical guidance

With a budget of a few hundred robot-hours on one platform, spend it on new rooms and objects, about 50 demonstrations each, and start from a checkpoint pretrained on several robots. Mix in another robot's data when it adds tasks or scenes you lack, and check the target robot alone after adding it. Data that shares the camera view and the controller type is the safest to add. [Yang et al. (2024)](https://arxiv.org/abs/2402.19432) even gained 20% on wrist-camera manipulation from indoor navigation data, and nothing from outdoor trail data. Dataset formats and conventions are compared in [Cross Embodiment Datasets](../07_data_simulation_and_training/03_cross_embodiment_datasets.md).
""",
}

READING = {
    "06_diffusion_policy_and_action_generation": [
        ("Diffusion Policy: Visuomotor Policy Learning via Action Diffusion, RSS 2023", "https://arxiv.org/abs/2303.04137"),
        ("Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware (ACT), RSS 2023", "https://arxiv.org/abs/2304.13705"),
        ("π0: A Vision-Language-Action Flow Model for General Robot Control, RSS 2025", "https://arxiv.org/abs/2410.24164"),
        ("FAST: Efficient Action Tokenization for Vision-Language-Action Models, RSS 2025", "https://arxiv.org/abs/2501.09747"),
        ("Fine-Tuning Vision-Language-Action Models: Optimizing Speed and Success, RSS 2025", "https://arxiv.org/abs/2502.19645"),
        ("Much Ado About Noising: Dispelling the Myths of Generative Robotic Control, arXiv 2025", "https://arxiv.org/abs/2512.01809"),
        ("One-Step Diffusion Policy: Fast Visuomotor Policies via Diffusion Distillation, arXiv 2024", "https://arxiv.org/abs/2410.21257"),
        ("Bidirectional Decoding: Improving Action Chunking via Guided Test-Time Sampling, arXiv 2024", "https://arxiv.org/abs/2408.17355"),
    ],
    "08_levels_of_generalization": [
        ("A Taxonomy for Evaluating Generalist Robot Manipulation Policies (STAR-Gen), RA-L 2025", "https://arxiv.org/abs/2503.01238"),
        ("THE COLOSSEUM: A Benchmark for Evaluating Generalization for Robotic Manipulation, RSS 2024", "https://arxiv.org/abs/2402.08191"),
        ("LIBERO-Plus: In-depth Robustness Analysis of Vision-Language-Action Models, arXiv 2025", "https://arxiv.org/abs/2510.13626"),
        ("Data Scaling Laws in Imitation Learning for Robotic Manipulation, ICLR 2025", "https://arxiv.org/abs/2410.18647"),
        ("π0.5: a Vision-Language-Action Model with Open-World Generalization, arXiv 2025", "https://arxiv.org/abs/2504.16054"),
        ("RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control, CoRL 2023", "https://arxiv.org/abs/2307.15818"),
    ],
    "09_language_conditioned_control": [
        ("FiLM: Visual Reasoning with a General Conditioning Layer, AAAI 2018", "https://arxiv.org/abs/1709.07871"),
        ("When Vision Overrides Language: Evaluating and Mitigating Counterfactual Failures in VLAs, CoRL 2026", "https://arxiv.org/abs/2602.17659"),
        ("CAST: Counterfactual Labels Improve Instruction Following in Vision-Language-Action Models, arXiv 2025", "https://arxiv.org/abs/2508.13446"),
        ("RT-H: Action Hierarchies Using Language, arXiv 2024", "https://arxiv.org/abs/2403.01823"),
        ("Hi Robot: Open-Ended Instruction Following with Hierarchical Vision-Language-Action Models, ICML 2025", "https://arxiv.org/abs/2502.19417"),
        ("Yell At Your Robot: Improving On-the-Fly from Language Corrections, RSS 2024", "https://arxiv.org/abs/2403.12910"),
        ("Steerable Vision-Language-Action Policies for Embodied Reasoning and Hierarchical Control, arXiv 2026", "https://arxiv.org/abs/2602.13193"),
    ],
    "10_embodiment_scaling_questions": [
        ("Open X-Embodiment: Robotic Learning Datasets and RT-X Models, ICRA 2024", "https://arxiv.org/abs/2310.08864"),
        ("Scaling Proprioceptive-Visual Learning with Heterogeneous Pre-trained Transformers (HPT), NeurIPS 2024", "https://arxiv.org/abs/2409.20537"),
        ("Scaling Cross-Embodied Learning: One Policy for Manipulation, Navigation, Locomotion and Aviation (CrossFormer), CoRL 2024", "https://arxiv.org/abs/2408.11812"),
        ("Data Scaling Laws in Imitation Learning for Robotic Manipulation, ICLR 2025", "https://arxiv.org/abs/2410.18647"),
        ("Is Diversity All You Need for Scalable Robotic Manipulation?, arXiv 2025", "https://arxiv.org/abs/2507.06219"),
        ("Towards Embodiment Scaling Laws in Robot Locomotion, CoRL 2025", "https://arxiv.org/abs/2505.05753"),
        ("RDT-1B: a Diffusion Foundation Model for Bimanual Manipulation, ICLR 2025", "https://arxiv.org/abs/2410.07864"),
        ("EgoScale: Scaling Dexterous Manipulation with Diverse Egocentric Human Data, arXiv 2026", "https://arxiv.org/abs/2602.16710"),
    ],
}
