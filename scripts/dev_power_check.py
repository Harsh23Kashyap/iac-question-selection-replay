"""Discriminating-power check on the development slice only (pre-seal). Writes results/baseline-dev/power-check.json."""
import json
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from clarify import paths  # noqa: E402
from clarify.policies import task_outcomes  # noqa: E402
from clarify.pool import build, score_all  # noqa: E402
from clarify.score import reference_spec  # noqa: E402

sys.path.insert(0, os.path.join(paths.PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

D = os.path.join(paths.PKG, "results", "baseline-dev")
OUT = os.path.join(D, "power-check.json")
if os.path.exists(OUT):
    sys.exit(f"refusing to overwrite {OUT}")
rows = []
for t in range(0, 300, 30):
    gen = json.load(open(os.path.join(D, "pools", f"{t}.json")))
    ref = reference_spec(t)
    anchor, pool, info = build(gen["texts"])
    sc = score_all(ref, anchor, pool)
    o = task_outcomes(ref, pool, sc)
    rows.append({"task": t, "pool_size": info["pool_size"], **{p: {k: v for k, v in o[p].items() if k != "trace"} for p in o}})


def paired(a, b, key="struct"):
    d = [r[a][key] - r[b][key] for r in rows]
    sd = statistics.stdev(d) if len(d) > 1 else 0.0
    return {"mean": round(statistics.mean(d), 4), "sd": round(sd, 4), "discordant": sum(1 for x in d if abs(x) > 1e-9),
            "mde_80pct_n": {n: round(2.8 * sd / math.sqrt(n), 4) for n in (60, 80, 100, 150, 290)}}


summary = {p: round(statistics.mean(r[p]["struct"] for r in rows), 4) for p in ("anchor", "entropy_rr", "entropy_global", "random", "pool_mean", "pool_best")}
summary_f1 = {p: round(statistics.mean(r[p]["f1"] for r in rows), 4) for p in ("anchor", "entropy_rr", "entropy_global", "random", "pool_mean", "pool_best")}
asked = {p: round(statistics.mean(r[p]["asked"] for r in rows), 2) for p in ("entropy_rr", "entropy_global", "random")}
res = {"n_dev": len(rows), "mean_struct": summary, "mean_f1": summary_f1, "mean_asked": asked,
       "entropy_rr_minus_random": paired("entropy_rr", "random"), "entropy_rr_minus_anchor": paired("entropy_rr", "anchor"),
       "entropy_rr_minus_global": paired("entropy_rr", "entropy_global"), "best_minus_mean": paired("pool_best", "pool_mean"),
       "rows": rows}
with integrity.open_new(OUT) as f:
    json.dump(res, f, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))
