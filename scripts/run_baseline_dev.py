"""Baseline parts B and C (BASELINE_FIDELITY R3, R4) on the development slice only (task id multiple of 30).
One gzip receipt per pool generation; progress in JSONL; refuses to overwrite."""
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from clarify import paths  # noqa: E402

sys.path.insert(0, os.path.join(paths.PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

DEV = list(range(0, 300, 30))
OUT = os.path.join(paths.PKG, "results", "baseline-dev")
PY = os.path.join(paths.PKG, "environment", ".venv", "bin", "python")


def main():
    summ = os.path.join(OUT, "dev-summary.json")
    if os.path.exists(summ):
        sys.exit(f"refusing to overwrite {summ}")
    os.makedirs(os.path.join(OUT, "pools"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "receipts"), exist_ok=True)
    prog = os.path.join(OUT, "progress.jsonl")
    env = dict(os.environ, PYTHONPATH=os.path.join(paths.PKG, "src"))
    for t in DEV:
        out = os.path.join(OUT, "pools", f"{t}.json")
        if os.path.exists(out):
            continue
        rec = integrity.run_with_receipt([PY, "-m", "clarify.genworker", "--task", str(t), "--out", out],
                                         os.path.join(OUT, "receipts", f"gen-{t}.json.gz"), cwd=paths.PKG, timeout=900, env=env)
        integrity.append_progress(prog, {"task": t, "step": "generate", "rc": rec["returncode"], "seconds": rec["seconds"]})
    from clarify.pool import build, score_all
    from clarify.replay import disagreements
    from clarify.score import reference_spec
    rows = []
    for t in DEV:
        gen = json.load(open(os.path.join(OUT, "pools", f"{t}.json")))
        ref = reference_spec(t)
        anchor, pool, info = build(gen["texts"])
        sc = score_all(ref, anchor, pool)
        ds = disagreements(pool, list(range(len(pool)))) if len(pool) >= 2 else []
        row = {"task": t, "gen_s": gen["gen_s"], **info, "round1_disagreements": len(ds),
               "by_axis": {a: sum(1 for d in ds if d["axis"] == a) for a in ("resource", "topology", "attribute")},
               "anchor_struct": sc["anchor"]["struct"], "anchor_f1": sc["anchor"]["f1"],
               "pool_struct": [p["struct"] for p in sc["pool"]], "pool_f1": [p["f1"] for p in sc["pool"]],
               "score_sec_max": max([sc["anchor"]["sec"]] + [p["sec"] for p in sc["pool"]])}
        rows.append(row)
        integrity.append_progress(prog, {"task": t, "step": "score", "pool_size": info["pool_size"]})
    multi = [r for r in rows if r["pool_size"] >= 2]
    summary = {
        "dev_tasks": DEV, "mean_gen_s": round(statistics.mean(r["gen_s"] for r in rows), 2),
        "parse_counts": {k: sum(r["parse"].count(k) for r in rows) for k in ("json", "fence", "recovered")},
        "nonempty_of_100": sum(r["nonempty"] for r in rows),
        "mean_pool_size": round(statistics.mean(r["pool_size"] for r in rows), 2),
        "tasks_pool_ge2": len(multi),
        "mean_round1_disagreements_pool_ge2": round(statistics.mean(r["round1_disagreements"] for r in multi), 2) if multi else None,
        "mean_anchor_struct": round(statistics.mean(r["anchor_struct"] for r in rows), 4),
        "mean_pool_best_struct": round(statistics.mean(max(r["pool_struct"], default=0.0) for r in rows), 4),
        "mean_pool_mean_struct": round(statistics.mean(statistics.mean(r["pool_struct"]) if r["pool_struct"] else 0.0 for r in rows), 4),
        "score_sec_max": max(r["score_sec_max"] for r in rows),
    }
    with integrity.open_new(summ) as f:
        json.dump({"summary": summary, "rows": rows}, f, indent=1)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
