# Exposure ledger

What was seen before the seal (12:24:36 IST, `results/freeze.json`), so that the evaluation cohort stays unseen. Times are IST on 2026-12-01, taken from output file times.

| When | What ran | Tasks touched | Outputs seen |
|---|---|---|---|
| about 12:08 (script written 12:07:25; no output file) | `scripts/preflight_speed.py 0` (timing only) | 0 (development slice) | load and generation seconds, output lengths, parse counts; no scores |
| finished 12:11:48 | `scripts/baseline_refs.py` | all 300 references | reference type counts, node and edge counts, self-scores (reference against itself); no generated output and no policy outcome |
| first receipt 12:12:14, finished 12:16:33 | `scripts/run_baseline_dev.py` | development slice: 0, 30, 60, 90, 120, 150, 180, 210, 240, 270 | pools, parse counts, round-1 disagreements, anchor and pool-member Structure and F1 |
| finished 12:19:08 | `scripts/dev_power_check.py` | development slice only | policy outcomes (anchor, entropy rule, global entropy, random, pool mean, pool best) |

No pool was generated and no policy was run for any task in the evaluation cohort (`src/clarify/cohort.py`: 100 ids drawn from the 290 non-development tasks). Reference statistics over all 300 tasks were seen; they are properties of the benchmark, not outcomes of any policy.

## After the seal, before the evaluation run (stage 9)

| When | What ran | Tasks touched | Outputs seen |
|---|---|---|---|
| between 12:28:37 and 12:32:05 (no output file; times from two `date` calls) | replay of the 10 stored development pools under PYTHONHASHSEED 1, 2 and 3, no scoring | development slice only | per task, the index `entropy_rr` selects (the same under all three values) and the sum of the 20 indices `random` selects (it differs between values); no Structure or F1 value |

Why: `replay.disagreements` builds its list in Python set order, which follows the string hash seed, and `random` draws an index into that list. The draw stays uniform under any seed, but the per-task `random` values only repeat exactly when the seed is fixed, which the registered rerun tolerance (exact per-task values) needs. The evaluation run started at 12:32:16 with PYTHONHASHSEED=0 in a cleared environment (`results/extension-run.json`). No sealed file was changed.
