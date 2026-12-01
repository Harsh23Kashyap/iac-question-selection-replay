# Protocol: does entropy ranking pick better specs than random selection on fixed Ambig-IaC pools?

## Status at registration

UNRUN. Locally frozen on 2026-12-01 by `results/freeze.json` (sha256 of this file, the runner and library code, the tests, the lockfiles and the released files the code imports). Nothing in the evaluation cohort has been generated, scored or looked at (`results/exposure-ledger.md`). Before the seal, only the 10-task development slice was used.

## Question

Paper: arXiv 2604.02382 v2 (Yang, Gruizenga, Miao, Kon, Guan, Barto, Chen). Its method ranks candidate disagreements by the entropy of the split they induce and takes axes in turn (Section 4, Appendix A.4). The paper never compares this ranking with random selection, and the released code selects at random (GAP.md, Weakness 1). Question: with the same candidate pool, the same answers and the same budget, does the entropy rule return a spec closer to the reference than random disagreement selection?

## Hypothesis

H1 (the paper's mechanism): on the same stored pool, with the same structural oracle and K = 5, the v2 entropy rule returns specs with a higher Structure score than uniform random disagreement selection. Outcomes that can be told apart are listed under Primary endpoint. The development slice (n = 10, not a result) pointed the other way: entropy rule 0.347, random 0.380, anchor 0.470.

## Data

- Ambig-IaC, 300 tasks, from github.com/agent4ops/ambig-iac at commit 25a5e29326a48fc76dad5d613477d65bf9e52084 (MIT; the tasks derive from IaC-Eval, CC BY 4.0). Digest over the 600 `plan.json` and `prompt.txt` files: 79d1443cbc106237c90830a5ab24f20506f1c1ff4e88bf78aa4b605b24934e90 (`environment/inputs.lock.json`).
- Request: `prompt.txt` (the rewritten, ambiguous request). Reference: the released `plan_to_spec(plan.json)`.
- Candidate pools: generated once per task by the runner and stored in `results/extension/pools/`.

## Evaluation cohort

- Rule (`src/clarify/cohort.py`): development slice = task ids that are multiples of 30 (10 tasks). Evaluation cohort = `sorted(random.Random(2604).sample(<the other 290 ids>, 100))`. Fixed before the seal; a unit test checks that it is deterministic and disjoint from the slice.
- The development slice was used before the seal for the baseline (BASELINE_FIDELITY.md) and the discriminating-power check (Analysis plan). It is not part of the cohort.

## Methods

1. GENERATE (Appendix A.2) with Qwen2.5-1.5B-Instruct, MLX 4-bit, commit 8b403126: anchor at temperature 0 with the released plain system prompt; 9 samples at temperature 0.7 with the released diversity prompt and the released "interpretation i of 10" user text (prompts read verbatim from `src/spec_generator.py` of the clone). Max 1,024 new tokens. MLX seeds: 1000 + task id for the anchor, 1001 + task id for the batch of 9.
2. Parse with the released rule (json.loads) plus a one-fence strip and a first-JSON-object fallback; coerce singleton-list addresses (Appendix C.2). Drop empty or unparseable candidates; deduplicate by resource-type multiset and type-level edge set; pool order = generation order, anchor first.
3. Score every pool member and the anchor once: Structure with the released `compute_ged` (30 s limit) on `normalize_spec` output; Res+Attr F1 implemented from Appendix C.4 (not in the release).
4. Replay (`src/clarify/replay.py`, no LLM): disagreements per Appendix A.3; each round asks one disagreement; the oracle answers from the reference (resource type present; type-level edge present; attribute value equal to the most common candidate value, with plan constants unwrapped); candidates on the other side are removed. Stop at K = 5, at fewer than 2 survivors, or when no disagreement is left. No regeneration. SELECT (undefined in the paper): first survivor in pool order.
5. Policies: `entropy_rr` (v2 reading: drop splits with entropy at or below 0.5 unless all would go, rank within axis by entropy, axis for round t is resources, topology, attributes in turn, skipping empty axes); `entropy_global` (entropy over all axes, the Table 7 ablation analogue); `random` (uniform over all disagreements, no floor, seeds 0 to 19, averaged per task); `anchor` (K = 0); `pool_mean` and `pool_best` (no questions; expectation and ceiling over pool members).

## Control

`random`: the strongest equally informed control. It sees the same pool, the same disagreements, the same oracle answers, the same budget and the same SELECT rule; only the choice of which disagreement to ask differs. Averaging 20 seeds per task gives its expected score. `anchor` is the no-question reference.

## Primary endpoint

Per-task paired difference d = Structure(`entropy_rr`) - Structure(`random`), averaged over the 100 cohort tasks. Numerical target: the paper's mechanism predicts d > 0. Decision (`src/clarify/analysis.py`, margin 0.02 on the 0 to 1 scale):
- tie: the whole 95% interval inside (-0.02, +0.02);
- supports H1: interval above 0;
- against H1: interval below 0;
- inconclusive: otherwise, or fewer than 30 discordant tasks.

## Analysis plan

- Independent unit: the task. The 20 random seeds are averaged within a task; no other clustering (one pool per task).
- Minimum detectable effect: development-slice SD of d = 0.105 (n = 10, a rough estimate). With n = 100, two-sided alpha 0.05 and 80% power, MDE = 2.8 x 0.105 / 10 = 0.029, about the size of the paper's question-only gain at K = 15 (2.76 points, Table 12).
- Discordant-pair floor: 30 tasks with d not equal to 0 (development slice: 9 of 10 discordant).
- Equivalence margin for a tie: 0.02 (below the smallest component effect the paper reports, 1.24 points in Table 7).
- Method: mean of d, paired bootstrap 95% percentile interval (10,000 resamples, numpy seed 20261201), Wilcoxon signed-rank on the non-zero differences (reported, not used for the decision).
- Seeds: generation 1000 + task id and 1001 + task id; random policy 0 to 19; cohort 2604; bootstrap 20261201.
- Discriminating-power check, done before the seal on the development slice (`results/baseline-dev/power-check.json`): mean Structure anchor 0.470, `entropy_rr` 0.347, `entropy_global` 0.320, `random` 0.380, pool mean 0.333, pool best 0.567. d = -0.033 (SD 0.105, 9 of 10 discordant); best minus mean 0.233 (10 of 10 discordant), so the endpoint separates good from poor pool members. The design can show either sign of d, and the MDE at n = 100 is near the paper's effect sizes, so the design was kept. One change was made before the seal because of the check: the survivor-mean SELECT variant was added as a secondary measure, since the first-survivor rule favours the anchor whenever it survives.

## Secondary measures

- Structure contrasts: `entropy_rr` - `anchor`, `random` - `anchor`, `entropy_rr` - `entropy_global`, `pool_best` - `pool_mean`.
- Res+Attr F1 contrasts: `entropy_rr` - `random`, `entropy_rr` - `anchor`.
- SELECT sensitivity: `entropy_rr` - `random` on the mean Structure of all survivors.
- Questions asked per policy, share of runs that keep the anchor, per-axis question counts (traces in `outcomes.jsonl`).
- Parse paths and pool sizes; share of scorer calls that take 25 s or more (binding GED timeout).

## Costs

About 32 minutes of local generation (100 pools at about 19 s) and a scoring pass on 8 processes, each GED call capped at 30 s. Under 10 MB of outputs. No tokens are bought; no network use during the run.

## Rerun tolerance

- Replay and scoring from the stored pools are deterministic: a clean rerun of the scoring and replay must reproduce every per-task Structure and F1 value exactly, except pairs whose GED call reached the 30 s limit; on those, a per-pair difference up to 0.05 is accepted, and the primary mean must agree within 0.005.
- Regenerating pools with the same seeds is not required to match: MLX batched sampling is not verified to be bit-stable. A rerun regenerates 10 cohort pools and reports the share of identical texts.

## Failure handling

- The runner refuses to start without an intact seal or when `results/extension/` or `results/extension-run.json` exists.
- A failed or timed-out generation is retried once (new receipt); a task that fails twice stays in the cohort with every policy returning the empty anchor (a tie), and is listed in `analysis.json`.
- Failed attempts keep their receipts and logs. Any correction goes into `AMENDMENT-<n>.md` and a new run directory; sealed files are not edited.

## Validation scope

- Supported if the run completes: statements about the order of question selection on pools from one free 1.5B model, under a perfect structural oracle, at K = 5, without regeneration, with the first-survivor SELECT rule, on 100 of the 300 tasks.
- Not supported: the paper's absolute numbers, its hosted backbones, the LLM question writer and the GPT-4o-mini proxy (both replaced by the oracle), regeneration after the pool runs out, K = 10 and 15, and any claim about real users.

## Unrun

- Full 290-task cohort: about 92 minutes of generation, over this package's budget. Command after an amendment that sets `SIZE = 290` in `src/clarify/cohort.py`: `cd <professor-research>/toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_extension.py`.
- Released unit tests (800 lines; need sentence-transformers and torch, about 1 GB): `cd <professor-research>/toolkit && python3 -m prt heavy -- sh -c 'cd <pkg>/private/src-clone/ambig-iac && uv sync && uv run --with pytest pytest -q'`.
- A second local backbone (Qwen3-1.7B, cached) for model sensitivity: needs a `MODELS` entry and an amendment.
- Regeneration with template questions in the history, an LLM proxy, ATD, and the end-to-end run with a local backbone (IDEAS.md, candidate 5): not implemented.
