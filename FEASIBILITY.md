# Feasibility

Checked 2026-12-01 on an Apple M4 Pro (14 cores, 48 GB), macOS 26.6, 21 GB free on the data volume at the start.

## Tools and versions

- uv 0.11.31 (Homebrew), CPython 3.13.14 (selected by uv), system python3 3.14.6 for the toolkit.
- Direct dependencies (`environment/pyproject.toml`): mlx 0.32.5, mlx-lm 0.32.2, networkx 3.6.1 (the version in the released `uv.lock`), numpy 2.4.3 (same), scipy 1.18.1, pytest 9.2.0. `environment/uv.lock` pins all 46 resolved packages with hashes (transformers 5.24.1 comes in through mlx-lm).
- No Docker, no paid API, no account. torch and sentence-transformers are not installed: the released `evaluate.py` imports sentence-transformers only inside `_get_embed_model`, which this study never calls.

## Install commands run

```sh
cd environment
UV_CACHE_DIR=<professor-research>/cache/uv uv lock --python 3.13      # log: environment/lock.log
UV_CACHE_DIR=<professor-research>/cache/uv uv sync --frozen --python 3.13   # log: environment/sync.log, exit 0
```

Both ran through `python3 -m prt heavy`.

## Pinned inputs (`environment/inputs.lock.json`)

- Model: mlx-community/Qwen2.5-1.5B-Instruct-4bit, commit 8b403126fc14f14cfc99bb4cfa72ecbc129ea677, 9 files with sha256 (they match the hashes recorded for the same commit in an earlier lock file); license tag apache-2.0.
- Code: github.com/agent4ops/ambig-iac at commit 25a5e29326a48fc76dad5d613477d65bf9e52084 (MIT), clone in `private/src-clone/ambig-iac`; sha256 of the 8 files used (`evaluate.py`, `src/spec_converter.py`, `src/utils/build_deps.py`, `src/utils/utils.py`, `src/spec_types.py`, `src/datasets.py`, `src/spec_generator.py`, `LICENSE`).
- Data: the 300 task folders in that clone; one digest over the sha256 of every `plan.json` and `prompt.txt` (600 files): 79d1443cbc106237c90830a5ab24f20506f1c1ff4e88bf78aa4b605b24934e90.

## Preflight results

| Check | Result |
|---|---|
| uv sync | exit 0 |
| Unit tests (`environment/.venv/bin/python -m pytest -q tests`) | 9 passed in 6.85 s |
| One pool of 10 candidates, task 0 (`scripts/preflight_speed.py 0`) | model load 3.95 s, generation 27.2 s, 5 of 10 non-empty (before the first-object fallback was added; 6 needed a fence strip) |
| 10 development pools (`scripts/run_baseline_dev.py`) | mean 18.8 s per pool, 74 of 100 candidates non-empty |
| 300 reference self-scores, 8 processes (`scripts/baseline_refs.py`) | 20.9 s wall, all 1.0, slowest 18.6 s |
| Development-slice policy replay (`scripts/dev_power_check.py`) | under 1 minute of scoring for 10 tasks; at least one GED call reached the 30 s limit |

## Fit

- Evaluation cohort of 100 tasks: about 100 x 19 s = 32 minutes of generation plus the scoring pass (8 processes; GED calls capped at 30 s each). Disk: pools are JSON text, under 10 MB in total.
- Not feasible here: the paper's hosted backbones and GPT-4o-mini proxy (paid), ATD (not released), and a full 290-task cohort inside this package's time budget (about 92 minutes of generation); see PROTOCOL.md, Unrun.
