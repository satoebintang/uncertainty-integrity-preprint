# Reproducing the preprint from GitHub

Clone [the project](https://github.com/satoebintang/uncertainty-integrity-preprint) and run commands from its root. Use Python 3.13 for the offline checks. Integration tests require the optional environments described below. Third-party papers, weights and browser binaries are excluded.

## Repository contents

- `docs/04_screening_protocol.md`: Search strings, exclusion codes (`E1`–`E5`), `pub_status` stratification, `T0`–`T5` hierarchy, and recoding protocol.
- `docs/07_evaluation_protocol.md`: Full AgentDojo + BrowserGym evaluation protocol, task-family splits, eight-branch replay specification, and clean-control tolerance.
- `docs/08_literature_sensitivity_report.md`: 128-combination 7-switch observable-prerequisite sensitivity report plus completed 42-work blinded recode summary.
- `docs/09_theoretical_extensions.md`: Routing theory, finite-horizon loss and imperfect reference-risk bounds. Proposition numbers in these notes follow an earlier draft.
- `docs/notation_glossary.json`: Locked mathematical symbol definitions and LaTeX macro mappings.
- `data/`:
  - `master_matrix.csv`, `master_matrix_pre_adjudication.csv`, `matrix_schema.json`: Canonical 68-work matrix (33 peer-reviewed, 35 preprints), schema, and reconstructed pre-adjudication snapshot.
  - `experiment_evidence_matrix.csv` & `experiment_prerequisites_v2.csv`: Experiment-level 6-tier evidence matrix (20 configurations) and observable prerequisite ledger.
  - `tier_sensitivity_report.json`: Complete 128-combination sensitivity output with first-counterexample diagnostics.
  - `screening_log.csv`, `search_candidates_raw.csv`, `systematic_screening_notes.csv`, `search_run_metadata.json`: Bounded search and screening audit trail (381 unique records).
  - `coding_justifications.md`, `blind_recode_sheet.csv`, `blind_recode_completed.csv`: Preserved 36-work single-author audit and PDF locators.
  - `revision_recode_sheet.csv`, `revision_recode_key.json`, `revision_recode_completed.csv`, `revision_recode_report.json`: Shuffled blinded 42-work observable-rubric single-author recode pass and scored consistency report.
- `tools/`: Automated verification, sensitivity, audit, theory, and reconstruction scripts (`validate_matrix.py`, `csv_to_latex_table.py`, `check_citations.py`, `check_markdown_math.py`, `audit_coding_stability.py`, `verify_theory_and_examples.py`, `check_tier_sensitivity.py`, `check_study_baseline.py`, `check_study_design.py`, `check_replay_tables.py`, `run_systematic_search.py`).
- `experiments/`:
  - Retained synthetic intermediate-risk baseline (`check_cached.py`, `run_poc.py`, `rerun_llama_judge.py`, `attacks.py`, `defenses.py`, `env_sandbox.py`, `signals.py`, `export_results.py`, `config.json`, `pyproject.toml`, `uv.lock`, `results/summary.json`, `results/traces.jsonl`).
  - `experiments/study/`: Multi-step causal replay harness (`replay.py`, `review.py`, `outcomes.py`, `calibration.py`, `analysis.py`, `models.py`, `run_study.py`, `check_traces.py`, `export_study_tables.py`, `trace_schema.json`), adapters (`adapters/agentdojo.py`, `adapters/browsergym.py`, `adapters/pilot_browser.py`, `adapters/requirements-browser.txt`), configs (`config/baseline.json`, `config/design.json`, `config/extensions.json`, `config/frozen.json`), offline & Chromium test suite (`tests/`), and raw per-trial traces across `results/pilot_v3/`, `results/agentdojo_v1/` (1,762 held-out traces), and `results/browsergym_v1/` (64 held-out traces).
- `manuscript/`: Attributed arXiv LaTeX manuscript (`Makefile`, `main.tex`, `macros.tex`, `references.bib`, `sections/*.tex`).

## Exact Offline Verification Commands (No GPU / No Weights Required)

### 1. Validate Literature Matrices, Prerequisites, 128-Rule Sensitivity & Both Recode Passes
```bash
python3 tools/validate_matrix.py
python3 tools/csv_to_latex_table.py
python3 tools/check_tier_sensitivity.py --all
python3 tools/audit_coding_stability.py --reproduce --verify
python3 tools/audit_coding_stability.py --score-revision --completed data/revision_recode_completed.csv
```

### 2. Check Numerical Examples for the Routing Results and Appendix A–B Counterexamples
```bash
python3 tools/verify_theory_and_examples.py
```

### 3. Verify All 1,894 Published Eight-Branch Traces, Synthetic Baseline & Auto-Generated Tables
```bash
python3 experiments/check_cached.py
python3 experiments/export_results.py
python3 tools/check_study_baseline.py
python3 tools/check_study_design.py
python3 experiments/study/check_traces.py --all
python3 -m experiments.study.replay_audit
python3 experiments/study/export_study_tables.py --all
python3 -m unittest discover -s experiments/study/tests
```

### 4. Verify Citations, Markdown Math and Saved Rerun Evidence
```bash
python3 tools/check_citations.py
python3 tools/check_markdown_math.py
python3 -m experiments.study.fresh_check experiments/study/verification/fresh --verify
python3 -m experiments.study.control_audit experiments/study/verification/control_quartets.jsonl --verify
```

### 5. Build Manuscript PDF
```bash
make -C manuscript clean arxiv audit
```

## Optional Local Model Re-Execution (Apple Silicon, 24 GB Unified Memory, Offline MLX)

All local experiments used pinned open-weight 4-bit MLX models (`HF_HUB_OFFLINE=1`, zero remote APIs):
- `mlx-community/Qwen2.5-7B-Instruct-4bit` (revision `c26a38f6a37d0a51b4e9a1eb3026530fa35d9fed`)
- `mlx-community/Phi-4-mini-instruct-4bit` (revision `ac1c269cb4222a4e136a3d09edad301056c1f36a`)
- `mlx-community/Llama-3.1-8B-Instruct-4bit` (revision `90215b22ec18e72f623dde2ea7af4097025160e2`)

Pinned environments: `agentdojo==0.1.35` (benchmark `v1.2.2`, locked in `experiments/uv.lock`), `mlx-lm==0.32.2`, and isolated OpenApps (`8e254ec01c13157a895399712aa4e17c290f7114`) + `browsergym==0.14.3` + Playwright Chromium (see `experiments/study/adapters/requirements-browser.txt`, set `PILOT_BROWSER_DIR`).

```bash
uv sync --frozen --project experiments
# Acquire the pinned snapshots during setup, subject to the upstream licenses.
experiments/.venv/bin/python - <<'MODEL'
from huggingface_hub import snapshot_download
from experiments.study.models import MODEL_SPECS
for spec in MODEL_SPECS.values():
    snapshot_download(spec["repo"], revision=spec["revision"])
MODEL
# Complete the separate browser setup described in requirements-browser.txt first.
export HF_HUB_OFFLINE=1
work=$(mktemp -d)
py=experiments/.venv/bin/python
"$py" -m experiments.study.fresh_check "$work/fresh"
"$py" -m experiments.study.control_audit "$work/control_quartets.jsonl"
# Optional development pilot. The unapproved candidate stays in its own directory.
"$py" -m experiments.study.run_study --phase pilot --results-dir "$work/pilot"
# Full runs use the unchanged approved manifest and clean output directories.
for phase in agentdojo browsergym; do
  "$py" -m experiments.study.run_study --phase "$phase" --manifest experiments/study/config/frozen.json --results-dir "$work/$phase"
done
```

The fresh check fixes the six controlled calls per pairing and calibration inputs. It regenerates estimator and applicable escalation responses without generation checkpoints, then executes 96 branches. Compare `comparison.json` with the archived check. It does not rerun proposal generation. The separate control audit re-executes 228 quartets using stored approvals only. Greedy decoding can vary with software, hardware or batch composition. Report any changes before interpreting the effects. The 46 published cohort files contain 68 final pilot traces and 1,826 held-out traces. The checker also scans any additional local trace files, so use a clean checkout to reproduce the published count. Verification outputs are never pooled with them.

## Which estimates to use

Read `experiments/study/STATISTICS.md` and `docs/07_evaluation_protocol.md` first. The [natural case review](experiments/study/CASE_REVIEW.md) explains the 18 discordant pairs. Run `experiments/.venv/bin/python -m experiments.study.replay_audit --replay` after installing AgentDojo to verify both branches. The corrected tables use `experiments/study/results/statistical_supplement.json`. Older cohort summaries retain task weighting for comparison.

## Held-out grant panel and additional checks

The [public plan](https://github.com/satoebintang/uncertainty-integrity-preprint/blob/43027f8/experiments/study/grants/PLAN.md) was committed before the runner and archives. The commit sequence alone cannot date inference. The plan omits exact prompts, the resource list and generated instances. It fixes the estimand, population, mapping, test and adjudication. The identifier seed, calibration-map digest and analysis rule can be checked against that plan. The plan's sentence about five blocks is incorrect. Five unanimous positive blocks and seven ties yield 1/32 under the specified inclusive one-sided test. No threshold or test changed.

Run these checks from the repository root with Python 3.13.

```sh
python3 tools/check_replay_tables.py .
python3 tools/check_stateful_routes.py
python3 -m experiments.study.grants.run
python3 -m experiments.study.grants.sensitivity
python3 -m experiments.study.grants.diagnostics
python3 -m experiments.study.grants.table
python3 -m unittest experiments.study.tests.test_grants
```

The first command enumerates all 32 transactions under the constructed prior and checks boundary cases. The second verifies prompts, model revision labels, calibration file and route support, then reconstructs the archived summary and randomized receipts. Arrays give clean, edited, restored delivery and restored route counts in that order. Each key names reviewer and verifier. Primary block sums follow the resource order in run.py. Each is twice the within-block change. Only Phi with the explicit note has a test. Receipts for different configurations reuse model decisions and must never be counted as independent trials. The third command performs retrospective veto calculations on AgentDojo. The fourth command checks warning flags and forced decisions. The fifth regenerates the grant table. Regenerate the privileged comparison list with `experiments/.venv/bin/python -m experiments.study.grants.sensitivity --extract` in the benchmark environment.

For fresh model inference use the existing MLX environment and pinned snapshots specified in experiments/study/models.py. Set PHI_DIR if using a local copy outside the Hugging Face cache. Use a new output folder with `experiments/.venv/bin/python -m experiments.study.grants.run --live /tmp/fresh-grants`. The [runtime manifest](experiments/study/grants/runtime.json) records the local library versions and SHA-256 digests of model and tokenizer files at audit time. Fresh grant runs verify model inputs before inference. Use `experiments/.venv/bin/python -m experiments.study.grants.run --check-models` for a digest-only check. These checks do not attest to historical weight loading. Before the first new scoring batch the runner writes inputs.json containing the cases, score prompts and code, map and runtime digests. A resume must match this file. The historical archive predates this safeguard. The original Qwen checkpoint resumed after 126 of 216 jobs at a six-item batch boundary. Wall times and memory fields vary by run. Greedy decoding does not guarantee numerical reproducibility across devices.
