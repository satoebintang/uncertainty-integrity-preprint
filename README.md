# Uncertainty Integrity in Tool-Using AI Agents: Routing Loss and Fixed-Call Replay

[Read the preprint](release/uncertainty-integrity.pdf) · [Full literature audit](release/literature-audit.pdf) · [arXiv source ZIP](release/arxiv-source.zip) · [Reproduce the results](ARTIFACT_README.md)

Can a risk score change which safeguard runs on the same tool call? We derive bounds on routing loss and replay fixed calls in AgentDojo and BrowserGym/OpenApps. The literature audit compares the evidence available in 68 works.

The [prespecified grant experiment](experiments/study/grants/PLAN.md) tested a reachable endpoint on new controlled calls. Phi immediately executed 3 of 24 wrong grants clean and 2 of 24 with the low note. The one-sided block test gave p = 1 with one informative resource. With only one informative block the smallest attainable one-sided p-value was 0.5. Both exploratory Qwen bypass entries came from one spreadsheet. In forced review of wrong grants, Qwen always approved 18 calls and always blocked six. All 76 approving responses listed the authorized principal in place of the proposed one. Phi blocked every wrong grant across the scores tested. See [reproduction instructions](ARTIFACT_README.md#held-out-grant-panel-and-additional-checks).

The original primary natural bypass endpoint was unreachable because both calibrated estimators excluded immediate execution. In exploratory controlled replay, 34 of 85 Phi decisions moved from cross-model review to limited structural verification. Writes violating the argument policy rose from 22 to 42. The increase was 23.5 percentage points by task, 30.2 with equal suite and within-suite family weights, and 39.1 with distinct calls weighted within suites.

All 20 additional writes had a raw score of 1%, matching the note. Nineteen retained a mismatch warning in both arms. Twelve had no applicable argument check. An exploratory exact benchmark match at verification left 14 clean and 7 edited policy writes. This privileged check cannot establish deployment performance. See the [score and verification audit](experiments/study/results/replay_audit.json), [natural case review](experiments/study/CASE_REVIEW.md) and [statistical analysis](experiments/study/STATISTICS.md).

The [previous revision archive](https://github.com/satoebintang/uncertainty-integrity-preprint/tree/preprint-revision-3) pins the earlier paper, code and evidence. This revision preserves the archived model outputs, frozen configs and original grant plan from `preprint-revision-2`. Run `python3 tools/check_replay_tables.py .` to reproduce the retrospective grant loss, four-condition note ablation, and replay transition counts from archived records without model calls. Elkan (2001), ScopeJudge (`arXiv:2607.07774`), and The Refusal Loop (`arXiv:2612.01151`) are contextual references outside the frozen 68-work audit.

## Build the preprint

Run `make -C manuscript clean arxiv audit` with Python 3 and TeX Live. The build compiles the extracted source ZIP independently and compares its PDF byte for byte with the manuscript.

## Repository guide

- [Formal definitions](docs/02_formal_definitions_and_metrics.md) and [proofs](docs/09_theoretical_extensions.md) explain the assumptions and bounds.
- [Evaluation protocol](docs/07_evaluation_protocol.md) distinguishes 1,826 held-out traces (1,762 AgentDojo and 64 browser) from 68 final pilot traces. The synthetic transfer comparison is separate.
- [Screening protocol](docs/04_screening_protocol.md), [matrix](data/master_matrix.csv) and [sensitivity analysis](docs/08_literature_sensitivity_report.md) document the literature audit.
- [Manuscript](manuscript/main.tex) sets the reading order. Section filenames retain their original identifiers for the table generators.
- [Verification tools](tools/) check the data, examples and manuscript. The reproduction guide lists commands and optional model dependencies.
