"""Post-hoc descriptive numbers for FINDINGS.md, read from the stored outcomes only.

Run: python3 scripts/findings_derived.py (from the package root). Writes results/findings-derived.json.
Nothing here feeds the registered decision; the MDE line reuses the PROTOCOL.md formula (2.8 x SD / sqrt(n)).
"""
import json
import math
import statistics

ROWS = "results/extension/outcomes.jsonl"
OUT = "results/findings-derived.json"
POLICIES = ("anchor", "entropy_rr", "entropy_global", "random", "pool_mean", "pool_best")

rows = [json.loads(line) for line in open(ROWS)]
d = [r["entropy_rr"]["struct"] - r["random"]["struct"] for r in rows]
sd = statistics.stdev(d)
slow = [(r["task"], s) for r in rows for s in r["score_secs"] if s >= 25]
out = {
    "source": ROWS,
    "n": len(rows),
    "primary_d_sd": round(sd, 6),
    "mde_80pct_at_n_with_observed_sd": round(2.8 * sd / math.sqrt(len(rows)), 6),
    "mde_registered": 0.029,
    "primary_signs": {"positive": sum(x > 0 for x in d), "negative": sum(x < 0 for x in d), "zero": sum(x == 0 for x in d)},
    "mean_f1": {p: round(sum(r[p]["f1"] for r in rows) / len(rows), 6) for p in POLICIES},
    "scorer_calls": sum(len(r["score_secs"]) for r in rows),
    "scorer_calls_ge_25s": len(slow),
    "tasks_with_call_ge_25s": len({t for t, _ in slow}),
    "slowest_call_s": round(max(s for r in rows for s in r["score_secs"]), 1),
}
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
    f.write("\n")
print(json.dumps(out, indent=1))
