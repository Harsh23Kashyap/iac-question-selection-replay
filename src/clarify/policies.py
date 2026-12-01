"""Per-task policy outcomes on one stored pool. Every policy returns a pool member (or the anchor), so outcomes are
lookups into the per-member scores computed once by pool.score_all."""
import statistics

from . import replay

K = 5
SEEDS = 20
QUESTION_POLICIES = ("entropy_rr", "entropy_global", "random")


def task_outcomes(ref, pool, scores, k=K, seeds=SEEDS):
    a = scores["anchor"]
    out = {"anchor": {"struct": a["struct"], "f1": a["f1"]}}
    if not pool:  # nothing parsed: every policy returns the anchor (an empty or invalid spec)
        for p in QUESTION_POLICIES + ("pool_mean", "pool_best"):
            out[p] = {"struct": a["struct"], "f1": a["f1"], "asked": 0, "survivor_mean_struct": a["struct"], "anchor_kept": False}
        return out
    st = [p["struct"] for p in scores["pool"]]
    f1 = [p["f1"] for p in scores["pool"]]
    for pol in ("entropy_rr", "entropy_global"):
        idx, asked, trace, alive = replay.run(pool, ref, pol, k, seed=0)
        out[pol] = {"struct": st[idx], "f1": f1[idx], "asked": asked, "selected": idx, "trace": trace,
                    "survivor_mean_struct": statistics.mean(st[i] for i in alive), "anchor_kept": 0 in alive}
    picks = [replay.run(pool, ref, "random", k, seed=s) for s in range(seeds)]
    out["random"] = {"struct": statistics.mean(st[i] for i, _, _, _ in picks), "f1": statistics.mean(f1[i] for i, _, _, _ in picks),
                     "asked": statistics.mean(n for _, n, _, _ in picks), "selected": [i for i, _, _, _ in picks],
                     "survivor_mean_struct": statistics.mean(statistics.mean(st[i] for i in al) for _, _, _, al in picks),
                     "anchor_kept": statistics.mean(1.0 if 0 in al else 0.0 for _, _, _, al in picks)}
    out["pool_mean"] = {"struct": statistics.mean(st), "f1": statistics.mean(f1)}
    out["pool_best"] = {"struct": max(st), "f1": max(f1)}
    return out
