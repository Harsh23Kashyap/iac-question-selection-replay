# scripts

Entry points; outputs are in `results/`. The model, scoring and replay runs went through the toolkit's heavy-job wrapper (`python3 -m prt heavy -- <command>`).

- `preflight_speed.py`: times one 10-candidate pool on one development task (FEASIBILITY.md).
- `baseline_refs.py`: reference statistics and self-scores for all 300 references (BASELINE_FIDELITY.md, R1 and R2).
- `run_baseline_dev.py`, `dev_power_check.py`: baseline parts B and C and the discriminating-power check on the 10 development tasks only, before the seal.
- `run_extension.py`: the sealed runner for the 100-task cohort. It checks the seal first and refuses to start while `results/extension/` exists.
- `rerun_clean.py`: the clean rerun. It rescores and replays every cohort task from the stored pools, regenerates the first 10 pools, writes `results/rerun-1/` and `results/rerun.json`, and refuses to overwrite either. The wrapper commands are recorded in `results/rerun.json`.
- `findings_derived.py`: post hoc descriptive numbers for FINDINGS.md, read from `results/extension/outcomes.jsonl` only.

Run from the package folder with the environment from `environment/` and `PYTHONHASHSEED=0` (the random policy follows set order).
