"""Clean rerun (stage 11). Rescores and replays every cohort task from the stored pools with the sealed code, writes
into results/rerun-1/, regenerates the first 10 cohort pools, and compares with the first run under PROTOCOL.md,
Rerun tolerance. Writes results/rerun.json. Refuses to overwrite anything.

rerun/.venv/bin/python -B scripts/rerun_clean.py   (exact wrapper command in rerun/commands.json)
"""
import json
import os
import sys
import time
from multiprocessing import Pool

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_extension as rx  # noqa: E402  outcome() reads results/extension/pools and writes nothing
from prt import integrity  # noqa: E402

FIRST = os.path.join(PKG, "results", "extension")
OUT = os.path.join(PKG, "results", "rerun-1")
RECORD = os.path.join(PKG, "results", "rerun.json")
REGEN_N = 10
BINDING_S = 25.0  # PROTOCOL.md, Secondary measures: a scorer call of 25 s or more counts as a binding GED timeout
PAIR_TOL = 0.05
PRIMARY_TOL = 0.005
SCORE_KEYS = {"struct", "f1", "survivor_mean_struct"}


def load_rows(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def analysis_of(rows, contrast):
    contrasts = [contrast(rows, "entropy_rr", "random")]
    for a, b in (("entropy_rr", "anchor"), ("random", "anchor"), ("entropy_rr", "entropy_global"), ("pool_best", "pool_mean")):
        contrasts.append(contrast(rows, a, b))
    for a, b in (("entropy_rr", "random"), ("entropy_rr", "anchor")):
        contrasts.append(contrast(rows, a, b, key="f1"))
    contrasts.append(contrast(rows, "entropy_rr", "random", key="survivor_mean_struct"))
    secs = [s for r in rows for s in r["score_secs"]]
    pols = ("anchor", "entropy_rr", "entropy_global", "random", "pool_mean", "pool_best")
    return {"n": len(rows), "primary": contrasts[0], "secondary": contrasts[1:],
            "mean_struct": {p: sum(r[p]["struct"] for r in rows) / len(rows) for p in pols},
            "mean_asked": {p: sum(r[p]["asked"] for r in rows) / len(rows) for p in ("entropy_rr", "entropy_global", "random")},
            "scorer_calls": len(secs), "scorer_calls_ge_25s": sum(1 for s in secs if s >= BINDING_S)}


def walk(a, b, path, out):
    """Collect (path, first, rerun) for every leaf that differs."""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            walk(a.get(k), b.get(k), f"{path}.{k}" if path else k, out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", out)
    elif a != b:
        out.append((path, a, b))


def compare_rows(first, new):
    exact, tolerated = [], []
    fmap, nmap = {r["task"]: r for r in first}, {r["task"]: r for r in new}
    if [r["task"] for r in first] != [r["task"] for r in new]:
        exact.append({"path": "task order", "first": [r["task"] for r in first], "rerun": [r["task"] for r in new]})
    for t in sorted(set(fmap) | set(nmap)):
        a, b = fmap.get(t), nmap.get(t)
        if a is None or b is None:
            exact.append({"path": f"task {t}", "first": a is not None, "rerun": b is not None})
            continue
        binding = any(s >= BINDING_S for s in a["score_secs"] + b["score_secs"])
        found = []
        walk({k: v for k, v in a.items() if k != "score_secs"}, {k: v for k, v in b.items() if k != "score_secs"}, "", found)
        if len(a["score_secs"]) != len(b["score_secs"]):
            found.append(("score_secs length", len(a["score_secs"]), len(b["score_secs"])))
        for path, x, y in found:
            leaf = path.split(".")[-1]
            item = {"task": t, "path": path, "first": x, "rerun": y}
            if binding and leaf in SCORE_KEYS and isinstance(x, (int, float)) and isinstance(y, (int, float)) and abs(x - y) <= PAIR_TOL:
                tolerated.append(item)
            else:
                exact.append(item)
    return exact, tolerated


def regenerate(ids, env):
    same_texts = same_anchor = total = 0
    per_task = []
    for t in ids:
        out = os.path.join(OUT, "regen-pools", f"{t}.json")
        rec = integrity.run_with_receipt([sys.executable, "-B", "-m", "clarify.genworker", "--task", str(t), "--out", out],
                                         os.path.join(OUT, "receipts", f"gen-{t}.json.gz"), cwd=PKG, timeout=900, env=env)
        if rec["returncode"] != 0 or not os.path.exists(out):
            per_task.append({"task": t, "rc": rec["returncode"], "timed_out": rec["timed_out"], "identical_texts": None})
            continue
        with open(os.path.join(FIRST, "pools", f"{t}.json")) as f:
            old = json.load(f)["texts"]
        with open(out) as f:
            new = json.load(f)["texts"]
        same = sum(1 for x, y in zip(old, new) if x == y)
        same_texts += same
        same_anchor += int(old[0] == new[0])
        total += len(old)
        per_task.append({"task": t, "rc": rec["returncode"], "identical_texts": same, "of": len(old), "anchor_identical": old[0] == new[0]})
    return {"tasks": ids, "identical_texts": same_texts, "texts_compared": total, "identical_anchors": same_anchor,
            "anchors_compared": sum(1 for p in per_task if p.get("identical_texts") is not None), "per_task": per_task,
            "rule": "not required to match (PROTOCOL.md, Rerun tolerance); share reported only"}


def main():
    problems = integrity.check_seal(PKG)
    for path in (OUT, RECORD):
        if os.path.exists(path):
            problems.append(f"refusing to overwrite {path}")
    if problems:
        sys.exit("not starting: " + "; ".join(problems))
    from clarify.analysis import contrast
    from clarify.cohort import evaluation_ids
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    os.makedirs(os.path.join(OUT, "regen-pools"))
    os.makedirs(os.path.join(OUT, "receipts"))
    ids = evaluation_ids()
    t0 = time.time()
    with Pool(8) as p:
        rows = p.map(rx.outcome, ids)
    replay_s = round(time.time() - t0, 1)
    with integrity.open_new(os.path.join(OUT, "outcomes.jsonl")) as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    new_an = analysis_of(rows, contrast)
    new_an["wall_s"] = replay_s
    with integrity.open_new(os.path.join(OUT, "analysis.json")) as f:
        json.dump(new_an, f, indent=1)

    first_rows = load_rows(os.path.join(FIRST, "outcomes.jsonl"))
    with open(os.path.join(FIRST, "analysis.json")) as f:
        first_an = json.load(f)
    exact, tolerated = compare_rows(first_rows, rows)
    an_diffs = []
    walk({k: v for k, v in first_an.items() if k not in ("wall_s", "failed_generation")},
         {k: v for k, v in new_an.items() if k != "wall_s"}, "analysis", an_diffs)
    primary_gap = abs(first_an["primary"]["mean"] - new_an["primary"]["mean"])
    decisions_same = [c["decision"] for c in [first_an["primary"]] + first_an["secondary"]] == \
                     [c["decision"] for c in [new_an["primary"]] + new_an["secondary"]]
    an_items = [{"path": p, "first": x, "rerun": y} for p, x, y in an_diffs]
    if tolerated:
        derived = [d for d in an_items if not d["path"].endswith(".decision")]
        exact_an = [d for d in an_items if d["path"].endswith(".decision")]
    else:
        derived, exact_an = [], an_items
    matched = not exact and not exact_an and primary_gap <= PRIMARY_TOL and decisions_same

    env = {k: os.environ[k] for k in sorted(os.environ)}
    regen = regenerate(ids[:REGEN_N], env)
    with open(os.path.join(PKG, "rerun", "commands.json")) as f:
        commands = json.load(f)
    record = {
        "label": "clean rerun",
        "environment": "fresh venv built from environment/uv.lock with UV_NO_CACHE=1 (rerun/.venv); env -i with only the "
                       "variables in env_seen; python -B with PYTHONDONTWRITEBYTECODE=1 and an empty PYTHONPYCACHEPREFIX, so no "
                       "bytecode cache is read or written; no credentials",
        "commands": commands,
        "env_seen": env,
        "started": started,
        "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "inputs": {"stored pools": "results/extension/pools (read only, 100 files)"},
        "outputs": {rel: integrity.sha256_file(os.path.join(PKG, rel)) for rel in
                    ("results/rerun-1/outcomes.jsonl", "results/rerun-1/analysis.json")},
        "compared": ["outcomes.jsonl: every field of every row except score_secs (parse, nonempty, pool_size, pool_origin, "
                     "anchor_in_pool, every policy's struct, f1, asked, selected, trace, survivor_mean_struct, anchor_kept)",
                     "analysis.json: every field except wall_s and failed_generation (not written by the rerun)"],
        "excluded_fields": ["score_secs (timings)", "wall_s (timing)", "failed_generation (no generation in the replay pass)"],
        "tolerances": {"default": "exact equality",
                       "binding_ged": f"score fields of a task with a scorer call of {BINDING_S} s or more in either run: "
                                      f"per-value difference up to {PAIR_TOL}",
                       "primary_mean": PRIMARY_TOL, "decisions": "every decision label equal"},
        "matched": matched,
        "differences": exact + exact_an,
        "within_tolerance": tolerated + derived,
        "primary_mean": {"first": first_an["primary"]["mean"], "rerun": new_an["primary"]["mean"], "abs_gap": primary_gap},
        "decisions_equal": decisions_same,
        "replay_wall_s": replay_s,
        "regeneration_check": regen,
    }
    with integrity.open_new(RECORD) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({"matched": matched, "differences": len(exact) + len(exact_an), "within_tolerance": len(tolerated),
                      "regen_identical": f"{regen['identical_texts']}/{regen['texts_compared']}"}))


if __name__ == "__main__":
    main()
