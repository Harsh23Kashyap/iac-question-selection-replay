# Entropy-ranked questions against random selection on Ambig-IaC

An independent study of "Interactive Clarification for Cloud Infrastructure-as-Code Synthesis" (Yang, Gruizenga, Miao, Kon, Guan, Barto and Chen, arXiv 2604.02382 v2, 2026); not affiliated with or endorsed by its authors.

Built by Harsh Kashyap.

Study site: https://harsh23kashyap.github.io/iac-question-selection-replay/
Repository: https://github.com/Harsh23Kashyap/iac-question-selection-replay

## The question

The paper's agent samples candidate Terraform specs for an ambiguous request, asks yes/no questions where the candidates disagree, prunes the pool after each answer and returns a surviving candidate. Its v2 rule ranks the disagreements by entropy. The v2 paper never compares its entropy ranking with random selection, and its released code chooses questions at random inside a 3:2:1 axis schedule.

This study tested whether the v2 entropy rule of arXiv 2604.02382 picks better infrastructure specs than random disagreement selection when both see the same candidate pool, the same answers and the same budget of 5 questions. The question, the control, the cohort and the decision rule were sealed in `PROTOCOL.md` (sha256 seal in `results/freeze.json`) before any cohort task was generated.

## The finding

On 100 Ambig-IaC tasks, with candidate pools from a free 1.5B model and a perfect structural oracle, the v2 entropy rule scored 0.017 Structure above random disagreement selection (95% interval -0.011 to +0.046), an inconclusive result at this sample size.

- Mean Structure over the 100 tasks: entropy rule 0.399, random selection (the control) 0.382, global entropy 0.375, no questions (anchor) 0.368, average pool member 0.337, best pool member 0.521.
- 96 of 100 tasks gave different scores under the two policies: 57 favoured the entropy rule, 39 favoured random selection and 4 tied.
- Support needed the whole interval above 0 and a tie needed it inside -0.02 to +0.02; the interval met neither, although its 96 discordant tasks cleared the floor of 30. The target the protocol set was not met.
- The best pool member scored 0.184 above the average member (95% interval +0.167 to +0.201, 99 of 100 tasks discordant), the only contrast whose interval excludes 0.

`FINDINGS.md` has every contrast, what failed and the unrun list; `CLAIMS.md` maps each sentence to its evidence label and file.

## What was reproduced, extended and built

- Reproduced: before the seal, all 300 benchmark references scored 1.0 against themselves under the released scorer, and the references hold 167 AWS resource types when data sources are counted, the number the paper gives (`BASELINE_FIDELITY.md`). The paper's hosted backbones and its user proxy were not reproduced.
- Extended and measured: pools of up to 10 candidates came from Qwen2.5-1.5B-Instruct (MLX, 4-bit) on 100 of the 300 Ambig-IaC tasks; a perfect structural oracle answered every question, and nothing was regenerated. Six policies were replayed on the same stored pools. The entropy rule and the Res+Attr F1 used here were written for this study from the paper's Appendices A.4 and C.4, because the released code predates both.
- Checked: a separately written validator passed 13 of 13 checks and rejected 9 of 9 planted corruptions; it did not recompute per-member scores. A clean rerun in a fresh environment rescored and replayed all 100 stored pools with 0 differences, and regenerating 10 pools gave 100 of 100 identical texts.
- Built: a static site (`website/`) that shows the result, the paper's method beside this study's, the 100 paired differences, and a case bench where each task's questions play out as a survivor staircase (candidates alive before and after each answer). A case card exported from the bench is checked against the site data by `tools/check_export.py`.

## How to run it

Commands run from this folder unless they say otherwise. Apple silicon is needed only for generation (MLX); everything else is CPU.

The public repository leaves out the raw run files that hold local file paths: the cohort pools and their generation receipts, the development and regeneration pools and receipts, `results/extension-run.json` and `results/rerun.json`. Steps 5 and 6 read those files, so they do not run from the repository as published; step 7 regenerates the pools.

1. Released code and data (MIT), pinned:
   `git clone https://github.com/agent4ops/ambig-iac private/src-clone/ambig-iac` then
   `git -C private/src-clone/ambig-iac checkout 25a5e29326a48fc76dad5d613477d65bf9e52084`
2. Python 3.13 environment from the lockfile: `cd environment && uv sync --frozen --python 3.13`
3. Seal check (needs the toolkit this package was built with): `python3 -m prt check-seal <this folder>`
4. Unit tests: `environment/.venv/bin/python -m pytest -q tests` (10 tests).
5. Validator on the saved outputs: `environment/.venv/bin/python -B validate/validate_extension.py --out results/my-validation.json`. It refuses to overwrite an existing file and ends with the line `passed`.
6. Clean rerun: `scripts/rerun_clean.py` (the wrapper commands are recorded in `results/rerun.json`). It refuses to overwrite `results/rerun-1/` or `results/rerun.json`, so run it in a copy of the folder without them.
7. The sealed run itself: `environment/.venv/bin/python scripts/run_extension.py` with `PYTHONHASHSEED=0` and the model files from `environment/inputs.lock.json`. It refuses to start while `results/extension/` exists. About 43 minutes on one laptop.
8. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview`. `SITE_BASE` sets the base path (default `./`).
9. Export check: `python3 tools/check_export.py <case-card.json>` for a card saved from the case bench.

Each code folder (`src/`, `scripts/`, `tests/`, `validate/`, `tools/`, `environment/`, `website/`) has a short README of its own.

## Evidence labels

- `clean rerun`: scoring and replay from the stored pools, reproduced exactly in a fresh environment (`results/rerun.json`). Pool texts were regenerated for 10 of 100 tasks only.
- `separately implemented local validation`: recomputed from the raw outputs by `validate/validate_extension.py`, which imports no producer code.
- `actual local execution`: one run on this machine, not recomputed independently.
- `authored diagnostic`: this study's reading of the paper and the released code.
- `locally frozen`: fixed in the sealed `PROTOCOL.md` before the run.
- `unrun`: planned and not executed.

## Limits

- These results hold for one free 1.5B model, a perfect oracle, K = 5, no regeneration and first-survivor selection; they do not test the paper's hosted backbones, its user proxy or its absolute numbers.
- The interval still contains an effect as large as the 2.76-point question-only gain that the paper's Table 12 implies at K = 15, so this sample cannot tell no effect from an effect of that size.
- The per-task spread of the difference (SD 0.148) was larger than the 0.105 estimated from 10 development tasks, so the effect this design could detect at 100 tasks was 0.042, not the registered 0.029.
- On the 10 development tasks used before the seal, the difference had the opposite sign (-0.033); that slice is not part of the result.
- 743 of 1,000 generated candidates gave a non-empty spec, and the mean pool size after deduplication was 7.17.
- Under first-survivor selection the no-question anchor was returned in 34 of 100 tasks with the entropy rule and in 0.502 of random runs on average.
- Not run: the full 290-task cohort, a second local model, the released unit tests, regeneration, an LLM user proxy and the ATD baseline.

## Licenses and credits

Our code, results and site text are under the MIT License (`LICENSE`). Ambig-IaC (MIT, Copyright (c) 2026 agent4ops) is cloned at a pinned commit and imported, not copied, except the 100 cohort requests the site quotes. Its tasks derive from IaC-Eval (CC BY 4.0). The model is Qwen2.5-1.5B-Instruct in the mlx-community 4-bit conversion (Apache 2.0); it is downloaded, not included. Fonts, build tools and design credits are in `THIRD_PARTY_NOTICES.md`; data sources and dependency licenses are in `DATA_AND_LICENSES.md`.
