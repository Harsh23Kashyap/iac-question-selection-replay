"""LLM-free replay of question selection on a fixed candidate pool with a structural oracle.

Disagreements and entropy follow Appendix A.3 and A.4 of arXiv 2604.02382 v2. VERBALIZE and the LLM proxy are
replaced by a deterministic oracle that answers each structural disagreement from the reference spec.
There is no regeneration: a run stops at budget K, at fewer than two survivors, or when no disagreement is left.
SELECT, which the paper does not define, returns the first survivor in pool order (the anchor comes first).
"""
import math
import random
from collections import defaultdict

from .spec import attr_keys, attr_value, type_edges, types

AXES = ("resource", "topology", "attribute")
THETA = 0.5


def entropy(sizes):
    total = sum(sizes)
    return -sum((s / total) * math.log2(s / total) for s in sizes if s)


def disagreements(pool, alive):
    """List of dicts: axis, key, parts {value: [indices]}, ask (value whose side answers yes), H."""
    out = []
    for axis, feats in (("resource", lambda s: types(s)), ("topology", lambda s: type_edges(s))):
        present = defaultdict(list)
        for i in alive:
            for f in feats(pool[i]):
                present[f].append(i)
        for f, idx in present.items():
            if 0 < len(idx) < len(alive):
                absent = [i for i in alive if i not in idx]
                out.append({"axis": axis, "key": f, "parts": {"present": idx, "absent": absent}, "ask": "present",
                            "H": entropy([len(idx), len(absent)])})
    keys = set()
    for i in alive:
        keys |= attr_keys(pool[i])
    for r, k in keys:
        parts = defaultdict(list)
        for i in alive:
            v = attr_value(pool[i], r, k)
            if v is not None:
                parts[v].append(i)
        if len(parts) > 1:
            # yes/no question about the most common value (ties: smallest string); the rest form the "no" side
            ask = sorted(parts, key=lambda v: (-len(parts[v]), v))[0]
            out.append({"axis": "attribute", "key": (r, k), "parts": dict(parts), "ask": ask,
                        "H": entropy([len(p) for p in parts.values()])})
    return out


def _sort_key(d):
    return (-d["H"], AXES.index(d["axis"]), repr(d["key"]))


def _floor(ds):
    kept = [d for d in ds if d["H"] > THETA]
    return kept or ds


def choose(policy, ds, round_idx, rng):
    if policy == "entropy_rr":  # v2 rule: entropy floor, rank within axis, axes taken in turn across rounds
        ds = _floor(ds)
        for step in range(len(AXES)):
            axis = AXES[(round_idx + step) % len(AXES)]
            cand = sorted((d for d in ds if d["axis"] == axis), key=_sort_key)
            if cand:
                return cand[0]
    if policy == "entropy_global":  # Table 7 ablation analogue: entropy alone, no cross-axis balancing
        return sorted(_floor(ds), key=_sort_key)[0]
    if policy == "random":  # uniform over all disagreements, no ranking, no floor
        return ds[rng.randrange(len(ds))]
    raise ValueError(policy)


class Oracle:
    """Answers from the reference spec: type present, type-level edge present, or attribute value equal."""

    def __init__(self, ref):
        self.ref = ref
        self.types = types(ref)
        self.edges = type_edges(ref)

    def answer(self, d):
        if d["axis"] == "resource":
            return d["key"] in self.types
        if d["axis"] == "topology":
            return d["key"] in self.edges
        r, k = d["key"]
        return attr_value(self.ref, r, k) == d["ask"]


def run(pool, ref, policy, K, seed=0):
    """Returns (selected pool index, questions asked, trace, survivors). pool: list of specs, index 0 = anchor if valid."""
    rng = random.Random(seed)
    oracle = Oracle(ref)
    alive = list(range(len(pool)))
    trace = []
    for t in range(K):
        if len(alive) < 2:
            break
        ds = disagreements(pool, alive)
        if not ds:
            break
        d = choose(policy, ds, t, rng)
        yes = oracle.answer(d)
        side = set(d["parts"][d["ask"]])
        covered = set().union(*map(set, d["parts"].values()))
        alive = [i for i in alive if i not in covered or ((i in side) == yes)]
        trace.append({"axis": d["axis"], "key": repr(d["key"]), "H": round(d["H"], 4), "yes": yes, "alive": len(alive)})
    return alive[0], len(trace), trace, alive
