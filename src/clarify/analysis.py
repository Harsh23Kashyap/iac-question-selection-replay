"""Pre-registered analysis: paired differences per task, bootstrap 95% interval, Wilcoxon signed-rank, decision rule."""
import numpy as np
from scipy import stats

MARGIN = 0.02
DISCORDANT_FLOOR = 30
BOOT = 10_000
BOOT_SEED = 20261201


def contrast(rows, a, b, key="struct"):
    d = np.array([r[a][key] - r[b][key] for r in rows], dtype=float)
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(d), size=(BOOT, len(d)))
    means = d[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    disc = int(np.sum(np.abs(d) > 1e-9))
    nz = d[np.abs(d) > 1e-9]
    p = float(stats.wilcoxon(nz).pvalue) if len(nz) >= 1 else None
    return {"a": a, "b": b, "key": key, "n": int(len(d)), "mean": float(d.mean()), "ci95": [float(lo), float(hi)],
            "discordant": disc, "wilcoxon_p": p, "decision": decide(lo, hi, disc)}


def decide(lo, hi, discordant, margin=MARGIN, floor=DISCORDANT_FLOOR):
    if discordant < floor:
        return "inconclusive (too few discordant tasks)"
    if lo > -margin and hi < margin:
        return "tie (whole interval inside the margin)"
    if lo > 0:
        return "a higher than b"
    if hi < 0:
        return "a lower than b"
    return "inconclusive"
