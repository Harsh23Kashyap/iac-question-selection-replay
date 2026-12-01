# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-01 before `scripts/run_baseline_dev.py` ran. The Verdict section was added after the run.

What "baseline" means here: the parts of the paper's pipeline that run without paid models. (1) The benchmark references through the released `plan_to_spec`; (2) the released Structure scorer; (3) the v2 GENERATE step (anchor plus nine diverse samples, released prompts) with a free local model, followed by deduplication and the round-1 disagreement count. The development slice is the 10 tasks whose id is a multiple of 30 (0, 30, ..., 270); no other task's pool is generated before the seal.

## Reported

- R1, Section 5: "300 Terraform tasks" covering "167 unique AWS resource types across 44 service families".
- R2, Appendix C.3, Eq. 3: Structure is max(0, 1 - GED / D) and "two empty graphs score 1.0"; a reference scored against itself has GED 0, so its score is 1.0 by definition. The GED search keeps the best path within a 30-second per-task timeout.
- R3, Figure 3 (page 8, read from the image, approximate; backbone and K not named): average pool size about 6.3 at round 1 and average number of disagreements about 38 at round 1.
- R4, no reported number: the paper gives no Structure score for Direct (K = 0) (Table 10 lists only its cost). The anchor's Structure score on the development slice is recorded as context only.

## Ours

- Backbone: Qwen2.5-1.5B-Instruct, MLX 4-bit (mlx-community, commit 8b403126), on an Apple M4 Pro with 48 GB, instead of an unnamed hosted backbone for Figure 3. Generation uses the released system prompts and user text verbatim; max 1,024 new tokens per candidate; sampling at temperature 0.7 with MLX's sampler, no top-p (the released code sets only temperature).
- Parsing: the released `_parse_spec` (json.loads) plus two fallbacks that the release does not have: removal of one markdown fence, and the first complete JSON object in the text. Each candidate records which path parsed it. Singleton-list addresses are coerced to strings (Appendix C.2).
- Deduplication by the multiset of resource types and the set of type-level edges (Section 4). Unparseable or empty candidates are left out of the pool.
- Disagreements per Appendix A.3 at round 1, counted over the deduplicated pool.
- Scorer: the released `evaluate.compute_ged` and `spec_to_digraph` on specs normalized with the released `normalize_spec`, timeout 30 s; time per call recorded.
- Reference statistics: counted from the 300 plan.json files through `plan_to_spec`. "Resource type" is counted two ways: managed types only (`aws_*`) and managed plus data sources. "Service family" has no stated definition; I count the token after `aws_` (for example `aws_db_instance` gives `db`) and report it without a tolerance.

## Tolerance

- T1 (R1): task count exactly 300. Unique managed resource types within 167 plus or minus 3 under at least one of the two counting rules. Family count: reported only.
- T2 (R2): every one of the 300 references scores exactly 1.0 against itself; the share of the 300 self-scores that take 25 seconds or more is reported (a binding timeout).
- T3 (R3): with a different backbone, only the order of magnitude is checked: mean deduplicated pool size at round 1 between 3 and 10, and mean round-1 disagreements between 13 and 114 (38 divided or multiplied by about 3). Outside these bounds, the pools are judged unlike the paper's and the design is revisited before the seal.
- T4 (R4): none (no reported value). The design check (PROTOCOL.md, Analysis plan) uses these pools for discriminating power, not for fidelity.

## Verdict

Filled after the run on 2026-12-01. Files: `results/baseline-dev/refs.json`, `results/baseline-dev/dev-summary.json`, `results/baseline-dev/power-check.json`, 10 gzip receipts in `results/baseline-dev/receipts/`, logs `results/baseline-refs.log` and `results/baseline-dev.log`.

- T1, within tolerance under the second rule only. 300 task folders. Rule 1, managed `aws_*` types only: 161, 6 below 167, outside the plus or minus 3 band. Rule 2, `aws_*` managed types plus data sources (all 6 data source types are `data.aws_*`): 161 + 6 = 167, equal to the paper's number. The script's raw counts also include four non-AWS managed types (`null_resource`, `random_id`, `random_password`, `random_string`): 165 managed and 171 with data sources; neither is one of the two pre-stated rules. Family count by the token after `aws_`: 47 (paper 44; no tolerance was set because the paper gives no definition).
- T2, within tolerance. All 300 references score exactly 1.0 against themselves (GED 0). Slowest self-score 18.6 s; none took 25 s or more. Not part of T2, but recorded: on the development pools at least one reference-candidate pair ran to the 30 s limit (`score_sec_max` 30.0 s), so the timeout does bind on generated specs.
- T3, within tolerance. Mean deduplicated pool size at round 1: 6.9 (paper, Figure 3: about 6.3). Mean round-1 disagreements over the 10 pools: 57 (paper: about 38; band 13 to 114). Parsing: 74 of 100 candidates gave a non-empty spec; 49 of 100 needed the fence strip; the first-object fallback was used 0 times. Mean generation time 18.8 s per task.
- T4, context only. Mean anchor Structure on the 10 development tasks: 0.470; mean pool member 0.333; best pool member 0.567. Res+Attr F1 of the anchor: 0.128.

Decision: the reference pipeline and scorer behave as the paper defines them, and the local pools are of the size and spread that Figure 3 describes. No discrepancy needs a design change. The local backbone is weaker than the paper's, so these pools test the selection rule, not the paper's absolute numbers.
