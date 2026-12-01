"""Independent validator for the sealed extension run (stage 10).

Inputs: raw outputs and fixed files only (results/extension/ pools, receipts, outcomes.jsonl, analysis.json,
progress.jsonl; results/extension-run.json; results/freeze.json; environment/inputs.lock.json; the dataset files).
Rules: PROTOCOL.md (cohort, parse rule, deduplication key, stop rule, SELECT, decision rule, bootstrap) and the paper's
definitions (Appendix A.3: per-axis disagreement splits ranked by Shannon entropy). Nothing from src/ or scripts/ is
imported. Planted corruptions are applied to an in-memory copy and must be rejected by content checks, not by hashes.

environment/.venv/bin/python -B validate/validate_extension.py [--out results/extension-validation.json]
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os
import random
import re
from collections import Counter

import numpy as np
from scipy import stats

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXT = os.path.join(PKG, "results", "extension")
DATA = os.path.join(PKG, "private", "src-clone", "ambig-iac", "datasets", "ambig-iac")
DEV = [t for t in range(300) if t % 30 == 0]
MARGIN = 0.02
BOOT_N, BOOT_SEED = 10_000, 20261201
CI_TOL = 0.003  # a bootstrap from a different random stream moves 10,000-resample percentile bounds by about 0.001
H_TOL = 5e-4
CONTRASTS = [("entropy_rr", "random", "struct"), ("entropy_rr", "anchor", "struct"), ("random", "anchor", "struct"),
             ("entropy_rr", "entropy_global", "struct"), ("pool_best", "pool_mean", "struct"),
             ("entropy_rr", "random", "f1"), ("entropy_rr", "anchor", "f1"), ("entropy_rr", "random", "survivor_mean_struct")]

# Numbers stated in CONTINUATION.md, stage 9, recomputed here from the rows.
STAGE9 = {"nonempty": 743, "texts": 1000, "parse": {"fence": 526, "json": 473, "recovered": 1}, "mean_pool": 7.17,
          "pools_of_one": 1, "anchor_in_pool": 93, "anchor_kept_rr": 34, "anchor_kept_global": 42, "anchor_kept_random": 0.502,
          "axes_rr": {"resource": 182, "topology": 118, "attribute": 61}, "axes_global": {"attribute": 250, "resource": 169, "topology": 1},
          "calls": 817, "calls_ge_25": 17, "tasks_ge_25": 11, "slowest": 30.0, "pos": 57, "neg": 39, "zero": 4,
          "means": {"anchor": 0.368, "entropy_rr": 0.399, "entropy_global": 0.375, "random": 0.382, "pool_mean": 0.337, "pool_best": 0.521},
          "asked": {"entropy_rr": 3.61, "entropy_global": 4.20, "random": 4.38}}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def rel(path):
    return os.path.relpath(path, PKG)


def load_state():
    with open(os.path.join(EXT, "outcomes.jsonl")) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(EXT, "analysis.json")) as f:
        analysis = json.load(f)
    with open(os.path.join(PKG, "results", "extension-run.json")) as f:
        run = json.load(f)
    pools = {}
    for name in os.listdir(os.path.join(EXT, "pools")):
        with open(os.path.join(EXT, "pools", name)) as f:
            pools[name] = json.load(f)
    receipts = {}
    for name in os.listdir(os.path.join(EXT, "receipts")):
        with gzip.open(os.path.join(EXT, "receipts", name)) as f:
            receipts[name] = json.loads(f.read())
    with open(os.path.join(EXT, "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    return {"rows": rows, "analysis": analysis, "run": run, "pools": pools, "receipts": receipts, "progress": progress}


# File identity checks. Corruption tests skip these, so a planted corruption must be caught by content.

def check_run_hashes(_):
    bad = [r for r, h in _RUN["output_sha256"].items() if sha256(os.path.join(PKG, r)) != h]
    return not bad, f"{len(_RUN['output_sha256']) - len(bad)} of {len(_RUN['output_sha256'])} recorded output hashes match" + (f"; mismatch {bad}" if bad else "")


def check_seal(_):
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        files = json.load(f)["files"]
    bad = [r for r, h in files.items() if not os.path.exists(os.path.join(PKG, r)) or sha256(os.path.join(PKG, r)) != h]
    return not bad, f"{len(files) - len(bad)} of {len(files)} sealed files unchanged" + (f"; changed {bad}" if bad else "")


def check_dataset_digest(_):
    with open(os.path.join(PKG, "environment", "inputs.lock.json")) as f:
        want = json.load(f)["data"]["digest"]
    lines = [f"{t}/{name} {sha256(os.path.join(DATA, str(t), name))}" for t in range(300) for name in ("plan.json", "prompt.txt")]
    variants = {"joined by newline": "\n".join(lines), "newline terminated": "".join(x + "\n" for x in lines)}
    hit = [k for k, v in variants.items() if hashlib.sha256(v.encode()).hexdigest() == want]
    return bool(hit), f"600 dataset files; digest {'matches (' + hit[0] + ')' if hit else 'matches no tried line format'}"


# Content checks, run on the real state and on every corrupted copy.

def cohort_ids():
    rest = sorted(set(range(300)) - set(DEV))
    return sorted(random.Random(2604).sample(rest, 100))


def check_cohort(st):
    ids = cohort_ids()
    tasks = [r["task"] for r in st["rows"]]
    problems = []
    if tasks != ids:
        problems.append("outcome rows are not the cohort in sorted order")
    if set(DEV) & set(tasks):
        problems.append(f"development tasks in the rows: {sorted(set(DEV) & set(tasks))}")
    if sorted(st["pools"]) != sorted(f"{t}.json" for t in ids):
        problems.append("pool files are not exactly the cohort")
    if sorted(st["receipts"]) != sorted(f"gen-{t}.json.gz" for t in ids):
        problems.append("receipts are not exactly one per cohort task")
    if st["analysis"]["n"] != len(ids) or st["run"]["cohort_size"] != len(ids):
        problems.append("n or cohort_size is not 100")
    return not problems, "; ".join(problems) or f"100 cohort ids recomputed from the rule; rows, pools and receipts match; disjoint from the 10 development ids"


def check_pool_files(st):
    with open(os.path.join(PKG, "environment", "inputs.lock.json")) as f:
        prompt_sha = json.load(f)["code"]["files_used_sha256"]["src/spec_generator.py"]
    clone_sha = sha256(os.path.join(PKG, "private", "src-clone", "ambig-iac", "src", "spec_generator.py"))
    bad = []
    for name, p in st["pools"].items():
        t = int(name[:-5])
        if (p["task"], p["seed"], p["n"], len(p["texts"]), p["t_div"], p["max_tokens"], p["model"], p["prompt_file_sha256"]) != \
                (t, 1000 + t, 10, 10, 0.7, 1024, "qwen25_15b", prompt_sha):
            bad.append(t)
    ok = not bad and clone_sha == prompt_sha
    return ok, f"{len(st['pools']) - len(bad)} of {len(st['pools'])} pools carry task, seed 1000 + task, 10 texts, T 0.7, 1,024 tokens and the locked prompt-file hash" + (f"; bad {bad}" if bad else "")


def check_receipts(st):
    bad = []
    prog = {p["task"]: p for p in st["progress"] if p["step"] == "generate"}
    for name, r in st["receipts"].items():
        t = int(name[len("gen-"):-len(".json.gz")])
        cmd = r["cmd"]
        try:
            out = json.loads(r["stdout"])
        except (ValueError, TypeError):
            out = {}
        pool = st["pools"].get(f"{t}.json", {})
        if r["returncode"] != 0 or r["timed_out"] or cmd[cmd.index("--task") + 1] != str(t) or \
                not cmd[cmd.index("--out") + 1].endswith(f"pools/{t}.json") or out.get("task") != t or \
                out.get("gen_s") != pool.get("gen_s") or prog.get(t, {}).get("seconds") != r["seconds"] or prog.get(t, {}).get("rc") != 0:
            bad.append(t)
    retries = sum(1 for p in st["progress"] if p["step"] != "generate")
    ga = st["run"]["generation_attempts"]
    ok = not bad and len(st["progress"]) == len(st["receipts"]) and retries == ga["retries"] == 0 and ga["ok_first_attempt"] == len(st["receipts"])
    return ok, f"{len(st['receipts']) - len(bad)} of {len(st['receipts'])} receipts: exit 0, task and output path match the pool, gen_s and progress seconds agree; {retries} retries" + (f"; bad {bad}" if bad else "")


FENCE = re.compile(r"```[A-Za-z]*[ \t]*\n?(.*?)(?:```|\Z)", re.S)


def parse_text(text):
    """PROTOCOL.md Methods 2: json.loads, then one fence strip, then the first JSON object."""
    try:
        return json.loads(text), "json"
    except ValueError:
        pass
    m = FENCE.search(text)
    if m:
        try:
            return json.loads(m.group(1)), "fence"
        except ValueError:
            pass
    start = text.find("{")
    if start != -1:
        try:
            return json.JSONDecoder().raw_decode(text[start:])[0], "recovered"
        except ValueError:
            pass
    return None, "failed"


def resource_types(spec):
    """Resource names mapped to types. Type rule of the released scorer: the first dot part of the address, or
    'data.<type>' for data sources; a one-element list address is unwrapped first (Appendix C.2)."""
    out = {}
    res = spec.get("resources") if isinstance(spec, dict) else None
    if not isinstance(res, dict):
        return out
    for name, addr in res.items():
        if isinstance(addr, list) and len(addr) == 1:
            addr = addr[0]
        if isinstance(addr, str):  # an empty address still names a resource (type ""), as in the released rule
            parts = addr.split(".")
            out[name] = f"data.{parts[1]}" if len(parts) >= 3 and parts[0] == "data" else parts[0]
    return out


def dedup_key(spec, types):
    edges = set()
    topo = spec.get("topology") if isinstance(spec, dict) else None
    if isinstance(topo, dict):
        for src, dsts in topo.items():
            for dst in dsts if isinstance(dsts, list) else [dsts]:
                if isinstance(dst, str) and src in types and dst in types:
                    edges.add((types[src], types[dst]))
    return tuple(sorted(Counter(types.values()).items())), tuple(sorted(edges))


def check_parse(st):
    bad, failed = [], 0
    for r in st["rows"]:
        paths = [parse_text(x)[1] for x in st["pools"][f"{r['task']}.json"]["texts"]]
        failed += paths.count("failed")
        # A text that no rule parses keeps the label of the path tried (json or fence); it must then count as empty,
        # which the membership check verifies.
        if len(paths) != len(r["parse"]) or any(m != g and not (m == "failed" and g in ("json", "fence")) for m, g in zip(paths, r["parse"])):
            bad.append(r["task"])
    totals = Counter(p for r in st["rows"] for p in r["parse"])
    return not bad, (f"parse re-derived for 1,000 texts; per-task paths match in {len(st['rows']) - len(bad)} of {len(st['rows'])} tasks; "
                     f"{failed} texts parse under no rule; recorded totals {dict(totals)}") + (f"; differ {bad[:10]}" if bad else "")


def check_pool_membership(st):
    bad = []
    for r in st["rows"]:
        seen, origin, nonempty = set(), [], 0
        for i, text in enumerate(st["pools"][f"{r['task']}.json"]["texts"]):
            spec, _ = parse_text(text)
            types = resource_types(spec)
            if not types:
                continue
            nonempty += 1
            key = dedup_key(spec, types)
            if key not in seen:
                seen.add(key)
                origin.append(i)
        if (nonempty, origin, len(origin), bool(origin) and origin[0] == 0) != (r["nonempty"], r["pool_origin"], r["pool_size"], r["anchor_in_pool"]):
            bad.append(r["task"])
    return not bad, f"non-empty count, dedup by type multiset and type-level edge set, pool order and anchor membership re-derived: match in {len(st['rows']) - len(bad)} of {len(st['rows'])} tasks" + (f"; differ {bad[:10]}" if bad else "")


def h2(p):
    return 0.0 if p <= 0 or p >= 1 else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def reference_types(task):
    with open(os.path.join(DATA, str(task), "plan.json")) as f:
        plan = json.load(f)
    found = set()

    def module(m):
        for r in m.get("resources", []):
            found.add(r.get("type"))
        for c in m.get("child_modules", []):
            module(c)
        for c in (m.get("module_calls") or {}).values():
            module(c.get("module", {}))
    module(plan.get("configuration", {}).get("root_module", {}))
    module(plan.get("planned_values", {}).get("root_module", {}))
    return found


def trace_problems(r, pol, ref_types):
    o, probs = r[pol], []
    alive, n = r["pool_size"], len(o["trace"])
    if o["asked"] != n or n > 5:
        probs.append("asked differs from trace length or exceeds K = 5")
    if not 0 <= o["selected"] < max(r["pool_size"], 1):
        probs.append("selected index outside the pool")
    for i, step in enumerate(o["trace"]):
        after = step["alive"]
        if not 1 <= after < alive:
            probs.append(f"round {i + 1}: survivors {after} not below {alive}")
            break
        if i < n - 1 and after < 2:
            probs.append(f"round {i + 1}: kept asking with fewer than 2 survivors")
        if step["axis"] in ("resource", "topology"):
            if abs(step["H"] - h2(after / alive)) > H_TOL:
                probs.append(f"round {i + 1}: H {step['H']} is not the binary entropy of {after}/{alive}")
        elif not 0 < step["H"] <= math.log2(alive) + H_TOL:
            probs.append(f"round {i + 1}: attribute H {step['H']} outside (0, log2 {alive}]")
        if step["axis"] == "resource":
            key = step["key"].strip("'\"")
            if (key in ref_types) != step["yes"]:
                probs.append(f"round {i + 1}: oracle answer for {key} disagrees with the reference plan")
        alive = after
    if n == 0 and o["selected"] != 0:
        probs.append("no question asked but the first pool member was not selected")
    if o["anchor_kept"] != (r["anchor_in_pool"] and o["selected"] == 0):
        probs.append("anchor_kept disagrees with the first-survivor SELECT rule")
    if alive == 1 and abs(o["survivor_mean_struct"] - o["struct"]) > 1e-9:
        probs.append("one survivor but survivor mean differs from the selected score")
    return probs


def check_identities(st):
    bad, checkable_random, resource_q = {}, 0, 0
    for r in st["rows"]:
        t, probs = r["task"], []
        ref = reference_types(t)
        if len(r["score_secs"]) != r["pool_size"] + 1:
            probs.append("score_secs is not one call per pool member plus the anchor")
        for pol in ("entropy_rr", "entropy_global"):
            probs += [f"{pol}: {p}" for p in trace_problems(r, pol, ref)]
            resource_q += sum(1 for s in r[pol]["trace"] if s["axis"] == "resource")
        rnd = r["random"]
        if len(rnd["selected"]) != 20 or not all(0 <= s < max(r["pool_size"], 1) for s in rnd["selected"]) or not 0 <= rnd["asked"] <= 5:
            probs.append("random: not 20 valid selections or asked outside 0 to 5")
        share0 = sum(1 for s in rnd["selected"] if s == 0) / 20 if r["anchor_in_pool"] else 0.0
        if abs(rnd["anchor_kept"] - share0) > 1e-9:
            probs.append("random: anchor_kept is not the share of seeds selecting the anchor")
        for pol in ("anchor", "entropy_rr", "entropy_global", "random", "pool_mean", "pool_best"):
            for k in ("struct", "f1", "survivor_mean_struct"):
                if k in r[pol] and not 0 <= r[pol][k] <= 1:
                    probs.append(f"{pol}.{k} outside [0, 1]")
        known = {}
        sources = [(r["entropy_rr"]["selected"], r["entropy_rr"]), (r["entropy_global"]["selected"], r["entropy_global"])]
        if r["anchor_in_pool"]:
            sources.append((0, r["anchor"]))
        for j, o in sources:
            val = (o["struct"], o["f1"])
            if j in known and any(abs(a - b) > 1e-9 for a, b in zip(known[j], val)):
                probs.append(f"member {j} has two different scores across policies")
            known[j] = val
        if all(s in known for s in rnd["selected"]):
            checkable_random += 1
            exp = sum(known[s][0] for s in rnd["selected"]) / 20
            if abs(exp - rnd["struct"]) > 1e-6:
                probs.append("random struct is not the mean of its selected members' scores")
        best = r["pool_best"]["struct"]
        if any(v[0] > best + 1e-9 for v in known.values()) or r["random"]["struct"] > best + 1e-9 or r["pool_mean"]["struct"] > best + 1e-9:
            probs.append("a score exceeds pool_best")
        if r["pool_size"] == 1 and len({round(r[p]["struct"], 9) for p in ("entropy_rr", "entropy_global", "random", "pool_mean", "pool_best")}) != 1:
            probs.append("pool of one but policies differ")
        if probs:
            bad[t] = probs
    detail = (f"per-task identities hold in {len(st['rows']) - len(bad)} of {len(st['rows'])} tasks (trace entropy and survivor "
              f"counts, stop rule, SELECT, anchor flags, cross-policy member scores, {resource_q} resource answers against the plan; "
              f"random mean checkable from known members in {checkable_random} tasks)")
    if bad:
        detail += "; " + "; ".join(f"task {t}: {p[0]}" for t, p in list(bad.items())[:5])
    return not bad, detail


def decision(lo, hi, discordant):
    if discordant < 30:
        return "inconclusive"
    if lo > -MARGIN and hi < MARGIN:
        return "tie"
    if lo > 0:
        return "a higher than b"
    if hi < 0:
        return "a lower than b"
    return "inconclusive"


def recompute(rows, a, b, key):
    d = np.array([r[a][key] - r[b][key] for r in rows], dtype=float)
    rng = np.random.default_rng(BOOT_SEED)
    means = d[rng.integers(0, len(d), size=(BOOT_N, len(d)))].mean(axis=1)
    lo, hi = (float(x) for x in np.percentile(means, [2.5, 97.5]))
    nz = d[d != 0]
    p = float(stats.wilcoxon(nz).pvalue) if len(nz) else None
    disc = int(len(nz))
    return {"mean": float(d.mean()), "ci95": [lo, hi], "discordant": disc, "positive": int((d > 0).sum()),
            "negative": int((d < 0).sum()), "zero": int((d == 0).sum()), "wilcoxon_p": p, "decision": decision(lo, hi, disc)}


def compare_contrast(rep, mine):
    probs = []
    if abs(rep["mean"] - mine["mean"]) > 1e-9:
        probs.append(f"mean {rep['mean']} vs {mine['mean']}")
    if rep["discordant"] != mine["discordant"] or rep["n"] != 100:
        probs.append(f"discordant {rep['discordant']} vs {mine['discordant']}")
    if any(abs(x - y) > CI_TOL for x, y in zip(rep["ci95"], mine["ci95"])):
        probs.append(f"ci {rep['ci95']} vs {mine['ci95']}")
    if mine["wilcoxon_p"] is None or abs(rep["wilcoxon_p"] - mine["wilcoxon_p"]) > 1e-6:
        probs.append(f"wilcoxon {rep['wilcoxon_p']} vs {mine['wilcoxon_p']}")
    if rep["decision"] != mine["decision"] or rep["decision"] != decision(rep["ci95"][0], rep["ci95"][1], rep["discordant"]):
        probs.append(f"decision {rep['decision']} vs {mine['decision']}")
    return probs


def check_primary(st):
    rep = st["analysis"]["primary"]
    mine = recompute(st["rows"], "entropy_rr", "random", "struct")
    probs = [] if (rep["a"], rep["b"], rep["key"]) == ("entropy_rr", "random", "struct") else ["primary contrast is not entropy_rr minus random on struct"]
    probs += compare_contrast(rep, mine)
    _RECOMPUTED["primary_endpoint"] = mine
    return not probs, "; ".join(probs) or (f"d = {mine['mean']:.6f}, 95% CI {mine['ci95'][0]:.4f} to {mine['ci95'][1]:.4f} (own bootstrap), "
                                           f"{mine['discordant']} of 100 discordant ({mine['positive']} +, {mine['negative']} -, {mine['zero']} zero), "
                                           f"Wilcoxon p {mine['wilcoxon_p']:.4f}, decision {mine['decision']}; matches analysis.json")


def check_secondary(st):
    probs, out = [], []
    rep = {(c["a"], c["b"], c["key"]): c for c in st["analysis"]["secondary"]}
    if sorted(rep) != sorted(CONTRASTS[1:]):
        probs.append("secondary contrasts are not the registered seven")
    for a, b, key in CONTRASTS[1:]:
        if (a, b, key) not in rep:
            continue
        mine = recompute(st["rows"], a, b, key)
        out.append({"a": a, "b": b, "key": key, **mine})
        probs += [f"{a}-{b} {key}: {p}" for p in compare_contrast(rep[(a, b, key)], mine)]
    _RECOMPUTED["secondary"] = out
    return not probs, "; ".join(probs) or "7 of 7 secondary contrasts recomputed (mean, discordant, CI within 0.003, Wilcoxon, decision)"


def check_aggregates(st):
    rows, an, probs = st["rows"], st["analysis"], []
    n = len(rows)
    for p, v in an["mean_struct"].items():
        if abs(sum(r[p]["struct"] for r in rows) / n - v) > 1e-9:
            probs.append(f"mean_struct {p}")
    for p, v in an["mean_asked"].items():
        if abs(sum(r[p]["asked"] for r in rows) / n - v) > 1e-9:
            probs.append(f"mean_asked {p}")
    secs = [s for r in rows for s in r["score_secs"]]
    if an["scorer_calls"] != len(secs) or an["scorer_calls_ge_25s"] != sum(1 for s in secs if s >= 25.0):
        probs.append("scorer call counts")
    if an["failed_generation"] != [] or st["run"]["failure_kept"]:
        probs.append("failed generation listed")
    return not probs, "; ".join(probs) or "6 policy means, 3 mean question counts, 817 scorer calls and the 25 s count recomputed from the rows"


def check_stage9_counts(st):
    rows, probs = st["rows"], []
    n = len(rows)
    got = {
        "nonempty": sum(r["nonempty"] for r in rows), "texts": sum(len(r["parse"]) for r in rows),
        "parse": dict(Counter(p for r in rows for p in r["parse"])), "mean_pool": round(sum(r["pool_size"] for r in rows) / n, 2),
        "pools_of_one": sum(1 for r in rows if r["pool_size"] == 1), "anchor_in_pool": sum(1 for r in rows if r["anchor_in_pool"]),
        "anchor_kept_rr": sum(1 for r in rows if r["entropy_rr"]["anchor_kept"]),
        "anchor_kept_global": sum(1 for r in rows if r["entropy_global"]["anchor_kept"]),
        "anchor_kept_random": round(sum(r["random"]["anchor_kept"] for r in rows) / n, 3),
        "axes_rr": dict(Counter(s["axis"] for r in rows for s in r["entropy_rr"]["trace"])),
        "axes_global": dict(Counter(s["axis"] for r in rows for s in r["entropy_global"]["trace"])),
        "calls": sum(len(r["score_secs"]) for r in rows), "calls_ge_25": sum(1 for r in rows for s in r["score_secs"] if s >= 25.0),
        "tasks_ge_25": sum(1 for r in rows if any(s >= 25.0 for s in r["score_secs"])),
        "slowest": round(max(s for r in rows for s in r["score_secs"]), 1),
        "means": {p: round(sum(r[p]["struct"] for r in rows) / n, 3) for p in STAGE9["means"]},
        "asked": {p: round(sum(r[p]["asked"] for r in rows) / n, 2) for p in STAGE9["asked"]},
    }
    d = [r["entropy_rr"]["struct"] - r["random"]["struct"] for r in rows]
    got.update({"pos": sum(1 for x in d if x > 0), "neg": sum(1 for x in d if x < 0), "zero": sum(1 for x in d if x == 0)})
    for k, v in STAGE9.items():
        if got[k] != v:
            probs.append(f"{k}: stated {v}, recomputed {got[k]}")
    _RECOMPUTED["counts"] = got
    return not probs, "; ".join(probs) or f"{len(STAGE9)} of {len(STAGE9)} counts stated in CONTINUATION.md stage 9 recomputed from the rows"


FILE_CHECKS = [("run record output hashes", check_run_hashes), ("seal hashes", check_seal), ("dataset digest", check_dataset_digest)]
CONTENT_CHECKS = [("cohort split and membership", check_cohort), ("pool file metadata", check_pool_files),
                  ("generation receipts and progress", check_receipts), ("parse paths", check_parse),
                  ("pool membership and order", check_pool_membership), ("per-task identities", check_identities),
                  ("primary endpoint", check_primary), ("secondary contrasts", check_secondary),
                  ("aggregates in analysis.json", check_aggregates), ("stage 9 counts", check_stage9_counts)]
_RECOMPUTED = {}
_RUN = {}


def run_content(st):
    return [(name, *fn(st)) for name, fn in CONTENT_CHECKS]


def first_index(rows, pred):
    return next(i for i, r in enumerate(rows) if pred(r))


def corruptions(st):
    """Each returns a corrupted copy. The adversarial score change also rewrites analysis.json to match."""
    def swap_rows(s):
        s["rows"][0], s["rows"][1] = s["rows"][1], s["rows"][0]
        return s

    def swap_pool_texts(s):
        i = first_index(s["rows"], lambda r: r["parse"][0] != r["parse"][1])
        texts = s["pools"][f"{s['rows'][i]['task']}.json"]["texts"]
        texts[0], texts[1] = texts[1], texts[0]
        return s

    def score_change(s):
        s["rows"][5]["entropy_rr"]["struct"] = min(1.0, s["rows"][5]["entropy_rr"]["struct"] + 0.05)
        return s

    def score_change_consistent(s):
        i = first_index(s["rows"], lambda r: r["anchor_in_pool"] and r["entropy_rr"]["selected"] == 0 and r["entropy_rr"]["struct"] < 0.9)
        s["rows"][i]["entropy_rr"]["struct"] += 0.1
        s["analysis"]["primary"].update({k: v for k, v in recompute(s["rows"], "entropy_rr", "random", "struct").items() if k in ("mean", "ci95", "discordant", "wilcoxon_p", "decision")})
        for c in s["analysis"]["secondary"]:
            c.update({k: v for k, v in recompute(s["rows"], c["a"], c["b"], c["key"]).items() if k in ("mean", "ci95", "discordant", "wilcoxon_p", "decision")})
        s["analysis"]["mean_struct"]["entropy_rr"] = sum(r["entropy_rr"]["struct"] for r in s["rows"]) / len(s["rows"])
        return s

    def swap_in_dev_task(s):
        old = s["rows"][3]["task"]
        s["rows"][3]["task"] = 30
        s["pools"]["30.json"] = s["pools"].pop(f"{old}.json")
        s["pools"]["30.json"]["task"], s["pools"]["30.json"]["seed"] = 30, 1030
        s["receipts"]["gen-30.json.gz"] = s["receipts"].pop(f"gen-{old}.json.gz")
        return s

    def drop_row(s):
        del s["rows"][50]
        return s

    def flip_decision(s):
        s["analysis"]["primary"]["decision"] = "a higher than b"
        return s

    def flip_oracle_answer(s):
        i = first_index(s["rows"], lambda r: any(t["axis"] == "resource" for t in r["entropy_rr"]["trace"]))
        step = next(t for t in s["rows"][i]["entropy_rr"]["trace"] if t["axis"] == "resource")
        step["yes"] = not step["yes"]
        return s

    def flip_anchor_kept(s):
        s["rows"][7]["entropy_rr"]["anchor_kept"] = not s["rows"][7]["entropy_rr"]["anchor_kept"]
        return s

    return [("reorder: swap the first two outcome rows", swap_rows),
            ("reorder: swap two candidate texts inside one stored pool", swap_pool_texts),
            ("score change: entropy_rr Structure of one task +0.05, analysis.json untouched", score_change),
            ("score change: anchor-selected entropy_rr Structure +0.1 with analysis.json rewritten to match", score_change_consistent),
            ("membership change: one cohort task replaced by development task 30 (row, pool and receipt renamed)", swap_in_dev_task),
            ("membership change: one outcome row dropped", drop_row),
            ("label flip: primary decision set to 'a higher than b'", flip_decision),
            ("label flip: one oracle answer in an entropy_rr trace", flip_oracle_answer),
            ("label flip: anchor_kept of one task", flip_anchor_kept)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(PKG, "results", "extension-validation.json"))
    a = ap.parse_args()
    st = load_state()
    _RUN.update(st["run"])
    checks = [{"name": name, "ok": bool(ok), "detail": detail} for name, ok, detail in
              [(n, *fn(st)) for n, fn in FILE_CHECKS] + run_content(st)]
    recomputed = copy.deepcopy(_RECOMPUTED)
    tests = []
    for name, fn in corruptions(st):
        failed = [n for n, ok, _ in run_content(fn(copy.deepcopy(st))) if not ok]
        tests.append({"name": name, "rejected": bool(failed), "caught_by": failed})
    inputs = {rel(os.path.join(EXT, f)): sha256(os.path.join(EXT, f)) for f in ("outcomes.jsonl", "analysis.json", "progress.jsonl")}
    inputs["results/extension-run.json"] = sha256(os.path.join(PKG, "results", "extension-run.json"))
    inputs["results/freeze.json"] = sha256(os.path.join(PKG, "results", "freeze.json"))
    inputs["results/extension/pools (100 files, sha256 of the sorted name-hash list)"] = hashlib.sha256("".join(
        f"{n} {sha256(os.path.join(EXT, 'pools', n))}\n" for n in sorted(os.listdir(os.path.join(EXT, "pools")))).encode()).hexdigest()
    record = {"validator": rel(__file__), "label": "separately implemented local validation", "inputs": inputs,
              "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests,
              "recomputed": {"primary_endpoint": recomputed["primary_endpoint"]["mean"], "primary": recomputed["primary_endpoint"],
                             "secondary": recomputed["secondary"], "counts": recomputed["counts"]},
              "not_checked": ["Per-member Structure and F1 values: the raw outputs hold no per-member scores, so they are not "
                              "recomputed here (no independent GED or F1 implementation); the clean rerun re-executes the sealed "
                              "scorer instead (results/rerun.json).",
                              "Topology and attribute oracle answers and the entropy ranking order are not replayed; only their "
                              "trace identities are checked."]}
    with open(a.out, "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    for c in checks:
        print(("ok   " if c["ok"] else "FAIL ") + c["name"] + ": " + c["detail"])
    for t in tests:
        print(("rejected " if t["rejected"] else "MISSED   ") + t["name"] + " <- " + ", ".join(t["caught_by"]))
    print("passed" if record["passed"] else "NOT passed")


if __name__ == "__main__":
    main()
