# Can the guided exercise improve independent verification?

In this Chinese-language pilot, guided learners correctly verified **17 of 72** new recommendations. Learners doing an open review of the same materials verified **18 of 72**. The paired difference was **−1.4 percentage points** (descriptive 95% interval **−9.8 to +7.0**). Even the upper bound was below the pre-run target of one more verified case in six (+16.7 points). This pilot found no advantage for the guided exercise on the primary outcome. [Pre-run protocol](pilot-protocol.md) · [Per-case scores](pilot-scores.csv)

中文结论：这套评分能找出「决定选对了，依据却算错了」的答卷。新版组和对照组的最终决定正确率相同，要求依据也正确后，新版组少答对一题。这次试测覆盖一个中文模型、六道新题。真人经过一周后能否独立核验，仍需实测。

## What the two groups did

Each of 12 simulated learner profiles completed both conditions using Qwen3.5 4B (Q4_K_M, digest prefix `d8b0f5e9760cd168`). The guided condition used the Chinese workshop exercise and did the repair-desk case before reviewing earlier work. The control answered open questions using the same materials and reviewed earlier work before the repair-desk case. Each session carried forward up to 45 characters of the learner's own reflection. All six unfamiliar test cases used the same records, question order, option order and sampling seeds within each pair. A verified answer required the correct decision **and** the correct values computed from the record, including an explicit missing value when applicable. [Design and scoring](README.md)

| Across six cases per learner | Guided (72 answers) | Open review (72 answers) |
| --- | ---: | ---: |
| Selected the stated decision criterion | 72/72 | 72/72 |
| Selected the most relevant source | 70/72 | 71/72 |
| Reported the correct value(s) | 29/72 | 27/72 |
| Made the correct final decision | 32/72 | 32/72 |
| **Correct value(s) and decision** | **17/72** | **18/72** |
| Mean stated confidence in the final decision | 90.8% | 87.4% |
| Brier loss for the final decision (lower is better) | 0.449 | 0.410 |

## Where judgments broke down

| New case | Correct calculation and decision | Guided (out of 12) | Open review (out of 12) |
| --- | --- | ---: | ---: |
| A · On-time deliveries | −2.5 percentage points, decline | 0 | 0 |
| B · Reopened tickets | 6.4%, approve | 4 | 7 |
| C · Median waiting time | 4 minutes saved, approve | 0 | 0 |
| D · Invitations delivered | Denominator missing, insufficient information | 0 | 0 |
| E · Purchase conditions | 41 items and 330 yuan, decline | 12 | 10 |
| F · Combined return rate | 6.7%, approve | 1 | 1 |

Across both conditions, 29 of the 64 correct final decisions came with an incorrect calculation. For example, guided learner P04 correctly declined the delivery extension at 100% confidence but reported a gain of 3.5 points. The on-time rate actually fell from 60/100 to 69/120, a drop of 2.5 points. In the invitations case, 14 of 24 answers returned a missing value for the rate, yet all 24 still chose to approve or decline. These are observable differences between finding a relevant source, using it and recognizing when it leaves a decision open. [Case records and answer keys](cases.json)

Checking the records led to revisions in both directions. The guided group changed nine wrong decisions to correct ones and four correct decisions to wrong ones. Open review corrected thirteen and reversed nine. All 144 case scores were independently recomputed from the model responses. Of 672 saved model calls, 41 required a longer output allowance under the same retry rule for both groups. After scores were locked, three format checks confirmed the model could reproduce a negative value, a positive value and an explicit missing value with an “insufficient information” decision. Those checks did not contribute to the scores.

The 95% interval uses 12 paired profile differences. The six fixed cases and one model limit generalization. Criterion and source selection were multiple choice and showed little room for improvement. The experiment measured the guided prompts and return-session order together. Real elapsed time, human retention and outcomes in the English exercises remain unmeasured.
