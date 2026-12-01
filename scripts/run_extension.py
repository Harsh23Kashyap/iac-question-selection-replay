"""Sealed runner for the evaluation cohort (PROTOCOL.md). Checks the seal first, refuses to overwrite results.

environment/.venv/bin/python scripts/run_extension.py
"""
import json
import os
import sys
import time
from multiprocessing import Pool

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))
from prt import integrity  # noqa: E402

OUT = os.path.join(PKG, "results", "extension")
RUN_RECORD = os.path.join(PKG, "results", "extension-run.json")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")


def check_ready(pkg=PKG, out=OUT, record=RUN_RECORD):
    """Problems that block a run: missing or broken seal, existing outputs."""
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal: results/freeze.json missing"]
    problems = integrity.check_seal(pkg)
    for path in (out, record):
        if os.path.exists(path):
            problems.append(f"refusing to overwrite {path}")
    return problems


def generate(task, env, prog):
    out = os.path.join(OUT, "pools", f"{task}.json")
    for attempt in ("", "-retry"):
        rec = integrity.run_with_receipt([PY, "-m", "clarify.genworker", "--task", str(task), "--out", out],
                                         os.path.join(OUT, "receipts", f"gen-{task}{attempt}.json.gz"), cwd=PKG, timeout=900, env=env)
        integrity.append_progress(prog, {"task": task, "step": "generate" + attempt, "rc": rec["returncode"],
                                         "timed_out": rec["timed_out"], "seconds": rec["seconds"]})
        if rec["returncode"] == 0 and os.path.exists(out):
            return True
    return False


def outcome(task):
    from clarify.policies import task_outcomes
    from clarify.pool import build, score_all
    from clarify.score import reference_spec
    path = os.path.join(OUT, "pools", f"{task}.json")
    texts = json.load(open(path))["texts"] if os.path.exists(path) else [""]
    ref = reference_spec(task)
    anchor, pool, info = build(texts)
    sc = score_all(ref, anchor, pool)
    o = task_outcomes(ref, pool, sc)
    for pol in ("entropy_rr", "entropy_global", "random"):
        if "anchor_kept" in o[pol] and not info["anchor_in_pool"]:
            o[pol]["anchor_kept"] = False if pol != "random" else 0.0
    secs = [sc["anchor"]["sec"]] + [p["sec"] for p in sc["pool"]]
    return {"task": task, "generated": os.path.exists(path), **info, "score_secs": secs, **o}


def main():
    problems = check_ready()
    if problems:
        sys.exit("not starting: " + "; ".join(problems))
    from clarify.analysis import contrast
    from clarify.cohort import evaluation_ids
    os.makedirs(OUT)
    os.makedirs(os.path.join(OUT, "pools"))
    os.makedirs(os.path.join(OUT, "receipts"))
    prog = os.path.join(OUT, "progress.jsonl")
    env = dict(os.environ, PYTHONPATH=os.path.join(PKG, "src"))
    ids = evaluation_ids()
    t0 = time.time()
    failed = [t for t in ids if not generate(t, env, prog)]
    with Pool(8) as p:
        rows = p.map(outcome, ids)
    with integrity.open_new(os.path.join(OUT, "outcomes.jsonl")) as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    contrasts = [contrast(rows, "entropy_rr", "random")]  # primary
    for a, b in (("entropy_rr", "anchor"), ("random", "anchor"), ("entropy_rr", "entropy_global"), ("pool_best", "pool_mean")):
        contrasts.append(contrast(rows, a, b))
    for a, b in (("entropy_rr", "random"), ("entropy_rr", "anchor")):
        contrasts.append(contrast(rows, a, b, key="f1"))
    contrasts.append(contrast(rows, "entropy_rr", "random", key="survivor_mean_struct"))
    secs = [s for r in rows for s in r["score_secs"]]
    analysis = {"n": len(rows), "failed_generation": failed, "primary": contrasts[0], "secondary": contrasts[1:],
                "mean_struct": {p: sum(r[p]["struct"] for r in rows) / len(rows) for p in ("anchor", "entropy_rr", "entropy_global", "random", "pool_mean", "pool_best")},
                "mean_asked": {p: sum(r[p]["asked"] for r in rows) / len(rows) for p in ("entropy_rr", "entropy_global", "random")},
                "scorer_calls": len(secs), "scorer_calls_ge_25s": sum(1 for s in secs if s >= 25.0), "wall_s": round(time.time() - t0, 1)}
    with integrity.open_new(os.path.join(OUT, "analysis.json")) as f:
        json.dump(analysis, f, indent=1)
    with integrity.open_new(RUN_RECORD) as f:
        json.dump({"ran": True, "exit_code": 0, "failure_kept": bool(failed), "cohort_size": len(ids),
                   "outputs": ["results/extension/outcomes.jsonl", "results/extension/analysis.json", "results/extension/progress.jsonl"]}, f, indent=1)
    print(json.dumps(analysis["primary"]))


if __name__ == "__main__":
    main()
