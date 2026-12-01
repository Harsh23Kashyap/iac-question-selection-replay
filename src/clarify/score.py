"""Structure score through the released evaluate.py, and Res+Attr F1 implemented from Appendix C.4 (not in the release)."""
import time
from collections import Counter

from . import paths
from .spec import scalar, rtype

paths.use_clone()
import evaluate as _released  # noqa: E402  (released Structure scorer, networkx GED)
from src.spec_converter import normalize_spec, plan_to_spec  # noqa: E402

DENY = {"name", "description", "comment", "tags", "arn", "id"}


def reference_spec(task_id):
    import os
    return plan_to_spec(os.path.join(paths.task_dir(task_id), "plan.json"))


def structure(ref, gen, timeout=30.0):
    """Released compute_ged on normalized specs. Returns (score, ged, seconds)."""
    ref_n, _ = normalize_spec(ref)
    gen_n, _ = normalize_spec(gen)
    t0 = time.perf_counter()
    score, ged, _m, _x = _released.compute_ged(_released.spec_to_digraph(ref_n), _released.spec_to_digraph(gen_n), timeout=timeout)
    return float(score), float(ged), round(time.perf_counter() - t0, 4)


def _denied(dotted):
    parts = dotted.split(".")
    leaf = parts[-1].casefold()
    return leaf in DENY or leaf.endswith(("_name", "_arn", "_id")) or "tags" in (p.casefold() for p in parts)


def _flatten(value, prefix, reference, out):
    if isinstance(value, dict):
        if reference and "constant_value" in value:
            _flatten(value["constant_value"], prefix, reference, out)
            return
        if reference and "references" in value:
            return  # cross-resource pointers are dropped on the reference side
        for k, v in value.items():
            _flatten(v, f"{prefix}.{k}" if prefix else str(k), reference, out)
        return
    if isinstance(value, list):
        for v in value:  # nested blocks share the prefix; scalar lists explode into one item per element
            _flatten(v, prefix, reference, out)
        return
    if value is None:
        return
    if not reference and isinstance(value, str) and "${" in value:
        return  # generated-side reference interpolation
    out.append((prefix, value))


def bag(spec, reference):
    items = Counter()
    for label, address in spec["resources"].items():
        t = rtype(address)
        items[("R", t)] += 1
        leaves = []
        _flatten(spec["attributes"].get(label, {}), "", reference, leaves)
        for key, v in leaves:
            if key and not _denied(key):
                items[("A", t, key, scalar(v))] += 1
    return items


def res_attr_f1(ref, gen):
    b_ref, b_gen = bag(ref, True), bag(gen, False)
    n_gen, n_ref = sum(b_gen.values()), sum(b_ref.values())
    if n_gen == 0 or n_ref == 0:
        return 0.0
    m = sum((b_ref & b_gen).values())
    if m == 0:
        return 0.0
    p, r = m / n_gen, m / n_ref
    return 2 * p * r / (p + r)
