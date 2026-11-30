# Five judgments to practice when working with AI

An AI recommendation can read well while leaving the decision unresolved. These five skills help you locate the step that needs practice. [Start with the library funding decision](../skills/critical-thinking/exercises/exercise-04-check-a-recommendation.md)

| Skill | What a gap looks like | What to practice and keep |
| --- | --- | --- |
| Set a success criterion | You decide what counts as success after reading the AI's preferred answer. | Before reading the advice, write the decision, comparison and condition for success. Save that first sentence. |
| Notice missing context | A growth figure sounds convincing even though you cannot say who was counted. | Identify one missing condition, request a source that could settle it and explain how it could change the decision. |
| Verify and update | You suggest checking a number but end up quoting the AI again. | Read the original record, cite the source and show the calculation. Point to the fact that supports or overturns your first judgment. |
| Calibrate confidence | An explanation feels easy to follow, so you expect your own answer to be correct. | Record confidence before and after checking. Across several cases compare confidence with accuracy and revisit confident errors. |
| Transfer a skill independently | You understand the worked example but need a cue to begin a different problem. | A week later tackle an unfamiliar case first. Save what you checked independently and where you needed help before reviewing earlier work. |

**Choose one step for the next session.** If you found the right record but stood by a judgment it contradicted, practice changing a decision when the evidence changes. If you reached the right decision without checking a source, record the correct choice and the missing verification separately. Look for recurrence across independent tasks before calling something a persistent gap.

### Evidence behind the exercises

SkillForge uses these five dimensions for practice. The 4D framework covers delegation, description, discernment and diligence. Tankelevitch and colleagues describe the demands of setting goals, decomposing tasks, evaluating outputs and deciding when to rely on AI. [4D framework](https://www-cdn.anthropic.com/b383cf6baddbfc72fdf8b0ed533a518e2872d531.pdf) · [CHI 2024 paper](https://arxiv.org/abs/2312.10893)

In 9,830 multi-turn Claude conversations, users visibly identified missing context in 20.3% and questioned reasoning in 15.8%. Checks performed outside the conversation were unobserved. A survey of 319 knowledge workers separately documented self-reported shifts toward verifying information and overseeing the final product. [AI Fluency Index](https://academy.claude.com/tutorials/the-ai-fluency-index) · [Lee et al.](https://doi.org/10.1145/3706598.3713778)

In logical reasoning experiments, participants using AI overestimated their performance. In a randomized study of developers learning an unfamiliar Python library, the AI-assisted group averaged 50% on a subsequent independent quiz and the hand-coding group 67%. A field experiment in high-school mathematics also found lower unassisted scores after practice with a general-purpose AI tutor. These task-specific results motivate measuring confidence and unaided performance separately. [Fernandes et al.](https://doi.org/10.1016/j.chb.2025.108779) · [Coding skills experiment](https://www.anthropic.com/research/AI-assistance-coding-skills) · [Bastani et al.](https://doi.org/10.1073/pnas.2422633122)

### Choose the next exercise from your answers

Finish both pages before opening this table.

<details>
<summary>Find one step to work on</summary>

| What appears in your answer | One thing to practice next |
| --- | --- |
| Your first rule was “fund it if more people came.” | Write the rate to compare and its threshold before opening the recommendation. |
| You wanted to check the claim but asked for the seat count. | Say who belongs in the denominator, then find the record that counts them. |
| You calculated equal attendance rates and still approved funding. | Connect the calculated difference, the funding condition and your decision in one sentence. |
| Over several cases, you were 90% confident but right about half the time. | Revisit one confident error and identify the evidence you overlooked. |
| You solved the workshop case but counted only closed tickets in the follow-up. | In another domain, identify the full population specified by the rule before opening the log. |

</details>

### How we tested it

In the [Chinese simulation benchmark](../benchmarks/ai-verification/README.md), a decision and the calculation supporting it are scored separately. This lets us count a correct recommendation reached with an incorrect denominator. The delayed exercise in this guide is intended for people; the model simulation tests the exercise and scoring under a compressed schedule.

The guided learners verified 17 of 72 new cases and the open-review learners verified 18 of 72. [Pilot results and examples](../benchmarks/ai-verification/RESULTS.md)
