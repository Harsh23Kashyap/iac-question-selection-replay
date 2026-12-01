"""Turn stored generations into a scored pool: parse, drop empty, deduplicate, score each member once."""
from .score import res_attr_f1, structure
from .spec import dedupe_key, parse_spec


def build(texts):
    """Returns (anchor_spec, pool_specs, info). Pool order: anchor first if it parsed, then samples in order."""
    parsed = [parse_spec(t) for t in texts]
    how = ["json" if h is False else ("fence" if h is True else h) for _, h in parsed]
    anchor = parsed[0][0]
    seen, pool, origin = set(), [], []
    for i, (spec, _h) in enumerate(parsed):
        if not spec["resources"]:
            continue
        key = dedupe_key(spec)
        if key in seen:
            continue
        seen.add(key)
        pool.append(spec)
        origin.append(i)
    info = {"parse": how, "nonempty": sum(1 for s, _ in parsed if s["resources"]), "pool_size": len(pool),
            "pool_origin": origin, "anchor_in_pool": bool(origin) and origin[0] == 0}
    return anchor, pool, info


def score_all(ref, anchor, pool, timeout=30.0):
    """Structure and F1 of the anchor and of every pool member against the reference."""
    a = structure(ref, anchor, timeout)
    out = {"anchor": {"struct": a[0], "ged": a[1], "sec": a[2], "f1": res_attr_f1(ref, anchor)}, "pool": []}
    for s in pool:
        sc = structure(ref, s, timeout)
        out["pool"].append({"struct": sc[0], "ged": sc[1], "sec": sc[2], "f1": res_attr_f1(ref, s)})
    return out
