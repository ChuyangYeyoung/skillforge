# Checking an AI recommendation · Chinese pilot

This pilot evaluated the optional exercises. The guided group verified 17 of 72 decisions and the open-review group verified 18 of 72. Feedback on a user's existing work has not been evaluated by this pilot. [Pilot results and examples](RESULTS.md) · [Per-case scores](pilot-scores.csv)

The trial compares the [guided exercise](../../skills/critical-thinking/exercises/zh/exercise-04-check-a-recommendation.zh.md) with an open review of the same recommendation, records and worked arithmetic. Both arms write an initial answer, inspect the record, receive a single follow-up question, write a revision and complete the [repair-desk case](../../skills/critical-thinking/exercises/zh/exercise-04-transfer.zh.md). In the guided arm, the return case comes before review. In the comparison arm it comes after review. The estimate applies to this combination of changes.

## What is measured

Twelve pairs of simulated Chinese learners share a background, item order, option order and endpoint sampling seeds within each pair. Each learner carries forward up to 45 characters of its own reflection. The next session receives that memory. The simulation compresses the waiting period and keeps the model weights fixed. Both arms get the same output budgets and all the original records. Run order is shuffled.

Six unfamiliar records ask for decisions about rates, medians, joint conditions or missing information. In each case the learner chooses a criterion before seeing the AI claim, chooses a source, then states a provisional decision and confidence. All six provisional answers are saved before that learner receives any final records. The final answer gives the calculated value(s), decision and confidence. Everyone sees the same records even when their source choice was poor.

The primary outcome is the fraction of cases with **both** a correct decision and all required numerical values (or an explicit missing value). A value may differ by at most 0.051 in the requested unit, allowing rounding to one decimal place. Goal and source selection, calculation, final decision alone, confidence and Brier loss are separate diagnostics. Brier loss is the mean squared difference between stated probability of a correct decision and observed correctness; lower is better. Goal and source recognition here are multiple-choice tasks. Use the open-ended exercise to observe someone defining their own criteria. The cases below have been used for development and should be replaced before a blinded human assessment.

## Reproduce on a model server

Use a private Ollama server with `qwen3.5:4b` already installed. The scoring and orchestration use the Python standard library. From the repository root:

```sh
python3 benchmarks/ai-verification/run.py --url http://127.0.0.1:11434 --output /tmp/skillforge-verification
```

The output contains per-stage prompts and answers, `scores.csv` and `results.json`. Use an empty directory for a new run; the same directory resumes existing answers. Scores are assigned by [comparing with the numerical key](scoring.py). Worked examples and grading instructions never appear in endpoint model calls. The [six retired test cases](cases.json) make the calculation auditable. The learner-facing worked solution appears only during training.

The paired difference is guided minus open review. The interval uses the 12 pair differences, the Student t critical value 2.201 and 11 degrees of freedom. Before running, we set a useful difference at one extra case per learner out of six and required a positive lower 95% bound for a positive signal. An upper bound below one extra case counts as below that target for this run. The interval describes variability across these synthetic pairs under the selected model and memory mechanism.

The [pre-run protocol](pilot-protocol.md) records the gate and the input file digests. To run the short scoring regressions independently of any model:

```sh
python3 -B -m unittest discover -s benchmarks/ai-verification -p test_scoring.py
```
