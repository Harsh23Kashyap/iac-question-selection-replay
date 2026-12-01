"""Baseline part A (BASELINE_FIDELITY R1, R2): reference statistics and self-scores for all 300 references.
Writes results/baseline-dev/refs.json (refuses to overwrite)."""
import json
import os
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from clarify import paths  # noqa: E402

sys.path.insert(0, os.path.join(paths.PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

OUT = os.path.join(paths.PKG, "results", "baseline-dev", "refs.json")


def one(task):
    from clarify.score import reference_spec, structure
    from clarify.spec import rtype, type_edges
    ref = reference_spec(task)
    s, ged, sec = structure(ref, ref, 30.0)
    ts = [rtype(a) for a in ref["resources"].values()]
    return {"task": task, "self_struct": s, "self_ged": ged, "sec": sec, "types": ts,
            "n_nodes": len(ts), "n_edges": len(type_edges(ref))}


if __name__ == "__main__":
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    tasks = sorted(int(d) for d in os.listdir(paths.DATASET) if d.isdigit())
    t0 = time.time()
    with Pool(8) as p:
        rows = p.map(one, tasks)
    managed = sorted({t for r in rows for t in r["types"] if not t.startswith("data.")})
    alltypes = sorted({t for r in rows for t in r["types"]})
    fam = sorted({t.split("_")[1] for t in managed if t.startswith("aws_") and "_" in t})
    summary = {"n_tasks": len(tasks), "unique_managed_types": len(managed), "unique_types_incl_data": len(alltypes),
               "unique_non_aws_managed": [t for t in managed if not t.startswith("aws_")],
               "families_token_after_aws": len(fam), "self_score_all_one": all(r["self_struct"] == 1.0 for r in rows),
               "self_score_not_one": [r["task"] for r in rows if r["self_struct"] != 1.0],
               "self_sec_ge_25": [r["task"] for r in rows if r["sec"] >= 25.0],
               "self_sec_max": max(r["sec"] for r in rows), "wall_s": round(time.time() - t0, 1)}
    with integrity.open_new(OUT) as f:
        json.dump({"summary": summary, "rows": rows, "families": fam, "managed_types": managed}, f, indent=1)
    print(json.dumps(summary))
