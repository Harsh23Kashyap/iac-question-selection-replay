# validate

`validate_extension.py` is the separate validator. It reads the run's output files (`results/extension/`, `results/extension-run.json`, `results/freeze.json`) and PROTOCOL.md, never the producer's code: it imports only the standard library, numpy and scipy. It recomputes the cohort, pool membership, per-task identities and the primary and secondary contrasts, then plants 9 corruptions and checks that each one is rejected.

```sh
environment/.venv/bin/python -B validate/validate_extension.py --out results/my-validation.json
```

It refuses to overwrite an existing output file, prints one line per check and per corruption, and ends with `passed` or `NOT passed`. The kept record is `results/extension-validation.json` (13 of 13 checks, 9 of 9 corruptions rejected). It does not recompute per-member Structure or F1 values, the topology and attribute oracle answers, or the entropy ranking order.
