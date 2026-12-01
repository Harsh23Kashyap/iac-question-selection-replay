# tests

`test_replay.py` holds the 10 unit tests for the study code: entropy values and the 0.5 floor; spec parsing (fences, a single object, recovery); disagreements, the entropy rule and pruning; the attribute oracle; Res+Attr F1; the released Structure self-score of 1.0; the cohort rule; the decision rule; the runner's seal check and overwrite refusal; and the outcome and contrast keys. They need the released clone in `private/src-clone/ambig-iac`, because scoring imports its `evaluate.py`.

Run from the package folder:

```sh
environment/.venv/bin/python -m pytest -q tests
```

Expected: `10 passed` (also in a fresh environment built from `environment/uv.lock`). The released Ambig-IaC unit tests are separate and were not run (FINDINGS.md, Unrun).
