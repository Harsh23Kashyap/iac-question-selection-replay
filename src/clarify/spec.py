"""Spec parsing, type-level features and canonical attribute values (paper Appendix A.3 and C.4)."""
import json
import re

FENCE = re.compile(r"^\s*```[a-zA-Z]*\s*\n(.*?)\n\s*```\s*$", re.S)
REF = re.compile(r"^\$\{.*\}$", re.S)
UNSET = "<unset>"
REFTOK = "<ref>"


def parse_spec(raw):
    """The released _parse_spec (json.loads, three dict keys), plus removal of one markdown fence.

    Returns (spec, how): how is False (plain JSON), True (one fence removed) or "recovered" (first JSON object in the text)."""
    text = raw.strip()
    stripped = False
    m = FENCE.match(text)
    if m:
        text, stripped = m.group(1), True
    try:
        spec = json.loads(text)
    except (json.JSONDecodeError, ValueError):
        spec = None
    if spec is None and "{" in text:  # fallback: first complete JSON object in the text (counted as "recovered")
        try:
            spec, _end = json.JSONDecoder().raw_decode(text[text.index("{"):])
            stripped = "recovered"
        except (json.JSONDecodeError, ValueError):
            spec = None
    if not isinstance(spec, dict):
        spec = {}
    out = {}
    for key in ("resources", "topology", "attributes"):
        val = spec.get(key, {})
        out[key] = val if isinstance(val, dict) else {}
    res = {}
    for k, v in out["resources"].items():
        if isinstance(v, list) and len(v) == 1:  # Appendix C.2: coerce singleton-list addresses to strings
            v = v[0]
        if isinstance(v, str):
            res[str(k)] = v
    out["resources"] = res
    out["topology"] = {str(k): [d for d in v if isinstance(d, str)] for k, v in out["topology"].items() if isinstance(v, list)}
    out["attributes"] = {str(k): v for k, v in out["attributes"].items() if isinstance(v, dict)}
    return out, stripped


def is_empty(spec):
    return not spec["resources"]


def rtype(address):
    """Same rule as the released evaluate._resource_type."""
    parts = address.split(".")
    if len(parts) >= 3 and parts[0] == "data":
        return f"{parts[0]}.{parts[1]}"
    return parts[0]


def types(spec):
    return {rtype(a) for a in spec["resources"].values()}


def type_multiset(spec):
    return tuple(sorted(rtype(a) for a in spec["resources"].values()))


def type_edges(spec):
    res = spec["resources"]
    return {(rtype(res[s]), rtype(res[d])) for s, deps in spec["topology"].items() for d in deps if s in res and d in res}


def dedupe_key(spec):
    """Candidates that share resource types and topology edges are duplicates (Section 4)."""
    return (type_multiset(spec), tuple(sorted(type_edges(spec))))


def canon(value):
    """Booleans, numbers as floats, case-folded strings; ${...} and plan references become one token."""
    if isinstance(value, dict):
        if "constant_value" in value and len(value) <= 2:
            return canon(value["constant_value"])
        if "references" in value:
            return REFTOK
        return json.dumps({str(k): canon(v) for k, v in value.items()}, sort_keys=True)
    if isinstance(value, (bool, int, float, str)):
        return scalar(value)
    if isinstance(value, list):
        return json.dumps([canon(v) for v in value])
    if value is None:
        return "null"
    return json.dumps(str(value))


def scalar(value):
    """Appendix C.4 canonical form: bool:<b>, num:<float> (1, 1.0 and "1" agree), else case-folded stripped string."""
    if isinstance(value, bool):
        return "bool:true" if value else "bool:false"
    if isinstance(value, (int, float)):
        return f"num:{float(value)!r}"
    text = str(value).strip()
    if REF.match(text):
        return REFTOK
    try:
        return f"num:{float(text)!r}"
    except ValueError:
        return text.casefold()


def attr_value(spec, r, key):
    """Value a spec gives attribute `key` across its resources of type r: sorted list of canonical values, as one string."""
    vals = []
    for label, address in spec["resources"].items():
        if rtype(address) != r:
            continue
        attrs = spec["attributes"].get(label, {})
        vals.append(canon(attrs[key]) if key in attrs else UNSET)
    if not vals:
        return None
    return json.dumps(sorted(vals))


def attr_keys(spec):
    """(type, key) pairs a spec sets."""
    out = set()
    for label, address in spec["resources"].items():
        for key in spec["attributes"].get(label, {}):
            out.add((rtype(address), str(key)))
    return out
