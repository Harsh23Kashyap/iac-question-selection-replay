# src/clarify

The study code, sealed in `results/freeze.json` before the run. It imports the released Ambig-IaC `evaluate.py` and `src/spec_converter.py` from the clone in `private/src-clone/ambig-iac` (see `paths.py`), so clone that first (`environment/README.md`).

- `paths.py`: fixed locations; `STUDY_CACHE` overrides the model cache (default `../../cache` from the package folder).
- `cohort.py`: the cohort rule (development slice: ids that are multiples of 30; evaluation cohort: 100 other ids drawn with seed 2604).
- `generate.py`, `genworker.py`: one anchor at temperature 0 and 9 samples at 0.7 from the local model; the worker stores one task's pool and refuses to overwrite it.
- `spec.py`, `pool.py`: parse each generation, drop empty specs, deduplicate, score each member once.
- `score.py`: Structure through the released scorer, and Res+Attr F1 written from the paper's Appendix C.4.
- `replay.py`, `policies.py`: LLM-free question selection on a stored pool with a structural oracle (entropy rule, global entropy, random disagreement selection, anchor, pool mean and best).
- `analysis.py`: paired differences, bootstrap 95% interval, Wilcoxon test and the registered decision rule.

Run it through `scripts/run_extension.py`; tests are in `tests/`.
