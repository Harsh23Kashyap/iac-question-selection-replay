# tools

`check_export.py` is the export consumer test. It reads a case card exported from the site's case bench and exits 0 only if every value in it matches `website/dist/data.json`.

```sh
python3 tools/check_export.py qa/exports/study-009-task-1-entropy_rr-vs-random.json
```

Expected (standard library only, run from the package folder after a site build): `export ok: task 1, entropy_rr minus random = -0.1125 Structure, matches website/dist/data.json`. The QA record of the same check is `qa/export-check.log`.
